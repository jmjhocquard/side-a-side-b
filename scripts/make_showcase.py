"""Builds the 60 s showcase from the main scene: 14 shots, cut on the beats of the recording.

    blender -b blender/side_a.blend -P scripts/make_showcase.py            -> blender/side_a_showcase.blend

Every shot is a camera that tracks an empty, both with ordinary keyframes, bound to a timeline marker. The day-to-night fade of the main scene
is retimed so that the lights come on when the band enters. Turntables keep running at 33 1/3 rpm.
"""
import bpy, os, sys, math, json
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import plan as P
from scene_geo import Geo
from film import retime, finish, dress_keys, curves
FPS, B, L = 24, P.B, P.L; FR = lambda t: 1 + round(t * FPS)
DUSK, BAND, END = 12.75, 16.45, 60.5            # the intro dies away, the band enters, last phrase ends
s = bpy.context.scene; HC, SHOP = (4.4, 8.4, .1), (5.6, 6.6, 1.35)


def orbit(c, d, az, el): a, e = math.radians(az), math.radians(el); return (c[0] + d * math.sin(a) * math.cos(e), c[1] - d * math.cos(a) * math.cos(e), c[2] + d * math.sin(e))


OUT, DAY, DARK, VEN, LOFT = dict(ev=0, wb=6500), dict(ev=-.05, wb=5750, wall=1, ctx=1), dict(ev=.25, wb=5050, wall=1, ctx=1), dict(ev=.8, wb=4900, wall=1, ctx=1), dict(ev=-.1, wb=5050, wall=1, ctx=1)
# name, start (s, on a beat), lens, f-stop, look of the camera, [(camera, target), ...] spread evenly over the shot
SHOTS = [
    ("01_window_record", 0.00, 50, 5.6, OUT, [((6.55, -5.0, 1.42), (4.72, 0, 1.48)), ((5.75, -4.2, 1.55), (4.66, 0, 1.45))]),
    ("02_entrance", 4.09, 35, 8, dict(OUT, wall=1), [((-1.7, -6.4, 1.35), (2.3, 0, 1.90)), ((-.25, -5.2, 1.55), (2.3, 0, 1.72))]),
    ("03_sleeves", 8.41, 40, 5.6, DAY, [((6.32, 3.55, 1.52), (5.42, 4.55, .98)), ((6.32, 4.75, 1.50), (5.42, 5.75, .98))]),
    ("04_dusk", 12.39, 71, None, OUT, [(orbit(HC, 60.5 - .4 * i, 48 + 2.2 * i, 12.6 - .35 * i), HC) for i in range(7)]),
    ("05_stairhead", 20.38, 22, None, DARK, [((.74, 2.95, 1.60), (.74, 6.3, .45)), ((.72, 4.70, 1.34), (.90, 7.6, -.45))]),
    ("06_arrival", 24.16, 21, None, VEN, [((5.95, 3.55, B + 1.60), (7.3, 9.6, B + 1.10)), ((6.30, 4.80, B + 1.52), (7.1, 11.8, B + 1.20))]),
    ("07_back_bar", 27.95, 30, 5.6, dict(VEN, spp=192), [((3.62, 9.25, B + 1.50), (1.6, 9.75, B + 1.28)), ((3.62, 10.75, B + 1.45), (1.5, 10.9, B + 1.28))]),
    ("08_selector", 31.65, 45, 4, VEN, [((8.75, 2.95, B + 1.66), (7.25, 1.55, B + 1.12)), ((8.20, 2.85, B + 1.56), (7.10, 1.55, B + 1.10))]),
    ("09_stage", 35.42, 26, None, VEN, [((5.85, 6.10, B + 1.52), (7.0, 12.0, B + 1.15)), ((6.15, 7.70, B + 1.44), (7.2, 12.4, B + 1.22))]),
    ("10_seats", 39.16, 25, None, VEN, [((5.55, 8.75, B + 1.50), (3.5, 5.2, B + .82)), ((5.45, 7.70, B + 1.46), (3.4, 4.9, B + .80))]),
    ("11_step_chest", 42.89, 28, None, DARK, [((4.10, 4.10, 1.15), (2.95, 5.55, .75)), ((3.95, 4.55, 1.78), (2.50, 6.60, 2.15))]),
    ("12_loft", 46.63, 26, None, LOFT, [((8.90, 4.95, L + 1.56), (3.6, 2.6, L + 1.0)), ((7.85, 4.90, L + 1.50), (3.4, 2.7, L + .95))]),
    ("13_shop_floor", 50.57, 60, None, OUT, [(orbit(SHOP, 24.5, 78 + 4 * i, 11 + .5 * i), SHOP) for i in range(4)]),
    ("14_night", 54.35, 71, None, OUT, [(orbit(HC, 58.5 + .6 * i, 60 - 1.3 * i, 11.4 + .3 * i), HC) for i in range(6)])]
