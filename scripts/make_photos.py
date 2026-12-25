"""The older sleeve photographs: nine pictures taken inside the version 2 model, and six small scenes built here from nothing.

    blender -b archive/v2_2026-12-24/blender/side_a_v2.blend -P scripts/make_photos.py -- OUTDIR [NAME ...]

Taken inside the model: bass kit stylus stairs noren wheel tiles lantern cup. Built here: sea ridges windows cloth canopy glasses.
The finished pictures are in assets/photos, so this is only needed to change one of them. The camera positions belong to the version 2 building and do not fit version 3.
The twelve newer photographs (straps lanterns roof duo lane crossing street doors eggs mats cups shed) come from scripts/sleeves/studio.py, which needs no model.
noren, lantern and canopy are no longer printed; they stay for the archived version 2 sheets. Monochrome on purpose: the print scripts in scripts/sleeves turn them into duotones, halftones and photocopies.
"""
import bpy, sys, os, math, random
from mathutils import Vector, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cycles_device import use_gpu
argv = sys.argv[sys.argv.index("--") + 1:]
OUT, ONLY = argv[0], argv[1:]
os.makedirs(OUT, exist_ok=True)
s = bpy.context.scene
BFL, LFZ = -2.55, 2.92


def setup(sc, spp=72, look="AgX - High Contrast", exp=0):
    sc.render.engine = "CYCLES"; use_gpu(sc); sc.cycles.samples = spp; sc.cycles.use_denoising = True
    sc.render.resolution_x = sc.render.resolution_y = 900; sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.color_mode = "BW"; sc.render.image_settings.quality = 93
    sc.view_settings.view_transform = "AgX"
    try: sc.view_settings.look = look
    except TypeError: pass
    sc.view_settings.exposure = exp


def cam(sc, loc, tgt, lens, fstop=None, roll=0):
    cd = bpy.data.cameras.new("ph"); cd.lens, cd.clip_start, cd.clip_end = lens, .01, 500
    ob = bpy.data.objects.new("ph", cd); sc.collection.objects.link(ob); ob.location = loc
    ob.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); ob.rotation_euler.rotate_axis("Z", math.radians(roll))
    if fstop: cd.dof.use_dof, cd.dof.aperture_fstop, cd.dof.focus_distance = True, fstop, (Vector(tgt) - Vector(loc)).length
    sc.camera = ob


def lamp(sc, loc, tgt, e, size=.1, kind="SPOT", spot=50):
    ld = bpy.data.lights.new("ph", kind); ld.energy = e
    if kind == "SPOT": ld.spot_size, ld.spot_blend, ld.shadow_soft_size = math.radians(spot), .5, size
    elif kind == "AREA": ld.size = size
    elif kind == "SUN": ld.angle = math.radians(size)
    ob = bpy.data.objects.new("ph", ld); sc.collection.objects.link(ob); ob.location = loc
    ob.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return ob


INSIDE = {   # name: frame, camera, target, lens, f-stop, roll, exposure, extra lamps
    "bass": (109, (6.35, 2.10, BFL + 1.35), (4.98, 3.33, BFL + 1.02), 62, 5.6, -9, .7, [((4.9, 2.0, BFL + 1.9), (4.95, 3.4, BFL + .9), 55)]),
    "kit": (109, (5.35, 2.65, BFL + 2.05), (6.05, 3.35, BFL + .70), 34, 4, -18, .8, [((6.6, 2.6, BFL + 2.1), (6.0, 3.3, BFL + .7), 60)]),
    "stylus": (1, (6.36, 1.92, 1.52), (5.88, 2.27, 1.415), 95, 2.8, 0, .2, []),
    "stairs": (109, (4.40, 3.88, BFL + 1.45), (2.0, 3.90, BFL + 1.55), 26, None, 0, 1.4, []),
    "noren": (109, (.80, -2.6, 1.55), (.80, 0, 1.55), 42, None, 0, .9, []),
    "wheel": (1, (3.2, -2.6, 1.5), (4.0, -.40, .10), 62, None, 8, .1, []),
    "tiles": (1, (-4.5, -7.0, 7.6), (1.4, .6, 5.1), 95, None, 0, .1, []),
    "lantern": (109, (3.0, 1.0, LFZ + 1.0), (1.95, 2.25, 4.62), 45, 2.8, 0, .2, []),
    "cup": (109, (6.50, .92, BFL + 1.22), (6.46, 1.53, BFL + .54), 55, 4, 25, 1.2, [((6.9, 2.1, BFL + 1.5), (6.4, 1.5, BFL + .5), 14)]),
}
if bpy.data.filepath: setup(s)
for n, (f, loc, tgt, lens, fs, roll, ex, extra) in INSIDE.items():
    if ONLY and n not in ONLY: continue
    if "side_a_v2" not in bpy.data.filepath: raise SystemExit(f"{n} is taken inside the version 2 model: open archive/v2_2026-12-24/blender/side_a_v2.blend")
    s.frame_set(f); cam(s, loc, tgt, lens, fs, roll); L = [lamp(s, a, b, e) for a, b, e in extra]
    s.view_settings.exposure = ex; s.render.filepath = os.path.join(OUT, n + ".jpg"); bpy.ops.render.render(write_still=True); print("PHOTO", n, flush=True)
    for o in L: bpy.data.objects.remove(o)


