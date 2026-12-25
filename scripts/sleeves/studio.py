"""Studio for the sleeve photographs of version 3. Every picture is a small set, built here from nothing and rendered with Cycles.

    blender -b --factory-startup -P scripts/sleeves/studio.py -- OUTDIR [NAME ...] [--px 1300] [--spp 160]

straps lanterns roof duo lane crossing cups shed swivel blocks desk are monochrome; street doors eggs mats curtain are in colour. blocks also writes a mask of its materials.
"""
import bpy, sys, os, math, random
import numpy as np
from mathutils import Vector, Matrix, noise
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from cycles_device import use_gpu
A = sys.argv[sys.argv.index("--") + 1:]
def opt(k, d):
    if k in A: i = A.index(k); v = A[i + 1]; del A[i:i + 2]; return type(d)(v)
    return d
PX, SPP = opt("--px", 1300), opt("--spp", 160); OUT, ONLY = os.path.abspath(A[0]), A[1:]                                     # absolute: Blender hangs a relative path on the root of the drive
R, S, C, pi = math.radians, math.sin, math.cos, math.pi


# ------------------------------------------------------------------ tools
def start(col=(.02, .02, .02), e=1):
    global SC; bpy.ops.wm.read_factory_settings(use_empty=True); SC = bpy.context.scene; w = bpy.data.worlds.new("w"); SC.world = w; w.use_nodes = True
    b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value, b.inputs[1].default_value = (*col, 1), e
def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c)
def mat(col, rough=.5, metal=0, emit=0, bump=0, scale=40, var=0, detail=6, stretch=(1, 1, 1), **kw):
    m = bpy.data.materials.new("m"); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); c = lin(col) if isinstance(col, str) else col
    I = b.inputs; I["Base Color"].default_value = (*c, 1); I["Roughness"].default_value, I["Metallic"].default_value = rough, metal
    if emit: I["Emission Color"].default_value, I["Emission Strength"].default_value = (*c, 1), emit
    for k, v in kw.items(): I[k.replace("_", " ")].default_value = v
    if bump or var:
        tc = t.nodes.new("ShaderNodeTexCoord"); mp = t.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = stretch; n = t.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = scale, detail
        t.links.new(tc.outputs["Object"], mp.inputs[0]); t.links.new(mp.outputs[0], n.inputs["Vector"])
        if bump: q = t.nodes.new("ShaderNodeBump"); q.inputs["Strength"].default_value, q.inputs["Distance"].default_value = min(1, bump * 10), abs(bump); t.links.new(n.outputs[0], q.inputs["Height"]); t.links.new(q.outputs[0], I["Normal"])
        if var:
            r = t.nodes.new("ShaderNodeMapRange"); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = .3, .7, 1 - var, 1 + var
            x = t.nodes.new("ShaderNodeVectorMath"); x.operation = "SCALE"; x.inputs[0].default_value = c; t.links.new(n.outputs[0], r.inputs[0]); t.links.new(r.outputs[0], x.inputs["Scale"]); t.links.new(x.outputs[0], I["Base Color"])
    return m
def paper(col, trans=.6):                                            # lets light through, as lantern paper and window blinds do
    m = bpy.data.materials.new("p"); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new("ShaderNodeOutputMaterial"); a, b, x = t.nodes.new("ShaderNodeBsdfDiffuse"), t.nodes.new("ShaderNodeBsdfTranslucent"), t.nodes.new("ShaderNodeMixShader")
    c = lin(col) if isinstance(col, str) else col; a.inputs[0].default_value = b.inputs[0].default_value = (*c, 1); x.inputs[0].default_value = trans; t.links.new(a.outputs[0], x.inputs[1]); t.links.new(b.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], o.inputs[0]); return m
def mesh(V, F, m, smooth=False, M=None, cols=None):
    me = bpy.data.meshes.new("o"); me.from_pydata([tuple(v) for v in V], [], F); me.materials.append(m) if not isinstance(m, list) else [me.materials.append(q) for q in m]
    if smooth: me.shade_smooth()
    ob = bpy.data.objects.new("o", me); SC.collection.objects.link(ob)
    if M is not None: ob.matrix_world = M
    return ob
def T(x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(R(rz), 4, "Z") @ Matrix.Rotation(R(ry), 4, "Y") @ Matrix.Rotation(R(rx), 4, "X") @ Matrix.Scale(s, 4)
def box(w, d, h, m, M=None, bev=.003, seg=2):                        # centred in plan, standing on z = 0
    a, b = w / 2, d / 2; ob = mesh([(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a, -b, h), (a, -b, h), (a, b, h), (-a, b, h)], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, False, M)
    if bev: q = ob.modifiers.new("b", "BEVEL"); q.width, q.segments, q.limit_method = min(bev, w * .3, d * .3, h * .3), seg, "ANGLE"; ob.data.shade_smooth(); ob.modifiers.new("n", "WEIGHTED_NORMAL")
    return ob
def lathe(P, m, M=None, n=64, sx=1, sy=1, rib=0, lobes=0):
    V, F = [], []
    for r, z in P:
        for k in range(n): a = 2 * pi * k / n; q = r * (1 - rib * abs(S(a * lobes / 2))) if rib else r; V.append((q * C(a) * sx, q * S(a) * sy, z))
    for j in range(len(P) - 1):
        for k in range(n): F.append((j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k))
    return mesh(V, F, m, True, M)
def spline(P, n=12):
    out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for k in range(n): q = k / n; out.append(tuple(.5 * (2 * y + (z - x) * q + (2 * x - 5 * y + 4 * z - w) * q * q + (3 * y - x - 3 * z + w) * q ** 3) for x, y, z, w in zip(a, b, c, d)))
    return out + [tuple(P[-1])]
def tube(P, r, m, M=None, cyc=False, taper=None):
    cu = bpy.data.curves.new("c", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = r, 4, True; s = cu.splines.new("POLY"); s.points.add(len(P) - 1)
    for i, (q, v) in enumerate(zip(s.points, P)): q.co = (*v, 1); q.radius = taper(i / (len(P) - 1)) if taper else 1
    s.use_cyclic_u = cyc; cu.materials.append(m); ob = bpy.data.objects.new("c", cu); SC.collection.objects.link(ob)
    if M is not None: ob.matrix_world = M
    return ob
def text(s, size, m, M, font=None, depth=.001, a="CENTER"):
    cu = bpy.data.curves.new("t", "FONT"); cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude = s, size, a, "CENTER", depth
    if font: cu.font = bpy.data.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts", font))
    cu.materials.append(m); ob = bpy.data.objects.new("t", cu); SC.collection.objects.link(ob); ob.matrix_world = M; return ob
def grid(w, h, nx, ny, f, m, M=None):
    V = [(w * (i / nx - .5), h * (j / ny - .5), f(w * (i / nx - .5), h * (j / ny - .5))) for j in range(ny + 1) for i in range(nx + 1)]
    return mesh(V, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], m, True, M)
def cam(loc, tgt, lens, f=None, focus=None, roll=0, ortho=0, shift=0):
    cd = bpy.data.cameras.new("cam"); cd.lens, cd.clip_start, cd.clip_end, cd.shift_y = lens, .01, 400, shift
    if ortho: cd.type, cd.ortho_scale = "ORTHO", ortho
    o = bpy.data.objects.new("cam", cd); SC.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); o.rotation_euler.rotate_axis("Z", R(roll))
    if f: cd.dof.use_dof, cd.dof.aperture_fstop, cd.dof.aperture_blades, cd.dof.focus_distance = True, f, 7, focus or (Vector(tgt) - Vector(loc)).length
    SC.camera = o; return o
def light(kind, loc, tgt, e, size=.1, col=(1, 1, 1), spot=50, blend=.4, sy=None):
    l = bpy.data.lights.new("l", kind); l.energy, l.color = e, col
    if kind == "AREA": l.size = size; l.shape = "RECTANGLE"; l.size_y = sy or size
    elif kind == "SUN": l.angle = R(size)
    else: l.shadow_soft_size = size
    if kind == "SPOT": l.spot_size, l.spot_blend = R(spot), blend
    o = bpy.data.objects.new("l", l); SC.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
def shoot(name, exp=0, look="AgX - Medium High Contrast", col=False, px=None, spp=None):
    r = SC.render; r.engine = "CYCLES"; use_gpu(SC); SC.cycles.samples, SC.cycles.use_denoising = spp or SPP, True; r.resolution_x = r.resolution_y = px or PX; r.resolution_percentage = 100
    r.image_settings.file_format = "JPEG"; r.image_settings.color_mode = "RGB" if col else "BW"; r.image_settings.quality = 93; v = SC.view_settings; v.view_transform = "AgX"
    try: v.look = look
    except TypeError: pass
    v.exposure = exp; r.filepath = os.path.join(OUT, name + ".jpg"); bpy.ops.render.render(write_still=True); print("SHOT", name, flush=True)


# ------------------------------------------------------------------ props used in more than one picture
def bass(M, wood="#6A3014"):
    L, half = 1.12, spline([(0, 0), (.004, .09), (.03, .20), (.09, .285), (.18, .330), (.27, .325), (.35, .285), (.405, .262), (.415, .235), (.45, .195), (.51, .178), (.57, .184), (.62, .205), (.63, .222), (.68, .240), (.75, .254), (.82, .246), (.89, .205), (.94, .140), (.975, .075), (1, .040)], 10)
    w = mat(wood, .22, 0, var=.35, scale=6, stretch=(9, 1, 1), Coat_Weight=.7, Coat_Roughness=.12); e, bl, iv, st = mat("#2A1108", .3), mat("#0B0B0C", .32), mat("#C9A56A", .5), mat("#B9B9BC", .25, 1)
    n, V, F = 48, [], []
    for sgn in (1, -1):
        for t, h in half:
            for k in range(n + 1): u = 2 * k / n - 1; V.append((h * u, t * L, sgn * (.095 + .034 * (1 - abs(u) ** 2.6) * min(1, 6 * t, 6 * (1 - t)) ** .6 - .012 * abs(u) ** 12)))
        o = 0 if sgn == 1 else (len(half)) * (n + 1)
        for j in range(len(half) - 1):
            for k in range(n): q = (o + j * (n + 1) + k, o + j * (n + 1) + k + 1, o + (j + 1) * (n + 1) + k + 1, o + (j + 1) * (n + 1) + k); F.append(q if sgn == 1 else q[::-1])
    mesh(V, F, w, True, M); H = [(h * s0, t * L) for s0, seq in ((1, half), (-1, half[::-1])) for t, h in seq]; N = len(H); X = [(x * .965, y, z) for z in (.086, -.086) for x, y in H]
    mesh(X, [(k, (k + 1) % N, N + (k + 1) % N, N + k) for k in range(N)], w, True, M)
    for z in (.092, -.092): tube([(x, y, z) for x, y in H], .009, e, M, True)
    for s0 in (1, -1): tube([(s0 * x, y, .1245 - .006 * k) for k, (x, y) in enumerate(spline([(.098, .620), (.085, .640), (.074, .622), (.084, .590), (.112, .520), (.135, .450), (.126, .420), (.112, .438)], 8)) for k in (0,)], .0055, bl, M)
    box(.17, .012, .15, iv, M @ T(0, .52, .124), .004); q = [(-.045, .13), (.045, .13), (.028, .40), (-.028, .40)]; mesh([(x, y, .145) for x, y in q] + [(x, y, .165) for x, y in q], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], bl, False, M)
    fb = [(-.044, .74, .158), (.044, .74, .158), (.023, 1.60, .118), (-.023, 1.60, .118)]; mesh([(x, y, z) for x, y, z in fb] + [(x, y, z + .02) for x, y, z in fb], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0)], bl, False, M)
    tube([(0, 1.08, .06), (0, 1.16, .09), (0, 1.55, .095), (0, 1.64, .085)], .030, e, M); box(.075, .24, .05, w, M @ T(0, 1.75, .055), .012)
    tube([(0, 1.88 + .055 * (1 - k / 60) * C(k / 60 * 13), .068 + .055 * (1 - k / 60) * S(k / 60 * 13)) for k in range(56)], .020, w, M, taper=lambda q: 1.25 - .5 * q)
    for i in range(4): x = (-1.5 + i) * .018; tube([(x, .36, .164), (x * 1.5, .52, .277), (x * .55, 1.60, .142)], .0015, st, M); box(.07, .012, .012, e, M @ T((.06 if i % 2 else -.06), 1.68 + i * .045, .07), .004); lathe([(0, -.02), (.018, -.018), (.018, .018), (0, .02)], st, M @ T((.10 if i % 2 else -.10), 1.686 + i * .045, .076, 0, 90), 16, 1, .4)
    lathe([(.02, -.03), (.012, -.02), (.005, -.02), (.005, -.30), (0, -.32)], st, M @ T(0, 0, 0, -90), 24)
