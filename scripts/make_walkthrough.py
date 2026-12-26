"""One unbroken walk through every level: street, shop, listening loft, SIDE B, the court stair and out by the rear lane; at the end the whole house in section at night.

    blender -b blender/side_a.blend -P scripts/make_walkthrough.py         -> blender/side_a_walkthrough.blend, docs/v3/walkthrough_path.json

The camera is a person's eye, 1.58 m above whatever floor is really there: the path is cast onto the model, so steps are climbed one by one and only then softened.
Doors move by their stored motion. Night falls while the visitor is in the cellar. Every frame is checked for distance to the nearest surface, for walls crossed and for turning speed.
"""
import bpy, os, sys, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from scene_geo import Geo, pose, MID
import cloth, plan as P
from film import ROOT, retime, linear, finish, dress_keys
EYE, FPS, STEP = 1.58, 24, .03; L, B_ = P.L, P.B
up = lambda name, v, look: [(x, y, None, w, q) for (x, y), w, q in zip(MID[name], v, look)]                        # the turning points of a stair
# x, y, eye height (None: on foot), speed m/s, look-at point, caption from here on
WAY = [
    (-5.2, -15.0, 2.30, .3, (3.6, 0, 2.3), "SIDE A / SIDE B"), (-2.6, -10.2, 2.0, 2.6, (3.6, 0, 1.9)), (.6, -5.2, 1.70, 1.7, (3.0, 0, 1.65)), (1.72, -2.6, 1.60, 1.0, (2.0, 1.5, 1.55), "Street entrance"),
    (1.80, -1.4, None, .85, (2.1, 4.2, 1.5)), (1.80, .30, None, .85, (2.3, 5.4, 1.35)), (1.86, 1.15, None, .65, (3.4, 4.6, 1.15), "SIDE A, record shop"), (2.75, 2.10, None, .75, (4.9, 4.4, 1.05)),
    (3.90, 2.62, None, .80, (6.3, 2.0, 1.05)), (5.30, 2.60, None, .75, (7.9, .5, 1.05)), (6.70, 2.50, None, .50, (8.0, .3, 1.05)), (7.60, 2.50, None, .36, (9.9, 1.3, 1.25)), (8.35, 2.68, None, .45, (9.6, 4.6, 1.45)),
    (8.72, 3.60, None, .75, (9.55, 5.9, 1.45)), (8.75, 5.60, None, .85, (8.0, 8.8, 1.20)), (8.70, 7.60, None, .85, (7.1, 11.0, 1.15)), (7.80, 8.62, None, .70, (6.6, 11.4, 1.15)), (6.30, 8.70, None, .65, (5.4, 12.2, 1.20)),
    (5.00, 9.00, None, .75, (1.6, 10.8, 1.25)), (3.95, 9.38, None, .75, (.3, 10.6, 1.35)), (3.00, 9.34, None, .60, (.2, 10.7, 1.40)), (2.36, 9.14, None, .30, (.2, 11.0, 1.35)), (1.80, 9.02, None, .165, (.0, 9.3, 1.50)), (1.95, 8.80, None, .14, (.4, 6.8, 1.70)), (2.45, 8.92, None, .26, (3.0, 6.4, 1.60)), (3.00, 9.34, None, .45, (3.5, 6.4, 1.35)),
    (3.80, 8.90, None, .70, (3.6, 5.6, 1.10)), (3.85, 7.40, None, .85, (2.9, 5.2, 1.05)), (3.85, 5.60, None, .70, (2.7, 4.6, .95)), (3.80, 4.00, None, .70, (2.2, 3.2, 1.25)), (3.55, 2.50, None, .65, (1.7, 3.3, 1.45)), (2.85, 1.98, None, .50, (1.9, 4.6, 1.55)), (2.36, 2.12, None, .45, (2.2, 5.4, 1.85), "Stair to the loft"),
    (2.24, 3.10, None, .60, (2.24, 6.4, 2.10)), *up("Loft", (.62, .55, .34, .34, .55, .62), [(2.24, 7.4, 2.4), (1.5, 8.6, 2.9), (.1, 7.6, 3.2), (.2, 5.6, 3.6), (.7, 4.0, 4.3), (.5, 2.2, 4.5)]),
    (.72, 3.60, None, .60, (.3, 1.7, L + 1.35), "Listening loft"), (1.10, 2.50, None, .60, (.2, 1.2, L + 1.30)), (1.70, 1.20, None, .55, (2.4, .5, L + 1.35)), (2.40, .66, None, .65, (5.4, 2.0, L + 1.15)), (3.60, .64, None, .70, (6.4, 3.0, L + .95)),
    (4.70, .90, None, .60, (3.6, 3.0, L + .90)), (5.60, .80, None, .60, (4.4, 3.2, L + .95)), (7.05, .95, None, .75, (8.6, 3.0, L + .60)), (7.40, 2.40, None, .75, (8.3, 4.2, L + .70)), (7.38, 4.25, None, .55, (7.2, 7.2, L + .70)), (7.20, 4.88, None, .40, (6.0, 7.0, L + .55)), (6.10, 4.90, None, .42, (5.3, 8.8, 1.7)),
    (5.05, 4.90, None, .40, (4.0, 8.4, 2.1)), (4.40, 4.40, None, .40, (2.6, 4.6, L + 1.1)), (4.32, 3.60, None, .50, (3.2, 2.4, L + 1.0)), (4.32, 2.20, None, .70, (3.3, 1.3, L + 1.15)), (4.10, .95, None, .42, (2.0, .9, L + 1.30)), (2.60, .66, None, .45, (.3, 1.9, L + 1.2)), (1.50, 1.20, None, .36, (.4, 4.4, L + .9)), (.80, 2.90, None, .50, (.7, 6.8, 3.2)),
    *up("Loft", (.55, .55, .34, .34, .55, .62), [(1.9, 1.6, 1.4), (2.24, 3.4, 1.3), (2.7, 5.4, 1.6), (3.0, 7.6, 2.1), (1.7, 8.8, 2.4), (.7, 7.8, 2.6)])[::-1],
    (2.18, 3.10, None, .45, (1.5, .9, 1.40)), (1.75, 2.35, None, .30, (.1, 1.5, 1.35), "Stair to SIDE B"), (1.10, 2.45, None, .28, (.1, 4.2, 1.05)), (.72, 3.55, None, .58, (.75, 6.6, -.35)),
    *up("SIDE B", (.62, .55, .34, .34, .50, .40), [(.7, 7.8, -.7), (1.5, 9.0, -.9), (3.0, 7.8, -1.3), (2.6, 5.2, -1.9), (2.4, 2.6, -2.1), (3.6, 2.4, -2.1)]),
    (2.36, 3.80, None, .38, (4.8, 3.0, B_ + 1.40)), (3.30, 3.50, None, .75, (6.6, 3.4, B_ + 1.30)), (5.00, 3.45, None, .75, (7.6, 3.6, B_ + 1.15)), (6.05, 3.55, None, .50, (7.5, .9, B_ + 1.15), "SIDE B, listening bar"), (6.40, 3.72, None, .23, (9.5, 2.4, B_ + 1.20)), (6.45, 4.15, None, .26, (9.4, 6.8, B_ + 1.10)),
    (5.95, 4.95, None, .45, (6.9, 11.6, B_ + 1.15)), (5.66, 6.00, None, .55, (3.4, 7.0, B_ + .85)), (5.60, 7.60, None, .60, (3.8, 9.0, B_ + 1.05)), (4.70, 8.85, None, .60, (1.5, 9.9, B_ + 1.25)), (3.98, 9.75, None, .42, (1.0, 10.7, B_ + 1.30)),
    (3.92, 10.70, None, .45, (3.2, 13.4, B_ + 1.25)), (3.94, 11.50, None, .45, (5.6, 13.4, B_ + 1.15)), (3.94, 12.30, None, .50, (4.0, 15.6, B_ + 1.35), "Court"), (3.80, 13.60, None, .85, (3.4, 16.4, B_ + 1.35)), (3.74, 15.20, None, .85, (4.2, 18.2, B_ + 1.40)), (3.84, 16.55, None, .60, (6.4, 17.3, -1.35)),
    *up("Court", (.62, .55, .32, .30, .45, .62), [(7.8, 17.0, -.8), (9.6, 17.1, -.3), (9.0, 19.2, .0), (6.6, 20.2, .6), (3.6, 17.0, 1.45), (3.6, 16.3, 1.45)]),
    (3.70, 18.05, None, .75, (3.85, 16.0, 1.45), "Whole house"), (2.70, 18.20, None, 1.0, (3.9, 15.8, 1.45)), (.9, 19.4, 1.75, 1.6, (3.6, 16.0, 1.5)), (-.4, 22.4, 2.4, 2.2, (2.9, 16.0, 1.45)), (3.4, 26.6, 3.6, 4.0, (4.4, 14.0, 1.0)), (14.0, 29.0, 6.0, 7.0, (4.6, 11.0, .8)), (30.0, 22.5, 8.6, 9.0, (4.5, 9.0, .5)), (41.0, 8.0, 9.5, 8.5, (4.4, 8.6, .2)), (43.5, -6.0, 9.8, 4.5, (4.4, 8.4, .1)), (43.2, -9.5, 9.8, .5, (4.4, 8.4, .1))]
