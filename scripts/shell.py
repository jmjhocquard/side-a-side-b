"""The building itself: walls, slabs, floors, stairs, loft, glazing, guards, ducts, doors. Every size comes from plan.py, so the model is the drawing."""
from props import *
import plan as P
import numpy as np

W, D, XS, XR, BF, LF = P.W, P.D, P.XS, P.XR, P.B, P.L          # BF, LF: finished floors of SIDE B and of the loft
FIN = .02                                                      # floor finish laid on the slab

# ------------------------------------------------------------------ which finish a wall shows in which room
SERVICE = ("Corridor", "Stock room", "Staff lobby", "Lift", "Drinks store", "Backstage")
WALLS = {**{n: "service" for n in SERVICE}, "Entrance hall": "plaster", "Record shop": "plaster", "Checkout": "plaster", "Singles": "plaster", "Library": "paper_white", "Listening room": "paper_white", "Open to the shop": "plaster", "Staff WC": "tile_sage", "Accessible WC": "tile_sage",
         "Washroom": "tile_sage", "WC 1": "tile_sage", "WC 2": "tile_sage", "Arrival": "venue", "Sound lobby": "venue", "Selector": "venue", "Standing room": "venue", "Listening bar and venue": "venue", "Bar": "venue", "Stage": "venue", "Green room": "sage_room", "Court": "concrete"}
WHITE_CEIL = SERVICE + ("Staff WC", "Green room", "Washroom", "WC 1", "WC 2", "Accessible WC")


def room_at(lv, x, y):
    best = None
    for l, n, a, b, p, q in P.ROOMS:
        if l == lv and a - .16 <= x <= b + .16 and p - .16 <= y <= q + .16:
            s = max(a - x, x - b, p - y, y - q)
            if best is None or s < best[0]: best = (s, n)
    return best[1] if best else None


def level_of(z): return "B" if z < -.10 else "G" if z < LF - .10 else "L"


def skin(kind, c, n, ax, sg):
    """Finish of a face: c = centre of the solid cell, n = centre of the empty cell in front of it."""
    x, y, z = n; DR = D + P.TF
    if ax == 0 and sg > 0 and x > W: return "terra"                                              # the section plane
    if kind == "beam" and z < 0: return "ceiling_dark" if y > P.Y0 or x > XR else "service"
    if z < BF - .05: return "terra"
    if y < -P.TR + .001 and z < 0 and ax == 1: return "terra"
    if x < -P.TW: return "render_out" if z > -.3 else "terra"
    if y > DR - .001:                                                                            # court and rear elevation
        if z < 0: return "court_white" if ax != 2 else "concrete"                                 # limewashed, to bring daylight down
        return "render_out" if ax == 1 else "concrete"
    if y < -P.TF + .001: return "sage" if z > 0 else "concrete"
    if z > P.FLAT + .2 and y > 8.9: return "render_out" if ax != 2 else "gravel"
    if ax == 2:
        lv = level_of(z)
        return "concrete" if sg > 0 else "render_out" if y > D else "service" if room_at(lv, x, y) in WHITE_CEIL else {"B": "ceiling_dark", "G": "plaster", "L": "paper_white"}[lv]
    if ax == 0 and sg > 0 and x < P.SW and P.Y0 <= y < 8.45: return "stair_yellow"               # one tall yellow wall through all three floors
    if -P.TW <= x < XS and P.Y0 < y < P.WELL[3] + .02 and z < LF: return "venue" if z < -P.SLAB else "plaster"
    return WALLS.get(room_at(level_of(z), x, y), "plaster")


class Solid:
    """Union of boxes on one non-uniform grid. Only faces between filled and empty cells are made: no overlaps, no hidden faces, no seams."""
    def __init__(s): s.add_, s.cut_ = [], []
    def add(s, *q, k="wall"): s.add_.append((q, k))
    def cut(s, *q): s.cut_.append(q)

    def mesh(s, g, matfn, extra=((), (), ())):
        A = [np.array(sorted({round(q[a * 2 + e], 4) for q, _ in s.add_ for e in (0, 1)} | {round(q[a * 2 + e], 4) for q in s.cut_ for e in (0, 1)} | set(extra[a]))) for a in range(3)]
        N = [len(q) - 1 for q in A]; F = np.zeros(N, np.int16); kinds = []; n = 0
        ix = lambda q: tuple(slice(int(np.argmin(abs(A[a] - round(q[a * 2], 4)))), int(np.argmin(abs(A[a] - round(q[a * 2 + 1], 4))))) for a in range(3))
        for q, k in s.add_:
            if k not in kinds: kinds.append(k)
            v = F[ix(q)]; v[v == 0] = kinds.index(k) + 1
        for q in s.cut_: F[ix(q)] = 0
        mid = [(q[1:] + q[:-1]) / 2 for q in A]
        for ax in range(3):
            b, d = [(1, 2), (2, 0), (0, 1)][ax]
            for sg in (-1, 1):
                pad = [(0, 0)] * 3; pad[ax] = (1, 1); E = np.pad(F, pad); sl = [slice(None)] * 3; sl[ax] = slice(2, None) if sg > 0 else slice(0, -2); face = (F > 0) & (E[tuple(sl)] == 0)
                for lay in range(N[ax]):                                                         # merge faces with the same finish into rectangles, layer by layer
                    take = [slice(None)] * 3; take[ax] = lay; m2, f2 = face[tuple(take)], F[tuple(take)]
                    if not m2.any(): continue
                    if ax == 1: m2, f2 = m2.T, f2.T
                    name = np.empty(m2.shape, object)
                    for i, j in zip(*np.nonzero(m2)):
                        c = [0, 0, 0]; c[ax], c[b], c[d] = mid[ax][lay], mid[b][i], mid[d][j]; nb = list(c); k_ = lay + sg; nb[ax] = mid[ax][k_] if 0 <= k_ < N[ax] else A[ax][-1 if sg > 0 else 0] + sg * .5; name[i, j] = matfn(kinds[f2[i, j] - 1], c, nb, ax, sg)
                    done = ~m2
                    for i in range(m2.shape[0]):
                        for j in range(m2.shape[1]):
                            if done[i, j]: continue
                            nm, j1, i1 = name[i, j], j, i
                            while j1 + 1 < m2.shape[1] and not done[i, j1 + 1] and name[i, j1 + 1] == nm: j1 += 1
                            while i1 + 1 < m2.shape[0] and all(not done[i1 + 1, q] and name[i1 + 1, q] == nm for q in range(j, j1 + 1)): i1 += 1
                            done[i:i1 + 1, j:j1 + 1] = True
                            if nm is None: continue
                            pt = [0, 0, 0]; pt[ax] = float(A[ax][lay + (sg > 0)]); vs, uv = [], []
                            for u, w in ((i, j), (i1 + 1, j), (i1 + 1, j1 + 1), (i, j1 + 1))[::sg]: pt[b], pt[d] = float(A[b][u]), float(A[d][w]); vs.append(tuple(pt)); uv.append((pt[b], pt[d]))
                            g.add(vs, [[0, 1, 2, 3]], nm, None, uv, False, .5); n += 1
        return n


SKIP = ("Gable wall", "column")                                                                  # drawn separately: follows the roof slope, or is timber or steel
def solid(name, matfn=skin, col_=C_SHELL):
    S = Solid()
    for x0, x1, y0, y1, z0, z1, kind, nm in P.solids():
        if kind not in ("structure", "wall") or nm in SKIP or nm in P.TO_ROOF and z0 > P.EAVE - .01: continue
        if nm in ("Ground slab", "SIDE B floor slab") and y0 < D: z1 -= FIN                      # room for the floor finish
        elif abs(z0) < 1e-6 and y0 < D + .1 or abs(z0 - BF) < 1e-6 and y0 < D + .1: z0 -= FIN
        S.add(x0, x1, y0, y1, z0, z1, k="beam" if "beam" in nm else kind)
    for q in CUTS: S.cut(*q)
    g = G(1); n = S.mesh(g, matfn); print("SOLID", name, n, "faces"); return g.obj(name, col_)


CUTS = []                                                                                         # recesses added by other parts of the generator, before build() runs


# ------------------------------------------------------------------ floors
def lay(g, q, z, mat, axis="y", w=.12, th=FIN, joint=.0015, run=(1.2, 2.4), bevel=.002):
    """Boards of width w over the rectangle q, with staggered end joints. Walls simply stand on them."""
    a, b = (0, 2) if axis == "y" else (2, 0); n = max(1, round((q[a + 1] - q[a]) / w)); w = (q[a + 1] - q[a]) / n
    if WEB: s_ = g.rnd.getstate(); g.span(*q, z - .0040, z - .0022, mat, 0, 0.0); g.rnd.setstate(s_)                                # the browser shows joints as darker wood instead of a gap down to the slab
    for k in range(n):
        x, s0 = q[a] + k * w, q[b] - g.rnd.uniform(0, run[0])
        while s0 < q[b + 1] - .01:
            s1 = s0 + g.rnd.uniform(*run); p0, p1 = max(s0, q[b]), min(s1, q[b + 1]); s0 = s1
            if p1 - p0 < .03: continue
            t = (x + joint, x + w - joint, p0 + joint, p1 - joint); g.span(*(t if axis == "y" else (*t[2:], *t[:2])), z - th, z, mat, bevel)


