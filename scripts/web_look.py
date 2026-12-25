"""Second step of the browser version: photographs the surroundings of every room for reflections, writes the colour transform and the cameras.

    blender -b blender/web_lod.blend -P scripts/web_look.py -- OUTDIR [SAMPLES]

env_*.npy (equirectangular, 512 x 256), lut.npy (AgX with the look of the renders,
32 x 32 x 32 over log2 -10 .. +6.5), and in look.json the white balance matrices and every still camera.
"""
import bpy, sys, os, json, math, time
import numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; OUT = os.path.abspath(A[0]); SPP = int(A[1]) if len(A) > 1 else 96; S = bpy.context.scene; T0 = time.time(); say = lambda *a: print("LOOK", round(time.time() - T0, 1), *a, flush=True)
col = lambda n: next(c for c in bpy.data.collections if c.name.startswith(n)); TMP = os.path.join(OUT, "tmp.exr"); look = {}


def as_image(a, name="A"):
    h, w = a.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=False, float_buffer=True); q = np.ones((h, w, 4), "f"); q[..., :3] = a; im.pixels.foreach_set(q.ravel()); im.update(); return im


def read(path):
    im = bpy.data.images.load(path, check_existing=False); w, h = im.size; q = np.empty(w * h * 4, "f"); im.pixels.foreach_get(q); bpy.data.images.remove(im); return q.reshape(h, w, 4)[..., :3].copy()


# ------------------------------------------------------------------ colour: the same transform as the renders, sampled once
def shown(a, view=None, look_=None, wb=None):
    """What Blender shows for scene values `a`: 16 bit display values between 0 and 1."""
    v = S.view_settings; keep = (v.view_transform, v.look, v.exposure, v.use_white_balance); v.exposure = 0
    if view: v.look = "None"; v.view_transform = view
    v.use_white_balance = bool(wb)
    if wb: v.white_balance_temperature, v.white_balance_tint = wb
    r = S.render.image_settings; f = (r.file_format, r.color_mode, r.color_depth); r.file_format, r.color_mode, r.color_depth = "PNG", "RGB", "16"; im = as_image(a); p = os.path.join(OUT, "tmp.png"); im.save_render(p, scene=S); bpy.data.images.remove(im)
    r.file_format, r.color_mode, r.color_depth = f; v.view_transform = keep[0]; v.look, v.exposure, v.use_white_balance = keep[1:]
    im = bpy.data.images.load(p, check_existing=False); im.colorspace_settings.name = "Non-Color"; w, h = im.size; q = np.empty(w * h * 4, "f"); im.pixels.foreach_get(q); bpy.data.images.remove(im); os.remove(p); return q.reshape(h, w, 4)[..., :3]


n = 32; g = 2.0 ** (np.linspace(-10, 6.5, n)); g[0] = 0; b_, g_, r_ = np.meshgrid(g, g, g, indexing="ij"); lut = shown(np.stack((r_, g_, b_), -1).reshape(n, n * n, 3).astype("f")).reshape(n, n, n, 3); np.save(os.path.join(OUT, "lut.npy"), lut); say("LUT grey 0.18 ->", shown(np.full((4, 4, 3), .18, "f"))[0, 0].round(3).tolist())
lin = lambda v: np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
base = np.full((1, 4, 3), .2, "f")
for k in range(3): base[0, k + 1, k] += .15
look["wb"] = {}
for t in sorted({c["wb"] for c in bpy.data.objects if c.type == "CAMERA" and c.get("wb")}):
    for d in (0, -700): q = lin(shown(np.repeat(base, 4, 0), "Standard", "None", (t + d, 10))[0].astype("f8")); look["wb"][str(t + d)] = ((q[1:] - q[0]) / .15).T.round(5).tolist()
say("white balance", {k: np.round(v, 2).tolist() for k, v in look["wb"].items()})

# ------------------------------------------------------------------ cameras
cams = []
for o in bpy.data.objects:
    if o.type != "CAMERA" or "ctx" not in o or not o.name.startswith("CAM_"): continue
    m = o.matrix_world; cams.append(dict(name=o.name[4:], p=[round(v, 4) for v in m.translation], q=[round(v, 6) for v in m.to_quaternion()], lens=o.data.lens, shift=round(o.data.shift_y, 5), wall=o["wall"], ev=o["ev"], wb=o["wb"], about=o["about"], size=list(o["size"]), figures=o["figures"]))
look["cameras"] = cams; say("cameras", len(cams))

# ------------------------------------------------------------------ surroundings
pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "HIP"; pr.get_devices()
for q in pr.devices: q.use = q.type == "HIP"
S.render.engine = "CYCLES"; S.cycles.device = "GPU"; S.cycles.samples = SPP; S.cycles.use_denoising = True; S.render.use_persistent_data = False; S.render.resolution_percentage = 100; S.render.resolution_x, S.render.resolution_y = 512, 256
B, L = -3.45, 3.10; SPOTS = dict(outside=(4.6, -7.0, 3.2), shop=(6.27, 5.4, 1.75), loft=(4.9, 4.7, L + 1.7), venue=(5.9, 6.7, B + 1.75), stores=(5.6, 14.6, 1.7), backstage=(5.4, 15.2, B + 1.7), stair=(1.45, 3.9, 1.75), bar=(1.24, 10.6, B + 1.75), washroom=(.95, 1.45, B + 1.6), wc=(4.0, 1.35, B + 1.6), green=(8.0, 14.6, B + 1.6)); look["env"] = list(SPOTS)
look["rooms"] = {k: (SPOTS[k], a, b) for k, a, b in (("shop", (3.1, 0, 0), (9.6, 13, 3)), ("loft", (3.1, 0, L), (9.6, 8.7, 6.4)), ("venue", (3.1, 0, B), (9.6, 12.9, -.45)), ("stores", (4.65, 13.1, 0), (9.6, 16, 3)), ("backstage", (4.65, 13, B), (6.25, 16, -.45)), ("bar", (0, 8.45, B), (3.1, 12.9, -.45)), ("washroom", (0, 0, B), (1.5, 2.9, -.9)), ("wc", (3.1, 0, B), (5.15, 2.35, -.9)), ("green", (6.35, 13, B), (9.6, 16, -.5)))}      # the walls of each room: a reflection is looked up where the ray meets them, not as if everything stood in the middle
cd = bpy.data.cameras.new("ENV"); co = bpy.data.objects.new("ENV", cd); S.collection.objects.link(co); cd.type = "PANO"
for holder in (cd, getattr(cd, "cycles", None)):
    if holder is not None and hasattr(holder, "panorama_type"): holder.panorama_type = "EQUIRECTANGULAR"; break
co.rotation_euler = (math.radians(90), 0, 0); S.camera = co; col("13").hide_render = True; r = S.render.image_settings; r.file_format, r.color_mode, r.color_depth = "OPEN_EXR", "RGB", "32"
while len(S.compositor_effects): S.compositor_effects.remove(S.compositor_effects[0])      # reflections need the plain light, without the finish of the stills
for k, p in SPOTS.items():
    co.location = p
    for q in ("16", "17"): col(q).hide_render = k == "outside"
    for st, f in (("day", 1), ("night", 128)): S.frame_set(f); S.render.filepath = TMP; bpy.ops.render.render(write_still=True); a = read(TMP); np.save(os.path.join(OUT, f"env_{k}_{st}.npy"), a); say("env", k, st, a.mean((0, 1)).round(3).tolist())

if os.path.exists(TMP): os.remove(TMP)
json.dump(look, open(os.path.join(OUT, "look.json"), "w", encoding="utf8"), indent=0, ensure_ascii=False); say("DONE")
