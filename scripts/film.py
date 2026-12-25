"""What the three films share: day-to-night timing, records that keep their speed over a longer run, soundtrack."""
import bpy, os, math, sys, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def curves(actions=None):
    for a in actions or bpy.data.actions:
        for l in a.layers:
            for st in l.strips:
                for cb in st.channelbags: yield from cb.fcurves


def retime(end, dusk, night):
    """Light: day until frame `dusk`, night from frame `night` on. Turntables: same rpm up to `end`."""
    K = math.ceil(end / 216)
    for fc in curves():
        P = fc.keyframe_points; ks = [round(k.co.x) for k in P]
        if len(ks) > 5 and ks[:2] == [1, 60] and 158 in ks:                                          # roller grille and stair gate: shut once, at dusk, and stay shut
            keep = [k for k in ks if k <= 100]
            for k in range(len(P) - 1, len(keep) - 1, -1): P.remove(P[k])
            for k, f in enumerate(keep): P[k].co.x = 1 if f == 1 else dusk + (f - 60) / 40 * (night - dusk)
        elif ks == [1, 54, 96, 163, 205, 217]:
            for k in (5, 4): P.remove(P[k])
            for k, f in enumerate((1, dusk, night, max(end, night) + 24)): P[k].co.x = f
        elif ks == [1, 217] and not fc.modifiers:
            P[1].co = (1 + 216 * K, P[0].co.y + (P[1].co.y - P[0].co.y) * K)
            for k in P: k.interpolation = "LINEAR"
        fc.update()


def linear(objs):
    for fc in curves({o.animation_data.action for o in objs if o.animation_data}):
        for k in fc.keyframe_points: k.interpolation = "LINEAR"


def dress_keys(cam, **q):
    """Exposure, white balance and what stands around the camera, keyed on the camera itself: ev, wb, wall, ctx, figures. render_frames.py and view.py read them."""
    for k, keys in q.items():
        for f, v in keys: cam[k] = float(v) if k in ("ev", "wb") else int(v); cam.keyframe_insert(f'["{k}"]', frame=f)
        for fc in curves([cam.animation_data.action]):
            if fc.data_path == f'["{k}"]':
                for p in fc.keyframe_points: p.interpolation = "LINEAR" if k in ("ev", "wb") else "CONSTANT"


def dress(s, c, ev=None, wb=None):
    """Sets the scene up for camera c: party wall, houses across the street, scale figures, exposure, white balance (0 = neutral)."""
    show = lambda n, v: n in bpy.data.collections and bpy.data.collections[n].hide_render == bool(v) and setattr(bpy.data.collections[n], "hide_render", not v)
    f = c.get("figures", 0); f = {0: "", 1: "G", 2: "B", 3: "GB"}.get(f, f); show("16_Right_Party_Wall", c.get("wall", 0)); show("17_Street_Context", c.get("ctx", 0)); show("13_Scale_Figures", f); show("People_Shop_And_Loft", "G" in f); show("People_SIDE_B", "B" in f)
    V = s.view_settings; ev, wb = c.get("ev", 0) if ev is None else ev, c.get("wb", 0) if wb is None else wb; V.exposure, V.use_white_balance, V.white_balance_temperature, V.white_balance_tint = ev, bool(wb), wb or 6500, 10


def finish(s, name, end, wav=None, title=""):
    s.name, s.frame_start, s.frame_end, s.render.fps = name.upper(), 1, end, 24; s.render.resolution_x, s.render.resolution_y = 1600, 900; w = os.path.join(ROOT, "audio", wav or "-")
    if wav and not os.path.exists(w): raise SystemExit(f"FAIL {wav} is missing: run scripts/make_audio.sh first")
    if wav: d = s.sequence_editor_create().strips.new_sound(title, w, 1, 1).sound; d.pack(); d.filepath = "//../audio/" + wav
    here = os.path.dirname(os.path.abspath(__file__)); src = [os.path.join(here, f) for f in ("film.py", "scene_geo.py", "cloth.py", f"make_{name}.py")]
    s["film"] = hashlib.sha256(b"".join(open(f, "rb").read().replace(b"\r\n", b"\n") for f in src)).hexdigest()[:8]           # tells two versions of a film apart when the building is the same
    s.frame_set(1); out = os.path.join(ROOT, "blender", f"side_a_{name}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, relative_remap=True); print("FILM", out, "frames", end, "scene", s.get("revision"))