def umbrella(M, m, rad=.52, open_=1, ribs=8):
    V, F, n = [(0, 0, 0)], [], 64; K = 9; st = mat("#8A8C90", .3, 1)
    for j in range(1, K + 1):
        for k in range(n): a = 2 * pi * k / n; q = abs(S(a * ribs / 2)); r = rad * S(j / K * R(68)) / S(R(68)); V.append((r * (1 - .055 * q * j / K) * C(a), r * (1 - .055 * q * j / K) * S(a), -rad * .62 * (1 - C(j / K * R(68))) - .012 * q * (j / K)))
    F += [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)] + [(1 + (j - 1) * n + k, 1 + j * n + k, 1 + j * n + (k + 1) % n, 1 + (j - 1) * n + (k + 1) % n) for j in range(1, K) for k in range(n)]
    mesh(V, F, m, True, M); lathe([(0, .07), (.004, .06), (.006, 0), (.006, -.80), (0, -.80)], st, M, 12)
    for k in range(ribs): a = 2 * pi * k / ribs; tube([(rad * S(j / 8 * R(68)) / S(R(68)) * C(a), rad * S(j / 8 * R(68)) / S(R(68)) * S(a), -rad * .62 * (1 - C(j / 8 * R(68))) - .004) for j in range(9)], .0022, st, M); lathe([(0, -.006), (.005, 0), (0, .012)], st, M @ T(rad * C(a), rad * S(a), -rad * .62 * (1 - C(R(68)))), 8)
def person(M, coat, stride=.25, bag=0, hair="#120F0D"):              # a figure in a long coat, always small, from behind or from above
    c, d, h = mat(coat, .85, bump=.004, scale=30), mat("#0E0E10", .6), mat(hair, .6)
    lathe(spline([(.17, .52), (.20, .70), (.185, .95), (.21, 1.20), (.205, 1.36), (.12, 1.45), (.06, 1.49), (.0, 1.50)], 6), c, M, 32, 1.12, .72); lathe(spline([(0, 1.45), (.055, 1.48), (.06, 1.52), (.098, 1.60), (.105, 1.67), (.085, 1.74), (0, 1.775)], 6), h, M, 24, .92, 1)
    for s0 in (1, -1): tube([(s0 * .08, 0, .75), (s0 * .085, s0 * stride * .55, .42), (s0 * .085, s0 * stride, .07)], .062, d, M, taper=lambda q: 1.1 - .35 * q); box(.085, .25, .07, d, M @ T(s0 * .085, s0 * stride + .04, 0), .025); tube([(s0 * .22, 0, 1.36), (s0 * .28, -s0 * stride * .4, 1.08), (s0 * .27, -s0 * stride * .7 + .03, .84)], .052, c, M)
    if bag: box(.24, .10, .28, mat("#D9D0BC", .8), M @ T(.31, .02, .48), .01); tube([(.31, -.0, .76), (.31, .02, .86), (.31, .04, .76)], .004, d, M)
def torus(r, w, m, M): return tube([(r * C(2 * pi * k / 72), r * S(2 * pi * k / 72), 0) for k in range(72)], w, m, M, True)
def bicycle(M, col="#7C1F1A"):
    f, k, s = mat(col, .3, Coat_Weight=.6), mat("#111113", .7), mat("#C8C9CC", .25, 1); X = T(0, 0, 0, 90)
    for x in (0, 1.05):
        torus(.325, .017, k, M @ T(x, 0, .34) @ X); torus(.305, .009, s, M @ T(x, 0, .34) @ X); lathe([(0, -.04), (.02, -.04), (.02, .04), (0, .04)], s, M @ T(x, 0, .34) @ X, 16)
        for i in range(28): a = 2 * pi * i / 28; tube([(.02 * C(a + .5), .02 * S(a + .5), .02 * (-1) ** i), (.30 * C(a), .30 * S(a), 0)], .0011, s, M @ T(x, 0, .34) @ X)
        tube([(x + .345 * C(a), 0, .34 + .345 * S(a)) for a in [R(20 + 8 * i) for i in range(18)]], .014, s, M)
    P = dict(bb=(.44, 0, .30), st=(.30, 0, .78), hd=(.86, 0, .82), hb=(.89, 0, .66))
    for a, b, w in (("bb", "st", .016), ("bb", "hb", .019), ("hb", "hd", .019)): tube([P[a], P[b]], w, f, M)
    tube(spline([P["hb"], (.70, 0, .50), (.52, 0, .46), (.40, 0, .50)], 6), .016, f, M)
    for y in (.05, -.05): tube([(0, y, .34), P["bb"]], .009, f, M); tube([(0, y, .34), (.32, y * .3, .72)], .008, f, M); tube([(.89, y * .8, .66), (.96, y, .50), (1.05, y, .34)], .011, f, M)
    tube([(.30, 0, .78), (.27, 0, .90)], .012, s, M); lathe([(0, .02), (.08, .015), (.10, 0), (.06, -.03), (0, -.03)], k, M @ T(.25, 0, .92), 24, 1.35, .8); tube([(.86, 0, .82), (.84, 0, 1.02)], .012, s, M); tube(spline([(.66, .28, 1.00), (.78, .27, 1.04), (.86, .12, 1.05), (.84, 0, 1.03), (.86, -.12, 1.05), (.78, -.27, 1.04), (.66, -.28, 1.00)], 6), .011, s, M)
    torus(.085, .006, s, M @ T(.44, -.05, .30) @ X); tube([(.44, -.06, .30), (.56, -.07, .20)], .008, s, M); box(.10, .09, .02, k, M @ T(.56, -.11, .19), .004)
    for i in range(6): tube([(.90 + i * .056, -.17, .74), (.90 + i * .056, -.17, .96)], .003, s, M); tube([(.90 + i * .056, .17, .74), (.90 + i * .056, .17, .96)], .003, s, M); tube([(.90, -.17 + i * .068, .74), (.90, -.17 + i * .068, .96)], .003, s, M); tube([(1.18, -.17 + i * .068, .74), (1.18, -.17 + i * .068, .96)], .003, s, M); tube([(.90, -.17 + i * .068, .74), (1.18, -.17 + i * .068, .74)], .003, s, M)
    for z in (.80, .88, .96): tube([(.90, -.17, z), (1.18, -.17, z), (1.18, .17, z), (.90, .17, z)], .0035, s, M, True)


# ------------------------------------------------------------------ the pictures
def straps():                                                        # last train: the grips all lean the same way because it is braking
    start((.006, .006, .007)); random.seed(4); st, web, ring, wall, dark = mat("#C9CACC", .22, 1), mat("#D8D2C2", .75, bump=.002, scale=300), mat("#EDEAE0", .28, Coat_Weight=.4), mat("#B9B5A8", .45), mat("#17181B", .4)
    for x in (-.62, .62):
        tube([(x, -1, 1.98), (x, 9, 1.98)], .016, st)
        for i in range(24):
            y = -.55 + i * .36; q = 11 + random.uniform(-2.2, 2.2); M = T(x, y, 1.965, -q, random.uniform(-3, 3), random.uniform(-6, 6))
            box(.034, .006, .20, web, M @ T(0, 0, -.20), .001); box(.040, .030, .055, dark, M @ T(0, 0, -.235), .008); torus(.062, .0085, ring, M @ T(0, 0, -.298) @ T(0, 0, 0, 90, 0, 0))
    for s0 in (1, -1):
        box(.05, 11, .55, wall, T(s0 * 1.36, 4, .0), 0); box(.05, 11, .50, wall, T(s0 * 1.36, 4, 1.92), 0)
        for i in range(8): box(.06, .13, 1.4, wall, T(s0 * 1.35, -.9 + i * 1.45, .55), .02)
        box(.46, 9.5, .12, mat("#5B1E22", .9, bump=.004, scale=200), T(s0 * 1.10, 4, .40), .05); box(.12, 9.5, .46, mat("#5B1E22", .9, bump=.004, scale=200), T(s0 * 1.28, 4, .50), .05); tube([(s0 * 1.12, -1, 1.80), (s0 * 1.12, 9, 1.80)], .012, st)
    for i in range(130): x = random.choice((-1, 1)) * random.uniform(2.2, 7); y, z, l = random.uniform(-2, 16), random.uniform(.5, 2.4), random.uniform(.5, 3.2); tube([(x, y, z), (x, y + l, z)], random.uniform(.004, .018), mat((1, .9, .75), emit=random.uniform(3, 16)))
    box(2.9, 11, .04, wall, T(0, 4, 2.36), 0)
    for i in range(7): box(.20, 1.0, .02, mat((1, .97, .9), emit=5.5), T(0, .2 + i * 1.5, 2.33), 0)
    box(2.8, .05, 2.4, wall, T(0, 9, 0), 0); box(.75, .06, 1.9, dark, T(0, 8.96, .02), .02); box(.5, .07, .8, mat("#050608", .1), T(0, 8.95, 1.0), .02); box(2.8, 11, .02, mat("#5C5A54", .35, bump=.002, scale=80), T(0, 4, -.02), 0)
    cam((.16, -.95, 1.42), (-.52, 1.0, 1.725), 44, 2.4, 1.42, -5); shoot("straps", .5, "AgX - High Contrast")