at_ = lambda cap: next(i for i, w in enumerate(WAY) if len(w) > 5 and w[5] == cap)
I_IN, I_B, I_BAR, I_OUT = 5, at_("Stair to SIDE B"), at_("SIDE B, listening bar") + 7, at_("Whole house"); bpy.context.scene.frame_set(1); G = Geo(); B, N = G.tree()
gauss = lambda V, sg: [sum((V[max(0, min(len(V) - 1, i + k))] * w for k, w in W), V[0] * 0) for W in [[(k, math.exp(-.5 * (k / sg) ** 2)) for k in range(-math.ceil(3 * sg), math.ceil(3 * sg) + 1)]] for W in [[(k, w / sum(q for _, q in W)) for k, w in W]] for i in range(len(V))]
# 1. plan line, rounded at the corners; every sample knows its place between two waypoints
Q, U = [], []
for i, (a, b) in enumerate(zip(WAY, WAY[1:])):
    A, C = Vector((a[0], a[1], a[2] or 0)), Vector((b[0], b[1], b[2] or 0)); n = max(1, round((C - A).length / STEP))
    for k in range(n): Q.append(A.lerp(C, k / n)); U.append(i + k / n)
Q.append(Vector((*WAY[-1][:2], WAY[-1][2]))); U.append(len(WAY) - 1.0)
flat = gauss([Vector((p.x, p.y, 0)) for p in Q], .15 / STEP); far = gauss([Vector((p.x, p.y, 0)) for p in Q], 1.6 / STEP); on = [WAY[int(u)][2] is None and WAY[min(len(WAY) - 1, math.ceil(u))][2] is None for u in U]
free = gauss([1.0 - q for q in on], .5 / STEP); XY = [a.lerp(b, max(0, f - .55) / .45) for a, b, f in zip(flat, far, free)]
# 2. eye height: real floor + eye on foot; a foot spans the joints of boards, tiles and gratings
z, E, first = 0.0, [], on.index(True); last = len(on) - 1 - on[::-1].index(True)
for i, p in enumerate(XY):
    if first <= i <= last:
        q = [h[0].z for o in ((0, 0), (.02, .03), (-.02, .03), (.02, -.03), (-.02, -.03), (.05, 0), (0, .05)) if (h := B.ray_cast(Vector((p.x + o[0], p.y + o[1], z + .5)), Vector((0, 0, -1)), 1.2))[0]]
        if not q: raise SystemExit(f"no floor at {p.x:.2f}, {p.y:.2f}")
        z = max(q); E.append(z + EYE)
    else: E.append(None)
