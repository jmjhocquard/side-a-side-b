"""The noren: one cloth grid per panel, and lettering that lies exactly on it.

The print is cut along the edges of the cloth triangles. In every pose each of its vertices is the same weighted mean of three cloth
vertices, plus 1.2 mm along the cloth normal, so the letters cannot sink into a fold or tear.
"""
import bmesh
from mathutils import Vector
NZ, NH, NW, NX, NV, X0, LIFT = 2.28, .85, .435, 32, 30, (.915, 1.360, 1.805, 2.250), .0012          # rail height, drop, width, grid, left edges, thickness of the print


def quads():
    """Triangles of one panel grid; the diagonal runs from (i, j) to (i + 1, j + 1)."""
    k = lambda i, j: j * (NX + 1) + i
    return [t for j in range(NV) for i in range(NX) for t in ([k(i, j), k(i, j + 1), k(i + 1, j + 1)], [k(i, j), k(i + 1, j + 1), k(i + 1, j)])]


def cut(bm, x0):
    """Split flat lettering (x = shop x, y = height) along every line of the grid."""
    lo, hi = min(v.co.x for v in bm.verts), max(v.co.x for v in bm.verts); zl, zh = min(v.co.y for v in bm.verts), max(v.co.y for v in bm.verts); a, b = NW / NX, NH / NV
    L = [((x0 + i * a, 0, 0), (1, 0, 0)) for i in range(NX + 1) if lo < x0 + i * a < hi] + [((0, NZ - j * b, 0), (0, 1, 0)) for j in range(NV + 1) if zl < NZ - j * b < zh]
    L += [((x0 + k * a, NZ, 0), (1 / a, 1 / b, 0)) for k in range(-NV, NX + 1)]                                                   # u - v = k
    for p, n in L: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-7, plane_co=p, plane_no=Vector(n).normalized())
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])


def panel(x): return max(k for k in range(len(X0)) if k == 0 or x > X0[k] - .005)


def cell(x, z):
    """Panel, grid nodes and weights for a point of the hanging cloth."""
    p = panel(x); u, v = (x - X0[p]) * NX / NW, (NZ - z) * NV / NH; i, j = max(0, min(int(u), NX - 1)), max(0, min(int(v), NV - 1)); fu, fv = u - i, v - j
    return (p, (i, j), (i + 1, j), (i + 1, j + 1), 1 - fu, fu - fv, fv) if fu >= fv else (p, (i, j), (i, j + 1), (i + 1, j + 1), 1 - fv, fv - fu, fu)


def follow(ob, key, flat=None):
    """Lay the lettering onto the cloth of `key` (a shape key, or the mesh itself). `flat`: the pose the grid is read from."""
    me = ob.data; pose = key.data if key else me.vertices; flat = flat or me.vertices; mat = [m.name for m in me.materials]; cloth = {i for p in me.polygons if "noren" in mat[p.material_index] for i in p.vertices}
    node = {}
    for i in cloth: c = flat[i].co; p = panel(c.x); node[p, round((c.x - X0[p]) * NX / NW), round((NZ - c.z) * NV / NH)] = i
    nrm = {i: Vector() for i in cloth}
    for q in me.polygons:
        if q.vertices[0] in cloth:
            a, b, c = [pose[i].co for i in q.vertices[:3]]; n = (b - a).cross(c - a)
            for i in q.vertices: nrm[i] += n
    s = -1 if sum(n.y for n in nrm.values()) > 0 else 1                                                                                # towards the street
    for i in range(len(me.vertices)):
        if i in cloth: continue
        p, a, b, c, wa, wb, wc = cell(flat[i].co.x, flat[i].co.z); a, b, c = node[p, *a], node[p, *b], node[p, *c]
        pose[i].co = pose[a].co * wa + pose[b].co * wb + pose[c].co * wc + (nrm[a].normalized() * wa + nrm[b].normalized() * wb + nrm[c].normalized() * wc).normalized() * LIFT * s
