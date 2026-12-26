"""Frames of any film scene with Cycles, resumable: start it again and it continues where it stopped.

    blender -b blender/side_a_walkthrough.blend -P scripts/render_frames.py -- OUTDIR W H SAMPLES [START END [STEP]]

OUTDIR/revision.txt holds the scene revision and settings; frames of another revision are never mixed in (they are reported, not deleted).
Frames without that file are not taken either: nobody knows where they come from.
DRY=1 only tells which frames are missing: nothing is written and the graphics card is not touched.
A film scene with a property "shutter" gets motion blur over that part of a picture.
CAMERA=name films with that camera instead of the shot markers. A camera with a property "spp" is rendered with that many samples.
"""
import bpy, glob, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from cycles_device import use_gpu
from film import dress, curves
a = sys.argv[sys.argv.index("--") + 1:]; out, W, H, spp = os.path.abspath(a[0]), int(a[1]), int(a[2]), int(a[3]); s = bpy.context.scene
f0, f1, st = [int(v) for v in a[4:6]] + [int(a[6]) if len(a) > 6 else 1] if len(a) > 5 else (s.frame_start, s.frame_end, 1)
if os.environ.get("CAMERA"):
    for m in list(s.timeline_markers): s.timeline_markers.remove(m)
    s.camera = bpy.data.objects[os.environ["CAMERA"]]
DRY = os.environ.get("DRY") == "1"; stamp = f"{s.get('revision')} film {s.get('film', '-')} {s.name} {W}x{H} {spp} spp" + (f" shutter {s['shutter']:g}" if s.get("shutter") else ""); tag = os.path.join(out, "revision.txt")
if os.path.exists(tag) and open(tag).read().strip() != stamp: raise SystemExit(f"FRAMES in {out} belong to: {open(tag).read().strip()}; this scene is: {stamp}. Use another folder.")
if not os.path.exists(tag) and glob.glob(os.path.join(glob.escape(out), "f_*.jpg")): raise SystemExit(f"FRAMES in {out} have no revision.txt. Use another folder.")
if not DRY: os.makedirs(out, exist_ok=True); open(tag, "w").write(stamp); s.render.engine = "CYCLES"; print("DEVICE", use_gpu(s))
s.cycles.samples, s.cycles.use_animated_seed, s.render.use_persistent_data = spp, True, True
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage, s.render.image_settings.file_format = W, H, 100, "JPEG"      # quality 98: a third of the disk space of PNG, no visible loss at film bit rates
s.render.image_settings.quality = 98
s.render.use_motion_blur = bool(s.get("shutter"))
if s.get("shutter"): s.render.motion_blur_shutter, s.render.motion_blur_position = s["shutter"], "CENTER"
s.render.use_overwrite, s.render.use_file_extension, s.render.filepath = True, True, os.path.join(out, "f_####")


def whole(f):
    """True when the picture of frame f is there and complete (a JPEG ends with FF D9)."""
    p = os.path.join(out, f"f_{f:04d}.jpg")
    if not os.path.exists(p) or os.path.getsize(p) < 5000: return False
    with open(p, "rb") as h: h.seek(-2, 2); return h.read() == b"\xff\xd9"


# A fade that is evaluated on every frame makes Cycles send every material and lamp again, 1.3 s a frame. So the film is rendered in runs: inside a run the
# camera and what stands around it stay the same, and the fade of the lamps is only connected while it moves.
# Two lamps are reserved for one thing each: Backdrop_Fill for the studio wall, Roof_Edge_Moon for the edge of the roof. While both are on, Cycles samples the
# sun badly (clouds on the wall, specks on the roof). So the first is out before the second comes on, half way through the fade.
for n in ("Backdrop_Fill_1", "Backdrop_Fill_2", "Roof_Edge_Moon"):
    for fc in curves([bpy.data.objects[n].data.animation_data.action]):
        if fc.data_path != "energy": continue
        for f in [(p.co.x + q.co.x) / 2 for p, q in zip(fc.keyframe_points, fc.keyframe_points[1:]) if abs(p.co.y - q.co.y) > 1e-6]: fc.keyframe_points.insert(f, 0)
        for p in fc.keyframe_points: p.interpolation = "LINEAR"
        fc.update()
night = bpy.data.node_groups["SIDE_A_Night"]; act, slot = night.animation_data.action, night.animation_data.action_slot; fade = next(iter(curves([act]))); lamp = night.nodes["NIGHT"].outputs[0]
marks = sorted((m.frame, m.camera) for m in s.timeline_markers if m.camera) if any(m.camera for m in s.timeline_markers) else []


def look(f):
    """Camera of frame f and its settings, straight from the curves."""
    c = next((c for t, c in reversed(marks) if t <= f), s.camera); q = {k: c.get(k, 0) for k in ("ev", "wb", "wall", "ctx", "figures")}
    if c.animation_data and c.animation_data.action:
        for fc in curves([c.animation_data.action]):
            k = fc.data_path[2:-2]
            if k in q: q[k] = fc.evaluate(f)
    return c, q


def state(f):
    c, q = look(f); v = fade.evaluate(f); still = abs(v - fade.evaluate(f - 1)) < 1e-6 and abs(v - fade.evaluate(f + 1)) < 1e-6
    return c.name, q["wall"], q["ctx"], q["figures"], round(v, 5) if still else "fade"


def before(sc, dg=None):
    if s.frame_subframe == 0: dress(s, look(s.frame_current)[1])                                    # not at the points in between that motion blur asks for: what stands around the camera must not change within a picture


def after(*_):
    global n
    n += 1; print("FRAME", s.frame_current, round((time.time() - t0) / n, 2), "s avg", flush=True)


todo, t0, n, runs = [f for f in range(f0, f1 + 1, st) if not whole(f)], time.time(), 0, []
for f in todo:
    k = state(f)
    if runs and runs[-1][0] == k and runs[-1][2] == f - st: runs[-1][2] = f
    else: runs.append([k, f, f])
if DRY: print("DRY", stamp, "|", len(todo), "of", len(range(f0, f1 + 1, st)), "frames missing, in", len(runs), "runs:", " ".join(f"{a_}-{b_}" for _k, a_, b_ in runs)); raise SystemExit(0)
bpy.app.handlers.frame_change_post.append(before); bpy.app.handlers.render_write.append(after)
for k, a_, b_ in runs:
    if k[-1] == "fade": night.animation_data.action, night.animation_data.action_slot = act, slot
    else: night.animation_data.action = None; lamp.default_value = k[-1]
    c, q = look(a_); s.camera = c; s.cycles.samples = c.get("spp", spp); s.frame_set(a_); dress(s, q); s.frame_start, s.frame_end, s.frame_step = a_, b_, st; bpy.ops.render.render(animation=True)
left = [f for f in range(f0, f1 + 1, st) if not whole(f)]
print("FRAMES DONE" if not left else f"FAIL {len(left)} frames missing", f0, f1, "rendered", n, "in", len(runs), "runs")
if left: raise SystemExit(1)
