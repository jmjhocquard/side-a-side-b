"""SIDE A, the record shop: entrance hall, two browser islands, new arrivals, listening bar, singles corner, checkout, step chest under the loft stair."""
from shell import *

HEROES = json.load(open(os.path.join(ROOT, "blender", "textures", "heroes.json"), encoding="utf8")) if os.path.exists(os.path.join(ROOT, "blender", "textures", "heroes.json")) else None
PICK = [h["i"] for h in HEROES["heroes"]] if HEROES else [0, 26, 33, 12, 56, 17, 48, 22, 9, 7, 45, 27]                       # the twelve releases that are always shown face out


def browser(g, plan_, bw=P.BAY, depth=.45, h=.92, used=True):
    """One side of an island, drawn along +X facing -Y. plan_: [(section key, number of bays)]. Upper trays at waist height, crates of older stock below."""
    n = sum(q for _, q in plan_); w = n * bw; tray = h - .245
    g.span(.02, w - .02, .05, depth, 0, .07, "char", .002)                                                             # recessed plinth, dark, so shoes leave no marks
    g.span(0, w, .012, depth, .07, .088, "pale", .002); g.span(0, w, .004, depth, tray - .020, tray, "pale", .002)
    g.span(0, w, 0, .016, tray - .035, tray + .135, "sage_paint", .003); g.grain = 0; g.span(0, w, -.006, .022, tray + .135, tray + .155, "pale", .005); g.grain = None
    keys = [(k, j, q) for k, q in plan_ for j in range(q)]
    for b in range(n + 1):
        x = min(max(b * bw, .009), w - .009); major = b in (0, n) or keys[b - 1][0] != keys[b % n][0]
        g.span(x - (.009 if major else .005), x + (.009 if major else .005), .016, depth, tray, tray + (.215 if major else .165), "pale", .002)
        if major or b % 2 == 0: g.span(x - .009, x + .009, .012, depth, .088, tray - .02, "pale", .002)
    here = {k: filed(fam(k)[0], q) for k, q in plan_}; done = {f_ for v in here.values() for _t, _i, f_ in v if f_ is not None}      # titles at the front on this side: none twice, crates included
    for b, (k, j, q) in enumerate(keys):
        cx = (b + .5) * bw; f = fam(k); en, jp, _ = SECTIONS[k]
        tag, own, fr_ = here[k][j]; k0 = len(stock)
        if fr_ is not None: bay(cx, .055, depth - .055, tray + .002, f, n=36, lean=10, only=own, front=fr_); (x_, y_, z_), e_, _s, _i = stock[k0]; sticker(g, x_, y_, z_, _i, math.degrees(e_[2]), -math.degrees(e_[0]))      # a full bay; every clear sleeve carries its price
        else:                                                                                                              # nothing here with a cover to show: the bay opens with the card of its section
            bay(cx, .064, depth - .055, tray + .002, f, n=35, lean=10, only=own, front=own[0]); Mc = T(cx, .056, tray + .002) @ R(-10, "X"); g.box(Mc @ Vector((0, -.001, .164)), (.314, .0016, .328), "kraft", .0004, R(-10, "X"))
            tc = lambda t, h, m, z_: g.text(t, h, m, Mc @ T(0, -.0022, z_) @ FACE_FRONT, .0004, bold=.012, fit=.26); tc(en, .034, "ink", .250); tc(jp, .026, "terra", .205); tc(tag, .046, "ink", .128); tc("filed by artist", .016, "ink", .070)
        g.box((cx, -.0015, tray + .052), (.092, .003, .034), "cream", .001); g.text(tag, .0165, "ink", T(cx, -.0032, tray + .052) @ FACE_FRONT, .0004, bold=.012, fit=.076)
        cy = .055 + (depth - .11) * random.uniform(.30, .72); Mx = T(cx, cy, tray + .002) @ R(-10, "X")                 # alphabet divider, 22 mm taller than the sleeves
        g.add([Mx @ Vector(v) for v in [(-.157, -.004, 0), (.157, -.004, 0), (.157, -.004, .337), (-.157, -.004, .337)]], [[0, 1, 2, 3]], "cream", None, None, False); g.text(filed_under(own[len(own) // 2]).upper(), .0125, "ink", Mx @ T(-.085 + .055 * (b % 4), -.0045, .3265) @ FACE_FRONT, .0005, bold=.01)
        # crate on the lower shelf
        x0, x1, y0, y1, z = b * bw + .013, (b + 1) * bw - .013, .026, depth - .03, .092
        for a0, a1, b0, b1, z0, z1 in ((x0, x1, y0, y0 + .012, z, z + .19), (x0, x1, y1 - .012, y1, z, z + .24), (x0, x0 + .010, y0, y1, z, z + .24), (x1 - .010, x1, y0, y1, z, z + .24), (x0, x1, y0, y1, z, z + .008)): g.span(a0, a1, b0, b1, z0, z1, "mid", .002)
        g.box((cx, y0 - .0005, z + .145), (.090, .003, .024), "slot", 0); k1 = len(stock); bay(cx, y0 + .03, y1 - .035, z + .009, ALL, n=random.randint(24, 31), lean=9, avoid=done); done.add(stock[k1][3])      # second-hand, by price and not by section
        if used: g.box((cx, y0 - .0016, z + .070), (.190, .0032, .066), ("yellow", "cream", "kraft")[b % 3], .001); F_ = T(cx, y0 - .0034, z) @ FACE_FRONT; g.text("USED  中古", .024, "ink", F_ @ T(0, .080, 0), .0004, bold=.014, fit=.165); g.text(("¥800", "¥1,200", "¥500")[b % 3], .019, "terra", F_ @ T(0, .052, 0), .0004, bold=.014)
    x0 = 0
    for k, q in plan_:                                                                                                     # section names on the ridge between the two sides
        xm = x0 + q * bw / 2; en, jp, _ = SECTIONS[k]; lw = min(q * bw - .14, .98)
        for s in (-1, 1): g.tube([(xm + s * (lw / 2 - .06), depth - .012, h - .06), (xm + s * (lw / 2 - .06), depth - .012, h + .20)], .005, "iron", 8)
        g.box((xm, depth - .012, h + .205), (lw, .012, .094), "pale", .003); g.text(en, .038, "ink", T(xm, depth - .0185, h + .222) @ FACE_FRONT, .0010, bold=.014, fit=lw - .10); g.text(jp, .022, "terra", T(xm, depth - .0185, h + .180) @ FACE_FRONT, .0008, bold=.008, fit=lw - .10); x0 += q * bw


ISLANDS = ((("jjazz", 4), ("spiritual", 4), ("citypop", 4)), (("ambient", 4), ("electronic", 4), ("experimental", 4)), (("house", 4), ("techno", 4), ("dub", 4)), (("postpunk", 3), ("shoegaze", 3), ("dreampop", 3), ("indie", 3)))


def islands():
    for k, (a, b) in enumerate(P.IS):
        g = G(200 + k); y0, y1 = P.IY
        with turned(g, a, y1, -90): browser(g, ISLANDS[k * 2][::-1])
        with turned(g, b, y0, 90): browser(g, ISLANDS[k * 2 + 1])
        xm = (a + b) / 2; g.span(xm - .010, xm + .010, y0, y1, .07, .94, "pale", .003)
        for y, s in ((y0, -1), (y1, 1)): g.span(a, b, y - .006 if s < 0 else y - .016, y + .016 if s < 0 else y + .006, .07, .94, "sage_paint", .005); g.span(a - .004, b + .004, y - .010 if s < 0 else y - .018, y + .018 if s < 0 else y + .010, .94, .962, "pale", .005)
        names = [[SECTIONS[q][0] for q, _ in ISLANDS[k * 2]], [SECTIONS[q][0] for q, _ in ISLANDS[k * 2 + 1]]]
        for s, F_, y in ((-1, FACE_FRONT, y0 - .0065), (1, R(180, "Z") @ FACE_FRONT, y1 + .0065)):                        # what stands on which side, on both ends of the island
            for q, rows in enumerate(names):
                x = xm + (-.235 if q == 0 else .235); al = "LEFT"; sx = x - .175 * (1 if s < 0 else -1)
                zt = .82
                for t_ in rows:                                                                                       # one size for all, long names on two lines
                    for w_ in t_.split(" ") if len(t_) > 14 else (t_,): g.text(w_, .028, "cream", T(sx, y, zt) @ F_, .0010, align=al); zt -= .042
                    zt -= .020
                Ma = T(x, y, .50) @ F_; d_ = (-1 if q == 0 else 1) * (1 if s < 0 else -1); g.prism([(d_ * .055, 0), (0, .034), (0, .012), (-d_ * .055, .012), (-d_ * .055, -.012), (0, -.012), (0, -.034)], .0012, "yellow", Ma)
        g.obj(f"Browser_Island_{k + 1}", C_SHOP)


def step_chest():
    """Hako-kaidan: boxes under the loft stair, spines towards the shop."""
    g = G(210); q = [f for f in P.FURN if f["name"].startswith("Step chest")]; tags = [("INNER SLEEVES & CARE", None), ("ALL SECTIONS, A - M", ALL), ("ALL SECTIONS, N - Z", ALL), ("BOX SETS & DOUBLES", ALL), ("STAFF PICKS", ALL)]; t = iter([("JAZZ REISSUES", fam("jjazz")), ("AMBIENT", fam("ambient")), ("DUB & HOUSE", fam("dub", "house")), ("INDIE & POST-PUNK", fam("indie", "postpunk")), ("CITY POP", fam("citypop"))])
    for f in q:
        n = 1 if ", 1 " in f["name"] else 2; w = f["y1"] - f["y0"]; dp = f["x1"] - f["x0"] - .032; z0, z1 = f["z0"], f["z1"]
        with turned(g, P.XS - .030, f["y0"], 90):
            for x in (0, w - .018): g.span(x, x + .018, 0, dp, z0, z1, "mid", .002)
            g.span(0, w, dp - .010, dp, z0, z1, "mid", 0); g.span(.018, w - .018, 0, dp - .01, z0, z0 + .018, "mid", .002); g.span(.018, w - .018, 0, dp - .01, z1 - .018, z1, "mid", .002)
            hs = (z1 - z0 - .018) / n
            for k in range(n):
                z = z0 + .018 + k * hs
                if k: g.span(.018, w - .018, 0, dp - .01, z - .018, z, "mid", .002)
                en, f_ = next(t); spines(.020, w - .020, .030, z + .001, fam=f_, fill=1 if k == 0 else .93)
                g.box((w / 2, -.0015, z - .009 if k else z0 + .009), (.30, .003, .016), "cream", 0); g.text(en, .0105, "ink", T(w / 2, -.0032, z - .009 if k else z0 + .009) @ FACE_FRONT, .0003, bold=.012, fit=.26)
            if z0 < .1: g.span(.01, w - .01, .03, dp - .058, 0, z0, "char", 0)                              # plinth, in front of the steel bearer
    g.obj("Step_Chest", C_SHOP)


def entrance():
    g = G(220); x = .0045; F_ = FACE_RIGHT                                                                                # one large direction on the party wall
    g.logo("SIDE B", .34, "terra", T(x, 2.62, 1.62) @ F_, .002); g.text("地下のリスニングバーへ", .085, "ink", T(x, 2.62, 1.33) @ F_, .0015, bold=.008, fit=1.20); g.text("LISTENING BAR & VENUE, DOWN THE STAIRS", .036, "ink", T(x, 2.62, 1.235) @ F_, .0012, bold=.014, fit=1.20)
    g.prism([(-.09, .16), (.09, .16), (.09, -.02), (.20, -.02), (0, -.24), (-.20, -.02), (-.09, -.02)], .002, "terra", T(x, 3.76, 1.60) @ F_)
    for xm, w, en, jp, ar in ((.70, 1.10, "SIDE B", "地下  LISTENING BAR", -1), (2.24, 1.10, "LISTENING LOFT", "二階  試聴室", 1)):                # hanging boards over the head of each flight
        y, z = 4.11, 2.53; g.box((xm, y, z), (w, .030, .20), "mid", .005); [g.tube([(xm + s * .42, y, z + .09), (xm + s * .42, y, 2.80)], .005, "iron", 8) for s in (-1, 1) if ar < 0]        # one hangs from the head rail of shell.py, the other stands on the beam over the gate
        g.box((xm, y - .016, z), (w - .03, .002, .17), "cream", 0); g.text(en, .070, "ink", T(xm + .10, y - .0175, z + .032) @ FACE_FRONT, .0012, bold=.014, fit=.66); g.text(jp, .038, "terra", T(xm + .10, y - .0175, z - .042) @ FACE_FRONT, .0010, bold=.008, fit=.60)
        BK = R(180, "Z") @ FACE_FRONT; g.box((xm, y + .016, z), (w - .03, .002, .17), "cream", 0); g.text("SIDE A" if ar < 0 else "RECORDS", .070, "ink", T(xm, y + .0175, z + .032) @ BK, .0012, bold=.014, fit=.66); g.text("レコード売場" if ar > 0 else "出口  WAY OUT", .038, "terra", T(xm, y + .0175, z - .042) @ BK, .0010, bold=.008, fit=.60)      # the back speaks to people coming the other way
        g.prism([(-.022, -.05 * ar), (.022, -.05 * ar), (.022, .004 * ar), (.052, .004 * ar), (0, .062 * ar), (-.052, .004 * ar), (-.022, .004 * ar)], .0015, "terra", T(xm - w / 2 + .12, y - .0172, z) @ FACE_FRONT)
    g.lathe([(1e-4, 0), (.12, 0), (.13, .46), (.122, .46), (.112, .02), (1e-4, .02)], "sage_gloss", T(.24, .34, 0), 32)                                                                             # umbrella stand by the door
    for k, (m, a) in enumerate((("indigo", 4), ("ink", -5), ("mustard", 7))):
        M = T(.24 + .05 * math.cos(k * 2.1), .34 + .05 * math.sin(k * 2.1), .03) @ R(a, "X") @ R(a * .6, "Y"); g.lathe([(.004, .02), (.024, .25), (.030, .58), (.010, .66)], m, M, 10); g.tube([M @ Vector((0, 0, z)) for z in (.60, .84)] + [M @ Vector((.032 - .032 * math.cos(math.radians(q)), 0, .84 + .032 * math.sin(math.radians(q)))) for q in range(0, 200, 20)], .0075, "mid", 8)
    g.obj("Entrance_Hall", C_SHOP)
    # roller grille between the hall, open to SIDE B at night, and the shop
    f = next(q for q in P.FURN if q["name"] == "Roller grille box"); g = G(221); g.span(f["x0"], f["x1"], f["y0"], f["y1"], f["z0"] + .02, 2.80, "mid", .006); g.span(f["x0"] + .05, f["x1"] - .05, f["y0"] + .04, f["y1"] - .04, f["z0"], f["z0"] + .02, "slot", 0)
    for y in (f["y0"] + .02, f["y1"] - .05): g.span(3.02, 3.08, y, y + .035, 0, 2.47, "iron", .003)
    g.obj("Roller_Grille_Box", C_SHOP)
    g = G(222); H = f["z0"] - .02; y0, y1 = f["y0"] + .055, f["y1"] - .05
    for k in range(24): z = -.02 - k * (H - .03) / 23; g.tube([(0, y0, z), (0, y1, z)], .0045, "iron", 6)
    for k in range(30): y = y0 + .02 + (y1 - y0 - .04) * k / 29; g.tube([(0, y, -.02), (0, y, -H + .01)], .0032, "iron", 5)
    g.span(-.014, .014, y0, y1, -H, -H + .05, "iron", .003); ob = g.obj("Roller_Grille", C_ANIM, T(3.05, 0, f["z0"])); ob["grille"] = 1; ob.scale.z = .02


def new_arrivals():
    f = next(q for q in P.FURN if q["name"] == "New arrivals table"); x0, x1, y0, y1, h = f["x0"], f["x1"], f["y0"], f["y1"], f["z1"]; g = G(230)
    g.grain = 0; g.span(x0, x1, y0, y1, h - .032, h, "pale", .006); g.grain = None
    for x in (x0 + .05, x1 - .05):
        for y in (y0 + .05, y1 - .05): g.span(x - .024, x + .024, y - .024, y + .024, 0, h - .032, "sage_paint", .005)
    g.span(x0 + .06, x1 - .06, y0 + .04, y1 - .04, .20, .222, "pale", .003); g.span(x0 + .05, x1 - .05, y0 + .03, y0 + .045, h - .10, h - .032, "sage_paint", .002); g.span(x0 + .05, x1 - .05, y1 - .045, y1 - .03, h - .10, h - .032, "sage_paint", .002)
    for s, rz, y in ((-1, 0, y0 + .13), (1, 180, y1 - .13)):                                                               # a lectern for three sleeves on each long side, back to back
        with turned(g, (x0 + x1) / 2, y, rz):
            for k in range(3):
                x = (k - 1) * .42; i = ((7, 40, 51), (3, 43, 18))[s > 0][k]
                shown(g, x, .0, h + .034, i, 16); [stock.append(((x + random.uniform(-.004, .004), .012 + .006 * j, h + .034), (math.radians(-16), 0, 0), 1, i)) for j in range(1, 7)]      # six more copies behind the first
            g.span(-.63, .63, -.030, .055, h, h + .034, "pale", .004); g.box((0, .165, h + .16), (1.24, .012, .30), "sage_paint", .003, R(-16, "X"))
    g.box(((x0 + x1) / 2, (y0 + y1) / 2, h + .415), (.86, .014, .12), "cream", .003); [g.tube([((x0 + x1) / 2 + s * .36, (y0 + y1) / 2, h), ((x0 + x1) / 2 + s * .36, (y0 + y1) / 2, h + .36)], .006, "iron", 8) for s in (-1, 1)]
    for s, F_ in ((-1, FACE_FRONT), (1, R(180, "Z") @ FACE_FRONT)): g.text("NEW ARRIVALS", .052, "ink", T((x0 + x1) / 2, (y0 + y1) / 2 + s * .0075, h + .432) @ F_, .0012, bold=.014, fit=.74); g.text("今週の新入荷", .030, "terra", T((x0 + x1) / 2, (y0 + y1) / 2 + s * .0075, h + .381) @ F_, .0010, bold=.008, fit=.5)
    f_ = next(q for q in P.FURN if q["name"].startswith("Face-out stand")); w_ = f_["y1"] - f_["y0"]                             # three sleeves one above the other, for people who come in through the door
    with turned(g, f_["x0"] + .05, (f_["y0"] + f_["y1"]) / 2, -90):
        for s in (-1, 1): g.box((s * (w_ / 2 - .016), .115, .71), (.030, .030, 1.44), "mid", .004, R(-5.5, "X")); g.box((s * (w_ / 2 - .016), .175, .62), (.026, .026, 1.26), "mid", .004, R(6.5, "X"))
        g.box((0, .095, .72), (w_ - .034, .010, 1.36), "sage_paint", .003, R(-5.5, "X")); g.span(-w_ / 2 + .03, w_ / 2 - .03, .10, .17, .20, .222, "mid", .003)
        for r, (z, i) in enumerate(((.28, 10), (.66, 45), (1.04, 30))):
            y_ = .118 + (z - .72) * math.tan(math.radians(5.5)) - .026; g.span(-w_ / 2 + .03, w_ / 2 - .03, y_ - .036, y_ - .002, z - .016, z, "mid", .003); g.span(-w_ / 2 + .03, w_ / 2 - .03, y_ - .038, y_ - .031, z, z + .012, "mid", .001); shown(g, 0, y_ - .014, z + .001, i, 5.5)
    for k in range(3):                                                                                                       # this week's boxes, already opened, on the shelf below
        cx = x0 + .25 + k * .40; w = .345
        for q in ((cx - w / 2, cx + w / 2, y0 + .08, y0 + .086, .224, .50), (cx - w / 2, cx + w / 2, y1 - .086, y1 - .08, .224, .50), (cx - w / 2, cx - w / 2 + .006, y0 + .08, y1 - .08, .224, .50), (cx + w / 2 - .006, cx + w / 2, y0 + .08, y1 - .08, .224, .50)): g.span(*q, "kraft", .001)
        bay(cx, y0 + .11, y1 - .13, .226, ALL, n=18, lean=8)
    g.obj("New_Arrivals", C_SHOP)
    f = next(q for q in P.FURN if q["name"] == "Round window ledge"); g = G(231); x0, x1, y1, h = f["x0"], f["x1"], f["y1"], f["z1"]            # window seat with drawers for the shop's own print
    g.grain = 0; g.span(x0, x1, .004, y1, h - .03, h, "pale", .006); g.grain = None; g.span(x0 + .02, x1 - .02, .02, y1 - .03, .06, h - .03, "sage_paint", .002); g.span(x0 + .04, x1 - .04, .03, y1 - .06, 0, .06, "char", 0)
    for k in range(4): a = x0 + .03 + k * .488; g.span(a, a + .476, y1 - .032, y1 - .012, .075, h - .045, "sage_paint", .004); g.box((a + .238, y1 - .009, .27), (.12, .010, .012), "brass", .002)
    for k, (x, m) in enumerate(((4.05, "mustard"), (5.18, "wool"))): upholstery(g, T(x, .22, h) @ R((-3, 4)[k], "Z"), .44, .36, .055, m, crown=.008)
    for k in range(7): g.box((4.62 + g.rnd.uniform(-.004, .004), .20, h + .003 + k * .0052), (.148, .210, .0048), ("paper", "cream", "kraft")[k % 3], 0, R(g.rnd.uniform(-3, 3), "Z"))
    g.quad_uv(.148, .210, sheet_uv("flyers", 0), "print", T(4.62, .20, h + .0372) @ R(180, "Z")); g.obj("Window_Seat", C_SHOP)


LISTEN = ((6.72, "sage_gloss", 25), (7.72, "terra_gloss", 30), (8.75, "sage_gloss", 13))                     # stations: centre, colour of the deck, the release that is on it


def listening_bar():
    F = {q["name"]: q for q in P.FURN if q["lv"] == "G"}; a, lo = F["Listening bar"], F["Low listening place"]; h = a["z1"]; g = G(240)
    g.grain = 0; g.span(a["x0"], a["x1"], .004, a["y1"], h - .045, h, "pale", .006); g.span(lo["x0"] + .002, lo["x1"], .004, lo["y1"], lo["z1"] - .038, lo["z1"], "pale", .006); g.grain = None
    for x in (a["x0"] + .03, a["x1"] - .03): g.span(x - .022, x + .022, .03, a["y1"] - .06, 0, h - .045, "sage_paint", .004)
    g.span(lo["x1"] - .052, lo["x1"] - .008, .03, lo["y1"] - .06, 0, lo["z1"] - .038, "sage_paint", .004); g.span(a["x0"] + .05, a["x1"] - .05, .016, .034, .10, h - .045, "sage_paint", .002)
    x = a["x0"] + .075
    while x < a["x1"] - .08: g.span(x, x + .025, .034, .050, .10, h - .06, "pale", .002); x += .056
    g.tube([(a["x0"] + .05, .24, .24), (a["x1"] - .05, .24, .24)], .013, "brass", 12); g.span(a["x0"] + .05, a["x1"] - .05, a["y1"] - .075, a["y1"] - .055, h - .125, h - .045, "sage_paint", .002)
    REAR = R(180, "Z") @ FACE_FRONT; g.text("試聴できます", .040, "cream", T(7.72, a["y1"] - .0545, h - .085) @ REAR, .001, bold=.006, fit=.34); g.text("PLEASE LISTEN", .034, "cream", T(6.72, a["y1"] - .0545, h - .085) @ REAR, .001, bold=.014, fit=.36)
    for x, z, i_ in [(q[0], h if k < 2 else lo["z1"], q[2]) for k, q in enumerate(LISTEN)]:
        g.span(x - .175, x + .175, .030, .068, z, z + .012, "mid", .003); g.span(x - .175, x + .175, .061, .068, z + .012, z + .022, "mid", .001); shown(g, x, .050, z + .0125, i_, 5, 180, price=False)      # its sleeve stands behind the deck                                                  # amplifier knob box, headphones on a hook, the sleeve of what is on the deck
        g.box((x + .285, .40, z + .030), (.085, .12, .060), "sage_gloss", .005); g.cyl((x + .285, .46, z + .034), .016, .012, "steel", 18, axis="Y"); g.cyl((x + .258, .4605, z + .016), .003, .003, "led", 8, axis="Y")
        hx = x + .285; g.tube([(hx, .30, z), (hx, .30, z + .265), (hx, .315, z + .285), (hx, .385, z + .285)], .006, "brass", 10); g.cyl((hx, .30, z), .034, .008, "brass", 24); headphones(g, T(hx, .365, z + .205) @ R(4, "Z"))
        cable(g, [(hx + .075, .375, z + .15), (hx + .105, .40, z + .06), (hx + .085, .455, z + .010), (hx + .02, .505, z + .008), (hx + .008, .468, z + .024)], .0022)
    for k, (x, y) in enumerate(((F[q]["x0"] + F[q]["x1"]) / 2, (F[q]["y0"] + F[q]["y1"]) / 2) for q in ("Listening stool 1", "Listening stool 2")): stool(g, T(x, y, 0) @ R(20 * k, "Z"), "pale", .64)
    g.obj("Listening_Bar", C_SHOP)
    for k, (x, m, i) in enumerate(LISTEN): turntable(("TT_Listen_1", "TT_Listen_2", "TT_Listen_Low")[k], C_SHOP, T(x, .27, h if k < 2 else lo["z1"]) @ R(180, "Z"), m, ("hero", i))


def singles():
    F = {q["name"]: q for q in P.FURN if q["lv"] == "G"}; f = F["Singles wall, 7 and 10 inch"]; w, dp, h = f["y1"] - f["y0"], f["x1"], f["z1"]; g = G(250)
    with turned(g, dp, f["y0"], 90):
        g.span(.02, w - .02, .05, dp, 0, .08, "char", 0); g.span(0, w, .012, dp - .004, .08, .70 - .02, "sage_paint", .002); n = 8
        for k in range(n): a = .006 + k * (w - .012) / n; g.span(a, a + (w - .012) / n - .006, 0, .014, .09, .655, "sage_paint", .004); g.box((a + (w - .012) / n / 2 - .003, -.004, .60), (.10, .008, .010), "brass", .002)
        x10 = 5 * .285; g.grain = 0; g.span(0, w, -.004, .016, .665, h - .055, "sage_paint", .003); g.span(0, w, -.008, .020, h - .055, h - .035, "pale", .004); g.span(0, w, dp - .020, dp - .004, .68, h, "pale", .003); g.grain = None
        g.span(0, x10, .016, dp - .02, .682, .694, "pale", .001); g.span(x10, w, .016, dp - .02, .740, .752, "pale", .001)
        for k in range(6): x = min(max(k * .285, .006), x10); g.span(x - .006, x + .006, .016, dp - .02, .69, h - .03, "pale", .002)
        for k in range(5): bay10((k + .5) * .285, .05, dp - .06, .695, fam(("ambient", "dub", "house", "techno", "experimental")[k])); g.box(((k + .5) * .285, -.0055, .775), (.11, .003, .030), "cream", .001); g.text("10 INCH", .015, "ink", T((k + .5) * .285, -.0072, .775) @ FACE_FRONT, .0004, bold=.012, fit=.09)
        m = 11; p7 = (w - x10) / m; FILE = ((0,), (1,), (2,), (3,), (4,), (5,), (6,), (7,), (8, 9), (11,), (10, 12)); SHORT_ = {1: "OPEN GATE", 2: "LOW TIDE", 6: "SUBSTATION 9"}      # filed by record label, as the tag says; two small labels share a bay, front and back
        for k in range(m):
            x = x10 + k * p7; g.span(x + p7 - .010, x + p7, .016, dp - .02, .75, h - .03, "pale", .002); g.span(x, x + p7 - .01, .228, .238, .75, h + .02, "pale", .002)
            for r_, y0 in enumerate((.045, .255)): box7(x + p7 / 2 - .005, y0, y0 + .155, .753 + .05 * r_, FILE[k][r_ % len(FILE[k])])
            g.box((x + p7 / 2 - .005, -.0055, .813), (.170, .003, .034), "cream", .001); [g.text(SHORT_.get(q, SHEET["companies"][q]["name"]), .0145 if len(FILE[k]) == 1 else .0105, "ink", T(x + p7 / 2 - .005, -.0072, .813 + (.0078 - .0156 * n_ if len(FILE[k]) > 1 else 0)) @ FACE_FRONT, .0004, bold=.012, fit=.154) for n_, q in enumerate(FILE[k])]
        g.span(x10, w, .238, dp - .02, .790, .802, "pale", .001)
    s = F["Singles wall shelves"]
    with turned(g, .115, s["y0"], 90):                                                                                      # three picture ledges with seven-inch bags face out
        g.span(0, w, .098, .112, s["z0"], s["z1"], "sage_paint", .003)
        lot = random.Random(45); own = [i for i in range(60) if i not in (0, 1, 2, 3, 4, 5, 6, 51) and ART[i].get("discs", 1) == 1]; lot.shuffle(own); place = [q for q in range(51) if (q % 17 + 2 * (q // 17)) % 4 == 0][:N_BAG]                  # 51 places, 51 different singles: thirteen company bags spread over the wall, the others with a picture sleeve (no double album, none with an LP price printed on it)
        bags = list(range(N_BAG)); lot.shuffle(bags); face = [bags[place.index(q)] if q in place else 100 + own.pop() for q in range(51)]
        rows = [face[r * 17:r * 17 + 17] for r in range(3)]
        for r in range(3):
            z = s["z0"] + .02 + r * .275; g.span(0, w, .012, .100, z - .016, z, "pale", .003); g.span(0, w, .004, .012, z - .016, z + .016, "pale", .002)
            for k in range(17):
                x = .12 + k * (w - .24) / 16; (single if rows[r][k] < 100 else seven)(x, .036, z + .001, rows[r][k] % 100, 12); g.box((x + .055, .0025, z - .001), (.050, .003, .019), "paper" if rows[r][k] != 4 else "yellow", 0); g.text("¥" + ("880", "990", "1,100", "770", "1,320")[rows[r][k] % 5], .0115, "ink", T(x + .055, .0008, z - .001) @ FACE_FRONT, .0002, bold=.014, fit=.042)
    g.box((.012, 10.75, 2.235), (.014, 2.0, .13), "mid", .004); g.text("SINGLES", .062, "cream", T(.0195, 10.32, 2.235) @ FACE_RIGHT, .0015, bold=.016); g.text("シングル盤  7 & 10 INCH", .046, "cream", T(.0195, 11.16, 2.235) @ FACE_RIGHT, .0012, bold=.010, fit=.84)
    g.obj("Singles_Wall", C_SHOP)
    f = F["Singles table"]; g = G(251); x0, x1, y0, y1, h = f["x0"], f["x1"], f["y0"], f["y1"], f["z1"]; L_ = y1 - y0
    for x in (x0 + .05, x1 - .05):
        for y in (y0 + .05, (y0 + y1) / 2, y1 - .05): g.span(x - .022, x + .022, y - .022, y + .022, 0, h - .19, "sage_paint", .004)
    g.span(x0, x1, y0, y1, h - .19, h - .172, "pale", .003); g.span(x0 + .04, x1 - .04, y0 + .04, y1 - .04, .16, .18, "pale", .003); xm = (x0 + x1) / 2; g.span(xm - .007, xm + .007, y0, y1, h - .172, h + .02, "pale", .003)
    for o, rz in (((x0, y1), -90), ((x1, y0), 90)):
        with turned(g, *o, rz):
            g.grain = 0; g.span(0, L_, 0, .014, h - .20, h - .055, "sage_paint", .003); g.span(0, L_, -.005, .018, h - .055, h - .036, "pale", .004); g.grain = None
            for k in range(9): x = min(max(k * L_ / 8, .007), L_ - .007); g.span(x - .006, x + .006, .014, .343, h - .172, h - .045, "pale", .002)
            for k in range(8):                                                                                              # filed by record label too; the three largest labels have a second bay
                q = (*range(N_BAG), 0, 4, 6)[k + (8 if rz > 0 else 0)]; x = (k + .5) * L_ / 8; box7(x, .045, .285, h - .170, q); g.box((x, -.0015, h - .118), (.150, .003, .030), "cream", .001); g.text(SHORT_.get(q, SHEET["companies"][q]["name"]), .0125, "ink", T(x, -.0032, h - .118) @ FACE_FRONT, .0004, bold=.012, fit=.136)
    for k in range(4):                                                                                                       # carrying cases for seven-inch records on the shelf
        y = y0 + .22 + k * .39; m = ("terra_gloss", "sage_gloss", "cream", "indigo")[k]; g.box((xm, y, .18 + .11), (.36, .21, .22), m, .010); g.box((xm, y, .18 + .16), (.366, .216, .006), "iron", 0); g.tube([(xm - .06, y, .40), (xm - .05, y, .425), (xm + .05, y, .425), (xm + .06, y, .40)], .006, "black", 8)
    g.obj("Singles_Table", C_SHOP)
    f = F["Bench"]; g = G(252); g.grain = 0; g.span(f["x0"], f["x1"], f["y0"], f["y1"], f["z1"] - .04, f["z1"], "pale", .006); g.grain = None; [g.span(x - .02, x + .02, f["y0"] + .03, f["y1"] - .03, 0, f["z1"] - .04, "sage_paint", .004) for x in (f["x0"] + .10, f["x1"] - .10)]; g.obj("Singles_Bench", C_SHOP)


SALE = tuple((ART[i]["title"] + ("  2LP" if ART[i].get("discs", 1) > 1 else "  LP"), YEN[i]) for i in (3, 30)) + (("Outer sleeves x10", 550), ("Coffee", 600))      # the till reads the same list as the stickers


def till(g, M, sale=SALE, name="SIDE A"):
    """Counter till: cash drawer, screen that faces the staff (local -Y), small display towards the customer."""
    total = f"¥{sum(p for _, p in sale):,}"; Rm = M.to_3x3().to_4x4(); B = lambda c, s, m, b=.004, r=Matrix(): g.box(M @ Vector(c), s, m, b, Rm @ r)
    B((0, .02, .045), (.40, .36, .090), "sage_gloss", .006); B((0, -.161, .045), (.36, .004, .066), "iron", .001); B((0, .06, .13), (.05, .05, .09), "iron", .004); TM = M @ T(0, .045, .235) @ R(-14, "X"); g.box(TM.translation, (.30, .014, .20), "black", .005, TM.to_3x3().to_4x4()); TM = TM @ T(0, -.0074, 0) @ FACE_FRONT
    g.quad_uv(.284, .182, (0, 0, 1, 1), "till_ui", TM); g.text(name, .014, "till_ink", TM @ T(-.130, .070, .0006), .0002, align="LEFT", bold=.01); g.text("会計", .013, "till_ink", TM @ T(.112, .070, .0006), .0002)
    for k, (t_, p_) in enumerate(sale): p_ = f"{p_:,}"; g.text(t_, .0098, "till_ink", TM @ T(-.130, .044 - k * .0195, .0006), .0002, align="LEFT"); g.text(p_, .0098, "till_ink", TM @ T(.108, .044 - k * .0195, .0006), .0002)
    g.text(total, .024, "terra", TM @ T(.080, -.064, .0006), .0002, bold=.01)
    D_ = M @ T(0, .066, .235) @ R(14, "X") @ R(180, "Z") @ FACE_FRONT; g.box((D_ @ T(0, 0, -.004)).translation, (.20, .014, .070), "black", .004, D_.to_3x3().to_4x4() @ R(-90, "X")); vfd = "vfd_shop" if name == "SIDE A" else "vfd"; g.text(total, .034, vfd, D_ @ T(.010, 0, .0036), .0004, bold=.010)                      # small lit display for the customer


def checkout():
    F = {q["name"]: q for q in P.FURN if q["lv"] == "G"}; c_, lo, rt = F["Checkout counter"], F["Low counter section"], F["Counter return"]; h = c_["z1"]; g = G(260); x0, x1, y0, y1 = c_["x0"], c_["x1"], c_["y0"], c_["y1"]
    g.grain = 0; g.span(x0 - .0, x1 + .0, y0 - .0, y1, h - .042, h, "pale", .006); g.span(lo["x0"], lo["x1"] - .002, y0, y1, lo["z1"] - .040, lo["z1"], "pale", .006); g.span(rt["x0"], rt["x1"], rt["y0"] + .002, rt["y1"], h - .042, h, "pale", .006); g.grain = None
    g.span(x0 + .03, x1 - .02, y0 + .055, y1 - .06, 0, .08, "char", 0); g.span(x0, x1, y0 + .035, y0 + .052, .08, h - .042, "sage_paint", .002)
    n = 46
    for k in range(n + 1): x = x0 + .010 + (x1 - x0 - .045) * k / n; g.span(x, x + .025, y0 + .018, y0 + .036, .08, h - .045, "pale", .002)
    for x in (x0, 6.70, 7.60, x1 - .022): g.span(x, x + .022, y0 + .052, y1 - .02, .08, h - .042, "sage_paint", .002)
    for z in (.10, .50): g.span(x0 + .02, x1 - .02, y0 + .052, y1 - .03, z, z + .018, "pale", .002)
    for q in ((lo["x0"], lo["x0"] + .030, y0 + .04, y1 - .04), (lo["x1"] - .034, lo["x1"] - .004, y0 + .04, y1 - .04)): g.span(*q, 0, lo["z1"] - .04, "sage_paint", .003)                    # knee room for a wheelchair in between
    g.span(rt["x0"], rt["x0"] + .02, rt["y0"] + .002, rt["y1"], 0, h - .042, "sage_paint", .002); g.span(rt["x0"], rt["x1"], rt["y1"] - .02, rt["y1"], 0, h - .042, "sage_paint", .002); g.span(rt["x0"], rt["x1"], rt["y0"] + .002, rt["y0"] + .022, 0, h - .042, "sage_paint", .002); g.span(rt["x0"] + .02, rt["x1"] - .02, rt["y0"] + .02, rt["y1"] - .02, .45, .468, "pale", .002)
    g.box((7.15, y0 + .012, .62), (.62, .012, .24), "cream", .004); g.text("お会計", .092, "ink", T(7.15, y0 + .0055, .665) @ FACE_FRONT, .0012, bold=.008, fit=.40); g.text("PAY HERE", .046, "ink", T(7.15, y0 + .0055, .560) @ FACE_FRONT, .0012, bold=.014, fit=.34)
    # staff side
    for k in range(18): g.box((6.15, 10.56, .127 + k * .009), (.35 - .004 * (k % 3), .29, .008), "kraft", .001, R(g.rnd.uniform(-2, 2), "Z"))
    for k in range(10): g.box((6.15, 10.56, .527 + k * .012), (.34, .34, .011), "cream", .001, R(g.rnd.uniform(-1, 1), "Z"))
    g.cyl((7.14, 10.44, .118), .045, .36, "kraft", 24); g.cyl((7.30, 10.44, .118), .036, .33, "cream", 24)
    with turned(g, 8.46, 10.86, 180): spines(0, .82, 0, .519, fill=.75); spines(0, .82, 0, .119, fill=.93)
    till(g, T(6.225, 10.63, h) @ R(180, "Z"))
    g.box((6.62, 10.40, h + .022), (.085, .150, .026), "black", .007, R(8, "Z")); g.box((6.625, 10.375, h + .036), (.066, .070, .002), "vu", 0, R(8, "Z")); g.text("タッチ", .012, "ink", T(6.625, 10.375, h + .0372) @ R(8, "Z"), .0002, bold=.006, fit=.045)      # card reader on the customers' side
    # records brought in to sell: one crate to go through, one pile already graded
    f = F["Records bought in, on the counter"]; cx = f["x0"] + .22; z = h
    for q in ((cx - .185, cx + .185, 10.36, 10.372, z, z + .18), (cx - .185, cx + .185, 10.728, 10.74, z, z + .24), (cx - .185, cx - .173, 10.36, 10.74, z, z + .24), (cx + .173, cx + .185, 10.36, 10.74, z, z + .24), (cx - .185, cx + .185, 10.36, 10.74, z, z + .010)): g.span(*q, "mid", .002)
    with turned(g, cx, 10.74, 180): bay(0, .045, .30, z + .011, ALL, n=15, lean=9)
    for k in range(9): stock.append(((8.08 + random.uniform(-.006, .006), 10.55 - SL / 2, z + .004 + k * .0052), (math.radians(-90), 0, math.radians(random.uniform(-3, 3))), 1, random.randrange(N_ART)))
    g.box((8.08, 10.43, z + .056), (.10, .07, .001), "yellow", 0, R(8, "Z")); g.text("A-", .030, "ink", T(8.08, 10.43, z + .0568) @ R(8, "Z"), .0003, bold=.012)
    g.box((6.94, 10.52, h + .008), (.34, .15, .016), "mid", .003); g.box((6.94, 10.565, h + .05), (.34, .012, .08), "mid", .003); shown(g, 6.94, 10.52, h + .017, PICK[0], 9, price=False)                                             # now playing
    Mc = T(6.94, 10.445, h + .036) @ R(-12, "X"); g.box(Mc.translation, (.22, .005, .070), "cream", .001, R(-12, "X")); g.text("NOW PLAYING", .020, "terra", Mc @ T(0, -.0028, .011) @ FACE_FRONT, .0004, bold=.012, fit=.18); g.text("今かかっているレコード", .014, "ink", Mc @ T(0, -.0028, -.016) @ FACE_FRONT, .0004, fit=.18)
    g.lathe([(1e-4, 0), (.036, 0), (.038, .003), (.036, .007), (.012, .008), (1e-4, .008)], "iron", T(5.20, 10.36, lo["z1"]), 36); g.lathe([(.0335 * math.cos(math.radians(q)) + 1e-4, .010 + .026 * math.sin(math.radians(q))) for q in range(-6, 91, 8)], "brass", T(5.20, 10.36, lo["z1"]), 40); g.lathe([(.004, .035), (.004, .041), (.0065, .042), (.0065, .046), (1e-4, .048)], "brass", T(5.20, 10.36, lo["z1"]), 18); price_card(g, 4.88, 10.40, lo["z1"], 3, 0, None, .15)           # bell on the low counter
    for k in range(3): M_ = T(5.48 + k * .008, 10.42 + k * .004, lo["z1"] + .001 + k * .0016) @ R(4 * k - 5, "Z"); g.quad_uv(.148, .210, sheet_uv("flyers", k), "print", M_ @ T(0, 0, .0008))
    g.box((6.62, 10.72, h + .060), (.140, .190, .120), "black", .010); g.box((6.62, 10.815, h + .118), (.080, .004, .055), "paper", 0, R(16, "X")); g.box((6.62, 10.798, h + .1205), (.092, .010, .003), "steel", .001)                              # receipt printer
    g.box((6.23, 10.325, h + .008), (.215, .135, .014), "sage_gloss", .005); g.box((6.23, 10.325, h + .0155), (.190, .110, .003), "rubber", .001); [g.cyl((6.18 + k * .031, 10.315 + (k % 2) * .024, h + .0178), .0118, .0018, ("steel", "brass", "steel")[k], 24) for k in range(3)]      # tray for cash
    g.lathe([(1e-4, 0), (.036, 0), (.038, .006), (.012, .012), (.009, .085), (1e-4, .087)], "black", T(5.90, 10.66, h), 28); g.box((5.90, 10.690, h + .125), (.048, .100, .040), "black", .010, R(-22, "X")); g.box((5.90, 10.640, h + .098), (.030, .030, .085), "black", .008, R(18, "X"))      # barcode reader on its stand
    bx, by = 4.83, 11.24                                                                                                       # a sale waiting in a paper carrier
    for q in ((bx - .055, bx - .0545, by - .17, by + .17), (bx + .0545, bx + .055, by - .17, by + .17), (bx - .055, bx + .055, by - .17, by - .1695), (bx - .055, bx + .055, by + .1695, by + .17)): g.span(*q, h, h + .37, "kraft", 0)
    for s in (-1, 1): g.tube(soft([(bx + s * .053, by - .07, h + .355), (bx + s * .050, by - .066, h + .43), (bx + s * .046, by, h + .475), (bx + s * .050, by + .066, h + .43), (bx + s * .053, by + .07, h + .355)], 6), .0028, "ink", 8)
    g.logo("SIDE A", .085, "ink", T(bx - .0553, by, h + .205) @ R(-90, "Z") @ FACE_FRONT, .0004); g.text("RECORDS & LISTENING", .015, "ink", T(bx - .0553, by, h + .135) @ R(-90, "Z") @ FACE_FRONT, .0004, bold=.012)
    for k, i in enumerate((PICK[11], PICK[6])): stock.append(((bx - .012 + k * .014, by, h + .003), (0, 0, math.radians(-90)), 1, i))
    g.obj("Checkout_Counter", C_SHOP)
    # back counter: test turntable, record cleaning, packing
    b, sh = F["Back counter, packing and cleaning"], F["Reserved records shelf"]; g = G(261); x0, x1, y0, y1, h = b["x0"], b["x1"], b["y0"], 13.0, b["z1"]
    g.grain = 0; g.span(x0, x1, y0, y1 - .004, h - .035, h, "pale", .005); g.grain = None; g.span(x0 + .02, x1 - .02, y0 + .05, y1 - .02, 0, .08, "char", 0); g.span(x0, x1, y0 + .024, y1 - .004, .08, h - .035, "sage_paint", .002); n = 7
    for k in range(n): a = x0 + .004 + k * (x1 - x0 - .008) / n; w = (x1 - x0 - .008) / n - .005; g.span(a, a + w, y0 + .006, y0 + .024, .09, h - .045, "sage_paint", .004); g.box((a + w / 2, y0 + .002, h - .10), (.11, .008, .010), "brass", .002)
    g.box((5.80, 12.68, h + .055), (.30, .26, .09), "steel", .005); g.box((5.80, 12.548, h + .055), (.28, .006, .072), "black", .002); [vu_face(g, T(5.80 + s * .068, 12.5445, h + .060) @ FACE_FRONT, .11, .048, 8 * s) for s in (-1, 1)]; [g.cyl((5.70 + q * .066, 12.5445, h + .024), .008, .012, "steel", 14, axis="Y") for q in range(4)]
    g.box((6.62, 12.68, h + .075), (.40, .36, .15), "cream", .010); g.cyl((6.60, 12.68, h + .15), .152, .010, "rubber", 56); g.cyl((6.60, 12.68, h + .16), .150, .0022, "vinyl", 72); g.disc_uv(.050, label_uv(4), "label", T(6.60, 12.68, h + .1624)); g.tube([(6.77, 12.80, h + .15), (6.77, 12.80, h + .20), (6.62, 12.70, h + .20)], .008, "steel", 10); g.tube([(6.765, 12.79, h + .185), (6.615, 12.69, h + .185)], .011, "black", 10)       # vacuum record cleaner
    g.lathe([(1e-4, 0), (.030, 0), (.030, .13), (.012, .155), (.012, .18), (1e-4, .18)], "sage_gloss", T(6.95, 12.62, h), 24); g.box((7.06, 12.60, h + .02), (.10, .045, .040), "walnut", .008); g.box((7.06, 12.60, h + .003), (.095, .042, .006), "indigo", 0)
    for k in range(8): g.box((7.50, 12.68, h + .004 + k * .0065), (.36, .36, .006), "kraft", .001, R(g.rnd.uniform(-1.5, 1.5), "Z"))                                              # mailers, tape, knife
    g.lathe([(.026, 0), (.048, 0), (.048, .045), (.026, .045)], "kraft", T(7.44, 12.58, h + .053), 32); g.cyl((7.86, 12.50, h + .055), .050, .42, "kraft", 28, axis="X"); [g.box((x, 12.50, h + .05), (.014, .11, .10), "iron", .002) for x in (7.85, 8.29)]; plant(g, T(8.24, 12.76, h), .26, 16, "leaf2", "cream", .8, .070)
    g.span(x0, x1, sh["y0"], y1 - .004, sh["z1"] - .024, sh["z1"], "pale", .003); g.span(x0, x1, sh["y0"], y1 - .004, sh["z0"], sh["z0"] + .024, "pale", .003); zm = sh["z0"] + .45; g.span(x0, x1, sh["y0"], y1 - .004, zm, zm + .022, "pale", .003); g.span(x0, x1, y1 - .016, y1 - .004, sh["z0"], sh["z1"], "sage_paint", .002); m = 8
    for k in range(m + 1): x = min(max(x0 + k * (x1 - x0) / m, x0 + .010), x1 - .010); g.span(x - .010, x + .010, sh["y0"], y1 - .012, sh["z0"] + .02, sh["z1"] - .02, "pale", .002)
    names = ["ITO", "NAO", "LENA", "木村", "SATO", "M&J", "PETE", "RUI"]
    for k in range(m):
        a, e = x0 + k * (x1 - x0) / m + .012, x0 + (k + 1) * (x1 - x0) / m - .012
        spines(a, e, sh["y0"] + .015, sh["z0"] + .025, fill=(.55, 1, .34, .78, 1, .62, .90, .45)[k])                                       # reserved for customers, name on the shelf edge
        g.box(((a + e) / 2, sh["y0"] - .001, sh["z0"] + .012), (.12, .003, .020), "cream", 0); g.text(names[k], .013, "ink", T((a + e) / 2, sh["y0"] - .0028, sh["z0"] + .012) @ FACE_FRONT, .0003, bold=.01, fit=.09)
        if k in (1, 3, 4, 6): shown(g, (a + e) / 2, sh["y0"] + .10, zm + .024, {1: 41, 3: 19, 4: 8, 6: 22}[k], 9, price=False)
        else: spines(a, e, sh["y0"] + .015, zm + .024, fill={0: 1, 2: .70, 5: 1, 7: .86}[k])
    g.obj("Back_Counter", C_SHOP); turntable("TT_Shop", C_SHOP, T(5.26, 12.70, h), "pale", ("hero", PICK[0]))
    # gates at both ends: self-closing, at counter height
    for d in P.DOORS:
        if not d["name"].startswith("Counter gate"): continue
        def gate(g, w, hh):
            g.span(.006, w - .006, -.018, .018, .10, hh - .035, "sage_paint", .003); g.span(0, w - .004, -.026, .026, hh - .035, hh, "pale", .005); g.box((w / 2, -.0205, .60), (.24, .004, .07), "cream", .001); g.text("STAFF", .030, "ink", T(w / 2, -.0228, .60) @ FACE_FRONT, .0006, bold=.014, fit=.18); g.box((w / 2, .0205, .60), (.24, .004, .07), "cream", .001)
            for z in (.18, hh - .14): g.cyl((-.004, 0, z), .012, .08, "brass", 14)
        hang(d, gate, 0, C_SHOP)


DOMES = [(x, y, 2.05) for x in (5.10, 7.45) for y in (4.05, 5.50, 6.95)]                                  # over the islands: underside heights
COUNTER_LAMPS = [(x, 10.50, 2.10) for x in (5.30, 6.95, 8.05)]
SPOTS = [((x, 2.35, 2.62), t) for x, t in ((4.35, (4.9, 1.65, .95)), (5.40, (5.4, 1.65, .95)), (6.75, (6.72, .27, .95)), (7.95, (7.72, .27, .95)), (9.05, (8.75, .27, .8)))] + [((3.75, y, 2.62), (3.0, y + .1, .55)) for y in (5.30, 6.10)]
SPOTS += [((1.05, y, 2.80), (.10, y, 1.45)) for y in (9.35, 10.25, 11.15, 12.05)] + [((2.10, y, 2.80), (2.10, y, .85)) for y in (10.05, 11.05)] + [((x, 11.95, 2.80), (x, 12.80, 1.75)) for x in (5.3, 6.6, 7.9)]
WALL_SPOTS = [((8.62, y, 2.62), (9.56, y, 1.52)) for y in (3.85, 4.95, 6.05, 7.15)]                      # on the records along the party wall
HALL_LAMPS = [(1.50, .95, 2.80), (1.50, 2.60, 2.80)]


def fittings():
    for k, (x, y, z) in enumerate(DOMES): pendant(f"Pendant_Dome_{k + 1}", x, y, z + .075, 2.80 if y < P.LOFT_Y else P.roof_z(y) - .10, .18, "sage_gloss")
    for k, (x, y, z) in enumerate(COUNTER_LAMPS): pendant(f"Pendant_Counter_{k + 1}", x, y, z + .075, P.FLAT, .13, "cream")
    g = G(270)
    for q in ((4.10, 9.30, 2.34, 2.36, 2.70, 2.80), ): g.span(*q[:4], 2.715, 2.745, "black", .002); [g.tube([(x, 2.35, 2.74), (x, 2.35, 2.80)], .005, "black", 6) for x in (4.2, 5.8, 7.4, 9.2)]
    g.span(3.74, 3.76, 4.7, 6.2, 2.715, 2.745, "black", .002); [g.tube([(3.75, y, 2.74), (3.75, y, 2.80)], .005, "black", 6) for y in (4.8, 6.1)]
    g.span(1.04, 1.06, 9.0, 12.4, 2.895, 2.925, "black", .002); g.span(2.09, 2.11, 9.7, 11.4, 2.895, 2.925, "black", .002); g.span(5.0, 8.2, 11.94, 11.96, 2.895, 2.925, "black", .002); [g.tube([(x, y, 2.92), (x, y, P.FLAT)], .005, "black", 6) for x, y in ((1.05, 9.2), (1.05, 12.2), (2.1, 9.8), (2.1, 11.3), (5.1, 11.95), (8.1, 11.95))]
    g.span(8.61, 8.63, 3.45, 7.55, 2.715, 2.745, "black", .002); [g.tube([(8.62, y, 2.74), (8.62, y, 2.80 if y < P.LOFT_Y else P.roof_z(y) - .10)], .005, "black", 6) for y in (3.6, 5.5, 7.4)]
    for p, t in SPOTS + WALL_SPOTS:
        q = (Vector(t) - Vector(p)).to_track_quat("Z", "Y").to_matrix().to_4x4(); g.tube([(p[0], p[1], p[2] + .11), p], .006, "black", 8)
        g.lathe([(1e-4, -.045), (.024, -.045), (.030, -.036), (.030, .050), (.027, .050), (.027, .024), (1e-4, .022)], "black", T(*p) @ q, 24); g.lathe([(1e-4, .025), (.024, .025)], "bulb", T(*p) @ q, 18)
    for x, y, z in HALL_LAMPS: g.lathe([(1e-4, 0), (.10, 0), (.10, -.045), (.092, -.05), (.088, -.045), (.088, -.012), (1e-4, -.012)], "cream", T(x, y, z), 36); g.lathe([(1e-4, -.030), (.086, -.030)], "lamp", T(x, y, z), 32)
    for x, a in ((3.42, 208), (6.05, 180)):                                                                                    # shop loudspeakers over the front windows
        M_ = T(x, .26, 2.30) @ R(a, "Z"); speaker(g, M_, .46, "walnut"); g.box((x, .012, 2.48), (.09, .016, .09), "iron", .002); g.tube([(x, .02, 2.48), (x, .20, 2.48)], .010, "iron", 10)
    for p, t, a in (((.34, 12.72, 2.42), (6.2, 11.3, 1.5), (.002, 12.80, 2.60)), ((9.25, .34, 2.40), (6.2, 11.3, 1.5), (9.25, .003, 2.60))):      # convex mirrors: from the till one sees the singles corner and the listening places
        M_ = T(*p) @ (Vector(t) - Vector(p)).to_track_quat("Z", "Y").to_matrix().to_4x4(); g.lathe([(1e-4, .062), (.06, .0585), (.12, .047), (.17, .030), (.205, .010), (.210, .004)], "mirror", M_, 56); g.lathe([(1e-4, -.016), (.222, -.012), (.222, .008), (.218, .014), (.206, .014)], "black", M_, 56); g.tube([M_ @ Vector((0, 0, -.014)), a], .009, "black", 10); g.cyl(a, .034, .008, "black", 24, axis="X" if a[0] < 1 else "Y")
    for x, y, F_ in ((3.85, 12.992, FACE_FRONT), ):                                                                               # door to the lift: contact, lamp and buzzer, heard at the till
        g.box((x, y - .020, 2.325), (.150, .044, .090), "cream", .008); g.lathe([(1e-4, .024), (.012, .021), (.017, .012), (.018, 0)], "led", T(x + .045, y - .042, 2.325) @ FACE_FRONT, 24); [g.box((x - .030, y - .0425, 2.305 + q * .010), (.050, .002, .004), "slot", 0) for q in range(5)]
    g.obj("Shop_Fittings", C_SHOP)


def build(): entrance(); islands(); step_chest(); new_arrivals(); listening_bar(); singles(); checkout(); fittings()
