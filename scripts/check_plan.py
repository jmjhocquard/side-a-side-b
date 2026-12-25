"""Checks the measured plan (plan.py) before anything is modelled: overlaps, door sweeps, stairs, route widths, reach, sight and work clearances.

    <Python with numpy> scripts/check_plan.py [docs/v3/plan_check.json]
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import numpy as np
from plan import *
S = .02; X0, Y0_, NX, NY = -.4, -2.6, int(10.4 / S), int(22.8 / S)
bad, rep = [], {"doors": {}, "stairs": {}, "routes": {}, "reach": {}, "work": {}, "sight": {}, "listening": {}}
gx, gy = X0 + (np.arange(NX) + .5) * S, Y0_ + (np.arange(NY) + .5) * S; GX, GY = np.meshgrid(gx, gy, indexing="ij")


def paint(g, q, v=1, round_=False):
    x0, x1, y0, y1 = q
    m = ((GX - (x0 + x1) / 2) ** 2 + (GY - (y0 + y1) / 2) ** 2 < ((x1 - x0) / 2) ** 2) if round_ else (GX > x0) & (GX < x1) & (GY > y0) & (GY < y1)
    g[m] = v


def wall_rects(lv, z0, z1):
    """Wall pieces that stand in the height band z0 .. z1 above the floor."""
    for w in WALLS:
        if w["lv"] != lv or (w["h"] and w["h"] < z0): continue
        a, b = ("x0", "x1") if w["x1"] - w["x0"] > w["y1"] - w["y0"] else ("y0", "y1"); cuts = sorted(o for o in w["op"] if o[2] < z0 + .02 and o[3] >= min(z1, 2.0) - .06); t = w[a]
        for o in [*cuts, None]:
            e = o[0] if o else w[b]
            if e - t > .005: q = dict(w); q[a], q[b] = t, e; yield w["name"], (q["x0"], q["x1"], q["y0"], q["y1"])
            if o: t = o[1]


def leaf_rects(d, t, n=1):
    """Leaf at opening t (0..1) as small squares along its length."""
    if d["kind"] == "slide":
        x0, x1, y0, y1 = d["rect"]; mx, my = d["move"][0] * t, d["move"][1] * t; return [(x0 + mx, x1 + mx, y0 + my, y1 + my)]
    a = math.radians(d["closed"] + (d["open"] - d["closed"]) * t); hx, hy = d["hinge"]; k = 28
    return [(hx + math.cos(a) * d["w"] * (i + .5) / k - .02, hx + math.cos(a) * d["w"] * (i + .5) / k + .02, hy + math.sin(a) * d["w"] * (i + .5) / k - .02, hy + math.sin(a) * d["w"] * (i + .5) / k + .02) for i in range(k)]


def pulled(q):
    """A chair with somebody on it: 25 cm away from its table; a stool: the sitter's back."""
    n, d = q["name"], dict(q)
    if q["kind"] == "chair":
        if n.startswith("Banquette"): d["x1"] += .25
        else: d["y0"] -= .25; s_ = -1 if n.endswith("a") else 1; d["x0"], d["x1"] = d["x0"] + (.08 * s_ if s_ < 0 else 0), d["x1"] + (.08 if s_ > 0 else 0)
    elif n.startswith("Bar stool"): d["x0"] -= .0; d["x1"] += .20
    elif n.startswith("Listening stool"): d["y1"] += .20
    elif n.startswith("Desk stool"): d["y0"] -= .20
    elif n == "Banquette": d["x1"] += .0
    return d