def new_scene(sky, strength=1.0):
    sc = bpy.data.scenes.new("L"); bpy.context.window.scene = sc if bpy.context.window else None
    w = bpy.data.worlds.new("L"); sc.world = w; b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    b.inputs[0].default_value = (sky, sky, sky, 1); b.inputs[1].default_value = strength
    return sc


def mat(v, rough=.6, metal=0, emit=0):
    m = bpy.data.materials.new("L"); p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (v, v, v, 1); p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal
    if emit: p.inputs["Emission Color"].default_value = (1, 1, 1, 1); p.inputs["Emission Strength"].default_value = emit
    return m


def mesh(sc, vs, fs, m, smooth=True):
    me = bpy.data.meshes.new("L"); me.from_pydata(vs, [], fs); me.materials.append(m)
    me.polygons.foreach_set("use_smooth", [smooth] * len(me.polygons)); me.update()
    o = bpy.data.objects.new("L", me); sc.collection.objects.link(o); return o


def field(sc, x0, x1, y0, y1, nx, ny, h, m):
    vs = [(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * (j / ny) ** 1.7, 0) for j in range(ny + 1) for i in range(nx + 1)]
    vs = [(x, y, h(x, y)) for x, y, _ in vs]
    return mesh(sc, vs, [[j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i] for j in range(ny) for i in range(nx)], m)


def shoot(sc, n):
    sc.render.filepath = os.path.join(OUT, n + ".jpg"); bpy.ops.render.render(write_still=True, scene=sc.name); print("PHOTO", n, flush=True)


N = lambda x, y, z=0: noise.noise(Vector((x, y, z)))
want = lambda n: not ONLY or n in ONLY
if want("sea"):
    sc = new_scene(.62); setup(sc, 64)
    field(sc, -60, 60, 0, 240, 420, 520, lambda x, y: .22 * math.sin(y * .9 + 1.6 * N(x * .08, y * .05)) + .30 * N(x * .35, y * .55) + .10 * N(x * 1.5, y * 2.2) + .035 * N(x * 5, y * 6), mat(.02, .12))
    lamp(sc, (20, 200, 26), (0, 0, 0), 5, 1.5, "SUN"); cam(sc, (0, -3, 2.3), (0, 60, 1.2), 48); shoot(sc, "sea")
if want("ridges"):
    sc = new_scene(.85); setup(sc, 48, "AgX - Medium High Contrast")
    for k in range(7):
        y = 14 + k * 13; v = .012 + .62 * (k / 6) ** 1.25
        pts = [(x * .25, y, -14) for x in range(-400, 401)] + [(x * .25, y, -3.8 + k * 1.75 + (3.2 + k * .55) * (N(x * .016 + k * 9.1, k) + .42 * N(x * .05, k * 3.1) + .16 * abs(N(x * .17, k * 5)) + .05 * N(x * .7, k))) for x in range(-400, 401)]
        m = mat(0, 1, 0, 0); p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); p.inputs["Emission Color"].default_value = (v, v, v, 1); p.inputs["Emission Strength"].default_value = 1; p.inputs["Specular IOR Level"].default_value = 0
        mesh(sc, pts, [[i, i + 1, 801 + i + 1, 801 + i] for i in range(800)], m, False)
    cam(sc, (0, -18, 2.2), (0, 60, 5.5), 50); shoot(sc, "ridges")
