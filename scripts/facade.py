"""The street front: three bays under one lintel, the great record, the listening window, noren, pent roof, sign board, lattice. Rear windows and canopy."""
from shell import *
import cloth

F0 = -P.TF                                                     # outer face of the front wall
RC, RR = (4.65, 1.45), .95                                     # the record in the wall: centre (x, z), radius
NOREN_Y = -.50


def bays():
    g = G(101); o = P.WALLS[[w["name"] for w in P.WALLS].index("street front")]["op"]
    for x in (.06, 3.05, 6.25, 9.54):                          # posts on stone pads
        g.span(x - .06, x + .06, F0 - .08, F0 + .01, .10, 2.55, "char", .008); g.span(x - .085, x + .085, F0 - .105, F0 + .012, 0, .10, "stone", .014)
    g.span(-P.TW, W, F0 - .09, F0 + .008, 2.55, 2.75, "char", .010); cut_face(g, F0 - .089, F0 + .007, 2.551, 2.749)
    g.span(3.11, W - .002, F0 - .035, F0, 0, .10, "stone", .006)
    n = 61; x0, x1 = 3.115, 9.478; w = (x1 - x0) / n           # charred cedar boards, trimmed to the ring of the record
    for k in range(n):
        a = x0 + k * w; c_ = a + w / 2
        if abs(c_ - 6.25) < .06 + w / 2: continue
        d = abs(c_ - RC[0]); top = .85 if d > RR + .085 else min(.85, RC[1] - math.sqrt(max(0, (RR + .085) ** 2 - d * d)))
        if top > .14: g.span(a + .0025, a + w - .0025, F0 - .026, F0 - .001, .10, top, "char", .003)
    dx = math.sqrt((RR + .078) ** 2 - (RC[1] - .885) ** 2)
    for a, b in ((3.11, RC[0] - dx), (RC[0] + dx, 6.19), (6.31, 9.48)): g.span(a, b, F0 - .045, F0, .85, .885, "char", .004)
    # side light: glass behind a lattice of 25 mm battens
    g.span(.12, .90, F0 + .01, F0 + .06, .0, .05, "stone", .003)
    k = .12
    while k < .86: g.span(k, k + .025, F0 - .015, F0 + .020, .05, 2.55, "char", .003); k += .075
    for z in (.05, 1.02, 2.50): g.span(.12, .90, F0 + .020, F0 + .045, z, z + .045, "char", .003)
    g.span(.06, .90, -.105, -.099, .05, 2.55, "glass", 0)
    # entrance: jambs, transom, head track of the sliding leaves
    for x in (.905, 2.695): g.span(x - .035, x + .035, F0 - .01, .012, 0, 2.55, "mid", .005)
    g.span(.94, 2.66, F0 - .01, .012, 2.20, 2.255, "mid", .005); g.span(.94, 2.66, -.105, -.099, 2.255, 2.55, "glass", 0); g.span(1.785, 1.815, F0 + .02, -.03, 2.255, 2.55, "mid", .003)
    g.span(.02, 3.0, .012, .075, 2.205, 2.30, "mid", .005)
    g.obj("Front_Bays", C_FACADE)

    def leaf_(g, w, h):
        for a, b, z0, z1 in ((0, .075, .012, h - .01), (w - .075, w, .012, h - .01), (.075, w - .075, .012, .20), (.075, w - .075, h - .085, h - .01), (.075, w - .075, .92, .965)): g.span(a, b, -.018, .018, z0, z1, "mid", .004)
        g.span(.07, w - .07, -.004, .002, .19, h - .08, "glass", 0)
        for k in range(1, 4): x = .075 + (w - .15) * k / 4; g.span(x - .008, x + .008, -.012, .012, .20, h - .08, "mid", .002)
        for s in (-1, 1): g.span(.028 if leaf_.right else w - .046, .046 if leaf_.right else w - .028, s * .0185 - .002, s * .0185 + .002, .85, 1.35, "brass", .001)
    for d in P.DOORS:
        if d["name"].startswith("Street entrance"): leaf_.right = "right" in d["name"]; hang(d, leaf_, 1, C_FACADE)


