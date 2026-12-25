"""Door demonstration: six ways through the building, each leaf on its own hinge or rail, closed to open, by the motion that walk_test.py sweeps against the house.

    blender -b blender/side_a.blend -P scripts/make_doors.py           -> blender/side_a_doors.blend  (6 shots of 40 frames, played forwards and back; every record stands still)
"""
import bpy, os, sys, json
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import plan as P
from scene_geo import Geo, pose
from film import retime, linear, finish
B, L, N = P.B, P.L, 40; IN, VEN = dict(ev=-.05, wb=5750, wall=1, ctx=1), dict(ev=.8, wb=4900, wall=1, ctx=1)
SHOTS = [  # doors, camera, look-at, lens, look; the lift car stands at the shop floor, so its door opens there and never in SIDE B
    (("Street entrance",), (-.35, -4.3, 1.60), (2.0, 0, 1.30), 28, dict(ev=0, wb=6500, wall=1)), (("Loft stair gate",), (1.35, .75, 1.62), (2.25, 4.3, 1.25), 22, IN),
    (("Listening room",), (6.10, 1.05, L + 1.55), (3.0, .75, L + 1.15), 26, dict(IN, ev=-.35)), (("Sound lobby",), (7.55, 4.55, B + 1.58), (5.40, 3.35, B + 1.15), 24, VEN),
    (("Lift, SIDE A",), (3.92, 15.32, 1.58), (1.0, 15.28, 1.15), 22, IN), (("Court door",), (3.72, 13.35, B + 1.58), (3.85, 17.4, B + 1.20), 22, VEN)]
s = bpy.context.scene; s.frame_set(1); G = Geo(); T_, NN = G.tree(); col = bpy.data.collections.new("18_Door_Demo"); s.collection.children.link(col); ease = lambda k: k * k * (3 - 2 * k)
for m in list(s.timeline_markers): s.timeline_markers.remove(m)
for i, (names, p, t, lens, lk) in enumerate(SHOTS):
    f0 = 1 + i * N; cd = bpy.data.cameras.new("DOOR_" + names[0].replace(", ", "_").replace(" ", "_")); cd.lens, cd.clip_start, cd.clip_end = lens, .03, 300; c = bpy.data.objects.new(cd.name, cd); col.objects.link(c)
    c.location = p; c.rotation_euler = (Vector(t) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); s.timeline_markers.new(names[0], frame=f0).camera = c
    for k in ("ev", "wb", "wall", "ctx", "figures"): c[k] = lk.get(k, 0)
    q = T_.find_nearest(Vector(p), 2); print("DOOR SHOT", names[0], "nearest", q[0] and round(q[3], 2), q[0] and NN[q[2]])
    if i == 0: s.camera = c
    ob = [o for d in G.doors for o, _, _ in G.doors[d] if d.startswith(names)]; assert ob, names
    for o in ob:
        o.animation_data_clear()
        for f in range(N): M = pose(o, ease(f / (N - 1))); o.location, o.rotation_euler = M.translation, M.to_euler(); o.keyframe_insert("location", frame=f0 + f); o.keyframe_insert("rotation_euler", frame=f0 + f)
        M = pose(o, o["rest"]); o.location, o.rotation_euler = M.translation, M.to_euler()
        for f in {max(0, f0 - 1), f0 + N}: o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        linear([o])
for o in s.objects:                                                    # the film runs backwards when a door closes: records stand still
    if "spin_turns" in o or o.name == "Window_Record": o.animation_data_clear()
END = N * len(SHOTS); retime(END, END + 30, END + 60); s["shots"] = json.dumps([[q[0][0], 1 + i * N, (i + 1) * N] for i, q in enumerate(SHOTS)]); finish(s, "doors", END)