for i in range(len(E)):
    if E[i] is None: u = U[i]; a, b = WAY[int(u)][2], WAY[min(len(WAY) - 1, math.ceil(u))][2]; a = a if a is not None else E[last]; b = b if b is not None else EYE; E[i] = a + (b - a) * (u - int(u))
near_, wide_ = gauss([Vector((e, 0, 0)) for e in E], .17 / STEP), gauss([Vector((e, 0, 0)) for e in E], 1.6 / STEP); PATH = [Vector((p.x, p.y, a.x + (b.x - a.x) * max(0, f - .55) / .45)) for p, a, b, f in zip(XY, near_, wide_, free)]
# 3. time
v = gauss([Vector((WAY[int(u)][3] + (WAY[min(len(WAY) - 1, math.ceil(u))][3] - WAY[int(u)][3]) * (u - int(u)), 0, 0)) for u in U], .30 / STEP); PACE = 1.36; T = [0.0]
for i in range(1, len(PATH)): T.append(T[-1] + (PATH[i] - PATH[i - 1]).length / (v[i].x * (PACE if on[i] else 1)))
END = math.ceil((T[-1] + 2.5) * FPS); at, i = [], 0
for f in range(END):
    t = f / FPS
    while i < len(T) - 2 and T[i + 1] < t: i += 1
    k = min(1, max(0, (t - T[i]) / max(1e-6, T[i + 1] - T[i]))); at.append((PATH[i].lerp(PATH[i + 1], k), U[i] + (U[i + 1] - U[i]) * k))
