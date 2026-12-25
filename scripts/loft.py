"""Listening loft: a small library before the door, one good pair of loudspeakers with a sofa and tatami in front of them, two headphone places over the shop."""
from shell import *

L0 = LF
F_ = {q["name"]: q for q in P.FURN if q["lv"] == "L"}


def books(g, x0, x1, y, z, h, dp=.20, fill=1.0):
    """Books and magazines standing along +X, spines towards -Y."""
    x = x0; cols = ("terra", "cream", "sage_paint", "indigo", "ink", "mustard", "kraft", "paper", "wool", "brick")
    while x < x0 + (x1 - x0) * fill - .05:
        n = g.rnd.randint(1, 6); w = g.rnd.uniform(.010, .034); hh = h * g.rnd.uniform(.70, .96); m = g.rnd.choice(cols); d_ = dp * g.rnd.uniform(.72, .98)
        for k in range(n):
            if x + w > x1: return
            g.span(x + .0004, x + w - .0004, y, y + d_, z, z + hh, m, .0015); g.box((x + w / 2, y - .0002, z + hh * .78), (w * .55, .0006, hh * .12), "paper" if m not in ("paper", "cream", "kraft") else "ink", 0); x += w


def library():
    f = F_["Lobby bookcase"]; g = G(300); w, dp, h = f["y1"] - f["y0"], f["x1"], f["z1"]
    with turned(g, dp, f["y0"], 90, L0):
        n = 6; bw = w / n
        for k in range(n + 1): x = min(max(k * bw, .010), w - .010); g.span(x - .010, x + .010, 0, dp - .004, 0, h, "pale", .003)
        for z in (.0, .40, .80, 1.20, h - .022): g.span(0, w, 0, dp - .004, z, z + .022, "pale", .003)
        g.span(0, w, dp - .012, dp - .004, 0, h, "paper_white", 0)
        for k in range(n):
            a, b = k * bw + .012, (k + 1) * bw - .012
            for r, z in enumerate((.022, .422)): spines(a, b, .010, z + .001, fam=(fam("jjazz", "spiritual"), fam("ambient", "electronic"), fam("citypop"), fam("dub", "house"), fam("experimental"), fam("shoegaze", "dreampop"))[k], fill=(1, .86, .93)[(k + r) % 3])
            if k in (1, 4): face_out((a + b) / 2, .10, .823, (17, 45)[k == 4], 9)
            else: books(g, a, b, .03, .822, .30, .22, (.9, .7, 1, .8)[k % 4])
            if k in (0, 2, 5): books(g, a, b, .03, 1.222, .29, .22, (.75, .95, .6)[k % 3])
            elif k == 1: plant(g, T((a + b) / 2, .16, 1.222), .24, 16, "leaf2", "cream", .7, .060)
            else: [g.box(((a + b) / 2 + (.02 if k == 4 else 0), .15, 1.222 + (.017 if k == 3 else .026) + j * (.036 if k == 3 else .054)), ((.24, .20, .034) if k == 3 else (.29 - .03 * j, .21, .052)), (("kraft", "cream", "sage_paint", "kraft") if k == 3 else ("indigo", "kraft", "cream"))[j], .003, R(g.rnd.uniform(-3, 3), "Z")) for j in range(4 if k == 3 else 2)]
        g.box((w / 2, dp - .018, h + .165), (1.86, .018, .200), "cream", .004); g.text("LENDING LIBRARY", .090, "ink", T(w / 2 - .30, dp - .0275, h + .165) @ FACE_FRONT, .0012, bold=.014); g.text("貸出棚", .080, "terra", T(w / 2 + .64, dp - .0275, h + .165) @ FACE_FRONT, .0012, bold=.008); [g.box((w / 2 + s * .80, dp - .012, h + .035), (.03, .010, .08), "iron", .001) for s in (-1, 1)]
    b = F_["Lobby bench"]; g.grain = 1; g.span(b["x0"], b["x1"], b["y0"], b["y1"], L0 + b["z1"] - .04, L0 + b["z1"], "pale", .006); g.grain = None; [g.span(b["x0"] + .03, b["x1"] - .03, y - .018, y + .018, L0, L0 + b["z1"] - .04, "sage_paint", .004) for y in (b["y0"] + .12, b["y1"] - .12)]; g.span(b["x0"] + .04, b["x1"] - .04, b["y0"] + .14, b["y1"] - .14, L0 + .14, L0 + .158, "pale", .002)
    for k, (y, m) in enumerate(((2.72, "ink"), (3.05, "cream"))):                                                       # slippers for the tatami
        for s in (-1, 1): g.box((2.74, y + s * .055, L0 + .172), (.24, .085, .026), m, .012); g.box((2.68, y + s * .055, L0 + .192), (.10, .085, .030), "wool", .012)
    M = T(XS - .012, 3.92, L0 + 1.55) @ R(-90, "Z"); g.box(M.translation, (.012, .46, .30), "cream", .003)
    for t_, h_, m_, z in (("試聴室", .070, "ink", .055), ("LISTENING ROOM", .034, "ink", -.015), ("PHONES OFF, PLEASE", .024, "terra", -.070)): g.text(t_, h_, m_, M @ T(0, -.0065, z) @ FACE_FRONT, .001, bold=.01, fit=.36)
    g.obj("Loft_Library", C_LOFT)