if want("windows"):
    sc = new_scene(.01); setup(sc, 64, "AgX - High Contrast", .6); rnd = random.Random(5)
    wall, on = mat(.05, .7), [mat(.5, .5, 0, e) for e in (.5, 1.4, 3.0)]; off = mat(.02, .1)
    vs, fs = {}, {}
    def box(k, x0, x1, y0, y1, z0, z1):
        V, F = vs.setdefault(k, []), fs.setdefault(k, []); n = len(V)
        V += [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)]; F += [[n + i for i in f] for f in ((0, 1, 2, 3), (5, 4, 7, 6), (4, 0, 3, 7), (1, 5, 6, 2), (3, 2, 6, 7))]
    for bx, by, w, h in ((-9, 4, 8, 19), (0, 0, 7.5, 15), (8.4, 6, 9, 23), (-19, 9, 9, 14), (18, 10, 9, 16)):
        box("w", bx, bx + w, by, by + 5, 0, h)
        for fl in range(int(h / 1.25) - 1):
            for c in range(int(w / 1.25)):
                k = rnd.choice(["off"] * 7 + ["0", "1", "1", "2"]); x, z = bx + .45 + c * 1.25, .9 + fl * 1.25
                box(k, x, x + .72, by - .02, by + .02, z, z + .78)
    for k in vs: mesh(sc, vs[k], fs[k], wall if k == "w" else off if k == "off" else on[int(k)], False)
    lamp(sc, (-30, -20, 40), (0, 0, 8), .10, 5, "SUN"); cam(sc, (2, -34, 9), (2, 0, 10.5), 62, None, -4); shoot(sc, "windows")
if want("cloth"):
    sc = new_scene(.02); setup(sc, 64, "AgX - High Contrast", .4)
    field(sc, -3, 3, -3, 3, 420, 420, lambda x, y: .55 * N(x * .55 + .25 * y, y * .35, 1) + .24 * math.sin(3.1 * x + 2.2 * N(x * .5, y * .7, 4) + y) * (.6 + .5 * N(x, y, 2)) + .06 * N(x * 3, y * 1.4, 7), mat(.45, .32))
    lamp(sc, (-5, 1.5, 1.5), (0, 0, 0), 900, 1.2, "AREA"); lamp(sc, (4, -3, 3), (0, 0, 0), 60, 3, "AREA"); cam(sc, (0, 0, 7.2), (0, 0, 0), 62, None, 20); shoot(sc, "cloth")
