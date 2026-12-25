"""SIDE A / SIDE B, version 3: materials, record library and hand-modelled props. Nothing here knows the building; build.py places everything from plan.py."""
import re
import sys, os, json, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from sidea_lib import *
from plan import BASE as BZ

scene = bpy.context.scene
random.seed(33)
TAU = 2 * math.pi
FRAMES = 216                                     # 9 s at 24 fps = exactly 5 turns at 33 1/3 rpm
ROOT_COL = bpy.data.collections.new("SIDE_A_SIDE_B"); scene.collection.children.link(ROOT_COL)


def col(name, parent=ROOT_COL):
    c = bpy.data.collections.new(name); parent.children.link(c); return c


C_SHELL, C_ROOF, C_FACADE, C_SHOP, C_LOFT, C_VENUE, C_STAIR, C_BOH, C_STREET, C_PEOPLE = (col(n) for n in (
    "01_Structure", "02_Roof", "03_Street_Front", "04_SIDE_A_Shop", "05_Listening_Loft", "06_SIDE_B_Venue", "07_Stairs_Lift", "08_Back_Of_House", "09_Street_Lane_Court", "13_Scale_Figures"))
C_ANIM, C_STOCK, C_LIGHT, C_CAM, C_SET = (col(n) for n in ("10_Animated", "11_Record_Stock", "12_Lights", "14_Cameras", "15_Backdrop"))
C_LIB = col("99_Library")
LIB_SLV, LIB_TILE, LIB_CAP, LIB_STUD = (col(n, C_LIB) for n in ("LIB_Sleeves", "LIB_Kawara", "LIB_KawaraCap", "LIB_Stud"))

# ================================================================== materials
mottled("sage", "#8B9985", .85, 2.2, .10, .25, .004)
mottled("sage_paint", "#82937C", .5, 5, .05, .06, .001, 120)
mottled("plaster", "#E8DFCE", .9, 1.6, .06, .22, .004)
mottled("terra", "#B5573A", .86, 1.1, .05, .10, .002, 90)
self_lit("terra", "#B5573A", .10)
mottled("service", "#C3C8BC", .8, 2, .04, .12, .002); mottled("render_out", "#CFC6B4", .9, 1.4, .07, .3, .005); mottled("court_white", "#E4DFD2", .9, 1.4, .06, .3, .004); mottled("ceiling_dark", "#4B5751", .9, 2, .08, .1, .002); mottled("stair_yellow", "#D9A33A", .85, 1.4, .06, .15, .003); mottled("venue", "#3A4942", .85, 1.8, .07, .16, .003, 90); mottled("paper_white", "#EFE8DA", .9, 1.6, .04, .16, .003); mottled("sage_room", "#A9B59C", .85, 2, .05, .1, .002)
dado("tile_sage", "#7F957A", "#DAD8C8"); mottled("floor_tile", "#5F7362", .55, 6, .08, .05, .001, 40, tint=.12); mottled("gravel", "#9A968B", .95, 95, .34, 1.0, .010, 60); mottled("coir", "#5B4632", .95, 20, .2, .6, .004, 160, tint=.15)
mottled("soil", "#3A2C22", .95, 14, .2, .8, .010, 40); mottled("corten", "#8A4B33", .8, 5, .22, .2, .002, 50); wood("bark", "#5B4A3E", .8, .3, 12, bump=.6); plain("maple", "#B8512F", .55, tint=.30)
plain("mirror", "#D8DEDC", .03, 1); plain("galv", "#A9AEAD", .42, 1); plain("col_b", "#3B2A25", .45)
mottled("doma", "#8F877B", .55, 1.7, .16, .10, .003, 40)
mottled("paving", "#A39C8F", .85, 38, .07, .3, .003, 150, tint=.13)
mottled("concrete", "#A7A49B", .8, 2.2, .14, .25, .004, 50, tint=.06)
mottled("tactile", "#E0AC3E", .6, 4, .10, .1, .002, 60, tint=.05)
mottled("kawara", "#4C5558", .42, 6, .2, .12, .002, 60, tint=.2, spec=.55)
mottled("stone", "#77756C", .8, 5, .22, .5, .01, 22)
mottled("backdrop", "#8F9D95", .95, .05, .015, 0, .001)
mottled("foam", "#33363A", .95, 6, .08, .4, .003, 90)
mottled("clay_pot", "#B8593B", .8, 6, .12, .15, .002)
wood("pale", "#D3B78F", .52, .22, 24)
wood("mid", "#A87B4F", .48, .32, 26)
wood("dark", "#4A3428", .55, .35, 26, tint=.2)
wood("char", "#2B2623", .7, .4, 30, tint=.25, bump=.6)
tatami("tatami", "#B7B078")
plain("black", "#17181A", .45)
plain("slot", "#0B0B0C", 1.0, spec=0)
plain("rubber", "#1B1B1C", .8); mottled("lift_floor", "#8E9089", .8, 3, .05, .15, .001, 160); plain("rim", "#AEBAB4", .12)
plain("steel", "#9DA1A1", .28, 1)
plain("brass", "#C79A4B", .3, 1)
plain("iron", "#2A2C2D", .5, .8)
plain("cream", "#EFE6D2", .45)
plain("ink", "#1E211E", .6)
fabric("indigo", "#2C4770"); fabric("noren", "#2C4770", slub=.16)
fabric("mustard", "#D39A2C")
fabric("brick", "#A94F35")
fabric("plum", "#C97F80")
plain("yellow", "#E9B23F", .5)
plain("terra_gloss", "#B8593B", .3, coat=.4)
plain("sage_gloss", "#5F7560", .28, coat=.5)
plain("guitar_sage", "#5F7560", .52)
plain("kraft", "#B88D5E", .85)
plain("leaf", "#4F6B3F", .55, tint=.35)
plain("leaf2", "#7C9156", .55, tint=.3)
plain("paper", "#F3EDE0", .8)
plain("drum", "#5F7F86", .25, coat=.7)
plain("skin", "#F1EDE3", .75)
glow("meter", "#FFB04A", .55, .95, "#EBCB92")
glow("board_live", "#FF7C86", .55, .85, "#FFB0B0")
plain("cone", "#8A8377", .8)
liquid_glass("amber", "#7A4216"); liquid_glass("bottle", "#3E5F47"); liquid_glass("clear", "#E6ECE8", .16); liquid_glass("smoke", "#3B2A22")
plain("liquor", "#8A4A12", .10, coat=.6); plain("liquor2", "#5A1E16", .10, coat=.6); plain("liquor3", "#C9A24A", .10, coat=.6)
glow("sideb_letter", "#FFAA14", 0, 1.55, "#EFE6D2")
plain("grille", "#26292B", .9)
mottled("oxblood", "#80594B", .85, 1.8, .10, .16, .003, 90)
mottled("epoxy", "#8C8F88", .45, 7, .03, .05, .001, 90)
wood("walnut", "#5E3E2A", .42, .34, 28, tint=.18)
wood("boards", "#5A4333", .45, .32, 24, tint=.22, bump=.3)
plain("varnish", "#5E2C15", .24, coat=.7); plain("lemon", "#F3C81E", .42); plain("lemon_flesh", "#F0D04A", .28, coat=.3); plain("blade", "#B9BDBD", .36, 1)
fabric("wool", "#51644F"); fabric("coat", "#39434F", .1); fabric("velvet", "#7E3A2C", .55)
fabric("velvet2", "#A7772F", .55)
glass("poly", "#F6F9F8", .05, .30)
glow("prism", "#FFC890", 0, .55, "#A9BDB2")                                                 # cast glass over a lit room: pale by day, warm after dark
plain("tube_ext", "#B3271E", .3, coat=.5)
plain("porcelain", "#EFEDE6", .15, coat=.6)
glow("bulb", "#FFC98C", 6, 9, "#FFF0D8")
glow("strip", "#FFD6A8", 2.2, 3.4, "#FFF0D8")
glow("strip_low", "#FFB868", .9, .9, "#FFE2B8"); glow("vfd", "#8FF0D8", 1.7, 1.3, "#8FF0D8"); glow("frost_pane", "#DCE8E6", .80, .20, "#C4CECA"); glow("vfd_shop", "#8FF0D8", 1.7, 0, "#26302D"); glow("frost", "#FFD9AE", .05, .10, "#8E8168"); glow("shade_ox", "#D8512E", .45, .80, "#8E3A28"); glow("shade_gold", "#FFAE48", .45, .80, "#B5802F"); glow("filament", "#FF8A3C", 3, 4, "#FFB070")
atlas_mat("print", .42)
atlas_mat("label", .5, sheet="_b"); atlas_mat("print_b", .42, sheet="_b"); atlas_mat("print_c", .46, sheet="_c")
vinyl("vinyl")
glass("glass", "#DDE8E2", .14); glass("crystal", "#F7FAF9", .035, .02)
glow("lamp", "#FFC777", 1.2, 10, "#FFF0D8")
glow("signface", "#FFBE5E", .30, 1.35, "#F4E6C4")
glow("signletter", "#FF9412", .18, 1.7, "#E9B23F")
glow("moon", "#FF9C1C", .30, 1.2, "#F3D9A8")
glow("andon", "#FFAE5C", .35, 1.15, "#F6E8CB")
glow("vu", "#FFC46B", 1.2, 4.5, "#F3D9A8")
glow("till_ui", "#CFE0D2", .55, .42, "#DDE8DD"); plain("till_ink", "#1D2B27", .6)
glow("tube_red", "#FF3B22", 5, 14, "#FF6A4A")
glow("tube_pink", "#FF7C86", 4, 11, "#FFB0B0")
glow("exit", "#2FA468", .35, .75, "#1F7A4D")
glow("washi", "#E9EEE8", 1.0, .035, "#EFE7D6")                                                # paper lit by the sky, almost dark after sunset
glow("exit_text", "#F4FFF6", .6, 1.2, "#F4FFF6")
glow("sideb_sub", "#FFB79C", 0, .42, "#EFE6D2")
glow("led", "#FF4A2A", 3, 8, "#FF6A4A")
_ = night_group()
# backdrop fades from clay to deep blue with the same night value
nt = MAT["backdrop"].node_tree
p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
src = p.inputs["Base Color"].links[0].from_socket
mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
gN = nt.nodes.new("ShaderNodeGroup"); gN.node_tree = night_group()
nt.links.new(gN.outputs[0], mx.inputs[0])
ia, ib = [s for s in mx.inputs if s.type == "RGBA"]
nt.links.new(src, ia); ib.default_value = lin("#2B303C")
bc = next(o for o in mx.outputs if o.type == "RGBA")
nt.links.new(bc, p.inputs["Base Color"]); nt.links.new(bc, p.inputs["Emission Color"])
em = nt.nodes.new("ShaderNodeMapRange"); em.inputs["To Min"].default_value, em.inputs["To Max"].default_value = .13, .55      # keeps the sweep readable at night
nt.links.new(gN.outputs[0], em.inputs["Value"]); nt.links.new(em.outputs[0], p.inputs["Emission Strength"])


