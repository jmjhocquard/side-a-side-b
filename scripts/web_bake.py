"""Light and geometry for the browser version, taken from the light web variant of the scene.

    SIDE_A_LOD=web SIDE_A_OUT=web_lod.blend blender -b --factory-startup -P scripts/build.py
    blender -b blender/web_lod.blend -P scripts/web_bake.py -- OUTDIR [SAMPLES]
    SIDE_A_ONLY=points ...                    only the light at the corners again; the light maps of an earlier run with the same scene stay as they are

The browser draws no lamps. What Cycles computes for the finished scene is stored once for day and once for night:
  large flat faces   get a place in a light map (one page per part of the house), 8 to 25 mm per texel
  everything small   gets the light at its corners: one tiny test triangle per corner and direction, 1.5 mm above the surface
  record sleeves     get the light at fourteen points each, close together under the top edge, where one stands behind the other
The receivers are white, lie 1.5 mm in front of the real surface and are invisible to every ray, so the scene lights them without noticing them.
Rooms are baked with the party wall in place and the houses opposite; everything outside is baked as the model stands in the studio, open side towards the sun.
Faces that touch something else and faces that no light reaches by day or night are dropped: nobody can see them.
Output: OUTDIR/part_*.npz (geometry, light), OUTDIR/clean_*.npy (light maps, noise removed), OUTDIR/sleeves.npz, OUTDIR/meta.json. scripts/web_pack.py turns that into the files the page loads.
"""
import bpy, sys, os, gc, json, math, time, shutil, hashlib
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import plan as P
A = sys.argv[sys.argv.index("--") + 1:]; OUT = os.path.abspath(A[0]); SPP = int(A[1]) if len(A) > 1 and A[1].isdigit() else 256; os.makedirs(OUT, exist_ok=True)
T0 = time.time(); S = bpy.context.scene; say = lambda *a: print("WEB", round(time.time() - T0, 1), *a, flush=True)
col = lambda n: next(c for c in bpy.data.collections if c.name.startswith(n))
KIND = json.loads(S["export_kinds"]); EXPORT = json.loads(S["export_materials"])
GLASS = {n for n, (f, _a) in KIND.items() if f in ("glass", "liquid_glass")}
PART = {"01": "core", "02": "core", "03": "core", "07": "core", "09": "core", "16": "core", "04": "shop", "05": "loft", "06": "venue", "08": None, "10": "moving", "11": "shop", "17": "context"}
OFF = .0015; LIFT = .005; BIG = .10; PAGE = 2048; NIGHT = 128; POINTS = os.environ.get("SIDE_A_ONLY") == "points"

# ------------------------------------------------------------------ gather triangles
for c in ("16", "17"): q = col(c); q.hide_viewport = q.hide_render = False
S.frame_set(1)
for o in col("10").objects:                                                               # the curtain and the lamps sway: they are held still, or at night they would hang in front of the points that measure their light
    if o.name == "Noren" or o.name.startswith(("Pendant", "Loft_Lantern")):
        for q in (o, o.data.shape_keys if o.type == "MESH" else None):
            if q: q.animation_data_clear()
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
HOME = {o.name: c.name[:2] for c in bpy.data.collections if c.name[:2] in PART for o in c.objects}
MATS, cache, rows, sleeves = [], {}, [], []


def mesh_arrays(o):
    """Triangles of an evaluated mesh as arrays in its own space."""
    if o.name in cache: return cache[o.name]
    me = o.to_mesh(); me.calc_loop_triangles(); n = len(me.loop_triangles)
    if not n: cache[o.name] = None; o.to_mesh_clear(); return None
    get = lambda c, k, sh, t="f": (lambda a: (c.foreach_get(k, a), a.reshape(sh))[1])(np.empty(int(np.prod(sh)), t))
    co = get(me.vertices, "co", (-1 if 0 else len(me.vertices), 3)); lv = get(me.loops, "vertex_index", (len(me.loops),), "i"); tl = get(me.loop_triangles, "loops", (n, 3), "i"); tp = get(me.loop_triangles, "polygon_index", (n,), "i")
    nr = get(me.corner_normals, "vector", (len(me.loops), 3)); uv = get(me.uv_layers.active.data, "uv", (len(me.loops), 2)) if me.uv_layers.active else np.zeros((len(me.loops), 2), "f")
    pm = get(me.polygons, "material_index", (len(me.polygons),), "i"); pn = get(me.polygons, "normal", (len(me.polygons), 3)); pa = get(me.polygons, "area", (len(me.polygons),)); at = me.attributes.get("tint")
    tint = get(at.data, "value", (len(at.data),)) if at and at.domain == "FACE" else np.full(len(me.polygons), .5, "f"); ids = []
    for m in me.materials:
        nm = m.name if m else "M_plaster"; nm = nm.split(".")[0]
        if nm not in MATS: MATS.append(nm)
        ids.append(MATS.index(nm))
    r = dict(p=co[lv[tl]], n=nr[tl], uv=uv[tl], poly=tp, mat=np.array(ids, "i")[np.clip(pm[tp], 0, len(ids) - 1)], fn=pn[tp], area=pa[tp], tint=tint[tp]); o.to_mesh_clear(); cache[o.name] = r; return r


def place(r, M):
    M = np.array(M, "f"); R3 = M[:3, :3]; k = abs(np.linalg.det(R3)) ** (1 / 3); Ni = np.linalg.inv(R3).T; q = dict(r); q["p"] = r["p"] @ R3.T + M[:3, 3]
    for a in ("n", "fn"): v = r[a] @ Ni.T; q[a] = v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
    q["area"] = r["area"] * k * k
    if np.linalg.det(R3) < 0: q["p"] = q["p"][:, ::-1]; q["n"] = q["n"][:, ::-1]; q["uv"] = q["uv"][:, ::-1]
    return q


moving = []; npoly = 0; S.frame_set(NIGHT); DOWN = {o.name: np.array(o.matrix_world, "f") for o in col("10").objects if "grille" in o}; S.frame_set(1); dg = bpy.context.evaluated_depsgraph_get()      # the grille is lit where it hangs at night
for i in dg.object_instances:
    o = i.object; src = i.parent.name if i.is_instance else o.name
    if o.type != "MESH" or src not in HOME: continue
    if i.is_instance and o.name.startswith("Sleeve_"): sleeves.append((o.name, np.array(i.matrix_world, "f"), HOME[src] == "16")); continue
    if src in ("Protective_Sleeves",): continue
    r = mesh_arrays(o)
    if r is None: continue
    q = place(r, DOWN.get(src, i.matrix_world)); h = HOME[src]; part = "moving" if "door" in bpy.data.objects[src] else PART[h] or ("shop" if q["p"][..., 2].mean() > -.2 else "venue"); m_ = len(r["p"])
    if part == "moving": moving.append(src)
    q.update(part=part, home=h, obj=src, poly=r["poly"] + npoly); npoly += int(r["poly"].max()) + 1; rows.append(q)
