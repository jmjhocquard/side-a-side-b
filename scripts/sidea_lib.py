"""SIDE A - geometry, material and Geometry Nodes helpers (Blender 5.3, bpy only)."""
import bpy
import numpy as np, bmesh, math, os, random, sys, zlib
from mathutils import Matrix, Vector, Euler

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ATLAS = os.path.join(ROOT, "blender", "textures", "side_a_atlas.png")
WEB = os.environ.get("SIDE_A_LOD") == "web"          # the same house with fewer facets, for the browser: no rounded edges, coarser circles, flat lettering
FONT = os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles", "fonts", "Noto Sans CJK Regular.woff2")


def lin(h, a=1.0):
    h = h.lstrip("#")
    v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*[c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in v], a)


def seed(name):
    """Stable seed (str hash() changes between runs)."""
    return zlib.crc32(name.encode()) % 9973


def T(x=0, y=0, z=0):
    return Matrix.Translation((x, y, z))


def R(deg, axis):
    return Matrix.Rotation(math.radians(deg), 4, axis)


FACE_FRONT = R(90, "X")                    # XY drawing -> faces -Y (street)
FACE_RIGHT = R(90, "Z") @ R(90, "X")       # XY drawing -> faces +X (section side)
FACE_LEFT = R(-90, "Z") @ R(90, "X")       # XY drawing -> faces -X

# ------------------------------------------------------------------ mesh builder
_box_cache = {}


def _box_data(sx, sy, sz, bevel):
    if WEB: bevel = 0
    key = (round(sx, 4), round(sy, 4), round(sz, 4), round(bevel, 4))
    if key in _box_cache:
        return _box_cache[key]
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
    flat = set()
    if bevel > 0:
        b = min(bevel, min(sx, sy, sz) * .3)
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=b, segments=2, profile=.5, affect="EDGES")
    vs = [v.co.copy() for v in bm.verts]
    bm.verts.index_update()
    fs, sm = [], []
    for f in bm.faces:
        fs.append([v.index for v in f.verts])
        sm.append(max(abs(c) for c in f.normal) < .999)
    bm.free()
    _box_cache[key] = (vs, fs, sm)
    return _box_cache[key]