def tiles_(g, q, z, mat, s=.30, th=FIN, joint=.0022, off=(0, 0)):
    nx, ny = max(1, round((q[1] - q[0]) / s)), max(1, round((q[3] - q[2]) / s)); a, b = (q[1] - q[0]) / nx, (q[3] - q[2]) / ny
    for i in range(nx):
        for j in range(ny): g.span(q[0] + i * a + joint, q[0] + (i + 1) * a - joint, q[2] + j * b + joint, q[2] + (j + 1) * b - joint, z - th, z, mat, .0015)


def sheet(g, q, z, mat, th=FIN): g.span(*q, z - th, z, mat, 0)


# ------------------------------------------------------------------ stairs
def flight(g, F, tread, riser, body, waist=.17, base=None, over=.022, board=.035, nosing="brass", right=0):
    """Sawtooth body with separate treads. base: height the body is filled down to (None = open underside at `waist`);
    right: width along the high edge where the treads rest on something else."""
    n, r, go = F.n, F.riser, F.going; ax = F.axis; s0, s1 = (F.y0, F.y1) if ax == "y" else (F.x0, F.x1); sg = 1 if s1 > s0 else -1; a, b = (min(F.x0, F.x1), max(F.x0, F.x1)) if ax == "y" else (F.y0, F.y1)
    U = lambda t: s0 + sg * t; pr = [(0, F.z0)]
    for k in range(n - 1): z = F.z0 + r * (k + 1) - board; pr += [(k * go, z), ((k + 1) * go, z)]
    end = (n - 1) * go; sl = r / go
    pr += [(end, base)] if base is not None else [(end, F.z0 + end * sl - waist), (waist / sl if waist / sl < end else end, F.z0)]
    pr = [q for i, q in enumerate(pr) if i == 0 or math.dist(q, pr[i - 1]) > 1e-4]
    pts = [(U(t), z) for t, z in pr]; pts = pts[::-1] if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1])) < 0 else pts
    if base is not None: pts = [(u, max(z, base)) for u, z in pts]
    g.prism(pts, b - a - .004 - right, body, (T(a + .002) @ M_yz) if ax == "y" else (T(0, a + .002, 0) @ M_xz(b - a - .004)))
    for k in range(n - 1):
        z = F.z0 + r * (k + 1); q0, q1 = sorted((U(k * go - over), U((k + 1) * go))); q = (a + .004, b - .004, q0, q1) if ax == "y" else (q0, q1, a + .004, b - .004); g.grain = 0 if ax == "y" else 1; g.span(*q, z - board, z, tread, .004)
        e0, e1 = sorted((U(k * go - over - .0015), U(k * go - over + .028))); q = (a + .03, b - .03, e0, e1) if ax == "y" else (e0, e1, a + .03, b - .03)
        if nosing: g.span(*q, z - .008, z + .0015, nosing, 0)
        if riser: e0, e1 = sorted((U(k * go - .012), U(k * go - .001))); q = (a + .004, b - .004, e0, e1) if ax == "y" else (e0, e1, a + .004, b - .004); g.span(*q, z - r + .001, z - board, riser, 0)
    g.grain = None


def nose(F): return lambda t: F.z0 + F.riser + t * F.riser / F.going                              # height of the nosing line, t metres from the first riser


def handrail(g, F, off, mat="walnut", h=P.RAIL, ext=.28, foot=None, r=.019, wall=0, brackets=True):
    """Rail along a flight at constant height over the nosings, running on level at both ends. off: position across the flight; wall: side of the brackets (-1, 1)."""
    s0, s1 = (F.y0, F.y1) if F.axis == "y" else (F.x0, F.x1); sg = 1 if s1 > s0 else -1; L_ = abs(s1 - s0); nz = nose(F)
    P3 = lambda t, z: (off, s0 + sg * t, z) if F.axis == "y" else (s0 + sg * t, off, z)
    pts = [P3(-(ext if foot is None else foot), F.z0 + F.riser * .4 + h)] + [P3(t, nz(t) + h) for t in [i * L_ / 8 for i in range(9)]] + [P3(L_ + ext, nz(L_) + h)]; g.tube(pts, r, mat, 22)
    if brackets and wall:
        for t in (.25, L_ / 2, L_ - .25):
            p = Vector(P3(t, nz(t) + h)); w_ = Vector((wall * .05, 0, 0)) if F.axis == "y" else Vector((0, wall * .05, 0)); g.tube([p - Vector((0, 0, r)), p - Vector((0, 0, .055)), p + w_ - Vector((0, 0, .075))], .006, "brass", 8)


# ------------------------------------------------------------------ thin black rods under a timber rail: the stair stays visible through its guards
def rods(g, axis, at, a, b, bottom, top, mat="iron", r=.006, gap=.105, cap="mid", capw=.055, foot=True, mids=()):
    n = max(1, math.ceil((b - a) / gap)); p = (b - a) / n; P3 = lambda t, z: (t, at, z) if axis == "x" else (at, t, z)
    for i in range(n + 1): t = min(max(a + p * i, a + .012), b - .012); g.tube([P3(t, bottom(t)), P3(t, top(t) - .012)], r * (1.6 if i in (0, n) else 1), mat, 8)
    ts = [a + (b - a) * i / 12 for i in range(13)] if abs(top(a) + top(b) - 2 * top((a + b) / 2)) > .01 or abs(bottom(a) + bottom(b) - 2 * bottom((a + b) / 2)) > .01 else [a, b]
    for fn, k in [(top, 1)] + ([(bottom, 0)] if foot else []) + [((lambda t, m=m: bottom(t) + (top(t) - bottom(t)) * m), 0) for m in mids]:
        for t0, t1 in zip(ts, ts[1:]):
            p0, p1 = Vector(P3(t0, fn(t0))), Vector(P3(t1, fn(t1))); d_ = p1 - p0; ang = math.degrees(math.atan2(d_.z, math.hypot(d_.x, d_.y))); h = .034 if k else .010; w = capw if k else .032
            g.box((p0 + p1) / 2, (d_.length + .003, w, h) if axis == "x" else (w, d_.length + .003, h), cap if k else mat, .006 if k else .001, R(-ang, "Y") if axis == "x" else R(ang, "X"))


# ------------------------------------------------------------------ slats and glazing
def slats(g, axis, at, a, b, bottom, top, mat="pale", w=.028, d=.040, gap=.092, cap="mid", foot=None, capw=.060):
    """Upright battens between the lines bottom(t) and top(t); the clear gap stays under 10 cm."""
    n = max(1, round((b - a) / (w + gap))); p = (b - a) / n
    for i in range(n):
        t = a + p * (i + .5); z0, z1 = bottom(t), top(t); q = (t - w / 2, t + w / 2, at - d / 2, at + d / 2); q = q if axis == "x" else (*q[2:], *q[:2]); g.span(*q, z0, z1, mat, .002)
    P3 = lambda t, z: (t, at, z) if axis == "x" else (at, t, z)
    for fn, m in ((top, cap), (bottom, foot)):
        if not m: continue
        ts = [a + (b - a) * i / 12 for i in range(13)] if abs(fn(a) + fn(b) - 2 * fn((a + b) / 2)) > .01 else [a, b]
        for t0, t1 in zip(ts, ts[1:]):
            p0, p1 = Vector(P3(t0, fn(t0))), Vector(P3(t1, fn(t1))); d_ = p1 - p0; ang = math.degrees(math.atan2(d_.z, d_.length if d_.z == 0 else math.hypot(d_.x, d_.y)))
            g.box((p0 + p1) / 2, (d_.length + .004, capw, .032) if axis == "x" else (capw, d_.length + .004, .032), m, .004, R(-ang, "Y") if axis == "x" else R(ang, "X"))