def strata():
    """Rammed earth: irregular horizontal lifts, warped by noise, with fine aggregate."""
    m, nt, p = new_mat("earth", "#6B5F51", .95, spec=.25)
    N, L = nt.nodes.new, nt.links.new
    tc, sep, n1, n2, n3 = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeTexNoise"), N("ShaderNodeTexNoise"), N("ShaderNodeTexNoise")
    L(tc.outputs["Object"], sep.inputs[0])
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = .55, 3
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 38, 4
    n3.inputs["Scale"].default_value, n3.inputs["Detail"].default_value = 2.4, 5
    for n in (n1, n2, n3): L(tc.outputs["Object"], n.inputs["Vector"])
    mr = N("ShaderNodeMapRange"); mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = BZ, -.2
    L(sep.outputs["Z"], mr.inputs["Value"])
    ad = N("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = .16
    L(n1.outputs[0], ad.inputs[0]); L(mr.outputs[0], ad.inputs[2])
    a2 = N("ShaderNodeMath"); a2.operation = "MULTIPLY_ADD"; a2.inputs[1].default_value = .006
    L(n2.outputs[0], a2.inputs[0]); L(ad.outputs[0], a2.inputs[2])
    rp = N("ShaderNodeValToRGB"); e = rp.color_ramp.elements
    cols = "#4A4038 #5C5046 #524840 #75675A #635649 #A08C74 #6B5D50 #7D6E60 #665A4E #82735F #736555".split()
    starts = (0, .17, .27, .36, .45, .52, .555, .67, .75, .83, .92)
    layers = [q for i, (a0, c) in enumerate(zip(starts, cols)) for q in ((a0 + .004 * (i > 0), c), ((starts + (1.0,))[i + 1] - .004, c))]
    while len(e) < len(layers): e.new(.5)
    for el, (ps, hx) in zip(e, layers): el.position, el.color = ps, lin(hx)      # paired stops give crisp but soft-edged lifts
    rp.color_ramp.interpolation = "LINEAR"
    L(a2.outputs[0], rp.inputs[0])
    hs = N("ShaderNodeHueSaturation"); m3 = N("ShaderNodeMapRange"); m3.inputs["To Min"].default_value, m3.inputs["To Max"].default_value = .80, 1.2
    L(n3.outputs[0], m3.inputs["Value"]); L(m3.outputs[0], hs.inputs["Value"]); L(rp.outputs[0], hs.inputs["Color"]); L(hs.outputs[0], p.inputs["Base Color"])
    bw = N("ShaderNodeMix"); bw.data_type = "FLOAT"; bw.inputs[0].default_value = .45
    fl = [i for i in bw.inputs if i.type == "VALUE"][1:]
    L(n2.outputs[0], fl[0]); L(rp.outputs[0], fl[1])
    from sidea_lib import _bump
    _bump(nt, p, next(o for o in bw.outputs if o.type == "VALUE"), .55, .010)


strata()

# ================================================================== instanced stock library
SL, N_ART, N_ALL = .315, 60, len(ART)           # 60 titles with cover art, then the back catalogue known by its spine
THK = [.0076 if ART[i].get("discs", 1) > 1 else (.0040, .0044, .0047)[i % 3] for i in range(N_ALL)]         # doubles have a wider spine
_h = os.path.join(ROOT, "blender", "textures", "heroes.json"); HERO = {q["i"]: q for q in json.load(open(_h, encoding="utf8"))["heroes"]} if os.path.exists(_h) else {}      # twelve releases with artwork of their own at 2048 px
for i, q in HERO.items(): [atlas_mat(f"hero{i}_{k}", r, file="heroes/" + q[k]) for k, r in (("front", .42), ("back", .46), ("centre", .5))]
PAPER_PT = (lambda q: (q[0] + (q[2] - q[0]) * .1, q[1] + (q[3] - q[1]) * .05))(sheet_uv("inner"))
for i in range(N_ALL):
    g = G(i)
    u0, v0, u1, v1 = cover_uv(i, .003) if i < N_ART else (0, 0, 0, 0)
    b0, w0, b1, w1 = sheet_uv("backs", i, .003)
    s0, q0, s1, q1 = sheet_uv("spines", i, .04)
    h, t = SL / 2, THK[i] / 2
    vs = [(-h, -t, 0), (h, -t, 0), (h, -t, SL), (-h, -t, SL), (-h, t, 0), (h, t, 0), (h, t, SL), (-h, t, SL)]
    ground = (s0 + (s1 - s0) * .028, (q0 + q1) / 2)                                  # clean patch of the spine colour
    uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)] + [(b0, w0), (b1, w0), (b1, w1), (b0, w1)] + [PAPER_PT] * 4                 # open edge shows the inner sleeve
    a, z = .003, .997; full = [(a, a), (z, a), (z, z), (a, z)]
    if i in HERO: g.add(vs, [[1, 5, 6, 2]], "print", None, [PAPER_PT] * 8, False); g.add(vs, [[0, 1, 2, 3]], f"hero{i}_front", None, full * 2, False)
    elif i < N_ART: g.add(vs, [[0, 1, 2, 3], [1, 5, 6, 2]], "print", None, uv[:4] + [PAPER_PT] * 4, False)
    else: g.add(vs, [[1, 5, 6, 2]], "print", None, [PAPER_PT] * 4, False); g.add(vs, [[0, 1, 2, 3]], "print_b", None, [ground] * 4, False)      # plain front in its own colour
    if i in HERO: g.add(vs, [[5, 4, 7, 6]], f"hero{i}_back", None, full, False)
    else: g.add(vs, [[5, 4, 7, 6]], "print_c", None, uv[4:8], False)                                                                              # every title has its own reverse
    uv = [(s1, q0), (s1, q1), (s0, q1), (s0, q0)] + [ground] * 8                     # spine reads from top to bottom, board edges in its colour
    g.add(vs, [[4, 0, 3, 7], [3, 2, 6, 7], [4, 5, 1, 0]], "print_b", None, uv, False)
    g.obj(f"Sleeve_{i:03d}", LIB_SLV)
BY_GENRE = {}
for i, q in enumerate(ART[:N_ART]): BY_GENRE.setdefault(q["genre"], []).append(i)
BACK = {}
for i, q in enumerate(ART): BACK.setdefault(q["genre"], []).append(i)          # with the back catalogue: 5 or 10 more titles per genre
ALL = tuple(BY_GENRE)
FRONTS = []         # titles already shown at the front of a bay
stock = []          # every sleeve in the shop: (loc, euler, scale, title index)
POLY = []           # stock entries that wear a clear outer sleeve


# The thirteen sections of the shop: name on the plates, Japanese name, and the key in the sleeve catalogue (older catalogues have fewer keys)
SECTIONS = {"jjazz": ("JAPANESE JAZZ", "和ジャズ", ("jjazz", "jazz")), "spiritual": ("SPIRITUAL JAZZ", "スピリチュアル", ("spiritual", "jazz")), "citypop": ("CITY POP", "シティポップ", ("citypop", "japan")), "ambient": ("AMBIENT", "環境音楽", ("ambient",)),
            "electronic": ("EXPERIMENTAL ELECTRONIC", "電子音楽", ("electronic",)), "house": ("HOUSE", "ハウス", ("house", "electronic")), "techno": ("TECHNO", "テクノ", ("techno", "electronic")), "dub": ("DUB", "ダブ", ("dub",)), "postpunk": ("POST-PUNK", "ポストパンク", ("postpunk",)),
            "shoegaze": ("SHOEGAZE", "シューゲイザー", ("shoegaze", "indie")), "dreampop": ("DREAM POP", "ドリームポップ", ("dreampop", "indie")), "indie": ("INDIE", "インディー", ("indie",)), "experimental": ("CONTEMPORARY EXPERIMENTAL", "現代音楽", ("experimental",))}


def fam(*keys): return tuple(dict.fromkeys(next((q for q in SECTIONS[k][2] if q in BACK), ALL[0]) for k in keys))


# seven-inch singles in company bags: board bag 178 mm with the label showing through the centre hole. Index into the same library, after the LPs.
BAG = .178; N_BAG = len(SHEET.get("company", []))
for k in range(N_BAG):
    g = G(900 + k); h, t = BAG / 2, .0009; F_ = T(0, 0, h) @ FACE_FRONT
    g.quad_uv(BAG, BAG, sheet_uv("company", k, .003), "print", T(0, -t, 0) @ F_); g.quad_uv(BAG, BAG, sheet_uv("company", k, .003), "print", R(180, "Z") @ T(0, -t, 0) @ F_)
    vs = [(-h, -t, 0), (h, -t, 0), (h, t, 0), (-h, t, 0), (-h, -t, BAG), (h, -t, BAG), (h, t, BAG), (-h, t, BAG)]
    g.add(vs, [[1, 2, 6, 5], [4, 5, 6, 7], [3, 0, 4, 7]], "kraft", None, None, False); g.obj(f"Sleeve_S{k:02d}", LIB_SLV)


def single(x, y, z, k, lean=7, rz=0):
    """One seven-inch, base at (x, y, z), front towards -Y before the turn rz."""
    stock.append(((x, y, z), (math.radians(-lean), 0, math.radians(rz)), 1 if N_BAG else BAG / SL, N_ALL + k % N_BAG if N_BAG else k * 7 % N_ART))


def seven(x, y, z, i, lean=7):
    """A single with a picture sleeve: the front of title i, printed at seven inches."""
    stock.append(((x, y, z), (math.radians(-lean), 0, 0), BAG / SL, i))


def box7(cx, y0, y1, z, bag, step=.0085):
    """A row of singles of one record label, all in its company bag."""
    n = int((y1 - y0) / step)
    for k in range(n): single(cx + random.uniform(-.003, .003), y0 + step * k, z + random.choice((0, 0, 0, .006, .012)), bag, 10 + random.uniform(-2, 2), random.uniform(-1, 1))


def bay10(cx, y0, y1, z, f):
    """Ten-inch records: the same prints on a 252 mm sleeve."""
    src = titles(f); n = int((y1 - y0) / .015)
    for k in range(n): stock.append(((cx + random.uniform(-.004, .004), y0 + (y1 - y0) * k / n, z), (math.radians(-10 + random.uniform(-1.5, 1.5)), 0, math.radians(random.uniform(-1, 1))), .8, next(i for i in src if i < N_ART)))


YEN, CORNER = SHEET.get("yen") or [2400 + i * 7 % 9 * 200 for i in range(N_ART)], SHEET.get("sticker") or ["tr"] * N_ART         # one price for a title wherever it stands, on the corner of its cover that carries nothing