class G:
    """Accumulates primitives into one mesh with per-part UVs (metres, grain along U) and tint."""

    def __init__(self, seed=0):
        self.v, self.f, self.m, self.s, self.uv, self.t = [], [], [], [], [], []
        self.mats = []
        self.rnd = random.Random(seed)
        self.grain = None          # 0, 1 or 2 forces the grain along X, Y or Z

    def _mi(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def add(self, verts, faces, mat, M=None, uv=None, smooth=True, tint=None):
        n, mi = len(self.v), self._mi(mat)
        t = self.rnd.random() if tint is None else tint
        if M is not None:
            verts = [M @ Vector(p) for p in verts]
            if M.to_3x3().determinant() < 0:            # mirrored placement: keep normals outward
                if uv:
                    q, c = [], 0
                    for f in faces: q += uv[c:c + len(f)][::-1]; c += len(f)
                    uv = q
                faces = [f[::-1] for f in faces]
        self.v.extend(tuple(p) for p in verts)
        k = 0
        for i, f in enumerate(faces):
            self.f.append([n + j for j in f])
            self.m.append(mi)
            self.s.append(smooth[i] if isinstance(smooth, list) else smooth)
            self.t.append(t)
            for _ in f:
                self.uv.append(uv[k] if uv else (0.0, 0.0))
                k += 1

    def box(self, c, size, mat, bevel=.004, rot=None, tint=None):
        """Bevelled box: centre, size. UV U axis follows the longest side.
        Sizes vary by up to 2.4 mm, like real joinery, so crossing members never share a plane."""
        if bevel > 0 and min(size) > .012:
            size = tuple(round(v - self.rnd.uniform(0, .0024), 4) for v in size)
        vs, fs, sm = _box_data(*size, bevel)
        L = max(range(3), key=lambda i: size[i]) if self.grain is None else self.grain
        ou, ov = self.rnd.uniform(0, 50), self.rnd.uniform(0, 50)
        uv = []
        long_ = size[L] > 1.7 * sorted(size)[1]
        for f in fs:
            a, b, d = (vs[f[0]], vs[f[1]], vs[f[2]])
            nrm = (b - a).cross(d - a)
            ax = max(range(3), key=lambda i: abs(nrm[i]))
            oth = [i for i in range(3) if i != ax]
            u, w = (L, [i for i in oth if i != L][0]) if L != ax else (oth[0], oth[1])
            if L == ax and long_:
                uv.extend((vs[i][u] + 1000 + (ou % .06) - .03, vs[i][w] - .035 - ov % .05) for i in f); continue
            k = .12 if L == ax else 1
            uv.extend((vs[i][u] * k + ou, vs[i][w] + ov + ax * .37) for i in f)
        M = T(*c) @ (rot if rot else Matrix())
        self.add(vs, fs, mat, M, uv, list(sm), tint)

    def span(self, x0, x1, y0, y1, z0, z1, mat, bevel=.004, tint=None):
        self.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), mat, bevel, None, tint)

    def cells(self, xs, ys, zs, solid, mat):
        """Rectilinear solid on a grid. Only faces between a filled and an empty cell are made, so slabs,
        walls and excavations with openings are one clean skin. mat(centre, neighbour, axis, sign) names the material."""
        A = [sorted(set(round(v, 5) for v in q)) for q in (xs, ys, zs)]
        mid = [[(a + b) / 2 for a, b in zip(q, q[1:])] for q in A]
        N = [len(q) for q in mid]
        full = {(i, j, k) for i in range(N[0]) for j in range(N[1]) for k in range(N[2]) if solid(mid[0][i], mid[1][j], mid[2][k])}
        for c in full:
            cen = [mid[a][c[a]] for a in range(3)]
            for ax in range(3):
                for sg in (-1, 1):
                    n = list(c); n[ax] += sg
                    if tuple(n) in full: continue
                    b, d = [(1, 2), (2, 0), (0, 1)][ax]
                    pt = [0, 0, 0]; pt[ax] = A[ax][c[ax] + (sg > 0)]
                    q, uv = [], []
                    for u, w in ((0, 0), (1, 0), (1, 1), (0, 1))[::sg]:
                        pt[b], pt[d] = A[b][c[b] + u], A[d][c[d] + w]
                        q.append(tuple(pt)); uv.append((pt[b], pt[d]))
                    nb = list(cen); nb[ax] = mid[ax][n[ax]] if 0 <= n[ax] < N[ax] else pt[ax] + sg
                    self.add(q, [[0, 1, 2, 3]], mat(cen, nb, ax, sg), None, uv, False, .5)

    def lathe(self, prof, mat, M=None, n=40, a0=0, a1=360, tint=None):
        """Profile [(r, z)] revolved around Z. Radial UV: u around, v along profile."""
        # outward normals: solids need a counter-clockwise (r, z) profile, open caps must face +Z
        if WEB: n = max(3 if a1 - a0 < 200 else 7, min(n, math.ceil(math.radians(a1 - a0) * max(p[0] for p in prof) / .024)))
        pts = list(prof)
        cap = pts[0][0] < 1e-3 < pts[-1][0]
        poly = pts + [(0, pts[-1][1])] if cap else pts
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) / 2
        shut = max(pts[0][0], pts[-1][0]) < 1e-3 or math.dist(pts[0], pts[-1]) < .3 * sum(map(math.dist, pts, pts[1:]))
        if (cap and area < .05 * max(p[0] for p in pts) ** 2) or (shut and not cap and area < 0):
            prof = pts[::-1]
        full = a1 - a0 >= 360
        k = n if full else n + 1
        vs = [(r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), r * math.sin(math.radians(a0 + (a1 - a0) * i / n)), z)
              for r, z in prof for i in range(k)]
        fs, uv, gu = [], [], self.rnd.uniform(0, 40) if mat in WOODS else 0
        for j in range(len(prof) - 1):
            for i in range(n):
                i2 = (i + 1) % k
                fs.append([j * k + i, j * k + i2, (j + 1) * k + i2, (j + 1) * k + i])
                if mat in WOODS and max(prof[j][0], prof[j + 1][0]) > .08 and abs(prof[j][1] - prof[j + 1][1]) < .5 * abs(prof[j][0] - prof[j + 1][0]): uv += [(vs[q][0] + gu, vs[q][1] + gu) for q in fs[-1]]
                elif mat in WOODS: c_ = math.tau * max(prof[j][0], prof[j + 1][0]) / n; za, zb = prof[j][1] + gu, prof[j + 1][1] + gu; uv += [(za, i * c_ + gu), (za, (i + 1) * c_ + gu), (zb, (i + 1) * c_ + gu), (zb, i * c_ + gu)]      # turned wood: grain along the axis
                else: uv += [(i / n, j * .1), ((i + 1) / n, j * .1), ((i + 1) / n, j * .1 + .1), (i / n, j * .1 + .1)]
        self.add(vs, fs, mat, M, uv, True, tint)

    def cyl(self, p, r, h, mat, n=24, bevel=.003, axis="Z", r2=None, tint=None):
        """Closed cylinder / cone from base point p along axis with chamfered rims."""
        r2 = r if r2 is None else r2
        b = min(bevel, h * .3, r * .4)
        M = T(*p) @ {"Z": Matrix(), "X": R(90, "Y"), "Y": R(-90, "X")}[axis]
        self.lathe([(1e-4, 0), (r, 0), (r2, h), (1e-4, h)] if WEB else [(1e-4, 0), (r - b, 0), (r, b), (r2, h - b), (r2 - b, h), (1e-4, h)], mat, M, n, tint=tint)

    def tube(self, pts, r, mat, n=8, M=None, closed=False, tint=None):
        """r: one radius, or one for every point."""
        pts = [Vector(p) for p in pts]; rs = list(r) if isinstance(r, (list, tuple)) else [r] * len(pts); r = max(rs)
        if WEB: n = min(n, 4 if r < .005 else 5 if r < .012 else 7 if r < .03 else 10)
        N = len(pts)
        up = Vector((0, 0, 1))
        vs, fs, uv = [], [], []
        prev = None
        for i, p in enumerate(pts):
            a = pts[i - 1] if (i or closed) else p
            b = pts[(i + 1) % N] if (i < N - 1 or closed) else p
            d = (b - a).normalized()
            if prev is None:
                x = d.cross(up if abs(d.z) < .95 else Vector((1, 0, 0))).normalized()
            else:
                x = (prev - d * prev.dot(d)).normalized()
            prev = x
            y = d.cross(x)
            vs += [p + (x * math.cos(2 * math.pi * k / n) + y * math.sin(2 * math.pi * k / n)) * rs[i] for k in range(n)]
        for i in range(N if closed else N - 1):
            j = (i + 1) % N
            for k in range(n):
                k2 = (k + 1) % n
                fs.append([i * n + k, i * n + k2, j * n + k2, j * n + k])
                uv += [(i * .05, k / n * .05)] * 4
        if not closed:
            fs += [list(range(n))[::-1], [(N - 1) * n + k for k in range(n)]]
            uv += [(0, 0)] * (2 * n)
        self.add(vs, fs, mat, M, uv, True, tint)

    def prism(self, poly, h, mat, M=None, tint=None, cap_mat=None):
        """Extrude a 2D polygon from z=0 to z=h; either direction of rotation will do."""
        if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, list(poly[1:]) + [poly[0]])) < 0: poly = poly[::-1]
        n = len(poly)
        vs = [(x, y, 0) for x, y in poly] + [(x, y, h) for x, y in poly]
        side = [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)]
        caps = [list(range(n))[::-1], [i + n for i in range(n)]]
        self.add(vs, caps, cap_mat or mat, M, [(x, y) for x, y in poly[::-1]] + list(poly), False, tint)
        self.add(vs, side, mat, M, [(0, 0)] * (4 * n), True, tint)

    def quad_uv(self, w, h, uvr, mat, M):
        """Flat centred w x h panel in XY showing atlas rect (u0, v0, u1, v1)."""
        u0, v0, u1, v1 = uvr
        self.add([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [[0, 1, 2, 3]], mat, M,
                 [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], False)

    def disc_uv(self, r, uvr, mat, M, n=64):
        u0, v0, u1, v1 = uvr
        pts = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
        self.add([(x * r, y * r, 0) for x, y in pts], [list(range(n))], mat, M,
                 [(u0 + (u1 - u0) * (x + 1) / 2, v0 + (v1 - v0) * (y + 1) / 2) for x, y in pts], False)

    def text(self, body, size, mat, M, extrude=.004, align="CENTER", bold=.0, fit=None, track=1.0, wrap=0):
        """Glyph height `size` metres, vertically centred, extruded along +Z of M; wrap = radius of the round thing it is printed on."""
        vs, fs = text_mesh(body, size, extrude, align, bold, fit, track)
        if wrap: vs = [((wrap + z) * math.sin(x / wrap), y, (wrap + z) * math.cos(x / wrap) - wrap) for x, y, z in vs]
        self.add(vs, fs, mat, M, None, False, .5)

    def ribbon(self, path, w, h, mat, M=None, closed=False):
        """Flat mitred stroke of width w along a 2D path, extruded to h."""
        P = [Vector(p) for p in path]
        n = len(P)
        vs = []
        for i, p in enumerate(P):
            a = (p - P[i - 1]).normalized() if (i or closed) else None
            b = (P[(i + 1) % n] - p).normalized() if (i < n - 1 or closed) else None
            a, b = a or b, b or a
            t = (a + b).normalized()
            nrm = Vector((-t.y, t.x))
            k = w / 2 / max(.3, nrm.dot(Vector((-a.y, a.x))))
            l, r = p + nrm * k, p - nrm * k
            vs += [(l.x, l.y, 0), (r.x, r.y, 0), (l.x, l.y, h), (r.x, r.y, h)]
        fs = []
        for i in range(n if closed else n - 1):
            q, j = i * 4, ((i + 1) % n) * 4
            fs += [[q + 2, q + 3, j + 3, j + 2], [q, j, j + 1, q + 1], [q, q + 2, j + 2, j], [q + 1, j + 1, j + 3, q + 3]]
        if not closed:
            e = (n - 1) * 4
            fs += [[0, 1, 3, 2], [e, e + 2, e + 3, e + 1]]
        self.add(vs, fs, mat, M, None, False, .5)

    def logo(self, body, size, mat, M, depth=.03, gap=.13):
        """SIDE A / SIDE B logotype: original monoline capitals built from strokes and arcs."""
        st = .168
        arc = lambda cx, cy, rx, ry, a0, a1, k=22: [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / k)),
                                                     cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / k))) for i in range(k + 1)]
        W_ = {"S": .64, "I": st, "D": .72, "E": .54, "A": .78, "B": .66, " ": .24}
        h, tot = st / 2, sum(W_[c] for c in body) + gap * (len(body) - 1)
        x = -tot / 2
        for c in body:
            w = W_[c]
            L = M @ Matrix.Scale(size, 4) @ T(x, -.5, 0)
            d = depth / size
            lift = iter(range(9))                       # tiny steps stop coplanar strokes shadowing each other
            rb = lambda p, cl=False: self.ribbon(p, st, d + min(.006, .0005 / size) * next(lift), mat, L, cl)
            if c == "S":
                r, rx = (1 - st) / 4, (w - st) / 2
                rb(arc(w / 2, 1 - h - r, rx, r, 18, 270) + arc(w / 2, h + r, rx, r, 90, -162)[1:])
            elif c == "I":
                rb([(h, 0), (h, 1)])
            elif c == "E":
                rb([(h, 0), (h, 1)])
                for y, k in ((h, 1), (.5, .9), (1 - h, 1)):
                    rb([(h, y), (w * k, y)])
            elif c == "D":
                r = (1 - st) / 2
                rb([(h, h), (w - h - r, h)] + arc(w - h - r, .5, r, r, -90, 90)[1:] + [(h, 1 - h)], True)
            elif c == "B":
                rb([(h, h)] + arc(w - h - .2, h + (.5 - h) / 2, .2, (.5 - h) / 2, -90, 90) + [(h, .5)], True)
                rb([(h, .5)] + arc(w - h - .23, .5 + (.5 - h) / 2, .2, (.5 - h) / 2, -90, 90) + [(h, 1 - h)], True)
            elif c == "A":
                a, t = .095, .178
                yi = (w / 2 - t) / (w / 2 - a)
                leg = [(0, 0), (t, 0), (w / 2, yi), (w / 2, 1), (w / 2 - a, 1)]
                self.prism(leg, d, mat, L); self.prism([(w - px, py) for px, py in leg][::-1], d, mat, L)
                e = lambda y: t + (w / 2 - t) * y / yi - .01
                self.prism([(e(.17), .17), (w - e(.17), .17), (w - e(.33), .33), (e(.33), .33)], d - .006, mat, L)
            x += w + gap

    def obj(self, name, col, M=None, parent=None, sharp=50):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        me.polygons.foreach_set("material_index", self.m)
        me.polygons.foreach_set("use_smooth", self.s)
        uv = me.uv_layers.new(name="UVMap")
        uv.data.foreach_set("uv", [c for p in self.uv for c in p])
        at = me.attributes.new("tint", "FLOAT", "FACE")
        at.data.foreach_set("value", self.t)
        for m in self.mats:
            me.materials.append(MAT[m])
        me.validate()
        bm = bmesh.new(); bm.from_mesh(me)                                  # slivers from lettering and thin bevels
        n = len(bm.faces); bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges[:]); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 1e-9], context="FACES_ONLY")
        if len(bm.faces) != n: bm.to_mesh(me)
        bm.free(); me.update(); crisp(me, sharp)
        return link(name, me, col, M, parent)


