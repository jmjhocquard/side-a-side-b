"""Washrooms and everything the staff and the musicians use: stores, backstage, green room, staff room, stock and packing."""
from shell import *

B, A = BF, 0.0
FB = {q["name"]: q for q in P.FURN if q["lv"] == "B"}; FG = {q["name"]: q for q in P.FURN if q["lv"] == "G"}


def pan(g, M, dp=.62, h=.42):
    """WC pan facing -Y with its back at y = 0: bowl, seat, lid, flush plate on the wall."""
    n = 40; yc = -dp + .20; out = lambda k, t: [(.185 * k * math.cos(q), (yc if math.sin(q) < 0 else yc + (dp - .24) * 0) + (.20 * k * math.sin(q) if math.sin(q) < 0 else (dp - .24) * k * math.sin(q) * .92), t) for q in (TAU * i / n for i in range(n))]
    R_ = [out(.62, 0), out(.60, .10), out(.74, .24), out(.98, h - .05), out(1.0, h - .025), out(.97, h - .020)]; g.add([v for r in R_ for v in r], [[a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i] for a in range(5) for i in range(n)] + [[5 * n + i for i in range(n)]], "porcelain", M)
    S_ = [out(1.02, h - .018), out(1.02, h - .004), out(1.0, h), out(.02, h)]; g.add([v for r in S_ for v in r], [[a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i] for a in range(3) for i in range(n)] + [[3 * n + i for i in range(n)]], "cream", M)
    Rm = M.to_3x3().to_4x4(); g.box(M @ Vector((0, -.055, .20)), (.30, .11, .40), "porcelain", .02, Rm); g.box(M @ Vector((0, -.004, 1.02)), (.24, .008, .16), "steel", .004, Rm); g.box(M @ Vector((-.045, -.0095, 1.02)), (.08, .004, .11), "cream", .002, Rm); g.box(M @ Vector((.055, -.0095, 1.02)), (.045, .004, .11), "cream", .002, Rm)


def spout(g, M, x, z, tap="brass"):
    """Mixer: body, spout over the bowl, lever on top."""
    g.lathe([(1e-4, 0), (.021, 0), (.021, .006), (.0145, .012), (.0145, .070), (.0125, .078), (1e-4, .080)], tap, M @ T(x, -.048, z), 32); g.tube(soft([M @ Vector(q) for q in ((x, -.048, z + .050), (x, -.072, z + .082), (x, -.120, z + .088), (x, -.150, z + .078), (x, -.156, z + .062))], 5), .0085, tap, 16); g.box(M @ Vector((x, -.030, z + .090)), (.013, .060, .008), tap, .003, M.to_3x3().to_4x4() @ R(-14, "X"))