def glazing(g, axis, at, a, b, z0, top, posts=1.05, rails=(), frame="mid", d=.06, w=.045, solid_to=None, solid_mat=None, glass_="glass", gaps=()):
    """Timber-framed fixed glazing between a and b, from z0 up to the line top(t). gaps: [(t0, t1, head)] door openings."""
    B3 = lambda t0, t1, z_a, z_b, m, dd=d, bv=.003: g.span(*((t0, t1, at - dd / 2, at + dd / 2) if axis == "x" else (at - dd / 2, at + dd / 2, t0, t1)), z_a, z_b, m, bv)
    n = max(1, round((b - a) / posts)); T_ = sorted({a + (b - a) * i / n for i in range(n + 1)} | {q for g_ in gaps for q in g_[:2]}); T_ = [t for t in T_ if not any(g_[0] + .02 < t < g_[1] - .02 for g_ in gaps)]
    for t in T_: tt = min(max(t, a + w / 2), b - w / 2); B3(tt - w / 2, tt + w / 2, z0, min(top(tt - w / 2), top(tt + w / 2)), frame)
    for t0, t1 in zip(T_, T_[1:]):
        gp = next((q for q in gaps if q[0] <= t0 + .03 and q[1] >= t1 - .03), None); zb = z0 if not gp else gp[2]; L_ = [zb] + [r for r in rails if r > zb + .05]
        for r_ in L_: B3(t0 + w / 2, t1 - w / 2, r_, r_ + (.09 if r_ == z0 else w), frame)
        if solid_to and not gp: B3(t0 + w / 2, t1 - w / 2, z0 + .09, solid_to, solid_mat, .030)
        zz = [t0 + (t1 - t0) * i / 4 for i in range(5)]; c0 = (solid_to if solid_to and not gp else zb + .04)
        if axis == "x": vs = [(t, at, c0) for t in zz] + [(t, at, top(t) - .02) for t in zz]
        else: vs = [(at, t, c0) for t in zz] + [(at, t, top(t) - .02) for t in zz]
        g.add(vs, [[i, i + 1, i + 6, i + 5] for i in range(4)], glass_, None, None, False)
    m_ = 14; ts = [a + (b - a) * i / m_ for i in range(m_ + 1)] if axis == "y" else [a, b]
    for t0, t1 in zip(ts, ts[1:]):
        if axis == "x": B3(t0, t1, top(t0) - w, top(t0) - .002, frame)
        else: p0, p1 = Vector((at, t0, top(t0) - w / 2)), Vector((at, t1, top(t1) - w / 2)); g.box((p0 + p1) / 2, (d, (p1 - p0).length + .004, w), frame, .002, R(math.degrees(math.atan2(p1.z - p0.z, t1 - t0)), "X"))


# ------------------------------------------------------------------ doors: leaves drawn in place at their closed position, moved by the data in plan.DOORS
DOOR_AT = {"public": 1, "staff": 0}


INS = [.0, .0, .0]                                            # what the lining takes from a leaf: hinge side, lock side, head


def hang(d, draw, at=None, col_=C_BOH, sub=None):
    """draw(g, width, height) draws a leaf along +X from the hinge (or from its left edge), facing -Y, bottom at z 0."""
    at = DOOR_AT[d["use"]] if at is None else at; z = P.FLOOR[d["lv"]]; g = G(seed(d["name"])); lobby = d["name"].startswith("Sound lobby, "); INS[:] = (.0, .0, .0) if d["kind"] == "slide" else (.036, .003, .012) if lobby else (.025, .025, .014)
    if d["kind"] == "swing":
        draw(g, d["w"], d["h"]); hx, hy = d["hinge"]; a, b = d["closed"], d["open"]
        return door(g, "Door_" + d["name"].replace(" ", "_").replace(",", ""), col_, d["name"], lambda t: ((hx, hy, z), (0, 0, math.radians(a + (b - a) * t))), at)
    x0, x1, y0, y1 = d["rect"]; mx, my = d["move"]; X = x1 - x0 > y1 - y0; draw(g, max(x1 - x0, y1 - y0), d["h"]); o = (x0, (y0 + y1) / 2) if X else ((x0 + x1) / 2, y0); rz = 0 if X else math.pi / 2
    return door(g, "Door_" + d["name"].replace(" ", "_").replace(",", ""), col_, d["name"], lambda t: ((o[0] + mx * t, o[1] + my * t, z), (0, 0, rz)), at)


def leaf(mat, th=.040, glass_=None, pull="brass", kick=None, sign=None, louvre=False, back=None, lift=.008):
    """Flush or glazed door leaf with a lever on both faces."""
    def draw(g, w, h):
        y0, y1 = -th / 2, th / 2; a0, a1 = .004 + INS[0], w - .004 - INS[1]; z0 = lift; z1 = h - .012 - INS[2]
        if glass_:                                                            # glass_: (margin, sill, head)
            m, a, b = glass_; b = b if b > 0 else z1 + b
            for q in ((a0, m, z0, z1), (w - m, a1, z0, z1), (m, w - m, z0, a), (m, w - m, b, z1)): g.span(q[0], q[1], y0, y1, q[2], q[3], mat, .003)
            g.span(m - .002, w - m + .002, -.003, .003, a - .002, b + .002, "glass", 0)
        else: g.span(a0, a1, y0, y1, z0, z1, mat, .003)
        if louvre:
            for k in range(7): g.box((w / 2, 0, .22 + k * .032), (w * .55, th + .006, .010), "iron", .002, R(18, "X"))
        if kick: [g.span(.03, w - .03, s * (th / 2 + .001) - .001, s * (th / 2 + .001) + .001, .03, .23, kick, 0) for s in (-1, 1)]
        for s in (-1, 1):
            xh = a1 - .058; pull_ = back if back and s < 0 else pull
            if pull_ == "bar": g.tube([(xh, s * th / 2, .82), (xh, s * (th / 2 + .045), .84), (xh, s * (th / 2 + .045), 1.36), (xh, s * th / 2, 1.38)], .010, "brass", 10)
            elif pull_ == "flush": g.box((xh, s * (th / 2 + .0008), 1.02), (.034, .0016, .15), "brass", 0); g.box((xh, s * (th / 2 + .0018), 1.02), (.020, .0010, .12), "slot", 0)
            elif pull_: g.cyl((xh, s * th / 2 - (.006 if s < 0 else 0), 1.02), .022, .006, pull, 20, axis="Y"); g.tube([(xh, s * th / 2, 1.02), (xh, s * (th / 2 + .042), 1.02), (xh - .11, s * (th / 2 + .046), 1.02)], .008, pull, 10)
        if sign: sign(g, w, h, y0)
    return draw


def door_named(n): return next(d for d in P.DOORS if d["name"] == n)


def frame(g, axis, at0, at1, a, b, z, h, mat="mid", w=.05, proud=.012, sill=None, flush=0):
    """Lining of an opening from a to b in a wall that is at0 .. at1 thick. flush -1 / 1: no trim on the low / high face, where a sliding leaf passes."""
    p0, p1 = at0 - proud * (flush != -1), at1 + proud * (flush != 1); S_ = lambda q: q if axis == "x" else (*q[2:4], *q[:2], *q[4:])
    for q in ((a - .002, a + .022, p0, p1, z, z + h), (b - .022, b + .002, p0, p1, z, z + h), (a + .022, b - .022, p0, p1, z + h - .022, z + h + .002)): g.span(*S_(q), mat, .002)
    for f0, f1 in [q for s, q in ((-1, (p0 - .010, p0 + .004)), (1, (p1 - .004, p1 + .010))) if s != flush]:
        for q in ((a - w, a + .004, f0, f1, z, z + h + w), (b - .004, b + w, f0, f1, z, z + h + w), (a + .004, b - .004, f0, f1, z + h - .004, z + h + w)): g.span(*S_(q), mat, .003)
    if sill: g.span(*S_((a, b, at0 + .01, at1 - .01, z - .004, z + .004)), sill, .001)


# ================================================================== the parts of the building
FLOORS = {                                        # level: [(kind, material, (x0, x1, y0, y1), option)]
    "G": [("tile", "doma", (0, XR, 0, 4.40), .60), ("tile", "doma", (0, XR, 8.32, 13.05), .60), ("board", "pale", (XR, W, 0, 13.05), "y"), ("board", "pale", (XS, XR, 4.40, 8.32), "y"), ("sheet", "epoxy", (0, W, 13.05, 14.35), None), ("sheet", "epoxy", (1.60, W, 14.35, D), None)],
    "B": [("tile", "floor_tile", (0, XR, 0, 2.95), .15), ("tile", "floor_tile", (XR, 5.20, 0, 2.40), .15), ("board", "boards", (5.20, W, 0, 2.40), "y"), ("board", "boards", (0, XR, 2.95, 4.40), "y"), ("board", "boards", (XR, W, 2.40, 4.40), "y"), ("board", "boards", (XR, W, 4.40, 12.95), "y"), ("sheet", "epoxy", (0, XR, 4.40, 8.45), None), ("sheet", "epoxy", (0, XR, 8.45, 12.95), None), ("sheet", "epoxy", (0, W, 12.95, D), None)],
    "L": [("board", "pale", (0, XS, 0, P.Y0), "x"), ("board", "pale", (XS, W, 0, P.LOFT_Y), "x")]}


