"""Ground, pavement, rear lane and the sunken court with its maple."""
from shell import *

X0G = -.60                                                                       # left edge of the model


def ground():
    TR, TF, TW_ = P.TR, P.TF, P.TW; cx0, cy1 = XS - TR, P.COURT[3] + TR
    built = lambda x, y, z: z > BF - .30 and (-TW_ < x and -TR < y < D + TF or x < cx0 and -TW_ < x and D + TF < y < D + TR or x > cx0 and D < y < cy1)
    g = G(120)
    g.cells([X0G, -TW_, cx0, W], [P.PAVE, -TR, D + TF, D + TR, cy1, P.LANE], [BZ, BF - .30, -.07], lambda x, y, z: not built(x, y, z), lambda c, n, ax, sg: "earth")
    g.span(X0G + .16, W - .16, P.PAVE + .16, P.LANE - .16, BZ - .14, BZ, "iron", 0)                          # recessed plinth: the block stands a hand's breadth clear of the table and throws a line of shadow
    g.logo("SIDE B", 1.0, "sideb_letter", T(4.65, P.PAVE - .002, -2.12) @ FACE_FRONT, .035)                # the block says what is under the pavement
    g.obj("Ground", C_STREET)


def pavement():
    g = G(121); y0, y1 = P.PAVE, -P.TF; g.span(X0G, W, y0, y1, -.07, -.012, "concrete", 0)
    x = X0G; k = 0
    while x < W - .05: b = min(W, x + .8); g.span(x + .002, b - .002, y0, y0 + .16, -.012, .040, "concrete", .012); x += .8          # kerb
    x = X0G
    while x < W - .05:                                                            # gutter covers with slots
        b = min(W, x + .5); g.span(x + .002, b - .002, y0 + .164, y0 + .45, -.012, .008, "concrete", .005)
        for q in range(5):
            cx = x + .09 + q * .08
            if cx < b - .05: g.span(cx - .012, cx + .012, y0 + .22, y0 + .39, .0075, .0086, "slot", 0)
        x += .5
    x = X0G; ty = y0 + .455
    while x < W - .05: g.span(x + .002, min(W, x + .3) - .002, ty, ty + .30, -.012, .011, "tactile", .003); x += .302
    ry = [ty + .304, ty + .304 + (y1 - ty - .304) / 2, y1]
    for r_, (a, b) in enumerate(zip(ry, ry[1:])):
        x = X0G - (.2 if r_ % 2 else 0)
        while x < W - .02: p, q = max(X0G, x), min(W, x + .40); g.span(p + .002, q - .002, a + .002, b - .002, -.012, .010, "paving", .003) if q - p > .03 else None; x += .40
    g.span(X0G, -P.TW, -P.TF, D + P.TF, -.07, .0, "gravel", 0)                    # gap to the neighbour
    g.obj("Pavement", C_STREET)
    g = G(122); g.lathe([(1e-4, .005), (.010, .005), (.0155, 0)], "tactile", None, 14); g.obj("Tactile_Stud", LIB_STUD)
    st = []; x = X0G
    while x < W - .02: st += [((x + .032 + i * .0595, ty + .031 + j * .0595, .011), (0, 0, 0), 1, 0) for i in range(5) for j in range(5) if x + .032 + i * .0595 < W - .02]; x += .302
    scatter("GN_Tactile_Studs", LIB_STUD, st, C_STREET)


def lane():
    g = G(123); y1 = P.COURT[3] + P.TR; YR = D + P.TF
    for q in ((X0G, XS - P.TR, YR, y1), (X0G, W, y1, P.LANE)): g.span(*q, -.07, -.012, "concrete", 0); tiles_(g, q, .004, "paving", .60, .016, .003)
    tiles_(g, (P.BRIDGE[0], P.BRIDGE[1] - .06, YR, y1), .004, "concrete", .60, .012, .003); g.span(XS - P.TR, XS, YR, y1, -.004, .004, "concrete", 0)
    g.span(3.20, 4.50, YR + .06, YR + .52, .001, .006, "iron", .001); [g.span(3.23 + k * .05, 3.26 + k * .05, YR + .08, YR + .50, .006, .0075, "slot", 0) for k in range(25)]     # grating before the door
    # bin store: slatted doors, lid
    x0, x1, a, b = .30, 2.10, 16.30, 17.10
    for x in (x0 + .04, (x0 + x1) / 2, x1 - .04):
        for y in (a + .04, b - .04): g.span(x - .035, x + .035, y - .035, y + .035, 0, 1.24, "char", .005)
    for k in range(9):
        z = .08 + k * .130; [g.span(p, q, b - .022, b, z, z + .105, "char", .004) for p, q in ((x0 + .01, (x0 + x1) / 2 - .008), ((x0 + x1) / 2 + .008, x1 - .01))]; g.span(x0, x0 + .022, a, b, z, z + .105, "char", .004); g.span(x1 - .022, x1, a, b, z, z + .105, "char", .004)
    g.box(((x0 + x1) / 2, (a + b) / 2, 1.268), (x1 - x0 + .08, b - a + .08, .035), "iron", .004, R(-2, "X")); [g.box((x, b + .014, .80), (.025, .024, .16), "brass", .003) for x in (1.10, 1.30)]
    REAR = R(180, "Z") @ FACE_FRONT; g.box((1.66, b + .006, .98), (.42, .010, .12), "cream", .002); g.text("BOTTLES", .036, "ink", T(1.66, b + .0118, .98) @ REAR, .001, bold=.012, fit=.34); g.box((.74, b + .006, .98), (.42, .010, .12), "cream", .002); g.text("WASTE", .036, "ink", T(.74, b + .0118, .98) @ REAR, .001, bold=.012, fit=.34)
    g.obj("Rear_Lane", C_STREET)