def sticker(g, x, y, z, idx, rz=0, lean=7, s=SL, kind=0):
    """Price label on the clear outer sleeve of something shown face out."""
    c, price = CORNER[idx], f"¥{YEN[idx]:,}"; M = T(x, y, z) @ R(rz, "Z") @ R(-lean, "X") @ T((s / 2 - .034) * (1 if c[1] == "r" else -1), -.0056, s - .022 if c[0] == "t" else .034); g.add([tuple(v) for v in (M @ Vector(q) for q in ((-.021, 0, -.011), (.021, 0, -.011), (.021, 0, .011), (-.021, 0, .011)))], [[0, 1, 2, 3]], ("paper", "yellow")[kind], None, None, False)
    g.text(price, .0105, "ink", M @ T(0, -.0003, 0) @ FACE_FRONT, .0002, bold=.014, fit=.034)


def titles(fam):
    """Endless shuffle through the genres in `fam`: no title comes back before the others have been seen."""
    pool = [i for f in fam for i in BACK[f]]
    last = None
    while True:
        random.shuffle(pool)
        if pool[0] == last: pool.append(pool.pop(0))
        yield from pool
        last = pool[-1]


ROMAJI = {"マリン通り": "Marin-dori", "北口楽団": "Kitaguchi Gakudan", "港の灯": "Minato no Hi", "真夜中冷房": "Mayonaka Reibo", "電気茶会": "Denki Chakai"}
filed_under = lambda i: re.sub(r"^The ", "", ROMAJI.get(ART[i]["artist"], ART[i]["artist"]))