def floors():
    for lv, rows in FLOORS.items():
        g = G(20 + ord(lv)); z = P.FLOOR[lv]
        for kind, mat, q, opt in rows:
            if kind == "tile": tiles_(g, q, z, mat, opt)
            elif kind == "board": lay(g, q, z, mat, opt, .125 if lv != "L" else .15, joint=.0015 if lv != "L" else .0024)
            else: sheet(g, q, z, mat)
            if q[1] >= W and lv != "L": g.add([(W + .001, y_, z_) for y_, z_ in ((q[2], z - FIN), (q[3], z - FIN), (q[3], z), (q[2], z))], [[0, 1, 2, 3]], "terra", None, None, False)
        if lv == "B":                                                                            # thresholds of the wet rooms, matwell inside the lobby
            for x0, x1, y0, y1 in ((.12, .97, 2.90, 3.00), (3.24, 4.24, 2.35, 2.45)): g.span(x0, x1, y0 + .02, y1 - .02, z - .002, z + .006, "brass", .001)
        if lv == "G":
            g.span(.55, 3.05, .10, 1.30, z - .001, z + .003, "iron", 0); [g.span(.58 + k * .049, .615 + k * .049, .13, 1.27, z + .001, z + .008, "coir", .001) for k in range(50)]     # mat, one stride and a half deep
            g.span(.90, 2.70, -.20, .0, -.012, .004, "stone", .004); g.span(3.25, 4.45, D, D + P.TF, -.006, .006, "steel", .002)
        g.obj({"G": "Floor_SIDE_A", "B": "Floor_SIDE_B", "L": "Floor_Loft"}[lv], C_SHELL)


def gable():
    """Party wall above the plates, the partition of the listening room under the roof, eaves blocking."""
    g = G(31); RU = lambda y: max(P.roof_z(y) + .078, P.EAVE + .004)                              # up to the roof boards, between the rafters; at the eaves never below the wall it stands on
    pts = [(-P.TF, P.EAVE), (8.90, P.EAVE), (8.90, RU(8.90)), (P.RIDGE_Y, RU(P.RIDGE_Y)), (-P.TF, RU(-P.TF))]
    g.prism(pts, P.TW - .012, "render_out", T(-P.TW) @ M_yz); zr = RU(P.RIDGE_Y)
    for m, q in (("paper_white", [(-P.TF, P.EAVE), (P.Y0, P.EAVE), (P.Y0, RU(P.Y0)), (P.RIDGE_Y, zr), (-P.TF, RU(-P.TF))]), ("stair_yellow", [(P.Y0, P.EAVE), (8.45, P.EAVE), (8.45, RU(8.45)), (P.Y0, RU(P.Y0))]), ("plaster", [(8.45, P.EAVE), (8.90, P.EAVE), (8.90, RU(8.90)), (8.45, RU(8.45))])): g.prism(q, .012, m, T(-.012) @ M_yz)
    g.prism([(0, P.EAVE), (4.31, P.EAVE), (4.31, RU(4.31)), (0, RU(0))], P.TP, "paper_white", T(XS) @ M_yz)
    for y0, y1, m in ((-P.TF, -P.TF + .03, "sage"), (-P.TF + .03, 0, "paper_white"), (8.70, 8.87, "plaster"), (8.87, 8.90, "render_out")):
        g.prism([(y0, P.EAVE), (y1, P.EAVE), (y1, RU(y1)), (y0, RU(y0))], W - .001, m, M_yz)
    for a, b in ((-P.TF, 0), (8.70, 8.90)): g.add([(W + .001, y, z) for y, z in ((a, P.EAVE), (b, P.EAVE), (b, RU(b)), (a, RU(a)))], [[0, 1, 2, 3]], "terra", None, None, False)
    g.obj("Gable_And_Eaves", C_SHELL)


def cut_face(g, y0, y1, z0, z1, x=W): g.span(x - .001, x + .003, y0, y1, z0, z1, "terra", 0)


def h_beam(g, x0, x1, y, z0, h, b, tf=.013, tw=.009, mat="iron"):
    for q in ((y - b / 2, y + b / 2, z0, z0 + tf), (y - b / 2, y + b / 2, z0 + h - tf, z0 + h), (y - tw / 2, y + tw / 2, z0 + tf, z0 + h - tf)):
        g.span(x0, x1, *q, mat, .001)
        if x1 >= W - .01: cut_face(g, *q)


def loft_frame():
    """Joists and boards seen from the shop, steel beam on posts, edge beam, trimmer, ridge beam."""
    g = G(32); zb = LF - FIN; zj = zb - .03                                                       # boards, soffit boards, joists of 10 x 22
    lay(g, (0, W, 0, P.Y0), zb, "pale", "x", .18, .03); lay(g, (XS, W, P.Y0, P.LOFT_Y), zb, "pale", "x", .18, .03)
    cut_face(g, 0, P.LOFT_Y, zj, LF - .001); eb = P.MEMBERS["Loft edge beam, glulam 150 x 450"]; ye = P.LOFT_Y - eb[2]
    for k in range(20):
        x = .30 + k * .478; y1 = P.Y0 - .12 if x < XS else ye
        if x > XS: g.span(x - .05, x + .05, 0, 4.295, zj - .22, zj, "mid", .006); g.span(x - .05, x + .05, 4.445, y1, zj - .22, zj, "mid", .006)
        else: g.span(x - .05, x + .05, 0, y1, zj - .22, zj, "mid", .006)
    h_beam(g, XS, W, 4.37, LF - .35, .30, .15)
    for y0, y1, x0, z0, z1 in ((ye, P.LOFT_Y, XS, LF - eb[3], LF),): g.span(x0, W, y0, y1, z0, z1, "mid", .006); cut_face(g, y0, y1, z0, z1)
    g.span(0, XS, P.Y0 - .12, P.Y0 - .001, LF - .35, LF - .001, "mid", .006); g.span(XS + .001, XR, P.Y0, ye, LF - .30, LF - .001, "mid", .004)
    g.span(0, XR, 0, .05, LF - .27, LF - .05, "mid", .004)
    for lv, x0, x1, y0, y1 in P.COLUMNS:                                                         # shop and loft posts in timber, SIDE B columns in cased steel
        z0 = P.FLOOR[lv]
        if lv == "B": g.span(x0, x1, y0, y1, z0, -P.SLAB - .001, "col_b", .012); g.span(x0 - .012, x1 + .012, y0 - .012, y1 + .012, z0, z0 + .10, "brass", .002)
        elif lv == "G": z1 = LF - .35 if y0 < 5 else LF - eb[3] if y0 < 7 else P.FLAT - .15 if y0 < 9 else P.FLAT - .30; g.span(x0 - .01, x1 + .01, y0, y1, z0, z1, "mid", .010); g.box(((x0 + x1) / 2, (y0 + y1) / 2, .03), (x1 - x0 + .05, y1 - y0 + .03, .06), "iron", .004)
        else: g.span(x0 - .01, x1 + .01, y0, y1, z0 + .001, P.roof_z(P.RIDGE_Y) - .45, "mid", .010)
    zr = P.roof_z(P.RIDGE_Y); g.span(0, W, P.RIDGE_Y - .075, P.RIDGE_Y + .075, zr - .45, zr - .005, "mid", .008); cut_face(g, P.RIDGE_Y - .074, P.RIDGE_Y + .074, zr - .449, zr - .006)
    g.obj("Loft_Frame", C_SHELL)


ROOF_UP = .132                                                                                    # rafters 7 cm and boards 5 cm above the underside line of plan.py