def sofa(g, M, w, d, mat):
    """Deep sofa facing -Y, loose cushions on a walnut frame."""
    Rm = M.to_3x3().to_4x4(); B = lambda c, s, m, b=.012: g.box(M @ Vector(c), s, m, b, Rm)
    B((0, 0, .185), (w, d, .07), "walnut"); [g.tube([M @ Vector((sx * (w / 2 - .08), sy * (d / 2 - .08), .15)), M @ Vector((sx * (w / 2 - .06), sy * (d / 2 - .06), 0))], .018, "walnut", 12) for sx in (-1, 1) for sy in (-1, 1)]
    n = 3; cw = (w - .24) / n
    for k in range(n):
        x = -w / 2 + .12 + (k + .5) * cw; upholstery(g, M @ T(x, -.07, .222), cw - .008, d - .20, .19, mat, crown=.020); upholstery(g, M @ T(x, d / 2 - .20, .40) @ R(78, "X") @ T(0, .16, 0), cw - .008, .36, .14, mat, crown=.022)
    for s in (-1, 1): upholstery(g, M @ T(s * (w / 2 - .055), 0, .222), .11, d - .02, .32, mat, r=.04, crown=.006)
    B((0, d / 2 - .025, .42), (w - .02, .035, .44), "walnut", .010)


def curtain(g, x0, x1, y, z0, z1, mat, amp=.045, folds=9):
    n = folds * (12 if folds < 8 else 9); P_ = [(x0 + (x1 - x0) * k / n, y + amp * math.sin(TAU * folds * k / n) * (.8 + .2 * math.sin(k * .7))) for k in range(n + 1)]; rows = 6; vs = [(x, y + (yy - y) * (1 + .15 * r / rows), z1 + (z0 - z1) * r / rows) for r in range(rows + 1) for x, yy in P_]
    g.add(vs, [[r * (n + 1) + k, r * (n + 1) + k + 1, (r + 1) * (n + 1) + k + 1, (r + 1) * (n + 1) + k] for r in range(rows) for k in range(n)], mat, None, None, True); xs = [x0 + (x1 - x0) * (j + .5) / folds for j in range(folds)]; [g.lathe([(.0125, -.0022), (.0165, -.0022), (.0165, .0022), (.0125, .0022)], "brass", T(x, y, z1 + .032) @ R(90, "Y"), 22) for x in xs]; [g.box((x, y, z1 + .004), (.006, .009, .026), "brass", .001) for x in xs]      # a ring at every fold


SMALL = ((1.55, 1.90, L0 + 2.30), (8.70, 3.85, L0 + 2.42)); FLOOR_LAMP = (6.36, 1.60, L0 + 1.46); LANTERN = (5.10, 3.00, L0 + 2.62); DESK_LAMP = (6.60, 5.98, L0 + 1.10)


