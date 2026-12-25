"""Independent re-import check: size, materials, texture, clip length, motion. Ends with GLB PASS or exits with an error.
blender -b --factory-startup -P scripts/verify_glb.py -- [side_a_side_b.glb|side_a_side_b_draco.glb] [PREVIEW.png]"""
import bpy, os, sys, math
from mathutils import Vector
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
name = next((x for x in args if x.endswith(".glb")), "side_a_side_b.glb"); extra = [x for x in args if x.endswith(".png")]
src_path = os.path.join(os.environ.get("SIDE_A_EXPORTS", os.path.join(ROOT, "exports")), name)
if not os.path.exists(src_path): print("GLB FAIL: no file", src_path); sys.stdout.flush(); os._exit(1)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src_path)
s = bpy.context.scene
ob = [o for o in s.objects if o.type == "MESH"]
s.frame_set(1)
P = [o.matrix_world @ Vector(c) for o in ob for c in o.bound_box]
lo, hi = [min(p[i] for p in P) for i in range(3)], [max(p[i] for p in P) for i in range(3)]
print("SIZE", [round(b - a, 3) for a, b in zip(lo, hi)], "min", [round(v, 3) for v in lo])
print("OBJECTS", len(ob), "MATERIALS", len(bpy.data.materials), "IMAGES", [(i.name, i.size[:], i.packed_file is not None) for i in bpy.data.images if i.size[0]])
print("NO_MATERIAL", [o.name for o in ob if not o.data.materials or None in list(o.data.materials)])
acts = [(a.name, [round(v, 1) for v in a.frame_range]) for a in bpy.data.actions]
print("ACTIONS", len(acts), acts[:3])
names = [n for n in ("Window_Record", "TT_Listen_1_Platter", "Noren", "Roller_Grille") if n in s.objects]
def state(f):
    s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    r = {}
    for n in names:
        o = s.objects[n].evaluated_get(dg)
        r[n] = (o.matrix_world.to_quaternion(), sum((v.co for v in list(o.data.vertices)[::97]), Vector()))
    return r
a, b, e = state(0), state(40), state(216)      # the clip starts at 0 s
for n in names:
    print("MOTION", n, "0->40 rot", round(math.degrees(a[n][0].rotation_difference(b[n][0]).angle), 1), "deg, verts", round((a[n][1] - b[n][1]).length, 4),
          "| 0->216 rot", round(math.degrees(a[n][0].rotation_difference(e[n][0]).angle) % 360, 2), "verts", round((a[n][1] - e[n][1]).length, 4))
size = [hi[i] - lo[i] for i in range(3)]
bad = [t for t, ok in {"plan 10 x 22 m, 15 m high": 9.5 < size[0] < 12 and 18 < size[1] < 24 and 12 < size[2] < 17, "printed sheets": sum(i.size[0] >= 2048 for i in bpy.data.images) >= 3, "materials on everything": all(o.data.materials and None not in list(o.data.materials) for o in ob),
       "moving parts present": len(names) == 4, "records turn": all(a[n][0].rotation_difference(b[n][0]).angle > .3 for n in names if n in ("Window_Record", "TT_Listen_1_Platter")), "noren moves": "Noren" in names and (a["Noren"][1] - b["Noren"][1]).length > .001,
       "clip closes": all((lambda r: min(r, math.tau - r))(a[n][0].rotation_difference(e[n][0]).angle % math.tau) < .01 and (a[n][1] - e[n][1]).length < .01 for n in names)}.items() if not ok]
print("GLB", "PASS" if not bad else "FAIL " + "; ".join(bad), name, flush=True)
if bad: os._exit(1)
if extra:
    c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); s.collection.objects.link(c); s.camera = c
    t = Vector((4.4, 8.4, .6)); az, el = math.radians(54), math.radians(12)
    c.location = t + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * 60
    c.rotation_euler = (t - c.location).to_track_quat("-Z", "Y").to_euler(); c.data.lens = 75
    l = bpy.data.objects.new("l", bpy.data.lights.new("l", "SUN")); l.data.energy = 3; l.rotation_euler = (.8, .5, .6); s.collection.objects.link(l)
    w = bpy.data.worlds.new("w"); s.world = w; next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (.5, .52, .5, 1)
    s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 32; s.render.resolution_x, s.render.resolution_y = 1280, 720
    s.frame_set(1); s.render.filepath = extra[0]; bpy.ops.render.render(write_still=True)
