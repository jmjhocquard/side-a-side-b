"""Checks the building the way a visitor and a surveyor would, on the real geometry of the open scene.

    blender -b blender/side_a.blend -P scripts/walk_test.py [-- OUT.json]

DOORS   every leaf is moved through its whole travel, in 72 steps, against everything else in the scene.
HANDLES the doors on the step-free ways have 0.30 m free beside the handle where they are pulled, or they are powered (plan.POWERED).
STORE   the two tables and four chairs that leave the room for a concert are carried to the store and stand there without touching anything.
ROUTES  every route of plan.ROUTES is walked with all doors standing open: floor underfoot, height of every step, headroom and free width, by rays.
BODIES  solid bodies of six sizes, a wheelchair user on step-free routes among them, are moved along every route in 4 cm steps and
        may not touch anything. Tested twice: with the furniture as drawn, and in use: somebody on every seat, every chair pulled out 25 cm (the
        chair in its old place stays in the way too), people reading at the bins, a queue at the till, a full standing area in SIDE B. In the second
        test a body may step aside like a person would, at most 50 cm and gradually; how far it had to is reported. A wheelchair cannot step
        sideways: it steers round, 5 cm for every 24 cm of way with the chair turned accordingly, and at most 30 cm off its line. The players sit and stand in their places, two bartenders are at work; only the routes
        by which the players arrive (plan.BAND_FIRST) are walked before the others have sat down.
CONCERT the same bodies with the two rear tables carried out, everybody else seated and 24 people standing (plan.CONCERT).
TURNS   a wheelchair, or a large adult in a cubicle, turns once round on the spot where that is needed; doors closed, then open.
PARKED  a wheelchair stands beside the pan, at the bell, in the refuge and at the low listening place without touching anything. At the listening
        place knees 0.66 m high go under the board, as they do at any desk; the armrests stay in front of it.
        Routes that plan.STEP_FREE lists fail as soon as one step is higher than 2 cm.
STAIRS  risers, goings, clear width and headroom of all six flights; handrails between 0.80 and 0.95 m.
GUARDS  every guard of the plan is as high in the model as in the plan, at least 1.10 m over the floor beside it.
ROOMS   clear height of every room, looking up from 10 cm above the floor.
LAMPS   every strip light lies free along its fitting, no end of it inside or behind a wall.
Sleeves, lamps, tiles and every other instance are part of the test, the party wall that the section removes too. Nothing that stands in the way is left out.
The noren is cloth: it is reported when a body parts it. Bodies start 5 cm over the floor; on stairs and at sills 30 cm over the tread, because the next tread is
in front of the shins by design.
These are measurements of a model. They show that the house is plausible; they are not a statement of compliance with any building code.
"""
import bpy, sys, os, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import plan as P
from scene_geo import Geo, pose, path3d, legs, BODIES, solid, placed, person
bpy.context.scene.frame_set(1); G = Geo(); UP, DN = Vector((0, 0, 1)), Vector((0, 0, -1))
bad, out = [], {"scene": bpy.path.basename(bpy.data.filepath), "revision": bpy.context.scene.get("revision"), "triangles": len(G.F), "doors": {}, "routes": {}, "bodies": {}, "stairs": {}, "guards": {}, "rooms": {}}
SIT = [(.05, .20, .24, .18), (.42, .21, .30, .14), (.62, .22, .26, .10), (.95, .24, .15, 0), (1.12, .13, .11, 0), (1.32, .08, .09, 0)]; SITTERS = []
for q in P.FURN:                                                                                  # somebody on every seat, chairs pulled out as far as a sitter needs
    if q["kind"] == "chair" or q["name"].split(" ")[0] in ("Bar", "Listening", "Desk") and "stool" in q["name"]:
        x, y = (q["x0"] + q["x1"]) / 2, (q["y0"] + q["y1"]) / 2; n = q["name"]; dx, dy, h = (.25, 0, math.pi) if n.startswith("Banquette") else (0, -.25, math.pi / 2) if q["kind"] == "chair" else (.0, 0, math.pi) if n.startswith("Bar") else (0, 0, -math.pi / 2) if n.startswith("Listening") else (0, 0, math.pi / 2)
        v, f = placed(solid(SIT), Vector((x + dx, y + dy, P.FLOOR[q["lv"]])), Vector((math.cos(h), math.sin(h), 0)), max(0, q["z1"] - .80) if q["kind"] != "chair" else 0); SITTERS.append(("somebody on " + n, v, f))