say("objects", len(rows), "triangles", sum(len(q["p"]) for q in rows), "sleeves", len(sleeves), "moving", len(moving))
cat = lambda k: np.concatenate([q[k] for q in rows]); lab = lambda k: np.concatenate([np.full(len(q["p"]), q[k], object) for q in rows])
P_, N_, U_, POLY_, MAT_, FN, AREA, TINT = (cat(k) for k in ("p", "n", "uv", "poly", "mat", "fn", "area", "tint")); PART_, HOME_, OBJ_ = lab("part"), lab("home"), lab("obj"); del rows
up = (HOME_ == "08") & (P_[..., 2].min(1) > -.15) & (PART_ == "venue"); PART_[up] = np.where(P_[up][..., 2].mean(1) < 2.75, "shop", "loft")             # the door linings of all floors are one object: each belongs to its own floor, whose lamps light it
deck_ = (HOME_ == "06") & (FN[:, 2] > .99) & np.isin(MAT_, [MATS.index(m) for m in ("M_pale", "M_boards") if m in MATS]) & (np.abs(P_[..., 2] - (P.B + P.STAGE[4]) + .001).max(1) < .0015); OBJ_[deck_] = "Floor_Stage"; say("stage boards", int(deck_.sum()), "sheet", int((deck_ & (TINT == 0)).sum()))      # the stage has a floor of its own, with the same rules
DOORFACE = (PART_ == "moving") & (AREA > .02) & (np.abs((N_ * FN[:, None]).sum(-1)).min(1) > .9998)             # flat door leaves get a light map like the walls
sheet = lambda: np.array([str(o).startswith("Floor_") for o in OBJ_]) & (TINT == 0) & (FN[:, 2] > .99)      # the dark sheet that closes the joints between floor boards
for _k in range(12):                                                                      # small and moving parts are lit at their corners, and the corners of a door frame stand in the floor: long triangles are halved until some lie in the open
    e = np.linalg.norm(np.roll(P_, -1, 1) - P_, axis=-1); k = e.argmax(1); mv_ = PART_ == "moving"; w = np.where(mv_, ~DOORFACE & (e.max(1) > .42), (HOME_ != "17") & ((AREA <= BIG) & (e.max(1) > .5) | (HOME_ == "06") & (AREA <= BIG) & (e.max(1) > .25) & (np.abs(FN[:, 2]) < .1) & (np.ptp(P_[..., 2], axis=1) > .8 * e.max(1)) | (e.max(1) > .7) & sheet()))
    if not w.any(): break
    t = np.nonzero(w)[0]; i = k[t]; r = np.arange(len(t)); parts = []
    for A_ in (P_, N_, U_): a, b, c = A_[t][r, i], A_[t][r, (i + 1) % 3], A_[t][r, (i + 2) % 3]; m = (a + b) / 2; parts.append((np.stack((a, m, c), 1), np.stack((m, b, c), 1)))
    P_, N_, U_ = (np.concatenate((A_[~w], x, y)) for A_, (x, y) in zip((P_, N_, U_), parts)); POLY_, MAT_, FN, AREA, TINT, PART_, HOME_, OBJ_, DOORFACE = (np.concatenate((A_[~w], A_[w], A_[w])) for A_ in (POLY_, MAT_, FN, AREA, TINT, PART_, HOME_, OBJ_, DOORFACE))
CEN = P_.mean(1); nT = len(P_)

# ------------------------------------------------------------------ which room does a face belong to
ZONES = ["outside", "shop", "loft", "venue", "stores", "backstage", "stair", "context"]
X, Y, Z = (CEN + FN * .06).T; inside = (X > 0) & (X < P.W + .02) & (Y > 0) & (Y < P.D); zone = np.zeros(nT, "i")
G_ = inside & (Z > -.05) & (Z < 3.4) & ((Y < P.LOFT_Y) & (Z < P.L - .02) | (Y >= P.LOFT_Y) | (Z < P.L - .02)); B_ = inside & (Z <= -.05) & (Z > P.B - .05); L_ = inside & ~G_ & ~B_ & (Z >= P.L - .02) & (Z < 7.4)
zone[G_] = 1; zone[L_] = 2; zone[B_] = 3; zone[G_ & (Y > 13.05)] = 4; zone[B_ & (Y > 12.95)] = 5; zone[B_ & (X < 3.0) & (Y < 2.95)] = 5
stair = inside & (X < 3.02) & (Y > 4.38) & (Y < 8.36) & (Z > P.B) & (Z < 7.2); zone[stair] = 6
roof_top = FN[:, 2] > .3; zone[(HOME_ == "02") & roof_top] = 0; zone[HOME_ == "17"] = 7
for h, z in (("03", 0), ("09", 0)): w = (HOME_ == h) & ~inside; zone[w] = z
out = (zone == 0); wall = HOME_ == "16"; zone[wall & (FN[:, 0] > -.5) & (CEN[:, 0] > P.W + .004)] = 0

# ------------------------------------------------------------------ faces pressed against something else
BV = BVHTree.FromPolygons([tuple(v) for v in P_[~wall & (HOME_ != "17")].reshape(-1, 3).tolist()], [(3 * k, 3 * k + 1, 3 * k + 2) for k in range(int((~wall & (HOME_ != "17")).sum()))])
turned = 0; hid = np.zeros(nT, bool); W_ = ((1 / 3, 1 / 3, 1 / 3), (.8, .1, .1), (.1, .8, .1), (.1, .1, .8)); clear = np.array([m in GLASS for m in MATS])[MAT_]
BOARD = np.array([str(o).startswith("Floor_") for o in OBJ_]) & (FN[:, 2] > .99); MORE = W_ + tuple(tuple(np.roll(q, k)) for q in ((.97, .015, .015), (.485, .485, .03), (.73, .24, .03), (.24, .73, .03)) for k in range(3))      # a board that a rug covers all but its end is still seen
SPOTS = np.clip(np.ceil(np.linalg.norm(np.roll(P_, -1, 1) - P_, axis=-1).max(1) / .08), 1, 20).astype(int); GRID = {k: tuple(((i + 1 / 3) / k, (j + 1 / 3) / k, 1 - (i + j + 2 / 3) / k) for i in range(k) for j in range(k - i)) if k > 2 else () for k in range(1, 21)}      # every 8 cm: half a wall can stand free although its middle is behind a bench
for t in np.nonzero(~clear & (HOME_ != "17"))[0]:
    n = Vector(FN[t].tolist()); a, b, c = P_[t].tolist(); all_ = True
    for u, v, w in (MORE if BOARD[t] else W_) + GRID[SPOTS[t]]:
        q = Vector((u * a[0] + v * b[0] + w * c[0], u * a[1] + v * b[1] + w * c[1], u * a[2] + v * b[2] + w * c[2]))
        if BV.ray_cast(q + n * .0003, n, .0045)[0] is None: all_ = False; break
    if all_:                                                                              # a single sheet drawn the wrong way round (an arrow on a wall) is turned over instead
        q = Vector(CEN[t].tolist()) - n * .0003; h = BV.ray_cast(q, -n, 60)
        if h[0] is None or h[3] > .004 and h[1].dot(n) > .2: P_[t] = P_[t][::-1].copy(); U_[t] = U_[t][::-1].copy(); N_[t] = -N_[t][::-1]; FN[t] = -FN[t]; turned += 1; all_ = False
    hid[t] = all_
SHEET = sheet(); hid &= ~SHEET
say("pressed against something", int(hid.sum()), "of", nT, "turned over", turned)

# ------------------------------------------------------------------ light map charts: neighbouring faces of one plane share a chart
emis = np.array([KIND[m][0] == "glow" for m in MATS])[MAT_]
big = (AREA > BIG) & ~hid & ~clear & ~emis & (PART_ != "moving") & (HOME_ != "17"); big |= np.array([str(o).startswith("Floor_") for o in OBJ_]) & (FN[:, 2] > .99) & ~hid; big &= ~SHEET; behind = np.zeros(nT, bool); RG = np.random.default_rng(3)                               # boards behind slats: seen only through narrow gaps, where a light map is nothing but grain
quarter = lambda T_: [q for a, b, c in T_ for ab, bc, ca in (((a + b) / 2, (b + c) / 2, (c + a) / 2),) for q in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca))]
for t in np.nonzero(big & (AREA < 1.2) & ~BOARD)[0]:
    n = Vector(FN[t].tolist()); full = True
    for tri in quarter(quarter([tuple(P_[t])])):                       # everywhere, not only in one corner
        w = RG.dirichlet((1, 1, 1), 10); h = sum(BV.ray_cast(Vector((w[k] @ np.array(tri)).tolist()) + n * .0003, n, .06)[0] is not None for k in range(10))
        if h < 5: full = False; break
    behind[t] = full