def grid(lv, z0=.05, z1=1.95, occupied=False, walk_stage=False, doors=True, skip=()):
    g = np.zeros((NX, NY), bool); base = FLOOR[lv]
    if lv != "G": g[:] = True; paint(g, (0, W, 0, D if lv == "B" else 8.7), 0)
    if lv == "B": paint(g, COURT, 0); paint(g, (3.25, 4.35, D, D + TF), 0); [paint(g, q[:4]) for f_ in FLIGHTS[4:] for q in f_.treads() if q[4] > B + .2 and not walk_stage]
    if lv == "G": paint(g, (-1, 0, -TF, D + TF)); paint(g, (0, 3.0, 16.2, 18.6), 0); paint(g, (BRIDGE[1], W, D + TF, 18.60)); paint(g, (4.7, 5.3, 17.55, 18.55), 0); paint(g, WELL);
    if lv == "L": paint(g, (XS, W, LOFT_Y, 8.7)); paint(g, WELL)
    for n, q in wall_rects(lv, z0, z1): paint(g, q)
    for q in FURN:
        if q["lv"] != lv or q["name"] in skip: continue
        if q["kind"] == "stage" and walk_stage: continue
        if occupied: q = pulled(q)
        if q["z1"] > z0 and q["z0"] < z1: paint(g, (q["x0"], q["x1"], q["y0"], q["y1"]), 1, q["round"])
    if doors:
        for d in DOORS:
            if d["lv"] == lv and d["use"] != "never": [paint(g, r) for r in leaf_rects(d, 1)]
    if lv == "B": paint(g, (LA[0], LA[1], Y0, DN_L + SW), 0); paint(g, (0, SW, 5.9, DN_L), 1)      # under the flight there is standing height up to y = 5.9: the store
    return g


def dist(g):
    """Exact distance to the nearest obstacle, metres (two passes of the parabola transform)."""
    f_ = np.where(g, 0., 1e6)
    for ax in (0, 1):
        f_ = np.moveaxis(f_, ax, 0); n = f_.shape[0]; out = np.full_like(f_, 1e6); m = int(1.6 / S)
        for k in range(-m, m + 1):
            a, b = max(0, k), min(n, n + k); np.minimum(out[a - k if k > 0 else 0:b - k if k > 0 else n + min(0, 0)][:b - a], f_[a:b] + k * k, out=out[a - k if k > 0 else 0:b - k if k > 0 else n][:b - a]) if k >= 0 else np.minimum(out[-k:n], f_[0:n + k] + k * k, out=out[-k:n])
        f_ = np.moveaxis(out, 0, ax)
    return np.sqrt(f_) * S


at = lambda g, x, y: g[min(NX - 1, max(0, int((x - X0) / S))), min(NY - 1, max(0, int((y - Y0_) / S)))]
# 1. furniture against walls and furniture
ON = {("Low listening place, deck", "Low listening place"), ("Selector and sound desk", "Selector riser"), ("Till", "Bar counter"), ("Shop till", "Checkout counter"), ("Records bought in, on the counter", "Checkout counter"), ("Silencer in the extract duct", "Extract duct"), ("Listening bar, decks", "Listening bar"), ("Reserved records shelf", "Back counter, packing and cleaning"), ("Tea table", "Tatami platform"), ("Desk stool", "Headphone desk")}
for i, a in enumerate(FURN):
    for n, r in wall_rects(a["lv"], a["z0"] + .02, a["z1"]):
        ox, oy = min(a["x1"], r[1]) - max(a["x0"], r[0]), min(a["y1"], r[3]) - max(a["y0"], r[2])
        if ox > .012 and oy > .012 and (a['name'], n) not in SLEEVES: bad.append(f"overlap: {a['name']} / {n} {ox:.2f} x {oy:.2f}")
    for b in FURN[:i]:
        if a["lv"] != b["lv"] or min(a["z1"], b["z1"]) - max(a["z0"], b["z0"]) < .01: continue
        ox, oy = min(a["x1"], b["x1"]) - max(a["x0"], b["x0"]), min(a["y1"], b["y1"]) - max(a["y0"], b["y0"])
        if ox > .012 and oy > .012 and (a["name"], b["name"]) not in ON and (b["name"], a["name"]) not in ON and not (a["kind"] == b["kind"] == "guard"): bad.append(f"overlap: {a['name']} / {b['name']} {ox:.2f} x {oy:.2f}")