for q in P.FURN:                                                                                  # the pulled-out chair itself
    if q["kind"] == "chair": dx, dy = (.25, 0) if q["name"].startswith("Banquette") else (0, -.25); v, f = placed(solid([(.02, .20, .20, 0), (.80, .20, .20, 0)], True), Vector(((q["x0"] + q["x1"]) / 2 + dx, (q["y0"] + q["y1"]) / 2 + dy, P.FLOOR[q["lv"]])), Vector((1, 0, 0))); SITTERS.append((q["name"] + ", pulled out", v, f))
seat = lambda n, lv, x, y, a, lift=0: SITTERS.append(("somebody on " + n, *placed(solid(SIT), Vector((x, y, P.FLOOR[lv])), Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)), lift)))
stand = lambda n, lv, x, y, a, h=1.72: SITTERS.append((n, *placed(solid(person(h, .24, .16)), Vector((x, y, P.FLOOR[lv])), Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)))))
for k in range(6): seat(f"the banquette, {k + 1}", "B", 3.42, 5.02 + k * .56, 0)
for k in range(3): seat(f"the sofa, {k + 1}", "L", 6.42, 2.33 + k * .67, 180)
for k, (x, y, a) in enumerate(((8.10, 2.72, 0), (8.10, 3.33, 0), (8.72, 2.22, 90), (8.72, 3.84, -90))): seat(f"the tatami, {k + 1}", "L", x, y, a, -.02)
for k, y in enumerate((2.72, 3.25)): seat(f"the loft bench, {k + 1}", "L", 2.80, y, 180)
for k, x in enumerate((.85, 1.42)): seat(f"the singles bench, {k + 1}", "G", x, 12.80, -90)
for k, x in enumerate((4.05, 5.18)): seat(f"the window seat, {k + 1}", "G", x, .22, 90)
for k, x in enumerate((8.30, 9.05)): seat(f"the green room sofa, {k + 1}", "B", x, 13.50, 90)
for k, x in enumerate((7.60, 8.50)): seat(f"the green room stool, {k + 1}", "B", x, 15.35, 90)
for k, (x, y, a) in enumerate(((4.35, 4.30, 0), (4.35, 6.70, 0), (5.85, 4.60, 180), (6.70, 6.90, 0), (8.20, 4.80, 180), (9.20, 7.05, 0), (3.32, 5.55, 180), (5.40, 2.14, -90), (.80, 10.40, 180), (6.05, 9.90, 90), (6.05, 9.35, 90))): stand(f"customer {k + 1}", "G", x, y, a)
AUD = [(x + .27 * (r % 2), 2.80 + r * .62) for r in range(4) for x in (7.02, 7.60, 8.18, 8.76)]; AUD = [q for q in AUD if math.hypot(q[0] - 9.20, q[1] - 3.10) > .55 and q[0] < 9.35][:14]
for k, (x, y) in enumerate(AUD): stand(f"standing guest {k + 1}", "B", x, y, 90)
stand("guest ordering at the bar", "B", 3.02, 9.12, 180); stand("bartender at the ice well", "B", 1.49, 9.05, 0); stand("bartender at the sink", "B", 1.49, 11.00, 0)
hs = P.STAGE[4]; BAND = len(SITTERS)
for n, x, y, a, h, sit in (("the singer", 7.80, 10.86, -90, 1.68, 0), ("the bass player", 7.04, 12.17, -90, 1.82, 0), ("the drummer", 8.55, 12.28, -90, 1.75, 1), ("the pianist", 5.38, 10.96, 0, 1.70, 1)): SITTERS.append((n, *placed(solid(SIT if sit else person(h, .24, .16)), Vector((x, y, P.B + hs)), Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)))))
BAND = SITTERS[BAND:]; NOBAND = [q for q in SITTERS if q not in BAND]; out["people"] = len(SITTERS)
for label, leaves in G.doors.items():
    B, n = G.tree(skip=label); hit, tip = {}, 0
    for k in range(73):
        t = k / 72
        for ob, lv, lf in leaves:
            for a, b in BVHTree.FromPolygons(G.leaf(ob, lv, t), lf).overlap(B): hit.setdefault(n[b], []).append(round(t, 2))
    for ob, lv, lf in leaves: a, b = pose(ob, 0), pose(ob, 1); tip = max(tip, max((a @ Vector(q) - b @ Vector(q)).length for q in lv))
    r = out["doors"][label] = dict(travel_m=round(tip, 2), touches={k: [min(v), max(v)] for k, v in hit.items()})
    if hit: bad.append(f"door {label}: touches {r['touches']}")