big &= ~behind; say("behind slats", int(behind.sum()))
w = np.nonzero(~hid & ~clear & ~emis & ~behind & ~SHEET & (PART_ != "moving") & (HOME_ != "17") & (AREA > 1e-5) & (np.abs((N_ * FN[:, None]).sum(-1)).min(1) > .9998))[0]; ids = lambda a: np.unique(a, axis=0, return_inverse=True)[1].ravel()      # what touches a mapped face in the same plane is a piece of the same wall: round a window the rest is cut into small triangles
g = ids(np.concatenate((np.round(FN[w] * 100), np.round((CEN[w] * FN[w]).sum(1) / .0015)[:, None], MAT_[w][:, None].astype("f4")), 1).astype("i4")); node = ids(np.stack((np.repeat(g, 3), ids(np.round(P_[w].reshape(-1, 3) / .002).astype("i4"))), 1)).reshape(-1, 3); on = big[w].copy(); had = int(on.sum())
for _r in range(80):
    at = np.zeros(node.max() + 1, bool); at[node[on]] = True; new = at[node].any(1) & ~on
    if not new.any(): break
    on |= new
big[w] = on; say("fragments added to walls", int(on.sum()) - had)
leaf = DOORFACE & (zone != 0) & ~hid & ~clear & ~emis; big |= leaf; page = np.full(nT, "", object)      # short floor boards belong to the floor
q = P.F_["Round absorber behind the drums"] if hasattr(P, "F_") else next(q for q in P.FURN if q["name"] == "Round absorber behind the drums"); big |= (FN[:, 1] < -.999) & (X > q["x0"]) & (X < q["x1"]) & (Y > q["y0"] - .12) & (Z < 0) & (AREA > .0004) & ~hid & (zone == 3) & (PART_ == "venue") & (Y > q["y0"] - .02) & (np.abs((N_ * FN[:, None]).sum(-1)).min(1) > .9998)      # the big record behind the stage
up = (zone == 2) | (CEN[:, 2] > P.L - .1); low = CEN[:, 2] < -.02
for k, w in (("out", zone == 0), ("core", (PART_ == "core") & (zone != 0) & ~up & ~low), ("core_up", (PART_ == "core") & (zone != 0) & up), ("core_low", (PART_ == "core") & (zone != 0) & low), ("shop", (PART_ == "shop") & (zone != 0)), ("loft", (PART_ == "loft") & (zone != 0)), ("venue", (PART_ == "venue") & (zone != 0)), ("moving", leaf)): page[big & w] = k
page[big & (zone == 6) & (PART_ == "core")] = "moving"                                      # the stairwell runs through all floors: one page for all of it, lit by all lamps, or a wall shows where two pages meet
PAGES = [k for k in ("out", "core", "core_up", "core_low", "shop", "loft", "venue", "moving") if (page == k).any()]; UV2 = np.zeros((nT, 3, 2), "f"); DENS, LABEL = {}, {}


def pack(sizes, side):
    """Skyline packing of (w, h) texel rectangles into a square; None if they do not fit."""
    sky = [(0, 0, side)]; pos = [None] * len(sizes)
    for k in sorted(range(len(sizes)), key=lambda q: -max(sizes[q])):
        w, h = sizes[k]; best = None
        for rot in (0, 1):
            ww, hh = (h, w) if rot else (w, h)
            for i, (x, y, _l) in enumerate(sky):
                if x + ww > side: continue
                top, j, left = y, i, ww
                while left > 0 and j < len(sky): top = max(top, sky[j][1]); left -= sky[j][2]; j += 1
                if top + hh <= side and (best is None or (top + hh, x) < best[:2]): best = (top + hh, x, top, ww, hh, rot)
        if best is None: return None
        e, x, y, ww, hh, rot = best; pos[k] = (x, y, rot); new = []
        for a, b, l in sky:
            if a + l <= x or a >= x + ww: new.append((a, b, l)); continue
            if a < x: new.append((a, b, x - a))
            if a + l > x + ww: new.append((x + ww, b, a + l - x - ww))
        new.append((x, e, ww)); new.sort(); sky = []
        for q in new:
            if sky and sky[-1][1] == q[1]: sky[-1] = (sky[-1][0], q[1], sky[-1][2] + q[2])
            else: sky.append(q)
    return pos


AREA_T = np.linalg.norm(np.cross(P_[:, 1] - P_[:, 0], P_[:, 2] - P_[:, 0]), axis=1) / 2; EARTH = np.array([KIND[m][0] == "strata" for m in MATS])[MAT_]


def upright(t, q):
    """Turns a chart so that its box is as small as possible."""
    e = (np.roll(q, -1, 1) - q).reshape(-1, 2); l = np.hypot(*e.T); best = None
    for a in {0., *(round(float(math.atan2(e[k, 1], e[k, 0])) % (math.pi / 2), 3) for k in np.argsort(-l)[:4])}:
        c, s = math.cos(a), math.sin(a); r = np.stack((q[..., 0] * c + q[..., 1] * s, q[..., 1] * c - q[..., 0] * s), -1); lo, hi = r.min((0, 1)), r.max((0, 1)); z = np.prod(hi - lo + .03)
        if best is None or z < best[0] * .97: best = (z, r, lo, hi)
    return t, best[1], best[2], best[3]