# 2. doors: the whole sweep against walls, furniture in use and the leaves of other doors at rest
for d in DOORS:
    g = grid(d["lv"], .03, d["h"] - .05, True, doors=False); own = np.zeros_like(g); hits = set()
    if d["kind"] == "swing": paint(g, (d["hinge"][0] - .13, d["hinge"][0] + .13, d["hinge"][1] - .13, d["hinge"][1] + .13), 0)
    for k in range(1, 41):
        for r in leaf_rects(d, k / 40):
            m = (GX > r[0]) & (GX < r[1]) & (GY > r[2]) & (GY < r[3]) & g
            if m.any(): i = np.argwhere(m)[0]; hits.add((round(k / 40, 2), round(float(gx[i[0]]), 2), round(float(gy[i[1]]), 2)))
    h = sorted(hits); clear_ = (d["w"] - .05) if d["kind"] == "swing" else None; rep["doors"][d["name"]] = dict(kind=d["kind"], leaf_m=round(d["w"] if clear_ else max(d["rect"][1] - d["rect"][0], d["rect"][3] - d["rect"][2]), 2), touches=[list(q) for q in h[:3]])
    if h: bad.append(f"door {d['name']} touches at {h[0]}")
# 3. stairs
for q in FLIGHTS:
    pub = not q.name.startswith("Court"); ok = q.riser <= (.18 if pub else .20) and q.going >= (.26 if pub else .24) and q.width >= (1.40 if pub else .90) - 1e-6 and .55 <= 2 * q.riser + q.going <= .65
    rep["stairs"][q.name] = dict(risers=q.n, riser_mm=round(q.riser * 1000, 1), going_mm=round(q.going * 1000), width_m=round(q.width, 2), pitch_deg=round(math.degrees(math.atan2(q.riser, q.going)), 1), ok=bool(ok))
    if not ok: bad.append(f"stair {q.name}")
heads = []; ALL_ = solids()                                                       # headroom: every tread and landing against everything in the building above it
for n_, x0, x1, y0, y1, z in [(a.name, *t) for a in FLIGHTS for t in a.treads()] + [(q[0], *q[1:5], q[5]) for q in LANDINGS]:
    for x in np.linspace(x0 + .12, x1 - .12, 6):
        for y in np.linspace(y0 + .01, y1 - .01, 5):
            up_ = [(q[4] - z, q[7]) for q in ALL_ if q[0] < x < q[1] and q[2] < y < q[3] and q[4] > z + .6]
            if up_: m_ = min(up_); heads.append((round(m_[0], 2), n_, m_[1], round(float(x), 2), round(float(y), 2)))
rep["stairs"]["least headroom"] = min(heads); print("HEADROOM", min(heads))
if min(heads)[0] < 2.10: bad.append(f"headroom {min(heads)}")
# 4. routes, empty and in use
for name, (legs, use, aim) in ROUTES.items():
    r = {}
    for occ in (False, True):
        best = (9, None)
        for lv, line in legs:
            ws = use == "staff" or name.startswith("Second"); g = grid(lv, z0=.42 if ws and lv == "B" else .05, occupied=occ, walk_stage=ws)
            for (ax, ay), (bx, by) in zip(line, line[1:]):
                n = max(2, int(math.hypot(bx - ax, by - ay) / .05)); dx, dy = (bx - ax) / math.hypot(bx - ax, by - ay), (by - ay) / math.hypot(bx - ax, by - ay)
                for k in range(n + 1):
                    x, y = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
                    if at(g, x, y): best = min(best, (0, f"{lv} blocked {x:.2f},{y:.2f}")); continue
                    w = 0; rays = []
                    for s_ in (1, -1):
                        t = 0
                        while t < 1.5 and not at(g, x - dy * s_ * t, y + dx * s_ * t): t += .02
                        w += t
                    best = min(best, (round(w, 2), f"{lv} {x:.2f},{y:.2f}"))
        r["in use" if occ else "empty"] = best
    rep["routes"][name] = dict(aim_m=aim, **{k: list(v) for k, v in r.items()}); print(f"ROUTE {name:32s} aim {aim:.2f}  empty {r['empty'][0]:.2f} at {r['empty'][1]:16s} in use {r['in use'][0]:.2f} at {r['in use'][1]}")
    if r["empty"][0] < aim or r["in use"][0] < min(aim, .85): bad.append(f"route {name}: {r}")