def roofs():
    x0 = W - 38 * .262; RT = lambda y: P.roof_z(y) + ROOF_UP
    for n, ye in (("Roof_Front", P.EAVES[0]), ("Roof_Back", P.EAVES[1])): roof(n, x0, W, ye, RT(ye), P.RIDGE_Y, RT(P.RIDGE_Y))
    g = G(33); yr, zr = P.RIDGE_Y, RT(P.RIDGE_Y); hx = W - x0
    for k, w in enumerate((.32, .28, .24)): g.box(((W + x0) / 2 - .01, yr, zr + .06 + k * .036), (hx + .02, w, .030), "kawara", .004)
    x = x0 - .02
    while x < W - .05:
        x1 = min(x + .27, W); g.lathe([(.085, 0), (.085, x1 - x - .03), (.095, x1 - x - .03), (.095, x1 - x)], "kawara", T(x, yr, zr + .165) @ R(90, "Y"), 28); x += .25
    g.cyl((x0 - .06, yr, zr + .16), .125, .05, "kawara", 32, axis="X"); g.box((W + .003, yr, zr + .10), (.012, .25, .19), "terra", 0)
    a = math.degrees(math.atan(P.PITCH))
    for sg, ye in ((1, P.EAVES[0]), (-1, P.EAVES[1])):                                                      # verge board on the party wall side
        L_ = math.hypot(yr - ye, zr - RT(ye)); g.box((x0 - .012, (ye + yr) / 2, (RT(ye) + zr) / 2 - .06), (.028, L_, .19), "dark", .004, R(a * sg, "X"))
    for ye, z in [(q, RT(q)) for q in P.EAVES]:
        s_ = -1 if ye < 0 else 1; y = ye + s_ * .060; gutter(g, (W - .004, y, z - .055), (x0 + .05, y, z - .100), .056)
        yw = -.20 if s_ < 0 else 8.90; w_ = yw + s_ * .055                                        # downpipe back to the wall and down
        z_end = 3.46 if s_ < 0 else P.FLAT + P.FLAT_T + .10; xp = -P.TW + .10
        g.tube([(xp, y, z - .15), (xp, y, z - .22), (xp, w_ + s_ * .04, z - .50), (xp, w_, z - .58), (xp, w_, z_end), (xp, w_ + s_ * .05, z_end - .05)], .038, "iron", 14)
        for q in ((z - .9), (z_end + .25)): g.box((xp, w_ - s_ * .025, q), (.11, .06, .03), "iron", .003)
    # flat roof over the rear part: upstand, skylight, drains
    zt = P.FLAT + P.FLAT_T; sx0, sx1, sy0, sy1 = P.SKY
    for q in ((sx0 - .10, sx0, sy0 - .10, sy1 + .10), (sx1, sx1 + .10, sy0 - .10, sy1 + .10), (sx0, sx1, sy0 - .10, sy0), (sx0, sx1, sy1, sy1 + .10)): g.span(*q, zt - .01, zt + .16, "iron", .004)
    g.span(sx0 - .06, sx1 + .06, sy0 - .06, sy1 + .06, zt + .175, zt + .183, "glass", 0)
    for k in range(4): x = sx0 + (sx1 - sx0) * k / 3; g.span(x - .025, x + .025, sy0 - .08, sy1 + .08, zt + .13, zt + .195, "iron", .003)
    for y in (sy0 - .055, sy1 + .055): g.span(sx0 - .08, sx1 + .08, y - .03, y + .03, zt + .15, zt + .195, "iron", .003)
    for q in ((sx0, sx0 + .015, sy0, sy1), (sx1 - .015, sx1, sy0, sy1), (sx0, sx1, sy0, sy0 + .015), (sx0, sx1, sy1 - .015, sy1)): g.span(*q, P.FLAT - .02, zt, "mid", .002)      # lined shaft
    for q in ((-P.TW - .02, -.03, 8.90, D + P.TF + .02), (-.03, W, D - .02, D + P.TF + .02)): g.span(*q, zt + .25, zt + .275, "iron", .003)                                      # coping
    cut_face(g, D, D + P.TF, zt + .25, zt + .275); cut_face(g, D, D + P.TF, zt - .001, zt + .25)
    for x in (1.0, 7.6): g.lathe([(.07, 0), (.07, .03), (.055, .05), (1e-4, .055)], "iron", T(x, 15.75, zt), 20)
    g.obj("Roof_Ridge_Skylight", C_ROOF)


def stairs():
    g = G(34); F = P.FLIGHTS; hl = P.LANDINGS
    flight(g, F[0], "mid", "concrete", "concrete", .17); flight(g, F[1], "mid", "concrete", "concrete", base=BF)
    n, a, b, p, q, z = hl[0]; g.span(a, b, p, q, z - .20, z - .035, "concrete", 0); lay(g, (a, b, p, q), z, "mid", "x", .14, .035)
    g.obj("Stair_To_SIDE_B", C_STAIR)
    g = G(35)
    flight(g, F[2], "pale", "pale", "mid", .13, right=.40); flight(g, F[3], "pale", "pale", "mid", .13)
    n, a, b, p, q, z = hl[1]; lay(g, (a, b, p, q), z, "pale", "x", .14, .035); g.span(a, b, p, q, z - .06, z - .035, "mid", 0)
    for y in (p + .04, p + .48, p + .92, q - .04): g.span(a, b, y - .03, y + .03, z - .18, z - .06, "mid", .004)
    g.span(b - .06, b, p, q, z - .20, z - .002, "iron", .003)
    g.span(a, b, q - .06, q, z - .24, z - .002, "iron", .003)                                                                                          # rear channel, from the party wall to the post
    g.span(b, b + .08, q - .08, q, 0, z - .002, "iron", .004); g.span(b - .02, b + .10, q - .10, q + .02, .0, .012, "iron", .002); g.span(b - .10, b + .08, q - .08, q, z - .26, z - .24, "iron", .002)      # post on the concrete stair wall, base plate, seat for the channels
    for _n, *q in P.CHEST_STEEL: g.span(*q, "iron", .002)
    g.span(2.536, 2.561, 6.585, 6.645, 1.226, 1.340, "iron", .002); [g.cyl((2.6125, 6.615, z_), .010, .006, "iron", 12, axis="X") for z_ in (1.255, 1.311)]                                         # what carries the step chests over the stair to SIDE B
    g.obj("Stair_To_Loft", C_STAIR)
    g = G(36)                                                                                    # screens and guards: upright battens, clear gap 9 cm
    up, lo = F[2], F[3]; T_ = up.riser; nz = nose(up); tread = lambda y: T_ * (min(int((y - P.Y0) / P.GO + 1e-6), 7) + 1)
    rods(g, "y", 1.47, P.Y0 + .05, P.UP_L, lambda y: BF + 2.80, lambda y: LF + 1.10, r=.007, mids=(.36, .70))                              # between the lanes, from the spine wall to the loft guard
    a, b = P.Y0 + .05, P.UP_L; n = 20; w = (b - a) / n                                            # beside the loft flight: from the treads to 95 cm above the nosings
    for k in range(n + 1): y = min(b - .012, a + w * k); g.tube([(2.97, y, tread(y) - .055), (2.97, y, nz(y - P.Y0) + .93)], .006, "iron", 8); g.box((2.958, y, tread(y) - .020), (.036, .034, .026), "iron", .002)                # each bar is held by a cleat on the edge of its tread
    for t0 in range(8): p0, p1 = [Vector((2.97, a + (b - a) * (t0 + e) / 8, nz(a + (b - a) * (t0 + e) / 8 - P.Y0) + .945)) for e in (0, 1)]; g.box((p0 + p1) / 2, (.055, (p1 - p0).length + .003, .034), "mid", .006, R(math.degrees(math.atan2(p1.z - p0.z, p1.y - p0.y)), "X"))
    g.prism([(P.Y0, 0), (4.96, 0), (4.96, T_ * 2 - .04), (P.Y0 + .28, T_ * 2 - .04), (P.Y0 + .28, T_ - .04), (P.Y0, T_ - .04)], .02, "mid", T(2.96) @ M_yz); g.span(2.940, 2.962, 6.09, 6.578, 0, .204, "char", .002)            # plinth of the third chest, set back like the others
    rods(g, "y", 2.97, P.UP_L + .02, P.WELL[3], lambda y: .02, lambda y: 1.10); rods(g, "y", 2.97, P.UP_L + .02, P.UP_L + P.SW, lambda y: LF / 2 - .20, lambda y: LF / 2 + 1.10)
    rods(g, "x", 8.07, 0, 2.9975, lambda x: LF / 2 - .20, lambda x: LF / 2 + 1.10); rods(g, "x", 8.35, 0, 2.9975, lambda x: .02, lambda x: 1.10)        # the rails close the corner
    rods(g, "x", 4.37, P.SW, XS, lambda x: LF + .02, lambda x: LF + 1.10)
    for x0_, x1_ in ((1.445, 1.490), (2.955, 2.995)): g.span(x0_, x1_, 4.085, 4.135, 0, LF - P.LOFT_T, "mid", .004)
    g.span(1.490, 2.955, 4.095, 4.125, 2.385, 2.43, "mid", .004); zh = LF - .27; g.span(.25, 2.995, 4.085, 4.135, zh - .045, zh, "mid", .004); g.span(1.445, 1.490, 4.135, 4.28, zh - .045, zh, "mid", .003)        # head rail screwed to the joists; the name board of the loft stands in the frame, bars left, right and above
    [g.tube([(x, 4.11, 2.42 if abs(x - 2.24) > .54 else 2.62), (x, 4.11, zh - .03)], .006, "iron", 8) for x in (1.49 + 1.465 * (k + .5) / 14 for k in range(14))]; [g.tube([(1.468, 4.20 + .09 * k, .0), (1.468, 4.20 + .09 * k, zh - .03)], .007, "iron", 8) for k in range(3)]
    for F_, x, w_ in ((F[0], .055, -1), (F[0], 1.345, 1), (F[1], 1.595, -1), (F[1], 2.895, 1)): handrail(g, F_, x, "walnut", wall=w_, foot=.14 if x > 2.8 else None)       # short of the leaf of the lobby door
    for F_, x, w_ in ((F[2], 1.555, -1), (F[2], 2.885, 1), (F[3], .055, -1), (F[3], 1.385, 1)): handrail(g, F_, x, "walnut", ext=.20, wall=w_)
    g.obj("Stair_Screens_And_Rails", C_STAIR)
    # the court stair: galvanised steel, open to the rain
    g = G(37)
    for F_ in F[4:]:
        for x0, x1, y0, y1, z in F_.treads():
            g.span(x0 - .01, x1 + .01, y0 + .03, y1 - .03, z - .035, z, "galv", .003); xb = x1 if F_.x1 > F_.x0 else x0; g.span(xb - .003, xb + .003, y0 + .03, y1 - .03, z - .002, z + .042, "galv", 0)      # upstand closes the open riser to less than 10 cm
            for k in range(6): xx = x0 + (x1 - x0) * (k + .5) / 6; g.span(xx - .004, xx + .004, y0 + .05, y1 - .05, z, z + .003, "iron", 0)
        L_, sg = abs(F_.x1 - F_.x0), 1 if F_.x1 > F_.x0 else -1; sl = F_.riser / F_.going
        for y in (F_.y0 + .015, F_.y1 - .015):
            for t0, t1 in ((-.05, L_ + .02),): p0, p1 = [Vector((F_.x0 + sg * t, y, F_.z0 + F_.riser * .55 + t * sl)) for t in (t0, t1)]; g.box((p0 + p1) / 2, ((p1 - p0).length, .010, .26), "galv", .002, R(-math.degrees(math.atan2(p1.z - p0.z, p1.x - p0.x)), "Y"))
        for y, w_ in ((F_.y0 - .016, -1), (F_.y1 + .016, 1)): handrail(g, F_, y, "galv", ext=.20, brackets=False, r=.017)      # on the line of the guards: one metre stays free
    n, a, b, p, q, z = hl[2]; g.span(a, b, p, q, z - .03, z, "galv", .003); [g.span(a, b, y - .04, y + .04, z - .18, z - .03, "galv", .003) for y in (p + .05, 17.47, q - .05)]
    [g.span(x - .04, x + .04, y - .04, y + .04, BF, z - .03, "galv", .004) for x in (a + .06, b - .06) for y in (p + .06, q - .06)]
    bars = dict(mat="galv", w=.014, d=.014, gap=.092, cap="galv", capw=.045)
    for lv, nme, x0, x1, y0, y1, z0, z1 in P.GUARDS:
        if lv == "B" and nme not in ("Court stair guard", "Court landing guard, between the flights") or nme in ("Bridge guard", "Lane guard"): X = x1 - x0 > y1 - y0; slats(g, "x" if X else "y", (y0 + y1) / 2 if X else (x0 + x1) / 2, *((x0, x1) if X else (y0, y1)), lambda t, z0=z0: z0 + .02, lambda t, z1=z1: z1, foot="galv", **bars)
    zl = P.B / 2                                                                                   # corner and end posts of the landing guard, each on a plate bolted to the deck; an upstand closes the edge
    for x, y in ((8.265, 16.375), (8.265, 18.545), (7.045, 16.375), (8.265, 17.46)): g.box((x, y, zl + .555), (.045, .045, 1.11), "galv", .004); g.box((x - .022 * (x > 8), y + .022 * (y < 17) - .022 * (y > 18), zl + .004), (.110, .110, .010), "galv", .002); [g.cyl((x - .022 * (x > 8) + a_ * .036, y + .022 * (y < 17) - .022 * (y > 18) + b_ * .036, zl + .009), .006, .007, "steel", 12) for a_ in (-1, 1) for b_ in (-1, 1)]
    g.span(6.990, 7.040, 17.4375, 17.5125, zl - .180, zl + 1.116, "galv", .004)                         # one flat newel on the end of the middle beam: the guards of both flights end in it
    g.span(8.236, 8.246, 16.40, 18.55, zl - .030, zl + .100, "galv", .002); g.span(7.04, 8.246, 16.394, 16.404, zl - .030, zl + .100, "galv", .002)
    for F_, y in ((F[4], 17.435), (F[4], 16.375), (F[5], 17.515)):
        nn = nose(F_); X = lambda t: F_.x0 + (t if F_.x1 > F_.x0 else -t); L_ = abs(F_.x1 - F_.x0); f_ = (lambda x, nn=nn, F_=F_: nn(abs(x - F_.x0)) - .06), (lambda x, nn=nn, F_=F_: nn(abs(x - F_.x0)) + .95); slats(g, "x", y, min(F_.x0, F_.x1), max(F_.x0, F_.x1), *f_, foot="galv", **bars)
    g.obj("Court_Stair", C_STREET)