for pg in PAGES:
    T = np.nonzero(page == pg)[0]; n = FN[T]; key = np.round(n, 2) + 0.0; _u, g = np.unique(key, axis=0, return_inverse=True); g = g.ravel(); d = (CEN[T] * n).sum(1); order = np.lexsort((d, g)); charts = []
    cut = np.r_[True, (np.diff(g[order]) != 0) | (np.diff(d[order]) > .003)]; ids = np.cumsum(cut) - 1
    for c in range(ids[-1] + 1):
        t = T[order[ids == c]]; nn = FN[t[0]]; u = np.cross((0, 0, 1), nn) if abs(nn[2]) < .9 else np.array((1., 0, 0)); u = u - nn * (u @ nn); u /= np.linalg.norm(u); v = np.cross(nn, u); q = np.stack((P_[t] @ u, P_[t] @ v), -1)
        lo, hi = q.min(1) - .006, q.max(1) + .006; m = len(t); par = list(range(m))
        def find(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        ordx = np.argsort(lo[:, 0])
        for ii, a in enumerate(ordx):
            r_ = ordx[ii + 1:]; r_ = r_[:np.searchsorted(lo[r_, 0], hi[a, 0])]
            for b in r_[(lo[r_, 1] < hi[a, 1]) & (hi[r_, 1] > lo[a, 1])]:
                x, y = find(a), find(b)
                if x != y: par[x] = y
        root = np.array([find(a) for a in range(m)])
        for r in np.unique(root):
            w = root == r; whole = [upright(t[w], q[w])]; po = POLY_[t[w]]
            if len(whole[0][0]) > 2 and AREA_T[whole[0][0]].sum() < .55 * np.prod(whole[0][3] - whole[0][2]):      # a loose group, such as two rafters that meet: every board for itself if that saves room
                own = [upright(t[w][po == k], q[w][po == k]) for k in np.unique(po)]; cost = lambda L: sum(np.prod((c_[3] - c_[2]) * 70 + 5) for c_ in L)
                if cost(own) < .8 * cost(whole): whole = own
            charts += whole
    for k, (t, q, a, b) in enumerate(charts):
        if EARTH[t[0]]: charts[k] = (t, q * .4, a * .4, b * .4)                           # the block of earth needs no fine shadows
    ext = np.array([c[3] - c[2] for c in charts]); lo_, hi_ = 20., 140.; fit = None
    for _k in range(12):
        dn = (lo_ + hi_) / 2; sz = [(int(math.ceil(w * dn)) + 5, int(math.ceil(h * dn)) + 5) for w, h in ext]; q = pack(sz, PAGE) if sum(a * b for a, b in sz) < PAGE * PAGE else None
        if q: lo_ = dn; fit = (dn, sz, q)
        else: hi_ = dn
    dn, sz, pos = fit; DENS[pg] = round(dn, 1); LABEL[pg] = np.zeros((PAGE, PAGE), "i4")
    for k, ((w, h), (x, y, rot)) in enumerate(zip(sz, pos)): LABEL[pg][y:y + (w if rot else h), x:x + (h if rot else w)] = k + 1
    for (t, q, mn, _mx), (w, h), (x, y, rot) in zip(charts, sz, pos):
        e = (q - mn) * dn + 2.5
        if rot: e = np.stack((h - e[..., 1], e[..., 0]), -1)                           # quarter turn, not a mirror image
        UV2[t] = (e + (x, y)) / PAGE
    say("page", pg, "charts", len(charts), "area", round(float((ext[:, 0] * ext[:, 1]).sum()), 1), "m2, texel", round(1000 / dn, 1), "mm")

# ------------------------------------------------------------------ probes: one small triangle for every corner and direction
DRINK = np.array([m.startswith("M_liquor") or KIND[m][0] == "liquid_glass" for m in MATS])[MAT_]      # drinks take the light outside their glass, in which no lamp shines
small = ~hid & (page == ""); ts = np.nonzero(small)[0]; flat = np.abs((N_[ts] * FN[ts][:, None]).sum(-1)).min(1) > .9998; n = np.where(flat[:, None, None], FN[ts][:, None], N_[ts]); v = CEN[ts][:, None] - P_[ts]; l = np.linalg.norm(v, axis=-1, keepdims=True); pp = P_[ts] + v * np.minimum(.35, .015 / np.maximum(l, 1e-6)) + n * np.where(SHEET[ts], .012, np.where(DRINK[ts], np.where(FN[ts][:, 2] > .7, .10, .014), OFF))[:, None, None]
cfg = np.where(np.isin(zone[ts], (0,)), 0, 1)                                         # 0 = as it stands in the studio, 1 = closed house
key = np.concatenate((np.round(pp.reshape(-1, 3) / .006), np.round(n.reshape(-1, 3) * 3), np.repeat(cfg, 3)[:, None]), 1).astype("i4"); _u, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel()
Q = dict(p=pp.reshape(-1, 3)[first], n=n.reshape(-1, 3)[first], cfg=np.repeat(cfg, 3)[first]); nq = len(first)
# fourteen points on every sleeve: front and back 3 and 14 mm under the top edge and at a third of the height, both sides, top and bottom edge, front and back near both sides
SL = P.SL if hasattr(P, "SL") else .315; sp, sn = [], []
for nm, M, right in sleeves:
    lo, hi = cache.setdefault("box " + nm, (lambda r: (r["p"].reshape(-1, 3).min(0), r["p"].reshape(-1, 3).max(0)))(mesh_arrays(bpy.data.objects[nm]))); cx = (lo[0] + hi[0]) / 2; h = hi[2] - lo[2]
    cy = (lo[1] + hi[1]) / 2
    for q, a, s in (*(((cx, y_, z_), 1, s_) for y_, s_ in ((lo[1], -1), (hi[1], 1)) for z_ in (hi[2] - .003, hi[2] - .014, lo[2] + h * .35)), ((lo[0], cy, lo[2] + h * .5), 0, -1), ((hi[0], cy, lo[2] + h * .5), 0, 1), ((cx, cy, hi[2]), 2, 1), ((cx, cy, lo[2]), 2, -1), *(((x_, y_, lo[2] + h * .5), 1, s_) for y_, s_ in ((lo[1], -1), (hi[1], 1)) for x_ in (lo[0] + .02, hi[0] - .02))):
        d = M[:3, a] * s; d = d / np.linalg.norm(d); sp.append(M[:3, :3] @ np.array(q) + M[:3, 3] + d * OFF); sn.append(d)
Q = dict(p=np.concatenate((Q["p"], np.array(sp, "f"))), n=np.concatenate((Q["n"], np.array(sn, "f"))), cfg=np.concatenate((Q["cfg"], np.ones(len(sp), "i"))))
MID = np.nonzero(AREA[ts] > 2e-4)[0]; m = n[MID].mean(1); m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-6); at = len(Q["p"])                       # and one in the middle of every larger piece, for the pieces whose corners are covered: the shell of a drum ends under its hoops
def covered(a, b):                                                                        # something within 12 mm, or the point stands inside a solid: the next face is met from behind
    a, b = Vector(a), Vector(b); hit = BV.ray_cast(a, b, .04); return hit[0] is not None and (hit[3] < .012 or hit[1].dot(b) > .2)
COVER = np.array([covered(a, b) for a, b in zip(Q["p"][:nq].tolist(), Q["n"][:nq].tolist())])[inv].reshape(-1, 3)
Q = dict(p=np.concatenate((Q["p"], CEN[ts[MID]] + m * OFF)), n=np.concatenate((Q["n"], m)), cfg=np.concatenate((Q["cfg"], cfg[MID])))
SOFT_ = []; SLAT = []                                                                                 # large boards behind slats: along a level line across them, something stands close by and leaves off again many times
for t in np.nonzero((page != "") & (np.abs(FN[:, 2]) < .1) & (AREA > .05))[0]:
    e = P_[t] - np.roll(P_[t], 1, 0); k_ = np.argmax(np.abs(e[:, :2]).max(1)); s_ = np.linspace(.03, .97, 600)[:, None]; pt = CEN[t] + (s_ - .5) * e[k_] * .6; n_ = Vector(FN[t].tolist()); h_ = np.array([BV.ray_cast(Vector(x_.tolist()) + n_ * .0005, n_, .05)[0] is not None for x_ in pt])
    if .65 < h_.mean() < .95 and np.abs(np.diff(h_.astype(int))).sum() / max(np.linalg.norm(e[k_]) * .56, .1) > 30: SLAT.append(int(t))      # gaps of a centimetre; where they are wider the map is right as it is
say("large boards behind slats", [(MATS[MAT_[t]], str(page[t]), CEN[t].round(2).tolist()) for t in SLAT])
say("small triangles", len(ts), "probes", nq, "+", len(sp), "for sleeves +", len(MID), "in the middle, covered corners", int(COVER.sum()))

# ------------------------------------------------------------------ bake
pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "HIP"; pr.get_devices()
for q in pr.devices: q.use = q.type == "HIP"
S.render.engine = "CYCLES"; S.cycles.device = "GPU"; S.cycles.samples = SPP; S.cycles.use_adaptive_sampling = False; S.cycles.use_denoising = False; S.render.use_persistent_data = False; S.cycles.max_bounces = 8; S.cycles.diffuse_bounces = 6; S.cycles.sample_clamp_indirect = 4
S.render.bake.use_selected_to_active = False; S.render.bake.margin = 6
# as little memory as possible: no undo copies, no search tree any more, printed sheets at 1024 (light that has bounced off a sleeve does not show its small print), finished maps on the disk
bpy.context.preferences.edit.use_global_undo = False; bpy.context.preferences.edit.undo_steps = 0; del BV, key, _u, first, pp, v, l, n, sp, sn; cache.clear(); S.render.use_simplify = True
PARK = os.path.join(OUT, "park"); shutil.rmtree(PARK, ignore_errors=True); os.makedirs(PARK, exist_ok=True)


