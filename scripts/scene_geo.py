"""Shared by the checks, drawings and film scripts: the scene as plain geometry, with every door leaf movable.

`Geo()` holds the triangles of everything built, instances and the right-hand party wall included. The cloth of the noren is kept apart.
Left out are only lights, cameras, scale figures, the studio backdrop and the library of instanced parts.
"""
import bpy, json, math, os, sys
import numpy as np
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan as P
NOT_BUILDING = ("12", "13", "14", "15", "17", "99")
L2 = lambda a, b: math.hypot(b[0] - a[0], b[1] - a[1])


def pose(ob, t):
    """Matrix of a door leaf, t = 0 closed, 1 open."""
    q = json.loads(ob["sweep"]); t = max(0, min(1, t)); k = min(23, int(t * 24)); u = t * 24 - k; p = [a + (b - a) * u for a, b in zip(q[k], q[k + 1])]
    return Matrix.Translation(p[:3]) @ Euler(p[3:]).to_matrix().to_4x4()


class Geo:
    def __init__(self):
        wall = bpy.data.collections.get("16_Right_Party_Wall"); hid = wall and wall.hide_viewport
        if wall: wall.hide_viewport = False; bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get(); self.V, self.F, self.N, self.C = [], [], [], []; self.cloth = ([], []); self.doors = {}; seen = {}
        use = {o.name: c.name[:2] for c in bpy.data.collections if c.name[:1].isdigit() and c.name[:2] not in NOT_BUILDING for o in c.objects}
        for i in dg.object_instances:
            o = i.object; src = i.parent.name if i.is_instance else o.name
            if o.type != "MESH" or src not in use: continue
            if o.name not in seen:
                m = o.to_mesh(); m.calc_loop_triangles(); seen[o.name] = [tuple(q.co) for q in m.vertices], [tuple(t.vertices) for t in m.loop_triangles]; o.to_mesh_clear()
            v, f = seen[o.name]; M = i.matrix_world.copy(); ob = bpy.data.objects[src]
            if not i.is_instance and "door" in ob: self.doors.setdefault(ob["door"], []).append((ob, v, f)); continue
            dst = self.cloth if src == "Noren" else (self.V, self.F); k = len(dst[0]); dst[0].extend(M @ Vector(q) for q in v); dst[1].extend(tuple(k + j for j in t) for t in f)
            if dst[0] is self.V: self.N += [src] * len(f); self.C += [use[src]] * len(f)
        if wall: wall.hide_viewport = hid

    def leaf(self, ob, v, t): M = pose(ob, t); return [M @ Vector(q) for q in v]

    def tree(self, t=None, skip=None, extra=(), at={}, without=()):
        """BVH of the scene and the object name of each triangle. `without` leaves out furniture that is carried away for a concert. Doors stand at rest, or all at `t`; `at` overrides single doors; `extra` adds (name, vertices, faces)."""
        v, f, n = list(self.V), list(self.F), list(self.N)
        if without: keep = [i for i, q in enumerate(n) if q not in without]; f, n = [f[i] for i in keep], [n[i] for i in keep]
        for label, leaves in self.doors.items():
            if label == skip: continue
            for ob, lv, lf in leaves: k = len(v); v += self.leaf(ob, lv, at.get(label, ob["rest"] if t is None else t)); f += [tuple(k + j for j in q) for q in lf]; n += [ob.name] * len(lf)
        for nm, ev, ef in extra: k = len(v); v += [Vector(q) for q in ev]; f += [tuple(k + j for j in q) for q in ef]; n += [nm] * len(ef)
        return BVHTree.FromPolygons(v, f), n


# ------------------------------------------------------------------ routes as lines in space
MID = {"SIDE B": [(.70, P.Y0 + .02), (.70, P.DN_L + .30), (.95, P.DN_L + .70), (1.99, P.DN_L + .70), (2.24, P.DN_L + .30), (2.24, P.Y0 - .02)],
       "Loft": [(2.24, P.Y0 + .02), (2.24, P.UP_L + .30), (1.99, P.UP_L + .70), (.95, P.UP_L + .70), (.70, P.UP_L + .30), (.70, P.Y0 - .02)],
       "Court": [(4.72, 16.90), (6.90, 16.90), (7.64, 16.92), (7.64, 18.03), (6.90, 18.05), (4.68, 18.05)]}


def legs(route):
    """A route of plan.ROUTES as a list of (floor height at its start, plan points): stairs joined in one leg, the lift splits it."""
    out = []
    for lv, pts in route:
        if out:
            a = out[-1][2]; st = "SIDE B" if {a, lv} == {"G", "B"} and out[-1][1][-1][0] < 1 and out[-1][1][-1][1] < 6 else "Loft" if "L" in (a, lv) else "Court" if out[-1][1][-1][1] > 16.5 and out[-1][1][-1][0] > 4 else None
            if st: out[-1][1].extend(MID[st] + list(pts)); out[-1][2] = lv; continue
        out.append([P.FLOOR[lv], list(pts), lv])
    return [(z, p) for z, p, _ in out]