pos = gauss([a[0] for a in at], 4)
# 4. gaze: towards the next point of interest, smoothed as a direction
def gaze(f):
    p, u = pos[f], at[f][1]; k = u - int(u); k = k * k * (3 - 2 * k); a, b = Vector(WAY[int(u)][4]), Vector(WAY[min(len(WAY) - 1, int(u) + 1)][4]); return (a - p).normalized().lerp((b - p).normalized(), k).normalized()
look = [q.normalized() for q in gauss([gaze(f) for f in range(END)], 17)]
when = lambda u: next(f for f in range(END) if at[f][1] >= u) + 1
# 5. camera, doors, cloth, light
s = bpy.context.scene; col = bpy.data.collections.new("18_Walkthrough"); s.collection.children.link(col)
cd = bpy.data.cameras.new("CAM_Walkthrough"); cd.clip_start, cd.clip_end = .03, 400; cam = bpy.data.objects.new("CAM_Walkthrough", cd); col.objects.link(cam); cam.rotation_mode = "QUATERNION"; prev = None
for f in range(END):
    q = look[f].to_track_quat("-Z", "Y")
    if prev and prev.dot(q) < 0: q.negate()
    prev = q; cam.location, cam.rotation_quaternion = pos[f], q; cam.keyframe_insert("location", frame=f + 1); cam.keyframe_insert("rotation_quaternion", frame=f + 1)
for f, l in ((1, 28), (when(3), 24), (when(I_IN), 20), (when(I_OUT + 2), 20), (when(I_OUT + 5), 34), (when(I_OUT + 8), 50), (END, 55)): cd.lens = l; cd.keyframe_insert("lens", frame=f)
ease = lambda k: k * k * (3 - 2 * k); MOVE = {}
for name, xy, reach, n in (("Street entrance", (1.8, .04), 2.9, 36), ("SIDE B second exit", (3.8, 13.0), 2.4, 34), ("Court door", (3.8, 16.2), 2.5, 34)):          # closed until the visitor comes near
    f0 = next(f for f in range(END) if (pos[f].xy - Vector(xy)).length < reach and (name == "Street entrance" or pos[f].z < -1)) + 1
    for label in [k for k in G.doors if k.startswith(name)]:
        for o, _, _ in G.doors[label]:
            MOVE[o.name] = lambda f, f0=f0, n=n, r=o["rest"]: ease(max(0, min(1, (f - f0) / n))) * r
            o.animation_data_clear()
            for f in range(f0 - 1, f0 + n + 2): M = pose(o, MOVE[o.name](f)); o.location, o.rotation_euler = M.translation, M.to_euler(); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
F0 = next(f for f in range(END) if (pos[f].xy - Vector((1.8, .04))).length < 2.9) + 1
nor = bpy.data.objects["Noren"]; kb = nor.shape_key_add(name="Parted", from_mix=False)                                                              # the two middle cloths are pushed aside, each towards its outer edge
for a, k in zip(nor.data.shape_keys.key_blocks["Basis"].data, kb.data):
    p = cloth.panel(a.co.x); d = max(0, min(1, (cloth.NZ - .06 - a.co.z) / .60)); d = d * d * (3 - 2 * d); edge = cloth.X0[p] + (0 if p == 1 else cloth.NW)
    k.co = a.co + (Vector(((edge - a.co.x) * .76 * d, .034 * math.sin(a.co.x * 62) * d, .02 * d)) if p in (1, 2) else Vector((0, 0, 0)))