def park(a):
    """What is not needed while the light is traced waits on the disk; it reads like any other array."""
    p = os.path.join(PARK, f"{len(os.listdir(PARK)):02d}.npy"); np.save(p, a); return np.load(p, mmap_mode="c")


P_, N_, U_, POLY_, MAT_, FN, AREA, TINT, CEN, UV2, inv, COVER = (park(a_) for a_ in (P_, N_, U_, POLY_, MAT_, FN, AREA, TINT, CEN, UV2, inv, COVER)); Q = {k_: park(a_) for k_, a_ in Q.items()}; LABEL = {k_: park(a_) for k_, a_ in LABEL.items()}; gc.collect()
try: S.cycles.texture_limit_render = "1024"
except (AttributeError, TypeError) as e_: say("texture size not limited:", e_)
try: S.render.bake.margin_type = "EXTEND"
except TypeError: pass
white = bpy.data.materials.new("BAKE_White"); nt = white.node_tree; b = next(n_ for n_ in nt.nodes if n_.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (1, 1, 1, 1); b.inputs["Roughness"].default_value = 1; b.inputs["Specular IOR Level"].default_value = 0; im_node = nt.nodes.new("ShaderNodeTexImage"); nt.nodes.active = im_node; im_node.select = True
C_REC = bpy.data.collections.new("BAKE"); S.collection.children.link(C_REC)


def receiver(name, tri, uv):
    me = bpy.data.meshes.new(name); m = len(tri); me.vertices.add(3 * m); me.vertices.foreach_set("co", tri.astype("f").ravel()); me.loops.add(3 * m); me.loops.foreach_set("vertex_index", np.arange(3 * m, dtype="i")); me.polygons.add(m); me.polygons.foreach_set("loop_start", np.arange(0, 3 * m, 3, dtype="i"))
    try: me.polygons.foreach_set("loop_total", np.full(m, 3, "i"))
    except (AttributeError, TypeError, RuntimeError): pass
    me.update(calc_edges=True); u = me.uv_layers.new(name="L"); u.data.foreach_set("uv", uv.astype("f").ravel()); me.materials.append(white); ob = bpy.data.objects.new(name, me); C_REC.objects.link(ob)
    for k in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter", "visible_shadow"): setattr(ob, k, False)
    return ob


def shape(name):
    """Corners and places on the sheet of everything that catches light for one map. Built when its turn comes: together they would fill the memory."""
    if name == "ground": return c4[[[0, 1, 2], [0, 2, 3]]], ((q4 + 1) / 2)[[[0, 1, 2], [0, 2, 3]]]
    if name in PAGES: w = page == name; return P_[w] + FN[w][:, None] * LIFT, UV2[w]
    w = PROBE[name]; side = side_of(w); n = Q["n"][w]; u = np.cross(n, np.where(np.abs(n[:, 2:]) < .9, (0., 0, 1), (1., 0, 0))); u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(n, u); p = Q["p"][w]; e = .0008
    k = np.arange(len(w)); ij = np.stack((k % side, k // side), -1).astype("f"); return np.stack((p - u * e - v * e, p + u * e - v * e, p + v * e), 1), (ij[:, None] + np.array(((.08, .08), (.92, .08), (.5, .92)))) / side


side_of = lambda w: int(math.ceil(math.sqrt(len(w)) / 64) * 64)
JOBS = [(pg, PAGE, pg != "out") for pg in PAGES]                                          # name, side, closed house?
gz = min((bpy.data.objects["Studio_Sweep"].matrix_world @ v.co).z for v in bpy.data.objects["Studio_Sweep"].data.vertices) + .003; gx, gy, gh = 4.8, 8.7, 32.0; q4 = np.array(((-1, -1), (1, -1), (1, 1), (-1, 1)), "f"); c4 = np.concatenate((q4 * gh + (gx, gy), np.full((4, 1), gz)), 1); JOBS.append(("ground", 512, False))      # the shadow of the model on the studio floor
LAMPS = [(o, o.matrix_world.translation.copy()) for o in S.objects if o.type == "LIGHT"]; PROBE = {"probe0": np.nonzero(Q["cfg"] == 0)[0], "probe1": np.nonzero((Q["cfg"] == 1) & (Q["p"][:, 2] >= -.02))[0], "probe1_low": np.nonzero((Q["cfg"] == 1) & (Q["p"][:, 2] < -.02))[0]}


def lamps_for(name):
    """Only the lamps that can reach this part of the house: a sample spent on a lamp behind a floor slab is lost and leaves grain. Whatever hangs near the open stair or in the court counts for both halves."""
    low = {"core_low": 1, "venue": 1, "probe1_low": 1, "moving": None}.get(name, 0); n = 0
    for o, p in LAMPS:
        if o.name.startswith("Backdrop_"): o.hide_render = True; continue
        both = o.data.type == "SUN" or abs(p.x) > 14 or p.y < -5 or p.y > 15.9 or (-1 < p.x < 5.2 and 2 < p.y < 9.6); o.hide_render = low is not None and not both and (p.z < -.3) != bool(low); n += not o.hide_render
    return n


JOBS += [(name_, side_of(w), name_ != "probe0") for name_, w in PROBE.items()]
JOBS = [q for q in JOBS if q[0] in PROBE] if POINTS else JOBS
col("13").hide_render = True; RES, OPEN = {}, {}; RAW = os.path.join(OUT, f"raw_{S['revision']}_{SPP}.npz")                    # the light as it was traced: what follows can be tuned without tracing it again
if os.path.exists(RAW):
    with np.load(RAW) as z_:
        for k in z_.files: a, st = k.split("|"); (OPEN.__setitem__(a, z_[k].astype("f")) if st == "open" else RES.__setitem__((a, st), z_[k].astype("f")))
    say("light taken from", os.path.basename(RAW))
STEPS = os.path.join(OUT, f"steps_{S['revision']}_{SPP}"); os.makedirs(STEPS, exist_ok=True)                          # every finished step is kept: a bake that was stopped goes on where it was


def print_of(name):
    """What a light map was calculated for: the points and their places on the sheet. A saved step is only used again for the same print."""
    a, b = shape(name); return hashlib.md5(a.astype("f").tobytes() + b.astype("f").tobytes()).hexdigest()[:10]


SEAL = {name: print_of(name) for name, _s, _c in JOBS}; gc.collect(); say("prints", SEAL)


def step(name, st, a=None):
    p = os.path.join(STEPS, f"{name}-{SEAL[name]}_{st}.npy")
    if a is None: return np.load(p, mmap_mode="c") if os.path.exists(p) else None                   # read from the disk when it is needed
    np.save(p[:-4] + "_tmp.npy", a); os.replace(p[:-4] + "_tmp.npy", p); return np.load(p, mmap_mode="c")


for closed in (() if RES else (True, False)):
    for q in ("16", "17"): col(q).hide_render = col(q).hide_viewport = not closed
    for st, f in (("day", 1), ("night", NIGHT)):
        S.frame_set(f)
        for name, side, c in JOBS:
            if c != closed: continue
            got = step(name, st)
            if got is not None:
                RES[name, st] = got
                if name in PAGES and st == "day": OPEN[name] = step(name, "open")
                say("kept", name, st); continue
            n_ = lamps_for(name)
            ob = receiver("R_" + name, *shape(name)); gc.collect()                            # no ray sees it
            if name in PAGES and st == "day":                                                 # which texels lie behind a door lining or a skirting board: open sky within 12 mm, yes or no
                im = bpy.data.images.new(f"O_{name}", side, side, alpha=False, float_buffer=True); im.pixels.foreach_set(np.full(side * side * 4, 2, "f")); im.update(); im_node.image = im; S.cycles.samples = 128; S.world.light_settings.distance = .012; [q.select_set(False) for q in bpy.context.selected_objects]; ob.select_set(True); bpy.context.view_layer.objects.active = ob
                bpy.ops.object.bake(type="AO", margin=0, use_clear=False); a = np.empty(side * side * 4, "f"); im.pixels.foreach_get(a); OPEN[name] = step(name, "open", a.reshape(side, side, 4)[..., 0].copy()); del a; bpy.data.images.remove(im)
            im = bpy.data.images.new(f"I_{name}_{st}", side, side, alpha=False, float_buffer=True); im_node.image = im; probe = name.startswith("probe"); S.render.bake.margin = 0 if probe else 6; S.cycles.samples = SPP * 4 if probe else SPP * {"out": 3, "moving": 2}.get(name, 1)      # the maps are cleaned afterwards, the points are not
            for q in bpy.context.selected_objects: q.select_set(False)
            ob.select_set(True); bpy.context.view_layer.objects.active = ob
            bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, margin=S.render.bake.margin, use_clear=True)
            a = np.empty(side * side * 4, "f"); im.pixels.foreach_get(a); a = a.reshape(side, side, 4)[..., :3].copy(); RES[name, st] = step(name, st, a); say("baked", name, st, side, "lamps", n_, "mean", a.mean((0, 1)).round(3).tolist(), "p99", round(float(np.percentile(a, 99)), 2)); bpy.data.images.remove(im); me = ob.data; bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); del a, ob, me


if not os.path.exists(RAW) and os.environ.get("SIDE_A_KEEP_RAW"): np.savez(RAW, **{f"{a}|{st}": np.minimum(v, 6e4).astype("f2") for (a, st), v in RES.items()}, **{f"{a}|open": v.astype("f2") for a, v in OPEN.items()})


def spread(a, ok, where, rounds):
    """Light creeps from texel to touching texel, inside `where` only."""
    a, ok = a * ok[..., None], ok.copy()
    for _r in range(rounds):
        v, w = np.zeros_like(a), np.zeros(ok.shape, "f")
        for d, x in ((1, 0), (-1, 0), (1, 1), (-1, 1)): m = np.roll(ok, d, x); v += np.roll(a, d, x) * m[..., None]; w += m
        new = where & ~ok & (w > 0)
        if not new.any(): break
        a[new] = v[new] / w[new][:, None]; ok |= new
    return a, ok


def fill(a, ok, surf):
    """Texels without light of their own take it from the same surface first, then from their neighbours: average over ever larger blocks, then back down."""
    a, ok = spread(a, ok, surf, 40); a, ok = spread(a, ok, np.ones_like(ok), 4)
    lv = [(a * ok[..., None], ok.astype("f"))]
    while lv[-1][1].shape[0] > 1: v, w = lv[-1]; n = v.shape[0] // 2; lv.append((v.reshape(n, 2, n, 2, 3).sum((1, 3)), w.reshape(n, 2, n, 2).sum((1, 3))))
    c = lv[-1][0] / max(1e-6, float(lv[-1][1].max()))
    for v, w in reversed(lv[:-1]): c = np.repeat(np.repeat(c, 2, 0), 2, 1); c = np.where(w[..., None] > 0, v / np.maximum(w, 1e-6)[..., None], c)
    return c


def around(a, ok, L, step, stop):
    """Mean of 5 x 5 texels, `step` apart, of the same piece of wall only. With `stop`, light that differs by more than this share does not count, so shadows keep their edges."""
    s, n = np.zeros_like(a), np.zeros(ok.shape, "f"); g = a.mean(-1)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            r = lambda q: np.roll(q, (dy * step, dx * step), (0, 1)); w = (ok & r(ok) & (r(L) == L)).astype("f") * math.exp(-(dx * dx + dy * dy) / 3.4)
            if stop: w *= np.exp(-((r(g) - g) / (stop * (g + .02))) ** 2)
            s += r(a) * w[..., None]; n += w
    return s / np.maximum(n, 1e-6)[..., None]


def valid(o):
    """Texels that belong to a surface (2 = no surface there), are open to the room and do not touch a covered one."""
    s = o < 1.5; v, n = np.zeros_like(o), np.zeros_like(o)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): m = np.roll(s, (dy, dx), (0, 1)); v += np.where(m, np.roll(o, (dy, dx), (0, 1)), 0); n += m
    c = s & (v / np.maximum(n, 1) <= .30); near = c | np.roll(c, 1, 0) | np.roll(c, -1, 0) | np.roll(c, 1, 1) | np.roll(c, -1, 1); return s & ~near


