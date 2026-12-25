"""SIDE A / SIDE B, version 3: builds the whole scene. blender -b --factory-startup -P scripts/build.py  (SIDE_A_OUT sets the file name inside blender/)"""
import sys, os, time, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
T0 = time.time()
from shell import *
import shell, facade, street, shop, loft, venue, boh, people, context, lights, cameras


def right_wall():
    """The party wall that the section takes away. Kept as its own collection: hidden outside, present in every view from inside."""
    c = col("16_Right_Party_Wall"); S = Solid(); t = P.TW; w0 = W - .005; S.add(w0, W + t, -P.TR, P.COURT[3] + P.TR, BZ, 0); S.add(w0, W + t, -P.TF, 8.90, 0, P.EAVE); S.add(w0, W + t, 8.90, D + P.TF, 0, P.FLAT + P.FLAT_T + .25); g = G(800); xs = {q for _l, _n, _a, _b, p_, q_ in P.ROOMS for q in (p_, q_)}

    def mat(kind, c_, n, ax, sg):
        x, y, z = n
        if ax == 0 and sg < 0: return "concrete" if z < 0 and (y > D or y < 0) else WALLS.get(room_at(level_of(z), W - .1, y), "plaster") if -P.TR < y < D + .1 else "render_out"
        return "render_out" if z > 0 else "earth"
    S.mesh(g, mat, ((), xs, (-P.SLAB, 0, LF - .05, LF))); g.prism([(-P.TF, P.EAVE), (8.90, P.EAVE), (8.90, P.roof_z(8.90) + .14), (P.RIDGE_Y, P.roof_z(P.RIDGE_Y) + .14), (-P.TF, P.roof_z(-P.TF) + .14)], t + .005, "render_out", T(w0) @ M_yz, None, "render_out"); g.prism([(.002, P.EAVE - .01), (8.70, P.EAVE - .01), (8.70, P.roof_z(8.70) + .02), (P.RIDGE_Y, P.roof_z(P.RIDGE_Y) + .02), (.002, P.roof_z(0) + .02)], .004, "paper_white", T(w0 - .003) @ M_yz)      # white inside only
    for y0, y1 in ((-P.TF, P.RIDGE_Y), (8.90, P.RIDGE_Y)): a_ = math.atan2(P.roof_z(y1) - P.roof_z(y0), y1 - y0); g.box((w0 + t / 2 + .004, (y0 + y1) / 2, (P.roof_z(y0) + P.roof_z(y1)) / 2 + .155), (t + .03, math.hypot(y1 - y0, P.roof_z(y1) - P.roof_z(y0)) + .06, .03), "char", .004, Matrix.Rotation(a_ if y1 > y0 else a_ - math.pi, 4, "X"))      # dark coping on the slope
    g.span(w0, W + t + .006, -P.TF - .012, -P.TF + .002, 0, P.EAVE + .10, "char", .003)
    zr = P.roof_z(P.RIDGE_Y) + ROOF_UP; g.box((W + .015, P.RIDGE_Y, zr + .10), (.040, .30, .22), "kawara", .004); g.cyl((W + .012, P.RIDGE_Y, zr + .16), .125, .05, "kawara", 32, axis="X")                 # ridge end tile and verge boards: outside, nothing of the section colour may show
    ye, zu, sl, _t = P.PENT; U = lambda y: zu + sl * (y - ye) + .13; RT = lambda y: P.roof_z(y) + ROOF_UP
    for y0, y1, H_ in ((ye, -P.TF - .012, U), (P.EAVES[0], -P.TF - .012, RT), (P.EAVES[1], 8.905, RT)): a_ = math.atan2(H_(y1) - H_(y0), y1 - y0); a_ = a_ if y1 > y0 else a_ - math.pi; g.box(Vector((W + .013, (y0 + y1) / 2, (H_(y0) + H_(y1)) / 2)) + Matrix.Rotation(a_, 3, "X") @ Vector((0, 0, -.018)), (.036, math.hypot(y1 - y0, H_(y1) - H_(y0)) + .016, .135), "dark", .003, Matrix.Rotation(a_, 4, "X"))
    g.span(W - .005, W + .020, ye + .092, ye + .188, zu - .062, zu + .042, "char", .003); g.span(W - .005, W + .020, -P.TF - .095, -P.TF, 2.545, 2.755, "char", .003)
    N0 = len(stock); face = lambda y, z: T(W - .006, y, z) @ R(-90, "Z") @ FACE_FRONT
    for k, y in enumerate((1.42, 2.12, 2.82, 8.35, 9.05)): framed(g, face(y, 1.62), k, .50)                       # posters: shop
    f = next(q for q in P.FURN if q["name"].startswith("Face-out ledges")); L_ = f["y1"] - f["y0"]; show = (0, 48, 20, 4, 23, 52, 10, 34, 8, 37, 49, 1, 47, 32, 39, 21, 9, 22, 12, 45, 53, 33)        # two ledges of records face out
    with turned(g, W - .095, f["y1"], -90):
        for r, z in enumerate((f["z0"] + .02, f["z0"] + .40)):
            g.span(0, L_, .0, .094, z - .018, z, "mid", .003); g.span(0, L_, .0, .008, z, z + .016, "mid", .002)
            for k in range(11): shown(g, (k + .5) * L_ / 11, .040, z + .001, show[r * 11 + k], 6)
        g.text("STAFF PICKS", .062, "ink", T(L_ / 2 - .42, .0935, f["z1"] + .065) @ FACE_FRONT, .0012, bold=.014); g.text("店主のおすすめ", .050, "terra", T(L_ / 2 + .42, .0935, f["z1"] + .065) @ FACE_FRONT, .0012, bold=.008)
    LEDGE = stock[N0:]; del stock[N0:]; [POLY.remove(k) for k in [q for q in POLY if q >= N0]]; scatter("GN_Right_Wall_Ledges", LIB_SLV, LEDGE, c)
    for k in range(3): y = 5.05 + k * 1.45; g.span(W - .085, W - .004, y - .60, y + .60, BF + 1.10, BF + 2.40, ("wool", "brick", "wool")[k], .014)
    g.span(W - .115, W - .002, 2.65, 9.15, BF + 2.505, BF + 2.555, "walnut", .004); [g.span(W - .105, W - .085, 2.70, 9.10, BF + a, BF + b, "strip", 0) for a, b in ((2.502, 2.5055), (2.5545, 2.558))]; g.span(W - .115, W - .002, 9.62, 12.78, BF + 2.505, BF + 2.555, "walnut", .004); [g.span(W - .105, W - .085, 9.67, 12.73, BF + a, BF + b, "strip_low", 0) for a, b in ((2.502, 2.5055), (2.5545, 2.558))]                       # long wall lamp of SIDE B
    [(g.span(W - .055, W - .012, y, y + 1.20, LF + .95, LF + 1.75, m_, .012), g.span(W - .012, W - .004, y + .03, y + 1.17, LF + .98, LF + 1.72, "char", 0)) for y, m_ in ((1.72, "wool"), (3.08, "brick"))]      # felt behind the sofa: takes the first echo of the loudspeakers
    g.box((W - .06, 14.55, 1.60), (.10, .46, .62), "cream", .006); [g.box((W - .112, 14.38 + k * .05, 1.66), (.006, .030, .07), "black", .001) for k in range(8)]      # distribution board of the stock room: door, lock, name
    [g.box((W - .1104, 14.55 + dy, 1.60 + dz), (.0016, wy, wz), "slot", 0) for dy, dz, wy, wz in ((0, .285, .410, .004), (0, -.285, .410, .004), (.205, 0, .004, .574), (-.205, 0, .004, .574))]; g.cyl((W - .118, 14.38, 1.52), .010, .010, "steel", 20, axis="X")
    g.text("分電盤", .040, "ink", T(W - .1102, 14.55, 1.485) @ R(-90, "Z") @ FACE_FRONT, .0006, bold=.010); g.text("MAIN BOARD", .022, "ink", T(W - .1102, 14.55, 1.435) @ R(-90, "Z") @ FACE_FRONT, .0006, bold=.014)
    g.span(W - .30, W - .001, 1.6, 4.4, LF + 1.95, LF + 1.975, "pale", .003); g.obj("Right_Party_Wall", c)
    scatter("GN_Right_Wall_Stock", LIB_SLV, [((W - .10, 1.9 + k * .45, LF + 1.977), (math.radians(-8), 0, math.radians(-90)), 1, (2, 7, 40, 54, 11, 50)[k]) for k in range(6)], c); c.hide_render = c.hide_viewport = True