def crisp(me, sharp=50):
    """Flat panels stay flat and their rounded edges run into them: every corner next to a flat face takes that face's normal."""
    P = len(me.polygons); flat = np.zeros(P, bool); me.polygons.foreach_get("use_smooth", flat); flat = ~flat; me.set_sharp_from_angle(angle=math.radians(sharp))      # this call forgets which faces are flat
    if not flat.any(): return
    me.polygons.foreach_set("use_smooth", ~flat); me.update()
    if flat.all(): return
    n_ = len(me.loops); pn, lv, tot, cn = np.zeros(P * 3, "f"), np.zeros(n_, "i"), np.zeros(P, "i"), np.zeros(n_ * 3, "f")
    me.polygons.foreach_get("normal", pn); me.loops.foreach_get("vertex_index", lv); me.polygons.foreach_get("loop_total", tot); me.corner_normals.foreach_get("vector", cn); pn, cn = pn.reshape(-1, 3), cn.reshape(-1, 3)
    lp = np.repeat(np.arange(P), tot); fl = flat[lp]; V = len(me.vertices); s = np.zeros((V, 3)); k = np.bincount(lv[fl], minlength=V)
    for a in range(3): s[:, a] = np.bincount(lv[fl], pn[lp[fl], a], minlength=V)
    m = s / np.maximum(k, 1)[:, None]; one = (np.linalg.norm(m, axis=1) > .985) & (k > 0)                    # all flat faces at this corner look the same way
    use = ~fl & one[lv] & ((pn[lp] * m[lv]).sum(1) > math.cos(math.radians(sharp + 6)))
    if use.any(): cn[use] = m[lv][use]; at = me.attributes.new("custom_normal", "FLOAT_VECTOR", "CORNER"); at.data.foreach_set("vector", cn.astype("f").ravel()); me.update()