def basin(g, M, w, d, z, tap="brass", taps=(0,)):
    """Wall basin facing -Y, back at y = 0: hollow bowl with a drain, trap, mixers at `taps`."""
    Rm = M.to_3x3().to_4x4(); B_ = lambda c, s, m="porcelain", b=.006: g.box(M @ Vector(c), s, m, b, Rm); t = .022
    def ring_(x, y0, y1, r, zz): return [(sx * (x - r) + r * math.cos(math.radians(a0 + q * 15)), (y1 - r if a0 in (0, 90) else y0 + r) + r * math.sin(math.radians(a0 + q * 15)), zz) for a0, sx in ((0, 1), (90, -1), (180, -1), (270, 1)) for q in range(7)]
    hw, deck = w / 2, .095; yi0, yi1, xi = -d + t, -deck, hw - t                          # one piece of ceramic: rounded box, bowl let in, a deck at the back for the mixers
    rows = [ring_(hw - .030, -d + .030, -.004, .016, z - .138), ring_(hw - .008, -d + .008, -.001, .020, z - .132), ring_(hw, -d, 0, .022, z - .118), ring_(hw, -d, 0, .022, z - .008), ring_(hw - .002, -d + .002, -.0005, .021, z - .0025), ring_(hw - .007, -d + .007, -.001, .018, z),
            ring_(xi + .004, yi0 - .004, yi1 + .004, .022, z), ring_(xi, yi0, yi1, .020, z - .003), ring_(xi - .003, yi0 + .003, yi1 - .003, .020, z - .010), ring_(xi - .012, yi0 + .010, yi1 - .010, .026, z - .096), ring_(xi - .022, yi0 + .020, yi1 - .020, .028, z - .109), ring_(xi - .042, yi0 + .040, yi1 - .034, .020, z - .114)]
    n_ = len(rows[0]); g.add([v for q in rows for v in q], [[i * n_ + k, i * n_ + (k + 1) % n_, (i + 1) * n_ + (k + 1) % n_, (i + 1) * n_ + k] for i in range(len(rows) - 1) for k in range(n_)] + [list(range(n_))[::-1], [(len(rows) - 1) * n_ + k for k in range(n_)]], "porcelain", M); g.lathe([(1e-4, .0035), (.020, .0025), (.026, .0050), (.031, .0030), (.031, 0)], "steel", M @ T(0, -d / 2 - .02, z - .1140), 32)
    if z > .84:                                                                                # bottle trap in sight, with a pipe and a flange to the wall
        g.lathe([(1e-4, -.42), (.026, -.42), (.034, -.412), (.034, -.275), (.022, -.262), (.016, -.262), (.016, -.13)], "steel", M @ T(0, -d / 2, z), 32); g.tube([M @ Vector((0, -d / 2 + .02, z - .31)), M @ Vector((0, -.002, z - .31))], .016, "steel", 16)
    else:                                                                                      # straight back under the bowl, bottle trap at the wall: keeps the knees free
        yb = -min(.075, d * .24); g.tube([M @ Vector(q) for q in soft([(0, -d / 2, z - .13), (0, -d / 2, z - .175), (0, -d / 2 + .02, z - .190), (0, yb, z - .190)], 5)], .016, "steel", 16)
        g.lathe([(1e-4, -.350), (.022, -.350), (.030, -.342), (.030, -.178), (.022, -.168), (1e-4, -.168)], "steel", M @ T(0, yb, z), 32); g.tube([M @ Vector((0, yb + .02, z - .24)), M @ Vector((0, -.002, z - .24))], .016, "steel", 16)
    g.lathe([(.016, .012), (.030, .008), (.034, 0), (.016, 0)], "steel", M @ T(0, -.001, z - (.31 if z > .84 else .24)) @ R(90, "X"), 28)
    [spout(g, M, x_, z, tap) for x_ in taps]


def mirror(g, M, w, h): Rm = M.to_3x3().to_4x4(); g.box(M @ Vector((0, -.010, 0)), (w, .012, h), "mirror", .001, Rm); g.box(M @ Vector((0, -.003, 0)), (w + .024, .010, h + .024), "walnut", .003, Rm)


def rolls(g, M): Rm = M.to_3x3().to_4x4(); g.cyl(tuple(M @ Vector((-.05, -.055, 0))), .050, .10, "paper", 24, axis="X" if abs(Rm[0][0]) > .5 else "Y"); g.tube([M @ Vector((-.07, 0, .0)), M @ Vector((-.07, -.055, 0)), M @ Vector((.06, -.055, 0))], .006, "brass", 8)


WASH_LAMPS = [(.70, .95, -P.SLAB), (.70, 2.20, -P.SLAB), (2.25, 1.32, -P.SLAB), (2.25, 2.37, -P.SLAB), (4.15, 1.20, -P.SLAB), (2.2, .38, -P.SLAB)]


