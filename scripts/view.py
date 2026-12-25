"""Render named cameras of one .blend. blender -b FILE -P scripts/view.py -- OUTDIR SAMPLES SCALE [day|night] CAMERA[:day|night] ...   (names without CAM_; ALL = every still camera)
RESUME=1 in the environment skips finished pictures and refuses a folder that belongs to another revision."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import bpy
from scene_geo import pose
a = sys.argv[sys.argv.index("--") + 1:]; out, spp, sc_ = os.path.abspath(a[0]), int(a[1]), float(a[2]); q = a[3:]; default = "day"
if q[0] in ("day", "night"): default = q.pop(0)
S = bpy.context.scene; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "HIP"; p.get_devices()
for d in p.devices: d.use = d.type == "HIP"
S.render.engine = "CYCLES"; S.cycles.device = "GPU"; S.cycles.samples = spp; S.cycles.use_denoising = True; S.cycles.denoising_use_gpu = True; S.render.use_persistent_data = True; S.render.resolution_percentage = 100; S.render.image_settings.file_format = "PNG"; os.makedirs(out, exist_ok=True)
every = sorted(o.name[4:] for o in S.objects if o.type == "CAMERA" and o.name != "CAM_Loop"); q = [n for k in q for n in (every if k == "ALL" else [k])]
missing = [k for k in q if "CAM_" + k.split(":")[0] not in bpy.data.objects]
if missing: print("NO SUCH CAMERA", missing, flush=True); os._exit(1)
col = lambda n: bpy.data.collections[n]


def show(n, v): col(n).hide_render = not v


tag = os.path.join(out, "revision.txt"); rev = str(S.get("revision"))
if os.environ.get("RESUME"):                                                           # final renders: pictures of another revision are never mixed in, finished ones are kept
    if os.path.exists(tag) and open(tag).read().strip() != rev: print("FAIL", out, "holds pictures of", open(tag).read().strip(), "and this scene is", rev, flush=True); os._exit(1)
    open(tag, "w").write(rev); q = [k for k in q if not os.path.exists(os.path.join(out, k.split(":")[0] + ("_night" if (k.split(":") + [default])[1] == "night" else "") + ".png"))]
t = time.time()
for i, k in enumerate(q):
    n, st = (k.split(":") + [default])[:2]; S.render.use_persistent_data = i + 1 < len(q) and (q[i + 1].split(":") + [default])[1] == st      # between day and night Cycles must forget its lamps
    c = bpy.data.objects["CAM_" + n]; S.camera = c; S.frame_set(128 if st == "night" else 1); f = c.get("figures", "")
    for o in [o for o in S.objects if "sweep" in o and c.get("open") and o.name.startswith(c["open"])]: o.animation_data_clear(); o.matrix_basis = pose(o, 1)
    show("16_Right_Party_Wall", c["wall"]); show("17_Street_Context", c.get("ctx", 0)); show("13_Scale_Figures", bool(f)); show("People_Shop_And_Loft", "G" in f); show("People_SIDE_B", "B" in f); S.view_settings.exposure = c["ev"]; dark = st == "night" and c.location.z > -.5; S.view_settings.use_white_balance = bool(c["wb"]); S.view_settings.white_balance_temperature = (c["wb"] - (700 if dark else 0)) if c["wb"] else 6500; S.view_settings.exposure += .3 if dark and c["wall"] else 0; S.view_settings.white_balance_tint = 10; w, h = c["size"]; S.render.resolution_x, S.render.resolution_y = int(w * sc_) // 2 * 2, int(h * sc_) // 2 * 2
    S.render.filepath = os.path.join(out, n + ("_night" if st == "night" else "") + ".png"); bpy.ops.render.render(write_still=True); print("SHOT", n, st, round(time.time() - t, 1), flush=True)
print("RENDERED", len(q), "of", len(q), flush=True)