def lanterns():                                                      # one alley, seven paper lanterns
    start((.010, .013, .020)); random.seed(8); ink, wood, dk = mat("#0C0A09", .5), mat("#2A1C12", .7, bump=.006, scale=5, stretch=(12, 12, 1), var=.4), mat("#0D0B0A", .6)
    def one(x, y, z, r, h, glyph, e):
        M = T(x, y, z, random.uniform(-2, 2), random.uniform(-2, 2), random.uniform(-14, 14)); P = []; n = 15
        for j in range(n * 6 + 1): v = j / (n * 6) * 2 - 1; q = r * (1 - abs(v) ** 3.4 * .52); P.append((q * (1 - .034 * abs(S(j / 6 * pi)) ** .6 * -1 - .034), v * h / 2))
        lathe(P, paper("#F3DDB0", .55), M, 96); lathe([(r * .30, h / 2 - .012), (r * .50, h / 2 - .012), (r * .50, h / 2 + .030), (r * .30, h / 2 + .030), (r * .30, h / 2 - .012)], ink, M, 64); lathe([(0, -h / 2 - .03), (r * .50, -h / 2 - .03), (r * .50, -h / 2 + .012), (0, -h / 2 + .012)], ink, M, 64)
        tube(spline([(-r * .42, 0, h / 2 + .02), (-r * .30, 0, h / 2 + .10), (0, 0, h / 2 + .14), (r * .30, 0, h / 2 + .10), (r * .42, 0, h / 2 + .02)], 8), .004, ink, M); tube([(0, 0, h / 2 + .14), (0, 0, h / 2 + .5)], .004, ink, M)
        for k, ch in enumerate(glyph): paint(M, r, h, ch, r * 1.18 if len(glyph) == 1 else r * .56, 0 if len(glyph) == 1 else (len(glyph) / 2 - .5 - k) * r * .545)
        light("POINT", (x, y, z - h * .1), (x, y, 0), e, r * .22, (1, .86, .66))
    def paint(M, r, h, ch, size, up):
        o = text(ch, size, ink, M @ T(0, -r * 1.35, 0, 90), "zenoldmincho/ZenOldMincho-Black.ttf", 0); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
        import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.triangulate(b, faces=b.faces); bmesh.ops.subdivide_edges(b, edges=[k for k in b.edges if k.calc_length() > r * .06], cuts=5, use_grid_fill=True)
        for v in b.verts:                                            # paint sits on the paper: wrap the glyph round the ribs
            a, zz = v.co.x / r, v.co.y + up; vv = zz / (h / 2); q = r * (1 - abs(vv) ** 3.4 * .52) * (1.002); v.co = Vector((q * S(a), -q * C(a), zz))
        b.to_mesh(me); b.free(); me.materials.clear(); me.materials.append(ink); g = bpy.data.objects.new("g", me); SC.collection.objects.link(g); g.matrix_world = M
    for k, ch in enumerate(("提灯通り", "", "提灯通り", "", "", "", "")): one(.42 - k * .20 + (.06 if k % 2 else 0), .2 + k * 1.25, 2.24 - .02 * k, .185, .46, ch, 1.9)
    for s0, x in ((1, 1.75), (-1, -1.9)):
        for i in range(60): box(.03, .045, 3.6, wood, T(x, -1 + i * .17, 0), .003)
        box(.02, 14, 4, dk, T(x + s0 * .07, 5, 0), 0)
        for z in (.75, 1.9, 2.9): box(.05, 14, .07, wood, T(x - s0 * .02, 5, z), .004)
        for i in range(4): box(.012, .95, .95, paper("#E8C88E", .7), T(x + s0 * .045, 1.2 + i * 2.9, .86), 0); light("AREA", (x + s0 * .06, 1.2 + i * 2.9, 1.3), (x - s0 * 1, 1.2 + i * 2.9, 1.3), 4, .8, (1, .8, .55))
        box(.75, 14, .05, wood, T(x - s0 * .10, 5, 3.05, 0, s0 * 17), .004)
    box(6, 30, .02, mat("#1B1A19", .16, bump=.012, scale=9), T(0, 9, -.02), 0); light("AREA", (0, -1.5, 4.5), (0, 3, 0), 22, 2, (.7, .8, 1)); light("AREA", (0, 9, 4.5), (0, 3, 1), 160, 2, (.7, .8, 1)); cam((-.40, -1.75, 1.42), (.02, 1.1, 1.93), 44, 2.8, 2.15); shoot("lanterns", .55, "AgX - Medium High Contrast")

def roof():                                                          # ibushi tiles in steady rain
    start((.36, .40, .46), .55); random.seed(20); clay = mat("#3A3F46", .20, .25, bump=.0035, scale=60, var=.28, Coat_Weight=.9, Coat_Roughness=.05); W, L = .265, .235; n = 26
    def prof(u): return .050 * (math.exp(-((u - .84) / .115) ** 2) * 1.05 - .52 * S(pi * min(1, u / .74)) ** 1.0 * (u < .74)) + .018
    P = []
    for d in range(2):
        for k in range(n + 1): u = k / n * 1.09; P.append((u * W, prof(min(u, 1.09)) - d * .016))
    V, F = [], []
    for j in range(9):
        y = j / 8 * (L + .055); lip = -.010 * (j == 0)
        for x, z in P: V.append((x, y, z + lip + .024 * (1 - y / (L + .055))))
    N = n + 1
    for j in range(8):
        for k in range(n): F += [(j * 2 * N + k, j * 2 * N + k + 1, (j + 1) * 2 * N + k + 1, (j + 1) * 2 * N + k), (j * 2 * N + N + k + 1, j * 2 * N + N + k, (j + 1) * 2 * N + N + k, (j + 1) * 2 * N + N + k + 1)]
    F += [(k + 1, k, N + k, N + k + 1) for k in range(n)]; tile = mesh(V, F, clay, True); me = tile.data; sl = T(0, 0, 0, 27); bpy.data.objects.remove(tile)
    for a in range(-9, 9):
        for b in range(-3, 24): o = bpy.data.objects.new("t", me); SC.collection.objects.link(o); o.matrix_world = sl @ T(a * W + random.uniform(-.003, .003), b * L, 0, random.uniform(-.7, .7), random.uniform(-.7, .7), random.uniform(-.6, .6))
    dr = mat("#FFFFFF", .02, Transmission_Weight=1, IOR=1.33); dm = lathe(spline([(0, .55), (.6, .42), (.98, .1), (1, 0)], 4), dr, None, 12); d = dm.data; bpy.data.objects.remove(dm)
    for i in range(1500): x, y = random.uniform(-1.2, 1.2), random.uniform(-.2, 2.8); u = (x / W) % 1; yy = (y % L); o = bpy.data.objects.new("d", d); SC.collection.objects.link(o); q = random.uniform(.0015, .0052); o.matrix_world = sl @ T(x, y, prof(u) + .024 * (1 - yy / (L + .055)) + .0005, 0, 0, random.uniform(0, 360)) @ Matrix.Diagonal((q, q * random.uniform(1, 1.8), q, 1))
    wr = mat((.8, .85, .9), emit=.55, Alpha=.34)
    for i in range(170): x, y, z = random.uniform(-1.6, 1.6), random.uniform(-1.3, 2.2), random.uniform(.4, 2.6); l = random.uniform(.08, .30); tube([(x, y, z), (x + .035 * l / .2, y, z - l)], random.uniform(.0006, .0014), wr)
    for i in range(44):                                              # splashes: crowns of a few drops
        x, y = random.uniform(-1.1, 1.1), random.uniform(0, 2.6)
        for k in range(9): a = k * .7; o = bpy.data.objects.new("s", d); SC.collection.objects.link(o); q = random.uniform(.0012, .0030); o.matrix_world = sl @ T(x + .022 * C(a) * random.uniform(.6, 1.6), y + .022 * S(a), .045 + random.uniform(.0, .045)) @ Matrix.Scale(q, 4)
    light("AREA", (-3, 6, 5), (0, 1.2, .5), 420, 3, (.95, .97, 1)); light("AREA", (4, 0, 3), (0, 1, .4), 30, 2); cam((-.10, -1.55, 1.75), (.02, .95, .42), 58, 5.6, 2.55, 7); shoot("roof", .4, "AgX - High Contrast")

def duo():                                                           # after the first set: a double bass, an upright piano, one lamp
    start((.004, .004, .005)); bk, iv, wood, br = mat("#0A0A0B", .09, Coat_Weight=1, Coat_Roughness=.04), mat("#E9E4D6", .22), mat("#4A2D1A", .4, bump=.003, scale=6, stretch=(10, 1, 1), var=.3), mat("#B08B4A", .25, 1)
    box(1.50, .36, 1.22, bk, T(.45, .55, 0), .012); box(1.50, .30, .07, bk, T(.45, .23, .66), .012); box(1.54, .40, .035, bk, T(.45, .55, 1.22), .010)
    for x in (-.28, 1.18): box(.06, .32, .20, bk, T(x, .24, .73), .01); box(.07, .10, .64, bk, T(x, .14, 0), .012)
    ww = .0235
    for i in range(52): box(ww - .0009, .150, .022, iv, T(-.16 + (i + .5) * ww, .175, .732 - (.007 if i in (21, 25, 30) else 0)), .0016)
    for i in range(51):
        if i % 7 in (0, 2, 3, 5, 6): box(.0125, .095, .015, bk, T(-.16 + (i + 1) * ww, .205, .752), .002)
    box(1.36, .012, .13, bk, T(.45, .285, .76), .004); box(.70, .02, .26, bk, T(.45, .33, .98, -12), .006)
    for k, x in enumerate((.32, .56)): box(.225, .002, .30, mat("#EDE6D3", .8), T(x, .295 - .01 * k, 1.0, -13, 0, 3 - 7 * k), 0)
    for k in range(9): box(.17, .001, .0014, mat("#1A1A1A", .8), T(.32, .2815 - .0052 * k * .9, 1.045 + k * .024, -13, 0, 3), 0)
    lathe(spline([(.075, 0), (.075, .012), (.012, .03), (.008, .10), (.008, .22)], 5), br, T(.98, .50, 1.255), 40); tube(spline([(.98, .50, 1.46), (.97, .47, 1.56), (.93, .38, 1.60), (.88, .28, 1.57)], 8), .008, br); lathe([(.02, .06), (.055, .05), (.095, -.02), (.092, -.02), (.05, .045), (.02, .055)], mat("#1E3B2E", .3, Coat_Weight=.6), T(.87, .26, 1.51, 22), 48)
    lathe(spline([(0, -.03), (.024, -.022), (.03, 0), (.018, .025)], 4), mat((1, .85, .62), emit=60), T(.865, .25, 1.50), 16); light("SPOT", (.865, .25, 1.51), (.55, .12, .72), 42, .03, (1, .87, .68), 130, .5)
    box(9, 9, .02, wood, T(0, 0, -.02), 0); box(9, .04, 3, mat("#26241F", .8, bump=.012, scale=14, var=.2), T(0, 1.05, 0), 0)
    bass(T(-.62, .10, .33, 74, 0, -20) @ T(0, 0, 0, 0, 0, -13)); lathe([(0, .52), (.17, .52), (.175, .50), (.17, .47), (0, .47)], mat("#191A1C", .5), T(.52, -.42, 0), 48)
    for a in (45, 135, 225, 315): tube([(.52 + .11 * C(R(a)), -.42 + .11 * S(R(a)), .47), (.52 + .19 * C(R(a)), -.42 + .19 * S(R(a)), 0)], .014, bk)
    light("AREA", (-2.6, -.9, 2.2), (-.6, .1, 1.0), 38, .5, (.9, .94, 1)); light("SPOT", (-1.9, .85, 2.3), (-.65, .15, 1.2), 90, .08, (1, 1, 1), 40); light("AREA", (2.2, -1.4, 2.4), (.5, .3, .9), 6, 1.2)
    cam((-.28, -2.75, 1.42), (.10, .3, .99), 44, 4, 2.85); shoot("duo", 1.0, "AgX - High Contrast")