if want("canopy"):                                                # looking straight up through beech leaves
    sc = new_scene(1.0, 1.25); setup(sc, 48, "AgX - High Contrast"); rnd = random.Random(11)
    leaf = mat(.10, .5); p = next(n for n in leaf.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); p.inputs["Transmission Weight"].default_value = .0
    tr = leaf.node_tree.nodes.new("ShaderNodeBsdfTranslucent"); tr.inputs[0].default_value = (.42, .42, .42, 1); ad = leaf.node_tree.nodes.new("ShaderNodeMixShader"); ad.inputs[0].default_value = .55
    ou = next(n for n in leaf.node_tree.nodes if n.type == "OUTPUT_MATERIAL"); L_ = leaf.node_tree.links; L_.new(p.outputs[0], ad.inputs[1]); L_.new(tr.outputs[0], ad.inputs[2]); L_.new(ad.outputs[0], ou.inputs[0])
    V, F, BV, BF = [], [], [], []
    shape = [(0, 0), (.10, .20), (.17, .45), (.15, .70), (.07, .90), (0, 1.0)]
    def twig(a, b, r0, r1):
        n = len(BV); d = (b - a).normalized(); x = d.orthogonal().normalized(); y = d.cross(x)
        for q, r in ((a, r0), (b, r1)): BV.extend(tuple(q + (x * math.cos(k * math.pi / 3) + y * math.sin(k * math.pi / 3)) * r) for k in range(6))
        BF.extend([n + k, n + (k + 1) % 6, n + 6 + (k + 1) % 6, n + 6 + k] for k in range(6))
    def spray(a, d, L, lvl):
        q = a
        for k in range(7):
            d = (d + Vector((rnd.uniform(-.22, .22), rnd.uniform(-.22, .22), rnd.uniform(-.06, .06)))).normalized(); e = q + d * L / 7; twig(q, e, .016 * L * (1 - k / 8) / (lvl + 1), .016 * L * (1 - (k + 1) / 8) / (lvl + 1)); q = e
            if lvl < 2 and k > 0:
                for s_ in (-1, 1): spray(q, (d + Vector((-d.y, d.x, rnd.uniform(-.15, .15))) * s_ * rnd.uniform(.7, 1.2)).normalized(), L * rnd.uniform(.34, .5), lvl + 1)
            if lvl == 2 or k > 4:
                for s_ in (-1, 1):
                    f = (d + Vector((-d.y, d.x, 0)) * s_ * 1.1).normalized(); w = Vector((-f.y, f.x, rnd.uniform(-.5, .5))).normalized(); z = rnd.uniform(.17, .27); n = len(V)
                    for (u, v) in shape: V.extend((tuple(q + f * v * z - w * u * z * 1.5 + Vector((0, 0, u * z * .5))), tuple(q + f * v * z + w * u * z * 1.5 + Vector((0, 0, u * z * .5)))))
                    F.extend([n + 2 * i, n + 2 * i + 1, n + 2 * i + 3, n + 2 * i + 2] for i in range(5))
    for k in range(9):
        a = k * 2 * math.pi / 9 + rnd.uniform(-.2, .2); R0 = 5.2; z = rnd.uniform(4.2, 8.5)
        spray(Vector((R0 * math.cos(a), R0 * math.sin(a), z)), Vector((-math.cos(a), -math.sin(a), .05)), rnd.uniform(3.6, 5.0), 0)
    mesh(sc, V, F, leaf, False); mesh(sc, BV, BF, mat(.02, .8))
    lamp(sc, (6, 4, 20), (0, 0, 0), 5, 1, "SUN"); cam(sc, (.3, -.4, 0), (0, 0, 6), 36, 1.2, 15); shoot(sc, "canopy")
if want("glasses"):                                               # empty tumblers on a sill, low sun behind them
    sc = new_scene(.10); setup(sc, 160, "AgX - Medium High Contrast", .3); rnd = random.Random(4)
    gl = mat(1, .02); p = next(n for n in gl.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); p.inputs["Transmission Weight"].default_value = 1; p.inputs["IOR"].default_value = 1.48
    def tumbler(x, y, r, h, m=40, ribs=0):
        prof = [(0, .012), (r * .80, .012), (r * .86, .03), (r * .97, h), (r, h + .002), (r * 1.03, h), (r * .95, .02), (r * .9, 0), (0, 0)]
        vs = [((q * (1 + (.02 * math.cos(ribs * a) if ribs and .02 < z < h * .7 and q > r * .9 else 0))) * math.cos(a) + x, q * (1 + (.02 * math.cos(ribs * a) if ribs and .02 < z < h * .7 and q > r * .9 else 0)) * math.sin(a) + y, z) for q, z in prof for a in (k * 2 * math.pi / m for k in range(m))]
        mesh(sc, vs, [[j * m + k, j * m + (k + 1) % m, (j + 1) * m + (k + 1) % m, (j + 1) * m + k] for j in range(len(prof) - 1) for k in range(m)], gl)
    for x, y, r, h, b in ((-.20, .02, .042, .12, 0), (-.085, -.05, .036, .09, 24), (.03, .05, .045, .15, 0), (.13, -.03, .034, .085, 18), (.235, .06, .040, .13, 0), (-.30, .12, .036, .10, 24), (.33, .0, .034, .09, 0)): tumbler(x, y, r, h, 96, b)
    mesh(sc, [(-3, -2, 0), (3, -2, 0), (3, 1.2, 0), (-3, 1.2, 0)], [[0, 1, 2, 3]], mat(.62, .35), False)
    mesh(sc, [(-4, 3, -1), (4, 3, -1), (4, 3, 4), (-4, 3, 4)], [[0, 1, 2, 3]], mat(.0, 1, 0, .85), False)
    lamp(sc, (.9, 2.6, 1.0), (0, 0, .04), 260, .10, "SPOT", 40); cam(sc, (.02, -.95, .30), (.02, 0, .072), 78, 2.0); shoot(sc, "glasses")