STAIR_LAMPS = ((5.2, -1.20, 46), (7.55, -.80, 38), (7.55, 2.75, 60), (5.4, 4.75, 60), (3.62, -1.22, 48))                       # up-lighters on the yellow wall: y, z, watts of the model lamp


WELL_LAMP = (2.10, 7.12, LF / 2 - .18)


def stair_lamps():
    g = G(46)
    for y, z, _e in STAIR_LAMPS: g.cyl((.004, y, z - .02), .040, .012, "brass", 24, axis="X"); g.tube([(.012, y, z - .02), (.10, y, z - .02)], .007, "brass", 10); g.lathe([(1e-4, -.035), (.030, -.032), (.070, 0), (.092, .040), (.088, .040), (.066, .004), (.028, -.026), (1e-4, -.028)], "brass", T(.105, y, z), 36); g.lathe([(1e-4, .0), (.028, .010), (.030, .026), (1e-4, .040)], "bulb", T(.105, y, z - .004), 20)
    x, y, z = WELL_LAMP; g.lathe([(1e-4, 0), (.055, 0), (.055, -.11), (.050, -.115), (.046, -.11), (.046, -.05), (1e-4, -.048)], "brass", T(x, y, z), 28); g.lathe([(1e-4, -.052), (.045, -.052)], "bulb", T(x, y, z), 22)      # under the loft landing, straight over the lower flight to SIDE B
    g.obj("Stair_Lamps", C_STAIR)


def glass_walls():
    g = G(38); RU = P.roof_z
    glazing(g, "y", 5.45, 2.35, 4.54, BF, lambda t: -P.SLAB - P.BEAM * 0 - .001, 1.0, (BF + P.DR,), "walnut", .07, .06, BF + .42, "walnut", "glass", ((2.75, 4.15, BF + P.DR),))
    glazing(g, "y", 3.05, 4.43, 6.24, LF, lambda t: RU(t) + .0, .90, (LF + 1.10,), "mid", .06, .045); glazing(g, "x", 6.27, XS, W, LF, lambda t: RU(6.30), 1.10, (LF + 1.10,), "mid", .06, .045)
    for q in ((6.24, 6.30, LF, LF + .09), (6.24, 6.30, LF + 1.10, LF + 1.145), (6.24, 6.30, RU(6.30) - .045, RU(6.30) - .002)): cut_face(g, *q)
    g.span(XS, W, 6.24, 6.30, RU(6.30) - .002, RU(6.27) + .072, "mid", 0)                       # blocking between the rafters
    g.obj("Glazed_Partitions", C_SHELL)