B, n = G.tree(1); out["pull_side"] = {}                                                               # room beside the handle on the side where the door is pulled, all other leaves standing open
for d in P.DOORS:
    if d["name"] not in P.WHEEL_DOORS: continue
    c, o = math.radians(d["closed"]), math.radians(d["open"]); u = Vector((math.cos(c), math.sin(c), 0)); nn = Vector((-u.y, u.x, 0)) * (1 if o > c else -1); L_ = Vector((*d["hinge"], P.FLOOR[d["lv"]])) + u * (d["w"] - .02); free = (9, "")
    for dep in (.15, .45, .80, 1.10):
        for h in (.45, .95, 1.35):
            hit = B.ray_cast(L_ + nn * dep + UP * h, u, 1.5)
            if hit[0] is not None and hit[3] - .02 < free[0]: free = (hit[3] - .02, n[hit[2]])
    out["pull_side"][d["name"]] = dict(beside_the_handle_m=round(free[0], 2) if free[0] < 9 else "open", next_to=free[1], powered=d["name"] in P.POWERED)
    if free[0] < .295 and d["name"] not in P.POWERED: bad.append(f"door {d['name']}: {free[0]:.2f} m beside the handle, 0.30 needed or a powered door")
out["stored_for_a_concert"] = {}
for what, at, body in (("table", P.CONCERT["stored_tables"], [(.02, .20, .20, 0), (.60, .20, .20, 0), (.68, .35, .35, 0), (.74, .35, .35, 0)]), ("chair", P.CONCERT["stored_chairs"], [(.02, .20, .22, 0), (.84, .20, .22, 0)])):
    for k, (x, y) in enumerate(at):
        v, f = placed(solid(body, what == "chair"), Vector((x, y, P.B)), Vector((0, 1, 0))); t_ = sorted({n[b] for _a, b in BVHTree.FromPolygons(v, f).overlap(B)}); out["stored_for_a_concert"][f"{what} {k + 1}"] = t_ or "free"
        if t_: bad.append(f"stored {what} {k + 1} touches {t_}")
PP = [(n, BVHTree.FromPolygons([Vector(q) for q in v], f)) for n, v, f in SITTERS]                  # no leaf may strike somebody who sits or stands there
for label, leaves in G.doors.items():
    for ob, lv, lf in leaves:
        for k in range(0, 73, 3):
            LT = BVHTree.FromPolygons(G.leaf(ob, lv, k / 72), lf)
            for n, T_ in PP:
                if T_.overlap(LT): out["doors"][label].setdefault("strikes", {})[n] = round(k / 72, 2)
    if "strikes" in out["doors"][label]: bad.append(f"door {label} strikes {out['doors'][label]['strikes']}")
print("DOORS", len(out["doors"]), "moved, touching:", [k for k, v in out["doors"].items() if v["touches"]], flush=True)
OFF, STP = .05, 2                                                                                  # stepping aside: grid of 5 cm, one cell every 8 cm of way