def animate():
    for ob in C_ANIM.objects:
        if "spin_turns" in ob:
            ob.rotation_mode = "XYZ"
            if ob.name == "Window_Record":
                for f, k in ((1, 0), (FRAMES + 1, 1)): ob.delta_rotation_euler[1] = TAU * k * ob["spin_turns"]; ob.keyframe_insert("delta_rotation_euler", index=1, frame=f)
            else: z0 = ob.rotation_euler[2]; fc_keys(ob, "rotation_euler", [(1, z0), (FRAMES + 1, z0 - TAU * ob["spin_turns"])], 2)
            if ob["spin_turns"]: set_interp(ob, "LINEAR")
        elif "grille" in ob:                                        # the shop closes, the venue stays open
            for f, v in ((1, .02), (60, .02), (100, 1), (158, 1), (198, .02), (217, .02)): ob.scale.z = v; ob.keyframe_insert("scale", index=2, frame=f)
        elif "gate" in ob:                                         # the way up to the loft is shut while the shop is closed
            p = [json.loads(ob["sweep"])[k] for k in range(25)]
            for f in sorted({1, 60, 158, 217} | {60 + round(40 * k / 8) for k in range(9)} | {158 + round(40 * k / 8) for k in range(9)}): t = 1 - min(max((f - 60) / 40, 0), 1) + min(max((f - 158) / 40, 0), 1); i = min(24, max(0, round(t * 24))); ob.location, ob.rotation_euler = p[i][:3], p[i][3:]; ob.keyframe_insert("location", frame=f); ob.keyframe_insert("rotation_euler", frame=f)
        elif ob.name.startswith("Pendant"):
            i = seed(ob.name)
            for f in range(1, FRAMES + 2, 12): ob.rotation_euler[0] = math.radians(.6) * math.sin(TAU * (f - 1) / FRAMES * 3 + i); ob.keyframe_insert("rotation_euler", index=0, frame=f)
            make_cyclic(ob)
    kb = bpy.data.objects["Noren"].data.shape_keys.key_blocks
    for f in range(1, FRAMES + 2, 9): a = TAU * (f - 1) / FRAMES * 3; kb["SwayA"].value, kb["SwayB"].value = math.cos(a), math.sin(a); kb["SwayA"].keyframe_insert("value", frame=f); kb["SwayB"].keyframe_insert("value", frame=f)
    make_cyclic(bpy.data.objects["Noren"].data.shape_keys)


