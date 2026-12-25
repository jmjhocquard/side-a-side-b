"""Lists every pair of separate objects whose surfaces cut into each other, with the size of the shared region.

    blender -b blender/side_a.blend -P scripts/clash_check.py [-- MIN_CM]

Contact (a cup on a table, a post on a floor) shows up as a region with one side under MIN_CM, default 0.6 cm, and is not listed.
"""
import bpy, sys
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
LIM = float(a[0]) / 100 if a else .006
bpy.context.scene.frame_set(1); dg = bpy.context.evaluated_depsgraph_get(); O = []
for c in bpy.data.collections:
    if not c.name[:1].isdigit() or c.name[:2] in ("10", "11", "12", "13", "99"): continue
    for o in c.objects:
        if o.type != "MESH" or o.name.startswith("GN_"): continue
        m = o.evaluated_get(dg).to_mesh(); m.calc_loop_triangles(); v = [o.matrix_world @ q.co for q in m.vertices]; f = [tuple(t.vertices) for t in m.loop_triangles]
        if f: O.append((o.name, v, f, BVHTree.FromPolygons(v, f), [min(q[i] for q in v) for i in range(3)], [max(q[i] for q in v) for i in range(3)]))
out = []
for i, A in enumerate(O):
    for B in O[i + 1:]:
        if any(A[4][k] > B[5][k] or B[4][k] > A[5][k] for k in range(3)): continue
        ov = A[3].overlap(B[3])
        if not ov: continue
        lo, hi = [9e9] * 3, [-9e9] * 3
        for x, y in ov:                                  # region common to each touching pair of triangles
            for k in range(3):
                p, q = [A[1][j][k] for j in A[2][x]], [B[1][j][k] for j in B[2][y]]
                lo[k] = min(lo[k], max(min(p), min(q))); hi[k] = max(hi[k], min(max(p), max(q)))
        d = [h - l for l, h in zip(lo, hi)]
        if min(d) > LIM: out.append((min(d), A[0], B[0], lo, hi, len(ov)))
for d, x, y, lo, hi, n in sorted(out, reverse=True): print("CLASH %-24s %-24s %5.1f cm  x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f  (%d)" % (x, y, d * 100, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], n))
print("CLASHES", len(out), "of", len(O), "objects")