def filed(k, n):
    """One genre in n bays by the initial of the artist: [(words for the tag, titles, title at the front or None)]. The tags follow the records, not the other way round."""
    pool = sorted(BACK[k], key=lambda i: (filed_under(i).lower(), i)); cov = [i for i in pool if i < N_ART]
    if len(cov) >= n: front = [cov[round(j * (len(cov) - 1) / max(1, n - 1))] for j in range(n)] if n > 1 else [cov[len(cov) // 2]]
    else: front = list(cov)
    at = [pool.index(i) for i in front]; cuts = [0] + [next((p for p in range(a + 1, b + 1) if filed_under(pool[p]) != filed_under(pool[p - 1])), b) for a, b in zip(at, at[1:])] + [len(pool)]
    out = [(pool[a:b], f_) for a, b, f_ in zip(cuts, cuts[1:], front)]
    while len(out) < n:                                              # fewer covers than bays: the longest bay is split, the new half opens with a card
        j = max(range(len(out)), key=lambda q: len(out[q][0])); t_, f_ = out[j]; m = max(1, len(t_) // 2); lo, hi = t_[:m], t_[m:]; out[j:j + 1] = [(lo, f_ if f_ in lo else None), (hi, f_ if f_ in hi else None)]
    tag = lambda t_: filed_under(t_[0]).upper() if len({filed_under(i) for i in t_}) == 1 else filed_under(t_[0])[0].upper() if filed_under(t_[0])[0] == filed_under(t_[-1])[0] else f"{filed_under(t_[0])[0]} - {filed_under(t_[-1])[0]}".upper()
    return [(tag(t_), t_, f_) for t_, f_ in out]


def bay(cx, y0, y1, z, fam, n=None, lean=11, face=True, rz=0, only=None, front=None, avoid=()):
    """Sleeves of one genre standing in a browser bay, leaning back from the customer (-Y). `only`: the titles filed here, with a few strays; `front`: the one in front."""
    n = n or int((y1 - y0) / .0165)
    src, recent, prev = titles(fam), [], None
    if only:
        def src_():
            while True: q = list(only) * 3 + random.sample([i for f in fam for i in BACK[f]], 3); random.shuffle(q); yield from q
        src = src_()
    for k in range(n):
        a = lean + random.uniform(-1.8, 1.8)
        lift = random.choice([0, 0, 0, 0, 0, .012, .02, .034])
        idx = next(src)
        for _ in range(12):
            if idx not in recent and (idx < N_ART or k > 2): break        # artwork at the front, and no title twice within reach of the eye
            idx = next(src)
        if k == 0:                                                     # the front sleeve: a title not seen at the front of the last bays
            pool = [i for f in fam for i in BY_GENRE[f]]
            pool = [i for i in pool if i not in avoid] or pool
            idx = front if front is not None else max(random.sample(pool, len(pool)), key=lambda i: FRONTS[::-1].index(i) if i in FRONTS else 9999); FRONTS.append(idx)      # the one that has not been at the front for longest
        recent = (recent + [idx])[-min(14, sum(len(BACK[f]) for f in fam) - 1):]
        dx, w = random.uniform(-.006, .006), random.uniform(-1.5, 1.5); y = y0 + (y1 - y0) * k / n
        at = lambda y_, a_, w_, l_, s_, h_: y_ + (h_ - l_) * math.tan(math.radians(a_)) + s_ * math.radians(w_)            # where a sleeve stands at height h_, side s_
        for q in range(11):                                            # cards rest against each other: turn towards the one in front until all four corners clear it
            if not prev: break
            f = 1 - q / 10; a_, w_ = prev[1] + (a - prev[1]) * f, prev[2] + (w - prev[2]) * f; gap = (THK[idx] + THK[prev[4]]) / 2 / math.cos(math.radians(a_)) + .0006
            if min(at(y, a_, w_, lift, s_, h_) - at(*prev[:4], s_, h_) for s_ in (-.165, .165) for h_ in (0, .35)) > gap or q == 10: a, w = a_, w_; break
        prev = (y, a, w, lift, idx)
        stock.append(((cx + dx, y, z + lift), (math.radians(-a), 0, math.radians(w + rz)), 1, idx))


def spines(x0, x1, y, z, fam=ALL, fill=1.0, rz=90):
    """LP spines packed along +X, spine towards -Y (rz=90). Filed by genre: nothing stands on a shelf that its strip does not name."""
    x, seen, fams = x0 + .006, {}, list(fam)
    random.shuffle(fams)
    order = []
    for f in fams:
        order += sorted(BACK[f], key=lambda i: (ART[i]["label"], ART[i]["artist"], ART[i]["title"]))
    pool, room, most = list(dict.fromkeys(order)), (x1 - x0) * fill, 3 if len(fams) > 2 else 5; n_ = {i: 1 for i in pool}      # filed by label and artist, copies side by side; as many copies as the shelf needs, five at most
    lack = [i for i in random.sample(pool, len(pool)) for _ in range(most - 1)]
    while lack and sum(THK[i] * c for i, c in n_.items()) < room: n_[lack.pop()] += 1
    order = [i for i in pool for _ in range(n_[i])]
    for i in order:
        if seen.get(i, 0) >= most: continue
        if x + THK[i] > (x0 + (x1 - x0) * fill if fill == 1 else min(x0 + (x1 - x0) * fill, x1 - .118)) - .004: break      # what leans over needs room to lean
        seen[i] = seen.get(i, 0) + 1
        stock.append(((x + THK[i] / 2, y + SL / 2 + random.uniform(-.005, .005), z), (0, 0, math.radians(rz)), random.uniform(.994, 1.0), i))
        x += THK[i] + random.uniform(.0001, .0005)                 # packed tight: no cover art visible between spines
    if fill < 1 and x1 - x > .112:       # last few lean over
        for k in range(3):
            i = random.choice([i for f in fams for i in BY_GENRE[f]]); a = math.radians(8 + len(stock) * 7 % 30 / 10) if k == 0 else a; h = THK[i] / 2; bx = x + SL * math.sin(a) + h / math.cos(a) + .0006 if k == 0 else bx + h / math.cos(a) + .0004      # the top edge rests against the last upright sleeve, the others lie on the first
            stock.append(((bx, y + SL / 2, z + h * math.sin(a)), (-a, 0, math.radians(90)), 1, i)); bx += h / math.cos(a)


def face_out(x, y, z, idx, lean=7, rz=0):
    POLY.append(len(stock))
    stock.append(((x, y, z), (math.radians(-lean), 0, math.radians(rz)), 1, idx))


def shown(g, x, y, z, idx, lean=7, rz=0, kind=0, price=True):
    """A sleeve on display: clear outer sleeve and price label."""
    face_out(x, y, z, idx, lean, rz)
    if price: sticker(g, x, y, z, idx, rz, lean, kind=kind)


class turned:
    """Furniture is drawn along +X facing -Y at the origin; leaving the block moves its mesh and its sleeves into place."""
    def __init__(self, g, x, y, deg, z=0): self.g, self.M, self.a = g, T(x, y, z) @ R(deg, "Z"), math.radians(deg)
    def __enter__(self): self.n, self.k = len(self.g.v), len(stock); return self.M
    def __exit__(self, *_):
        self.g.v[self.n:] = [tuple(self.M @ Vector(p)) for p in self.g.v[self.n:]]
        stock[self.k:] = [(tuple(self.M @ Vector(l)), (e[0], e[1], e[2] + self.a), s, i) for l, e, s, i in stock[self.k:]]


def door(g, name, col_, label, path, rest):
    """A leaf that really moves. `path(t)` gives (location, rotation) from closed (0) to open (1); it is stored on the object
    in 25 steps, so the clearance test, the walkthrough and the demonstration film all use the same motion."""
    ob = g.obj(name, col_); ob["door"], ob["rest"] = label, rest
    ob["sweep"] = json.dumps([[round(v, 5) for q in path(k / 24) for v in q] for k in range(25)])
    ob.location, ob.rotation_euler = path(rest); return ob


M_yz = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))                          # (a, b, h) -> (x=h, y=a, z=b)
M_xz = lambda y1: Matrix(((1, 0, 0, 0), (0, 0, -1, y1), (0, 1, 0, 0), (0, 0, 0, 1)))      # (a, b, h) -> (x=a, y=y1-h, z=b)


# ================================================================== reusable props


def turntable(name, c, M, body="pale", art=0, rec=True, spin=5, playing=True):
    g = G(seed(name))
    g.box((0, 0, .055), (.45, .36, .07), body, .006); g.box((0, 0, .016), (.42, .33, .014), "black", .003)
    for x in (-.17, .17):
        for y in (-.13, .13):
            g.cyl((x, y, 0), .022, .02, "steel", 16)
    g.box((0, 0, .091), (.438, .348, .004), "black" if body != "black" else "steel", .001)
    g.cyl((-.05, 0, .093), .156, .006, "black", 64)
    g.cyl((.165, .10, .092), .036, .02, "steel", 28); g.cyl((.165, .10, .11), .017, .035, "black", 20)
    piv, tip = Vector((.165, .10)), Vector((-.003, -.088)) if playing else Vector((.180, -.151))                                    # effective length 25 cm, needle over the groove
    d_ = (tip - piv).normalized(); n_ = Vector((-d_.y, d_.x)); L_ = (tip - piv).length; at = lambda f, o=0: tuple(piv + d_ * L_ * f + n_ * o)
    A_ = R(math.degrees(math.atan2(d_.y, d_.x)), "Z")
    g.tube([(*at(q / 20, .0085 * math.sin(math.pi * max(0, (q - 6) / 11)) ** 2 if 6 < q < 17 else 0), .140 - .0088 * q / 20) for q in range(-5, 18)], .0040, "steel", 14)      # gentle S, tangent to the groove
    g.lathe([(1e-4, -.017), (.0135, -.017), (.0155, -.015), (.0155, .015), (.0135, .017), (1e-4, .017)], "iron", T(*at(-.19), .1417) @ A_ @ R(90, "Y"), 32); g.lathe([(.0157, -.004), (.0160, -.003), (.0160, .003), (.0157, .004)], "steel", T(*at(-.19), .1417) @ A_ @ R(90, "Y"), 32)      # counterweight on the axis of the arm
    [g.box((*at(0, s * .0115), .138), (.012, .004, .026), "iron", .0015, A_) for s in (-1, 1)]; g.cyl((*at(0), .121), .0135, .008, "iron", 24)
    g.box((*at(.865), .1323), (.012, .0100, .0100), "iron", .003, A_)                                                    # headshell collar
    H_ = T(*at(.975), 0) @ A_
    g.prism([(-.022, -.0055), (.012, -.0085), (.018, -.0050), (.018, .0050), (.012, .0085), (-.022, .0055)], .0026, "black", H_ @ T(0, 0, .1290))
    g.box(H_ @ Vector((.002, 0, .1248)), (.022, .0150, .0080), "terra_gloss", .0012, A_); g.tube([H_ @ Vector((.004, 0, .1212)), H_ @ Vector((.0145, 0, .1187))], .00045, "steel", 8); g.cyl(tuple(H_ @ Vector((.0143, 0, .1176))), .00015, .0014, "cream", 8, .0001, r2=.0004); g.tube([H_ @ Vector((.006, .008, .1305)), H_ @ Vector((.010, .017, .1320)), H_ @ Vector((.017, .021, .1340))], .0010, "steel", 8)
    for q in (-.004, .004): g.cyl(tuple(H_ @ Vector((.003, q, .1315))), .0013, .0010, "steel", 10)
    g.cyl((-.185, -.145, .093), .015, .01, "steel", 18); g.box((.195, -.08, .096), (.018, .10, .006), "steel", .001)
    base = g.obj(name, c, M)
    p = G(3)
    p.cyl((0, 0, .099), .150, .013, "steel", 72); p.lathe([(1e-4, .1125), (.147, .1125), (.147, .1155), (1e-4, .1155)], "rubber", None, 64)
    if rec:
        p.lathe([(.05, .1185), (.052, .1175), (.147, .1175), (.1505, .1172), (.1505, .1160), (.004, .1160)], "vinyl", None, 96)
        p.disc_uv(.0505, *((0, 0, 1, 1), f"hero{art[1]}_centre") if isinstance(art, tuple) and art[1] in HERO else (label_uv(0 if isinstance(art, tuple) else art), "label"), T(0, 0, .1187)); p.cyl((0, 0, .1187), .0035, .008, "steel", 12)
    pl = p.obj(name + "_Platter", C_ANIM, T(-.05, 0, 0), base)
    pl["spin_turns"] = spin
    return base


def speaker(g, M, s=1.0, body="pale", flip=1):
    """flip=-1 mirrors the baffle, so a pair has its tweeters towards the middle."""
    def B(c, z, m, b=.006): g.box(M @ Vector((c[0] * s, c[1] * s, c[2] * s)), tuple(v * s for v in z), m, b, M.to_3x3().to_4x4())
    B((0, .02, .40), (.42, .36, .76), body); B((0, -.158, .40), (.385, .012, .725), "black", .003)
    for x in (-.16, .16):
        for y in (-.1, .14):
            B((x, y, .01), (.05, .05, .02), "rubber", .002)
    F = lambda x, z: M @ T(x * s * flip, -.166 * s, z * s) @ R(90, "X") @ Matrix.Scale(s, 4)
    def driver(x, z, r, cone, cap, ring):
        F_ = F(x, z)
        d = .012 + r * .13                                       # trim depth, so the cone sits inside a real recess
        g.lathe([(r * 1.10, 0), (r * 1.10, d - .003), (r * 1.08, d), (r * 1.02, d), (r * 1.0, d - .004)], ring, F_, 56)
        g.lathe([(r * 1.0, d - .004), (r * .96, d + .003), (r * .89, d + .002), (r * .84, d - .006)], "rubber", F_, 56)
        g.lathe([(r * .84, d - .006), (r * .60, d * .52), (r * .30, .004)], cone, F_, 56)
        g.lathe([(r * .33, .005), (r * .29, r * .07 + .004), (r * .16, r * .12 + .004), (1e-4, r * .14 + .004)], cap, F_, 36)
        for k in range(6):
            a_ = TAU * k / 6 + .3
            g.cyl(tuple(M @ Vector(((x * flip + r * 1.055 * math.cos(a_)) * s, -(.166 + d) * s, (z + r * 1.055 * math.sin(a_)) * s))), .0042 * s, .004 * s, "iron", 8, axis="Y")
    driver(0, .235, .142, "cone", "rubber", "iron")
    driver(-.085, .535, .068, "cone", "brass", "iron")
    g.lathe([(.055, 0), (.055, .016), (.050, .018), (.026, .004), (.017, .002)], "steel", F(.10, .60), 32); g.lathe([(.017, .002), (.012, .012), (1e-4, .016)], "brass", F(.10, .60), 24)
    g.lathe([(.040, 0), (.040, .010), (.036, .012), (.028, .001)], "iron", F(.10, .47), 28); g.lathe([(.028, .001), (1e-4, .001)], "slot", F(.10, .47), 28)


def stool(g, M, seat="pale", h=.64):
    """Turned seat, splayed legs, brass foot ring. h = seat height."""
    d = h - .485
    g.lathe([(1e-4, .455 + d), (.10, .452 + d), (.155, .46 + d), (.165, .472 + d), (.16, .485 + d), (.10, .478 + d), (1e-4, .474 + d)], seat, M, 40)
    if seat.startswith("velvet"): g.lathe([(.1665, .462 + d), (.1690, .466 + d), (.1690, .474 + d), (.1665, .478 + d)], "brass", M, 40)
    for k in range(4):
        a = math.radians(45 + k * 90)
        g.tube([(.11 * math.cos(a), .11 * math.sin(a), .458 + d), (.185 * math.cos(a), .185 * math.sin(a), 0)], .0125, "mid", 10, M)
    zr = .16 + d * .6
    rr = .185 - .075 * zr / (.458 + d) + .004
    g.tube([(rr * math.cos(TAU * i / 32), rr * math.sin(TAU * i / 32), zr) for i in range(32)], .007, "brass", 8, M, closed=True)


def headphones(g, M):
    g.tube([(.082 * math.cos(math.radians(a)), 0, .095 * math.sin(math.radians(a))) for a in range(-8, 189, 12)], .0065, "black", 8, M)
    g.tube([(.076 * math.cos(math.radians(a)), 0, .089 * math.sin(math.radians(a))) for a in range(40, 141, 10)], .011, "mid", 8, M)
    for s in (-1, 1):
        P = M @ T(s * .078, 0, -.03) @ R(90 * s, "Y")
        g.lathe([(1e-4, .018), (.030, .018), (.038, .010), (.038, -.004), (.034, -.022), (.018, -.024), (.016, -.012), (1e-4, -.012)], "black", P, 28)
        g.lathe([(1e-4, .0195), (.022, .0195), (.024, .0175)], "terra_gloss", P, 24)


def mug(g, x, y, z, mat):
    g.lathe([(1e-4, .004), (.034, .004), (.038, .01), (.038, .088), (.034, .088), (.033, .02), (1e-4, .018)], mat, T(x, y, z), 28); g.lathe([(1e-4, .058), (.034, .058)], "dark", T(x, y, z), 24)
    g.tube([(x + .035 + .028 * math.sin(math.radians(q)), y, z + .049 + .025 * math.cos(math.radians(q))) for q in range(0, 181, 15)], .0048, mat, 10)


DRINKS = [("cream", "terra_gloss", "TWO STAIRS", "whisky"), ("ink", "brass", "NEEDLE", "single still"), ("paper", "ink", "雨宿り", "純米"), ("yellow", "ink", "YUZU", "柚子酒"), ("terra_gloss", "cream", "梅酒", "UMESHU"), ("sage_gloss", "cream", "FERN", "gin")]
SHAPES = [([(1e-4, 0), (.030, 0), (.034, .02), (.034, .58), (.028, .68), (.013, .78), (.012, .95)], .034), ([(1e-4, 0), (.036, 0), (.040, .02), (.040, .56), (.036, .61), (.015, .67), (.014, .84)], .040),
          ([(1e-4, 0), (.028, 0), (.031, .02), (.031, .50), (.026, .62), (.012, .76), (.0115, .95)], .031), ([(1e-4, 0), (.032, 0), (.041, .06), (.042, .36), (.030, .56), (.014, .66), (.013, .88)], .042)]


def bottle(g, x, y, z, h, mat, tag=None):
    """Glass with something in it: shell, liquid to a level, stopper or cap, printed label facing -Y, a regular's name tag."""
    k = g.rnd.randrange(6); prof, r = SHAPES[(1, 3, 2, 0, 3, 0)[k]] if mat != "wine" else SHAPES[0]; mat = "bottle" if mat == "wine" else mat; M = T(x, y, z) @ R(g.rnd.uniform(9, 27), "Z")
    bg, fg, nm, kind = DRINKS[k]; lv = g.rnd.uniform(.22, .56)
    g.lathe([(q, v * h) for q, v in prof], mat, M, 26)
    inner = [(max(1e-4, q - .0028), max(.004, v * h)) for q, v in prof if v < lv]; q0 = next(a[0] + (b_[0] - a[0]) * (lv - a[1]) / (b_[1] - a[1]) for a, b_ in zip(prof, prof[1:]) if a[1] <= lv <= b_[1]) - .0028
    g.lathe(inner + [(q0, lv * h), (1e-4, lv * h)], {"amber": "liquor", "bottle": "liquor2", "clear": "liquor3", "smoke": "liquor"}[mat], M, 22)
    rn, zt = prof[-1][0], prof[-1][1] * h
    if k in (0, 5): g.lathe([(rn - .001, zt - .002), (rn + .004, zt), (rn + .004, zt + .022), (rn + .001, zt + .025), (1e-4, zt + .025)], "walnut", M, 18)
    else: g.lathe([(rn + .0006, zt - .022), (rn + .0020, zt - .022), (rn + .0020, zt + .003), (1e-4, zt + .003)], ["brass", "ink", "terra_gloss"][k % 3], M, 18)
    z0, z1 = (.10, .34) if r > .041 else (.12, .47); g.lathe([(r + .0006, z0 * h), (r + .0006, z1 * h)], bg, M, 16, 205, 335); g.lathe([(r + .0010, (z0 + .02) * h), (r + .0010, (z0 + .035) * h)], fg, M, 14, 212, 328)
    F_ = lambda v: M @ T(0, -r - .0004, v * h) @ FACE_FRONT
    g.text(nm, .013, fg if fg != "brass" else "yellow", F_(z0 + (z1 - z0) * .60), .0003, bold=.012, fit=r * 1.25, wrap=r + .001); g.text(kind, .007, fg if fg != "brass" else "cream", F_(z0 + (z1 - z0) * .34), .0003, fit=r * 1.0, wrap=r + .001)
    if tag:                                           # bottle kept for a regular
        Mt = M @ T(.004, -max([q for q, v in prof if abs(v - .60) * h < .035] or [r]) - .0065, .60 * h) @ R(-6, "X") @ R(g.rnd.uniform(-10, 10), "Y"); g.box(Mt.translation, (.030, .0012, .042), "kraft", 0, Mt.to_3x3().to_4x4()); g.text(tag, .013, "ink", Mt @ T(0, -.0010, -.004) @ FACE_FRONT, .0002, bold=.006, fit=.023)
        g.tube([Mt @ Vector((0, 0, .020)), M @ Vector((.006, -rn - .004, .70 * h)), M @ Vector((0, rn + .002, .73 * h))], .0007, "cream", 5)


def vu_face(g, M, w, h, v=12):
    """Needle meter, drawn in the XY plane of M: lit face, scale with a red end, needle, printed name."""
    n_ = [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)]; g.add(n_, [[0, 1, 2, 3]], "meter", M, None, False)
    cy, R0_ = -h * .62, h * .98; at = lambda a, q: (q * math.sin(math.radians(a)) * min(1.0, w / h * .62), cy + q * math.cos(math.radians(a)), .0006)
    g.tube([at(a, R0_) for a in range(-42, 22, 4)], h * .008, "ink", 5, M); g.tube([at(a, R0_) for a in range(20, 45, 4)], h * .020, "terra", 5, M)
    for k in range(9): a = -42 + k * 10.5; g.tube([at(a, R0_), at(a, R0_ * (1.14 if k % 2 == 0 else 1.08))], h * .009, "ink" if a < 20 else "terra", 5, M)
    g.tube([at(v, R0_ * .52), at(v, R0_ * 1.06)], h * .011, "ink", 6, M); g.text("VU", h * .17, "ink", M @ T(0, -h * .16, .0006), .0002, bold=.01)