def settings():
    r = scene.render; scene.frame_start, scene.frame_end, r.fps = 1, FRAMES, 24; r.resolution_x, r.resolution_y = 2560, 1600; r.engine = "CYCLES"; c = scene.cycles; c.samples, c.use_denoising, c.device, c.max_bounces, c.transparent_max_bounces, c.sample_clamp_indirect = 256, True, "GPU", 8, 64, 6
    scene.view_settings.view_transform = "AgX"
    for lk in ("AgX - Medium High Contrast", "Medium High Contrast"):
        try: scene.view_settings.look = lk; break
        except TypeError: pass
    scene.view_settings.exposure = 0; scene.unit_settings.system = "METRIC"; fx = scene.compositor_effects.new("Finish"); cg = bpy.data.node_groups.new("SIDE_A_Finish", "CompositorNodeTree"); cg.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor"); cg.interface.new_socket("Image", in_out="INPUT", socket_type="NodeSocketColor")
    a, b, c_ = cg.nodes.new("NodeGroupInput"), cg.nodes.new("CompositorNodeGlare"), cg.nodes.new("NodeGroupOutput")
    for k_, v_ in (("Type", "Bloom"), ("Quality", "High"), ("Threshold", 1.2), ("Strength", .10), ("Size", .30)):
        if k_ in b.inputs: b.inputs[k_].default_value = v_
    cg.links.new(a.outputs[0], b.inputs["Image"]); cg.links.new(b.outputs["Image"], c_.inputs[0]); b.location, c_.location = (220, 0), (460, 0); fx.node_group = cg