def tree(g, x, y, z, h, rnd):
    """A young maple: forked trunk, layered twigs, single palmate leaves."""
    tips = []

    def clear(q, d, l):
        """Pruned over the escape stair: below head height of the upper flight every branch is turned away from it."""
        for _ in range(14):
            e = q + d.normalized() * l * .8
            if e.x > 8.62 and e.x < W - .14 and 16.6 < e.y < 18.25 or e.z > 2.35: break
            d = d + Vector((.22 if e.x <= 8.62 else -.22 if e.x >= W - .14 else 0, .15 if e.y < 16.6 else -.22 if e.y > 18.25 else 0, .16))
        return d

    def grow(p, d, l, r, lev):
        q = p; pts = [p]; steps = 4
        for i in range(steps): d = (d + Vector((rnd.gauss(0, .13), rnd.gauss(0, .13), rnd.gauss(.04, .06)))).normalized(); q = q + d * l / steps; pts.append(q)
        re_ = r * (.84 if lev < 4 else .5); g.tube(pts, [r + (re_ - r) * i / steps for i in range(steps + 1)], "bark", max(6, 18 - lev * 3))
        if lev < 3: g.lathe([(max(1e-4, math.sin(math.pi * i / 8)) * re_ * 1.10, -math.cos(math.pi * i / 8) * re_ * 1.10) for i in range(9)], "bark", T(*q) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4(), 18 - lev * 3)          # the knot closes the fork
        if lev >= 4: tips.append((q, d)); return
        if lev >= 2: tips.append((pts[2], d)); tips.append((q, d))
        for i in range(3 if lev else 4):
            a = TAU * (i + rnd.random() * .6) / (3 if lev else 4); side = d.orthogonal().normalized(); side.rotate(Matrix.Rotation(a, 3, d)); nd = (d * (.72 if lev else .9) + side * rnd.uniform(.55, .85)); nd.z = nd.z * (.62 if lev > 1 else .9); nd = clear(q, nd, l); grow(q, nd.normalized(), l * rnd.uniform(.62, .78), r * .62, lev + 1)
    grow(Vector((x, y, z)), Vector((.05, -.04, 1)), h * .36, .042, 0)
    lobes = []
    for k in range(7): a = math.radians(-138 + k * 46); L_ = (.52, .82, 1.0, 1.08, 1.0, .82, .52)[k]; lobes += [(math.sin(a - .20) * .30, math.cos(a - .20) * .30), (math.sin(a) * L_, math.cos(a) * L_)]
    lobes += [(math.sin(math.radians(160)) * .24, math.cos(math.radians(160)) * .24)]
    for p, d in tips:
        for _ in range(7):
            s = rnd.uniform(.034, .056); c_ = p + Vector((rnd.gauss(0, .055), rnd.gauss(0, .055), rnd.gauss(-.015, .028)))
            if c_.z < 2.2 and c_.x < 8.42: continue
            M = T(*c_) @ R(rnd.uniform(0, 360), "Z") @ R(rnd.gauss(18, 16), "X") @ R(rnd.gauss(0, 14), "Y")
            q_ = p - d * rnd.uniform(0, .10); g.tube([q_, (q_ + c_) / 2 + Vector((0, 0, .008)), M @ Vector((0, -.22 * s, 0))], .0011, "maple", 3); g.add([(a * s, b * s, 0) for a, b in lobes] + [(0, 0, .15 * s)], [[i, (i + 1) % len(lobes), len(lobes)] for i in range(len(lobes))], "maple", M, None, True)