def record_window():
    g = G(102); r = RR + .09; hx, hz = 1.0, 1.0                # plaster between the square opening and the round one
    angs = sorted([TAU * i / 128 for i in range(128)] + [math.atan2(b, a) % TAU for a in (-1, 1) for b in (-1, 1)]); N = len(angs); vs = []
    for y, rnd in ((F0, 0), (F0, 1), (0, 1), (0, 0)):
        for a in angs: c_, s_ = math.cos(a), math.sin(a); k = min(hx / max(1e-6, abs(c_)), hz / max(1e-6, abs(s_))); q = r if rnd else k; q = min(q, k) if rnd else k; vs.append((RC[0] + c_ * q, y, RC[1] + s_ * q))
    fs = lambda a, b: [[a * N + i, a * N + (i + 1) % N, b * N + (i + 1) % N, b * N + i] for i in range(N)]
    g.add(vs, fs(0, 1), "sage", None, None, False, .5); g.add(vs, fs(1, 2), "mid", None, None, True, .5); g.add(vs, fs(2, 3), "plaster", None, None, False, .5)
    M = T(RC[0], 0, RC[1]) @ R(90, "X")
    g.lathe([(RR + .025, .02), (RR + .025, .255), (RR + .040, .272), (RR + .135, .272), (RR + .150, .255), (RR + .150, .19), (RR + .10, .19), (RR + .10, .02)], "pale", M, 128)      # ring in pale wood, proud of the wall
    g.lathe([(1e-4, .062), (RR + .03, .062)], "moon", M, 128); g.lathe([(RR + .10, .0), (RR + .10, .055), (1e-4, .055)], "pale", M, 96)      # lit paper on a joiner's panel
    n = 17; w_ = 2 * (RR + .10) / n; r_ = RR + .10; g.grain = 2                                       # shop side: upright boards inside a turned ring, two ledges for sleeves above the window seat
    for k in range(n):
        a, b = -r_ + k * w_ + .001, -r_ + (k + 1) * w_ - .001; xs = [a + (b - a) * i / 6 for i in range(7)]; hz_ = [math.sqrt(max(1e-6, r_ * r_ - min(abs(x), r_) ** 2)) for x in xs]; o_ = g.rnd.uniform(0, 30)
        P_ = [(RC[0] + x, -h) for x, h in zip(xs, hz_)] + [(RC[0] + x, h) for x, h in zip(xs[::-1], hz_[::-1])]; m_ = len(P_); vs = [(x, .012, RC[1] + z) for x, z in P_] + [(x, .0, RC[1] + z) for x, z in P_]
        g.add(vs, [list(range(m_))[::-1]] + [[i, (i + 1) % m_, (i + 1) % m_ + m_, i + m_] for i in range(m_)], "pale", None, [(z + o_, x) for x, z in P_[::-1]] + [(o_, 0)] * (4 * m_), False)
    g.grain = None; g.lathe([(r_ - .002, -.012), (r_ - .002, -.018), (r_ + .036, -.018), (r_ + .036, .0)], "mid", M, 128)      # thin enough for the street door to slide past
    for z, w2 in ((1.40, .86), (1.80, .72)):
        g.span(RC[0] - w2, RC[0] + w2, .012, .100, z - .020, z, "mid", .003); g.span(RC[0] - w2, RC[0] + w2, .090, .100, z, z + .022, "mid", .002)
        for k in range(4): shown(g, RC[0] + (k - 1.5) * .338, .040, z + .001, (0, 16, 44, 31, 48, 24, 53, 20)[k + 4 * (z > 1.5)], 5, 180, price=False)
    g.cyl((RC[0], -.165, RC[1]), .030, .11, "iron", 24, axis="Y")
    g.obj("Record_Window", C_FACADE)
    g = G(103); prof = [(.330, .020)]; q = .336
    while q < RR - .03: prof += [(q, .0225), (q + .0085, .0205)]; q += .0150
    prof += [(RR - .010, .022), (RR, .015), (RR, -.015), (RR - .010, -.022), (1e-4, -.022)]
    g.lathe(prof, "vinyl", None, 192); g.disc_uv(.333, sheet_uv("window", 0), "print", T(0, 0, .0228), 128); g.cyl((0, 0, .0226), .024, .035, "brass", 28)
    w_ = g.obj("Window_Record", C_ANIM, T(RC[0], -.165, RC[1]) @ R(90, "X"), None, 80); w_["spin_turns"] = 2