cloth.follow(nor, kb, nor.data.shape_keys.key_blocks["Basis"].data)
yy = lambda y: next(f for f in range(END) if pos[f].y > y and pos[f].x > 0) + 1; part = ((yy(-1.75), 0), (yy(-1.02), 1), (yy(-.12), 1), (yy(.75), 0))
for f, w in part: kb.value = w; kb.keyframe_insert("value", frame=f)
kb_at = lambda f: next((w0 + (w1 - w0) * (f - f0) / (f1 - f0) for (f0, w0), (f1, w1) in zip(part, part[1:]) if f0 <= f <= f1), 0)
retime(END, when(I_B + 6), when(I_BAR)); linear([cam]); s.camera = cam; s["shutter"] = .5                                 # half a picture of motion blur: turns of up to 53 degrees a second jump without it
# the studio backdrop is open above; from the bottom of the court one looks up to its edge. A dome closes it for the camera, light and reflections do not notice it
bd = bpy.data.objects["Studio_Sweep"]; rim = max(bd.data.vertices, key=lambda a: a.co.z).co; R_ = math.hypot(rim.x - 4.6, rim.y - 8.0); nU, nV = 128, 24; me = bpy.data.meshes.new("Backdrop_Dome")
me.from_pydata([(4.6 + R_ * math.cos(j * math.pi / 2 / nV) * math.cos(i * math.tau / nU), 8.0 + R_ * math.cos(j * math.pi / 2 / nV) * math.sin(i * math.tau / nU), rim.z + R_ * math.sin(j * math.pi / 2 / nV)) for j in range(nV) for i in range(nU)] + [(4.6, 8.0, rim.z + R_)], [],
               [(j * nU + (i + 1) % nU, j * nU + i, (j + 1) * nU + i, (j + 1) * nU + (i + 1) % nU) for j in range(nV - 1) for i in range(nU)] + [((nV - 1) * nU + (i + 1) % nU, (nV - 1) * nU + i, nV * nU) for i in range(nU)])
me.materials.append(bd.data.materials[0]); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); dome = bpy.data.objects.new("Backdrop_Dome", me); col.objects.link(dome); bpy.data.collections["Backdrop_Only"].objects.link(dome)
dome.visible_diffuse = dome.visible_glossy = dome.visible_transmission = dome.visible_volume_scatter = dome.visible_shadow = False
# the exit sign over the foot of the stair faces the bar; who comes down sees its bare back. For the film it says where the way goes on: to the left
fm = bpy.data.materials.new("Stair_Sign_Letters"); fm.use_nodes = True; nt = fm.node_tree; nt.nodes.clear(); em, mo = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeOutputMaterial"); em.inputs["Color"].default_value, em.inputs["Strength"].default_value = (1, .80, .52, 1), .9; nt.links.new(em.outputs[0], mo.inputs[0])
vf = bpy.data.fonts.load(os.path.join(ROOT, "assets", "fonts", "zenkakugothicnew", "ZenKakuGothicNew-Bold.ttf")); vf.pack()
for n, body, size, dx, dz in (("Name", "←  SIDE B", .078, 0, .016), ("Line", "地下のバー  LISTENING BAR", .026, 0, -.046)):
    c = bpy.data.curves.new("Stair_Sign_" + n, "FONT"); c.body, c.size, c.font, c.align_x, c.align_y, c.extrude = body, size, vf, "CENTER", "CENTER", .0006; c.materials.append(fm); o = bpy.data.objects.new("Stair_Sign_" + n, c); col.objects.link(o)
    o.location, o.rotation_euler = (2.24 + dx, 4.30 + .0275, B_ + 2.30 + dz), (math.pi / 2, 0, math.pi)
# exposure and white balance follow the eye; party wall and the houses opposite stand while one is inside
LOFT_A, LOFT_Z = when(at_("Listening loft") - 2), when(I_B - 5); inside = yy(.02); outside = when(I_OUT + 1)
dress_keys(cam, ev=[(1, 0), (inside - 14, 0), (inside + 20, -.05), (LOFT_A, -.05), (LOFT_A + 40, -.35), (LOFT_Z, -.35), (LOFT_Z + 40, -.05), (when(I_B + 3), 0), (when(I_B + 5), 1.1), (when(I_B + 7), 1.5), (when(I_B + 8) - 40, 1.4), (when(at_("SIDE B, listening bar") - 3), .8), (when(at_("Court") + 1), .8), (when(at_("Court") + 3), .55), (when(I_OUT), .35), (when(I_OUT + 4), .1)],
           wb=[(1, 6500), (inside - 14, 6500), (inside + 30, 5750), (when(I_B + 4), 5600), (when(at_("SIDE B, listening bar") - 3), 4900), (when(at_("Court") + 1), 4900), (when(at_("Court") + 4), 5500), (when(I_OUT + 4), 6500)],
           wall=[(1, 0), (yy(-3.4), 1), (outside, 0)], ctx=[(1, 0), (inside, 1), (when(at_("Court") + 3), 0)])