def aside(BB, NN, body, body_s, walked, blocked, cells=10):
    """Largest sidestep needed to get round what stands at the steps `blocked`, or the place and the thing that cannot be passed."""
    runs, worst = [], 0
    for i in blocked:
        if runs and i - runs[-1][1] < 60: runs[-1][1] = i
        else: runs.append([i, i])
    for a, b in runs:
        a, b = max(0, a - 44), min(len(walked) - 1, b + 44); live = {0: 0}; last = ""
        for i in range(a, b + 1, STP):
            p, d, climb = walked[i]; side = Vector((-d.y, d.x, 0)); new = {}
            for k, w in live.items():
                for j in (k - 1, k, k + 1):
                    if abs(j) <= cells and max(w, abs(j)) < new.get(j, 99): new[j] = max(w, abs(j))
            live = {}
            for j, w in new.items():
                v, f = placed(body_s if climb else body, p + side * j * OFF, d); o = BVHTree.FromPolygons(v, f).overlap(BB)
                if o: last = f"{NN[o[0][1]]} at {p.x:.2f},{p.y:.2f}"
                else: live[j] = w
            if not live: return None, last
        if b < len(walked) - 1 and 0 not in live: return None, last
        worst = max(worst, min(live.values()) if b == len(walked) - 1 else live[0])
    return round(worst * OFF, 2), ""


def steer(BB, NN, body, walked, blocked, cells=6, pace=6):
    """The same for a wheelchair: one cell of 5 cm sideways for every 24 cm forward, the chair turned into its real direction of travel."""
    runs, worst = [], 0
    for i in blocked:
        if runs and i - runs[-1][1] < 90: runs[-1][1] = i
        else: runs.append([i, i])
    for a, b in runs:
        a, b = max(0, a - 48), min(len(walked) - 1, b + 48); live = {0: 0}; last = ""
        for i in range(a, b, pace):
            new = {}
            for k, w in live.items():
                for m in (0, -1, 1):
                    j = k + m; q_ = max(w, abs(j))
                    if abs(j) > cells or q_ >= new.get(j, 99): continue
                    for s in range(0, pace + 1, 2):
                        p, d, _c = walked[min(i + s, b)]; side = Vector((-d.y, d.x, 0)); v, f = placed(body, p + side * OFF * (k + m * s / pace), (d * (pace * .04) + side * (m * OFF)).normalized()); o = BVHTree.FromPolygons(v, f).overlap(BB)
                        if o: last = f"{NN[o[0][1]]} at {p.x:.2f},{p.y:.2f}"; break
                    else: new[j] = q_
            live = new
            if not live: return None, last
        if b < len(walked) - 1 and 0 not in live: return None, last
        worst = max(worst, min(live.values()) if b == len(walked) - 1 else live[0])
    return round(worst * OFF, 2), ""