MAPS = [] if POINTS else PAGES; CALM, INNER = {}, {}                                                                                 # the same light, evened out inside each piece of wall: used where a piece is narrow and along its edges, where a denoiser would mix in its neighbours on the sheet
for pg in MAPS:
    ok = valid(OPEN[pg]); surf = OPEN[pg] < 1.5; L_ = LABEL[pg]
    lit = np.maximum(RES[pg, "day"].max(-1), RES[pg, "night"].max(-1)) > 1e-4; n_, k_ = (np.bincount(L_[q], minlength=L_.max() + 1) for q in (ok, ok & lit)); shut = ok & ~lit & (k_ > .02 * n_)[L_]      # black by day and by night on a lit wall: the strip inside a partition that stands against it. It takes the light beside it
    wide = shut.copy()                                                                    # only narrow strips: the back of a cupboard seen through the joints of its doors stays dark
    for _r in range(8): wide = wide & np.roll(wide, 1, 0) & np.roll(wide, -1, 0) & np.roll(wide, 1, 1) & np.roll(wide, -1, 1)
    for _r in range(18): wide = shut & (wide | np.roll(wide, 1, 0) | np.roll(wide, -1, 0) | np.roll(wide, 1, 1) | np.roll(wide, -1, 1))
    for _r in range(4): wide = wide & np.roll(wide, 1, 0) & np.roll(wide, -1, 0) & np.roll(wide, 1, 1) & np.roll(wide, -1, 1)      # its rim takes the light beside it, or it shows as a black line along the edge
    shut &= ~wide; ok &= ~(shut | np.roll(shut, 1, 0) | np.roll(shut, -1, 0) | np.roll(shut, 1, 1) | np.roll(shut, -1, 1)); say("inside other walls", pg, int(shut.sum())); cur = ok; far = ok.astype("f")
    for _r in range(9): cur = cur & np.roll(cur, 1, 0) & np.roll(cur, -1, 0) & np.roll(cur, 1, 1) & np.roll(cur, -1, 1); far += cur
    INNER[pg] = np.clip((far - 3) / 6, 0, 1); say("texels", pg, "with light of their own", round(float(ok.sum() / max(1, surf.sum())), 3), "black", round(float((RES[pg, "day"][ok].mean(-1) < 1e-4).mean()), 3))
    for st in ("day", "night"):
        a = RES[pg, st]; q = a * ok[..., None]
        for step, stop in ((1, 0), (2, .5), (3, .25)): q = around(q, ok, L_, step, stop)
        CALM[pg, st] = fill(q, ok, surf).astype("f"); RES[pg, st] = np.where(ok[..., None], a, CALM[pg, st])