def soft(pts, k=6, closed=False):
    """Smooth curve through the points (Catmull-Rom): bent wood, spouts, cables, turned profiles."""
    k = max(2, k // 2) if WEB else k; P_ = [Vector(p) for p in pts]; N = len(P_); out = []; at = lambda i: P_[i % N] if closed else P_[max(0, min(N - 1, i))]
    for i in range(N if closed else N - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        for q in range(k): t = q / k; out.append(((b * 2) + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t ** 2 + (b * 3 - a - c * 3 + d) * t ** 3) / 2)
    return out if closed else out + [P_[-1]]


def link(name, data, col, M=None, parent=None):
    ob = bpy.data.objects.new(name, data)
    col.objects.link(ob)
    if parent:
        ob.parent = parent
    if M is not None:
        ob.matrix_local = M
    return ob


_font = None
_ref = {}


def text_mesh(body, size, extrude, align, bold, fit, track):
    global _font
    if _font is None:
        _font = bpy.data.fonts.load(FONT, check_existing=True)
        for key, ch in (("L", "H"), ("J", "国")):
            _ref[key] = max(p[1] for p in _raw(ch, 1, 0, "LEFT", 0, 1)[0]) - min(p[1] for p in _raw(ch, 1, 0, "LEFT", 0, 1)[0])
    jp = any(ord(c) > 0x2E80 for c in body)
    bold = min(bold, (.006 if size > .09 else 0) if jp else .016 if size >= .05 else 0); track = track if jp or size >= .05 or track != 1 else 1.045            # heavier offsets clog small counters, in kanji any offset does; small signs get no offset and a little air between the letters
    k = size / _ref["J" if jp else "L"]
    vs, fs = _raw(body, k, extrude, align, bold * k, track)
    xs, ys = [p[0] for p in vs], [p[1] for p in vs]
    s = min(1, fit / (max(xs) - min(xs))) if fit else 1
    cy = (min(ys) + max(ys)) / 2
    return [(p[0] * s, (p[1] - cy) * s, p[2]) for p in vs], fs


def _raw(body, size, extrude, align, off, track):
    cu = bpy.data.curves.new("t", "FONT")
    cu.font, cu.body, cu.size, cu.align_x, cu.offset = _font, body, size, align, off
    flat = WEB and extrude < .006; cu.space_character, cu.resolution_u, cu.extrude, cu.space_line = track, 2 if WEB else 5, 0 if flat else extrude / 2, .95
    ob = bpy.data.objects.new("t", cu)
    bpy.context.scene.collection.objects.link(ob)
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    vs = [(v.co.x, v.co.y, v.co.z + (extrude if flat else extrude / 2)) for v in me.vertices]
    fs = [list(p.vertices) for p in me.polygons]
    bpy.data.objects.remove(ob); bpy.data.curves.remove(cu); bpy.data.meshes.remove(me)
    return vs, fs


# ------------------------------------------------------------------ atlas rects
import json
SHEET = json.load(open(os.path.join(ROOT, "blender", "textures", "atlas_map.json"), encoding="utf8"))      # written by make_atlas.sh, pixels, top-left origin
ART = SHEET["art"]                                                                                          # artist, title, label, genre of every sleeve


def sheet_uv(kind, i=0, inset=0.0):
    """(u0, v0, u1, v1) of a printed item: sleeves, spines, posters, labels, window, backs, inner, cards, menu, flyers."""
    s = SHEET["b"] if kind in ("spines", "labels") else SHEET["c"] if kind == "backs" else SHEET      # second sheet: spines, centre labels; third: reverse sides
    x, y, w, h = s[kind] if kind == "menu" else s[kind][i]
    d = inset * min(w, h); n, m = s["size"] if isinstance(s["size"], list) else (s["size"],) * 2
    return ((x + d) / n, 1 - (y + h - d) / m, (x + w - d) / n, 1 - (y + d) / m)


def cover_uv(i, inset=0.0): return sheet_uv("sleeves", i, inset)
def poster_uv(i): return sheet_uv("posters", i)
def label_uv(k): return sheet_uv("labels", k)


# ------------------------------------------------------------------ materials
MAT = {}
EXPORT = {}      # name -> (hex, rough, metal, emission, alpha, atlas) used for the GLB flat set
KIND = {}        # name -> (maker, its arguments): what the browser version needs to draw the same pattern


def night_group():
    """One keyframed value that fades every practical, sign and backdrop together."""
    g = bpy.data.node_groups.get("SIDE_A_Night")
    if g:
        return g
    g = bpy.data.node_groups.new("SIDE_A_Night", "ShaderNodeTree")
    g.interface.new_socket("Night", in_out="OUTPUT", socket_type="NodeSocketFloat")
    v, o = g.nodes.new("ShaderNodeValue"), g.nodes.new("NodeGroupOutput")
    v.name = v.label = "NIGHT"
    v.outputs[0].default_value = 0
    g.links.new(v.outputs[0], o.inputs[0])
    return g


def new_mat(name, hexc, rough=.5, metal=0.0, spec=.5, coat=0.0, alpha=1.0, atlas=False, emis=None):
    m = bpy.data.materials.new("M_" + name)
    MAT[name] = m
    EXPORT[m.name] = (hexc, rough, metal, emis, alpha, atlas); f_ = sys._getframe(1); KIND[m.name] = (f_.f_code.co_name, {k: v for k, v in f_.f_locals.items() if isinstance(v, (int, float, str, tuple))})
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = lin(hexc)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["Specular IOR Level"].default_value = spec
    p.inputs["Coat Weight"].default_value = coat
    m.diffuse_color = lin(hexc)
    return m, m.node_tree, p


def _n(nt, t, **kw):
    n = nt.nodes.new(t)
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def _ramp(nt, fac, stops):
    r = _n(nt, "ShaderNodeValToRGB")
    e = r.color_ramp.elements
    while len(e) < len(stops):
        e.new(.5)
    for el, (pos, col) in zip(e, stops):
        el.position, el.color = pos, col
    nt.links.new(fac, r.inputs["Fac"])
    return r.outputs["Color"]


def _bump(nt, p, h, strength, dist):
    b = _n(nt, "ShaderNodeBump")
    b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = strength, dist
    nt.links.new(h, b.inputs["Height"]); nt.links.new(b.outputs["Normal"], p.inputs["Normal"])


def _tinted(nt, col, amount):
    """Multiply by a per-part random value so repeated boards never match."""
    a = _n(nt, "ShaderNodeAttribute", attribute_name="tint")
    mr = _n(nt, "ShaderNodeMapRange")
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 1 - amount, 1 + amount
    nt.links.new(a.outputs["Fac"], mr.inputs["Value"])
    h = _n(nt, "ShaderNodeHueSaturation")
    nt.links.new(mr.outputs[0], h.inputs["Value"]); nt.links.new(col, h.inputs["Color"])
    return h.outputs["Color"]


def shade(hexc, k):
    c = lin(hexc)
    return (min(1, c[0] * k), min(1, c[1] * k), min(1, c[2] * k), 1)


WOODS = set()


def wood(name, hexc, rough=.5, contrast=.35, grain=26, tint=.16, bump=.25):
    WOODS.add(name)
    m, nt, p = new_mat(name, hexc, rough)
    tc, mp, no = _n(nt, "ShaderNodeTexCoord"), _n(nt, "ShaderNodeMapping"), _n(nt, "ShaderNodeTexNoise")
    mp.inputs["Scale"].default_value = (1.3, grain, 1)
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value, no.inputs["Distortion"].default_value = 1.6, 5, .6
    nt.links.new(tc.outputs["UV"], mp.inputs[0]); nt.links.new(mp.outputs[0], no.inputs["Vector"])
    f = no.outputs[0]
    c = _ramp(nt, f, [(.28, shade(hexc, 1 - contrast)), (.52, lin(hexc)), (.75, shade(hexc, 1 + contrast * .5))])
    m2, n2, m3, n3 = _n(nt, "ShaderNodeMapping"), _n(nt, "ShaderNodeTexNoise"), _n(nt, "ShaderNodeMapping"), _n(nt, "ShaderNodeTexNoise")      # seen close: fibres of 2-3 mm, and open pores as short dark dashes
    m2.inputs["Scale"].default_value, m3.inputs["Scale"].default_value = (7, 260, 1), (26, 900, 1); n2.inputs["Scale"].default_value = n3.inputs["Scale"].default_value = 1.6; n2.inputs["Detail"].default_value, n3.inputs["Detail"].default_value = 3, 1
    for a_, b_ in ((m2, n2), (m3, n3)): nt.links.new(tc.outputs["UV"], a_.inputs[0]); nt.links.new(a_.outputs[0], b_.inputs["Vector"])
    v1, v2, v3 = _n(nt, "ShaderNodeMapRange"), _n(nt, "ShaderNodeMapRange"), _n(nt, "ShaderNodeMath", operation="MULTIPLY"); hv = _n(nt, "ShaderNodeHueSaturation")
    for q_, r_ in ((v1, (.38, .62, 1 - contrast * .52, 1 + contrast * .26)), (v2, (.57, .64, 1, 1 - contrast * 1.05))): [setattr(q_.inputs[k_], "default_value", x_) for k_, x_ in zip(("From Min", "From Max", "To Min", "To Max"), r_)]
    nt.links.new(n2.outputs[0], v1.inputs["Value"]); nt.links.new(n3.outputs[0], v2.inputs["Value"]); nt.links.new(v1.outputs[0], v3.inputs[0]); nt.links.new(v2.outputs[0], v3.inputs[1]); nt.links.new(v3.outputs[0], hv.inputs["Value"]); nt.links.new(c, hv.inputs["Color"]); c = hv.outputs[0]
    sx, gt = _n(nt, "ShaderNodeSeparateXYZ"), _n(nt, "ShaderNodeMath", operation="GREATER_THAN")               # end grain: growth rings, darker and rougher
    gt.inputs[1].default_value = 500
    nt.links.new(tc.outputs["UV"], sx.inputs[0]); nt.links.new(sx.outputs[0], gt.inputs[0])
    of, wv = _n(nt, "ShaderNodeVectorMath", operation="SUBTRACT"), _n(nt, "ShaderNodeTexWave", wave_type="RINGS", rings_direction="Z")
    of.inputs[1].default_value = (1000, 0, 0)
    for k_, v_ in (("Scale", 34), ("Distortion", 5.0), ("Detail", 2), ("Detail Scale", 1.5)): wv.inputs[k_].default_value = v_
    nt.links.new(tc.outputs["UV"], of.inputs[0]); nt.links.new(of.outputs[0], wv.inputs["Vector"])
    ec = _ramp(nt, wv.outputs["Fac"], [(.1, shade(hexc, .76 * (1 - contrast * .2))), (.8, shade(hexc, .84))])
    mx = _n(nt, "ShaderNodeMix", data_type="RGBA")
    ia, ib = [q for q in mx.inputs if q.type == "RGBA"]
    nt.links.new(gt.outputs[0], mx.inputs[0]); nt.links.new(c, ia); nt.links.new(ec, ib)
    c = next(o for o in mx.outputs if o.type == "RGBA")
    nt.links.new(_tinted(nt, c, tint), p.inputs["Base Color"])
    rr = _n(nt, "ShaderNodeMapRange")
    rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = rough + .12, rough - .08
    nt.links.new(f, rr.inputs["Value"]); nt.links.new(rr.outputs[0], p.inputs["Roughness"])
    _bump(nt, p, f, bump, .002)


def mottled(name, hexc, rough=.8, scale=3.0, contrast=.12, bump=.2, dist=.004, fine=60, tint=0.0, spec=.4, coat=0.0):
    """Plaster, concrete, stone, clay: broad tonal drift plus fine tooth."""
    m, nt, p = new_mat(name, hexc, rough, spec=spec, coat=coat)
    tc, a, b = _n(nt, "ShaderNodeTexCoord"), _n(nt, "ShaderNodeTexNoise"), _n(nt, "ShaderNodeTexNoise")
    a.inputs["Scale"].default_value, a.inputs["Detail"].default_value = scale, 6
    b.inputs["Scale"].default_value, b.inputs["Detail"].default_value = fine, 3
    for n in (a, b):
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    c = _ramp(nt, a.outputs[0], [(.3, shade(hexc, 1 - contrast)), (.7, shade(hexc, 1 + contrast))])
    nt.links.new(_tinted(nt, c, tint) if tint else c, p.inputs["Base Color"])
    _bump(nt, p, b.outputs[0], bump, dist)


def dado(name, hexc, paint, size=(.075, .150), top=1.20, low=-3.45, joint="#D5D3C6"):
    """Wall of a wet room: upright glazed tiles in straight courses up to `top` over the floor, painted plaster above. Floors at 0 and at `low`."""
    m, nt, p = new_mat(name, hexc, .25, spec=.5, coat=.4); tc, sep = _n(nt, "ShaderNodeTexCoord"), _n(nt, "ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])

    def math_(op, a, b=None, c=None):
        n = _n(nt, "ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if hasattr(v, "links"): nt.links.new(v, n.inputs[i])
            else: n.inputs[i].default_value = v
        return n.outputs[0]
    x, y, z = sep.outputs; zr = math_("SUBTRACT", z, math_("MULTIPLY", math_("LESS_THAN", z, -.35), low)); u = math_("ADD", x, y)
    def line(v, s, w=.0032): f = math_("FRACT", math_("DIVIDE", v, s)); return math_("LESS_THAN", math_("MINIMUM", f, math_("SUBTRACT", 1.0, f)), w / s / 2)
    j = math_("MAXIMUM", line(u, size[0]), line(zr, size[1])); up = math_("GREATER_THAN", zr, top); cell = _n(nt, "ShaderNodeTexWhiteNoise"); cb = _n(nt, "ShaderNodeCombineXYZ"); nt.links.new(math_("FLOOR", math_("DIVIDE", u, size[0])), cb.inputs[0]); nt.links.new(math_("FLOOR", math_("DIVIDE", zr, size[1])), cb.inputs[1]); nt.links.new(cb.outputs[0], cell.inputs[0])

    def mix(f, a, b):
        n = _n(nt, "ShaderNodeMix", data_type="RGBA"); q = [i for i in n.inputs if i.type == "RGBA"]; nt.links.new(f, n.inputs[0])
        for s_, v in zip(q, (a, b)):
            if isinstance(v, str): s_.default_value = lin(v)
            else: nt.links.new(v, s_)
        return next(o for o in n.outputs if o.type == "RGBA")
    c = _ramp(nt, cell.outputs["Value"], [(0, shade(hexc, .90)), (1, shade(hexc, 1.10))]); nt.links.new(mix(up, mix(j, c, joint), paint), p.inputs["Base Color"]); nt.links.new(math_("ADD", math_("MULTIPLY", math_("MAXIMUM", j, up), .55), .22), p.inputs["Roughness"])
    nt.links.new(math_("MULTIPLY", math_("SUBTRACT", 1.0, up), .4), p.inputs["Coat Weight"]); _bump(nt, p, math_("SUBTRACT", 1.0, math_("MULTIPLY", j, math_("SUBTRACT", 1.0, up))), .5, .0015)


def plain(name, hexc, rough=.5, metal=0.0, spec=.5, coat=0.0, tint=0.0):
    m, nt, p = new_mat(name, hexc, rough, metal, spec, coat)
    if tint:
        rgb = _n(nt, "ShaderNodeRGB")
        rgb.outputs[0].default_value = lin(hexc)
        nt.links.new(_tinted(nt, rgb.outputs[0], tint), p.inputs["Base Color"])
    # nothing hand-made has one roughness: slow drift on paint, fine brushing on metal
    tc, mp, no, mr = _n(nt, "ShaderNodeTexCoord"), _n(nt, "ShaderNodeMapping"), _n(nt, "ShaderNodeTexNoise"), _n(nt, "ShaderNodeMapRange")
    mp.inputs["Scale"].default_value = (60, 900, 900) if metal > .9 else (150, 150, 150)
    no.inputs["Detail"].default_value = 4; no.inputs["Scale"].default_value = 1
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = .3, .7
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = max(.02, rough - (.03 if metal > .9 else .02)), min(1, rough + (.05 if metal > .9 else .025)) if rough > .04 else rough
    nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], no.inputs["Vector"]); nt.links.new(no.outputs[0], mr.inputs["Value"]); nt.links.new(mr.outputs[0], p.inputs["Roughness"])


def fabric(name, hexc, pile=0.0, tint=.06, slub=0):
    """Woven or napped cloth: sheen at grazing angles, thread tooth, uneven dye."""
    m, nt, p = new_mat(name, hexc, .92, spec=.2)
    p.inputs["Sheen Weight"].default_value, p.inputs["Sheen Roughness"].default_value = .25 + pile, .45
    p.inputs["Sheen Tint"].default_value = shade(hexc, 1.8)
    tc, a, b = _n(nt, "ShaderNodeTexCoord"), _n(nt, "ShaderNodeTexNoise"), _n(nt, "ShaderNodeTexNoise")
    a.inputs["Scale"].default_value, a.inputs["Detail"].default_value = (7, 2) if pile else (90, 3)          # napped cloth shades in soft areas, woven cloth only from thread to thread
    mp = _n(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (520, 520, 150) if not pile else (260, 260, 260)
    b.inputs["Scale"].default_value, b.inputs["Detail"].default_value = 1, 2
    nt.links.new(tc.outputs["Object"], a.inputs["Vector"]); nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], b.inputs["Vector"])
    k = .035 + pile * .16
    nt.links.new(_tinted(nt, _ramp(nt, a.outputs[0], [(.32, shade(hexc, 1 - k)), (.68, shade(hexc, 1 + k * .7))]), tint), p.inputs["Base Color"])
    _bump(nt, p, b.outputs[0], .35, .0012)
    if slub:                                                                  # hand-woven cotton: thick and thin threads in both directions
        old = p.inputs["Base Color"].links[0].from_socket
        for sc in ((46, 46, 1150), (1150, 1150, 34)):
            m1, n1 = _n(nt, "ShaderNodeMapping"), _n(nt, "ShaderNodeTexNoise"); m1.inputs["Scale"].default_value = sc; n1.inputs["Scale"].default_value = 1; nt.links.new(tc.outputs["Object"], m1.inputs[0]); nt.links.new(m1.outputs[0], n1.inputs["Vector"])
            hs = _n(nt, "ShaderNodeHueSaturation"); mr = _n(nt, "ShaderNodeMapRange"); mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = .32, .68, 1 - slub, 1 + slub
            nt.links.new(n1.outputs[0], mr.inputs["Value"]); nt.links.new(mr.outputs[0], hs.inputs["Value"]); nt.links.new(old, hs.inputs["Color"]); old = hs.outputs[0]
        nt.links.new(old, p.inputs["Base Color"])


def atlas_mat(name, rough=.45, coat=0.0, sheet="", file=None):
    """Printed board from one of the big sheets, or from a picture of its own (`file`, inside blender/textures)."""
    m, nt, p = new_mat(name, "#FFFFFF", rough, coat=coat, atlas=file or "side_a_atlas%s.png" % sheet)
    im = _n(nt, "ShaderNodeTexImage")
    im.image = bpy.data.images.load(os.path.join(os.path.dirname(ATLAS), file) if file else ATLAS.replace(".png", sheet + ".png"), check_existing=True)
    nt.links.new(im.outputs["Color"], p.inputs["Base Color"])
    tc, n1, n2 = _n(nt, "ShaderNodeTexCoord"), _n(nt, "ShaderNodeTexNoise"), _n(nt, "ShaderNodeTexNoise")      # uncoated board: soft sheen changes, paper tooth
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 14, 3
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 900, 2
    for n in (n1, n2): nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mr = _n(nt, "ShaderNodeMapRange"); mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = rough - .10, rough + .14
    nt.links.new(n1.outputs[0], mr.inputs["Value"]); nt.links.new(mr.outputs[0], p.inputs["Roughness"])
    _bump(nt, p, n2.outputs[0], .12, .0004)


def glow(name, hexc, day, night, base=None):
    """Emissive practical. Strength runs from `day` to `night` with the shared night value."""
    m, nt, p = new_mat(name, base or hexc, .5, emis=(hexc, night, day))
    p.inputs["Emission Color"].default_value = lin(hexc)
    g = _n(nt, "ShaderNodeGroup")
    g.node_tree = night_group()
    mr = _n(nt, "ShaderNodeMapRange")
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = day, night
    nt.links.new(g.outputs[0], mr.inputs["Value"]); nt.links.new(mr.outputs[0], p.inputs["Emission Strength"])


def self_lit(name, hexc, night):
    """Let an existing material carry a little of its own colour after dark (0 by day)."""
    nt = bpy.data.materials["M_" + name].node_tree
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Emission Color"].default_value = lin(hexc)
    g, mu = _n(nt, "ShaderNodeGroup"), _n(nt, "ShaderNodeMath", operation="MULTIPLY")
    g.node_tree = night_group(); mu.inputs[1].default_value = night
    nt.links.new(g.outputs[0], mu.inputs[0]); nt.links.new(mu.outputs[0], p.inputs["Emission Strength"])


def tatami(name, hexc):
    """Woven rush: one colour per strand across the mat, a warp crease every 16 mm, soft sheen."""
    m, nt, p = new_mat(name, hexc, .72, spec=.35)
    tc, sx = _n(nt, "ShaderNodeTexCoord"), _n(nt, "ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["UV"], sx.inputs[0])
    mp, no = _n(nt, "ShaderNodeMapping"), _n(nt, "ShaderNodeTexNoise"); mp.inputs["Scale"].default_value = (420, 9, 1); no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1, 2
    nt.links.new(tc.outputs["UV"], mp.inputs[0]); nt.links.new(mp.outputs[0], no.inputs["Vector"])
    big = _n(nt, "ShaderNodeTexNoise"); big.inputs["Scale"].default_value = 3; nt.links.new(tc.outputs["UV"], big.inputs["Vector"])
    c = _ramp(nt, no.outputs[0], [(.30, shade(hexc, .84)), (.52, lin(hexc)), (.72, shade(hexc, 1.12))])
    hs, mr = _n(nt, "ShaderNodeHueSaturation"), _n(nt, "ShaderNodeMapRange"); mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = .90, 1.10
    nt.links.new(big.outputs[0], mr.inputs["Value"]); nt.links.new(mr.outputs[0], hs.inputs["Value"]); nt.links.new(c, hs.inputs["Color"])
    nt.links.new(_tinted(nt, hs.outputs[0], .05), p.inputs["Base Color"])
    out = []
    for ax, per in ((0, .0036), (1, .016)):
        mu, si = _n(nt, "ShaderNodeMath", operation="MULTIPLY"), _n(nt, "ShaderNodeMath", operation="SINE"); mu.inputs[1].default_value = 2 * math.pi / per
        nt.links.new(sx.outputs[ax], mu.inputs[0]); nt.links.new(mu.outputs[0], si.inputs[0]); ab = _n(nt, "ShaderNodeMath", operation="ABSOLUTE"); nt.links.new(si.outputs[0], ab.inputs[0]); out.append(ab.outputs[0])
    mn = _n(nt, "ShaderNodeMath", operation="MULTIPLY"); pw = _n(nt, "ShaderNodeMath", operation="POWER"); pw.inputs[1].default_value = .25
    nt.links.new(out[1], pw.inputs[0]); nt.links.new(out[0], mn.inputs[0]); nt.links.new(pw.outputs[0], mn.inputs[1])
    _bump(nt, p, mn.outputs[0], .55, .0010)


def liquid_glass(name, hexc, tint=.75):
    """Bottle glass for Cycles: clear at the centre, coloured and glossy, cheap enough for the loop."""
    m, nt, p = new_mat(name, hexc, .06, coat=.3, alpha=tint)
    fr, mr = _n(nt, "ShaderNodeLayerWeight"), _n(nt, "ShaderNodeMapRange"); fr.inputs["Blend"].default_value = .35
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = tint * .62, 1
    nt.links.new(fr.outputs["Facing"], mr.inputs["Value"]); nt.links.new(mr.outputs[0], p.inputs["Alpha"]); m.surface_render_method = "BLENDED"


def glass(name, hexc, alpha=.16, rough=.04):
    """Clear pane or thin wall: light passes straight through, faintly tinted, and only the reflection grows towards grazing angles. No white film."""
    m, nt, p = new_mat(name, hexc, rough, alpha=alpha); out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); tr, gl, fr, mx = _n(nt, "ShaderNodeBsdfTransparent"), _n(nt, "ShaderNodeBsdfAnisotropic"), _n(nt, "ShaderNodeFresnel"), _n(nt, "ShaderNodeMixShader")
    c = lin(hexc); tr.inputs["Color"].default_value = (*(1 - (1 - v) * alpha * 1.1 for v in c[:3]), 1); gl.inputs["Color"].default_value = (.96, .98, .97, 1); gl.inputs["Roughness"].default_value = rough; geo, ior = _n(nt, "ShaderNodeNewGeometry"), _n(nt, "ShaderNodeMath", operation="MULTIPLY_ADD"); ior.inputs[1].default_value, ior.inputs[2].default_value = 1 / 1.5 - 1.5, 1.5
    nt.links.new(geo.outputs["Backfacing"], ior.inputs[0]); nt.links.new(ior.outputs[0], fr.inputs["IOR"])                  # straight rays do not bend, so the far face must not reflect totally
    nt.links.new(fr.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs["Surface"]); m.surface_render_method = "BLENDED"


def vinyl(name, hexc="#070708"):
    """Black PVC with concentric groove bump so highlights break into arcs."""
    m, nt, p = new_mat(name, hexc, .27, spec=.5)
    tc, ln = _n(nt, "ShaderNodeTexCoord"), _n(nt, "ShaderNodeVectorMath", operation="LENGTH")
    mu, si = _n(nt, "ShaderNodeMath", operation="MULTIPLY"), _n(nt, "ShaderNodeMath", operation="SINE")
    mu.inputs[1].default_value = 13000                                        # about half a millimetre: fine enough to read as grooves, not ribs
    nt.links.new(tc.outputs["Object"], ln.inputs[0]); nt.links.new(ln.outputs["Value"], mu.inputs[0]); nt.links.new(mu.outputs[0], si.inputs[0])
    _bump(nt, p, si.outputs[0], .16, .0002)
    m2, n1, rr = _n(nt, "ShaderNodeMath", operation="MULTIPLY"), _n(nt, "ShaderNodeTexNoise", noise_dimensions="1D"), _n(nt, "ShaderNodeMapRange")      # tracks: loud and quiet bands, a few smooth gaps
    m2.inputs[1].default_value = 150; n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 1, 3
    rr.inputs["From Min"].default_value, rr.inputs["From Max"].default_value, rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = .35, .65, .19, .30
    nt.links.new(ln.outputs["Value"], m2.inputs[0]); nt.links.new(m2.outputs[0], n1.inputs["W"]); nt.links.new(n1.outputs[0], rr.inputs["Value"]); nt.links.new(rr.outputs[0], p.inputs["Roughness"])
    tg = _n(nt, "ShaderNodeTangent", direction_type="RADIAL", axis="Z")       # bow-tie highlight of real pressed vinyl (Cycles)
    nt.links.new(tg.outputs[0], p.inputs["Tangent"])
    p.inputs["Anisotropic"].default_value = .82
    p.inputs["Roughness"].default_value = .25
    p.inputs["Specular IOR Level"].default_value = .34


# ------------------------------------------------------------------ Geometry Nodes
def scatter_group():
    g = bpy.data.node_groups.get("SIDE_A_Scatter")
    if g:
        return g
    g = bpy.data.node_groups.new("SIDE_A_Scatter", "GeometryNodeTree")
    g.is_modifier = True
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("Library", in_out="INPUT", socket_type="NodeSocketCollection")
    s = g.interface.new_socket("Realize", in_out="INPUT", socket_type="NodeSocketBool")
    s.default_value = False
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = g.nodes.new
    gi, go = N("NodeGroupInput"), N("NodeGroupOutput")
    ci = N("GeometryNodeCollectionInfo")
    ci.inputs["Separate Children"].default_value = True
    ci.inputs["Reset Children"].default_value = True
    iop, e2r = N("GeometryNodeInstanceOnPoints"), N("FunctionNodeEulerToRotation")
    iop.inputs["Pick Instance"].default_value = True
    at = {}
    for nm, ty in (("idx", "INT"), ("rot", "FLOAT_VECTOR"), ("scl", "FLOAT")):
        a = N("GeometryNodeInputNamedAttribute")
        a.data_type = ty
        a.inputs["Name"].default_value = nm
        at[nm] = next(o for o in a.outputs if o.name == "Attribute" and o.enabled)
    rz, sw = N("GeometryNodeRealizeInstances"), N("GeometryNodeSwitch")
    sw.input_type = "GEOMETRY"
    L = g.links.new
    L(gi.outputs["Geometry"], iop.inputs["Points"]); L(gi.outputs["Library"], ci.inputs["Collection"])
    L(ci.outputs[0], iop.inputs["Instance"]); L(at["idx"], iop.inputs["Instance Index"])
    L(at["rot"], e2r.inputs[0]); L(e2r.outputs[0], iop.inputs["Rotation"]); L(at["scl"], iop.inputs["Scale"])
    L(iop.outputs[0], rz.inputs[0]); L(gi.outputs["Realize"], sw.inputs["Switch"])
    L(iop.outputs[0], sw.inputs["False"]); L(rz.outputs[0], sw.inputs["True"]); L(sw.outputs[0], go.inputs[0])
    for i, n in enumerate(g.nodes):
        n.location = ((i % 6) * 220 - 600, -(i // 6) * 260)
    return g


def scatter(name, library, pts, col):
    """pts: [(location, euler_xyz, scale, index)] -> point mesh + instancing modifier."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([p[0] for p in pts], [], [])
    me.attributes.new("idx", "INT", "POINT").data.foreach_set("value", [p[3] for p in pts])
    me.attributes.new("rot", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", [c for p in pts for c in p[1]])
    me.attributes.new("scl", "FLOAT", "POINT").data.foreach_set("value", [p[2] for p in pts])
    ob = link(name, me, col)
    md = ob.modifiers.new("Scatter", "NODES")
    md.node_group = scatter_group()
    ids = {i.name: i.identifier for i in md.node_group.interface.items_tree if i.in_out == "INPUT"}
    getattr(md.properties.inputs, ids["Library"]).value = library
    return ob


def one_way(ob):
    """Section convention for a wall on the cutting plane: nothing for rays that travel into the building (+y), solid for all others.
    Made for Cycles, which traces shadows from the lit point towards the lamp; EEVEE renders shadow maps from the lamp and gets the direction the wrong way round.
    The street side looks in and lamplight gets out, while the rooms keep their wall."""
    for sl in ob.material_slots:
        m = sl.material.copy(); m.name = sl.material.name + "_cut"; sl.material = m; nt = m.node_tree
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); src = out.inputs["Surface"].links[0].from_socket
        geo, sep, lt, tr, mx = _n(nt, "ShaderNodeNewGeometry"), _n(nt, "ShaderNodeSeparateXYZ"), _n(nt, "ShaderNodeMath"), _n(nt, "ShaderNodeBsdfTransparent"), _n(nt, "ShaderNodeMixShader")
        lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0
        nt.links.new(geo.outputs["Incoming"], sep.inputs[0]); nt.links.new(sep.outputs["Y"], lt.inputs[0]); nt.links.new(lt.outputs[0], mx.inputs[0])
        nt.links.new(src, mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs["Surface"])
    ob["export"] = "cutaway"