# 5. reach: what a body of this radius can walk to from the street door or the stair foot, furniture in use
for lv, start in (("G", (1.80, 1.0)), ("B", (2.24, 3.70)), ("L", (.70, 3.60))):
    d = dist(grid(lv, occupied=True, walk_stage=False))
    for who, r in (("small adult", .23), ("large adult", .31), ("wheelchair, 0.80 wide", .40)):
        if lv == "L" and r == .40: continue                                                              # no lift to the loft: the listening bar on SIDE A offers the same records
        free = d > r; seen = np.zeros_like(free); i, j = int((start[0] - X0) / S), int((start[1] - Y0_) / S); st = [(i, j)]; seen[i, j] = free[i, j]
        while st:
            i, j = st.pop()
            for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= a < NX and 0 <= b < NY and free[a, b] and not seen[a, b]: seen[a, b] = True; st.append((a, b))
        P = {"G": [(f"island {k + 1} {'left' if s_ < 0 else 'right'}, bay {n + 1}", (a - r - .06 if s_ < 0 else b + r + .06), IY[0] + BAY * (n + .5)) for k, (a, b) in enumerate(IS) for s_ in (-1, 1) for n in range(0, 12)] + [("checkout", 6.9, 10.2 - r - .06), ("low counter", 5.0, 10.2 - r - .06), ("singles wall", .48 + r + .06, 11), ("singles table", 1.75 - r - .06, 10.5), ("new arrivals", 5.4, 1.95 + r + .06), ("listening bar", 7.38, 1.45), ("low listening place", 8.75, .60 + r + .06), ("lift, SIDE A", 2.3, 15.2), ("rear exit", 3.85, 15.6)],
             "B": [("ordering point at the bar", (2.95 if r == .40 else 2.98) + r + (.02 if r == .40 else -.02), 11.52), ("washroom", .85, 1.30), ("accessible WC", 4.3, 1.45), ("lift, SIDE B", 2.3, 15.2), ("second exit", 3.88, 15.6), ("stage front", 8.0, 9.9 - r - .06), ("selector desk", 7.4, 2.2 + r + .06)] + [(f"table {k + 1}", x - .0, y + .325 + r + .06) for k, (x, y) in enumerate(TABLES)],
             "L": [("sofa", 5.665, 3.0), ("tatami", 7.38, 3.0), ("headphone desk", 6.6, 5.2), ("equipment", 4.25, 3.0)]}[lv]
        if r == .40: P = [q for q in P if q[0] not in ("washroom", "selector desk")]             # there is an accessible WC; the desk is a staff place
        miss = [n for n, x, y in P if not at(seen, x, y)]; rep["reach"][f"{lv}, {who}"] = dict(places=len(P), missed=miss, free_floor_m2=round(float(seen[:, (gy > 0) & (gy < D)].sum()) * S * S, 1)); print("REACH", lv, who, len(P) - len(miss), "of", len(P), miss[:8])
        if miss: bad.append(f"reach {lv} {who}: {miss}")