STEP = lambda n: print("BUILT", n, round(time.time() - T0, 1), "s", flush=True)
for m in (shell, facade, street, shop, loft, venue, boh, people): m.build(); STEP(m.__name__)
right_wall(); scatter("GN_Kawara_Tiles", LIB_TILE, tiles, C_ROOF); scatter("GN_Kawara_Caps", LIB_CAP, caps, C_ROOF); scatter("GN_Record_Stock", LIB_SLV, stock, C_STOCK)
g = G(90)                                                     # clear outer sleeves on everything shown face out
for k in POLY:
    (x, y, z), e, sc, i = stock[k]; M_ = T(x, y, z) @ Euler(e).to_matrix().to_4x4(); t_ = THK[i] / 2 + .0012; h_ = SL / 2 + .003
    g.add([M_ @ Vector(v) for v in [(-h_, -t_, .001), (h_, -t_, .001), (h_, -t_, SL + .006), (-h_, -t_, SL + .006), (h_, t_, .001), (h_, t_, SL + .006), (-h_, t_, .001), (-h_, t_, SL + .006)]], [[0, 1, 2, 3], [1, 4, 5, 2], [6, 0, 3, 7]], "poly", None, None, False)
g.obj("Protective_Sleeves", C_STOCK)
context.build(); lights.build(); cameras.build(); animate(); settings(); C_PEOPLE.hide_render = C_PEOPLE.hide_viewport = True; STEP("lights, cameras, animation")


def find_lc(lc, n):
    if lc.name == n: return lc
    for c in lc.children:
        r_ = find_lc(c, n)
        if r_: return r_


find_lc(bpy.context.view_layer.layer_collection, "99_Library").exclude = True
h = hashlib.sha1()
for f in sorted(os.listdir(os.path.join(ROOT, "scripts"))):
    if f in ("plan.py", "sidea_lib.py", "props.py", "shell.py", "facade.py", "street.py", "shop.py", "loft.py", "venue.py", "boh.py", "people.py", "lights.py", "cameras.py", "context.py", "cloth.py", "build.py"): h.update(open(os.path.join(ROOT, "scripts", f), "rb").read())
for f in ("side_a_atlas.png", "side_a_atlas_b.png", "side_a_atlas_c.png"): h.update(open(os.path.join(ROOT, "blender", "textures", f), "rb").read())
scene["revision"] = "V3-" + h.hexdigest()[:8]; scene["export_materials"] = json.dumps(EXPORT); scene["export_kinds"] = json.dumps(KIND); scene["cameras"] = json.dumps([c.name for c in C_CAM.objects if c.type == "CAMERA"])
scene.frame_set(1); out = os.path.join(ROOT, "blender", os.environ.get("SIDE_A_OUT", "side_a.blend")); scene.render.filepath = "//../renders/"
for f in list(bpy.data.fonts): bpy.data.fonts.remove(f)       # lettering is mesh; keep no machine-specific font path
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=out); bpy.ops.file.make_paths_relative()
for im in bpy.data.images:
    if im.source == "FILE" and not im.packed_file: im.pack()  # the .blend works on its own
bpy.ops.wm.save_as_mainfile(filepath=out); dg = bpy.context.evaluated_depsgraph_get()
print("SCENE", scene["revision"], out, "| objects", len(scene.objects), "| sleeves", len(stock), "| tiles", len(tiles), "| mesh faces", sum(len(m.polygons) for m in bpy.data.meshes), "| instances", sum(1 for i in dg.object_instances if i.is_instance), "|", round(time.time() - T0, 1), "s")