def rounded(line, r=.45, step=.04):
    """The line with its corners rounded, every `step`: (point, direction)."""
    Q = [Vector((*p, 0)) for p in line]; out = [Q[0]]
    for a, b, c in zip(Q, Q[1:], Q[2:]):
        u, v = (b - a), (c - b); d = min(r, u.length * .48, v.length * .48)
        if d < .02 or u.normalized().dot(v.normalized()) > .999: out.append(b); continue
        p, q = b - u.normalized() * d, b + v.normalized() * d; out += [p.lerp(b, t).lerp(b.lerp(q, t), t) for t in (0, .1, .2, .3, .4, .5, .6, .7, .8, .9, 1)]
    out.append(Q[-1]); res = []; left = 0
    for a, b in zip(out, out[1:]):
        L_ = (b - a).length
        if L_ < 1e-6: continue
        d = (b - a) / L_; s = left
        while s < L_: res.append((a + d * s, d)); s += step
        left = s - L_
    res.append((out[-1], res[-1][1])); return res


def path3d(B, z, line, step=.04, r=.45):
    """Walks the rounded line over the real floor from height z: (point on the floor, direction)."""
    res = []
    for p, d in rounded(line, r, step):
        hit = [q[0].z for o in ((0, 0), (.02, .03), (-.02, .03), (.02, -.03), (-.02, -.03)) if (q := B.ray_cast(Vector((p.x + d.x * o[0] - d.y * o[1], p.y + d.y * o[0] + d.x * o[1], z + .5)), Vector((0, 0, -1)), 1.2))[0]]     # a foot spans the joints between boards and tiles
        if not hit: raise ValueError(f"no floor at {p.x:.2f}, {p.y:.2f}")
        z = max(hit); res.append((Vector((p.x, p.y, z)), d))
    return res


# ------------------------------------------------------------------ bodies: rows of (height, half width, half depth, forward shift), upright, facing +X
def person(h, w, d, bag=0):
    """w, d: half breadth and half depth at the shoulders and belly, with clothes; bag: extra half breadth at hip height."""
    return [(.05, w * .62, d * 1.05, .02), (.25 * h, w * .60, d * .80, 0), (.48 * h, w * .86 + bag, d, 0), (.62 * h, w * .92 + bag, d * 1.05, .01), (.80 * h, w, d * .95, 0), (.86 * h, w * .55, d * .75, 0), (.90 * h, .085, .10, .01), (1.0 * h, .075, .09, .01)]


BODIES = {   # name: (rows, needs a step-free route, square corners)
    "child, 1.15 m": (person(1.15, .16, .11), False, False), "small adult, 1.50 m": (person(1.50, .21, .14), False, False), "average adult, 1.68 m": (person(1.68, .24, .16), False, False), "tall adult, 1.92 m": (person(1.92, .27, .17), False, False),
    "large adult with shoulder bag, 1.80 m": (person(1.80, .30, .21, .05), False, False), "wheelchair user, chair 0.70 x 1.20 m": ([(.05, .35, .60, 0), (.70, .35, .60, 0), (.76, .33, .38, -.10), (1.12, .27, .22, -.18), (1.32, .10, .12, -.18)], True, True),
    "one person carrying a table, 0.70 m": ([(.05, .20, .14, -.24), (.60, .22, .16, -.24), (.62, .35, .35, .14), (.80, .35, .35, .14), (.82, .24, .17, -.24), (1.44, .24, .16, -.24), (1.72, .10, .12, -.24)], False, False),
    "staff with a loaded hand truck, 0.50 x 0.95 m": ([(.05, .25, .475, 0), (1.10, .25, .475, 0), (1.15, .24, .20, -.25), (1.45, .24, .16, -.25), (1.70, .10, .12, -.25)], True, True)}


def solid(rows, square=False, n=20):
    """Closed mesh of a body, standing at the origin."""
    v, f = [], []; e = .35 if square else 1.0
    for z, w, d, x in rows:
        for k in range(n):
            a = math.tau * k / n; c, s = math.cos(a), math.sin(a); v.append((x + d * math.copysign(abs(c) ** e, c), w * math.copysign(abs(s) ** e, s), z))
    for r in range(len(rows) - 1): f += [(r * n + k, r * n + (k + 1) % n, (r + 1) * n + (k + 1) % n, (r + 1) * n + k) for k in range(n)]
    f += [tuple(range(n))[::-1], tuple((len(rows) - 1) * n + k for k in range(n))]; return v, f


def placed(mesh, p, d, lift=0):
    M = Matrix.Translation((p.x, p.y, p.z + lift)) @ Matrix.Rotation(math.atan2(d.y, d.x), 4, "Z"); return [M @ Vector(q) for q in mesh[0]], mesh[1]