# 6. work clearances
fu = {q["name"]: q for q in FURN}; ai = min(fu[n]["x0"] for n in ("Ice well and bottle rail", "Hand basin", "Glass washer", "Two-bowl sink", "Bin and beer keg, clear top")) - fu["Back bar with refrigerators"]["x1"]; ct = fu["Bar counter"]; bad += [f"bar aisle {ai:.2f}"] if ai < 1.20 else []; rep["work"] = {"bar aisle m": round(ai, 2), "left beside an open refrigerator door 0.55 m": round(ai - .55, 2), "left beside the open glass washer 0.50 m": round(ai - .50, 2), "behind the checkout m": round(12.42 - 10.90, 2), "bar counter height": ct["z1"], "bar top depth m": round(ct["x1"] - ct["x0"], 2), "reach from the working edge to the guest's edge m": round(ct["x1"] - fu["Glass washer"]["x0"], 2), "bar gate m": .92, "bar stool pitch": .60, "passage behind the checkout return m": .82}
# 7. sight: eye over the head of the person in front, to the stage floor edge and to the players' chests
tgt = (7.36, 10.55, STAGE[4] + 1.10); eyes = [("banquette", 3.45, 6.45, 1.18), ("table 1", 6.57, 8.10, 1.18), ("table 2", 9.14, 7.94, 1.18), ("table 3", 6.57, 5.55, 1.18), ("table 4", 9.14, 5.40, 1.18), ("bar stool 1", 3.0, 9.74, 1.50), ("standing, rear", 7.30, 3.75, 1.56), ("selector", 7.4, .95, 1.80)]
for n, x, y, e in eyes:
    block = []
    for q in FURN:
        if q["lv"] != "B" or q["kind"] in ("stage", "gear"): continue
        for k in range(1, 60):
            t = k / 60; px, py, pz = x + (tgt[0] - x) * t, y + (tgt[1] - y) * t, e + (tgt[2] - e) * t; top = q["z1"] + (.42 if q["kind"] == "chair" else 0)
            if t > .08 and q["x0"] < px < q["x1"] and q["y0"] < py < q["y1"] and q["z0"] < pz < top: block.append(q["name"])
    rep["sight"][n] = dict(distance_m=round(math.hypot(tgt[0] - x, tgt[1] - y), 1), angle_off_stage_axis=round(abs(math.degrees(math.atan2(x - tgt[0], tgt[1] - y)))), blocked_by=sorted(set(block))); print("SIGHT", n, rep["sight"][n])
# a full room: people have shoulders and heads, stand on free floor where the plan lets them, and some of them stray
def room_sight(tables, zone, strays=0, spot=None, runs=120, n=14, chairs=(("a", -.58, -.42), ("b", .34, -.58))):
    """Share of the four players that guests see. The crowd is drawn at random from the free floor of the standing room."""
    rng = np.random.default_rng(7); h_ = STAGE[4]; faces = {"voice": (7.36, 10.86, h_ + 1.55), "bass": (6.94, 12.30, h_ + 1.65), "drums": (8.55, 12.40, h_ + 1.20), "keys": (5.38, 10.96, h_ + 1.22)}
    P_ = [("banquette", 3.45, y + o, 1.18) for y in (5.25, 6.45, 7.65) for o in (-.22, .22)] + [("banquette chair", 4.70, y, 1.18) for y in (5.25, 6.45, 7.65)] + [(f"table {k + 1}", x + dx, y + dy - .12, 1.18) for k, (x, y) in enumerate(tables) for _, dx, dy in chairs] + [("bar stool", 3.02, 9.74 + .59 * k, 1.45) for k in range(3)]
    g_ = grid("B", occupied=True); free = dist(g_) > .20
    for x, y in tables: free &= ~((GX > x - .85) & (GX < x + .70) & (GY > y - 1.0) & (GY < y + .40))
    pick = lambda q: np.argwhere(free & (GX > q[0]) & (GX < q[1]) & (GY > q[2]) & (GY < q[3])); A_, Z_ = pick(zone), pick(spot) if spot else None; seen = {}; stand, eng = [], []
    for _ in range(runs):
        C = []
        for src, m in ((A_, n), (Z_, strays)):
            got = 0
            for i in rng.permutation(len(src))[:4000] if m else ():
                x, y = gx[src[i][0]], gy[src[i][1]]
                if all(math.hypot(x - u, y - v) > .50 for u, v, _ in C): C.append((x, y, rng.normal(1.68, .085))); got += 1
                if got == m: break
        sit = [(q[1], q[2], q[3] + .10) for q in P_]

        def see(e, skip):
            k = 0
            for tx, ty, tz in faces.values():
                l2 = (tx - e[0]) ** 2 + (ty - e[1]) ** 2; ok = True
                for h in C + sit:
                    if h is skip: continue
                    t = ((h[0] - e[0]) * (tx - e[0]) + (h[1] - e[1]) * (ty - e[1])) / l2
                    if not .06 < t < .97: continue
                    o = abs((h[0] - e[0]) * (ty - e[1]) - (h[1] - e[1]) * (tx - e[0])) / math.sqrt(l2); z = e[2] + (tz - e[2]) * t
                    if z < h[2] - .25 and o < .22 or z < h[2] and o < .09: ok = False; break
                k += ok
            return k / 4
        for q, s_ in zip(P_, sit): seen.setdefault(q[0], []).append(see(q[1:], s_))
        stand += [see((c_[0], c_[1], c_[2] - .11), c_) for c_ in C[:n]]; eng.append(see((7.40, .95, 1.80), None))
    out = {k: round(float(np.mean(v)), 2) for k, v in seen.items()}; return dict(seats=round(float(np.mean([w for v in seen.values() for w in v])), 2), worst=min(out.items(), key=lambda q: q[1]), standing=round(float(np.mean(stand)), 2), engineer=round(float(np.mean(eng)), 2), by_place=out)


