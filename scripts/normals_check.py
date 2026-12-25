"""Finds parts whose surfaces face inwards. Cycles does not mind, but a browser or a game engine shows them black or not at all.

    blender -b blender/side_a.blend -P scripts/normals_check.py
"""
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import defaultdict
bad, seen, parts = defaultdict(lambda: [0, 0.0, None]), set(), 0
for o in bpy.data.objects:
    if o.type != "MESH" or o.data.name in seen or not o.users_collection or not o.users_collection[0].name[:1].isdigit(): continue
    seen.add(o.data.name); me = o.data; n = len(me.vertices)
    if not n or not len(me.polygons): continue
    co = np.empty(n * 3, "f"); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3).astype("f8"); me.calc_loop_triangles(); T = np.empty(len(me.loop_triangles) * 3, "i"); me.loop_triangles.foreach_get("vertices", T); T = T.reshape(-1, 3); P = np.empty(len(T), "i"); me.loop_triangles.foreach_get("material_index", P)
    _u, w = np.unique(np.round(co, 5), axis=0, return_inverse=True); w = w.ravel(); par = np.arange(len(_u)); t = w[T]                   # parts are joined by position, so a part made of separate faces counts as one
    lab = par.copy()
    while True:
        m = lab[t].min(1); new = lab.copy(); np.minimum.at(new, t.ravel(), np.repeat(m, 3)); new = new[new]
        if (new == lab).all(): break
        lab = new
    c = lab[t[:, 0]]; E = np.concatenate((t[:, (0, 1)], t[:, (1, 2)], t[:, (2, 0)])); ec = np.concatenate((c, c, c)); k = E.astype("i8"); a, b = k.min(1), k.max(1); key = a * len(_u) + b; sg = np.where(k[:, 0] < k[:, 1], 1, -1); keep = a != b
    uq, inv = np.unique(key[keep], return_inverse=True); s = np.bincount(inv.ravel(), sg[keep], len(uq)); open_ = set(np.unique(ec[keep][s[inv.ravel()] != 0]).tolist())          # an edge used once: the part is open, there is no inside
    q = _u[t]; vol = np.einsum("ij,ij->i", q[:, 0], np.cross(q[:, 1], q[:, 2])) / 6; ids, inv = np.unique(c, return_inverse=True); V = np.bincount(inv.ravel(), vol); parts += len(ids)
    if open_:                                                                                    # open shells, such as the front of an instrument: the empty side must be the front
        tree = BVHTree.FromPolygons(_u.tolist(), t.tolist()); n_ = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); ar = np.linalg.norm(n_, axis=1); own = inv.ravel(); order = np.argsort(own, kind="stable"); st = np.r_[0, np.cumsum(np.bincount(own))]
        for i, c_ in enumerate(ids):
            V[i] = 0 if int(c_) in open_ else V[i]
            if int(c_) not in open_: continue
            f = order[st[i]:st[i + 1]]; f = f[ar[f] > 1e-7]
            if me.materials[P[f[0]]].name.startswith("M_leaf") if len(f) and me.materials else False: continue      # leaves are single blades that cross each other
            if len(f) < 8: continue
            wrong = right = 0
            for k in f[::max(1, len(f) // 60)]:
                p = Vector(q[k].mean(0)); d = Vector(n_[k] / ar[k]); a_, b_ = tree.ray_cast(p + d * 2e-4, d, 3), tree.ray_cast(p - d * 2e-4, -d, 3); in_a, in_b = a_[0] is not None and own[a_[2]] == i, b_[0] is not None and own[b_[2]] == i
                wrong += in_a and not in_b; right += in_b and not in_a
            if wrong > 3 * right + 5: V[i] = -float(ar[f].sum()) * 1e-3; open_.discard(int(c_))
    for i in np.nonzero(V < -1e-7)[0]:
        if int(ids[i]) in open_: continue
        r = bad[(o.name, me.materials[P[np.nonzero(c == ids[i])[0][0]]].name if me.materials else "")]; r[0] += 1; r[1] += V[i]; r[2] = r[2] or tuple(round(float(v), 2) for v in (np.array(o.matrix_world) @ np.r_[q[c == ids[i]].reshape(-1, 3).mean(0), 1])[:3])
for (n, m), (k, v, at) in sorted(bad.items(), key=lambda q: q[1][1]): print("INWARD", n, m, k, "parts", round(v * 1e6, 1), "cm3 at", at)
print("NORMALS", "PASS" if not bad else "FAIL", parts, "parts,", sum(q[0] for q in bad.values()), "face inwards")
