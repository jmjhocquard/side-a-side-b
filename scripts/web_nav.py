"""Where a visitor of the browser version can walk: every spot of the finished model on which a person fits and that can be reached on foot from the street.

    blender -b blender/web_lod.blend -P scripts/web_nav.py -- SITE/data/walk.json

A grid of 10 cm. For every cell all floors are found by looking down; a slim person (0.44 m wide, 1.72 m tall) must fit there without touching anything, all doors open.
From the pavement the visitor may go to a neighbouring cell when it lies at most 20 cm higher or lower. Everything reached that way, stairs included, is written down.
"""
import bpy, sys, os, json, math, time
from collections import deque
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import plan as P
from scene_geo import Geo, solid
OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1]); T0 = time.time(); bpy.context.scene.frame_set(1); G = Geo(); B, N = G.tree(1); C = .10; X0, Y0, NX, NY = -1.2, -2.6, 122, 226
body = [solid([(.36, r, r, 0), (.60, r, r, 0), (1.45, r, r, 0), (1.72, r * .6, r * .6, 0)], n=8) for r in (.22,)][0]; F_ = [tuple(f) for f in body[1]]; V_ = [Vector(v) for v in body[0]]; DN = Vector((0, 0, -1)); H = {}
for iy in range(NY):
    for ix in range(NX):
        x, y = X0 + (ix + .5) * C, Y0 + (iy + .5) * C; z = 7.0; hs = []
        for _k in range(40):
            h = B.ray_cast(Vector((x, y, z)), DN, 12)
            if h[0] is None: break
            if h[1].z > .7 and all(abs(h[0].z - q) > .03 for q in hs): hs.append(h[0].z)
            z = h[0].z - .012
        ok = [q for q in hs if P.B - .1 < q < 3.6 and not BVHTree.FromPolygons([v + Vector((x, y, q)) for v in V_], F_).overlap(B)]
        if ok: H[ix, iy] = ok
start = (round((1.80 - X0) / C - .5), round((-1.3 - Y0) / C - .5)); z = min(H[start], key=abs); seen = {(*start, z)}; dq = deque(seen)
while dq:
    ix, iy, z = dq.popleft()
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for q in H.get((ix + dx, iy + dy), ()):
            if abs(q - z) <= .20 and (n := (ix + dx, iy + dy, q)) not in seen: seen.add(n); dq.append(n)
cells = sorted((iy * NX + ix, round(q * 100)) for ix, iy, q in seen); rooms = {f"{lv} {n}": sum(1 for ix, iy, q in seen if a < X0 + (ix + .5) * C < b and p < Y0 + (iy + .5) * C < r and abs(q - P.FLOOR[lv]) < .3) for lv, n, a, b, p, r in P.ROOMS}
json.dump(dict(revision=bpy.context.scene["revision"], x0=X0, y0=Y0, cell=C, nx=NX, ny=NY, cells=[c for q in cells for c in q]), open(OUT, "w"), separators=(",", ":"))
print("NAV", len(cells), "places", round(time.time() - T0, 1), "s | rooms not reached:", [k for k, v in rooms.items() if not v and not k.endswith("Lift") and "Open" not in k], "| least:", sorted(rooms.items(), key=lambda q: q[1])[:8])