zone = next(q[2:] for q in ROOMS if q[1] == "Standing room"); zone = (LANE_[1], *zone[1:]); FR = {"14 standing": room_sight(TABLES, zone), "and 3 in front of the stage": room_sight(TABLES, zone, 3, (5.6, 9.3, 8.90, 9.35)), "and 3 in the aisle": room_sight(TABLES, zone, 3, (5.15, 6.10, 5.0, 8.2)),
     "rejected first layout": room_sight(((6.95, 4.05), (8.60, 4.05), (6.95, 6.35), (8.60, 6.35)), (4.9, 9.5, 7.2, 9.3), chairs=(("a", -.40, -.40), ("b", .40, -.40)))}
rep["sight with a full room, share of the four players seen"] = FR
for k, q in FR.items(): print("FULL ROOM", k, {a: b for a, b in q.items() if a != "by_place"})
q = FR["14 standing"]
if q["seats"] < .90 or q["worst"][1] < .75 or q["engineer"] < .75 or FR["and 3 in front of the stage"]["seats"] < .75: bad.append(f"sight with a full room {q}")
if FR["rejected first layout"]["seats"] > .75: bad.append("the sight test would accept the layout that was rejected")
# 8. listening triangle
l, r_, s_ = (3.90, 1.70), (3.90, 4.30), (6.45, 3.0); rep["listening"] = dict(between_speakers=round(r_[1] - l[1], 2), to_listener=round(math.dist(l, s_), 2), angle=round(2 * math.degrees(math.atan2((r_[1] - l[1]) / 2, s_[0] - l[0])))); print("LISTENING", rep["listening"])
# 9. edges: from every surface that people stand on, no drop of more than 0.5 m without a wall or guard: closed from the floor to 1.05 m, beside flights to 0.85 m above the tread
surf = [(0, W, 0, D, B), (3.0, W, D + TF, 18.6, B), (3.25, 4.35, D, D + TF, B)] + [(*q[1:5], q[5]) for q in LANDINGS] + [t for q in FLIGHTS for t in q.treads()] + [(0, W, 0, Y0, L), (XS, W, Y0, LOFT_Y, L), (0, W, -TF, WELL[2], 0), (XS, W, WELL[2], WELL[3], 0), (0, W, WELL[3], LIFT[2] - .1, 0), (LIFT[1], W, LIFT[2] - .1, D + TF, 0), (*BRIDGE, D + TF, 18.9, 0), (0, XS, D + TF, LANE, 0), (XS, W, 18.6, LANE, 0), (-.6, W, PAVE, -TF, 0)]
bar = [q for q in solids() if q[6] in ("structure", "wall", "glazed", "guard", "stair") or q[7].startswith("Step chest")]; drops = {}
shut = [(d["hinge"][0] - .05, d["hinge"][0] + d["w"], d["hinge"][1] - .05, d["hinge"][1] + .05) for d in DOORS if d["name"] == "Loft stair gate"]
steps = {t for q in FLIGHTS for t in q.treads()}
for x0, x1, y0, y1, z in surf:
    n__ = (x0, x1, y0, y1, z) in steps
    P_ = [(x, y, dx, dy) for y in np.arange(y0 + .05, y1, .10) for x, dx, dy in ((x0, -1, 0), (x1, 1, 0))] + [(x, y, dx, dy) for x in np.arange(x0 + .05, x1, .10) for y, dx, dy in ((y0, 0, -1), (y1, 0, 1))]
    for x, y, dx, dy in P_:
        if x + dx * .1 > W - .02 or x < .1 and z == 0 or not PAVE + .1 < y < LANE - .1 or x < -.05 or abs(x - LIFT[1]) < .01 and 14.8 < y < 15.8: continue                                        # the section plane, the ends of the model, and the lift landing, whose doors stay shut without a car
        under = max([s_[4] for s_ in surf if any(s_[0] - .001 <= x + dx * e <= s_[1] + .001 and s_[2] - .001 <= y + dy * e <= s_[3] + .001 for e in (.10, .16)) and s_[4] < z + .60] or [-99])
        if under == -99: under = max([s_[4] for s_ in surf if s_[0] <= x + dx * .32 <= s_[1] and s_[2] <= y + dy * .32 <= s_[3] and s_[4] < z + .6] or [-99])      # beyond an outer wall
        if z - under < .5: continue
        ok = all(any(q[0] - .02 < x + dx * e < q[1] + .02 and q[2] - .02 < y + dy * e < q[3] + .02 and q[4] <= z + h_ <= q[5] for q in bar for e in ((-.06, .0, .06, .12, .28) if z == L and y == 0 else (-.06, .0, .06, .12))) for h_ in ((.12, .35, .60, .85) if n__ else (.12, .35, .60, .85, 1.05)))
        if not ok: k_ = f"z {z:+.2f} x {x:.1f} y {y:.1f}"; drops[k_] = round(z - under, 2) if under > -90 else "outside"