def ducts():
    """Two round spiral ducts from the heat recovery unit over the corridor, hung below the beams, with the grilles where people sit."""
    g = G(39); Z = BF + 2.62; r = .155
    def run(x, y0, y1, mat="galv"):
        if WEB: n = math.ceil((y1 - y0) / .35); g.lathe([(r, (y1 - y0) * k / n) for k in range(n + 1)], mat, T(x, y0, Z) @ R(-90, "X"), 40)      # short pieces: the browser knows the light only at the corners
        else: g.cyl((x, y0, Z), r, y1 - y0, mat, 40, .004, axis="Y")
        y = y0 + .10
        while y < y1 - .05: g.lathe([(r, -.004), (r + .0035, 0), (r, .004)], mat, T(x, y, Z) @ R(-90, "X"), 40); y += .12
        for y in [y0 + .5 + 1.9 * k for k in range(int((y1 - y0 - .6) / 1.9) + 1)]:
            g.lathe([(r + .003, -.012), (r + .008, -.012), (r + .008, .012), (r + .003, .012)], "iron", T(x, y, Z) @ R(-90, "X"), 40); top = -P.SLAB if not any(abs(y - q) < .15 for q in P.YF) else -P.SLAB - P.BEAM; g.tube([(x, y, Z + r), (x, y, top)], .005, "steel", 8)
        for y in (y0 - .001, y1 - .05): g.lathe([(r, 0), (r + .010, .004), (r + .010, .046), (r, .05)], mat, T(x, y, Z) @ R(-90, "X"), 40)
    def grille(x, y, w=.46, h=.12):
        """Louvred outlet let into the side of the duct that faces the room."""
        g.span(x + r - .02, x + r + .012, y - w / 2, y + w / 2, Z - h / 2 - .02, Z + h / 2 + .02, "galv", .003); g.span(x + r + .012, x + r + .0135, y - w / 2 + .02, y + w / 2 - .02, Z - h / 2, Z + h / 2, "slot", 0)
        for k in range(5): g.box((x + r + .015, y, Z - h / 2 + h * (k + .5) / 5), (.022, w - .04, .003), "galv", 0, R(30, "Y"))
    run(3.36, 2.62, 14.02); run(3.72, 4.62, 14.02)
    for y in (5.8, 7.2, 8.6, 10.6): grille(3.72, y)                                              # none beside the lobby glass, where sound would pass
    def small(p0, p1, r_=.078):
        """Spiral duct 160 mm between two points along x or y, with a coupling at each end."""
        ax = "Y" if abs(p1[1] - p0[1]) > abs(p1[0] - p0[0]) else "X"; L_ = math.dist(p0, p1); q = min(p0, p1); M_ = T(*q, Z) @ (R(-90, "X") if ax == "Y" else R(90, "Y")); n = math.ceil(L_ / .35); t = .08
        if WEB: g.lathe([(r_, L_ * k / n) for k in range(n + 1)], "galv", M_, 28)
        else: g.cyl((*q, Z), r_, L_, "galv", 28, .003, axis=ax)
        while t < L_ - .03: g.lathe([(r_, -.003), (r_ + .003, 0), (r_, .003)], "galv", M_ @ T(0, 0, t), 28); t += .10
        [g.lathe([(r_, 0), (r_ + .006, .003), (r_ + .006, .037), (r_, .04)], "galv", M_ @ T(0, 0, e), 28) for e in (0, L_ - .04)]; k_ = max(1, round(L_ / 1.2)); [g.tube([tuple(M_ @ Vector((0, 0, L_ * (k + .5) / k_)) + Vector((0, 0, r_))), tuple(M_ @ Vector((0, 0, L_ * (k + .5) / k_)) + Vector((0, 0, -P.SLAB - Z)))], .004, "steel", 6) for k in range(k_)]
    def valve(x, y): g.cyl((x, y, Z - .125), .052, .06, "galv", 24); g.lathe([(1e-4, -.150), (.040, -.150), (.044, -.140), (.080, -.128), (.084, -.118), (1e-4, -.112)], "cream", T(x, y, Z), 28)
    small((3.36, 1.24), (3.36, 2.64)); small((.62, 1.32), (3.36, 1.32)); small((1.95, 2.20), (3.36, 2.20)); small((2.10, 13.60), (3.24, 13.60))              # toilets and drinks store: used air goes out, fresh air follows under the doors
    for x, y in ((.80, 1.32), (2.15, 1.32), (2.10, 2.20), (3.36, 1.55), (2.25, 13.60)): valve(x, y)
    for x, y, ax in ((3.05, 1.32, "X"), (1.45, 1.32, "X"), (3.05, 2.20, "X"), (3.36, 2.40, "Y"), (3.05, 13.60, "X")): [g.lathe([(.078, 0), (.108, 0), (.108, .010), (.078, .010)], "iron", T(x, y, Z) @ (R(90, "Y") if ax == "X" else R(-90, "X")) @ T(0, 0, s * .056 - .005), 32) for s in (-1, 1)]
    for y in (6.5, 9.6): g.span(3.36 - .10, 3.36 + .10, y - .24, y + .24, Z - r - .016, Z - r + .06, "galv", .003); g.span(3.36 - .085, 3.36 + .085, y - .225, y + .225, Z - r - .0175, Z - r - .016, "slot", 0); [g.box((3.36 - .075 + k * .03, y, Z - r - .019), (.003, .44, .012), "galv", 0) for k in range(6)]      # used air of the room, taken off over bar and banquette
    grille(3.36, 2.86); g.cyl((3.36, 3.20, Z), .18, .90, "galv", 40, .01, axis="Y")               # lobby outlet, silencer between lobby and room
    g.span(3.20, 4.45, 14.0, 15.30, BF + 2.42, BF + 2.87, "galv", .010); g.span(3.22, 4.43, 14.3, 14.75, BF + 2.414, BF + 2.42, "cream", .002); g.text("HEAT RECOVERY", .045, "ink", T(3.82, 14.52, BF + 2.4135) @ R(180, "X"), .0005, fit=.5)
    for x, y in ((3.36, 4.42), (3.36, 4.545), (3.36, 12.885), (3.72, 12.885)): g.lathe([(r, 0), (r + .045, 0), (r + .045, .012), (r, .012)], "iron", T(x, y, Z) @ R(-90, "X"), 40)      # sealed sleeves through the acoustic walls
    for x in (3.58, 4.06): g.cyl((x, 15.30, BF + 2.62), .14, D + P.TF + .03 - 15.30, "galv", 36, axis="Y"); g.lathe([(.14, 0), (.17, .0), (.17, .02), (.14, .02)], "galv", T(x, D + P.TF, BF + 2.62) @ R(-90, "X"), 36); [g.box((x, D + P.TF + .035, BF + 2.52 + k * .045), (.25, .03, .006), "galv", .001, R(28, "X")) for k in range(5)]
    for x, y in ((3.25, 14.1), (4.40, 14.1), (3.25, 15.2), (4.40, 15.2)): g.tube([(x, y, BF + 2.87), (x, y, -P.SLAB)], .006, "steel", 8)
    g.obj("Ventilation", C_BOH)


def lift():
    """Platform lift: car standing at the shop floor, guide rails, frames of both landings with call stations."""
    x0, x1, y0, y1 = P.LIFT; g = G(40); a, b, c_, d_ = P.CAR                                    # clear inside: 1.40 deep, 1.10 wide
    g.span(a - .02, b, c_ - .02, d_ + .02, -.10, -.002, "iron", .006); g.span(a, b, c_, d_, -.002, .0, "lift_floor", 0)
    for y in (c_ - .022, d_): g.span(a - .022, b, y, y + .022, 0, 2.25, "cream", .003)
    g.span(a - .022, a, c_, d_, 0, 2.25, "mid", .003); g.span(a - .022, b, c_ - .022, d_ + .022, 2.25, 2.29, "galv", .004); g.span(.40, 1.20, (c_ + d_) / 2 - .05, (c_ + d_) / 2 + .05, 2.240, 2.251, "strip", 0)
    g.span(a + .001, a + .006, c_ + .10, d_ - .10, .95, 2.05, "mirror", 0)                                                                        # a wheelchair user leaves backwards and sees the door in it
    g.tube([(a + .18, d_ - .045, .88), (b - .30, d_ - .045, .88)], .016, "brass", 14); [g.tube([(x, d_ - .045, .88), (x, d_, .85)], .007, "brass", 8) for x in (a + .32, b - .44)]
    g.span(.62, .82, c_, c_ + .012, .85, 1.30, "steel", .002)
    for k, t in enumerate(("A", "B")): z = 1.16 - k * .10; g.cyl((.72, c_ + .010, z), .020, .008, "brass", 20, axis="Y"); g.text(t, .020, "ink", T(.72, c_ + .0185, z) @ R(180, "Z") @ FACE_FRONT, .0005, bold=.01)
    for x in (.42, 1.10): g.span(x - .035, x + .035, y0 + .005, y0 + .075, BF, P.FLAT - .1, "steel", .003)                                                    # guide rails and screw drive on the side wall
    g.span(.50, 1.02, y0 + .08, c_ - .03, .15, 1.2, "iron", .004); g.tube([(.76, y0 + .05, BF), (.76, y0 + .05, P.FLAT - .1)], .022, "steel", 14)
    for z, n in ((0, "SIDE A"), (BF, "SIDE B")):
        frame(g, "y", 1.60, 1.70, 14.85, 15.75, z, P.DR, "iron", .05, .006, flush=-1); g.span(1.52, 1.70, 14.85, 15.75, z - .01, z + .003, "steel", .001)
        g.span(1.700, 1.712, 14.58, 14.68, z + .95, z + 1.25, "steel", .003); g.cyl((1.708, 14.63, z + 1.06), .018, .008, "brass", 20, axis="X"); g.text(n, .028, "cream", T(1.7125, 14.63, z + 1.18) @ FACE_RIGHT, .0008, bold=.01, fit=.08); g.box((1.7125, 14.63, z + 1.12), (.002, .05, .010), "led", 0)
    g.obj("Lift", C_BOH)
    def panel(g, w, h):
        m = w / 2; z0, z1, a = .95, 1.75, .065                                                    # narrow panes: one sees whether the car is there
        for q in ((.002, m - a, .01, h - .01), (m + a, w - .002, .01, h - .01), (m - a, m + a, .01, z0), (m - a, m + a, z1, h - .01)): g.span(q[0], q[1], -.010, .010, q[2], q[3], "steel", .001)
        g.span(m - a, m + a, -.003, .003, z0, z1, "glass", 0)
        for q in ((m - a, m - a + .010, z0, z1), (m + a - .010, m + a, z0, z1), (m - a, m + a, z0, z0 + .010), (m - a, m + a, z1 - .010, z1)): g.span(q[0], q[1], -.0125, .0125, q[2], q[3], "iron", 0)
    for d in P.DOORS:
        if d["name"].startswith("Lift"): hang(d, panel, 0)