def listening_room():
    g = G(310)
    for n_, s in (("Loudspeaker left", 1), ("Loudspeaker right", -1)):                                                  # large pair on plinths, turned a little towards the sofa
        f = F_[n_]; x, y = (f["x0"] + f["x1"]) / 2, (f["y0"] + f["y1"]) / 2; M = T(x - .01, y, L0) @ R(90 + s * 22, "Z"); g.box(M @ Vector((0, .02, .05)), (.50, .46, .10), "walnut", .006, M.to_3x3().to_4x4()); speaker(g, M @ T(0, 0, .10), 1.28, "walnut", s)
    f = F_["Equipment console"]; w, dp, h = f["y1"] - f["y0"], f["x1"] - f["x0"], f["z1"]
    with turned(g, f["x1"], f["y0"], 90, L0):
        for x in (.012, w / 3, 2 * w / 3, w - .012): g.span(x - .012, x + .012, 0, dp, .06, h, "walnut", .003)
        for z in (.06, .40 + .0, h - .026): g.span(0, w, 0, dp, z, z + .026, "walnut", .003) if z != .40 else g.span(w / 3, w, 0, dp, z, z + .020, "walnut", .003)
        g.span(.03, w - .03, .04, dp - .04, 0, .06, "char", 0); spines(.026, w / 3 - .014, .02, .088, fam=fam("jjazz", "spiritual"), fill=.93)
        for k in (0, 1):                                                                                                   # power amplifiers with meters, one a side
            x = w / 3 * (1.5 + k); g.box((x, dp / 2 + .015, .18), (.42, .33, .15), "steel", .006); g.box((x, .0705, .18), (.424, .010, .152), "black", .002); [vu_face(g, T(x + s * .095, .0648, .195) @ FACE_FRONT, .16, .070, (-14, 6, 9, -6)[k * 2 + (s > 0)]) for s in (-1, 1)]; g.cyl((x, .060, .13), .012, .014, "steel", 18, axis="Y"); g.cyl((x + .165, .0640, .13), .004, .004, "led", 12, axis="Y")
        x = w * 5 / 6; g.box((x, dp / 2, .467), (.40, .30, .085), "black", .005); [g.cyl((x - .15 + k * .075, dp / 2 - .156, .467), .015, .016, "brass", 24, axis="Y") for k in range(5)]; [g.cyl((x + s_ * .16, dp / 2 + q, .4215), .012, .006, "rubber", 14) for s_ in (-1, 1) for q in (-.10, .10)]                    # preamplifier in one bay, the discs for tonight in the other
        for k, i_ in enumerate((5, 3, 7, 13)): stock.append(((w / 2 + .02 * k - .03, dp / 2 + SL / 2 - .02, .4215 + .002 + k * .0062), (math.radians(-90), 0, math.radians(3 * k - 4)), 1, i_))
        vx = w - .27; g.box((vx, dp / 2 + .01, h + .042), (.40, .28, .060), "steel", .008); g.box((vx, dp / 2 - .132, h + .042), (.38, .004, .046), "walnut", .002); [g.cyl((vx + s_ * .16, dp / 2 + q, h), .014, .012, "rubber", 16) for s_ in (-1, 1) for q in (-.10, .11)]; [g.cyl((vx + s_ * .05, dp / 2 - .137, h + .042), .013, .014, "brass", 24, axis="Y") for s_ in (-1, 1)]; g.box((vx + .15, dp / 2 - .1345, h + .042), (.008, .003, .008), "led", 0)      # valve amplifier for the headphone desk: chassis, transformers, four glowing valves
        [g.box((vx + q, dp / 2 + .085, h + .072 + z_ / 2), (.095, .085, z_), "black", .008) for q, z_ in ((-.12, .085), (0, .100), (.12, .085))]
        for k in range(4): v = T(vx - .1125 + k * .075, dp / 2 - .045, h + .068); g.cyl(tuple(v.translation), .018, .010, "black", 16); g.lathe([(.016, .009), (.021, .028), (.021, .078), (.013, .092), (1e-4, .100)], "glass", v, 20); g.box(v @ Vector((0, 0, .045)), (.020, .011, .044), "iron", .003); [g.tube([v @ Vector((q * .0068, -.008, .018)), v @ Vector((q * .0068, -.008, .064))], .0011, "filament", 6) for q in (-1, 1)]
    t_ = F_["Turntable shelf on the wall"]; g.span(XR, t_["x1"], t_["y0"], t_["y1"], L0 + .795, L0 + .84, "walnut", .004); [g.span(XR, XR + .30, y - .015, y + .015, L0 + .70, L0 + .795, "iron", .003) for y in (t_["y0"] + .06, t_["y1"] - .06)]
    f = F_["Sofa"]; sofa(g, T((f["x0"] + f["x1"]) / 2, (f["y0"] + f["y1"]) / 2, L0) @ R(-90, "Z"), f["y1"] - f["y0"], f["x1"] - f["x0"], "wool")
    f = F_["Low table"]; g.grain = 1; g.span(f["x0"], f["x1"], f["y0"], f["y1"], L0 + .288, L0 + .32, "walnut", .008); g.grain = None; [g.tube([(x, y, L0 + .29), (x + (.02 if x > 5 else -.02), y + (.02 if y > 3 else -.02), L0)], .014, "walnut", 12) for x in (f["x0"] + .06, f["x1"] - .06) for y in (f["y0"] + .07, f["y1"] - .07)]
    mug(g, 5.20, 2.72, L0 + .32, "terra_gloss"); stock.append(((5.09, 3.06 - SL / 2 + .02, L0 + .323), (math.radians(-90), 0, math.radians(8)), 1, 5))
    n = 34; rx0, rx1, ry0, ry1 = 4.12, 5.96, 1.72, 4.28; g.span(rx0, rx1, ry0, ry1, L0, L0 + .009, "wool", .003)                         # rug, thin and bound, with a cream border
    for a, b, c_, d_ in ((rx0 + .05, rx1 - .05, ry0 + .05, ry0 + .075), (rx0 + .05, rx1 - .05, ry1 - .075, ry1 - .05), (rx0 + .05, rx0 + .075, ry0 + .075, ry1 - .075), (rx1 - .075, rx1 - .05, ry0 + .075, ry1 - .075)): g.span(a, b, c_, d_, L0 + .009, L0 + .0098, "cream", 0)
    for f in [q for q in P.FURN if q["name"].startswith("Curtain, ")]: curtain(g, f["x0"] + .03, f["x1"] - .03, (f["y0"] + f["y1"]) / 2, L0 + .03, L0 + 2.10, "cream", .044, 10)      # drawn aside, two at the window and two at the glass
    x, y, z = FLOOR_LAMP; g.lathe([(1e-4, 0), (.14, 0), (.14, .016), (.02, .026), (1e-4, .026)], "iron", T(x, y, L0), 36)
    for y_, x1_, wall_ in ((.10, 6.18, .004), (6.14, 5.57, 6.205)):                                                          # one rail over the whole window, one along the glass as far as the desk: drawn, the cloth covers them
        g.tube([(3.15, y_, L0 + 2.132), (x1_, y_, L0 + 2.132)], .011, "brass", 14); [g.lathe([(1e-4, -.016), (.016, -.012), (.020, 0), (.016, .012), (1e-4, .016)], "brass", T(e, y_, L0 + 2.132) @ R(90, "Y"), 24) for e in (3.15, x1_)]
        for x_ in (3.26, (3.15 + x1_) / 2, x1_ - .10): g.tube([(x_, wall_, L0 + 2.150), (x_, y_, L0 + 2.150)], .007, "brass", 10); g.lathe([(.0115, -.008), (.0175, -.008), (.0175, .008), (.0115, .008)], "brass", T(x_, y_, L0 + 2.132) @ R(90, "Y"), 22); g.cyl((x_, wall_ + (.003 if wall_ < 1 else -.003), L0 + 2.150), .024, .006, "brass", 24, axis="Y"); g.tube([(x, y, L0 + .02), (x, y, z + .10)], .009, "brass", 12); g.lathe([(.135, 0), (.175, -.20), (.172, -.20), (.132, 0)], "andon", T(x, y, z + .10), 40); g.lathe([(1e-4, -.10), (.030, -.08), (.030, -.03), (1e-4, -.01)], "bulb", T(x, y, z), 20)
    f = F_["Air unit, loft"]; g.span(f["x0"], f["x1"], .004, f["y1"], L0 + .08, L0 + f["z1"], "cream", .012); [g.box(((f["x0"] + f["x1"]) / 2, .06 + k * .022, L0 + f["z1"]), (.58, .010, .003), "slot", 0) for k in range(6)]; [g.span(x, x + .05, .03, .18, L0, L0 + .08, "iron", .002) for x in (f["x0"] + .06, f["x1"] - .11)]
    g.obj("Listening_Room", C_LOFT); turntable("TT_Loft", C_LOFT, T(3.335, 3.0, L0 + .84) @ R(90, "Z"), "walnut", ("hero", 5))
    # tatami platform with a low table
    f = F_["Tatami platform"]; x0, x1, y0, y1, h = f["x0"], f["x1"], f["y0"], f["y1"], f["z1"]; g = G(320); g.span(x0, x1, y0, y1, L0 + .04, L0 + h - .055, "pale", .004); g.span(x0 + .05, x1 - .02, y0 + .05, y1 - .05, L0, L0 + .04, "char", 0)
    for q in ((x0, x0 + .06, y0, y1), (x1 - .06, x1, y0, y1), (x0 + .06, x1 - .06, y0, y0 + .06), (x0 + .06, x1 - .06, y1 - .06, y1)): g.span(*q, L0 + h - .055, L0 + h, "pale", .004)
    a0, a1, b0, b1 = x0 + .06, x1 - .06, y0 + .06, y1 - .06; m = (b1 - b0) / 4
    for k in range(4):
        p, q = b0 + k * m + .001, b0 + (k + 1) * m - .001; g.span(a0 + .001, a1 - .001, p, q, L0 + h - .055, L0 + h - .003, "tatami", .003)
        for yy in (p + .0135, q - .0135): g.span(a0 + .001, a1 - .001, yy - .013, yy + .013, L0 + h - .003, L0 + h - .001, "wool", 0)
    [g.box((x0 - .001, y, L0 + .15), (.003, .10, .014), "slot", 0) for y in (1.7, 2.6, 3.5, 4.4)]                                         # drawers underneath, for blankets and test pressings
    t_ = F_["Tea table"]; z = L0 + h; xm, ym = (t_["x0"] + t_["x1"]) / 2, (t_["y0"] + t_["y1"]) / 2; g.grain = 1; g.span(t_["x0"], t_["x1"], t_["y0"], t_["y1"], z + .29, z + .32, "mid", .010); g.grain = None; [g.span(x - .022, x + .022, y - .022, y + .022, z, z + .29, "mid", .006) for x in (t_["x0"] + .07, t_["x1"] - .07) for y in (t_["y0"] + .07, t_["y1"] - .07)]
    for (x, y, r, mt) in ((8.10, 2.72, 88, "mustard"), (8.10, 3.33, 93, "indigo"), (8.72, 2.22, 4, "brick"), (8.72, 3.84, -3, "plum")): M_ = T(x, y, z) @ R(r, "Z"); upholstery(g, M_, .50, .50, .070, mt, r=.085, crown=.011); g.lathe([(1e-4, .004), (.009, .003), (.013, 0), (.013, -.003)], mt, M_ @ T(0, 0, .081), 14)
    tp = T(xm + .08, ym + .14, z + .32) @ R(-28, "Z"); body = soft([(.034, .002, 0), (.050, .010, 0), (.0655, .034, 0), (.066, .056, 0), (.054, .080, 0), (.036, .092, 0)], 9)                    # teapot with a side handle
    g.lathe([(1e-4, 0), (.034, 0)] + [(p.x, p.y) for p in body] + [(1e-4, .092)], "sage_gloss", tp, 56); g.lathe([(p.x, p.y) for p in soft([(.0372, .0895, 0), (.0385, .0925, 0), (.034, .0985, 0), (.022, .1040, 0), (.0095, .1065, 0), (.0068, .1085, 0)], 6)] + [(p.x, p.y) for p in soft([(.0068, .1085, 0), (.0078, .1105, 0), (.0112, .1155, 0), (.0116, .1190, 0), (.0092, .1235, 0), (.0045, .1258, 0), (1e-4, .1263, 0)], 6)][1:], "sage_gloss", tp, 64)
    P_ = soft([(.050, 0, .040), (.074, 0, .050), (.088, 0, .072), (.099, 0, .090)], 6)
    for k in range(len(P_) - 1): r0, r1 = (.0125 - .0065 * q / (len(P_) - 1) for q in (k, k + 1)); a_, b_ = tp @ P_[k], tp @ P_[k + 1]; q_ = (b_ - a_).to_track_quat("Z", "Y").to_matrix().to_4x4(); g.lathe([(r0, 0), (r1, (b_ - a_).length)], "sage_gloss", Matrix.Translation(a_) @ q_, 24)
    g.tube(soft([tp @ Vector(q) for q in ((0, -.060, .056), (0, -.085, .066), (0, -.115, .080), (0, -.140, .092))], 5), .0095, "sage_gloss", 18)
    stock.append(((xm - .135 - SL / 2, ym - .225, z + .3235), (math.radians(-90), 0, math.radians(-83)), 1, 0))                    # what is playing lies on the table
    for k, (dx, dy) in enumerate(((-.12, .16), (.02, .35), (.20, -.02))): g.lathe([(1e-4, .004), (.022, .004), (.031, .055), (.0285, .055), (.020, .010), (1e-4, .010)], "porcelain", T(xm + dx, ym + dy, z + .32), 26); g.lathe([(1e-4, .040), (.0275, .040)], "liquor3", T(xm + dx, ym + dy, z + .32), 22)
    g.obj("Tatami_Platform", C_LOFT)
    # two places with headphones over the shop
    f = F_["Headphone desk"]; g = G(330); h = f["z1"]; g.grain = 0; g.span(f["x0"], f["x1"], f["y0"], f["y1"], L0 + h - .038, L0 + h, "pale", .006); g.grain = None; [g.span(x - .02, x + .02, f["y0"] + .04, f["y1"] - .02, L0, L0 + h - .038, "sage_paint", .004) for x in (f["x0"] + .06, f["x1"] - .06)]
    g.tube([(f["x0"] + .06, 6.05, L0 + .25), (f["x1"] - .06, 6.05, L0 + .25)], .010, "iron", 8)
    for k, x in enumerate((6.10, 7.10)): stool(g, T(x, 5.44, L0) @ R(30 * k, "Z"), "pale", .46); hx = x + .33; g.tube([(hx, 5.98, L0 + h), (hx, 5.98, L0 + h + .25), (hx, 5.96, L0 + h + .27), (hx, 5.90, L0 + h + .27)], .006, "brass", 10); g.cyl((hx, 5.98, L0 + h), .034, .008, "brass", 24); headphones(g, T(hx, 5.915, L0 + h + .19)); g.box((hx - .02, 5.78, L0 + h + .022), (.075, .10, .044), "sage_gloss", .005); g.cyl((hx - .02, 5.73, L0 + h + .024), .013, .012, "steel", 16, axis="Y"); cable(g, soft([(hx + .075, 5.905, L0 + h + .135), (hx + .108, 5.86, L0 + h + .05), (hx + .090, 5.76, L0 + h + .004), (hx + .030, 5.695, L0 + h + .004), (hx - .006, 5.705, L0 + h + .014), (hx - .008, 5.728, L0 + h + .020)], 5), .0022); cable(g, soft([(hx - .055, 5.80, L0 + h + .02), (hx - .085, 5.84, L0 + h + .004), (hx - .11, 5.96, L0 + h + .004), (hx - .20, 6.03, L0 + h + .004)], 5), .0022)
    g.obj("Headphone_Desk", C_LOFT)
    for k, x in enumerate((6.05, 7.05)): turntable(f"TT_Desk_{k + 1}", C_LOFT, T(x - .02, 5.90, L0 + h), ("pale", "sage_gloss")[k], ("hero", (40, 43)[k]))
    g = G(33); n = 84; r = .45; prof = [(r * math.sin(math.pi * (i / n * .90 + .05)) * (1 + .006 * math.sin(math.pi * i / 4) ** 2), -r * .92 * math.cos(math.pi * (i / n * .90 + .05))) for i in range(n + 1)]                      # paper lantern, 90 cm
    g.lathe(prof, "andon", None, 96); [g.lathe([(.060, s * r * .915), (.075, s * r * .915), (.075, s * r * .915 + .012), (.060, s * r * .915 + .012)], "iron", None, 28) for s in (-1, 1)]; g.tube([(0, 0, r * .9), (0, 0, P.roof_z(LANTERN[1]) - LANTERN[2])], .004, "black", 6)
    for k, (x, y, z) in enumerate(SMALL):
        h = G(34 + k); q = .19; h.lathe([(q * math.sin(math.pi * (i / 26 * .88 + .06)) * (1 + .006 * (i % 2)), -q * .90 * math.cos(math.pi * (i / 26 * .88 + .06))) for i in range(27)], "andon", None, 44); h.tube([(0, 0, q * .86), (0, 0, P.roof_z(y) - z)], .003, "black", 6); h.obj(f"Loft_Small_Lantern_{k + 1}", C_LOFT, T(x, y, z)).visible_shadow = False
    lan = g.obj("Loft_Lantern", C_ANIM, T(*LANTERN)); lan.visible_shadow = False


def build(): library(); listening_room()
