"""Export a web-friendly GLB from the saved scene. The source .blend is never modified.

blender -b blender/web_lod.blend -P scripts/export_glb.py        (the light variant of the model: SIDE_A_LOD=web SIDE_A_OUT=web_lod.blend blender -b -P scripts/build.py)

glTF cannot carry procedural shader nodes, so every material is replaced in memory by a flat
Principled equivalent (colour, roughness, metalness, emission, alpha) and the printed
sheets are kept as real textures. Geometry Nodes instances are realised per collection.
"""
import bpy, os, sys, json, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(os.path.abspath(os.environ.get("SIDE_A_EXPORTS", os.path.join(ROOT, "exports"))), "side_a_side_b.glb")
s = bpy.context.scene
s.frame_end = 217            # frame 217 repeats frame 1, so a looping player wraps without a skipped step
s.frame_set(1)

# printed sheets as JPEG: sleeves 8192 -> 4096 px, spines and labels 4096, back covers 4096 x 7680 -> 2048 x 3840, hero releases 1024
SHEETS, BIG = {}, {"side_a_atlas.png": ((4096, 4096), 88), "side_a_atlas_b.png": ((4096, 4096), 82), "side_a_atlas_c.png": ((2048, 3840), 84)}; table = json.loads(s["export_materials"]); os.makedirs(os.path.dirname(OUT), exist_ok=True)
for key in sorted({q[5] for q in table.values() if q[5]}):
    src = next(i for i in bpy.data.images if i.name == key or os.path.basename(i.filepath.replace("\\", "/")) == os.path.basename(key)); size, q = BIG.get(key, (tuple(min(1024, v) for v in src.size), 86)); small = src.copy(); small.scale(*size); name = os.path.splitext(os.path.basename(key))[0]; tmp = os.path.join(os.path.dirname(OUT), "_" + name + ".jpg")
    small.filepath_raw = tmp; small.file_format = "JPEG"; small.save(quality=q); bpy.data.images.remove(small)           # read again from disk: a copy of a packed image would export its full-size original
    small = bpy.data.images.load(tmp); small.name = name + "_web"; SHEETS[key] = (small, tmp); assert tuple(small.size) == tuple(size), tuple(small.size)

flat = {}
for m in list(bpy.data.materials):
    if m.name not in table:
        continue
    hexc, rough, metal, emis, alpha, atlas = table[m.name]
    lin = lambda h: tuple((c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))
    n = bpy.data.materials.new(m.name + "_glb")
    p = next(x for x in n.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (*lin(hexc), 1)
    p.inputs["Roughness"].default_value, p.inputs["Metallic"].default_value = rough, metal
    if emis:
        p.inputs["Emission Color"].default_value = (*lin(emis[0]), 1); p.inputs["Emission Strength"].default_value = min(1, emis[1])
    if alpha < 1:
        p.inputs["Alpha"].default_value = alpha; n.surface_render_method = "BLENDED"
    if atlas:
        t = n.node_tree.nodes.new("ShaderNodeTexImage"); t.image = SHEETS[atlas][0]
        n.node_tree.links.new(t.outputs["Color"], p.inputs["Base Color"])
    flat[m.name] = n
for me in bpy.data.meshes:                   # UVs are only useful where the artwork texture is used
    if not any(m and m.name in table and table[m.name][5] for m in me.materials):
        while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
for me in bpy.data.meshes:
    for i, m in enumerate(me.materials):
        if m and m.name in flat:
            me.materials[i] = flat[m.name]
    for nm in ("tint",):
        if nm in me.attributes: me.attributes.remove(me.attributes[nm])

# realise the instanced stock, tiles and studs
col = bpy.data.collections.new("Realized"); s.collection.children.link(col); LEAVE = ("12", "13", "14", "15", "16", "17", "99")           # lights, figures, cameras, backdrop, the removed wall, houses opposite, library
real = []
for ob in [o for o in s.objects if o.modifiers and o.modifiers[0].type == "NODES" and not o.users_collection[0].name.startswith(LEAVE)]:
    md = ob.modifiers[0]
    ids = {i.name: i.identifier for i in md.node_group.interface.items_tree if i.in_out == "INPUT"}
    getattr(md.properties.inputs, ids["Realize"]).value = True
    ob.update_tag()
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
for ob in [o for o in s.objects if o.modifiers and o.modifiers[0].type == "NODES" and not o.users_collection[0].name.startswith(LEAVE)]:
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    n = bpy.data.objects.new(ob.name + "_Realized", me); col.objects.link(n); n.matrix_world = ob.matrix_world; real.append(n)

VL = [o for o in bpy.context.view_layer.objects if not o.hide_get()]                       # the library of sleeves stays out: its copies were made real above
for o in VL: o.select_set(False)
sel = [o for o in VL if o.type == "MESH" and not o.modifiers and not o.users_collection[0].name.startswith(LEAVE)]
for o in sel: o.select_set(True)
DRACO = OUT.replace(".glb", "_draco.glb")   # same model, compressed; the viewer needs a Draco decoder
for path, draco in ((OUT, False), (DRACO, True)):
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=False, export_animations=True,
                              export_animation_mode="SCENE", export_anim_scene_split_object=False, export_anim_slide_to_zero=True, export_morph=True,
                              export_cameras=False, export_lights=False, export_yup=True, export_draco_mesh_compression_enable=draco)
for _, tmp in SHEETS.values(): os.remove(tmp)
with open(OUT, "rb") as f:
    f.read(12); n = struct.unpack("<I", f.read(4))[0]; f.read(4); j = json.loads(f.read(n))
tri = sum(j["accessors"][p["indices"]]["count"] // 3 for m in j["meshes"] for p in m["primitives"] if "indices" in p)
print("GLB", round(os.path.getsize(OUT) / 1e6, 1), "MB nodes", len(j["nodes"]), "meshes", len(j["meshes"]), "materials", len(j["materials"]), "images", len(j.get("images", [])), "animations", [(a.get("name"), len(a["channels"])) for a in j.get("animations", [])], "tris", tri, "morph", any("targets" in p for m in j["meshes"] for p in m["primitives"]), "ext", j.get("extensionsUsed"))
open(os.path.join(os.path.dirname(OUT), "revision.txt"), "w").write(str(bpy.context.scene.get("revision")))
print("GLB_DRACO", round(os.path.getsize(DRACO) / 1e6, 1), "MB")