def washrooms():
    g = G(500); z = B; f = FB["Washroom basin"]; M = T((f["x0"] + f["x1"]) / 2, .002, z) @ R(180, "Z"); w = f["x1"] - f["x0"]
    basin(g, M, w, f["y1"], .85, taps=(-.21, .21)); mirror(g, M @ T(0, 0, 1.50), .82, .90); g.box(M @ Vector((0, -.04, 2.02)), (.82, .07, .035), "brass", .004); g.box(M @ Vector((0, -.04, 2.0005)), (.78, .045, .004), "strip", 0)
    g.lathe([(1e-4, 0), (.028, 0), (.028, .12), (.010, .14), (.010, .165), (1e-4, .165)], "sage_gloss", T(.79, .09, z + .851), 20); g.box((.052, .62, z + 1.13), (.100, .24, .32), "steel", .020); g.box((.056, .62, z + .968), (.060, .17, .006), "slot", 0)                              # soap, hand dryer
    for n_, c_ in (("Pan 1", 1.32), ("Pan 2", 2.37)): pan(g, T(XS - .001, c_, z) @ R(-90, "Z"), .68); rolls(g, T(2.52, c_ + .485, z + .72) if n_ == "Pan 1" else T(2.52, 2.90, z + .72)); g.lathe([(1e-4, 0), (.055, 0), (.060, .20), (1e-4, .20)], "steel", T(2.90, c_ - .32, z), 24)
    g.box((2.775, .35, z + .30), (.44, .49, .58), "steel", .012); g.span(1.62, 2.45, .02, .34, z + 1.30, z + 1.32, "steel", .002); g.span(1.62, 2.45, .02, .34, z + 1.70, z + 1.72, "steel", .002); [g.box((1.74 + k * .21, .18, z + 1.32 + .11), (.14, .16, .22), ("cream", "yellow", "terra_gloss", "sage_gloss")[k], .010) for k in range(4)]; [g.box((1.79 + k * .28, .18, z + 1.72 + .09), (.26, .24, .18), "paper", .02) for k in range(2)]
    g.tube([(1.80, .55, z), (1.80, .72, z + 1.35)], .012, "pale", 8); g.box((1.80, .54, z + .03), (.30, .07, .05), "cream", .01)
    # accessible WC: grab rails, two basins, alarm cord, mirror to the floor
    pan(g, T(3.65, .001, z) @ R(180, "Z"), .75, .47); g.tube([(3.112, .10, z + .70), (3.112 + .05, .10, z + .70), (3.162, .82, z + .70), (3.112, .82, z + .70)], .016, "steel", 12); g.box((3.985, .012, z + .75), (.10, .020, .22), "steel", .004); g.tube(soft([(3.985, .02, z + .70), (3.985, .075, z + .70), (3.985, .075, z + 1.42), (3.985, .115, z + 1.47), (3.985, .155, z + 1.42), (3.985, .155, z + .80), (3.985, .02, z + .80)], 4), .016, "steel", 14)
    basin(g, T(XR + .001, 1.08, z) @ R(90, "Z"), .32, .28, .78); basin(g, T(5.149, .40, z) @ R(-90, "Z"), .50, .43, .80); mirror(g, T(5.149, .40, z + 1.40) @ R(-90, "Z"), .50, 1.0); g.tube([(4.55, .03, -P.SLAB), (4.55, .03, z + .12)], .002, "terra_gloss", 5); g.lathe([(1e-4, -.03), (.022, 0), (1e-4, .03)], "terra_gloss", T(4.55, .03, z + .12), 14); rolls(g, T(XR + .001, .74, z + .56) @ R(90, "Z"))                       # paper under the fixed rail; the hinged rail stands folded up
    g.lathe([(1e-4, 0), (.095, 0), (.105, .012), (.105, .30), (.098, .31), (1e-4, .315)], "steel", T(3.24, 1.42, z), 36); g.span(4.70, 5.149, .72, .86, z + .84, z + .858, "pale", .003); [g.cyl((5.144, y_, z_), .012, .006, "brass", 16, axis="X") for y_, z_ in ((1.42, z + 1.20), (1.42, z + 1.60), (1.56, z + 1.40))]; [g.tube([(5.146, y_, z_), (5.110, y_, z_ - .004), (5.104, y_, z_ + .018)], .005, "brass", 10) for y_, z_ in ((1.42, z + 1.20), (1.42, z + 1.60), (1.56, z + 1.40))]      # bin, shelf beside the basin, coat hooks at two heights
    g.lathe([(1e-4, 0), (.028, 0), (.028, .11), (.010, .13), (.010, .150), (1e-4, .151)], "sage_gloss", T(5.08, .79, z + .858), 24)
    g.box((5.06, 1.10, z + 1.00), (.17, .24, .28), "steel", .020); g.box((5.06, 1.10, z + .858), (.10, .15, .006), "slot", 0)
    for x, y, zz in WASH_LAMPS: g.lathe([(1e-4, 0), (.13, 0), (.13, -.03), (.118, -.045), (1e-4, -.050)], "lamp", T(x, y, zz), 36); g.lathe([(.130, 0), (.140, 0), (.140, -.028), (.130, -.032)], "brass", T(x, y, zz), 36)
    g.obj("SideB_Washrooms", C_BOH)