def cable(g, pts, r=.004, mat="black"):
    P = [Vector(p) for p in pts]
    out = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for k in range(8):
            t = k / 8
            out.append(.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    g.tube(out + [P[-1]], r, mat, 10)


def plant(g, M, h=.5, n=22, mat="leaf", pot="clay_pot", spread=.5, pr=.11):
    g.lathe([(1e-4, 0), (pr * .72, 0), (pr, pr * 1.7), (pr * 1.08, pr * 1.7), (pr * 1.08, pr * 1.95), (pr * .95, pr * 1.95), (pr * .9, pr * 1.7), (1e-4, pr * 1.7)], pot, M, 28)
    rnd = g.rnd
    for k in range(n):
        a, l, lean = rnd.uniform(0, TAU), h * rnd.uniform(.6, 1.05), rnd.uniform(.12, spread)
        w = .022 + .03 * rnd.random()
        pts, fs = [], []
        for i in range(7):
            t = i / 6
            r = lean * l * t * t * 1.5; z = pr * 1.7 + l * t * (1 - .25 * lean * t)
            ww = w * math.sin(math.pi * min(1, t * .9 + .1)) ** .7
            c, s = math.cos(a), math.sin(a)
            pts += [(c * r - s * ww, s * r + c * ww, z), (c * r, s * r, z - .006), (c * r + s * ww, s * r - c * ww, z)]
        for i in range(6):
            fs += [[i * 3, i * 3 + 1, i * 3 + 4, i * 3 + 3], [i * 3 + 1, i * 3 + 2, i * 3 + 5, i * 3 + 4]]
        g.add(pts, fs, mat, M, None, True)


def plate(g, x, y, z, en, jp, w=.25):
    """Enamel genre plate on the front of a bay."""
    g.box((x, y, z), (w, .005, .052), "cream", .002); g.text(en, .020, "ink", T(x, y - .0028, z + .009) @ FACE_FRONT, .0008, bold=.012, fit=w - .04); g.text(jp, .015, "terra", T(x, y - .0028, z - .014) @ FACE_FRONT, .0008, bold=.006, fit=w - .04)


def price_card(g, x, y, z, k, a=0, M=None, w=.125):
    """Handwritten card on a thin card holder, base at (x, y, z)."""
    h = w * 300 / 460
    M = (M or T(x, y, z) @ R(-9, "X")) @ R(a, "Y") @ T(0, 0, h / 2)
    g.quad_uv(w, h, sheet_uv("cards", k, .01), "print", M @ T(0, -.0009, 0) @ FACE_FRONT); g.box(M.translation, (w, .0012, h), "paper", 0, M.to_3x3().to_4x4())


def framed(g, M, k, w=.42):
    """Poster in a thin timber frame, hung just off the wall."""
    h = w * 1.4142
    g.quad_uv(w, h, poster_uv(k), "print", M @ T(0, 0, .010))
    rm = M.to_3x3().to_4x4()
    for cx, cy, sx, sy in ((0, h / 2 + .008, w + .032, .016), (0, -h / 2 - .008, w + .032, .016), (-w / 2 - .008, 0, .016, h), (w / 2 + .008, 0, .016, h)): g.box(M @ Vector((cx, cy, .008)), (sx, sy, .020), "dark", .002, rm)


def pendant(name, x, y, z, ztop, r=.15, mat="sage_gloss", col=None):
    g = G(5)
    L = ztop - z
    g.tube([(0, 0, 0), (0, 0, -L)], .0035, "black", 6); g.cyl((0, 0, -.03), .035, .03, "black", 20)
    dome = [(.034 + (r - .034) * math.sin(math.radians(q)), -L - .075 + .128 * math.cos(math.radians(q)) ** .85) for q in range(0, 91, 6)]; dome[-1] = (r, -L - .075)                 # one drawn curve from the neck to the rim
    g.lathe([(.018, -L + .112), (.024, -L + .108), (.027, -L + .072), (.034, -L + .056)] + dome + [(r + .0022, -L - .0775), (r - .0008, -L - .0795)] + [(max(.02, a - .0035), b - .0035) for a, b in dome[::-1]], mat, None, 72)
    g.lathe([(max(1e-4, .045 * math.sin(q)), -L - .073 - .045 * math.cos(q)) for q in (math.radians(v) for v in range(0, 150, 9))] + [(.017, -L - .020), (.015, -L + .02)], "lamp", None, 40)
    return g.obj(name, col or C_ANIM, T(x, y, ztop))


def upholstery(g, M, w, d, h, mat, r=.045, crown=.014, m=48):
    """Boxed seat cushion: rounded-rectangle rings lofted over a rolled edge to a crowned face, with a welt round both seams."""
    def ring(ins, z, t=1.0):
        a, b, c = w / 2 - ins, d / 2 - ins, max(.004, r - ins * .5); out = []
        for k in range(m):
            q = 2 * math.pi * (k + .5) / m; cx, cy = math.copysign(a - c, math.cos(q)), math.copysign(b - c, math.sin(q))
            out.append(((cx + c * math.cos(q)) * t, (cy + c * math.sin(q)) * t, z))
        return out
    e = min(.030, h * .3); prof = [(e * (1 - math.sin(q)), e * (1 - math.cos(q))) for q in (math.radians(x) for x in range(0, 91, 18))]   # (inset, height) round the lower roll
    top = lambda t: crown * (1 - t * t)
    R_ = [ring(e, -top(t), t) for t in (.15, .4, .65, .85)] + [ring(i, z) for i, z in prof] + [ring(i, h - z) for i, z in reversed(prof)] + [ring(e, h + top(t), t) for t in (.85, .65, .4, .15)]
    vs = [v for q in R_ for v in q]; n = len(R_)
    fs = [[a * m + k, a * m + (k + 1) % m, (a + 1) * m + (k + 1) % m, (a + 1) * m + k] for a in range(n - 1) for k in range(m)] + [list(range(m))[::-1], [(n - 1) * m + k for k in range(m)]]
    g.add(vs, fs, mat, M)
    for z in (e * .55, h - e * .55): g.tube(ring(e * .10 - .0015, z), .0032, mat, 6, M, closed=True)


def hung(g, M, prof, mat, folds=7, amp=.016, flat=.42, n=72):
    """Cloth hanging from a hook: flattened rings [(half width, z)] whose folds deepen towards the hem."""
    z0, z1 = prof[0][1], prof[-1][1]; vs = []
    for r, z in prof:
        k = (z0 - z) / (z0 - z1)
        for j in range(n):
            a = TAU * j / n; q = r + amp * k ** .8 * (math.sin(a * folds + 3 * k) + .5 * math.sin(a * (folds * 2 - 3) + 1.3)); vs.append((q * math.cos(a), max(-.030, q * flat * math.sin(a)) if math.sin(a) < 0 else q * flat * math.sin(a), z))
    g.add(vs, [[j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n] for j in range(len(prof) - 1) for i in range(n)], mat, M)


def garment(g, M, mat, L_=.72, w=.200, kind="coat", hook=True):
    """A coat or jacket on a hanger, front towards -Y, hook at the origin: body with folds, collar, sleeves that hang and crease at the elbow, button line, pockets."""
    rnd = g.rnd; ph = rnd.uniform(0, TAU); n = 64; rows = []; Z0 = -.105
    prof = [(.045, .034, 0), (.095, .044, -.010), (.150, .054, -.032), (w - .010, .058, -.062), (w * .985, .068, -.13), (w * .93, .080, -.26), (w * .90, .082, -.40), (w * .97, .092, -.40 - (L_ - .40) * .5), (w * 1.05, .102, -L_)]
    for j, (a, b, z) in enumerate(prof):
        k = max(0, (-z - .06) / (L_ - .06)); ring = []
        for i in range(n):
            q = TAU * i / n; f = 1 + k * (.034 * math.sin(6 * q + ph + .8 * k) + .022 * math.sin(11 * q + ph * 2)); ring.append((a * f * math.cos(q), b * (f + .6 * (f - 1)) * math.sin(q) * (.92 if math.sin(q) > 0 else 1), Z0 + z + (.010 * math.cos(2 * q) if j in (1, 2, 3) else 0)))
        rows.append(ring)
    g.add([p for r in rows for p in r], [[j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n] for j in range(len(rows) - 1) for i in range(n)] + [list(range(n))], mat, M)
    for s in (-1, 1):                                                 # sleeves: from the shoulder point, a little forward, a break at the elbow, cuff
        e = rnd.uniform(-.012, .012); path = soft([(s * (w - .045), .004, Z0 - .056), (s * (w + .010), .0, Z0 - .105), (s * (w + .040), -.004, Z0 - .20), (s * (w + .046 + e), -.012, Z0 - .33), (s * (w + .038), -.030 - e, Z0 - .45), (s * (w + .030), -.040, Z0 - .565)], 5); vs = []; m = 26
        for j, p in enumerate(path):
            t = j / (len(path) - 1); r = .058 - .016 * t + .0022 * math.sin(30 * t + ph) * max(0, 1 - abs(t - .52) / .16) + .0007 * math.sin(17 * t + ph)
            vs += [(p.x + r * .80 * math.cos(TAU * i / m) * (1 + .05 * math.sin(3 * TAU * i / m + 5 * t)), p.y + r * 1.08 * math.sin(TAU * i / m), p.z + (.018 * s * math.cos(TAU * i / m) * (1 - t) ** 2)) for i in range(m)]
        g.add(vs, [[j * m + i, (j + 1) * m + i, (j + 1) * m + (i + 1) % m, j * m + (i + 1) % m][::1] for j in range(len(path) - 1) for i in range(m)] + [[(len(path) - 1) * m + i for i in range(m)], list(range(m))[::-1]], mat, M)
        p = path[-1]; g.lathe([(.043, -.004), (.0455, 0), (.0455, .030), (.043, .034)], mat, M @ T(p.x, p.y, p.z + .004) @ Matrix.Diagonal((.84, 1.10, 1, 1)), 26)
    c_ = [(.062 * math.cos(math.radians(q)), .040 * math.sin(math.radians(q)) + .002) for q in range(-62, 243, 12)]; vs = [(x, y, Z0 + .020 - .006 * abs(x) / .06) for x, y in c_] + [(x * 1.42, y * 1.50, Z0 - .030 - (.035 if y < -.01 else 0)) for x, y in c_]; k_ = len(c_); g.add(vs + [(x * .96, y * .96 + .001, z - .002) for x, y, z in vs], [[i, i + k_, i + k_ + 1, i + 1] for i in range(k_ - 1)] + [[2 * k_ + i, 2 * k_ + i + 1, 3 * k_ + i + 1, 3 * k_ + i] for i in range(k_ - 1)], mat, M)      # turned-down collar
    g.tube([M @ Vector(q) for q in ((.004, -.057, Z0 - .050), (.006, -.073, Z0 - .15), (.004, -.090, Z0 - .30), (.006, -.094, Z0 - .45), (.004, -.108, Z0 - L_ + .01))], .0022, "ink" if mat not in ("ink", "coat") else "char", 6)
    for k in range(4 if kind == "coat" else 5): z = Z0 - .15 - k * (L_ - .26) / 4; g.cyl(tuple(M @ Vector((-.016, -.078 - .030 * k / 4, z))), .0085, .006, "walnut" if mat != "brick" else "ink", 14, axis="X" if abs(M.to_3x3()[0][1]) > .5 else "Y")
    for s in (-1, 1): g.box(M @ Vector((s * w * .52, -.083, Z0 - L_ * .66)), (.105, .010, .030), mat, .003, M.to_3x3().to_4x4())
    if hook: g.tube([M @ Vector(q) for q in ((0, 0, Z0 + .02), (0, 0, -.040), (0, .012, -.022), (0, .018, -.002), (0, .008, .014), (0, -.006, .010))], .0022, "steel", 8); g.tube([M @ Vector((-w + .05, 0, Z0 - .052)), M @ Vector((0, 0, Z0 + .012)), M @ Vector((w - .05, 0, Z0 - .052))], .0075, "walnut", 10)


def drum_kit(g, MK):
    """Four-piece jazz kit; the drummer sits at +Y."""
    BD = MK @ T(0, .19, .245) @ R(90, "X")                                              # bass drum: wood hoops, claws, coated head
    g.lathe([(.228, 0), (.228, .38)], "drum", BD, 56)
    for z0, z1 in ((-.004, .036), (.344, .384)):
        g.lathe([(.229, z0), (.246, z0), (.248, z0 + .004), (.248, z1 - .004), (.246, z1), (.229, z1)], "mid", BD, 56)
    g.lathe([(1e-4, .371), (.200, .372), (.226, .369), (.231, .374)], "skin", BD, 56)
    for k in range(8):
        a_ = TAU * (k + .5) / 8
        ca, sa = math.cos(a_), math.sin(a_)
        g.tube([(.255 * ca, .255 * sa, .10), (.255 * ca, .255 * sa, .372)], .0045, "steel", 8, BD); g.tube([(.255 * ca, .255 * sa, .376), (.236 * ca, .236 * sa, .388)], .006, "steel", 8, BD)
        g.tube([(.236 * ca, .236 * sa, .15), (.236 * ca, .236 * sa, .23)], .011, "steel", 10, BD)
    g.logo("B", .23, "ink", MK @ T(0, -.183, .245) @ FACE_FRONT, .002)
    def drum(x, y, z, r, h, tilt=0):
        """Shell, chrome hoops top and bottom, coated head inside the rim, six lugs with tension rods."""
        M = MK @ T(x, y, z) @ R(tilt, "X")
        g.lathe([(r, .006), (r, h - .006)], "drum", M, 44)
        g.lathe([(1e-4, h - .004), (r * .93, h - .004), (r * .985, h - .007)], "skin", M, 44)
        for z0, z1 in ((h - .022, h + .008), (-.004, .020)):
            g.lathe([(r * 1.004, z0), (r + .013, z0), (r + .013, z0 + .004), (r + .008, z0 + .007), (r + .008, z1 - .003), (r + .011, z1), (r + .003, z1), (r + .002, z0 + .006)], "steel", M, 44)
        for k in range(6):
            a_ = TAU * k / 6 + .25
            ca, sa = (r + .010) * math.cos(a_), (r + .010) * math.sin(a_)
            g.tube([(ca, sa, .004), (ca, sa, h + .004)], .0032, "steel", 6, M); g.tube([(ca * .985, sa * .985, h * .36), (ca * .985, sa * .985, h * .64)], .0085, "steel", 10, M)


    def tripod(x, y, r, h, top):
        """Folding stand: three legs, collar, stem up to `top`."""
        for k in range(3):
            a = TAU * k / 3 + .5
            g.tube([(x, y, h), (x + r * math.cos(a), y + r * math.sin(a), .006)], .007, "steel", 6, MK); g.tube([(x, y, h * .35), (x + r * .55 * math.cos(a), y + r * .55 * math.sin(a), h * .46)], .0045, "steel", 6, MK); g.cyl(tuple(MK @ Vector((x + r * math.cos(a), y + r * math.sin(a), 0))), .011, .014, "rubber", 10)
        g.tube([(x, y, .03), (x, y, top)], .009, "steel", 10, MK); g.cyl(tuple(MK @ Vector((x, y, h - .015))), .016, .03, "steel", 14)


    TOMS, SNX, SNY = ((.075, .015, .53, .1525, .20, 13), (-.45, .35, .235, .178, .356, 0)), .27, .33       # drummer sits at +Y: snare and hi-hat at their left hand (+X), floor tom at their right
    for q in TOMS: drum(*q)
    drum(SNX, SNY, .46, .175, .13, -4)
    g.cyl(tuple(MK @ Vector((0, .055, .470))), .026, .012, "steel", 18); g.tube([(0, .055, .47), (0, .055, .63)], .011, "steel", 12, MK)      # tom post on the bass drum, one arm to each tom
    g.tube([(0, .055, .600), (.012, .100, .612), (.030, .150, .612), (.050, .158, .625)], .008, "steel", 12, MK)
    for k in range(3): a = TAU * k / 3 + .9; ca, sa = math.cos(a), math.sin(a); g.tube([(-.45 + .200 * ca, .35 + .200 * sa, .50), (-.45 + .200 * ca, .35 + .200 * sa, .10), (-.45 + .222 * ca, .35 + .222 * sa, .010)], .0055, "steel", 10, MK); g.box(MK @ Vector((-.45 + .190 * ca, .35 + .190 * sa, .40)), (.030, .030, .045), "steel", .004, MK.to_3x3().to_4x4() @ R(math.degrees(a), "Z")); g.cyl(tuple(MK @ Vector((-.45 + .222 * ca, .35 + .222 * sa, 0))), .012, .020, "rubber", 14)

    for s in (-1, 1): g.tube([(s * .225, -.10, .20), (s * .315, -.20, .006)], .007, "steel", 8, MK)      # spurs
    tripod(SNX, SNY, .20, .24, .42)                                                    # snare stand: basket with three arms
    for k in range(3): a = TAU * k / 3 + .2; g.tube([(SNX, SNY, .415), (SNX + .17 * math.cos(a), SNY + .17 * math.sin(a), .445), (SNX + .192 * math.cos(a), SNY + .192 * math.sin(a), .475)], .006, "steel", 8, MK)
    g.box(MK @ Vector((0, .335, .030)), (.085, .25, .010), "steel", .003, MK.to_3x3().to_4x4() @ R(9, "X")); g.tube([(-.055, .215, .01), (-.055, .215, .15), (.055, .215, .15), (.055, .215, .01)], .006, "steel", 8, MK); g.tube([(0, .215, .15), (0, .200, .27)], .004, "steel", 8, MK); g.lathe([(1e-4, -.016), (.022, -.016), (.022, .016), (1e-4, .016)], "cream", MK @ T(0, .200, .275) @ R(90, "X"), 20)       # kick pedal
    def cymbal(x, y, z, r, tx=9, ty=-6, flip=1):
        g.lathe([(1e-4, .024 * flip), (.022, .021 * flip), (.036, .010 * flip), (r * .5, .004 * flip), (r, -.012 * flip), (r - .001, -.015 * flip), (r * .5, .001 * flip), (1e-4, .008 * flip)][::flip], "brass", MK @ T(x, y, z) @ R(tx, "X") @ R(ty, "Y"), 56)
        if flip > 0: g.cyl(tuple(MK @ Vector((x, y, z + .020))), .014, .008, "black", 14); g.cyl(tuple(MK @ Vector((x, y, z + .028))), .006, .022, "steel", 10)


    for x, y, z, r, tx, ty in ((.60, -.10, .98, .20, 10, 8), (-.44, -.03, .95, .254, 9, -7)): tripod(x, y, .19, .26, z); cymbal(x, y, z, r, tx, ty)      # crash left, ride right
    HHX, HHY = .68, .30
    tripod(HHX, HHY, .17, .24, .93); cymbal(HHX, HHY, .790, .178, 0, 0); cymbal(HHX, HHY, .772, .178, 0, 0, -1)                                      # closed pair of hats, clutch and pedal
    g.cyl(tuple(MK @ Vector((HHX, HHY, .815))), .012, .03, "steel", 12); g.box(MK @ Vector((HHX - .01, HHY + .15, .028)), (.080, .22, .010), "steel", .003, MK.to_3x3().to_4x4() @ R(9, "X"))
    g.lathe([(1e-4, .47), (.13, .47), (.155, .455), (.158, .43), (.145, .405), (1e-4, .40)], "velvet", MK @ T(0, .70, 0), 36); tripod(0, .70, .19, .22, .41)               # drummer's stool


def amp(g, M, w, h, d, cloth, n=1):
    Rm = M.to_3x3().to_4x4()
    B = lambda c, s, m, b=.008: g.box(M @ Vector(c), s, m, b, Rm)
    B((0, 0, h / 2), (w, d, h), "black", .014); B((0, -d / 2 - .001, h / 2 - .03), (w - .05, .008, h - .12), cloth, .003); B((0, -d / 2 - .001, h - .035), (w - .05, .006, .035), "steel", .002)
    for k in range(6):
        g.cyl(tuple(M @ Vector((-w / 2 + .08 + k * .055, -d / 2 - .001, h - .035))), .010, .014, "cream", 12, axis="Y")
    B((w / 2 - .06, -d / 2 - .005, h - .035), (.012, .006, .012), "led", 0)
    g.tube([M @ Vector((-w * .22, 0, h)), M @ Vector((-w * .18, 0, h + .025)), M @ Vector((w * .18, 0, h + .025)), M @ Vector((w * .22, 0, h))], .009, "black", 8)


def upright_bass(g, M):
    """3/4 double bass: carved outline, arched front and back, ribs, neck, scroll, bridge, strings, end pin, stand."""
    H = ([(0, .02), (.03, .17), (.10, .275), (.20, .316), (.30, .316), (.38, .288), (.435, .264), (.465, .283)],                          # lower bout, up to the sharp corner
         [(.465, .283), (.485, .224), (.52, .194), (.57, .183), (.63, .192), (.672, .213), (.702, .252)],                                 # waist between the four corners
         [(.702, .252), (.726, .237), (.77, .248), (.84, .262), (.91, .250), (.98, .200), (1.04, .118), (1.09, .045)])                    # upper bout and the sloping shoulders
    out = []
    for S_ in H:
        n = len(S_); tan = [(S_[min(i + 1, n - 1)][1] - S_[max(i - 1, 0)][1]) / (S_[min(i + 1, n - 1)][0] - S_[max(i - 1, 0)][0]) for i in range(n)]
        for i, ((a, u), (b, v)) in enumerate(zip(S_, S_[1:])):
            for q in range(5): d = b - a; k = q / 5; out.append((max(.012, u * (2 * k ** 3 - 3 * k * k + 1) + tan[i] * d * (k ** 3 - 2 * k * k + k) + v * (3 * k * k - 2 * k ** 3) + tan[i + 1] * d * (k ** 3 - k * k)), a + d * k))
    out.append((H[2][-1][1], H[2][-1][0])); loop = out + [(-x, z) for x, z in out[::-1]]
    K = [(1.0, 0), (.985, .006), (.93, .016), (.80, .030), (.55, .042), (.25, .048), (.02, .049)]
    cz = .42
    for s in (-1, 1):
        vs, fs, L_ = [], [], len(loop)
        for k, b in K: vs += [(x * k, s * (.085 + b), cz + (z - cz) * k) for x, z in loop]
        for j in range(len(K) - 1):
            for i in range(L_):
                i2 = (i + 1) % L_; f = [j * L_ + i, j * L_ + i2, (j + 1) * L_ + i2, (j + 1) * L_ + i]
                fs.append(f if s < 0 else f[::-1])
        g.add([(x, y, z) for x, y, z in vs], fs, "varnish", M)
    L_ = len(loop); vs = [(x * .985, y, z) for y in (-.086, .086) for x, z in loop]
    g.add(vs, [[L_ + i, L_ + (i + 1) % L_, (i + 1) % L_, i] for i in range(L_)], "varnish", M)
    g.tube([Vector((x * 1.0, -.085, z)) for x, z in loop], .006, "dark", 6, M, closed=True); g.tube([Vector((x * 1.0, .085, z)) for x, z in loop], .006, "dark", 6, M, closed=True); g.tube([Vector((x * .945, -.0985, cz + (z - cz) * .945)) for x, z in loop], .0016, "ink", 5, M, closed=True)      # binding, and the inlaid line along the edge
    Rm = M.to_3x3().to_4x4()
    for s in (-1, 1):                                                              # f-holes
        g.tube([(s * .105, -.128, .60), (s * .085, -.131, .585), (s * .078, -.131, .54), (s * .105, -.131, .46), (s * .128, -.129, .39), (s * .118, -.128, .345), (s * .098, -.129, .352)], .0065, "slot", 6, M)
    g.box(M @ Vector((0, -.020, 1.20)), (.052, .045, .44), "varnish", .010, Rm); g.box(M @ Vector((0, -.150, 1.02)), (.058, .016, .80), "ink", .004, Rm @ R(-3, "X"))
    g.prism([(-.064, 1.395), (-.016, 1.395), (-.010, 1.47), (-.020, 1.545), (-.058, 1.552), (-.072, 1.47)], .044, "varnish", M @ T(-.022, 0, 0) @ M_yz); g.box(M @ Vector((0, -.068, 1.470)), (.020, .012, .115), "slot", .002, Rm); g.lathe([(1e-4, -.043), (.013, -.043), (.0155, -.031), (.037, -.024), (.041, -.016), (.034, 0), (.041, .016), (.037, .024), (.0155, .031), (.013, .043), (1e-4, .043)], "varnish", M @ T(0, -.044, 1.582) @ R(90, "Y"), 36)      # tapering pegbox with its slot, scroll
    for s, z in ((-1, 1.44), (1, 1.47), (-1, 1.51), (1, 1.54)): g.tube([(0, -.045, z), (s * .075, -.045, z)], .006, "brass", 8, M); g.box(M @ Vector((s * .082, -.045, z)), (.012, .030, .026), "brass", .003, Rm)
    g.prism([(-.075, 0), (-.045, 0), (-.030, .045), (.030, .045), (.045, 0), (.075, 0), (.052, .125), (-.052, .125)], .010, "pale", M @ T(0, -.130, .465) @ R(90, "X"))
    g.prism([(-.022, 0), (.022, 0), (.040, .30), (-.040, .30)], .012, "ink", M @ T(0, -.142, .10) @ R(90, "X"))
    for k in range(4):
        q = -.030 + k * .020
        g.tube([(q * .7, -.156, .39), (q, -.200, .590), (q * .55, -.150, 1.40), (q * .5, -.070, 1.47)], .0016, "steel", 5, M)
    g.tube([(0, 0, .01), (0, 0, -.13)], .006, "steel", 8, M)
    for s in (-1, 1): g.tube([(0, .11, .30), (s * .24, .02, .06), (s * .27, -.15, -.13)], .010, "iron", 8, M)
    g.tube([(0, .11, .30), (0, .13, .78), (.10, .10, .80), (.13, -.02, .80)], .010, "iron", 8, M); g.tube([(0, .13, .78), (-.10, .10, .80), (-.13, -.02, .80)], .010, "iron", 8, M)


def settee(g, M, mat):
    """Low armless two-seat bench, facing -Y."""
    Rm = M.to_3x3().to_4x4(); B = lambda c, s, m, b=.012: g.box(M @ Vector(c), s, m, b, Rm)
    B((0, .02, .185), (.90, .56, .09), "walnut")
    for x in (-.40, .40):
        for y in (-.22, .25): g.tube([M @ Vector((x, y, .15)), M @ Vector((x * 1.03, y * 1.08, 0))], .016, "walnut", 12)
    for s in (-1, 1):
        upholstery(g, M @ T(s * .2245, -.035, .232), .445, .50, .125, mat); upholstery(g, M @ T(s * .2245, .285, .365) @ R(80, "X") @ T(0, .165, 0), .445, .33, .105, mat)
    g.box(M @ Vector((0, .335, .425)), (.90, .030, .53), "walnut", .012, Rm @ R(-10, "X"))      # raked back, clear of the cushions


def bicycle(M):
    """Step-through city bike built from tubes, propped on its stand."""
    g = G(61)
    rw, bx = .30, .98
    for x in (0, bx):
        g.tube([(x + rw * math.cos(TAU * i / 56), 0, rw + rw * math.sin(TAU * i / 56)) for i in range(56)], .015, "rubber", 10, M, closed=True)
        g.tube([(x + (rw - .022) * math.cos(TAU * i / 56), 0, rw + (rw - .022) * math.sin(TAU * i / 56)) for i in range(56)], .008, "steel", 8, M, closed=True)
        g.cyl(tuple(M @ Vector((x, -.03, rw))), .02, .06, "steel", 14, axis="Y")
        for k in range(18):
            a = TAU * k / 18
            g.tube([(x, .02 * (-1) ** k, rw), (x + (rw - .025) * math.cos(a), 0, rw + (rw - .025) * math.sin(a))], .0014, "steel", 4, M)
        g.tube([(x + (rw + .03) * math.cos(a), 0, rw + (rw + .03) * math.sin(a)) for a in [math.radians(q) for q in range(20, 175, 8)]], .014, "sage_gloss", 6, M)
    F = "sage_gloss"
    bb, seat, head, headl = (.42, 0, .27), (.30, 0, .70), (.80, 0, .78), (.83, 0, .66)
    for a, b, r in ((bb, seat, .014), (seat, (0, 0, rw), .009), (bb, (0, 0, rw), .010), (bb, headl, .017), ((.355, 0, .50), head, .014), (head, headl, .018), (headl, (bx, 0, rw), .011), (seat, (.28, 0, .80), .012), (head, (.775, 0, .92), .011)):
        g.tube([a, b], r, F if b[2] < .8 else "steel", 10, M)
    g.box(M @ Vector((.27, 0, .82)), (.24, .15, .05), "mid", .02, M.to_3x3().to_4x4())
    g.tube([(.60, .26, .95), (.72, .24, .96), (.775, .08, .93), (.775, -.08, .93), (.72, -.24, .96), (.60, -.26, .95)], .010, "steel", 10, M)
    for s in (-1, 1):
        g.tube([(.60, s * .26, .95), (.70, s * .245, .96)], .015, "mid", 10, M)
    g.lathe([(.055, -.006), (.085, -.006), (.085, .006), (.055, .006)], "steel", M @ T(bb[0], -.036, bb[2]) @ R(90, "X"), 28)
    g.cyl(tuple(M @ Vector((bb[0], -.052, bb[2]))), .017, .104, "steel", 16, axis="Y"); g.lathe([(.020, -.004), (.040, -.004), (.040, .004), (.020, .004)], "steel", M @ T(0, -.036, rw) @ R(90, "X"), 20)
    for a_, b_ in (((0, -.036, rw + .039), (.42, -.036, .354)), ((0, -.036, rw - .039), (.42, -.036, .186))): g.tube([a_, b_], .0040, "iron", 6, M)      # chain
    for x_, s_, z_ in ((.50, -1, .13), (.34, 1, .41)): g.tube([(x_, s_ * .045, z_), (x_, s_ * .100, z_)], .006, "steel", 8, M)
    for s_ in (-1, 1): g.tube([(bx, s_ * .036, rw), (1.05, s_ * .150, .682)], .0045, "steel", 8, M); g.tube([(head[0], s_ * .012, head[2] - .02), (.888, s_ * .070, .764)], .0045, "steel", 8, M)      # basket stays
    g.tube([(.42, -.05, .27), (.50, -.05, .13)], .009, "steel", 8, M); g.tube([(.42, .05, .27), (.34, .05, .41)], .009, "steel", 8, M)
    g.box(M @ Vector((.50, -.095, .13)), (.09, .08, .018), "black", .004, M.to_3x3().to_4x4()); g.box(M @ Vector((.34, .095, .41)), (.09, .08, .018), "black", .004, M.to_3x3().to_4x4())
    for zz in (.68, .76, .84, .92):                         # wire basket
        k = 1 + (zz - .68) * .5
        g.tube([(1.02 + sx * .13 * k, sy * .17 * k, zz) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .004, "steel", 6, M, closed=True)
    for q in range(7):
        for s in (-1, 1):
            u = -1 + q / 3
            g.tube([(1.02 + u * .13, s * .17, .68), (1.02 + u * .146, s * .19, .92)], .0026, "steel", 4, M); g.tube([(1.02 + s * .13, u * .17, .68), (1.02 + s * .146, u * .19, .92)], .0026, "steel", 4, M)
    g.tube([(-.02, .02, .28), (-.10, .13, .0)], .009, "steel", 8, M)
    g.obj("Bicycle", C_STREET)


def gutter(g, p0, p1, r=.046, mat="iron"):
    """Open half-round gutter from the high end p0 to the outlet p1, along X, with stopped ends and hangers."""
    n, vs, fs = 12, [], []
    for q in (p0, p1):
        for rr in (r, r - .004): vs += [(q[0], q[1] + rr * math.cos(math.pi + math.pi * k / n), q[2] + rr * math.sin(math.pi + math.pi * k / n)) for k in range(n + 1)]
    m = n + 1
    for k in range(n): fs += [[k, k + 1, 2 * m + k + 1, 2 * m + k], [m + k + 1, m + k, 3 * m + k, 3 * m + k + 1]]
    fs += [[0, 2 * m, 3 * m, m], [n, m + n, 3 * m + n, 2 * m + n]]
    g.add(vs, [f[::-1] for f in fs] if p1[0] < p0[0] else fs, mat)
    for q in (p0, p1): g.prism([(r * math.cos(math.pi + math.pi * k / n), r * math.sin(math.pi + math.pi * k / n)) for k in range(n + 1)], .004, mat, T(q[0] - .002, q[1], q[2]) @ M_yz)
    k = int(abs(p1[0] - p0[0]) / .62)
    for j in range(k + 1):
        t_ = (j + .3) / (k + .6); x_, z_ = p0[0] + (p1[0] - p0[0]) * t_, p0[2] + (p1[2] - p0[2]) * t_
        g.tube([(x_, p0[1] + (r + .003) * math.cos(a_), z_ + (r + .003) * math.sin(a_)) for a_ in [math.pi + math.pi * i / 10 for i in range(11)]], .004, mat, 6)


# ================================================================== kawara roofs
TW, TL, TE = .262, .29, .235          # tile cover width, length, exposure


def tile_z(u):
    """Sangawara S-profile across one tile, u in 0..1."""
    return .030 * math.sin(math.pi * min(1, u / .62)) * -1 if u < .62 else .040 * math.sin(math.pi * (u - .62) / .38)


g = G(12)
nu, nv = 14, 3
th = .014
vs = [(TW * 1.06 * (i / nu) - TW / 2, TL * j / nv, tile_z(i / nu) + (0 if s else th) + .022 * (1 - j / nv)) for s in (0, 1) for j in range(nv + 1) for i in range(nu + 1)]
n1 = (nu + 1) * (nv + 1)
idx = lambda s, i, j: s * n1 + j * (nu + 1) + i
fs = []
for j in range(nv):
    for i in range(nu):
        fs += [[idx(0, i, j), idx(0, i + 1, j), idx(0, i + 1, j + 1), idx(0, i, j + 1)], [idx(1, i, j + 1), idx(1, i + 1, j + 1), idx(1, i + 1, j), idx(1, i, j)]]
for i in range(nu):
    fs += [[idx(1, i, 0), idx(1, i + 1, 0), idx(0, i + 1, 0), idx(0, i, 0)]]
for j in range(nv):
    fs += [[idx(1, nu, j), idx(1, nu, j + 1), idx(0, nu, j + 1), idx(0, nu, j)], [idx(0, 0, j), idx(0, 0, j + 1), idx(1, 0, j + 1), idx(1, 0, j)]]
g.add(vs, fs, "kawara")
g.obj("Kawara_Tile", LIB_TILE)
g = G(13)    # eave end cap: round gatou disc on the roll plus drip lip
gx = TW * (.81 - .5)
g.lathe([(1e-4, .012), (.030, .012), (.032, .018), (.040, .018), (.046, .012), (.046, -.05), (1e-4, -.05)], "kawara", T(gx, -.01, .035) @ R(90, "X"), 24)
g.lathe([(1e-4, .016), (.012, .014), (.014, .012)], "kawara", T(gx, -.01, .035) @ R(90, "X"), 16)
g.obj("Kawara_Cap", LIB_CAP)
tiles, caps = [], []


def roof(name, x0, x1, ye, ze, yt, zt, deck=.05, rafters=True, cut=True):
    """One slope from eave (ye, ze) to top (yt, zt). Tiles are GN instances; the x1 end is a section."""
    sgn = 1 if yt > ye else -1
    L = math.hypot(yt - ye, zt - ze)
    a = math.degrees(math.atan2(zt - ze, abs(yt - ye)))
    M = T(0, ye, ze) @ (R(180, "Z") if sgn < 0 else Matrix()) @ R(a, "X")      # local: +Y up the slope
    X = (lambda v: v) if sgn > 0 else (lambda v: -v)
    g = G(seed(name))
    cxm = (x0 + x1) / 2
    g.box(M @ Vector((X(cxm), L / 2, -deck / 2)), (x1 - x0, L, deck), "pale", .004, M.to_3x3().to_4x4())
    if cut:
        g.box(M @ Vector((X(x1 + .003), L / 2, -deck / 2 + .012)), (.012, L, deck + .05), "terra", 0, M.to_3x3().to_4x4())
    if rafters:
        x = x0 + .12
        while x < x1 - (.15 if cut else 0):                       # the principal rafter stands at the cut
            g.box(M @ Vector((X(x), L / 2 + .02, -deck - .035)), (.05, L - .06, .07), "dark", .004, M.to_3x3().to_4x4()); x += .303
    g.box(M @ Vector((X(cxm), .012, -deck / 2 - .005)), (x1 - x0, .03, deck + .05), "dark", .004, M.to_3x3().to_4x4())
    g.obj(name, C_ROOF)
    nx, ny = int((x1 - x0) / TW + .02), int((L - .04) / TE)
    pitch = (x1 - x0) / nx
    er = M.to_euler()
    for j in range(ny + 1):
        for i in range(nx):
            p = M @ Vector((X(x0 + pitch * (i + .5)), -.035 + j * TE, .036 + random.uniform(-.0015, .0015)))
            tiles.append((tuple(p), (er.x + math.radians(random.uniform(-.4, .4)), er.y, er.z), pitch / TW, 0))
            if j == 0:
                caps.append((tuple(M @ Vector((X(x0 + pitch * (i + .5)), -.035, .058)))[:3], tuple(er), 1, 0))


# ================================================================== animation, lights, cameras
def fc_keys(idb, path, keys, index=-1, interp="BEZIER"):
    """Insert keys [(frame, value)] through the RNA path; returns nothing, keeps slotted actions."""
    for f, v in keys:
        if index >= 0:
            getattr(idb, path)[index] = v
            idb.keyframe_insert(path, index=index, frame=f)
        else:
            setattr(idb, path, v)
            idb.keyframe_insert(path, frame=f)


from bpy_extras import anim_utils


def set_interp(idb, mode, cyclic=False):
    ad = idb.animation_data
    cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    for fc in cb.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = mode
        if cyclic and not fc.modifiers:
            fc.modifiers.new("CYCLES")


def make_cyclic(idb):
    """Handles that look across the loop point, so speed as well as position matches at frames 1 and 217."""
    ad = idb.animation_data
    for fc in anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot).fcurves:
        if not fc.modifiers: fc.modifiers.new("CYCLES")
        for k in fc.keyframe_points: k.handle_left_type = k.handle_right_type = "AUTO"
        fc.update()


NIGHT_KEYS = [(1, 0), (54, 0), (96, 1), (163, 1), (205, 0), (217, 0)]       # day hold, dusk, night hold, dawn


def light(name, kind, loc, day, night, color, size=.2, rot=None, target=None, size_y=None, spot=60, blend=.6):
    ld = bpy.data.lights.new(name, kind)
    ld.color = lin(color)[:3]
    if kind == "SUN": ld.angle = math.radians(size)
    elif kind == "AREA":
        ld.size = size
        if size_y: ld.shape, ld.size_y = "RECTANGLE", size_y
    else: ld.shadow_soft_size = size
    if kind == "SPOT": ld.spot_size, ld.spot_blend = math.radians(spot), blend
    ob = link(name, ld, C_LIGHT, T(*loc))
    if target:
        ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    elif rot:
        ob.rotation_euler = rot
    if day != night:
        for f, k in NIGHT_KEYS:
            ld.energy = day + (night - day) * k; ld.keyframe_insert("energy", frame=f)
    else:
        ld.energy = day
    ld["day"], ld["night"] = day, night
    return ob


def camera(name, loc, tgt, lens, fstop=None, focus=None):
    cd = bpy.data.cameras.new(name); cd.lens, cd.clip_end, cd.clip_start = lens, 200, .05
    ob = link(name, cd, C_CAM, T(*loc))
    ob.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if fstop:
        cd.dof.use_dof, cd.dof.aperture_fstop = True, fstop
        cd.dof.focus_distance = (Vector(focus or tgt) - Vector(loc)).length
    return ob


def orbit(c, dist, az, el):
    a, e = math.radians(az), math.radians(el)
    return (c[0] + dist * math.sin(a) * math.cos(e), c[1] - dist * math.cos(a) * math.cos(e), c[2] + dist * math.sin(e))