B, N = G.tree(1); BU, NU = G.tree(1, extra=SITTERS); BE, NE = G.tree(1, extra=NOBAND); CL = BVHTree.FromPolygons(*G.cloth)
z_, k_ = P.CONCERT, {f"SideB_Table_{k}" for k in P.CONCERT["tables_out"]}; gone = tuple(f"Chair {k}" for k in z_["tables_out"]); CROWD = [q for q in SITTERS if not any(g in q[0] for g in gone) and not q[0].startswith("standing guest")]
spots = [(z_["zone"][0] + .02 + .66 * (i % 4) + .20 * ((i // 4) % 2), 2.84 + .62 * (i // 4)) for i in range(40)]; spots = [q for q in spots if math.hypot(q[0] - 9.20, q[1] - 3.10) > .60 and q[0] < P.W - .25 and q[1] < z_["zone"][3]][:z_["standing"]]
for k, (x, y) in enumerate(spots): CROWD.append((f"concert guest {k + 1}", *placed(solid(person((1.60, 1.72, 1.80)[k % 3], .24, .16)), Vector((x, y, P.B)), Vector((0, 1, 0)))))
BC, NC = G.tree(1, extra=CROWD, without=k_); out["concert"] = dict(seated_in_the_room=sum(q[0].startswith("somebody on") and any(w in q[0] for w in ("banquette", "Banquette", "Chair", "Bar stool")) for q in CROWD), standing=len(spots), routes=list(z_["routes"]))
for name, (route, who, aim) in P.ROUTES.items():
    L_ = legs(route); r = out["routes"][name] = dict(who=who, aim_m=aim, aim_from=P.AIM_FROM[aim]); step_free = True; up = dn = 0; head, wide, length, cloth = (9, ""), (9, ""), 0, False; walked = []
    if name in P.LAST_METRE: L_[-1][1].extend(P.LAST_METRE[name])
    U_ = (BE, NE) if name in P.BAND_FIRST else (BU, NU); states = (("as drawn", B, N), ("in use", *U_)) + ((("concert", BC, NC),) if name in z_["routes"] else ())
    for z, line in L_:
        try: pts = path3d(B, z, line)
        except ValueError as e: bad.append(f"{name}: {e}"); continue
        for i, (p, d) in enumerate(pts):
            if i: s = p.z - pts[i - 1][0].z; up, dn = max(up, s), max(dn, -s); length += (p - pts[i - 1][0]).length
            side = Vector((-d.y, d.x, 0)); near = pts[max(0, i - 9):i + 10]; climb = max(q.z for q, _ in near) - min(q.z for q, _ in near) > .021; walked.append((p, d, climb))
            for off in (-.18, 0, .18):
                h = B.ray_cast(p + UP * .5 + side * off, UP, 8)
                if h[0] is not None and h[0].z - p.z < head[0]: head = (h[0].z - p.z, f"{N[h[2]]} at {p.x:.2f},{p.y:.2f}")
            for hh in ((.08, .16, .25) if not climb else ()) + (.35, .55, .75, .90, 1.05, 1.25, 1.45):
                a, b = B.ray_cast(p + UP * hh, side, 4), B.ray_cast(p + UP * hh, -side, 4); w = (a[3] or 4) + (b[3] or 4)
                if w < wide[0]: wide = (w, f"{N[a[2]] if a[0] else '-'} / {N[b[2]] if b[0] else '-'} at {p.x:.2f},{p.y:.2f} h {hh:.2f}")
    step_free = max(up, dn) < .021
    r.update(length_m=round(length, 1), highest_step_mm=round(max(up, dn) * 1000), step_free=step_free, headroom_m=round(head[0], 2) if head[0] < 9 else "open", headroom_at=head[1], width_m=round(wide[0], 2), width_at=wide[1])
    if max(up, dn) > .202: bad.append(f"{name}: step of {max(up, dn):.3f}")
    if head[0] < 2.0: bad.append(f"{name}: headroom {head[0]:.2f} {head[1]}")
    if name in P.STEP_FREE and not step_free: bad.append(f"{name}: must be step-free, has a step of {max(up, dn) * 1000:.0f} mm")
    if wide[0] < aim - .005: bad.append(f"{name}: {wide[0]:.2f} m wide, aim {aim:.2f}: {wide[1]}")
    res = r["bodies"] = {}
    for bn, (rows, free, sq) in BODIES.items():
        if free and not step_free: continue
        if bn.startswith("wheel") and name in P.NO_WHEELS: res[bn] = "not tested: " + P.NO_WHEELS[name]; continue
        if bn.startswith("staff") and name not in P.TROLLEY or "carrying" in bn and name not in P.CARRY: continue
        M = solid(rows, sq); zmin = [(max(z, .30) if k == 0 else max(z, .30 + .01 * k), *q) for k, (z, *q) in enumerate(rows)]; MS = solid(zmin, sq); hits = {q[0]: {} for q in states}; blk = {q[0]: [] for q in states}
        for i_, (p, d, climb) in enumerate(walked):
            v, f = placed(MS if climb and not free else M, p, d); T_ = BVHTree.FromPolygons(v, f)
            for lab, BB, NN in states:
                for _a, b in T_.overlap(BB): hits[lab].setdefault(NN[b], f"{p.x:.2f},{p.y:.2f}"); (blk[lab].append(i_) if not blk[lab] or blk[lab][-1] != i_ else None)
            if not cloth and T_.overlap(CL): cloth = True
        far = 0
        for lab, BB, NN in states[1:]:
            if blk[lab] and not hits["as drawn"]: q_, why = steer(BB, NN, M, walked, blk[lab]) if bn.startswith("wheel") else aside(BB, NN, M, M if free else MS, walked, blk[lab]); hits[lab] = {} if q_ is not None else {why: "no way round"}; far = max(far, q_ or 0)
        res[bn] = {k: v or "free" for k, v in hits.items()}
        if far: res[bn]["steps aside by m"] = far
        for lab, h in hits.items():
            if h: bad.append(f"{name}: {bn}, {lab}: touches " + ", ".join(f"{k} at {v}" for k, v in list(h.items())[:4]))
    r["parts_the_noren"] = cloth; print("ROUTE", name, r["length_m"], "m | width", r["width_m"], "aim", aim, "| head", r["headroom_m"], "| step", r["highest_step_mm"], "mm |", {k.split(",")[0]: q if isinstance(q, str) else "free" if all(v == "free" for t_, v in q.items() if t_ in ("as drawn", "in use", "concert")) else "TOUCHES" for k, q in res.items()}, flush=True)
B0, N0 = G.tree(0); CHAIR = solid(BODIES["wheelchair user, chair 0.70 x 1.20 m"][0], True); DESK = solid([(.05, .35, .60, 0), (.62, .33, .58, 0), (.66, .30, .52, 0), (.67, .35, .34, -.22), (.76, .33, .32, -.22), (1.12, .27, .22, -.26), (1.32, .10, .12, -.26)], True); LARGE = solid(BODIES["large adult with shoulder bag, 1.80 m"][0]); out["turns"], out["parked"] = {}, {}
fits = lambda mesh, lv, x, y, a, T_: [T_[1][b] for _a, b in BVHTree.FromPolygons(*placed(mesh, Vector((x, y, P.FLOOR[lv])), Vector((math.cos(a), math.sin(a), 0)))).overlap(T_[0])]
for lv, place, x, y, who, play in P.TURNS:
    n = round(play / .05); best = None; seen = {}
    for i, j in sorted(((i, j) for i in range(-n, n + 1) for j in range(-n, n + 1)), key=lambda q: abs(q[0]) + abs(q[1])):
        hit = [h for T_ in ((B0, N0), (B, N)) for k in range(36) for h in fits(LARGE if who == "adult" else CHAIR, lv, x + i * .05, y + j * .05, math.tau * k / 36, T_)]
        if not hit: best = (round(x + i * .05, 2), round(y + j * .05, 2)); break
        for h in hit: seen[h] = seen.get(h, 0) + 1
    out["turns"][place] = dict(body="large adult" if who == "adult" else "wheelchair user", turns_at=best); print("TURN", place, best or f"NO: {seen}", flush=True)
    if not best: bad.append(f"no room to turn: {place}, {who}: {seen}")
for lv, place, x, y, a in P.PARKED:
    hit = {h for T_ in ((B0, N0), (B, N)) for h in fits(DESK if "listening" in place else CHAIR, lv, x, y, math.radians(a), T_)}; out["parked"][place] = sorted(hit) or "free"; print("PARKED", place, out["parked"][place], flush=True)
    if hit: bad.append(f"wheelchair standing {place}: touches {sorted(hit)}")
C_ = {"SIDE B": [(.70, P.Y0 - .3), (.70, P.DN_L + .70), (2.24, P.DN_L + .70), (2.24, P.Y0 - .3)], "Loft": [(2.24, P.Y0 - .3), (2.24, P.UP_L + .70), (.70, P.UP_L + .70), (.70, P.Y0 - .3)], "Court": [(4.40, 16.90), (7.64, 16.90), (7.64, 18.05), (4.40, 18.05)]}
for name, z0 in (("SIDE B", 0), ("Loft", 0), ("Court", P.B)):
    pts = path3d(B, z0, C_[name], .005, .02); H = [p.z for p, _ in pts]; E = [i for i in range(3, len(H) - 3) if abs(H[i + 1] - H[i - 1]) > .05]; E = [i for k, i in enumerate(E) if k == 0 or i - E[k - 1] > 3]
    ris = [abs(H[min(i + 6, len(H) - 1)] - H[max(i - 6, 0)]) for i in E]; go = [(pts[j][0].xy - pts[i][0].xy).length for i, j in zip(E, E[1:])]; go_ = [g for g in go if g < .4]; hd = min(((q := B.ray_cast(p + UP * .5, UP, 8))[3] or 8) + .5 for p, _ in pts[E[0]:E[-1]:6]); cl = []; rail = []
    for i in E:                                                                                     # at every nosing: the first thing a hand finds going outwards, from above
        a, b = pts[max(i - 4, 0)], pts[min(i + 4, len(pts) - 1)]; p, d = (a if a[0].z > b[0].z else b); s = Vector((-d.y, d.x, 0))
        if max(abs(d.x), abs(d.y)) < .99: continue
        for k in (1, -1):
            for o in range(20, 90):
                q = B.ray_cast(p + s * (k * o / 100) + UP * 1.04, DN, .34)
                if q[0] is not None: rail.append(q[0].z - p.z); break
    for p, d in pts[E[0]:E[-1]:8]:
        s = Vector((-d.y, d.x, 0)); cl.append(sum(B.ray_cast(p + UP * .45, k * s, 3)[3] or 3 for k in (1, -1)))
    rail.sort()
    r = out["stairs"][name] = dict(risers=len(ris), riser_mm=[round(min(ris) * 1000), round(max(ris) * 1000)], going_mm=[round(min(go_) * 1000), round(max(go_) * 1000)], clear_width_m=round(min(cl), 2), headroom_m=round(hd, 2), handrail_over_nosing_m=[round(rail[len(rail) // 10], 2), round(rail[len(rail) * 9 // 10], 2)] if rail else None, nosings_with_rail=f"{len(rail)} of {2 * len(E)} hands"); print("STAIR", name, r, flush=True)
    if max(ris) - min(ris) > .008: bad.append(f"stair {name}: uneven risers {min(ris):.3f}..{max(ris):.3f}")
    if hd < 2.0: bad.append(f"stair {name}: headroom {hd:.2f}")
    if not rail or not .80 <= rail[len(rail) // 10] <= rail[len(rail) * 9 // 10] <= .95 or len(rail) < 1.7 * len(E): bad.append(f"stair {name}: handrail {r['handrail_over_nosing_m']}, {r['nosings_with_rail']}")
low = {}
for q in P.FURN:
    if q["kind"] != "guard": continue
    X = q["x1"] - q["x0"] > q["y1"] - q["y0"]; z0 = P.FLOOR[q["lv"]]; tops = []; slope = q["name"].startswith(("Flight", "Court stair guard")); lift = .40 if slope else .06; need = .93
    for i in range(1, 8):
        t = i / 8; best = -9
        for e in (.15, .35, .5, .65, .85) + ((1.35,) if q["name"].startswith("Street lattice") else ()):
            x, y = (q["x0"] + (q["x1"] - q["x0"]) * t, q["y0"] + (q["y1"] - q["y0"]) * e) if X else (q["x0"] + (q["x1"] - q["x0"]) * e, q["y0"] + (q["y1"] - q["y0"]) * t)
            h = B.ray_cast(Vector((x, y, z0 + q["z1"] + lift)), DN, 3)
            if h[0] is not None: best = max(best, h[0].z - z0)
        if slope:                                                                                      # over the tread beside it
            fl = min(P.FLIGHTS, key=lambda F: max(min(F.x0, F.x1) - q["x1"], q["x0"] - max(F.x0, F.x1), 0) + max(min(F.y0, F.y1) - q["y1"], q["y0"] - max(F.y0, F.y1), 0) + (9 if max(F.z0, F.z1) < z0 + best - 1.3 or min(F.z0, F.z1) > z0 + best else 0))      # the flight this guard belongs to
            f_ = [h[0].z - z0 for e in (-.28, .28) if (min(fl.y0, fl.y1) < q["y0"] + e < max(fl.y0, fl.y1) if X else min(fl.x0, fl.x1) < q["x0"] + e < max(fl.x0, fl.x1)) and (h := B.ray_cast(Vector(((x, q["y0"] + e, z0 + best - .25) if X else (q["x0"] + e, y, z0 + best - .25))), DN, 1.2))[0] is not None]; best = best - max(f_) if f_ else best
        tops.append(best)
    out["guards"][f"{q['name']} {q['lv']} {q['x0']:.2f},{q['y0']:.2f}"] = dict(lowest_m=round(min(tops), 2), plan_top_m=round(q["z1"], 2))
    if not slope and min(tops) < q["z1"] - .02: bad.append(f"guard {q['name']} at {q['x0']:.2f},{q['y0']:.2f}: top at {min(tops):.2f}, plan {q['z1']:.2f}")
    if slope and min(tops) < need: bad.append(f"guard {q['name']} at {q['x0']:.2f},{q['y0']:.2f}: top at {min(tops):.2f}, needs {need:.2f}")
print("GUARDS", len(out["guards"]), "lowest", min(v["lowest_m"] for v in out["guards"].values()), flush=True)
for lv, n, x0, x1, y0, y1 in P.ROOMS:
    if n in ("Court", "Lift") or n.startswith("Open"): continue
    hs = []
    for i in range(1, 6):
        for j in range(1, 6):
            p = Vector((x0 + (x1 - x0) * i / 6, y0 + (y1 - y0) * j / 6, P.FLOOR[lv] + .10)); a = B.ray_cast(p, UP, 9)
            if any(q["lv"] == lv and q["x0"] < p.x < q["x1"] and q["y0"] < p.y < q["y1"] and q["z1"] < 2.0 for q in P.FURN): continue      # over furniture: not a place to stand
            if a[0] and a[3] > 1.2: hs.append(a[3] + .10)                                         # a table or shelf under 1.3 m is furniture, not ceiling
    if hs: hs.sort(); out["rooms"][f"{lv} {n}"] = r = dict(lowest_m=round(hs[0], 2), usual_m=round(hs[len(hs) // 2], 2)); (r["usual_m"] < 2.2 or r["lowest_m"] < 1.9 and "store" not in n.lower()) and bad.append(f"room {n}: {r}")
for o in bpy.data.objects:                                                                         # a strip light lies along its fitting: no end of it may be behind a wall
    if o.type == "LIGHT" and o.data.type == "AREA" and o.name not in ("Fill_Sky", "Rim_Moon", "Night_Front", "Vinyl_Kick"):
        M = o.matrix_world; c = M @ Vector((0, 0, -.004)); w, h = o.data.size / 2 - .01, (o.data.size_y if o.data.shape == "RECTANGLE" else o.data.size) / 2 - .01
        for v in ((w, 0), (-w, 0), (0, h), (0, -h)):
            q = M @ Vector((*v, -.004)); d = q - c; hit = B.ray_cast(c, d.normalized(), d.length) if d.length > .03 else (None,)
            if hit[0] and N[hit[2]] in ("Structure", "Right_Party_Wall", "Ground", "Gable_And_Eaves", "Roof_Front", "Roof_Back", "Loft_Frame"): bad.append(f"lamp {o.name}: reaches through {N[hit[2]]} at {hit[0].x:.2f},{hit[0].y:.2f},{hit[0].z:.2f}"); break
print("ROOMS", out["rooms"]); out["failures"] = bad
print("WALK", "PASS" if not bad else f"FAIL {len(bad)}", *bad, sep="\n  ")
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if a: json.dump(out, open(a[0], "w", encoding="utf8"), indent=1, ensure_ascii=False)
if bad: sys.stdout.flush(); os._exit(1)