s.frame_set(1); G = Geo(); T_, N = G.tree(); retime(FR(END), FR(DUSK), FR(BAND)); col = bpy.data.collections.new("18_Showcase"); s.collection.children.link(col); bad = []
cut = [FR(q[1]) for q in SHOTS] + [FR(END) + 1]
for m in list(s.timeline_markers): s.timeline_markers.remove(m)
for i, (name, t, lens, fstop, lk, path) in enumerate(SHOTS):
    f0, f1 = cut[i], cut[i + 1] - 1; tg = bpy.data.objects.new("TARGET_" + name, None); tg.empty_display_size = .15
    cd = bpy.data.cameras.new("SHOT_" + name); cd.lens, cd.clip_start, cd.clip_end = lens, .04, 400; cam = bpy.data.objects.new("SHOT_" + name, cd)
    for o in (tg, cam): col.objects.link(o)
    c = cam.constraints.new("TRACK_TO"); c.target, c.track_axis, c.up_axis = tg, "TRACK_NEGATIVE_Z", "UP_Y"
    if fstop: cd.dof.use_dof, cd.dof.aperture_fstop, cd.dof.focus_object = True, fstop, tg
    for k, (a, b) in enumerate(path):
        f = f0 + (f1 - f0) * k / (len(path) - 1)
        for o, p in ((cam, a), (tg, b)): o.location = p; o.keyframe_insert("location", frame=f)
        if lk.get("wall"):                                                                             # no camera closer than 30 cm to anything, nothing solid between it and the next position
            q = T_.find_nearest(Vector(a), 2)
            if q[0] is not None and q[3] < .30: bad.append(f"{name}: {q[3]:.2f} m from {N[q[2]]} at key {k}")
            if k: d = Vector(a) - Vector(path[k - 1][0]); h = T_.ray_cast(Vector(path[k - 1][0]), d.normalized(), d.length); h[0] and bad.append(f"{name}: passes through {N[h[2]]}")
    for fc in [q for o in (tg, cam) for q in curves([o.animation_data.action])]:
        for k in fc.keyframe_points: k.interpolation = "LINEAR" if len(fc.keyframe_points) == 2 else "BEZIER"
    for k in ("ev", "wb", "wall", "ctx", "figures"): cam[k] = lk.get(k, 0)
    if "spp" in lk: cam["spp"] = lk["spp"]            # more samples for a shot that needs them: the row of glasses
    s.timeline_markers.new(name, frame=f0).camera = cam
    if i == 0: s.camera = cam
s["shots"] = json.dumps([(q[0], cut[i], cut[i + 1] - 1) for i, q in enumerate(SHOTS)]); print("SHOWCASE", "PASS" if not bad else bad)
finish(s, "showcase", FR(END), "showcase_mix.wav", "Balada a la Esllingtraytonhorn")
if bad: sys.stdout.flush(); os._exit(1)