def lane():                                                          # the way home
    start((.030, .042, .075), 1); random.seed(6); wl = [mat("#8C887C", .9, bump=.01, scale=22, var=.18), mat("#6E5A44", .8, bump=.01, scale=4, stretch=(1, 1, 14), var=.3)]; pole, wire, dk, rf = mat("#7C7A73", .85, bump=.004, scale=30), mat("#08080A", .6), mat("#1B1C20", .7), mat("#23272E", .4)
    grid(9, 60, 60, 300, lambda x, y: .012 * noise.noise((x * 1.3, y * .7, 0)) - .018 * abs(x) ** 1.2 * .4, mat("#26272A", .30, bump=.006, scale=120, var=.2), T(0, 24, 0))
    for k in range(9):
        for s0 in (1, -1):
            y = 1 + k * 4.4 + (s0 > 0) * 1.7; h = random.uniform(1.3, 1.9); box(.16, 4.0, h, wl[(k + (s0 > 0)) % 2], T(s0 * 2.05, y, 0), .012); box(.24, 4.05, .06, wl[0], T(s0 * 2.05, y, h), .012); x = s0 * random.uniform(4.0, 4.6); hh = random.uniform(4.2, 5.6)
            box(3.2, 3.7, hh, mat(random.choice(("#5B564B", "#4B4F55", "#6B6355")), .9, bump=.006, scale=12), T(x, y, 0), .01); V = [(-2.0, -2.1, 0), (2.0, -2.1, 0), (2.0, 2.1, 0), (-2.0, 2.1, 0), (0, -2.1, 1.05), (0, 2.1, 1.05)]; mesh(V, [(0, 4, 5, 3), (1, 2, 5, 4), (0, 1, 4), (2, 3, 5), (0, 3, 2, 1)], rf, False, T(x, y, hh))
            lit = random.random() < .30 or k in (1, 4); q = mat((1, .80, .50), emit=1.7) if lit else mat("#0A0D13", .08); z = random.choice((2.5, 2.9)); box(.05, 1.25, .95, q, T(x - s0 * 1.61, y, z), .01); box(.07, .03, .95, dk, T(x - s0 * 1.63, y, z), 0); box(.07, 1.35, .05, dk, T(x - s0 * 1.63, y, z - .04), 0)
            for j in range(4): lathe(spline([(0, .55), (.20, .48), (.30, .25), (.22, .05), (0, 0)], 4), mat("#1E2A20", .9, bump=.05, scale=16), T(s0 * random.uniform(2.3, 2.7), y - 1.6 + j * 1.0, h - .18), 16)
    A0 = []
    for k in range(6):
        y = 3.6 + k * 7.2; x = -1.72; lathe([(.15, 0), (.10, 8.4), (0, 8.42)], pole, T(x, y, 0), 24); box(1.5, .09, .09, dk, T(x + .2, y, 7.7), .01); box(1.0, .08, .08, dk, T(x + .1, y, 7.0), .01); lathe([(0, 0), (.22, 0), (.24, .1), (.24, .6), (.2, .68), (0, .7)], pole, T(x + .34, y, 6.0), 24)
        for i in range(5): lathe([(0, 0), (.035, 0), (.05, .05), (.03, .12), (0, .13)], mat("#D9D5CA", .3), T(x - .45 + i * .33, y, 7.79), 12)
        A0.append((x, y))
        box(.012, .9, .30, mat("#CFCABB", .6), T(x + .16, y, 2.1), .004)
    for (x, y), (x2, y2) in zip(A0[:-1], A0[1:]):
        for i in range(8): o = -.45 + (i % 5) * .33; z = 7.86 if i < 5 else 6.9 - (i - 5) * .28; tube([(x + o, y + (y2 - y) * t, z - .42 * (1 - (2 * t - 1) ** 2)) for t in [j / 14 for j in range(15)]], .011, wire)
    for i in range(5): tube([(-1.72, 3.6 + i * 7.2, 6.6), (.8, 4.6 + i * 7.2, 5.9), (3.0, 5.6 + i * 7.2, 5.0)], .009, wire)
    def lampost(y, e): tube([(-1.62, y, 4.6), (-1.1, y, 4.95), (-.62, y, 4.95)], .028, dk); lathe([(0, .06), (.10, .05), (.26, -.03), (.25, -.035), (.08, .03), (0, .03)], dk, T(-.6, y, 4.93), 32); lathe(spline([(0, -.09), (.06, -.07), (.075, 0), (.05, .03)], 4), mat((1, .88, .66), emit=50), T(-.6, y, 4.90), 20); light("SPOT", (-.6, y, 4.86), (-.45, y, 0), e, .05, (1, .85, .62), 118, .55)
    lampost(10.8, 2600); lampost(25.2, 2200); person(T(.30, 12.6, 0, 0, 0, 0), "#2B2D35", .27, 1); vol = SC.world.node_tree
    V = mesh([(-9, -4, -1), (9, -4, -1), (9, 60, -1), (-9, 60, -1), (-9, -4, 11), (9, -4, 11), (9, 60, 11), (-9, 60, 11)], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], bpy.data.materials.new("fog")); m = V.data.materials[0]; m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new("ShaderNodeOutputMaterial"); q = t.nodes.new("ShaderNodeVolumePrincipled"); q.inputs["Density"].default_value = .010; t.links.new(q.outputs[0], o.inputs["Volume"])
    cam((.42, -1.4, 1.45), (-.02, 14, 2.75), 40); shoot("lane", 1.55, "AgX - Medium High Contrast")

def crossing():                                                      # eight people, seven umbrellas
    start((.10, .11, .125), .8); random.seed(12); asp = mat("#1D1E20", .24, bump=.010, scale=90, var=.25); wh = mat("#C9C7BE", .32, bump=.008, scale=60, var=.12); grid(18, 18, 200, 200, lambda x, y: .010 * noise.noise((x * .8, y * .8, 0)), asp)
    for k in range(-7, 8):                                           # worn paint, in patches
        o = grid(.50, 5.6, 26, 280, lambda x, y: .0155 if noise.noise((x * 5 + k * 3, y * 5, 1)) + .5 * noise.noise((x * 19, y * 19, k)) > -.62 else -.004, wh, T(k * 1.02, .3, 0))
    N, blk, wht, yl = [], [mat("#0B0C0E", .30, bump=.002, scale=200), mat("#15161A", .34), mat("#1C1512", .30)], mat("#E9E6DD", .35), mat("#D9A421", .35)
    P = [(-1.85, 1.75, 172, blk[0]), (-.55, 2.35, 185, blk[1]), (1.35, 1.95, 8, wht), (-2.30, .10, 186, blk[2]), (.55, .55, 2, None), (2.35, .15, 178, blk[0]), (-.95, -1.25, -6, blk[1]), (1.45, -1.45, 175, blk[2])]
    for i, (x, y, a, u) in enumerate(P):
        M = T(x, y, 0, 0, 0, a); person(M, ("#3A3833", "#25262B", "#6A6458", "#1D1F24", "#B9B3A3", "#2B2A2A", "#413A34", "#26282E")[i], random.uniform(.20, .32), i in (2, 6))
        if u: umbrella(M @ T(.10, .06, 2.02, random.uniform(-9, 9), random.uniform(-9, 9), random.uniform(0, 45)), u, random.uniform(.50, .57))
    wr = mat((.8, .82, .85), emit=.6, Alpha=.30)
    for i in range(150): x, y, z = random.uniform(-4, 4), random.uniform(-4, 4), random.uniform(.5, 5.5); l = random.uniform(.10, .32); tube([(x, y, z), (x + .05 * l, y + .02, z - l)], random.uniform(.0009, .0020), wr)
    for i in range(130):                                             # rings where the drops land
        x, y, r = random.uniform(-4, 4), random.uniform(-4, 4), random.uniform(.015, .05); torus(r, .0011, mat("#9FA3A8", .1), T(x, y, .014))
    light("AREA", (-7.5, 9, 4.6), (0, 0, 0), 1100, 1.2, (1, .93, .8)); light("AREA", (7, 5, 3), (0, 0, 0), 420, .8); light("AREA", (0, -6, 7), (0, 0, 0), 60, 4); cam((.25, -3.4, 8.6), (.05, .28, .45), 47, None, None, -13); shoot("crossing", .55, "AgX - High Contrast")