rep["edges without guard"] = drops; print("EDGES without guard", len(drops), list(drops.items())[:12])
if drops: bad.append(f"{len(drops)} open edges, first {list(drops.items())[0]}")
# 10. members: hand estimates, simply supported, to show that sizes are plausible (kN, m; steel to 156 N/mm2, glulam to 10)
rep["members"] = {}
for n, (span, w_, b_, h_, Z_, I_, E_, lim, creep) in MEMBERS.items():              # simply supported; the same table gives the model its sizes
    st = w_ * span ** 2 / 8 / Z_ * 1000; de = 5 * w_ * span ** 4 / 384 / (E_ * I_ * 1e-2) * creep; rep["members"][n] = dict(span_m=span, load_kN_per_m=w_, stress_N_mm2=round(st, 1), limit=lim, sag_mm_with_creep=round(de * 1000, 1), sag_ratio=f"1/{round(span / de)}"); print("MEMBER", n, rep["members"][n])
    if st > lim or de > span / 250: bad.append(f"member {n}")
seats = sum(q["kind"] == "chair" for q in FURN if q["lv"] == "B") + sum(q["name"].startswith("Bar stool") for q in FURN) + 6; std = 0
g = grid("B", occupied=True); m = (GX > LANE_[1]) & (GX < 9.5) & (GY > 2.5) & (GY < 4.95) & ~g; std = float(m.sum()) * S * S; rep["capacity"] = dict(seats=seats, standing_area_m2=round(std, 1), standing_at_0_45_m2=int(std / .45)); print("CAPACITY", rep["capacity"])
rep["failures"] = bad; print("PLAN", "PASS" if not bad else "FAIL"); [print("  ", b) for b in bad]
if len(sys.argv) > 1: json.dump(rep, open(sys.argv[1], "w", encoding="utf8", newline="\n"), indent=1, ensure_ascii=False)
sys.exit(1 if bad else 0)
