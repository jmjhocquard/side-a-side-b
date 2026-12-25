"""Section fills of the browser version: for every 15 cm of height, which places lie inside a wall, slab or beam and which inside the earth.

    blender -b blender/web_lod.blend -P scripts/web_cut.py -- OUTDIR

The model is made of closed bodies. Walking along a line, every surface entered counts +1 and every surface left -1; where the sum is above zero one is inside.
"""
import bpy, sys, os, json, time
import numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; OUT = os.path.abspath(A[0]); S = bpy.context.scene; S.frame_set(1); T0 = time.time(); KIND = json.loads(S["export_kinds"]); dg = bpy.context.evaluated_depsgraph_get(); T, E = [], []
HOME = {o.name for c in bpy.data.collections if c.name[:2] in ("01", "02") for o in c.objects if not o.name.startswith("GN_")} | {"Front_Bays", "Upper_Front", "Ground", "Pavement", "Rear_Lane", "Court_Ground"}
for i in dg.object_instances:
    if i.is_instance or i.object.type != "MESH" or i.object.name not in HOME: continue
    o = i.object; me = o.to_mesh(); me.calc_loop_triangles(); n = len(me.loop_triangles)
    if n:
        co = np.empty(3 * len(me.vertices), "f"); me.vertices.foreach_get("co", co); M = np.array(o.matrix_world, "f"); co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; v = np.empty(3 * n, "i"); me.loop_triangles.foreach_get("vertices", v); m = np.empty(n, "i"); me.loop_triangles.foreach_get("material_index", m)
        T.append(co[v.reshape(-1, 3)]); E.append(np.array([bool(q) and KIND.get(q.name.split(".")[0], [""])[0] == "strata" for q in me.materials] or [False])[np.clip(m, 0, max(0, len(me.materials) - 1))])
    o.to_mesh_clear()
T, E = np.concatenate(T).astype("f8"), np.concatenate(E); lo, hi = T[E].reshape(-1, 3).min(0), T[E].reshape(-1, 3).max(0); C, SUB = .04, 2; X0, Y0 = lo[0] - .1, lo[1] - .1; NX, NY = int(np.ceil((hi[0] - X0 + .1) / C)), int(np.ceil((hi[1] - Y0 + .1) / C)); Z = np.arange(-3.40, 5.95, .15) + .0137; out = np.zeros((len(Z), NY, NX, 2), "u1"); c = C / SUB
for k, z in enumerate(Z):
    for ch, sel in enumerate((~E, E)):
        t = T[sel]; s = t[..., 2] > z; w = s.any(1) & ~s.all(1); t, s = t[w], s[w]
        if not len(t): continue
        P = []                                                                            # the two points in which every triangle meets the plane, ordered by the way it faces
        for a in range(3): b = (a + 1) % 3; d = t[:, b, 2] - t[:, a, 2]; f = np.where(s[:, a] != s[:, b], (z - t[:, a, 2]) / np.where(d == 0, 1, d), np.nan); P.append(t[:, a, :2] + (t[:, b, :2] - t[:, a, :2]) * f[:, None])
        P = np.stack(P, 1); up = np.stack([(~s[:, a]) & s[:, (a + 1) % 3] for a in range(3)], 1); dn = np.stack([s[:, a] & (~s[:, (a + 1) % 3]) for a in range(3)], 1); p0, p1 = P[up], P[dn]
        yy = Y0 + (np.arange(NY * SUB) + .5) * c + 1.3e-5; acc = np.zeros((NY * SUB, NX * SUB + 1), "i4"); a, b = np.minimum(p0[:, 1], p1[:, 1]), np.maximum(p0[:, 1], p1[:, 1]); i0, i1 = np.searchsorted(yy, a), np.searchsorted(yy, b); m = np.maximum(i1 - i0, 0); r = np.repeat(np.arange(len(m)), m)
        if not len(r): continue
        row = i0[r] + np.arange(len(r)) - np.repeat(np.cumsum(m) - m, m); f = (yy[row] - p0[r, 1]) / (p1[r, 1] - p0[r, 1]); x = p0[r, 0] + f * (p1[r, 0] - p0[r, 0]); j = np.clip(np.round((x - X0) / c - .0).astype("i"), 0, NX * SUB); np.add.at(acc, (row, j), np.where(p1[r, 1] > p0[r, 1], 1, -1)); q = np.cumsum(acc, 1)[:, :-1]
        if abs(q.max()) < abs(q.min()): q = -q
        out[k, ..., ch] = ((q > 0).reshape(NY, SUB, NX, SUB).mean((1, 3)) * 255).astype("u1")
np.savez_compressed(os.path.join(OUT, "cut.npz"), a=out, x0=X0, y0=Y0, cell=C, z0=Z[0], dz=.15); print("WEB cut", out.shape, "share", [round(float(out[k].mean() / 255), 3) for k in (5, 20, 40, 60)], round(time.time() - T0, 1), "s")