DIM = np.array((.16, .15, .13), "f"); SHAFT = (X > P.LIFT[0] - .03) & (X < P.LIFT[1] + .03) & (Y > P.LIFT[2] - .03) & (Y < P.LIFT[3] + .03) & (Z < P.L)      # nobody lights a lift shaft; seen from above in the cut view it would look like a hole in the picture
for t in np.nonzero(SHAFT & (page != ""))[0] if MAPS else ():
    a, b = np.floor(UV2[t].min(0) * PAGE).astype(int), np.ceil(UV2[t].max(0) * PAGE).astype(int) + 1
    for D_ in (RES, CALM):
        for st in ("day", "night"): q = D_[page[t], st][a[1]:b[1], a[0]:b[0]]; np.maximum(q, DIM, out=q)
for pg in sorted({str(page[t]) for t in SLAT}) if MAPS else ():                              # behind slats the board takes the light that reaches the gaps, evenly and dimmed: texels are wider than the gaps
    box_ = [(np.floor(UV2[t].min(0) * PAGE).astype(int) - 2, np.ceil(UV2[t].max(0) * PAGE).astype(int) + 3) for t in SLAT if page[t] == pg]
    for st in ("day", "night"):
        for a, b in box_:
            a = np.maximum(a, 0); y_, x_ = slice(a[1], b[1]), slice(a[0], b[0]); own = LABEL[pg][y_, x_]; lab_ = np.bincount(own.ravel())[1:].argmax() + 1; q = RES[pg, st][y_, x_] * (own == lab_)[..., None]
            for _r in range(4): z_ = np.pad(q, ((1, 1), (1, 1), (0, 0)), mode="edge"); q = np.maximum.reduce([z_[1:-1, 1:-1], z_[2:, 1:-1], z_[:-2, 1:-1], z_[1:-1, 2:], z_[1:-1, :-2]])
            for _r in range(24): z_ = np.pad(q, ((1, 1), (1, 1), (0, 0)), mode="edge"); q = (z_[1:-1, 1:-1] * 2 + z_[2:, 1:-1] + z_[:-2, 1:-1] + z_[1:-1, 2:] + z_[1:-1, :-2]) / 6
            SOFT_.append((pg, st, y_, x_, own == lab_, q * .4))
for pg, st, y_, x_, m_, q in SOFT_:                                                       # both halves of a board are measured before one is changed
    for D_ in (RES, CALM): D_[pg, st][y_, x_] = np.where(m_[..., None], q, D_[pg, st][y_, x_])
# Open Image Denoise through the compositor; narrow pieces and edges come from the filter above, which stays inside each piece. Only the finished maps go to the disk.
TMP = os.path.join(OUT, "tmp.exr"); D = bpy.data.scenes.new("DN"); D.render.engine = "CYCLES"; D.cycles.samples = 1; D.camera = bpy.data.objects["CAM_Hero"]; D.view_settings.view_transform = "Raw"; r = D.render.image_settings; r.file_format, r.color_mode, r.color_depth = "OPEN_EXR", "RGB", "32"; D.render.resolution_percentage = 100
fx = D.compositor_effects.new("DN"); ng = bpy.data.node_groups.new("DN", "CompositorNodeTree")
for d in ("OUTPUT", "INPUT"): ng.interface.new_socket("Image", in_out=d, socket_type="NodeSocketColor")
im_, dn, go = ng.nodes.new("CompositorNodeImage"), ng.nodes.new("CompositorNodeDenoise"), ng.nodes.new("NodeGroupOutput"); ng.nodes.new("NodeGroupInput"); ng.links.new(im_.outputs["Image"], dn.inputs["Image"]); ng.links.new(dn.outputs["Image"], go.inputs[0]); fx.node_group = ng
for pg in MAPS + ["ground"] * bool(MAPS):
    for st in ("day", "night"):
        a = RES.pop((pg, st)); h, w = a.shape[:2]; D.render.resolution_x, D.render.resolution_y = w, h; im = bpy.data.images.new("P", w, h, alpha=False, float_buffer=True); q = np.ones((h, w, 4), "f"); q[..., :3] = a; im.pixels.foreach_set(q.ravel()); im.update(); im_.image = im; D.render.filepath = TMP; bpy.ops.render.render(write_still=True, scene="DN"); bpy.data.images.remove(im)
        im = bpy.data.images.load(TMP, check_existing=False); im.pixels.foreach_get(q := np.empty(w * h * 4, "f")); bpy.data.images.remove(im); q = q.reshape(h, w, 4)[..., :3]; gone = float(np.abs(q - a).mean())
        if pg in PAGES: q = q * INNER[pg][..., None] + CALM.pop((pg, st)) * (1 - INNER[pg][..., None])
        np.save(os.path.join(OUT, f"clean_{pg}_{st}.npy"), q.astype("f2")); say("clean", pg, st, "noise removed", round(gone, 4), "mean", round(float(a.mean()), 3), round(float(q.mean()), 3))
os.path.exists(TMP) and os.remove(TMP)

# ------------------------------------------------------------------ hand over
light = {}
for st in ("day", "night"):
    a = np.zeros((len(Q["p"]), 3), "f")
    for name_, w in PROBE.items(): a[w] = RES[name_, st].reshape(-1, 3)[:len(w)]
    light[st] = a
LV = {st: np.zeros((nT, 3, 3), "f") for st in light}
for st in light: LV[st][ts] = light[st][:nq][inv].reshape(-1, 3, 3)
both = lambda a, b: a.max(-1) + b.max(-1); mid = {st: light[st][at:] for st in light}; a, b = LV["day"][ts], LV["night"][ts]; dim = (COVER[MID] | (both(a, b)[MID] < 2e-4)) & (both(a, b)[MID] < .3 * both(mid["day"], mid["night"])[:, None]); say("covered corners lit from the middle", int(dim.sum()))
for st, a in (("day", a), ("night", b)): a[MID] = np.where(dim[..., None], mid[st][:, None], a[MID]); LV[st][ts] = a
shut = np.maximum(LV["day"][ts].max(-1), LV["night"][ts].max(-1)) < 2e-4; some = shut.any(1) & ~shut.all(1); say("corners inside something", int(shut[some].sum()))      # a corner that stands inside the floor or a wall takes the light of the other corners
for st in LV: a = LV[st][ts]; w = ~shut[some]; m = (a[some] * w[..., None]).sum(1) / w.sum(1)[:, None]; a[some] = np.where(w[..., None], a[some], m[:, None]); LV[st][ts] = a
# corners that meet in one point and look the same way share their light; round tops and other many-sided faces get an even gradient on top of it
key = np.concatenate((np.round(P_[ts].reshape(-1, 3) / .004), np.round(np.where(flat[:, None, None], FN[ts][:, None], N_[ts]).reshape(-1, 3) * 4), np.repeat(cfg, 3)[:, None]), 1).astype("i4"); _u, g = np.unique(key, axis=0, return_inverse=True); g = g.ravel(); cnt = np.bincount(g)[:, None]
nk = len(cnt); E3 = g.reshape(-1, 3); ea, eb = np.concatenate([E3[:, i] for i in range(3)]), np.concatenate([E3[:, (i + 1) % 3] for i in range(3)]); el = np.concatenate([np.linalg.norm(P_[ts][:, i] - P_[ts][:, (i + 1) % 3], axis=1) for i in range(3)]); nn = np.where(flat[:, None, None], FN[ts][:, None], N_[ts]); same = np.concatenate([(nn[:, i] * nn[:, (i + 1) % 3]).sum(1) for i in range(3)]) > .8; ew = np.exp(-(el / .07) ** 2) * same; ew[el < 1e-6] = 0
po = POLY_[ts]; _u, pi, pc = np.unique(po, return_inverse=True, return_counts=True); many = np.nonzero(pc >= 6)[0]; order = np.argsort(pi.ravel(), kind="stable"); start = np.r_[0, np.cumsum(pc)]
for st in LV:
    a = LV[st][ts].reshape(-1, 3); s_ = np.stack([np.bincount(g, a[:, c]) for c in range(3)], -1) / cnt
    for _r in range(7): s_ = (s_ + np.stack([np.bincount(ea, ew * s_[eb, c], nk) + np.bincount(eb, ew * s_[ea, c], nk) for c in range(3)], -1)) / (1 + np.bincount(ea, ew, nk) + np.bincount(eb, ew, nk))[:, None]      # and a little of the light of their closest neighbours
    a = s_[g].reshape(-1, 3, 3).astype("f")
    for k in many:
        t = order[start[k]:start[k + 1]]; x = P_[ts[t]].reshape(-1, 3); x = x - x.mean(0)
        if np.abs(x).max() > .9: continue
        y = a[t].reshape(-1, 3); A_ = np.concatenate((x, np.ones((len(x), 1), "f")), 1); f_ = A_ @ np.linalg.lstsq(A_, y, rcond=1e-3)[0]; a[t] = (.25 * y + .75 * np.clip(f_, y.min(0), y.max(0))).reshape(-1, 3, 3)
    LV[st][ts] = a; LV[st][behind] *= .4                                                     # boards behind slats: the gaps let less than half of the light through
    LV[st][SHAFT & small] = np.maximum(LV[st][SHAFT & small], DIM)