def rack(g, x0, x1, y0, y1, z, h, shelves, mat="steel"):
    for x in (x0 + .015, (x0 + x1) / 2, x1 - .015):
        for y in (y0 + .015, y1 - .015): g.span(x - .014, x + .014, y - .014, y + .014, z, z + h, mat, .002)
    for s in shelves: g.span(x0, x1, y0, y1, z + s - .018, z + s, mat, .002)


across = lambda lv, y: lv == "B" and abs(y - 15.50) < .01                                     # the lamp before the court door hangs across the corridor, clear of the exit sign
BOH_LAMPS = [("B", x, y, z) for x, y, z in ((3.54, 13.55, B + 2.455), (4.17, 14.66, B + 2.412), (2.15, 15.15, -P.SLAB), (1.6, 13.6, -P.SLAB), (5.4, 13.6, -P.SLAB), (5.4, 15.2, -P.SLAB), (7.9, 14.3, -P.SLAB))] + [("G", x, y, P.FLAT if y > 8.7 else 2.80) for x, y in ((3.85, 13.9), (3.85, 15.4), (2.3, 13.7), (.75, 13.7), (6.0, 14.6), (8.2, 14.6))]


def stores():
    g = G(510); z = B; f = FB["Bottle racks"]                                                                               # drinks store beside the bar
    rack(g, f["x0"], f["x1"], f["y0"], f["y1"], z, f["z1"], (.14, .60, 1.06, 1.52, 1.98), "galv")
    for s in (.14, .60, 1.06, 1.52): [bottle(g, f["x0"] + .06 + (k + (8 if s < 1 else 0)) * .083, f["y0"] + .09 + .11 * (k % 2), z + s, .30, ("wine", "clear", "amber", "bottle", "smoke")[(k + int(s * 10)) % 5]) for k in range(6 if s < 1 else 14)]      # nothing in the low corner behind the ice machine
    f = FB["Crates for empties"]
    for c_ in range(2):
        for k in range(5 - c_):
            zz = z + k * .27; cx = f["x0"] + .19 + c_ * .375; m_ = ("terra_gloss", "sage_gloss")[c_]; [g.span(*q, zz + .003, zz + .258, m_, .004) for q in ((cx - .18, cx + .18, 13.885, 13.897), (cx - .18, cx + .18, 14.223, 14.235), (cx - .18, cx - .168, 13.897, 14.223), (cx + .168, cx + .18, 13.897, 14.223))]; g.span(cx - .17, cx + .17, 13.89, 14.23, zz + .003, zz + .012, m_, 0); g.box((cx, 13.884, zz + .19), (.11, .003, .035), "slot", 0)
            if k == 4 - c_ or k % 2 == 0: [bottle(g, cx - .125 + .0835 * (q % 4), 13.945 + .115 * (q // 4), zz + .013, .232 if k < 4 - c_ else .27, ("bottle", "amber", "clear")[(q + k) % 3]) for q in range(12) if (q * 7 + k) % 5]      # open crates with empties
            g.text("SIDE B", .032, "cream", T(cx, 13.8835, zz + .10) @ FACE_FRONT, .0006, bold=.014)
    f = FB["Ice machine"]; x_, ym = f["x1"], (f["y0"] + f["y1"]) / 2; g.span(f["x0"], x_ - .03, f["y0"], f["y1"], z + .06, z + f["z1"], "steel", .010); g.span(x_ - .030, x_ - .004, f["y0"] + .012, f["y1"] - .012, z + .34, z + .80, "steel", .008); g.tube([(x_ - .004, ym - .16, z + .74), (x_ + .024, ym - .16, z + .74), (x_ + .024, ym + .16, z + .74), (x_ - .004, ym + .16, z + .74)], .007, "iron", 12); g.text("ICE  氷", .050, "cream", T(x_ - .0035, ym, z + .60) @ FACE_RIGHT, .0006, bold=.012, fit=.26); g.span(x_ - .030, x_ - .012, f["y0"] + .012, f["y1"] - .012, z + .08, z + .32, "iron", .004); [g.box((x_ - .0115, ym, z + .115 + k * .034), (.004, .46, .014), "slot", 0) for k in range(6)]      # door to the free floor, grille of the compressor
    [g.cyl((q_, r_, z), .018, .062, "black", 14) for q_ in (f["x0"] + .05, x_ - .08) for r_ in (f["y0"] + .05, f["y1"] - .05)]; g.tube([(f["x0"] + .12, f["y1"] - .01, z + .30), (f["x0"] + .12, f["y1"] + .035, z + .30), (f["x0"] + .12, f["y1"] + .035, z + .035), (f["x0"] + .12, f["y1"] + .035, z + .004)], .012, "cream", 10); g.tube([(f["x0"] + .20, f["y1"] - .01, z + .44), (f["x0"] + .20, f["y1"] + .030, z + .46), (.012, f["y1"] + .030, z + .50), (.012, f["y1"] + .030, z + .95)], .007, "brass", 10); yv = f["y1"] + .030; g.cyl((.004, yv, z + .972), .030, .008, "brass", 24, axis="X"); g.cyl((.026, yv, z + .972), .013, .040, "brass", 16, axis="X"); g.cyl((.012, yv, z + .950), .010, .030, "brass", 14); g.box((.052, yv, z + .988), (.010, .012, .062), "terra_gloss", .003)      # drain and water
    # cloak and chair store under the stair: stacked chairs for concert nights, a rail for instruments' coats
    for k in range(6): q = 7.76 + k * .075; g.box((.55, q, z + .44), (.42, .018, .80), "walnut", .006, R(-7, "X")); g.tube([(.36, q - .02, z), (.36, q + .03, z + .86), (.74, q + .03, z + .86), (.74, q - .02, z)], .010, "iron", 8)
    g.tube([(1.18, 5.32, z + 1.62), (1.18, 6.56, z + 1.62)], .014, "steel", 14); [g.tube([(1.18 + s_ * .24, y, z + .03), (1.18, y, z + 1.62)], .012, "steel", 12) for y in (5.34, 6.54) for s_ in (-1, 1)]; [g.tube([(1.18 - .24, y, z + .04), (1.18 + .24, y, z + .04)], .012, "steel", 12) for y in (5.34, 6.54)]                                                            # cloak rail for concert nights, thirty hangers
    for k in range(30): y = 5.39 + k * .038; g.tube([(1.18, y, z + 1.634), (1.18, y, z + 1.600), (1.18, y, z + 1.585)], .002, "steel", 6); g.tube([(.99, y, z + 1.520), (1.18, y, z + 1.588), (1.37, y, z + 1.520), (.99, y, z + 1.520)], .0035, "walnut", 6)
    for k, m, l_ in ((4, "coat", .86), (9, "wool", .74), (14, "brick", .80), (20, "ink", .92)): garment(g, T(1.18, 5.39 + k * .038, z + 1.634) @ R(-90, "Z"), m, l_, .190, hook=False)
    g.obj("SideB_Stores", C_BOH)
    g = G(511); f = FG["Stock shelving, front"]; x0, x1, y0, y1 = f["x0"], f["x1"], f["y0"], f["y1"]                                                                        # stock room: overstock in archive boxes, spines, packing
    with turned(g, x1, y1, 180):
        w = x1 - x0; dp = y1 - y0; rows = (.10, .50, .90, 1.30, 1.70); n = 8
        for k in range(n + 1): x = min(max(k * w / n, .012), w - .012); g.span(x - .011, x + .011, 0, dp, 0, 2.20, "pale", .003)
        for r in rows + (2.18,): g.span(0, w, 0, dp, r - .020, r, "pale", .002)
        for i, r in enumerate(rows):
            for k in range(n):
                a, b = k * w / n + .015, (k + 1) * w / n - .015
                if i == 0 or (i + k) % 3 == 0: g.span(a + .02, b - .02, .02, .36, r, r + .335, "kraft", .003); g.box(((a + b) / 2, .018, r + .20), (.16, .003, .07), "paper", 0); g.text(list(SECTIONS.values())[(k + i * 3) % 13][0].split()[-1], .020, "ink", T((a + b) / 2, .0160, r + .20) @ FACE_FRONT, .0003, bold=.012, fit=.13)
                else: spines(a, b, .02, r + .001, fill=random.choice((1, .9, .6)))
    f = FG["Packing bench with stock below"]; x0, x1, y0, y1, h = f["x0"], f["x1"], f["y0"], D - .003, f["z1"]; g.grain = 0; g.span(x0, x1, y0, y1, h - .040, h, "pale", .005); g.grain = None; [g.span(x, x + .03, y0 + .04, y1, 0, h - .04, "sage_paint", .003) for x in (x0 + .02, x0 + 1.16, x0 + 2.31, x1 - .05)]; g.span(x0 + .04, x1 - .04, y0 + .06, y1, .10, .12, "pale", .002)
    [bay(x0 + .24 + k * .37 + (.05 if k > 2 else 0) + (.05 if k > 5 else 0), y0 + .12, y1 - .10, .122, ALL, n=24, lean=8) for k in range(8)]
    [g.box((x0 + .55, 15.70, h + .004 + k * .0065), (.36, .36, .006), "kraft", .001, R(g.rnd.uniform(-2, 2), "Z")) for k in range(22)]; g.cyl((x0 + 1.15, 15.72, h + .075), .070, .50, "kraft", 28, axis="X"); [g.box((x, 15.72, h + .055), (.014, .14, .11), "iron", .002) for x in (x0 + 1.14, x0 + 1.66)]
    for k, (x, y, a, s) in enumerate(((2.10, 15.66, 4, (.34, .34, .09)), (2.12, 15.67, -5, (.33, .33, .07)), (2.72, 15.70, 2, (.38, .32, .26)))): zz = h + (.09 if k == 1 else 0); g.box((x0 + x, y, zz + s[2] / 2), s, "kraft", .004, R(a, "Z")); g.box((x0 + x, y, zz + s[2] + .0006), (s[0], .05, .001), "cream", 0, R(a, "Z")); g.box((x0 + x - .06, y - .09, zz + s[2] + .0008), (.12, .08, .0008), "paper", 0, R(a, "Z"))
    g.box((x0 + 3.12, 15.76, h + .20), (.42, .012, .27), "black", .006, R(-8, "X")); g.box((x0 + 3.12, 15.752, h + .20), (.39, .002, .24), "till_ui", 0, R(-8, "X")); g.box((x0 + 3.12, 15.80, h + .06), (.06, .05, .12), "iron", .004); g.box((x0 + 3.12, 15.56, h + .008), (.36, .13, .014), "cream", .003)                                                    # mail-order screen
    f = FG["Staff kitchenette"]; x0, x1, y0, h = f["x0"], f["x1"], f["y0"], f["z1"]; g.span(x0, x1, y0 + .02, D - .003, .10, h - .035, "sage_paint", .003); g.span(x0, x1, y0, D - .003, h - .035, h, "steel", .004); g.span(x0 + .02, x1 - .02, y0 + .06, D - .02, 0, .10, "char", 0); [g.span(x0 + .01 + k * .445, x0 + .445 + k * .445, y0 + .004, y0 + .022, .11, h - .045, "sage_paint", .004) for k in range(2)]; g.tube([(x0 + .30, 15.90, h), (x0 + .30, 15.90, h + .20), (x0 + .30, 15.86, h + .24), (x0 + .30, 15.76, h + .22)], .010, "steel", 12); g.span(x0 + .12, x0 + .48, 15.62, 15.88, h + .0005, h + .0015, "slot", 0); [mug(g, x0 + .62 + k * .10, 15.80, h, ("cream", "terra_gloss")[k]) for k in range(2)]
    g.obj("Stock_Room", C_BOH)
    g = G(512); pan(g, T(.001, 13.64, 0) @ R(90, "Z"), .68); basin(g, T(.25, 14.249, 0) @ R(0, "Z"), .40, .26, .82, "steel"); mirror(g, T(.25, 14.249, 1.45), .36, .50); rolls(g, T(.60, 13.101, .72) @ R(180, "Z")); g.span(2.32, 2.90, 14.20, 14.248, 1.62, 1.70, "mid", .003)
    for k in range(3): x = 2.34 + k * .19; g.tube([(x, 14.20, 1.66), (x, 14.15, 1.655), (x, 14.14, 1.685)], .006, "iron", 8); garment(g, T(x, 14.130, 1.690) @ Matrix.Diagonal((1, .80, 1, 1)), "wool", .72, .140) if k == 1 else None
    g.obj("Staff_Rooms", C_BOH)


def backstage():
    g = G(520); z = B
    for k in range(4): y = 14.08 + k * .18; g.tube([(6.25, y, z + 1.70), (6.18, y, z + 1.70), (6.17, y, z + 1.74)], .008, "iron", 8); [g.tube([(6.216 - .010 * j, y + (.058 + .002 * j) * math.cos(q), z + 1.564 - .006 * j + (.15 + .006 * j) * math.sin(q)) for q in (TAU * i / 72 for i in range(72))], .005 + .0010 * (k % 2), ("black", "black", "terra_gloss", "black", "sage_gloss")[k], 10, closed=True) for j in range(4)]      # cables coiled on the wall
    f = FB["Wardrobe and instrument rack"]; x0, x1, y0, y1, h = f["x0"], f["x1"], f["y0"], f["y1"], f["z1"]; [g.span(x0, x1, y, y + .025, z, z + h, "pale", .003) for y in (y0, (y0 + y1) / 2 - .012, y1 - .025)]; [g.span(x0, x1, y0, y1, z + s, z + s + .022, "pale", .003) for s in (.08, h - .022)]; g.span(x0, x1, (y0 + y1) / 2 + .01, y1 - .02, z + .95, z + .972, "pale", .002); g.span(x0, x0 + .010, y0, y1, z + .08, z + h, "sage_paint", 0)
    g.tube([((x0 + x1) / 2, y0 + .02, z + 1.72), ((x0 + x1) / 2, (y0 + y1) / 2, z + 1.72)], .012, "brass", 10); [garment(g, T((x0 + x1) / 2 + .006, y0 + .13 + k * .150, z + 1.722) @ R((-3, 2, -2, 3)[k], "Z") @ Matrix.Diagonal((1, .58, 1, 1)), m, (.94, .78, .86, .72)[k], .168, ("jacket", "coat")[k % 2]) for k, m in enumerate(("ink", "brick", "coat", "mustard"))]
    g.box(((x0 + x1) / 2, y1 - .34, z + .33), (.44, .34, .44), "black", .02); g.box(((x0 + x1) / 2, y1 - .34, z + 1.17), (.50, .20, .38), "oxblood", .03); [g.box((x1 - .06, y1 - .34 + s * .055, z + 1.17), (.02, .03, .04), "brass", .003) for s in (-1, 1)]
    f = FB["Instrument cases"]; cx, cy = (f["x0"] + f["x1"]) / 2, (f["y0"] + f["y1"]) / 2                                     # bay for instruments: two posts and a rail, the hard case of the bass, a saxophone case and a snare case
    [g.span(x, x + .030, f["y0"], f["y1"], z, z + 1.05, "pale", .004) for x in (f["x0"], f["x1"] - .030)]; g.span(f["x0"], f["x1"], f["y0"], f["y0"] + .024, z + .98, z + 1.05, "pale", .003); g.span(f["x0"] + .03, f["x1"] - .03, f["y0"], f["y1"], z + .004, z + .022, "rubber", .002)
    side = [(.0, .03), (.20, .03), (.285, .10), (.300, .30), (.262, .50), (.222, .62), (.232, .74), (.236, .88), (.190, 1.02), (.105, 1.14), (.070, 1.24), (.066, 1.62), (.074, 1.78), (.050, 1.84), (0, 1.85)]; o_ = [(p.x, p.y) for p in soft([Vector((a, b, 0)) for a, b in side[1:-1]], 5)]; out_ = [(cx + a, b) for a, b in o_] + [(cx - a, b) for a, b in o_[::-1]]
    Mk = T(0, f["y0"] + .06, z + .02) @ R(-3, "X"); g.prism(out_, .285, "coat", Mk @ M_xz(.285)); g.tube([Mk @ Vector((a, .142, b)) for a, b in out_], .0085, "steel", 10, closed=True); [g.box(Mk @ Vector((cx + s * d_, .142, h_)), (.022, .060, .040), "brass", .004, R(-3, "X")) for s in (-1, 1) for d_, h_ in ((.300, .30), (.236, .80), (.070, 1.45))]; g.tube([Mk @ Vector((cx + .300, .10, .42)), Mk @ Vector((cx + .335, .10, .44)), Mk @ Vector((cx + .335, .19, .44)), Mk @ Vector((cx + .300, .19, .42))], .009, "black", 10)
    g.box((cx - .06, f["y1"] - .13, z + .17), (.50, .17, .29), "oxblood", .030); [g.box((cx - .06 + s * .15, f["y1"] - .042, z + .205), (.030, .008, .040), "brass", .002) for s in (-1, 1)]; g.tube([(cx - .12, f["y1"] - .13, z + .315), (cx - .11, f["y1"] - .13, z + .345), (cx - .01, f["y1"] - .13, z + .345), (cx, f["y1"] - .13, z + .315)], .008, "black", 10); g.box((cx - .06, f["y1"] - .0435, z + .17), (.436, .003, .006), "brass", 0)
    f = FB["Green room sofa"]; from loft import sofa; sofa(g, T((f["x0"] + f["x1"]) / 2, (f["y0"] + f["y1"]) / 2, z) @ R(180, "Z"), f["x1"] - f["x0"], f["y1"] - f["y0"], "velvet2")
    f = FB["Mirror counter"]; g.grain = 0; g.span(f["x0"], f["x1"], f["y0"], D - .002, z + f["z0"], z + f["z1"], "pale", .006); g.grain = None; [g.span(x - .02, x + .02, f["y0"] + .06, D - .03, z, z + f["z0"], "sage_paint", .004) for x in (f["x0"] + .08, 8.25, f["x1"] - .08)]; mirror(g, T(7.75, D - .003, z + 1.42), .80, .95)
    for s in (-1, 1): [(g.lathe([(max(1e-4, .028 * math.sin(math.radians(q))), -.028 * math.cos(math.radians(q))) for q in range(0, 181, 12)], "bulb", T(7.75 + s * .46, D - .052, z + 1.05 + k * .185), 36), g.lathe([(.019, 0), (.019, .010), (.024, .014), (.024, .018)], "brass", T(7.75 + s * .46, D - .034, z + 1.05 + k * .185) @ R(-90, "X") , 28)) for k in range(5)]; g.span(7.75 + s * .46 - .03, 7.75 + s * .46 + .03, D - .020, D - .002, z + .95, z + 1.89, "walnut", .003)
    [stool(g, T(x, 15.35, z), "velvet", .46) for x in (7.60, 8.50)]; [(g.lathe([(1e-4, 0), (.029, 0), (.031, .003), (.031, .135), (.026, .165), (.0135, .200), (.0130, .228), (1e-4, .228)], "bottle", M_, 28), g.lathe([(.0132, .216), (.0150, .217), (.0150, .230), (.0130, .232), (1e-4, .232)], "brass", M_, 24), g.lathe([(.0314, .045), (.0314, .112)], "cream", M_, 28), g.lathe([(.0317, .070), (.0317, .082)], "sage_gloss", M_, 28)) for M_ in (T(8.70 + k * .09, 15.75 + .02 * (k % 2), z + f["z1"]) for k in range(3))]      # mineral water; mug(g, 8.45, 15.72, z + f["z1"], "cream"); [g.quad_uv(.21, .297, sheet_uv("flyers", k), "print", T(9.15 - k * .0, 15.70 - k * .03, z + f["z1"] + .001 + k * .0008) @ R(8 * k, "Z") @ Matrix.Scale(.7, 4)) for k in range(2)]
    g.obj("Backstage_Green_Room", C_BOH)
    g = G(521)
    for lv, x, y, zz in BOH_LAMPS: k_ = across(lv, y); g.box((x, y, zz - .030), (.90, .10, .05) if k_ else (.10, .90, .05), "cream", .006); g.box((x, y, zz - .0565), (.86, .075, .004) if k_ else (.075, .86, .004), "strip", 0)
    g.obj("Service_Lamps", C_BOH)


def build(): washrooms(); stores(); backstage()