def street():                                                        # shopping street, straight on, afternoon sun; colour
    start((.42, .56, .80), .75); random.seed(3); F = lambda c, **k: mat(c, .75, bump=.004, scale=40, var=.10, **k); gl, al, dk = mat("#1B2A2E", .05, Coat_Weight=1), mat("#BFC0BE", .3, 1), mat("#1E1C1B", .6)
    box(30, 12, .02, mat("#6E6A63", .85, bump=.006, scale=90, var=.12), T(0, -5, -.02), 0); box(30, 1.5, .12, F("#A39E93"), T(0, -.75, 0), .01)
    def sign(x, z, w, h, col, s, ink, font="zenkakugothicnew/ZenKakuGothicNew-Bold.ttf"): box(w, .12, h, F(col), T(x, -.10, z), .01); text(s, h * .62, mat(ink, .6), T(x, -.165, z + h / 2, 90), font, .004)
    X = -4.1
    def awn(x, z, w, c1, c2):
        n = int(w / .22); 
        for i in range(n): V = [(0, 0, 0), (w / n, 0, 0), (w / n, -.95, -.42), (0, -.95, -.42), (0, -.95, -.58), (w / n, -.95, -.58)]; mesh(V, [(0, 1, 2, 3), (3, 2, 5, 4)], paper(c1 if i % 2 else c2, .35), False, T(x - w / 2 + i * w / n, -.05, z))
    box(2.7, 3, 5.6, F("#D8C6A4"), T(-3.1, 1.5, .1), .01); box(2.9, 3, 5.0, F("#B5654A"), T(-.3, 1.5, .1), .01); box(2.6, 3, 5.9, F("#7F9C97"), T(2.45, 1.5, .1), .01); box(2.4, 3, 5.2, F("#E6DCC8"), T(4.95, 1.5, .1), .01); box(2.4, 3, 5.2, F("#8C8377"), T(-5.65, 1.5, .1), .01)
    awn(-3.1, 2.75, 2.5, "#C9382C", "#F2EADB"); sign(-3.1, 2.95, 2.4, .55, "#F2EADB", "青果 まるや", "#B3261E"); awn(2.45, 2.65, 2.4, "#1F5E55", "#EFE5CF"); sign(2.45, 2.90, 2.3, .50, "#1F5E55", "たばこ 切手", "#F6E7B8"); sign(-.3, 2.62, 2.7, .62, "#2A2F45", "クリーニング", "#F4EFE2"); sign(4.95, 2.6, 2.2, .5, "#E3B23C", "時計 修理", "#23201C")
    for c in range(3):                                               # greengrocer: crates of fruit on a stepped table
        for d in range(3):
            x, y, z = -3.95 + c * .84, -.95 + d * .32, .45 + d * .22; box(.78, .30, .16, F("#B78A54"), T(x, y, z), .004); box(.80, .02, z, F("#9A7244"), T(x, y - .10, .0), .004); m = mat(("#E2701E", "#C4261C", "#7FA23A", "#E8C231", "#8B3B6A", "#D9C9A0", "#3E7A35", "#E89A5A", "#C93A2B")[c * 3 + d], .4)
            for i in range(9):
                for j in range(3): lathe(spline([(0, -.045), (.04, -.025), (.047, 0), (.04, .03), (0, .042)], 3), m, T(x - .34 + i * .085, y - .09 + j * .09, z + .18 + random.uniform(0, .02)), 12)
            box(.15, .008, .11, F("#F7F1DF"), T(x, y - .16, z + .13, -12), 0)
    box(2.4, .05, 1.8, gl, T(-.3, -.03, .75), 0); box(.05, .08, 2.2, al, T(-.3, -.05, .4), .005); box(2.5, .08, .06, al, T(-.3, -.05, 2.5), .005); box(2.5, .08, .65, F("#8E4A36"), T(-.3, -.04, .1), .005)
    for i in range(13): box(.36, .10, .95, mat(random.choice(("#F4F1EA", "#CED7DE", "#2C3550", "#E9D7BE", "#8D3A34", "#F4F1EA")), .8, bump=.02, scale=7), T(-1.35 + i * .175, .22, 1.25), .04)
    for x in (1.60, 1.60 + .82):                                     # drinks machines
        c = "#C8241C" if x < 2 else "#EDEDEA"; box(.78, .62, 1.80, mat(c, .3, Coat_Weight=.6), T(x, -.34, .12), .03); box(.62, .02, .88, mat("#F6F5EE", emit=.9), T(x, -.655, .94), .01)
        for r0 in range(3):
            for i in range(7): lathe([(0, 0), (.028, 0), (.030, .02), (.030, .13), (.022, .16), (0, .16)], mat(random.choice(("#B5231B", "#1E5CA8", "#E7B92C", "#2E7C46", "#3A2417", "#F0F0F0", "#DE6A1C")), .25, .3), T(x - .255 + i * .085, -.69, .98 + r0 * .28), 12)
        box(.52, .02, .16, dk, T(x, -.655, .30), .01); box(.14, .02, .22, dk, T(x + .22, -.655, .62), .008)
    box(.95, .10, 1.9, gl, T(3.15, -.03, .12), .01); box(1.04, .06, 2.0, F("#C9C0A8"), T(3.15, .0, .1), .01); box(2.0, .05, 1.5, gl, T(4.95, -.03, .85), 0); box(2.1, .08, .75, F("#5B4635"), T(4.95, -.04, .1), .005)
    for i in range(8): lathe([(0, -.02), (.11 + .02 * (i % 3), -.02), (.11 + .02 * (i % 3), .02), (0, .02)], F("#E9E3D2"), T(4.2 + (i % 4) * .48, -.07, 1.15 + (i // 4) * .52, 90), 32); torus(.115 + .02 * (i % 3), .012, mat("#8C6B3A", .3, .8), T(4.2 + (i % 4) * .48, -.10, 1.15 + (i // 4) * .52, 90))
    for i, (x, z) in enumerate(((-3.7, 4.0), (-2.5, 4.0), (-1.0, 3.75), (.4, 3.75), (1.9, 4.1), (3.0, 4.1), (4.5, 3.8), (5.5, 3.8), (-5.6, 3.6))): box(.85, .06, 1.05, gl, T(x, -.02, z), 0); box(.93, .05, 1.13, al, T(x, .0, z - .04), .005); box(1.05, .30, .04, F("#77716A"), T(x, -.14, z - .1), .004)
    for i in range(7): tube([(-3.95 + i * .3, -.34, 5.12), (-3.95 + i * .3, -.34, 5.13)], .01, al); box(.24, .02, .42, F(("#F4F1EA", "#5B7FA5", "#E3B23C", "#F4F1EA", "#C94A3A", "#D9D4C6", "#8FA88A")[i]), T(-3.95 + i * .3, -.34, 4.70, 0, 0, random.uniform(-12, 12)), .004)
    tube([(-4.1, -.34, 5.12), (-1.9, -.34, 5.12)], .012, al); bicycle(T(-1.15, -1.05, .12, 0, 0, 2) @ T(0, 0, 0, 9), "#1F4F7A"); lathe([(.14, 0), (.10, 6.5), (0, 6.52)], F("#8C8981"), T(1.05, -1.25, 0), 24); box(.02, .26, .9, mat("#E6C22C", .6), T(1.05, -1.42, 1.0, 0, 0, 90), .0)
    for x, c in ((3.75, "#A8583C"), (4.15, "#6E7B7A"), (5.9, "#A8583C")):
        lathe([(.10, 0), (.15, .26), (.13, .26), (0, .24)], F(c), T(x, -.45, .12), 24)
        for k in range(26): a = random.uniform(0, 6.3); q = random.uniform(.05, .26); tube(spline([(x, -.45, .36), (x + q * .4 * C(a), -.45 + q * .4 * S(a), .60), (x + q * C(a), -.45 + q * S(a), .62 + random.uniform(-.1, .35))], 4), .010, mat("#3F6A36", .7), taper=lambda q: 1.2 - q)
    person(T(.62, -1.75, 0, 0, 0, 96), "#B9A98A", .30, 1); light("SUN", (6, -8, 9), (0, 0, 1), 3.6, 1.2, (1, .90, .74)); cam((-.35, -15, 2.55), (-.35, 0, 2.55), 78, shift=.0); shoot("street", .05, "AgX - Medium High Contrast", True)

def doors():                                                         # a taped notice at full size: 315 mm across
    start((.30, .32, .34), .55); st = mat("#8E9396", .30, 1, bump=.0006, scale=60, stretch=(60, 60, .35), detail=9, var=.10, Anisotropic=.6); dk = mat("#0A0A0B", .7)
    for s0 in (1, -1): box(.40, .02, .60, st, T(s0 * .2016 + .055, .01, -.30), .002, 3)
    box(.6, .01, .6, dk, T(0, .03, -.3), 0); pa = mat("#F4F1E8", .85, bump=.0004, scale=90)
    def sheet(x, y):                                                 # paper that was folded in four and is lifting at one corner
        u, v = x / .105, y / .1485; return .0016 + .0016 * math.exp(-(y / .006) ** 2) + .0010 * math.exp(-(x / .005) ** 2) + .017 * max(0, (u - v) / 2 - .52) ** 1.7 * 2.2 + .0006 * noise.noise((x * 22, y * 22, 0))
    grid(.210, .297, 150, 210, sheet, pa, T(-.012, 0, 0, 90, 0, 0) @ T(0, 0, 0, 0, 0, -1.6)); tp = mat("#D9C27A", .35, Transmission_Weight=.35, Alpha=.86, Coat_Weight=.5, bump=.0006, scale=120)
    for x, y, a, l in ((-.108, .138, 38, .062), (.090, .146, -41, .068), (-.100, -.150, -36, .058), (-.01, .155, 3, .050)): grid(l, .024, 60, 24, lambda p, q: .0034 + .0007 * noise.noise((p * 90, q * 60, x * 50)) + (.0009 if abs(p) > l / 2 - .001 else 0), tp, T(x, 0, y, 90, 0, 0) @ T(0, 0, 0, 0, 0, a))
    light("AREA", (-.55, -.8, .75), (0, 0, 0), 9, .35, (1, .97, .90)); light("AREA", (.9, -1.0, .1), (0, 0, 0), 2.2, .6, (.86, .93, 1)); light("POINT", (.12, -1.1, .3), (0, 0, 0), 2.5, .02); cam((0, -1.4, 0), (0, 0, 0), 50, ortho=.315); shoot("doors", .5, "AgX - Base Contrast", True)

def eggs():                                                          # window light, eggs, a glass timer, satin
    start((.40, .42, .52), .16); random.seed(5); sat = mat("#B9A9D2", .33, Sheen_Weight=.5, Specular_IOR_Level=.8, Anisotropic=.5)
    def fold(x, y): w = noise.noise((x * 1.7, y * 1.7, 3)); a = S((x * .8 + y * 1.25 + w * .50) * 13) ; b = S((x * 1.5 - y * .5 + w * .7) * 7 + 1); return .030 * (1 - abs(a)) ** 1.5 * (.55 + .6 * noise.noise((x * 2.3, y * 2.3, 9))) + .034 * (b * .5 + .5) ** 2 * min(1, max(0, (y + .15) * 2.2 + .25 * w)) + .55 * max(0, y - .42) ** 1.35
    grid(2.0, 1.9, 420, 420, fold, sat, T(0, .30, 0)); egg = [(.0215 * S(a) * (1 - .10 * C(a)) * 1.02, -.0285 * C(a)) for a in [pi * k / 40 for k in range(41)]]
    cols = ["#F2DCC2", "#E9C6A2", "#F7F0E2", "#D9A987", "#F4E3CE"]
    for i, (x, y, a, b) in enumerate(((-.095, -.030, 74, 30), (-.045, -.085, 80, 115), (.108, -.070, 78, -40), (-.150, .055, 70, 200))): lathe(egg, mat(cols[i], .42, bump=.0002, scale=700, Subsurface_Weight=.25, Subsurface_Radius=(.01, .006, .004)), T(x, y, fold(x, y - .30) + .022, a, 0, b), 64)
    cup = mat("#F4F1EC", .12, Coat_Weight=1); z0 = fold(.005, -.27) + .004; lathe(spline([(0, 0), (.026, 0), (.027, .004), (.010, .014), (.008, .026), (.018, .036), (.026, .052), (.0255, .060), (.0235, .060), (.018, .042), (0, .038)], 6), cup, T(.005, .03, z0), 72); lathe(egg, mat(cols[4], .42, bump=.0002, scale=700, Subsurface_Weight=.25, Subsurface_Radius=(.01, .006, .004)), T(.005, .03, z0 + .071, 0, 0, 0), 64)
    gl = mat("#FFFFFF", .0, Transmission_Weight=1, IOR=1.45); zt = fold(.115, -.21) + .006; M = T(.115, .075, zt, 0, 0, 12); w = mat("#E7D3A6", .35, Coat_Weight=.4)
    O = spline([(.004, -.055), (.017, -.054), (.0215, -.042), (.0215, -.028), (.012, -.010), (.0030, 0), (.012, .010), (.0215, .028), (.0215, .042), (.017, .054), (.004, .055)], 8); I = [(max(.0008, r - .0014), z * .975) for r, z in O[::-1]]; lathe(O + I + [O[0]], gl, M @ T(0, 0, .070), 72)
    sand = mat("#E27F62", .9, bump=.0006, scale=1500); lathe([(0, -.0525), (.015, -.0522), (.0196, -.042), (.0196, -.036), (.010, -.0285), (0, -.0235)], sand, M @ T(0, 0, .070), 48); lathe([(0, .002), (.006, .0055), (.0145, .016), (.0125, .0162), (.006, .0125), (0, .010)], sand, M @ T(0, 0, .070), 48); tube([(0, 0, .072), (0, 0, .047)], .0005, sand, M)
    for z in (.004, .131): lathe([(0, 0), (.029, 0), (.031, .002), (.031, .007), (.029, .009), (0, .009)], w, M @ T(0, 0, z), 64)
    for a in (30, 150, 270): lathe(spline([(.0022, 0), (.0040, .030), (.0022, .060), (.0040, .090), (.0022, .119)], 6), w, M @ T(.0265 * C(R(a)), .0265 * S(R(a)), .012), 16)
    light("SUN", (-1.5, .55, 1.15), (0, 0, 0), 4.6, 1.0, (1, .86, .66)); fr = mat("#101010", .9)                             # the window frame throws its cross on the cloth
    D = (Vector((-1.5, .55, 1.15))).normalized(); Q = D.to_track_quat("Z", "Y").to_matrix().to_4x4(); Q = Matrix.Translation(D * 1.1) @ Q
    for w0, h0, x, y in ((2.6, .9, 0, .68), (2.6, .9, 0, -.70), (.9, 2.6, .74, 0), (.9, 2.6, -.74, 0), (.024, 1.6, .02, 0), (1.6, .024, 0, .055)): mesh([(x - w0 / 2, y - h0 / 2, 0), (x + w0 / 2, y - h0 / 2, 0), (x + w0 / 2, y + h0 / 2, 0), (x - w0 / 2, y + h0 / 2, 0)], [(0, 1, 2, 3)], fr, False, Q)
    light("AREA", (1.0, -.6, .8), (0, 0, .05), 1.6, .8, (.72, .78, 1)); cam((.05, -.68, .43), (.008, .035, .062), 74, 5.6, .76); shoot("eggs", .35, "AgX - Medium High Contrast", True)

def mats():                                                          # twelve doorsteps by flash; one of them hides the key
    TH = "archivo/Archivo[wdth,wght].ttf"
    def mask(kind, nx, ny):
        y, x = np.mgrid[0:ny, 0:nx]; u, v = x / nx, y / ny
        return dict(stripes=(np.floor(u * 14) % 2 == 0), border=((u > .07) & (u < .93) & (v > .11) & (v < .89) & ~((u > .11) & (u < .89) & (v > .17) & (v < .83))), hoops=((np.hypot((u - .5) * 1.6, v + .02) * 9) % 2 < 1), plain=(u < -1), checks=((np.floor(u * 10) + np.floor(v * 6)) % 2 == 0), zig=(np.floor(v * 9 + np.abs((u * 8) % 1 - .5) * 1.6) % 2 == 0), diamond=(np.abs(u - .5) * 1.5 + np.abs(v - .5) < .36) & ~(np.abs(u - .5) * 1.5 + np.abs(v - .5) < .26), bands=((v < .22) | (v > .78)))[kind].astype(np.float32)
    J = [("#A87B4B", "#2A1D14", "plain", "HELLO", "#6E6B66", 0), ("#5B2A22", "#D8B98A", "stripes", "", "#B9A58A", 1), ("#8C6A42", "#1E2A24", "border", "", "#4B4A48", 2), ("#3A3C3E", "#3A3C3E", "plain", "rings", "#9A5B40", 1), ("#2E4A6B", "#E4D9C2", "zig", "", "#C9C2B2", 0), ("#A5784A", "#7A1F1A", "hoops", "", "#55565A", 2),
         ("#93A08A", "#EFE6D2", "checks", "", "#7A4A30", 3), ("#A87B4B", "#1D1A18", "border", "14", "#8B8982", 0), ("#C9A24A", "#3B2A1A", "diamond", "", "#3F4246", 1), ("#6B6A66", "#2B2B2A", "bands", "", "#A66F4B", 3), ("#A5774A", "#1F1A16", "plain", "NOT\nTODAY", "#77756E", 2), ("#7E2F3A", "#E6CFA6", "bands", "", "#BDB6A6", 1)]
    for k, (c1, c2, pat, word, floor, ft) in enumerate(J):
        start((.03, .03, .035), 1); random.seed(k + 1); W, H = .66, .42; nx, ny = 330, 210; m = mask(pat, nx + 1, ny + 1); f0 = mat(floor, (.7, .45, .85, .5)[ft], bump=.003, scale=(60, 14, 120, 7)[ft], stretch=(1, 1, 1) if ft < 3 else (1, 12, 1), var=.18)
        if ft in (0, 2): box(3, 3, .02, f0, T(0, 0, -.02), 0)
        elif ft == 1:
            for a in range(-5, 6):
                for b in range(-5, 6): box(.196, .196, .02, mat(floor, .32, bump=.002, scale=20, var=.16), T(a * .2, b * .2 + .05, -.02 + random.uniform(-.0008, .0008)), .002)
            box(3, 3, .01, mat("#4B4740", .9), T(0, 0, -.022), 0)
        else:
            for a in range(-14, 15): box(3, .088, .02, mat(floor, .5, bump=.002, scale=8, stretch=(1, 12, 1), var=.3), T(0, a * .092, -.02 + random.uniform(-.001, .001)), .002)
        a0, a1 = mat(c1, .95, bump=.004, scale=420, var=.28), mat(c2, .95, bump=.004, scale=420, var=.25); lift = k == 7
        def hgt(x, y): e = min(W / 2 - abs(x), H / 2 - abs(y)); z = .012 * min(1, max(0, e) / .006) + .0042 * (noise.noise((x * 210, y * 210, k)) + noise.noise((x * 90, y * 90, k))); return z
        V, F, mi = [], [], []; rot = random.uniform(-7, 7)
        for j in range(ny + 1):
            for i in range(nx + 1):
                x, y = W * (i / nx - .5), H * (j / ny - .5); z = hgt(x, y)
                if lift:                                             # corner folded back over itself
                    d = (x - .10) * .78 - (y + .02) * .62 - .115
                    if d > 0: r0 = .045; a = min(d / r0, pi * .93); s0 = r0 * S(a) - max(0, d - r0 * pi * .93) * .97; zz = r0 * (1 - C(a)) + max(0, d - r0 * pi * .93) * .10; nx0, ny0 = .78, -.62; x, y, z = x - d * nx0 + s0 * nx0, y - d * ny0 + s0 * ny0, zz + .012 + (z - .012) * C(a)
                V.append((x, y, z))
        for j in range(ny):
            for i in range(nx): F.append((j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i)); mi.append(int(m[j, i] > .5))
        if word == "rings":                                          # rubber ring mat
            for a in range(17):
                for b in range(12): torus(.0185, .0042, mat("#1D1E20", .6), T(-.32 + a * .040, -.215 + b * .039 , .006, 0, 0, 0))
        else:
            o = mesh(V, F, [a0, a1], True, T(0, 0, 0, 0, 0, rot)); o.data.polygons.foreach_set("material_index", mi)
            if word: 
                for q, w in enumerate(word.split("\n")): n = len(word.split("\n")); text(w, (.17 if n == 1 else .13) * (1.25 if word == "14" else 1), a1, T(0, 0, 0, 0, 0, rot) @ T(-.09 if lift else 0, .0 + (.5 * (n - 1) - q) * .145, .0145), "bevan/Bevan-Regular.ttf" if word != "14" else "bowlbyone/BowlbyOne-Regular.ttf", .0016)
        if lift: br = mat("#C79A45", .22, 1); Q = T(0, 0, 0, 0, 0, rot) @ T(.235, -.135, .004, 0, 0, 38); torus(.0145, .0040, br, Q @ T(-.03, 0, 0)); tube([(-.014, 0, 0), (.040, 0, 0)], .0036, br, Q); [box(.006, .013, .005, br, Q @ T(x, .008, -.0025), .0005) for x in (.024, .036)]
        dcol = ("#2F5C4F", "#7A2A22", "#E4DCCB", "#22324A", "#C9A24A", "#5A4636")[k % 6]; box(3, .05, .16, f0 if ft != 1 else mat("#8C877B", .8, bump=.004, scale=40), T(0, .36, -.02), .006); box(1.0, .04, 1, mat(dcol, .35, bump=.001, scale=30), T(0, .40, .14), .004); box(3, .03, 1, mat("#CFC7B6", .9, bump=.005, scale=60), T(0, .44, .0), 0)
        if k in (1, 4, 6, 9, 11):                                    # someone is at home
            sc0 = ("#23201E", "#C9392B", "#E9E2D0", "#6B4A2E", "#2F4B7A")[(1, 4, 6, 9, 11).index(k)]
            for s0 in (0, 1): M = T(.36 + s0 * .115 + random.uniform(-.01, .01), .16 + random.uniform(-.03, .03), 0, 0, 0, random.uniform(-14, 14)); lathe(spline([(0, 0), (.036, 0), (.046, .010), (.044, .030), (.036, .050), (.026, .056), (.020, .030), (0, .016)], 5), mat(sc0, .5), M, 40, 1, 2.9)
        if k in (2, 8): lathe([(.05, 0), (.075, .13), (.068, .13), (0, .12)], mat("#B0603F", .85), T(-.42, .20, 0), 40); [tube(spline([(-.42, .20, .12), (-.42 + .07 * C(a), .20 + .07 * S(a), .24), (-.42 + .16 * C(a), .20 + .16 * S(a), .20 + .06 * S(a * 3))], 4), .008, mat("#4C7A3C", .5), taper=lambda q: 1.3 - q) for a in [g0 * .5 for g0 in range(13)]]
        if k in (0, 10, 5): box(.23, .32, .012, mat("#D9D3C4", .8, var=.2, scale=60), T(-.405, -.13, .001, 0, 0, 24 + k), .002)
        cam((random.uniform(-.06, .06), -.42, 1.12), (random.uniform(-.03, .03), .03, 0), 37, roll=random.uniform(-4, 4)); light("SPOT", (.07, -.42, 1.19), (0, .0, 0), 40, .012, (1, .98, .95), 78, .9); shoot(f"mat{k:02d}", .8, "AgX - Medium High Contrast", True, 460, 64)

def cups():                                                          # one empty, one just poured, and the ring the first one left
    start((.05, .06, .08), .6); random.seed(21); W = mat("#7A7468", .34, bump=.0012, scale=5, stretch=(1, 14, 1), var=.30, Coat_Weight=.25, Coat_Roughness=.25); grid(3, 3, 8, 8, lambda x, y: 0, W); po = mat("#ECE7DA", .16, Coat_Weight=.8, bump=.0002, scale=300); cf = mat("#120A06", .04, Coat_Weight=1); st = mat("#C9CACC", .18, 1)
    def cup(x, y, a, lvl):
        lathe(spline([(0, .004), (.030, .004), (.034, .006), (.050, .009), (.068, .016), (.0765, .021), (.0765, .0235), (.066, .0195), (.050, .0125), (.034, .0105), (0, .0105)], 6), po, T(x, y, 0), 96); M = T(x, y, .010, 0, 0, a)
        lathe(spline([(0, 0), (.020, 0), (.022, .003), (.021, .006), (.030, .016), (.039, .034), (.0415, .052), (.0425, .060), (.0412, .0605), (.0395, .052), (.036, .034), (.026, .014), (0, .009)], 6), po, M, 96)
        tube(spline([(.0405, 0, .050), (.054, 0, .053), (.062, 0, .042), (.056, 0, .026), (.035, 0, .021)], 8), .0036, po, M, taper=lambda q: 1.15 - .3 * S(q * pi))
        if lvl: lathe([(0, lvl), (.0385, lvl), (.0400, lvl + .0009)], cf, M, 96)
        else: lathe([(0, .0115), (.014, .0115), (.018, .0120)], cf, M, 48); lathe([(.0362, .0365), (.0372, .0390)], mat("#6B4326", .4, Alpha=.5), M, 96)
    cup(-.070, .052, 38, 0); cup(.085, -.045, -24, .050); lathe([(.0352, .0003), (.0362, .0006), (.0385, .0006), (.0392, .0003)], mat("#24140C", .30, Alpha=.55), T(-.120, -.110, 0), 128)
    light("AREA", (-.75, .62, .62), (0, 0, 0), 20, .16, (1, .96, .9), sy=.5); light("AREA", (.8, .3, .5), (0, 0, 0), 1.4, .5); cam((.02, -.40, .47), (.012, -.018, .012), 62, 8, .60); shoot("cups", .25, "AgX - High Contrast")

def shed():                                                          # a bicycle, a tin wall, four in the afternoon
    start((.35, .45, .62), .45); random.seed(2); tin = mat("#8FA0A3", .42, .55, bump=.002, scale=14, var=.16, stretch=(1, 1, .25)); V, F = [], []; n = 900
    for z in (0, 2.4):
        for i in range(n + 1): x = -2.2 + 4.4 * i / n; V.append((x, .012 * S(x * 2 * pi / .076), z))
    F = [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)]; mesh(V, F, tin, True, T(0, .16, 0))
    for z in (.42, 1.55):
        for i in range(-14, 15): lathe([(0, .004), (.006, .003), (.009, 0)], mat("#6B5A4A", .6, .5), T(i * .152 + .019, .146, z, 90), 12)
    grid(6, 4, 200, 120, lambda x, y: .012 * noise.noise((x * 3, y * 3, 0)), mat("#6D675C", .9, bump=.02, scale=60, var=.2), T(0, -1.5, 0)); bicycle(T(-.62, -.10, 0) @ T(0, 0, 0, -8, 0, 0), "#C9A23A")
    for i in range(90): x = random.uniform(-2, 2); y = random.uniform(.02, .12); h = random.uniform(.05, .22); tube(spline([(x, y, 0), (x + random.uniform(-.02, .02), y - .01, h * .6), (x + random.uniform(-.07, .07), y - .03, h)], 4), .0022, mat("#4B5F34", .8), taper=lambda q: 1.2 - q)
    light("SUN", (-1.5, -1.15, 1.35), (0, 0, 0), 4.2, .5, (1, .93, .8)); cam((-.42, -2.3, .62), (-.42, .1, .56), 60, shift=0); shoot("shed", .1, "AgX - High Contrast")

def pad(w, d, h, m, M, e=.35, bend=0, n=48):                          # an upholstered cushion: a rounded box, bent round the sitter if asked
    P = lambda c, q: math.copysign(abs(c) ** q, c); V, F = [], []
    for j in range(n + 1):
        b = -pi / 2 + pi * j / n
        for k in range(2 * n): a = pi * k / n; x = w / 2 * P(C(b), e) * P(C(a), e); V.append((x, d / 2 * P(C(b), e) * P(S(a), e) + bend * x * x, h / 2 * P(S(b), e)))
    N = 2 * n
    for j in range(n): F += [(j * N + k, j * N + (k + 1) % N, (j + 1) * N + (k + 1) % N, (j + 1) * N + k) for k in range(N)]
    return mesh(V, F, m, True, M)

def swivel():                                                        # the chair keeps its back to us; the interview is over
    start((.02, .02, .022)); random.seed(37); vin, steel, black = mat("#6E6A64", .42, bump=.0010, scale=160, Coat_Weight=.35, Coat_Roughness=.3), mat("#C9CACC", .16, 1), mat("#0B0B0C", .38)
    X = T(-.02, 0, 0, 0, 0, 9)
    pad(.50, .47, .095, vin, X @ T(0, .02, .475), .42); pad(.46, .070, .36, vin, X @ T(0, -.235, .845, -9), .40, .55); tube([(-.215, -.262, .69), (.215, -.262, .69)], .004, black, X)
    tube(spline([(0, -.02, .415), (0, -.20, .405), (0, -.292, .46), (0, -.300, .62), (0, -.284, .80)], 8), .017, steel, X); box(.15, .016, .13, steel, X @ T(0, -.275, .755, -9), .006); lathe([(0, -.012), (.020, -.012), (.024, 0), (.020, .012), (0, .012)], black, X @ T(0, -.318, .60, 90), 24)
    box(.20, .20, .03, black, X @ T(0, .02, .400), .01); lathe([(.026, .11), (.026, .27), (.019, .27), (.019, .41), (0, .41)], steel, X @ T(0, .02, 0), 32); lathe([(0, .075), (.045, .075), (.045, .125), (.030, .14), (0, .14)], steel, X @ T(0, .02, 0), 32); tube([(.02, .02, .39), (.27, .05, .385)], .006, steel, X); lathe([(0, -.03), (.011, -.028), (.013, .02), (0, .03)], black, X @ T(.27, .05, .385, 0, 90), 16)
    for k in range(5):
        a = R(72 * k + 20); c, s = C(a), S(a); tube([(0, .02, .105), (.17 * c, .02 + .17 * s, .100), (.305 * c, .02 + .305 * s, .078)], .017, steel, X, taper=lambda q: 1.15 - .35 * q); lathe([(0, 0), (.010, 0), (.010, .035), (0, .035)], steel, X @ T(.300 * c, .02 + .300 * s, .048), 12)
        for q in (-1, 1): lathe([(0, -.008), (.018, -.008), (.0245, -.004), (.0245, .004), (.018, .008), (0, .008)], black, X @ T(.300 * c, .02 + .300 * s, .0245, 0, 0, 72 * k + 60) @ T(0, q * .013, 0, 90), 24)
    lino = mat("#B9B5AA", .22, bump=.0012, scale=9, var=.10); wall = mat("#C9C5BA", .85, bump=.002, scale=70); wood = mat("#7A6A55", .4, bump=.002, scale=6, stretch=(1, 12, 1), var=.2)
    for a in range(-9, 10):
        for b in range(-4, 12): box(.448, .448, .02, lino, T(a * .45 + .1, b * .45, -.02 + random.uniform(-.0003, .0003)), .001)
    box(12, .1, 1.02, wall, T(0, 2.75, 0), 0); box(12, .1, 1.2, wall, T(0, 2.75, 2.35), 0); [box(4, .1, 3, wall, T(s0 * 3.15, 2.75, 0), 0) for s0 in (1, -1)]; box(12, .02, .10, black, T(0, 2.69, 0), 0); box(2.44, .16, .035, mat("#E9E6DD", .4), T(0, 2.66, 1.0), .004)
    for i in range(43): box(2.28, .026, .0015, mat("#EDEBE4", .5, Transmission_Weight=0), T(0, 2.62, 1.04 + i * .0305, 52 + random.uniform(-2, 2) + (26 if i in (17, 18) else 0), 0, random.uniform(-.25, .25)), 0)
    for x in (-.75, .75): tube([(x, 2.604, 1.03), (x, 2.604, 2.35)], .0012, wall)
    box(2.4, .02, 1.4, mat((1, 1, 1), emit=2.6), T(0, 2.80, 1.0), 0)
    box(1.50, .70, .035, wood, T(.10, 1.22, .72), .004); box(1.40, .025, .40, wood, T(.10, .95, .32), .002); [box(.045, .60, .72, steel, T(.10 + s0 * .69, 1.22, 0), .004) for s0 in (1, -1)]           # the desk, cleared
    box(.33, .25, .012, black, T(-.36, 1.25, .757), .003); [box(.33, .006, .055, black, T(-.36, 1.25 + q * .122, .757), .001) for q in (-1, 1)]; box(.21, .297, .001, mat("#F6F4EC", .8), T(.12, 1.08, .756, 0, 0, 7), 0); tube([(.20, 1.02, .762), (.30, 1.10, .762)], .004, black)
    lathe([(0, 0), (.13, 0), (.15, .30), (.143, .30), (.12, .01), (0, .01)], mat("#8E9294", .4, .8), T(-1.02, .95, 0), 40)
    light("AREA", (0, 2.45, 1.95), (0, .2, .1), 95, 2.0, (1, 1, 1), sy=1.0); light("AREA", (-2.2, -2.0, 2.3), (0, 0, .7), 17, .7); light("AREA", (2.6, -.6, 1.6), (0, 0, .7), 7, .4)
    cam((.08, -2.55, .70), (.012, .3, .640), 47); shoot("swivel", .10, "AgX - High Contrast")

def long_exposure(name, move, n, exp, look):                          # the shutter stays open: n moments added up as light, then developed once
    r = SC.render; r.engine = "CYCLES"; use_gpu(SC); SC.cycles.samples, SC.cycles.use_denoising = max(24, SPP // 6), False; r.resolution_x = r.resolution_y = PX; r.resolution_percentage = 100; r.use_persistent_data = True
    r.image_settings.file_format = "OPEN_EXR"; r.image_settings.color_mode = "RGB"; r.image_settings.color_depth = "16"; f0 = os.path.join(OUT, "_" + name + ".exr"); acc = np.zeros(PX * PX * 4, np.float32)
    for k in range(n): move(k / n); SC.cycles.seed = k; r.filepath = f0; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f0); b = np.empty(PX * PX * 4, np.float32); im.pixels.foreach_get(b); acc += b / n; bpy.data.images.remove(im); print("MOMENT", k + 1, n, flush=True)
    os.remove(f0); acc[3::4] = 1; im = bpy.data.images.new("sum", PX, PX, alpha=False, float_buffer=True); im.pixels.foreach_set(acc); im.update()
    v = SC.view_settings; v.view_transform = "AgX"; v.look = look; v.exposure = exp; r.image_settings.file_format = "JPEG"; r.image_settings.color_mode = "RGB"; r.image_settings.quality = 94; im.save_render(os.path.join(OUT, name + ".jpg"), scene=SC); print("SHOT", name, flush=True)

def curtain():                                                       # eight seconds in the kitchen: the chair held still, the curtain did not
    start((.012, .020, .024)); random.seed(23); green, gloss, cream, floor = mat("#1F4A36", .80, bump=.003, scale=34, var=.10), mat("#16382A", .30, bump=.0015, scale=20, Coat_Weight=.4), mat("#E9DFC6", .5, bump=.001, scale=60), mat("#6B4A2C", .32, bump=.0015, scale=7, stretch=(12, 1, 1), var=.30)
    box(8, .1, 3.2, green, T(0, 1.30, 0), 0); box(8, .02, .92, gloss, T(0, 1.245, 0), 0); box(8, .035, .035, gloss, T(0, 1.238, .92), .006); box(8, .03, .13, gloss, T(0, 1.235, 0), .006)
    for i in range(-22, 23): box(.0035, .006, .92, mat("#0E241B", .6), T(i * .115 + .03, 1.234, 0), 0)
    for i in range(-24, 25): box(.128, 5, .02, floor, T(i * .13, 0, -.02 + random.uniform(-.0008, .0008)), .0015)
    win = mat((.13, .36, .42), emit=.62); box(1.02, .02, 1.36, win, T(-.66, 1.246, .98), 0)                                                                                                             # dusk outside
    for x, z, w, h in ((-1.20, .92, .075, 1.48), (-.12, .92, .075, 1.48), (-.66, .92, 1.15, .075), (-.66, 2.33, 1.15, .075), (-.66, 1.70, 1.05, .035), (-.66, .95, .035, 1.40)): box(w, .05, h, cream, T(x, 1.225, z), .004)
    box(1.26, .15, .03, cream, T(-.66, 1.17, .905), .004); tube([(-1.40, 1.14, 2.46), (.16, 1.14, 2.46)], .009, mat("#A98A4A", .3, 1))
    # the chair: turned legs, a plank seat, five spindles, white gloss that has been painted once too often
    M = T(.36, .16, 0, 0, 0, -27); w = mat("#E6DCC4", .34, bump=.0010, scale=45, Coat_Weight=.35); leg = lambda a, b, r0: tube([a, tuple(np.array(a) * .5 + np.array(b) * .5), b], r0, w, M, taper=lambda q: .82 + .55 * S(pi * q))
    pad(.44, .42, .040, w, M @ T(0, 0, .455), .30)
    for sx in (1, -1): leg((sx * .165, -.150, .445), (sx * .205, -.195, 0), .0165); leg((sx * .150, .150, .445), (sx * .190, .215, 0), .0165); tube([(sx * .190, -.178, .17), (sx * .176, .185, .19)], .010, w, M); tube(spline([(sx * .178, .175, .46), (sx * .190, .205, .68), (sx * .198, .245, .925)], 6), .0145, w, M)
    tube([(-.183, .004, .180), (.183, .004, .180)], .010, w, M); tube([(-.190, -.180, .245), (.190, -.180, .245)], .010, w, M)
    for i in range(5): x = (i - 2) * .064; tube(spline([(x * .92, .178, .465), (x, .215 + .012 * (1 - (i - 2) ** 2 / 4), .68), (x * 1.06, .240 + .020 * (1 - (i - 2) ** 2 / 4), .885)], 6), .0074, w, M, taper=lambda q: .8 + .5 * S(pi * q))
    for z, h, k in ((.880, .075, 1),): V = [(x, .243 + .024 * (1 - (x / .21) ** 2) + dy, z + dz + (.022 * (1 - (x / .21) ** 2) if dz else 0)) for dy, dz in ((-.010, 0), (-.010, h), (.010, h), (.010, 0)) for x in [(-.212 + .424 * j / 24) for j in range(25)]]; ob = mesh(V, [(a * 25 + j, a * 25 + j + 1, ((a + 1) % 4) * 25 + j + 1, ((a + 1) % 4) * 25 + j) for a in range(4) for j in range(24)] + [(0, 25, 50, 75), (24, 99, 74, 49)], w, False, M); q = ob.modifiers.new("b", "BEVEL"); q.width, q.segments, q.limit_method = .006, 3, "ANGLE"; ob.data.shade_smooth()
    # the net
    n, m0 = 220, 90; net = bpy.data.materials.new("net"); net.use_nodes = True; t = net.node_tree; t.nodes.clear(); o = t.nodes.new("ShaderNodeOutputMaterial"); a, b, x, y, tr = t.nodes.new("ShaderNodeBsdfDiffuse"), t.nodes.new("ShaderNodeBsdfTranslucent"), t.nodes.new("ShaderNodeMixShader"), t.nodes.new("ShaderNodeMixShader"), t.nodes.new("ShaderNodeBsdfTransparent"); a.inputs[0].default_value = b.inputs[0].default_value = (.92, .86, .72, 1); x.inputs[0].default_value, y.inputs[0].default_value = .45, .70; t.links.new(a.outputs[0], x.inputs[1]); t.links.new(b.outputs[0], x.inputs[2]); t.links.new(tr.outputs[0], y.inputs[1]); t.links.new(x.outputs[0], y.inputs[2]); t.links.new(y.outputs[0], o.inputs[0])
    ob = mesh([(0, 0, 0)] * ((n + 1) * (m0 + 1)), [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m0) for i in range(n)], net, True)
    def move(q):
        g = .5 - .5 * C(q * 2 * pi) if q < .5 else .55 + .45 * S(q * 5 * pi) ** 2; ph = q * 9; co = []                                                                                                    # two breaths of wind
        for j in range(m0 + 1):
            v = j / m0; sw = v ** 1.55
            for i in range(n + 1): u = i / n; fold = .034 * S(u * 58 + 1.4 * S(u * 9)) * (1 - .45 * sw * g); lift = g * sw * (.80 + .34 * S(u * 4.2 + ph) + .12 * S(u * 11 - ph * 1.7)); co.append((-1.34 + 1.36 * u + lift * (.95 + .30 * S(ph * .7 + v * 3)) + .02 * S(v * 9 + ph + u * 6) * g, 1.13 + fold - lift * .92 - .06 * S(v * 6 - ph * 1.3 + u * 5) * g * sw, 2.45 - 1.95 * v + lift * lift * .50))
        ob.data.vertices.foreach_set("co", np.array(co, np.float32).ravel()); ob.data.update()
    bulb = mat((1, .66, .30), emit=16); lathe(spline([(0, -.055), (.022, -.045), (.030, -.02), (.018, .02), (.013, .04)], 5), bulb, T(.98, .10, 2.34), 24); light("POINT", (.98, .10, 2.30), (0, 0, 0), 105, .030, (1, .62, .29)); light("AREA", (-.66, 1.10, 1.7), (-.3, 0, .6), 7, 1.0, (.45, .78, .85), sy=1.3); light("AREA", (1.8, -2.4, 1.9), (0, .4, .8), 5, 1.2, (1, .74, .46))
    cam((.14, -2.55, 1.12), (.00, .5, .905), 44, 9, 2.72); long_exposure("curtain", move, 48, 1.25, "AgX - Medium High Contrast")

def blocks():                                                        # eight starting blocks from the deck; number six was put back the wrong way round
    for part in ("blocks", "blocks_id"):
        idp = part == "blocks_id"; start((0, 0, 0) if idp else (.74, .82, 1), 1 if idp else .42); random.seed(6); E = lambda c: mat(c, emit=1) if idp else None
        lem = mat((1, 0, 0), emit=1) if idp else mat("#EFE6C8", .30, bump=.0008, scale=50, Coat_Weight=.3); wal = mat((0, 1, 0), emit=1) if idp else mat("#EDE7DC", .85, bump=.0016, scale=26, var=.035); wat = mat((0, 0, 1), emit=1) if idp else mat("#46606E", .03, Coat_Weight=1, bump=.004, scale=9, detail=3, var=.35); dk = mat((0, 0, 0), emit=1) if idp else mat("#D9D3C4", .42); grout, blk, rub = (mat((0, 0, 0), emit=1) if idp else mat(c, .6) for c in ("#5F5B52", "#101319", "#33363B"))
        if idp:
            for q in (lem, wal, wat, dk, grout, blk, rub): next(n for n in q.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0, 0, 0, 1); next(n for n in q.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Specular IOR Level"].default_value = 0
        SP = .80
        for i in range(8):
            x = (i - 3.5) * SP; six = i == 5; M = T(x, 0, 0, 0, 0, 180 if six else random.uniform(-.6, .6)); w, d = .56, .60                    # local +Y looks at the water
            V = [(-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (w / 2, d / 2, 0), (-w / 2, d / 2, 0), (-w / 2, -d / 2, .74), (w / 2, -d / 2, .74), (w / 2, d / 2, .57), (-w / 2, d / 2, .57)]
            o = mesh(V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], lem, False, M); q = o.modifiers.new("b", "BEVEL"); q.width, q.segments = .018, 4; o.data.shade_smooth(); o.modifiers.new("n", "WEIGHTED_NORMAL")
            o = mesh([(-w / 2 + .035, -d / 2 + .04, .7405), (w / 2 - .035, -d / 2 + .04, .7405), (w / 2 - .035, d / 2 - .03, .5815), (-w / 2 + .035, d / 2 - .03, .5815)], [(0, 1, 2, 3)], rub, False, M @ T(0, 0, .0035)); box(.40, .24, .27, lem, M @ T(0, -d / 2 - .118, 0), .014, 4); box(.35, .19, .004, rub, M @ T(0, -d / 2 - .118, .270), 0)
            tube(spline([(-.19, d / 2 + .0, .43), (-.19, d / 2 + .055, .43), (.19, d / 2 + .055, .43), (.19, d / 2, .43)], 1), .013, mat("#C9CACC", .2, 1) if not idp else blk, M)
        for a in range(-17, 18):
            for b in range(-19, 3): box(.243, .232, .02, dk, T(a * .25, b * .25 + .15, -.02 + random.uniform(-.0006, .0006)), .003)
        box(12, 6, .01, grout, T(0, -2, -.022), 0); box(12, .16, .05, dk, T(0, .80, -.02), .02); box(12, .06, .8, dk, T(0, .92, -.85), 0)
        grid(26, 9.2, 520, 260, lambda x, y: .012 * noise.noise((x * 2.1, y * 1.1, 0)) + .006 * noise.noise((x * 5.3, y * 2.6, 4)), wat, T(0, 5.5, -.16)); box(34, .1, 9, wal, T(0, 10.1, -.4), 0); box(34, .06, .17, blk if idp else mat("#4B6E86", .4), T(0, 10.04, -.15), 0)
        for i in range(9):
            x = (i - 4) * SP
            for j in range(90): lathe([(0, -.036), (.040, -.034), (.048, 0), (.040, .034), (0, .036)], blk if (j // 5) % 3 == 0 else (dk if idp else mat("#EDEBE4", .4)), T(x + .008 * S(j * .3 + i), 1.05 + j * .10, -.145, 90), 10)
        if idp: SC.view_settings.view_transform = "Standard"
        else: light("SUN", (-1.05, -.62, 1.12), (0, 0, 0), 3.6, 1.1, (1, .97, .92))
        cam((0, -7.4, 2.35), (0, .55, 1.545), 40); SC.camera.data.shift_y = .145                                    # blocks low in the frame, the wall left free for the name
        if idp: r = SC.render; r.engine = "CYCLES"; use_gpu(SC); SC.cycles.samples, SC.cycles.use_denoising = 32, False; r.resolution_x = r.resolution_y = PX; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.filepath = os.path.join(OUT, part + ".png"); bpy.ops.render.render(write_still=True); print("SHOT", part, flush=True)
        else: shoot(part, .1, "AgX - High Contrast")

def desk():                                                          # nine channels of a mixing desk, life size: 315 mm across
    start((.03, .03, .032)); random.seed(20); pan, slot, scr, cap, cap9, line = mat("#4B4C4A", .42, .1, bump=.00025, scale=420), mat("#040404", .6), mat("#B9BABC", .25, 1), mat("#101012", .34, bump=.0002, scale=300), mat("#B9B4A6", .34), mat("#EDEAE0", .5)
    P, y0, L = .0325, -.060, .104; box(.36, .36, .004, pan, T(0, 0, -.004), 0); X = [(-4 + i) * P for i in range(9)]
    for i in range(10): box(.0009, .36, .0012, slot, T(-4.5 * P + i * P, 0, -.0008), 0)
    lev = [.72, .90, .015, .50, .62, .80, .38, 1.0, .20]                                                                                                                                               # no bass is all the way down, the kettle is all the way up
    for i, x in enumerate(X):
        box(.0036, L + .012, .003, slot, T(x, y0 + .010, -.0026), .0004)
        for k in range(11): z = y0 + .010 - L / 2 + L * k / 10; [box(.0060 if k % 5 == 0 or k == 7 else .0036, .0006 if k != 7 else .0011, .0002, line, T(x + s0 * .0086, z, .0000), 0) for s0 in (1, -1)]
        q = y0 + .010 - L / 2 + L * lev[i]; m = cap9 if i == 7 else cap; w, d, h = .0150, .0290, .0110                                                                                                    # the cap: high at both ends, a finger groove in the middle
        prof = [(-d / 2, 0), (-d / 2 + .0012, h * .80), (-d / 2 + .0030, h), (-.0070, h * .92), (-.0026, h * .58), (0, h * .52), (.0026, h * .58), (.0070, h * .92), (d / 2 - .0030, h), (d / 2 - .0012, h * .80), (d / 2, 0)]; prof = spline(prof, 4); n = len(prof)
        o = mesh([(s0 * w / 2, a, b + .0035) for s0 in (-1, 1) for a, b in prof], [(j, j + 1, n + j + 1, n + j) for j in range(n - 1)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))], m, False, T(x, q, 0)); e = o.modifiers.new("b", "BEVEL"); e.width, e.segments, e.limit_method = .0008, 3, "ANGLE"; o.data.shade_smooth(); box(w * .98, .0011, .0006, line if i != 7 else slot, T(x, q, .0035 + h * .52 - .0002), 0); box(.0024, .006, .006, scr, T(x, q, -.001), 0)
        for j, z in enumerate((.040, .082, .124, .166)):                                                                                                                                                 # sends
            a = random.uniform(-140, 140) if (i, j) != (7, 1) else 150; K = T(x, z, 0, 0, 0, -a); lathe(spline([(.0098, 0), (.0096, .0045), (.0078, .0052), (.0070, .0130), (.0062, .0142), (0, .0144)], 4), cap if j % 2 else cap9, K, 40, 1, 1, .10, 18); box(.0011, .0074, .0006, line if j % 2 else slot, K @ T(0, .0034, .0141), 0)
            for k in range(11): b = R(-140 + 28 * k); box(.0006, .0022, .0002, line, T(x + .0128 * S(b), z + .0128 * C(b), 0, 0, 0, -math.degrees(b)), 0)
    for a in (-.1535, .1535):
        for z in (-.138, -.010, .150): lathe([(.0042, 0), (.0038, .0016), (0, .0020)], scr, T(a, z, 0), 20); box(.0062, .0009, .0004, slot, T(a, z, .0018, 0, 0, random.uniform(0, 180)), 0)
    tp = mat("#E3D9BD", .75, bump=.00035, scale=260, stretch=(1, .25, 1), var=.05)
    for y, h, a, e, s in ((-.1385, .0245, .25, .1500, 1),):                                                                                                                                              # masking tape, torn by hand
        nx = 320; J = [[random.uniform(-.0011, .0011) for _ in range(24)] for _ in range(2)]; V = [(-e - .001 + J[0][min(23, int(b / 24 * 24))] if i_ == 0 else (e + J[1][b % 24] if i_ == nx else -e + 2 * e * i_ / nx), h * (b / 24 - .5), .0005 + .0007 * max(0, noise.noise((i_ * .12, b * .22, 5))) ** 1.3) for b in range(25) for i_ in range(nx + 1)]; mesh(V, [(b * (nx + 1) + i_, b * (nx + 1) + i_ + 1, (b + 1) * (nx + 1) + i_ + 1, (b + 1) * (nx + 1) + i_) for b in range(24) for i_ in range(nx)], tp, True, T(0, y, 0, 0, 0, a))
    light("AREA", (-.42, .30, .20), (0, 0, 0), 2.6, .06, sy=.16); light("AREA", (.4, .1, .5), (0, 0, 0), .55, .4); light("AREA", (0, -.5, .5), (0, 0, 0), .35, .5); cam((0, 0, 1), (0, 0, 0), 50, ortho=.315); shoot("desk", .55, "AgX - High Contrast")

ALL = dict(straps=straps, lanterns=lanterns, roof=roof, duo=duo, lane=lane, crossing=crossing, street=street, doors=doors, eggs=eggs, mats=mats, cups=cups, shed=shed, swivel=swivel, curtain=curtain, blocks=blocks, desk=desk)
os.makedirs(OUT, exist_ok=True)
for n, f in ALL.items():
    if not ONLY or n in ONLY: f()