# the upright sides of the shop windows in the front wall belong to the street, but what shows of them past the frames is seen from the room: they take the light of the wall beside them, a little less
SIDE = np.nonzero((HOME_ == "01") & (PART_ == "core") & (zone == 0) & (np.abs(FN[:, 1]) < .3) & (P_[..., 1].min(1) > -.21) & (P_[..., 1].max(1) < .01) & (np.abs(FN[:, 2]) < .5) & (P_[..., 2].min(1) > .3) & (CEN[:, 2] < 2.7) & (MAT_ == MATS.index("M_plaster")))[0]
WALL = np.nonzero((HOME_ == "01") & (page == "core") & (FN[:, 1] > .99) & (np.abs(P_[..., 1]).max(1) < .01))[0]; seen_ = 0
for t in SIDE:
    got = []
    for c_ in range(3):
        q = P_[t, c_] - FN[t] * .06; q = q[[0, 2]]; q[1] = np.clip(q[1], P_[t, :, 2].min() + .08, P_[t, :, 2].max() - .08) if abs(FN[t, 2]) < .5 else q[1]
        A_ = P_[WALL][:, :, [0, 2]]; e1, e2, d_ = A_[:, 1] - A_[:, 0], A_[:, 2] - A_[:, 0], q - A_[:, 0]; det = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; det = np.where(np.abs(det) < 1e-9, 1e-9, det)
        b_ = (d_[:, 0] * e2[:, 1] - d_[:, 1] * e2[:, 0]) / det; g_ = (e1[:, 0] * d_[:, 1] - e1[:, 1] * d_[:, 0]) / det; out_ = np.maximum(np.maximum(-b_, -g_), b_ + g_ - 1); j = int(out_.argmin())
        if out_[j] > .02: continue
        uv_ = UV2[WALL[j]]; uv_ = ((1 - b_[j] - g_[j]) * uv_[0] + b_[j] * uv_[1] + g_[j] * uv_[2]) * PAGE; x_, y_ = np.clip(uv_.astype(int), 2, PAGE - 3); got.append((c_, {st: np.median(np.load(os.path.join(OUT, f"clean_core_{st}.npy"), mmap_mode="r")[y_ - 2:y_ + 3, x_ - 2:x_ + 3].reshape(-1, 3), 0) * .75 for st in LV}))
    if len(got) < 1: continue
    for st in LV:
        m_ = np.mean([g[1][st] for g in got], 0); LV[st][t] = m_
        for c_, g in got: LV[st][t, c_] = g[st]
    page[t] = ""; seen_ += 1
say("sides of openings lit from the wall beside them", seen_, "of", len(SIDE))
dark = small & (LV["day"].max((1, 2)) < 2e-4) & (LV["night"].max((1, 2)) < 2e-4) & ~emis & ~clear; keep = ~hid & ~dark; say("never lit", int(dark.sum()), "kept", int(keep.sum()))
for part in sorted(set(PART_)):
    w = keep & (PART_ == part)
    if part == "moving": continue
    np.savez(os.path.join(OUT, f"part_{part}.npz"), p=P_[w], n=N_[w], uv=U_[w], poly=POLY_[w], mat=MAT_[w], tint=TINT[w], zone=zone[w], uv2=UV2[w], page=page[w].astype("U8"), day=LV["day"][w], night=LV["night"][w], home=HOME_[w].astype("U2"), wall=(HOME_ == "16")[w], sheet=SHEET[w])
mv = []
for nm in moving:
    ob = bpy.data.objects[nm]; w = keep & (OBJ_ == nm); S.frame_set(1); M1 = np.array(ob.matrix_world, "f"); S.frame_set(NIGHT); M2 = np.array(ob.matrix_world, "f"); np.savez(os.path.join(OUT, f"move_{nm}.npz"), p=P_[w], n=N_[w], uv=U_[w], poly=POLY_[w], mat=MAT_[w], tint=TINT[w], zone=zone[w], uv2=UV2[w], page=page[w].astype("U8"), day=LV["day"][w], night=LV["night"][w])
    mv.append(dict(name=nm, day=M1.tolist(), night=M2.tolist(), stored=DOWN.get(nm, M1).tolist(), spin=float(ob.get("spin_turns", 0)), **(dict(door=ob["door"], sweep=json.loads(ob["sweep"]), rest=float(ob["rest"])) if "door" in ob else {}), kind="door" if "door" in ob else "grille" if "grille" in ob else "gate" if "gate" in ob else "spin" if "spin_turns" in ob else "cloth" if nm == "Noren" else "still"))
S.frame_set(1); names = sorted({s[0] for s in sleeves}); lib = {}
for nm in names:
    r = mesh_arrays(bpy.data.objects[nm]); o = bpy.data.objects[nm]; lib[nm] = [dict(mat=MATS[int(r["mat"][k])], p=r["p"][k].round(5).tolist(), uv=r["uv"][k].round(6).tolist(), n=r["fn"][k].round(3).tolist()) for k in range(len(r["p"]))]
k = len(sleeves); np.savez(os.path.join(OUT, "sleeves.npz"), M=np.array([s[1] for s in sleeves]), id=np.array([names.index(s[0]) for s in sleeves], "i"), right=np.array([s[2] for s in sleeves]), day=light["day"][nq:at].reshape(k, 14, 3), night=light["night"][nq:at].reshape(k, 14, 3))
json.dump(dict(revision=S["revision"], materials=MATS, kinds=KIND, export=EXPORT, zones=ZONES, pages=PAGES, density=DENS, moving=mv, sleeves=names, sleeve_mesh=lib, samples=SPP, ground=[gx, gy, gz, gh]), open(os.path.join(OUT, "meta.json"), "w"), indent=0)
OPEN.clear(); RES.clear(); gc.collect(); shutil.rmtree(PARK, ignore_errors=True)
if not os.environ.get("SIDE_A_KEEP_STEPS"): [os.remove(os.path.join(STEPS, f_)) for f_ in os.listdir(STEPS)]; os.rmdir(STEPS)
say("DONE", S["revision"])