def court():
    g = G(124); x0, x1, y0, y1 = P.COURT; z = BF
    [g.span(*q, z, z + .012, "gravel", 0) for q in ((x0, x1 - .002, 17.44, y1), (4.70, x1 - .002, y0, 17.44), (x0, 3.09, y0, 17.44), (3.09, 4.70, y0, 16.20))]; cut_face(g, y0, y1, z, z + .012)
    for q in ((3.10, 4.68, 16.22, 17.42), ): tiles_(g, q, z + .003, "stone", .60, .010, .003)
    g.cyl((5.6, 17.0, z + .006), .11, .012, "iron", 28); [g.box((5.6 + k * .03 - .075, 17.0, z + .0185), (.010, .16, .002), "slot", 0) for k in range(6)]
    a, b, c_, d = 8.55, 9.50, 17.40, 18.50
    for q in ((a, a + .05, c_, d), (b - .05, b, c_, d), (a + .05, b - .05, c_, c_ + .05), (a + .05, b - .05, d - .05, d)): g.span(*q, z, z + .55, "corten", .004)
    g.span(a + .05, b - .05, c_ + .05, d - .05, z, z + .49, "soil", 0)
    for k in range(9): plant(g, T(a + .16 + .31 * (k % 3), c_ + .18 + .34 * (k // 3), z + .44), .24, 13, ("leaf", "leaf2")[k % 2], "soil", 1.1, .03)
    g.obj("Court_Ground", C_STREET); g = G(127); tree(g, 9.02, 17.95, z + .48, 3.9, random.Random(12)); g.obj("Court_Maple", C_STREET)
    g = G(125)                                                                    # outdoor unit under the landing
    u0, u1, v0, v1 = 7.15, 8.02, 17.72, 18.06; g.span(u0, u1, v0, v1, z + .10, z + .90, "cream", .014); [g.span(x, x + .06, v0 + .02, v1 - .02, z, z + .10, "iron", .004) for x in (u0 + .08, u1 - .14)]
    for k in range(6): g.lathe([(.05 + k * .042, .004), (.054 + k * .042, .007), (.058 + k * .042, .004)], "iron", T(7.50, v0 - .001, z + .50) @ R(90, "X"), 40)
    g.cyl((7.50, v0 - .003, z + .50), .285, .002, "black", 40, axis="Y"); g.tube([(8.02, 17.90, z + .30), (8.09, 17.90, z + .30), (8.12, 17.90, z + .27), (8.12, 17.90, z + .09), (8.12, 17.87, z + .06), (8.12, 16.27, z + .06), (8.12, 16.24, z + .09), (8.12, 16.24, z + 1.30), (8.12, 16.20, z + 1.33)], .024, "cream", 10)      # under the landing and up the wall, clear of everybody
    COURT_LAMP = (4.62, D + P.TF + .06, z + 2.20); g.lathe([(1e-4, -.06), (.055, -.06), (.055, .05), (.045, .06), (1e-4, .06)], "lamp", T(*COURT_LAMP), 24); g.span(4.57, 4.67, D + P.TF, D + P.TF + .03, z + 2.10, z + 2.30, "iron", .003)
    g.obj("Court_Fittings", C_STREET)


COURT_LAMP = (4.62, D + P.TF + .13, BF + 2.20)


def props():
    bicycle(T(3.45, -.78, .0265) @ R(3, "Z") @ R(-3, "X"))
    g = G(126); y = .010
    plant(g, T(.30, -.50, y), .55, 26, "leaf", "sage_gloss", .45, .125); plant(g, T(.02, -.62, y), .34, 24, "leaf2", "clay_pot", .8, .095)
    for s in (-1, 1):
        Mx = T(6.35, -.62 + s * .16, y) @ R(s * 13, "X"); Rm = Mx.to_3x3().to_4x4(); g.box(Mx @ Vector((0, 0, .36)), (.44, .018, .70), "dark", .004, Rm)
        if s < 0:
            g.box(Mx @ Vector((0, -.010, .38)), (.38, .006, .58), "ink", .001, Rm); tx = lambda t, h, m, z, **k: g.text(t, h, m, Mx @ T(0, -.0135, z) @ FACE_FRONT, .001, fit=.32, **k)
            tx("TODAY", .042, "cream", .620, bold=.012); g.box(Mx @ Vector((0, -.0135, .580)), (.30, .001, .004), "cream", 0, Rm); tx("NEW DUB", .068, "yellow", .515, bold=.016); tx("IN THE BINS", .044, "cream", .430, bold=.012); g.box(Mx @ Vector((0, -.0135, .375)), (.30, .001, .004), "cream", 0, Rm)
            tx("TONIGHT", .042, "cream", .325, bold=.012); tx("TRIO + VOICE 20:00", .060, "yellow", .245, bold=.014); tx("地下 SIDE B", .050, "cream", .155, bold=.006)
    g.obj("Street_Props", C_STREET)


def build(): ground(); pavement(); lane(); court(); props()