for m in list(s.timeline_markers): s.timeline_markers.remove(m)
CAP = [(when(i) if i else 1, w[5]) for i, w in enumerate(WAY) if len(w) > 5]
for f, t in CAP: s.timeline_markers.new(t, frame=f)
# 6. checks
near, turn = [], []
for f in range(0, END, 2):
    if pos[f].x < P.W + .3 and pos[f].y < 19: c = B.find_nearest(pos[f], 3); near.append((c[3] if c[0] else 9, N[c[2]] if c[0] else "", f + 1))
    turn.append((math.degrees(look[f].angle(look[min(END - 1, f + 2)])) * FPS / 2, f + 1))
leaf = (9, 0, "")
for label, ls in G.doors.items():
    for o, lv, lf in ls:
        if o.name in MOVE:
            for f in range(0, END, 3):
                w = pose(o, o["rest"]).translation
                if abs(pos[f].z - w.z) < 2.4 and (pos[f].xy - w.xy).length < 2.6: q = BVHTree.FromPolygons(G.leaf(o, lv, MOVE[o.name](f + 1)), lf).find_nearest(pos[f], 3); leaf = min(leaf, (q[3], f + 1, label)) if q[0] else leaf
basis = nor.data.shape_keys.key_blocks["Basis"].data; cv = lambda w: BVHTree.FromPolygons([a.co.lerp(k.co, w) for a, k in zip(basis, kb.data)], [tuple(p.vertices) for p in nor.data.polygons])
hang = min((cv(kb_at(f + 1)).find_nearest(pos[f])[3], f + 1) for f in range(yy(-1.7), yy(.7), 3)); pitch = min((math.degrees(math.asin(look[f].z)), f + 1) for f in range(END))
hits = [(N[q[2]], f + 1) for f in range(END - 1) if (pos[f + 1] - pos[f]).length > 1e-5 for q in [B.ray_cast(pos[f], (pos[f + 1] - pos[f]).normalized(), (pos[f + 1] - pos[f]).length)] if q[0]]
near.sort(); turn.sort(reverse=True); speed = max((pos[f + 1] - pos[f]).length * FPS for f in range(yy(0), when(I_OUT)))
rep = {"scene": s.get("revision"), "frames": END, "seconds": round(END / FPS, 1), "length_m": round(sum((b - a).length for a, b in zip(pos, pos[1:])), 1), "eye_height_m": EYE, "surfaces_crossed": hits, "closest_surface": [round(near[0][0], 3), near[0][1], near[0][2]], "closest_moving_door_leaf_m": [round(leaf[0], 3), leaf[1], leaf[2]], "closest_noren_m": [round(hang[0], 3), hang[1]], "steepest_downward_look_deg": [round(pitch[0], 1), pitch[1]],
       "door_open_s": round((F0 + 36) / FPS, 1), "fastest_turn_deg_s": [round(turn[0][0], 1), turn[0][1]], "fastest_walk_m_s": round(speed, 2), "captions": CAP, "path": [[round(q, 3) for q in (*pos[f], *look[f])] for f in range(0, END, 6)]}
json.dump(rep, open(os.path.join(ROOT, "docs", "v3", "walkthrough_path.json"), "w", encoding="utf8", newline="\n"), ensure_ascii=False)
print("WALKTHROUGH", {k: q for k, q in rep.items() if k != "path"}); print("WAYPOINTS", [(i, when(i) if i else 1) for i in range(I_B, len(WAY))]); print("NEAREST", [(round(a, 2), n, f) for a, n, f in near[:200:20]]); print("TURN", [(round(a), f, round(at[f - 1][1], 1)) for a, f in turn[:160:12]])
fail = turn[0][0] > 55 or hits or near[0][0] < .22 or leaf[0] < .22
finish(s, "walkthrough", END, None if "--silent" in sys.argv else "walkthrough_mix.wav", "Walkthrough music")
if fail: print("FAIL walkthrough: turn, crossing or clearance outside the limits"); sys.stdout.flush(); os._exit(1)