GLAZED = (.11, .22, -.12)


def signed(text, jp=None, h=.045, far=False):
    """Name plate; far=True puts it on the +Y face of the leaf."""
    def f(g, w, hh, y0):
        T = (lambda x, y, z, _T=globals()["T"]: _T(w - x, -y, z) @ R(180, "Z")) if far else globals()["T"]
        g.box((w / 2, (y0 - .002) * (-1 if far else 1), 1.55), (.20, .004, .11), "cream", .001); g.text(text, h * .72, "ink", T(w / 2, y0 - .0042, 1.55 + (.018 if jp else 0)) @ FACE_FRONT, .0006, bold=.01, fit=.17)
        if jp: g.text(jp, .026, "terra", T(w / 2, y0 - .0042, 1.55 - .026) @ FACE_FRONT, .0006, bold=.006, fit=.17)
    return f


def doors():
    """All leaves except the street entrance (facade), the lift and the counter gates."""
    D_ = {"Washroom": (leaf("walnut", .035, pull="flush", back="flush", sign=signed("WASHROOM", "お手洗い", far=True)), 1), "Accessible WC": (leaf("walnut", .035, pull="bar", back="flush", sign=signed("ACCESSIBLE WC", "バリアフリートイレ", far=True)), 1),
          "Cubicle 1": (leaf("terra_gloss", .035), 0), "Cubicle 2": (leaf("terra_gloss", .035), 0), "Cleaning cupboard": (leaf("terra_gloss", .035, louvre=True), 0),
          "Lobby door to the stair": (leaf("walnut", .055, (.13, .80, -.13), "bar", "brass"), 1), "Sound lobby, leaf 1": (leaf("walnut", .055, GLAZED, "bar", "brass"), .92), "Sound lobby, leaf 2": (leaf("walnut", .055, GLAZED, "bar", "brass"), .92),
          "Cloak and chair store": (leaf("walnut", .035, louvre=True, sign=signed("STORE")), 0), "SIDE B second exit": (leaf("walnut", .055, pull="bar", kick="brass"), .95), "Court door": (leaf("sage_paint", .055, (.16, 1.05, -.16), "bar", "steel", lift=.022), .95),
          "Drinks store, bar side": (leaf("walnut", .030, pull="flush"), 0), "Drinks store, corridor side": (leaf("sage_paint", kick="steel", sign=signed("DRINKS", far=True)), 0), "Backstage": (leaf("sage_paint", kick="steel", sign=signed("BACKSTAGE", "楽屋口")), 0), "Green room": (leaf("sage_paint", sign=signed("GREEN ROOM", "楽屋")), .9),
          "To lift and rear exit": (leaf("mid", .045, (.13, .95, -.13), "bar", "brass"), .95), "Rear entrance": (leaf("sage_paint", .055, (.16, 1.05, -.16), "bar", "steel", lift=.022), .95), "Stock room, counter side": (leaf("mid", .030, pull="flush"), .8), "Stock room, corridor side": (leaf("sage_paint", kick="steel", sign=signed("STOCK")), 0),
          "Staff room": (leaf("sage_paint", sign=signed("STAFF")), 0), "Staff WC": (leaf("sage_paint", sign=signed("WC", far=True)), 0), "Listening room": (leaf("mid", .035, (.10, .30, -.10), "flush"), 1)}
    for d in P.DOORS:
        if d["name"] in D_: dr, at = D_[d["name"]]; hang(d, dr, at, {"L": C_LOFT, "G": C_BOH, "B": C_BOH}[d["lv"]])
        elif d["name"] == "Loft stair gate":
            def gate(g, w, h):
                rods(g, "x", 0, .02, w - .02, lambda t: .10, lambda t: h - .02); [g.span(x, x + .035, -.02, .02, .06, h, "mid", .003) for x in (0, w - .035)]; g.box((w - .06, -.026, .92), (.05, .012, .08), "brass", .002)
                g.box((w / 2, .0, .72), (.35, .030, .17), "mid", .003); g.box((w / 2, .0175, .72), (.34, .006, .16), "cream", .002); g.text("LISTENING LOFT", .030, "ink", T(w / 2, .0210, .745) @ R(180, "Z") @ FACE_FRONT, .0008, bold=.012, fit=.28); g.text("試聴室", .038, "terra", T(w / 2, .0210, .690) @ R(180, "Z") @ FACE_FRONT, .0008, bold=.006, fit=.2); g.box((w / 2, -.0185, .72), (.34, .006, .16), "cream", .002); g.text("LISTENING LOFT", .030, "ink", T(w / 2, -.0220, .745) @ FACE_FRONT, .0008, bold=.012, fit=.28); g.text("試聴室", .038, "terra", T(w / 2, -.0220, .690) @ FACE_FRONT, .0008, bold=.006, fit=.2)
            hang(d, gate, 1, C_ANIM)["gate"] = 1
    g = G(42)                                                                                     # drives in the door heads and a pad on each side: these two doors open by themselves
    for n_, pads in P.POWERED.items():
        d = next(q for q in P.DOORS if q["name"] == n_); hx, hy = d["hinge"]; z = P.FLOOR[d["lv"]]; g.span(hx - d["w"] + .12, hx - .06, hy + .022, hy + .105, z + d["h"] + .075, z + d["h"] + .165, "steel", .008); g.box((hx - .16, hy + .1055, z + d["h"] + .12), (.012, .002, .012), "vu", 0)
        for lv, x, y, way in pads:
            M = T(x, y, P.FLOOR[lv] + .95) @ (FACE_FRONT if way == "front" else FACE_RIGHT); Rm = M.to_3x3().to_4x4(); g.box(M @ Vector((0, 0, .008)), (.120, .150, .016), "steel", .005, Rm); g.box(M @ Vector((0, .012, .0175)), (.096, .100, .006), "indigo", .003, Rm); g.text("開", .050, "cream", M @ T(0, .020, .0207), .0004); g.text("PUSH TO OPEN", .0115, "cream", M @ T(0, -.022, .0207), .0004, bold=.012, fit=.085); g.text("DOOR", .012, "ink", M @ T(0, -.056, .0162), .0004, bold=.012)
    g.obj("Door_Drives", C_BOH)
    g = G(41)                                                                                     # linings of all openings in partitions
    for w in P.WALLS:
        if w["mat"] == "outer" or w["mat"] == "glazed" or w["name"] in ("column", "lift front"): continue
        X = w["x1"] - w["x0"] > w["y1"] - w["y0"]
        for a, b, z0, z1 in w["op"]:
            z = P.FLOOR[w["lv"]] + z0; m = "walnut" if w["lv"] == "B" and w["y1"] < 13.2 else "mid" if w["lv"] != "B" and w["y1"] < 13.2 else "sage_paint"
            if z1 - z0 < 1.5: continue
            at = (w["y0"], w["y1"]) if X else (w["x0"], w["x1"]); fl = 0
            for d in P.DOORS:
                if d["kind"] == "slide" and d["lv"] == w["lv"]:
                    r_ = d["rect"]; r_ = r_ if X else (r_[2], r_[3], r_[0], r_[1])
                    if r_[0] < (a + b) / 2 < r_[1] and at[0] - .15 < r_[2] < at[1] + .15: fl = 1 if r_[2] >= at[1] - .001 else -1
            frame(g, "x" if X else "y", *at, a, b, z, z1 - z0, m, flush=fl)
    frame(g, "x", D, D + P.TF, 3.25, 4.45, 0, P.DR, "sage_paint", .06)
    g.obj("Door_Linings", C_BOH)


def build():
    solid("Structure"); floors(); gable(); loft_frame(); roofs(); stairs(); stair_lamps(); glass_walls(); ducts(); lift(); doors()