def listening_window():
    g = G(104); a, b, z0, z1 = 6.45, 9.30, .90, 2.55
    for q in ((a, a + .055), (b - .055, b), (a + (b - a) / 3 - .022, a + (b - a) / 3 + .022), (a + 2 * (b - a) / 3 - .022, a + 2 * (b - a) / 3 + .022)): g.span(*q, F0 - .01, -.03, z0, z1, "mid", .005)
    g.span(a, b, F0 - .01, -.03, z0, z0 + .05, "mid", .004); g.span(a, b, F0 - .01, -.03, z1 - .055, z1, "mid", .004); g.span(a + .04, b - .04, -.108, -.100, z0 + .04, z1 - .04, "glass", 0)
    g.span(a - .06, b + .06, F0 - .26, F0 + .0, z0 - .010, z0 + .032, "pale", .008)                                  # shelf for people outside
    for x in (a + .15, (a + b) / 2, b - .15): g.span(x - .02, x + .02, F0 - .22, F0 - .03, z0 - .045, z0 - .010, "char", .003); g.box((x, F0 - .10, z0 - .125), (.036, .040, .24), "char", .003, R(-42, "X"))
    g.span(a, b, -.03, .0, z0 - .035, z0, "mid", .004)
    g.span(a + .055, b - .055, -.088, -.008, 1.874, 1.892, "mid", .003); g.span(a + .055, b - .055, -.090, -.082, 1.892, 1.908, "brass", .001)                 # six sleeves for the street, above eye level of the listeners
    for k, i in enumerate((3, 45, 30, 52, 43, 21)): x = a + .055 + (b - a - .11) * ((k // 2) + (.27, .73)[k % 2]) / 3; shown(g, x, -.052, 1.893, i, 5, price=False)
    g.obj("Listening_Window", C_FACADE)


def upper_front():
    g = G(105); zb, zs, zt = 3.45, 3.95, 4.75; y0, y1 = F0 - .10, F0 - .06
    n = round((9.50 - .30) / .078)                             # one band of battens in front of all three loft windows, shorter above the sign
    for k in range(n + 1):
        x = .30 + (9.50 - .30) * k / n; g.span(x - .0125, x + .0125, y0, y1, zs if x > 6.24 else zb, zt, "pale", .003)
    for z, a, b in ((zt - .09, .30, 9.50), (zb + .10, .30, 6.24), (zs + .06, 6.24, 9.50), (zs + .06, .30, 6.24)): g.span(a - .012, b + .012, y1, y1 + .028, z, z + .040, "mid", .003)
    for x in (.60, 2.55, 4.65, 6.30, 7.90, 9.30): g.span(x - .02, x + .02, y1 + .02, F0, zt - .085, zt - .055, "iron", .002); g.span(x - .02, x + .02, y1 + .02, F0, zs + .065, zs + .095, "iron", .002)
    for a, b, s0, s1 in P.WALLS[[w["name"] for w in P.WALLS].index("loft front")]["op"]:              # casements that open inwards, so the quiet room can be aired
        z0, z1 = LF + s0, LF + s1; m = (a + b) / 2
        for q in ((a, a + .04), (b - .04, b), (m - .03, m + .03)): g.span(*q, F0 + .02, -.03, z0, z1, "mid", .004)
        g.span(a, b, F0 + .02, -.03, z0, z0 + .045, "mid", .004); g.span(a, b, F0 + .02, -.03, z1 - .045, z1, "mid", .004); g.span(a + .03, b - .03, -.102, -.096, z0 + .04, z1 - .04, "glass", 0)
        g.span(a - .05, b + .05, -.03, .045, z0 - .03, z0, "pale", .004); g.span(a - .04, b + .04, F0 - .035, F0 + .03, z0 - .03, z0 + .004, "iron", .002)
        for s_ in (-1, 1): g.box((m + s_ * .075, -.018, z0 + .45), (.018, .014, .11), "brass", .002)
        frame(g, "x", F0 + .02, 0, a, b, z0, s1 - s0, "mid", .045, .008)
    for a, b, s0, s1 in P.WALLS[[w["name"] for w in P.WALLS].index("clerestory")]["op"]:
        z0, z1 = LF + s0, LF + s1
        for k in range(4): x = a + (b - a) * k / 3; x = min(max(x, a + .02), b - .02); g.span(x - .02, x + .02, 8.74, 8.86, z0, z1, "mid", .004)
        g.span(a, b, 8.74, 8.86, z0, z0 + .04, "mid", .004); g.span(a, b, 8.74, 8.86, z1 - .04, z1, "mid", .004); g.span(a, b, 8.796, 8.802, z0, z1, "glass", 0); g.span(a - .04, b + .04, 8.88, 8.94, z0 - .025, z0 + .004, "iron", .002)
    g.obj("Upper_Front", C_FACADE)


def pent_roof():
    ye, zu, sl, th_ = P.PENT; x0 = W - 38 * .262; U = lambda y: zu + sl * (y - ye) + .13
    roof("Pent_Roof", x0, W, ye, U(ye), F0 - .001, U(F0), .05)
    g = G(106)
    g.span(x0 + .02, W - .002, ye + .10, ye + .18, zu - .055, zu + .035, "char", .006); cut_face(g, ye + .101, ye + .179, zu - .054, zu + .034)                       # purlin on arms from the posts
    for x in (.06, 3.05, 6.25, 9.52): g.span(x - .045, x + .045, ye + .04, F0 - .05, zu - .15, zu - .055, "char", .006); (lambda a, b: g.box((x, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2), (.064, math.hypot(b[0] - a[0], b[1] - a[1]), .060), "char", .004, R(-math.degrees(math.atan2(b[1] - a[1], a[0] - b[0])), "X")))((F0 - .035, zu - .46), (ye + .38, zu - .11))        # knee brace: up and out from the post to the arm
    g.span(x0, W - .004, F0 - .045, F0 + .002, U(F0) + .035, U(F0) + .115, "iron", .001); g.box(((x0 + W) / 2, F0 - .085, U(F0) + .030), (W - x0 - .01, .13, .006), "iron", .001, R(math.degrees(math.atan(sl)), "X"))        # flashing
    g.span(x0 + .02, W - .004, ye + .004, ye + .022, U(ye) - .130, U(ye) - .045, "char", .003); cut_face(g, ye + .005, ye + .021, U(ye) - .129, U(ye) - .046)                                          # fascia behind the gutter
    g.box((x0 - .012, (ye + F0) / 2, (U(ye) + U(F0)) / 2 - .030), (.024, math.hypot(F0 - ye, U(F0) - U(ye)) + .01, .130), "char", .004, R(math.degrees(math.atan(sl)), "X"))                          # verge board
    gy = ye - .060; gutter(g, (W - .004, gy, U(ye) - .055), (x0 + .06, gy, U(ye) - .095), .046)
    for k in range(17):                                        # rain chain into a stone bowl
        z = U(ye) - .26 - k * .148
        if z > .25: g.lathe([(.016, 0), (.034, .062), (.031, .062), (.012, .006)], "brass", T(x0 + .12, gy, z), 14); g.tube([(x0 + .12, gy, z + .05), (x0 + .12, gy, z + .155)], .004, "brass", 6)
    g.lathe([(1e-4, .02), (.085, .02), (.112, .14), (.126, .14), (.10, 0), (1e-4, 0)], "stone", T(x0 + .12, gy, .012), 32)
    for x in (.40, 1.80, 4.65, 7.20, 8.55): g.cyl((x, -.55, zu + .058), .046, .10, "iron", 24); g.lathe([(1e-4, .0565), (.037, .0565)], "bulb", T(x, -.55, zu), 20)
    g.obj("Pent_Roof_Timber", C_ROOF)


EAVE_LAMPS = [(x, -.55, P.PENT[1] + .050) for x in (.40, 1.80, 4.65, 7.20, 8.55)]
BLADE = (3.05, F0 - .08 - .20, 1.72)                           # centre of the SIDE B sign


def signs():
    g = G(107); x0, x1, z0, z1, y = 6.30, 9.50, 3.22, 3.86, F0 - .17
    g.span(x0, x1, y - .022, y + .022, z0, z1, "char", .005)
    for q in ((x0 - .03, x1 + .03, z0 - .032, z0), (x0 - .03, x1 + .03, z1, z1 + .032), (x0 - .032, x0, z0, z1), (x1, x1 + .032, z0, z1)): g.span(q[0], q[1], y - .045, y + .030, q[2], q[3], "dark", .005)
    g.logo("SIDE A", .40, "signletter", T(x0 + 1.02, y - .023, (z0 + z1) / 2) @ FACE_FRONT, .026)
    g.text("レコード", .21, "cream", T(x0 + 2.52, y - .023, z0 + .405) @ FACE_FRONT, .012, bold=.010, fit=1.06); g.text("RECORDS & LISTENING", .058, "cream", T(x0 + 2.52, y - .023, z0 + .165) @ FACE_FRONT, .007, bold=.012, fit=1.06)
    for x in (x0 + .3, x1 - .3): g.span(x - .02, x + .02, y + .022, F0, z0 + .10, z0 + .14, "iron", .002); g.span(x - .02, x + .02, y + .022, F0, z1 - .14, z1 - .10, "iron", .002)
    g.span(x0 + .15, x1 - .15, y - .335, y - .300, z1 + .125, z1 + .150, "iron", .005); g.span(x0 + .17, x1 - .17, y - .330, y - .305, z1 + .120, z1 + .126, "strip", 0)
    for x in (x0 + .45, (x0 + x1) / 2, x1 - .45): g.tube([(x, y - .317, z1 + .14), (x, y - .16, z1 + .16), (x, y + .02, z1 + .03)], .007, "iron", 8)
    g.obj("Sign_Side_A", C_FACADE)
    g = G(108); bx, by, bz = BLADE; w, h = .36, 1.10                  # lightbox at right angles to the wall: down to SIDE B
    g.box((bx, by, bz), (.11, w, h), "iron", .008)
    for s, F_ in ((1, FACE_RIGHT), (-1, R(-90, "Z") @ R(90, "X"))):
        X = bx + s * .056; g.box((X, by, bz), (.006, w - .035, h - .035), "signface", 0); X += s * .0032
        g.logo("B", .32, "ink", T(X, by, bz + .30) @ F_, .003); g.text("SIDE", .085, "ink", T(X, by, bz + .055) @ F_, .002, bold=.014, fit=w - .09)
        g.text("地下", .125, "terra", T(X, by, bz - .125) @ F_, .002, bold=.010, fit=w - .09); g.text("LISTENING BAR", .034, "ink", T(X, by, bz - .275) @ F_, .002, bold=.012, fit=w - .07); g.text("& VENUE", .034, "ink", T(X, by, bz - .335) @ F_, .002, bold=.012, fit=w - .07)
        g.prism([(-.055, 0), (0, -.060), (.055, 0), (.022, 0), (.022, .050), (-.022, .050), (-.022, 0)], .002, "ink", T(X, by, bz - .435) @ F_)
    for z in (bz + .40, bz - .40): g.span(bx - .02, bx + .02, by + w / 2 - .02, F0 - .07, z - .015, z + .015, "iron", .003)
    g.obj("Sign_Side_B", C_FACADE)
    g = G(109)                                                 # open plate, hung on a nail beside the door; opening hours below
    g.box((2.90, F0 - .008, 1.62), (.15, .014, .36), "mid", .005); g.tube([(2.85, F0 - .012, 1.80), (2.90, F0 - .012, 1.86), (2.95, F0 - .012, 1.80)], .0025, "iron", 6)
    for k, ch in enumerate("営業中"): g.text(ch, .080, "ink", T(2.90, F0 - .0155, 1.725 - k * .105) @ FACE_FRONT, .002, bold=.012)
    g.box((2.845, F0 - .006, 1.24), (.215, .010, .200), "cream", .003); F_ = T(2.845, F0 - .0115, 0) @ FACE_FRONT                                                       # who cannot take the stairs, and when the shop is shut
    for t, h_, m_, z, k in (("段差なしで SIDE B へ", .021, "terra", 1.312, .006), ("STEP-FREE TO SIDE B", .017, "ink", 1.277, .014), ("rear lane, lift, ring the bell", .013, "ink", 1.246, .008), ("裏の入口のエレベーター", .017, "ink", 1.214, .005)): g.text(t, h_, m_, F_ @ T(0, z, 0), .0006, bold=k, fit=.190)
    g.prism([(-.045, -.005), (.020, -.005), (.020, -.016), (.048, 0), (.020, .016), (.020, .005), (-.045, .005)], .0008, "terra", F_ @ T(0, 1.170, 0))
    g.obj("Sign_Open", C_FACADE)


def noren():
    g = G(110); g.cyl((.86, NOREN_Y, cloth.NZ + .016), .014, 1.88, "brass", 14, axis="X")
    for x in (.90, 2.70): g.tube([(x, NOREN_Y, cloth.NZ + .03), (x, NOREN_Y, 2.72)], .008, "iron", 8); g.box((x, NOREN_Y, 2.745), (.05, .05, .03), "iron", .003)
    for x0 in cloth.X0:
        for k in range(5): g.lathe([(.0165, -.021), (.0185, -.021), (.0185, .021), (.0165, .021)], "noren", T(x0 + cloth.NW * (k + .5) / 5, NOREN_Y, cloth.NZ + .016) @ R(90, "Y"), 20); g.span(x0 + cloth.NW * (k + .5) / 5 - .021, x0 + cloth.NW * (k + .5) / 5 + .021, NOREN_Y - .002, NOREN_Y + .002, cloth.NZ - .012, cloth.NZ + .002, "noren", 0)      # loops on the rail
    g.obj("Noren_Rail", C_FACADE)
    g = G(73); NZ, NH, NW = cloth.NZ, cloth.NH, cloth.NW

    def sway(x, d, ph): k = (max(0.0, d) / NH) ** 1.4; return k * (.030 * math.sin(ph + x * 3.1) + .012 * math.sin(2 * ph + x * 7))
    def rest(x, d): return NOREN_Y + (.017 * math.sin(x * 19 + .6) + .008 * math.sin(x * 43 + d * 1.6)) * min(1, .10 + 1.1 * d / NH)
    for p_, ch in enumerate(("ring", "音", "盤", None)):
        x0 = cloth.X0[p_]; vs = [(x0 + NW * i / cloth.NX, rest(x0 + NW * i / cloth.NX, NH * j / cloth.NV), NZ - NH * j / cloth.NV) for j in range(cloth.NV + 1) for i in range(cloth.NX + 1)]
        g.add(vs, cloth.quads(), "noren", None, None, True, .5)
        if not ch: continue
        if ch == "ring":                                       # the shop's mark: a record seen from above
            tv, tf = [], []
            for r0, r1 in ((.128, .150), (.040, .066), (.0, .0)):
                if r1: b = len(tv); tv += [(r * math.cos(TAU * i / 64), r * math.sin(TAU * i / 64), 0) for r in (r0, r1) for i in range(64)]; tf += [[b + i, b + (i + 1) % 64, b + 64 + (i + 1) % 64, b + 64 + i] for i in range(64)]
        else: tv, tf = text_mesh(ch, .33, 0, "CENTER", .003, None, 1)
        bm = bmesh.new(); bv = [bm.verts.new((x0 + NW / 2 + x, NZ - .47 + y, 0)) for x, y, _z in tv]
        for f in tf:
            try: bm.faces.new([bv[i] for i in f])
            except ValueError: pass
        cloth.cut(bm, x0); bm.verts.index_update(); g.add([(v.co.x, NOREN_Y - .005, v.co.y) for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], "cream", None, None, True); bm.free()
    ob = g.obj("Noren", C_ANIM); flat = [type("P", (), {"co": v.co.copy()}) for v in ob.data.vertices]; cloth.follow(ob, None, flat); ob.shape_key_add(name="Basis")
    for nm, ph in (("SwayA", 0), ("SwayB", math.pi / 2)):
        k = ob.shape_key_add(name=nm); k.slider_min = -1
        for v, kd in zip(flat, k.data): kd.co = Vector((v.co.x, rest(v.co.x, NZ - v.co.z) + sway(v.co.x, NZ - v.co.z, ph), v.co.z))
        cloth.follow(ob, k, flat)


REAR_LAMP = (3.85, D + P.TF + .30, 2.42)


def rear():
    """Working side of the house: stock room window, delivery door with a canopy and lamp, green room window in the court."""
    g = G(111); YR = D + P.TF
    for wn, lv in (("rear wall", 0), ("wall to the court", BF)):
        for a, b, s0, s1 in P.WALLS[[w["name"] for w in P.WALLS].index(wn)]["op"]:
            if s0 < .2: continue
            z0, z1 = lv + s0, lv + s1; n = 3 if b - a > 1.5 else 2
            for k in range(n + 1): x = min(max(a + (b - a) * k / n, a + .025), b - .025); g.span(x - .025, x + .025, D + .06, D + .14, z0, z1, "sage_paint", .004)
            g.span(a, b, D + .06, D + .14, z0, z0 + .05, "sage_paint", .004); g.span(a, b, D + .06, D + .14, z1 - .05, z1, "sage_paint", .004); g.span(a, b, D + .097, D + .103, z0, z1, "glass" if lv else "frost_pane", 0)      # frosted towards the lane: nobody looks into the stock room
            g.span(a - .05, b + .05, YR - .03, YR + .05, z0 - .035, z0 + .004, "iron", .002); g.span(a - .04, b + .04, D - .05, D + .06, z0 - .03, z0, "pale", .004)
            if lv == 0: [g.span(a + (b - a) * k / 14 - .006, a + (b - a) * k / 14 + .006, YR - .03, YR - .018, z0, z1, "iron", 0) for k in range(1, 14)]            # security bars
    g.box((3.85, YR + .46, 2.555), (1.70, .94, .035), "iron", .004, R(-3, "X"))
    for x in (3.08, 4.62): g.tube([(x, YR + .02, 2.30), (x, YR + .72, 2.52)], .010, "iron", 8)
    g.lathe([(1e-4, .100), (.055, .100), (.060, .088), (.060, .012), (.054, 0), (.050, .012), (1e-4, .014)], "iron", T(*REAR_LAMP), 28); g.lathe([(1e-4, .010), (.048, .010)], "lamp", T(*REAR_LAMP), 24)
    REAR = R(180, "Z") @ FACE_FRONT; g.box((2.62, YR + .010, 1.72), (.52, .014, .30), "cream", .004)
    g.text("搬入口", .100, "ink", T(2.62, YR + .0175, 1.775) @ REAR, .001, bold=.006, fit=.44); g.text("DELIVERIES", .046, "ink", T(2.62, YR + .0175, 1.655) @ REAR, .001, bold=.010, fit=.40)
    g.box((2.62, YR + .010, 1.40), (.52, .014, .28), "cream", .004)
    for t, h_, m_, z, k in (("SIDE B 段差なし入口", .048, "terra", 1.480, .006), ("STEP-FREE ENTRANCE", .034, "ink", 1.408, .012), ("lift inside, please ring", .024, "ink", 1.355, .008), ("呼び鈴を押してください", .024, "ink", 1.310, .005)): g.text(t, h_, m_, T(2.62, YR + .0175, z) @ REAR, .001, bold=k, fit=.46)
    g.span(3.06, 3.16, YR, YR + .045, .84, 1.06, "steel", .006); g.cyl((3.11, YR + .044, .95), .024, .008, "brass", 24, axis="Y"); g.cyl((3.11, YR + .044, 1.02), .006, .003, "led", 12, axis="Y")                                   # call button within reach of a seated person
    zr_ = P.FLAT + .05                                                                                                       # rainwater from the two roof drains, air from the staff toilet
    for x, z_ in ((.06, .06), (5.06, BF + .06)):
        g.span(x - .11, x + .11, YR, YR + .16, zr_ - .30, zr_ - .06, "iron", .006); y = YR + .085; g.tube([(x, y, zr_ - .30), (x, y, z_ + .08), (x, y + .05, z_)], .038, "iron", 16); z = zr_ - .75
        while z > z_ + .3: g.lathe([(.038, -.020), (.046, -.020), (.046, .020), (.038, .020)], "iron", T(x, y, z), 20); g.span(x - .012, x + .012, YR, y - .03, z - .012, z + .012, "iron", 0); z -= 1.35
    for x in (.75, 1.20): g.lathe([(1e-4, .075), (.075, .070), (.085, .05), (.085, 0), (1e-4, 0)], "galv", T(x, YR, 2.72) @ R(-90, "X"), 32); g.box((x, YR + .045, 2.650), (.15, .09, .012), "slot", .002)
    g.obj("Rear_Fittings", C_FACADE)


def build(): bays(); record_window(); listening_window(); upper_front(); pent_roof(); signs(); noren(); rear()
