"""SIDE B, the listening bar and venue under the shop: arrival, selector, seats, bar, stage."""
from shell import *

Z = BF; F_ = {q["name"]: q for q in P.FURN if q["lv"] == "B"}
KEEP = iter(["Nao", "ミカ", "Rui", "Ito", "hama", "T.", "木村", "Lena", "Sato", "M&J", "Asano", "Dot", "よし", "Pete"] * 4)                         # regulars' bottles, name on the neck


def chair(g, M, seat="velvet"):
    """Bentwood chair facing +Y, seat 45 cm, back 80 cm: one steamed hoop from the floor over the back, a second one inside it."""
    g.lathe([(1e-4, .425), (.192, .425), (.202, .428), (.207, .435), (.207, .446), (.202, .453), (.19, .455), (1e-4, .455)], "walnut", M, 56); g.lathe([(1e-4, .4795), (.08, .4785), (.13, .4755), (.165, .4690), (.181, .4610), (.186, .4530), (.180, .4500)], seat, M, 56)
    for sx in (-1, 1): g.tube(soft([M @ Vector(q) for q in ((sx * .138, .132, .43), (sx * .150, .150, .28), (sx * .164, .170, .12), (sx * .178, .190, 0))], 5), .0135, "walnut", 14)
    half = [(-.182, -.232, 0), (-.172, -.200, .16), (-.164, -.178, .32), (-.163, -.176, .46), (-.166, -.194, .58), (-.155, -.212, .685), (-.112, -.224, .765), (-.052, -.230, .797)]; g.tube(soft([M @ Vector(q) for q in half + [(0, -.231, .803)] + [(-x, y, z) for x, y, z in half[::-1]]], 5), .0135, "walnut", 14)
    half = [(-.098, -.150, .452), (-.099, -.170, .54), (-.090, -.190, .625), (-.055, -.206, .690)]; g.tube(soft([M @ Vector(q) for q in half + [(0, -.210, .708)] + [(-x, y, z) for x, y, z in half[::-1]]], 6), .0095, "walnut", 12)
    g.tube([M @ Vector((.153 * math.cos(TAU * k / 48), .157 * math.sin(TAU * k / 48) - .010, .235)) for k in range(48)], .0085, "walnut", 12, closed=True)


def table_lamp(g, x, y, z, mat="shade_ox"):
    """Small rechargeable brass lamp; returns the place of its bulb."""
    out = [(.0115 + .0585 * math.sin(math.radians(q)) ** .92, .180 + .066 * math.cos(math.radians(q))) for q in range(0, 91, 9)]
    g.lathe([(1e-4, 0), (.040, 0), (.041, .003), (.040, .009), (.034, .012), (.008, .014), (1e-4, .014)], "brass", T(x, y, z), 48); g.tube([(x, y, z + .010), (x, y, z + .246)], .0045, "brass", 14); g.lathe(out + [(r - .0016, h) for r, h in out[::-1]], mat, T(x, y, z), 64); g.lathe([(1e-4, .254), (.007, .252), (.0115, .246), (.0125, .240)], "brass", T(x, y, z), 32); g.lathe([(1e-4, .186), (.010, .188), (.017, .196), (.018, .206), (.012, .216), (1e-4, .220)], "bulb", T(x, y, z), 24); return (x, y, z + .19)


def clean(g, x, y, z, r=.036, h=.095, n=20): g.lathe([(1e-4, .006), (r - .006, .006), (r, h - .001), (r + .001, h), (r + .002, h - .001), (r - .004, 0), (1e-4, 0)], "crystal", T(x, y, z), n); g.lathe([(r + .0002, h), (r + .0009, h + .0007), (r + .0016, h)], "rim", T(x, y, z), n); g.lathe([(r - .0066, .0066), (r - .0058, .0072), (r - .0050, .0066)], "rim", T(x, y, z), n)      # light gathers in the rim and in the foot


def tumbler(g, x, y, z, m="liquor", h=.085):
    """Drink on a felt coaster. The liquid stays 1.5 mm inside the glass, one large cube of ice in it."""
    g.cyl((x, y, z), .045, .003, "terra", 40); g.lathe([(1e-4, .0030), (.029, .0030), (.031, .0045), (.0360, h - .001), (.0370, h), (.0380, h - .001), (.0325, .001), (.031, 0), (1e-4, 0)], "crystal", T(x, y, z + .003), 36); g.lathe([(.0362, h), (.0370, h + .0008), (.0378, h)], "rim", T(x, y, z + .003), 36); lv = h * .52; q = .031 + .005 * (lv - .0045) / (h - .0055) + .0002
    g.lathe([(1e-4, .0029), (.0290, .0029), (.0312, .0047), (q, lv - .001), (q - .001, lv), (1e-4, lv)], m, T(x, y, z + .003), 32); g.box((x + .003, y - .002, z + .003 + lv - .006), (.030, .030, .030), "clear", .004, R(g.rnd.uniform(0, 90), "Z") @ R(12, "X"))


TABLE_LAMPS, SLIT = [], None


def seating():
    g = G(400); f = F_["Banquette"]; n = 6; L_ = (f["y1"] - f["y0"]) / n
    g.span(f["x0"], f["x1"] - .03, f["y0"], f["y1"], Z + .08, Z + .30, "walnut", .005); g.span(f["x0"], f["x1"] - .09, f["y0"] + .04, f["y1"] - .04, Z, Z + .08, "char", 0)
    for k in range(n): y = f["y0"] + (k + .5) * L_; upholstery(g, T(f["x0"] + .335, y, Z + .305) @ R(90, "Z"), L_ - .006, .55, .145, "velvet", crown=.014); upholstery(g, T(f["x0"] + .055, y, Z + .46) @ R(90, "Z") @ R(84, "X") @ T(0, .20, 0), L_ - .006, .42, .085, "velvet", crown=.012)
    g.span(f["x0"], f["x0"] + .075, f["y0"], f["y1"], Z + .90, Z + .935, "walnut", .006)
    a = F_["Absorbers above the banquette"]; g.span(XR + .001, XR + .16, a["y0"] - .05, a["y1"] + .05, Z + 2.45, Z + 2.475, "walnut", .003); g.span(XR + .13, XR + .16, a["y0"] - .05, a["y1"] + .05, Z + 2.415, Z + 2.45, "walnut", .002); g.span(XR + .10, XR + .125, a["y0"], a["y1"], Z + 2.442, Z + 2.4495, "strip", 0)
    for k in range(3): w = (a["y1"] - a["y0"] - .12) / 3; y = a["y0"] + k * (w + .06); g.span(a["x0"] + .012, a["x1"] - .02, y, y + w, Z + a["z0"], Z + a["z1"], ("wool", "brick", "wool")[k], .014); g.span(a["x0"] + .001, a["x0"] + .012, y + .03, y + w - .03, Z + a["z0"] + .03, Z + a["z1"] - .03, "char", 0)
    for k in range(3):
        t = F_[f"Banquette table {k + 1}"]; x, y = (t["x0"] + t["x1"]) / 2, (t["y0"] + t["y1"]) / 2; g.span(t["x0"], t["x1"], t["y0"], t["y1"], Z + .690, Z + .72, "mid", .008); g.lathe([(1e-4, 0), (.19, 0), (.195, .010), (.03, .026), (.024, .05), (.024, .66), (.08, .690), (1e-4, .690)], "iron", T(x, y, Z), 36)
        TABLE_LAMPS.append(table_lamp(g, x - .10, y + .18, Z + .72, "shade_gold")); tumbler(g, x + .10, y - .14, Z + .72, ("liquor", "liquor3", "liquor2")[k]); tumbler(g, x - .14, y - .02, Z + .72, "liquor3") if k != 1 else None
        c = F_[f"Banquette chair {k + 1}"]; chair(g, T((c["x0"] + c["x1"]) / 2, (c["y0"] + c["y1"]) / 2, Z) @ R(90 + (-6, 4, 9)[k], "Z"), "velvet")
    g.obj("SideB_Banquette", C_VENUE)
    for k in range(4):
        g = G(401 + k); t = F_[f"Table {k + 1}"]; x, y = (t["x0"] + t["x1"]) / 2, (t["y0"] + t["y1"]) / 2; g.lathe([(1e-4, 0), (.20, 0), (.205, .010), (.03, .028), (.022, .05), (.022, .665), (.08, .692), (1e-4, .692)], "iron", T(x, y, Z), 40); g.lathe([(1e-4, .692), (.315, .692), (.322, .700), (.322, .714), (.315, .72), (1e-4, .72)], "mid", T(x, y, Z), 64); g.lathe([(.3222, .698), (.3245, .700), (.3245, .714), (.3222, .716)], "brass", T(x, y, Z), 64)
        TABLE_LAMPS.append(table_lamp(g, x + .02, y + .14, Z + .72)); tumbler(g, x - .16, y - .08, Z + .72, ("liquor", "liquor2", "liquor3", "liquor")[k])
        if k % 2 == 0: tumbler(g, x + .13, y - .15, Z + .72, "liquor3")
        for s, a_ in (("a", -10), ("b", 14)): c = F_[f"Chair {k + 1}{s}"]; chair(g, T((c["x0"] + c["x1"]) / 2, (c["y0"] + c["y1"]) / 2, Z) @ R(a_, "Z"), "velvet2" if (k + (s == "a")) % 2 else "velvet")
        g.obj(f"SideB_Table_{k + 1}", C_VENUE)
    g = G(405); t = F_["Standing table"]; x, y = 9.20, 3.10; g.lathe([(1e-4, 0), (.20, 0), (.205, .010), (.03, .028), (.022, .05), (.022, .99), (.08, 1.02), (1e-4, 1.02)], "iron", T(x, y, Z), 40); g.lathe([(1e-4, 1.02), (.295, 1.02), (.300, 1.028), (.300, 1.044), (.295, 1.05), (1e-4, 1.05)], "mid", T(x, y, Z), 56); TABLE_LAMPS.append(table_lamp(g, x + .10, y + .10, Z + 1.05, "shade_gold"))
    g.obj("SideB_Standing_Table", C_VENUE)


DESK_LAMP = (7.40, 1.62, Z + 1.60)


def selector():
    """Desk between two loudspeakers with the house records behind it: one person plays records and mixes the band."""
    s = F_["Selector's records"]; r = F_["Selector riser"]; d = F_["Selector and sound desk"]; g = G(410)
    g.span(r["x0"], r["x1"], r["y0"], r["y1"], Z, Z + .176, "char", .003); lay(g, (r["x0"] + .002, r["x1"] - .002, r["y0"] + .002, r["y1"] - .002), Z + r["z1"], "boards", "x", .14, .024); w = s["x1"] - s["x0"]; h = s["z1"]; dp = s["y1"] - s["y0"]
    g.span(r["x0"], r["x0"] + .012, r["y0"], r["y1"], Z + .186, Z + .202, "brass", 0); g.span(r["x1"] - .012, r["x1"], r["y0"], r["y1"], Z + .186, Z + .202, "brass", 0)
    with turned(g, s["x1"], s["y1"], 180, Z):
        n = 9; bw = w / n; rows = [.10 + k * .385 for k in range(5)]
        for k in range(n + 1): x = min(max(k * bw, .012), w - .012); g.span(x - .011, x + .011, 0, dp - .002, .06, h, "walnut", .003)
        for z in rows + [h - .022]: g.span(0, w, 0, dp - .002, z - .020, z, "walnut", .002) if z < h - .03 else g.span(0, w, 0, dp - .002, z, z + .022, "walnut", .003)
        g.span(.02, w - .02, .04, dp - .02, 0, .08, "char", 0); g.span(0, w, dp - .012, dp - .002, .06, h, "mid", 0); keys = list(SECTIONS)
        for i, z in enumerate(rows):
            for k in range(n):
                a, b = k * bw + .013, (k + 1) * bw - .013
                if i == 3 and k in (2, 6): face_out((a + b) / 2, .12, z + .003, (21, 33)[k == 6], 9); continue
                if i == 0 and k in (3, 4, 5):                                                                          # amplifiers for the room at the bottom, near the floor sockets
                    g.box(((a + b) / 2, .17, z + .155), (bw - .05, .28, .27), "black", .005); [g.cyl(((a + b) / 2 - .10 + q * .10, .028, z + .24), .012, .012, "steel", 14, axis="Y") for q in range(3)]; [g.box(((a + b) / 2, .028, z + .06 + q * .022), (bw - .10, .002, .008), "slot", 0) for q in range(6)]; g.box(((a + b) / 2 + .13, .028, z + .24), (.008, .002, .008), "led", 0); continue
                spines(a, b, .012, z + .001, fam=fam(keys[(k + i * 4) % 13]), fill=(1, 1, .9)[(i + k) % 3])
    x0, x1, y0, y1, h = d["x0"], d["x1"], d["y0"], d["y1"], Z + d["z1"]
    g.grain = 0; g.span(x0, x1, y0, y1, h - .05, h, "walnut", .008); g.grain = None; g.span(x0 + .03, x1 - .03, y1 - .06, y1 - .035, Z + .20, h - .05, "walnut", .003); x = x0 + .04
    while x < x1 - .05: g.lathe([(.016, 0), (.016, .885)], "walnut", T(x, y1 - .034, Z + .205), 12); x += .0405
    for x in (x0 + .03, 7.40, x1 - .06): g.span(x, x + .03, y0 + .05, y1 - .06, Z + .20, h - .05, "walnut", .003)
    g.span(x0 + .06, x1 - .06, y0 + .10, y1 - .07, Z + .60, Z + .62, "walnut", .002); spines(x0 + .10, 7.36, y0 + .14, Z + .621, fill=.8)
    with turned(g, 7.40, 1.80, 0):                                                                                       # rotary mixer between the decks
        g.box((0, 0, h + .05), (.32, .26, .10), "black", .006); g.box((0, -.01, h + .1015), (.30, .24, .003), "steel", .001); [(g.cyl((-.11 + k * .055, .04, h + .102), .018, .026, "black", 28), g.box((-.11 + k * .055, .050, h + .1285), (.003, .014, .002), "cream", 0)) for k in range(5)]; [g.cyl((-.11 + c * .044, -.03 - r_ * .042, h + .102), .008, .014, "cream" if r_ else "terra_gloss", 14) for r_ in range(2) for c in range(6)]; [vu_face(g, T(q * .07, .095, h + .1032), .11, .036, 5 * q) for q in (-1, 1)]
    with turned(g, 8.30, 1.80, 0):                                                                                       # small desk for the stage: faders, encoders, screen
        M = T(0, 0, h + .045) @ R(8, "X"); Rm = M.to_3x3().to_4x4(); g.box(M.translation, (.46, .42, .07), "iron", .008, Rm); g.box(M @ Vector((0, .13, .037)), (.24, .12, .003), "till_ui", 0, Rm); [g.box(M @ Vector((-.10 + k * .025, .115 + .010 * math.sin(k * 1.7), .0392)), (.010, .06 + .03 * math.sin(k * 1.3), .001), "terra" if k == 6 else "till_ink", 0, Rm) for k in range(9)]
        for k in range(12): xq = -.198 + k * .036; g.box(M @ Vector((xq, -.10, .0365)), (.004, .13, .002), "slot", 0, Rm); g.box(M @ Vector((xq, -.10 + .05 * math.sin(k * 1.9), .044)), (.016, .030, .014), "cream" if k % 4 else "terra_gloss", .003, Rm); g.box(M @ Vector((xq, .012, .0375)), (.014, .010, .004), "led" if k in (3, 9) else "vu", 0, Rm)
    headphones(g, T(6.98, 1.60, h + .036) @ R(35, "Z") @ R(82, "X")); g.lathe([(1e-4, 0), (.045, 0), (.045, .010), (1e-4, .010)], "brass", T(7.40, 2.08, h), 24); g.tube([(7.40, 2.08, h), (7.40, 2.08, h + .32), (7.40, 2.04, h + .42), (7.40, 1.92, h + .46), (7.40, 1.80, h + .455)], .006, "brass", 10); g.lathe([(.016, .045), (.032, .035), (.052, -.018), (.050, -.018), (.028, .030), (.012, .038)], "brass", T(7.40, 1.76, h + .43), 28); g.lathe([(1e-4, -.012), (.022, -.004), (.018, .022), (1e-4, .028)], "bulb", T(7.40, 1.76, h + .43), 18)
    for n_ in ("Booth monitor, left", "Booth monitor, right"): b = F_[n_]; x, y = (b["x0"] + b["x1"]) / 2, (b["y0"] + b["y1"]) / 2; speaker(g, T(x, y - .02, Z + b["z0"]) @ R((14 if x < 7 else -14), "Z"), .52, "walnut"); Mb = T(x, y - .02, Z + b["z0"]) @ R((14 if x < 7 else -14), "Z"); Rb = Mb.to_3x3().to_4x4(); g.box(Mb @ Vector((0, .1055, .13)), (.085, .003, .060), "black", .001, Rb); [g.box(Mb @ Vector((s_ * .018, .110, .13)), (.012, .010, .012), "brass", .002, Rb) for s_ in (-1, 1)]; g.box(Mb @ Vector((0, .1055, .335)), (.060, .002, .016), "brass", 0, Rb); g.tube([(x, y, Z + b["z1"]), (x, y, -P.SLAB)], .012, "iron", 10)
    g.obj("SideB_Selector", C_VENUE)
    for k, x in enumerate((6.70, 7.835)): turntable(f"TT_SideB_{k + 1}", C_VENUE, T(x + (-.02 if k == 0 else 0), 1.80, h), "walnut", ("hero", (30, 7)[k]), spin=5 if k == 0 else 0, playing=k == 0)


BAR_PENDANTS = [(2.48, y, Z + 1.80) for y in (9.10, 10.20, 11.30)]


def bar():
    X0, X1, Y0_, Y1_ = 2.24, 2.72, 8.45, 11.95; YS = 11.10; H = Z + 1.06; U0, U1, SH = 1.765, 2.236, .13; g = G(420); b = F_["Back bar with refrigerators"]; sh = F_["Bottle and record shelves"]
    w = b["y1"] - b["y0"]; dp = b["x1"]; h = b["z1"]
    with turned(g, dp, b["y0"], 90, Z):                                                                                  # back bar: drawn from the staff aisle; first metre coffee and glasses, then fridges, then records
        g.grain = 0; g.span(0, w, -.012, dp - .004, h - .035, h, "mid", .005); g.grain = None; g.span(.01, w - .01, .06, dp - .02, 0, .10, "char", 0); n = 7; bw = w / n
        for k in range(n + 1): x = min(max(k * bw, .010), w - .010); g.span(x - .010, x + .010, .0, dp - .01, .10, h - .035, "walnut", .002)
        for k in range(n):
            a, c = k * bw + .012, (k + 1) * bw - .012; m = (a + c) / 2
            if k in (1, 2, 4):                                                                                            # glass-door refrigerators
                [g.span(*q, "black", .001) for q in ((a, c, dp - .040, dp - .03, .12, h - .045), (a, a + .018, .03, dp - .04, .12, h - .045), (c - .018, c, .03, dp - .04, .12, h - .045), (a + .018, c - .018, .03, dp - .04, .12, .138), (a + .018, c - .018, .03, dp - .04, h - .063, h - .045))]; g.span(a + .019, c - .019, dp - .0405, dp - .042, .139, h - .064, "paper_white", 0); g.span(a + .035, c - .035, .020, .026, .17, h - .09, "glass", 0); [g.span(*q, .012, .030, *r, "iron", .002) for q, r in (((a, a + .035), (.12, h - .045)), ((c - .035, c), (.12, h - .045)), ((a + .035, c - .035), (.12, .17)), ((a + .035, c - .035), (h - .09, h - .045)))]; g.tube([(c - .018, -.004, .30), (c - .018, -.022, .32), (c - .018, -.022, .70), (c - .018, -.004, .72)], .006, "steel", 8); g.span(a + .04, c - .04, .040, .052, h - .070, h - .0635, "strip", 0)
                for r_ in range(2): g.span(a + .02, c - .02, .04, dp - .05, .165 + r_ * .315, .172 + r_ * .315, "steel", 0); [bottle(g, a + .075 + q * (c - a - .15) / 5, .10 + .11 * (q % 2), .175 + r_ * .315, .24, ("wine", "clear", "amber")[(q + r_ + k) % 3]) for q in range(6)]
            else: [(g.span(a, c, .0, .018, z0, z1, "walnut", .004), g.cyl((m, -.010, (z0 + z1) / 2), .010, .012, "brass", 14, axis="Y")) for z0, z1 in ((.12, .47), (.485, h - .045))]
        # shelves on the wall: bottles over the working end, records of the week towards the stage
        sd = sh["x1"]; y_ = dp - sd; n = 9; bw = w / n; rows = (sh["z0"], sh["z0"] + .44)
        for z in rows + (sh["z1"] - .024,): g.span(0, w, y_, dp - .004, z, z + .024, "walnut", .003)
        for k in range(n + 1): x = min(max(k * bw, .010), w - .010); g.span(x - .010, x + .010, y_ + .01, dp - .004, sh["z0"], sh["z1"], "walnut", .002)
        g.span(0, w, dp - .012, dp - .004, sh["z0"], sh["z1"], "walnut", 0); g.span(.02, w - .02, y_ + .075, y_ + .095, sh["z0"] - .010, sh["z0"] - .001, "strip", 0); [g.span(.02, w - .02, dp - .030, dp - .014, z + .024, z + .032, "strip", 0) for z in rows]; g.span(.02, 3 * bw - .02, dp - .032, dp - .030 + .012, rows[0] + .230, rows[0] + .238, "strip", 0)
        for r_, z in enumerate(rows):
            for k in range(n):
                a, c = k * bw + .014, (k + 1) * bw - .014
                if k < 3 and not r_:                                                                                          # clean glasses, two layers, enough for a full house
                    g.span(a, c, y_ + .02, dp - .03, z + .218, z + .230, "walnut", .001); [clean(g, a + .040 + q * (c - a - .080) / 5, y_ + .058 + v * .083, z + (.024 if not l else .230), .034, (.095, .125, .095)[k], 16) for q in range(6) for v in range(3) for l in range(2)]
                elif k < 5: [bottle(g, a + .055 + q * (c - a - .11) / 3 + g.rnd.uniform(-.004, .004), y_ + .085 + .10 * (q % 2), z + .024, g.rnd.choice([.26, .29, .32]), g.rnd.choice(["amber", "bottle", "clear", "smoke", "clear", "amber"]), next(KEEP) if r_ and (q + k) % 2 == 0 else None) for q in range(4)]
                elif k == 7 and r_: face_out((a + c) / 2, y_ + .10, z + .026, 18, 8)
                else: spines(a, c, y_ + .012, z + .025, fill=(1, .85, .93)[k % 3])
        [clean(g, .30 + (k % 7) * .092, .13 + .10 * (k // 7), h + .003) for k in range(14)]; g.box((.576, .18, h + .001), (.74, .26, .003), "cream", 0)                                       # washed by hand, drying on a cloth
        x = 2.92; g.cyl((x, .20, h), .055, .012, "walnut", 40); g.lathe([(1e-4, .004), (.046, .004), (.056, .05), (.050, .10), (.030, .125), (.030, .128), (.055, .10), (.060, .05), (.050, 0), (1e-4, 0)], "glass", T(x, .20, h + .012), 40); g.lathe([(1e-4, .006), (.043, .006), (.052, .045), (1e-4, .045)], "dark", T(x, .20, h + .012), 32); g.lathe([(.020, 0), (.062, .075), (.066, .075), (.024, 0)], "porcelain", T(x, .20, h + .142), 40)      # hand-drip coffee
        kx = 2.66; g.lathe([(1e-4, 0), (.075, 0), (.077, .004), (.077, .016), (1e-4, .018)], "black", T(kx, .19, h), 40); g.lathe([(1e-4, .018), (.070, .018), (.072, .024), (.058, .110), (.055, .114), (.012, .122), (1e-4, .122)], "steel", T(kx, .19, h), 48); g.lathe([(.006, .120), (.007, .130), (.012, .136), (.011, .144), (1e-4, .147)], "walnut", T(kx, .19, h), 24)      # electric kettle with a long spout
        g.tube(soft([(kx + .060, .19, h + .045), (kx + .100, .19, h + .052), (kx + .112, .19, h + .095), (kx + .122, .19, h + .128), (kx + .148, .19, h + .136)], 7), .0052, "steel", 12); g.tube(soft([(kx - .052, .19, h + .110), (kx - .090, .19, h + .128), (kx - .122, .19, h + .105), (kx - .118, .19, h + .045)], 7), .0085, "walnut", 12)
        g.box((3.30, .175, h + .17), (.20, .30, .34), "steel", .014); g.lathe([(.035, 0), (.050, .02), (.072, .11), (.074, .112), (.074, .118), (1e-4, .120)], "smoke", T(3.30, .150, h + .34), 40); g.box((3.30, .018, h + .20), (.09, .030, .12), "black", .008); g.lathe([(.016, 0), (.034, .060), (.036, .060), (.018, 0)], "steel", T(3.30, .012, h + .085), 28)                               # grinder
        g.box((3.62, .19, h + .105), (.29, .17, .18), "steel", .030); [g.box((3.62, .19 + q, h + .1945), (.235, .026, .003), "slot", 0) for q in (-.032, .032)]; g.box((3.775, .19, h + .125), (.022, .036, .012), "black", .003); g.box((3.62, .19, h + .010), (.27, .15, .012), "black", .002)                    # toaster, plates and saucers
        for k in range(9): g.lathe([(1e-4, 0), (.055, 0), (.086, .012), (.088, .014), (.086, .015), (.055, .004), (1e-4, .004)], "porcelain", T(3.95, .19, h + k * .0062), 44)
        for k in range(7): g.lathe([(1e-4, 0), (.040, 0), (.068, .010), (.070, .012), (.040, .004), (1e-4, .004)], "sage_gloss", T(4.16, .16, h + k * .0058), 40)
        for k in range(6): mug(g, 2.02 + (k % 3) * .115, .13 + .115 * (k // 3), h, ("porcelain", "sage_gloss", "cream")[k % 3])
    g.span(.13, .19, Y0_ + .10, 12.80, Z + sh["z1"] + .001, Z + sh["z1"] + .014, "steel", .001); g.span(.14, .18, Y0_ + .12, 12.78, Z + sh["z1"] + .014, Z + sh["z1"] + .018, "strip", 0)                    # light on top of the shelves, up to the ceiling
    # counter: walnut flutes, thick oak top, brass foot rail
    g.grain = 1; g.span(X0, X1, Y0_, YS, H - .06, H, "mid", .009); g.span(X0, 2.47, YS + .001, Y1_, H - .06, H, "mid", .009); lo = F_["Low bar ledge"]; g.span(lo["x0"] - .02, lo["x1"], YS + .012, Y1_, Z + lo["z0"], Z + lo["z1"], "mid", .008); g.grain = None
    g.span(2.462, 2.482, Y0_ + .01, Y1_ - .001, Z + .09, H - .06, "walnut", .002); g.span(2.44, 2.462, Y0_ + .03, Y1_ - .02, Z, Z + .10, "char", 0); y = Y0_ + .035
    while y < Y1_ - .03: g.lathe([(.0165, 0), (.0165, .895 if y < YS else .640)], "walnut", T(2.484, y, Z + .095), 12); y += .0405
    for y in (Y0_ + .02, YS - .03): g.prism([(2.48, H - .061), (2.70, H - .061), (2.70, H - .10), (2.50, H - .30), (2.48, H - .30)], .03, "walnut", T(0, y + .03, 0) @ M_xz(0)); g.span(2.49, 2.72, YS + .001, YS + .012, H - .30, H - .06, "walnut", .002) if y > 9 else None
    for y in (YS + .06, Y1_ - .04): g.prism([(2.48, Z + lo["z0"]), (2.86, Z + lo["z0"]), (2.86, Z + lo["z0"] - .04), (2.50, Z + lo["z0"] - .22), (2.48, Z + lo["z0"] - .22)], .03, "walnut", T(0, y + .015, 0) @ M_xz(0))
    g.tube([(2.66, Y0_ + .06, Z + .20), (2.66, YS - .05, Z + .20)], .016, "brass", 12); [(g.tube([(2.485, y, Z + .245), (2.62, y, Z + .235), (2.66, y, Z + .20)], .009, "brass", 8), g.cyl((2.49, y, Z + .245), .022, .008, "brass", 16, axis="X")) for y in (Y0_ + .25, 9.75, YS - .25)]; g.span(2.60, 2.62, Y0_ + .06, YS - .06, H - .068, H - .0602, "strip", 0)
    g.span(U1 + SH, 2.462, Y1_ - .022, Y1_ - .001, Z, H - .061, "walnut", .003); g.span(U0 + SH, U1 + SH, Y1_ - .018, Y1_ - .001, Z, Z + .90, "walnut", .003); g.span(U1 + SH + .001, U1 + SH + .012, Y0_ + .004, Y1_ - .024, Z + .90, H - .061, "steel", 0)                       # closed end towards the stage, splashback under the top
    # working side, from the entrance to the stage: ice, bottle rail, hand basin, glass washer, two bowls, waste
    with turned(g, SH, 0, 0):                                                                                            # drawn against the front panel, moved under the top
        for n_, a_, b_ in (("Ice well", 8.45, 9.65), ("Hand basin", 9.65, 10.05), ("Washer", 10.05, 10.65), ("Sink", 10.65, 11.35), ("Waste", 11.35, Y1_ - .018)):
            a, c = a_ + .003, b_ - .003; g.span(U0, U1, a, c, Z + .10, Z + (.90 if n_ in ("Washer", "Waste") else .62), "steel", .003); g.span(U0 + .04, U1 - .01, a + .02, c - .02, Z, Z + .10, "iron", 0)
            if n_ in ("Ice well", "Hand basin", "Sink"):
                for q in ((U0, U0 + .022, a, c), (U1 - .055, U1, a, c), (U0 + .022, U1 - .055, a, a + .022), (U0 + .022, U1 - .055, c - .022, c)): g.span(*q, Z + .62, Z + .90, "steel", .003)
            for yd in {"Hand basin": (9.85,), "Sink": (10.83, 11.17)}.get(n_, ()): g.lathe([(1e-4, .003), (.018, .002), (.026, .004), (.030, .002), (.030, 0)], "iron", T(1.98, yd, Z + .6205), 28)
            if n_ == "Sink": g.span(U0 + .022, U1 - .055, 10.985, 11.015, Z + .62, Z + .885, "steel", .003)
            if n_ == "Hand basin": g.lathe([(.020, 0), (.020, .006), (.012, .010), (.012, .10)], "steel", T(2.205, 9.85, Z + .90), 24); g.tube(soft([(2.205, 9.85, Z + .985), (2.20, 9.85, Z + 1.03 - .045), (2.15, 9.85, Z + .992), (2.09, 9.85, Z + .985), (2.075, 9.85, Z + .955)], 6), .009, "steel", 14); g.box((2.205, 9.885, Z + .965), (.012, .045, .010), "steel", .003); g.lathe([(1e-4, 0), (.024, 0), (.024, .060), (.010, .070), (.005, .090), (1e-4, .092)], "porcelain", T(1.795, 9.70, Z + .9005), 24)
            if n_ == "Sink": g.lathe([(.022, 0), (.022, .008), (.013, .012), (.013, .06)], "steel", T(2.205, 11.0, Z + .90), 24); g.tube(soft([(2.205, 11.0, Z + .955), (2.204, 11.0, Z + .985), (2.16, 11.0, Z + .990), (2.02, 11.0, Z + .985), (1.985, 11.0, Z + .980), (1.975, 11.0, Z + .945)], 6), .010, "steel", 14); [g.box((2.205, 11.0 + s_ * .040, Z + .930), (.012, .050, .011), "steel", .003) for s_ in (-1, 1)]
        for k in range(120): g.box((U0 + g.rnd.uniform(.045, .39), 8.50 + g.rnd.uniform(0, .47), Z + .66 + g.rnd.uniform(0, .13)), (.032, .032, .032), "clear", .006, R(g.rnd.uniform(0, 90), "Z") @ R(g.rnd.uniform(0, 60), "X"))
        g.tube(soft([(1.93, 8.80, Z + .80), (1.90, 8.86, Z + .89), (1.88, 8.93, Z + .945)], 5), .009, "steel", 12); g.span(U0 + .022, U1 - .055, 9.02, 9.045, Z + .62, Z + .895, "steel", .002)                                                                   # scoop, partition
        for r_ in range(3): [bottle(g, U0 + .078 + r_ * .118, 9.105 + k * .098, Z + .625, .30, ("amber", "clear", "bottle", "smoke", "clear")[(k + r_ * 2) % 5]) for k in range(5 + (r_ < 2))]                                                             # open rail: seventeen bottles within reach
        g.box((U0 - .003, 10.35, Z + .47), (.008, .54, .66), "steel", .004); g.tube([(U0 - .008, 10.12, Z + .72), (U0 - .036, 10.12, Z + .72), (U0 - .036, 10.58, Z + .72), (U0 - .008, 10.58, Z + .72)], .007, "iron", 10); g.box((U0 - .0045, 10.35, Z + .845), (.004, .16, .035), "till_ui", 0); [g.box((U0 - .004, 11.50 + k * .285, Z + .46), (.010, .265, .70), ("iron", "sage_gloss")[k], .006) for k in range(2)]; [g.text(t_, .030, "cream", T(U0 - .0092, 11.50 + k * .285, Z + .70) @ FACE_LEFT, .0005, bold=.012, fit=.2) for k, t_ in enumerate(("WASTE", "KEG 10 L"))]
        g.span(U0 + .03, U1 - .04, 10.10, 10.60, Z + .900, Z + .908, "iron", .001); [g.span(U0 + .03, U1 - .04, y, y + .006, Z + .908, Z + .965, "iron", 0) for y in (10.10, 10.594)]; [g.span(x_, x_ + .006, 10.10, 10.60, Z + .908, Z + .965, "iron", 0) for x_ in (U0 + .03, U1 - .046)]; [clean(g, U0 + .085 + .083 * (k % 3), 10.16 + .095 * (k // 3), Z + .909, .035, .095, 18) for k in range(15)]                     # the basket for the washer: used glasses wait here, not under the guests' noses at the low ledge
    # on the counter: till and card reader at the entrance end, where people arrive
    till(g, T(2.455, 9.09, H) @ R(-90, "Z"), (("Coffee x2", 1200), ("Hojicha highball", 900), ("Lager, small", 600)), "SIDE B"); g.box((2.625, 9.395, H + .018), (.150, .085, .026), "black", .007, R(6, "Z")); g.box((2.648, 9.397, H + .032), (.066, .066, .002), "vu", 0, R(6, "Z"))
    Mm = T(2.62, 9.585, H + .092) @ R(-9, "Y"); g.box(Mm.translation, (.003, .130, .184), "dark", .001, R(-9, "Y")); g.quad_uv(.130, .184, sheet_uv("menu"), "print", Mm @ T(.0021, 0, 0) @ FACE_RIGHT); g.box((2.615, 9.585, H + .006), (.05, .14, .012), "walnut", .002)
    tumbler(g, 2.60, 9.83, H, "liquor"); tumbler(g, 2.58, 10.43, H, "liquor3"); g.box((2.375, 10.08, H + .003), (.22, .50, .006), "rubber", .002); [clean(g, 2.325 + .10 * (k % 2), 9.92 + .105 * (k // 2), H + .006) for k in range(6)]
    g.span(2.252, 2.268, 9.40, 11.60, H - .070, H - .061, "strip", 0)                                    # light over the sinks, under the edge of the counter
    tx, ty = 2.345, 10.985; g.box((tx - .02, ty, H + .012), (.20, .24, .022), "steel", .004); g.box((tx - .02, ty, H + .0235), (.175, .215, .002), "slot", 0); [g.box((tx - .02, ty - .096 + k * .024, H + .0255), (.170, .005, .003), "steel", 0) for k in range(9)]      # one tap for the lager on the menu, its tray drains into the sink below
    g.lathe([(1e-4, 0), (.042, 0), (.042, .010), (.026, .020), (.0235, .06), (.0235, .255), (.029, .262), (.030, .300), (.024, .322), (1e-4, .330)], "brass", T(tx + .055, ty, H + .024), 44); g.tube([(tx + .035, ty, H + .285), (tx - .010, ty, H + .285), (tx - .022, ty, H + .275), (tx - .024, ty, H + .225)], .0085, "steel", 16); g.lathe([(1e-4, 0), (.007, .004), (.0125, .040), (.0135, .090), (.008, .102), (1e-4, .104)], "ink", T(tx - .002, ty, H + .294) @ R(-6, "Y"), 28); g.lathe([(1e-4, 0), (.030, 0), (.030, .004), (1e-4, .004)], "porcelain", T(tx + .0795, ty, H + .205) @ R(90, "Y"), 36); g.text("生", .034, "terra", T(tx + .0838, ty, H + .205) @ FACE_RIGHT, .0004, bold=.010)
    g.lathe([(1e-4, 0), (.034, 0), (.036, .004), (.041, .10), (.043, .128), (.036, .160), (.031, .172), (.022, .180), (.022, .196), (.018, .202), (1e-4, .203)], "steel", T(2.32, 9.70, H), 40); g.lathe([(1e-4, 0), (.018, 0), (.010, .030), (.018, .062), (.017, .062), (1e-4, .034)], "steel", T(2.33, 9.60, H), 28)                                              # shaker, jigger
    g.lathe([(1e-4, 0), (.050, 0), (.075, .028), (.088, .066), (.086, .066), (.073, .030), (.048, .004), (1e-4, .004)], "porcelain", T(2.36, 10.80, H), 48)
    for k, (dx, dy, dz) in enumerate(((-.030, -.020, .040), (.032, -.016, .042), (.002, .036, .041), (.004, .002, .082))): g.lathe([(1e-4, -.049), (.0045, -.047), (.0075, -.040), (.020, -.026), (.0285, -.006), (.0280, .008), (.019, .027), (.0085, .037), (.006, .043), (1e-4, .046)], "lemon", T(2.36 + dx, 10.80 + dy, H + dz) @ R(70 * k, "Z") @ R(82, "X"), 24)
    g.box((2.36, 10.56, H + .008), (.15, .22, .015), "mid", .004); [(g.lathe([(1e-4, -.002), (.026, -.002), (.027, 0), (.026, .002), (1e-4, .002)], "lemon", T(2.33 + .010 * k, 10.50 + .030 * k, H + .018 + .003 * k) @ R(9, "X"), 28), g.lathe([(1e-4, .0024), (.0235, .0024)], "cream", T(2.33 + .010 * k, 10.50 + .030 * k, H + .018 + .003 * k) @ R(9, "X"), 28), [g.add([(.0036 * math.cos(q), .0036 * math.sin(q), .0027)] + [(.0212 * math.cos(q + p_), .0212 * math.sin(q + p_), .0027) for p_ in (-.31, -.15, 0, .15, .31)], [[0, 1, 2, 3, 4, 5]], "lemon_flesh", T(2.33 + .010 * k, 10.50 + .030 * k, H + .018 + .003 * k) @ R(9, "X"), None, False) for q in (TAU * (j + .3 * k) / 9 for j in range(9))]) for k in range(4)]; g.prism([(-.009, .0525), (-.009, -.0525), (.0035, -.044), (.009, -.028), (.009, .0525)], .0015, "blade", T(2.412, 10.55, H + .0158) @ R(4, "Z")); g.box((2.406, 10.648, H + .018), (.016, .085, .010), "walnut", .003, R(4, "Z"))
    for k in range(3): s = F_[f"Bar stool {k + 1}"]; stool(g, T((s["x0"] + s["x1"]) / 2, (s["y0"] + s["y1"]) / 2, Z) @ R(17 * k, "Z"), "velvet", .76)
    g.obj("SideB_Bar", C_VENUE)
    for k, (x, y, z) in enumerate(BAR_PENDANTS): pendant(f"SideB_Bar_Pendant_{k + 1}", x, y, z + .075, -P.SLAB, .125, "brass", C_VENUE)

    def gate(g, w, hh): g.span(0, w, -.015, .015, .06, hh, "walnut", .003); g.span(0, w, -.022, .022, hh - .02, hh, "brass", .002); g.box((w - .06, -.0165, .80), (.034, .003, .15), "brass", 0); g.box((w / 2, .0165, .72), (.22, .003, .06), "cream", 0); g.text("STAFF", .028, "ink", T(w / 2, .0185, .72) @ R(180, "Z") @ FACE_FRONT, .0005, bold=.014, fit=.17)
    hang(door_named("Bar gate"), gate, 0, C_VENUE)


from shop import till

x0_, x1_, y0_, y1_, SH = P.STAGE; SZ = Z + SH
LB_Y, BB_Y = 9.72, 12.54
STAGE_LAMPS = [((x, LB_Y, Z + 2.76), t, c) for x, t, c in ((5.80, (5.60, 10.96, Z + 1.35), "#FFC58A"), (6.35, (6.90, 11.95, Z + 1.55), "#FFE2BE"), (6.95, (7.95, 10.86, Z + 1.75), "#FFE2BE"), (7.50, (7.90, 12.85, Z + 1.70), "#FFB45E"), (8.05, (8.52, 12.2, Z + 1.35), "#FFE2BE"), (8.60, (8.52, 11.6, Z + .95), "#FFB45E"))]
BACK_LAMPS = [((x, BB_Y, Z + 2.80), t, "#FFB45E") for x, t in ((6.45, (7.00, 11.70, Z + 1.55)), (7.45, (7.95, 10.86, Z + 1.65)), (8.62, (8.52, 11.9, Z + 1.30)))]                                       # edge light from behind the players


def stage():
    g = G(430); g.span(x0_, x1_, y0_, y1_ - .001, Z, SZ - .026, "char", .003); lay(g, (x0_ - .034, x1_, y0_ - .034, y1_ - .002), SZ, "pale", "x", .14, .026); g.span(x0_ - .046, x1_, y0_ - .046, y0_ - .034, SZ - .048, SZ - .001, "brass", .001); g.span(x0_ + .03, x1_ - .03, y0_ - .031, y0_ - .017, SZ - .030, SZ - .0265, "strip_low", 0)
    n = 40
    for k in range(n): a = x0_ + .02 + k * (x1_ - x0_ - .04) / n; g.span(a + .006, a + (x1_ - x0_ - .04) / n - .006, y0_ - .012, y0_, Z + .02, SZ - .035, "walnut", .003)
    g.span(x0_ - .046, x0_ - .034, y0_ - .046, y1_ - .002, SZ - .048, SZ - .001, "brass", .001); g.span(x0_ - .032, x0_ + .018, y0_ - .030, y1_ - .004, SZ + .0002, SZ + .0014, "paper", 0); g.span(x0_ - .031, x0_ - .017, y0_ + .02, y1_ - .04, SZ - .030, SZ - .0265, "strip_low", 0); g.span(x0_ - .012, x0_, y0_ - .012, y1_ - .002, Z + .02, SZ - .035, "walnut", .002)      # the open side has a pale nosing and the same light at the floor
    b = F_["Backstage platform"]; g.span(b["x0"], b["x1"] - .001, b["y0"], b["y1"], Z, SZ - .02, "char", .002); g.span(b["x0"], b["x1"] - .001, b["y1"] - .001, b["y1"] + .012, Z + .18, SZ + .001, "boards", .002); lay(g, (b["x0"], b["x1"] - .001, y1_, b["y1"]), SZ, "boards", "x", .14, .02); s = F_["Backstage step"]; g.span(s["x0"], s["x1"] - .001, s["y0"], s["y1"], Z, Z + s["z1"], "boards", .004); g.span(s["x0"], s["x1"], s["y1"] - .03, s["y1"] + .002, Z + s["z1"] - .02, Z + s["z1"] + .001, "yellow", 0)
    # the round window of the street, repeated as an absorber: felt grooves round a stitched label
    cx, cz, y = 7.90, Z + 1.73, 12.90; M = T(cx, y, cz) @ R(90, "X"); g.lathe([(1e-4, .001), (.95, .001), (.95, .070), (.935, .085), (.90, .088)], "col_b", M, 128); q = .90
    while q > .36: g.lathe([(q, .088), (q - .012, .094), (q - .030, .094), (q - .042, .088)], "foam", M, 128); q -= .045
    g.lathe([(.345, .088), (.340, .098), (1e-4, .098)], "velvet", M, 96); g.lathe([(.352, .086), (.345, .100), (.338, .086)], "brass", M, 96); g.lathe([(.955, 0), (.985, 0), (.985, .080), (.970, .092), (.955, .080)], "mid", M, 128)
    g.logo("SIDE B", .115, "cream", M @ T(0, .10, .0985), .003); g.text("地下のステージ", .050, "cream", M @ T(0, -.075, .0985), .002, bold=.008, fit=.40); g.text("33 1/3", .038, "cream", M @ T(0, -.175, .0985), .002, bold=.012); g.cyl((cx, y - .10, cz), .018, .012, "ink", 24, axis="Y")
    # curtain tied back at the way to backstage
    g.tube([(4.98, 12.86, SZ + 2.12), (6.02, 12.86, SZ + 2.12)], .012, "brass", 10); hung(g, T(5.90, 12.84, SZ) @ T(0, 0, 2.10), [(.13, 0), (.125, -.5), (.075, -1.05), (.11, -1.6), (.125, -2.06)], "velvet", 8, .018, .34); g.lathe([(.082, -.015), (.090, 0), (.082, .015)], "brass", T(5.90, 12.84, SZ + 1.05) @ Matrix.Diagonal((1, .42, 1, 1)), 32)
    drum_kit(g, T(8.52, 11.58, SZ)); g.span(4.92, 4.975, 10.30, 11.70, SZ, SZ + .060, "walnut", .006); g.span(4.930, 4.965, 10.32, 11.68, SZ + .060, SZ + .0612, "paper", 0); g.span(7.68, 9.42, 11.00, 12.60, SZ + .0005, SZ + .007, "wool", .002)
    upright_bass(g, T(6.932, 11.86, SZ + .135) @ R(10, "Z") @ R(-7, "X")); amp(g, T(6.42, 12.63, SZ), .40, .30, .50, "kraft"); cable(g, soft([(6.50, 12.47, SZ + .30), (6.54, 12.36, SZ + .02), (6.70, 12.18, SZ + .006), (6.88, 12.02, SZ + .10), (6.92, 11.94, SZ + .40)], 5), .0035)
    q = F_["Stage piano"]; LEN = q["y1"] - q["y0"]                                                                          # 88 keys, across the stage: the player looks at the singer and the drummer
    with turned(g, q["x0"], q["y1"], -90, SZ):
        g.span(0, LEN, .004, .350, .600, .702, "black", .008); [g.span(a_, a_ + .038, .004, .175, .702, .742, "black", .006) for a_ in (0, LEN - .038)]; g.span(0, LEN, .172, .350, .700, .752, "black", .008); g.span(.038, LEN - .038, .0, .012, .690, .708, "black", .002); kw = (LEN - .080) / 52
        for i_ in range(52):
            a_ = .040 + i_ * kw; g.span(a_ + .0005, a_ + kw - .0005, .014, .170, .704, .7265, "porcelain", .0012)
            if "ABCDEFG"[i_ % 7] in "ACDFG" and i_ < 51: g.span(a_ + kw - .0058, a_ + kw + .0058, .070, .170, .7265, .7375, "ink", .0018)
        g.box((LEN / 2, .262, .7535), (.13, .060, .002), "vu", 0); [g.cyl((LEN / 2 + s_ * (.12 + k * .042), .262, .752), .0105, .014, "cream" if k else "terra_gloss", 24) for s_ in (-1, 1) for k in range(5)]; g.text("STAGE 88", .016, "cream", T(.16, .262, .7525), .0004, bold=.012)
        g.box((LEN / 2, .322, .845), (.52, .006, .200), "black", .002, R(-14, "X")); g.span(LEN / 2 - .26, LEN / 2 + .26, .272, .300, .752, .760, "black", .001); [g.box((LEN / 2 + dx, .3150 - .002 * k, .858), (.210, .0012, .180), "paper", 0, R(-14, "X")) for k, dx in enumerate((-.118, .110))]
        for k in range(10): g.box((LEN / 2 - .118 + (.228 if k > 4 else 0), .3141 - .002 * (k > 4) - .0355 * (k % 5 - 2) * .242, .8582 - .0355 * (k % 5 - 2) * .970), (.165, .0008, .0016), "ink", 0, R(-14, "X"))
        for a_ in (.20, LEN - .20): g.span(a_ - .020, a_ + .020, .165, .205, .030, .600, "iron", .004); g.span(a_ - .022, a_ + .022, .010, .345, .0, .030, "iron", .006); g.span(a_ - .025, a_ + .025, .060, .320, .585, .600, "iron", .003)
        g.span(.20, LEN - .20, .175, .195, .300, .330, "iron", .004); g.box((LEN / 2 + .06, .105, .018), (.075, .13, .030), "black", .005); g.box((LEN / 2 + .06, .040, .036), (.055, .115, .006), "steel", .002, R(-7, "X")); cable(g, soft([(LEN / 2 + .06, .17, .020), (LEN / 2 + .10, .24, .006), (LEN / 2 + .02, .30, .006), (LEN / 2, .345, .20), (LEN / 2, .352, .62)], 5), .003)
    b_ = F_["Piano bench"]; bx, by = (b_["x0"] + b_["x1"]) / 2, (b_["y0"] + b_["y1"]) / 2; bl, bh = b_["y1"] - b_["y0"], b_["z1"] - b_["z0"]; upholstery(g, T(bx, by, SZ + bh - .068) @ R(90, "Z"), bl, b_["x1"] - b_["x0"], .056, "velvet", crown=.010)
    for s_ in (-1, 1): y = by + s_ * (bl / 2 - .10); g.tube([(bx - .14, y, SZ + .012), (bx + .13, y, SZ + bh - .075)], .011, "iron", 12); g.tube([(bx + .14, y, SZ + .012), (bx - .13, y, SZ + bh - .075)], .011, "iron", 12); [g.tube([(bx + q_ * .14, y - .03, SZ + .010), (bx + q_ * .14, y + .03, SZ + .010)], .011, "rubber", 10) for q_ in (-1, 1)]
    g.tube([(bx, by - bl / 2 + .10, SZ + bh / 2 - .03), (bx, by + bl / 2 - .10, SZ + bh / 2 - .03)], .009, "iron", 10)
    mv = F_["Vocal microphone"]; mx, my = (mv["x0"] + mv["x1"]) / 2, (mv["y0"] + mv["y1"]) / 2; g.lathe([(1e-4, 0), (.125, 0), (.127, .003), (.125, .012), (.02, .022), (1e-4, .022)], "iron", T(mx, my, SZ), 48); g.tube([(mx, my, SZ), (mx, my, SZ + 1.42)], .009, "steel", 14); g.cyl((mx, my, SZ + .86), .014, .05, "iron", 18); g.box((mx, my + .012, SZ + 1.432), (.028, .060, .034), "black", .005, R(25, "X")); g.lathe([(.012, 0), (.016, .11), (.024, .125), (.027, .15), (.018, .175), (1e-4, .18)], "black", T(mx, my - .045, SZ + 1.440) @ R(-65, "X"), 28)
    lay_ = lambda pts, r=.0042: cable(g, soft([(x + .10, y, SZ + z) for x, y, z in pts], 6), r)                                    # every lead runs to the stage box in one bundle along the piano, clear of the way in from backstage
    lay_([(mx - .12, my + .02, .020), (mx - .28, my - .06, .005), (6.30, 10.42, .005), (6.09, 10.62, .005), (6.055, 11.60, .005), (6.055, 12.50, .005), (6.045, 12.74, .06), (6.03, 12.80, .34)])
    lay_([(5.985, 11.10, .62), (6.000, 11.10, .30), (6.010, 11.16, .012), (6.030, 11.60, .005), (6.030, 12.52, .005), (6.020, 12.75, .06), (6.01, 12.80, .38)]); lay_([(6.74, 10.18, .10), (6.68, 10.20, .012), (6.30, 10.27, .005), (6.12, 10.36, .005), (6.080, 10.80, .005), (6.080, 12.45, .005), (6.065, 12.74, .06), (6.05, 12.80, .42)]); lay_([(7.89, 10.24, .10), (7.84, 10.30, .012), (7.30, 10.345, .005), (6.34, 10.38, .005), (6.16, 10.52, .005), (6.105, 10.90, .005), (6.105, 12.45, .005), (6.085, 12.74, .06), (6.06, 12.80, .46)])
    g.box((6.74, 12.884, SZ + .11), (.26, .030, .075), "iron", .004); [g.cyl((6.655 + .057 * k, 12.868, SZ + .11), .019, .004, "cream", 24, axis="Y") for k in range(4)]; [g.box((x_, 12.852, SZ + .11), (.036, .036, .036), "black", .006) for x_ in (6.655, 6.712)]      # four mains sockets for the amplifier and the piano
    cable(g, soft([(6.50, 12.785, SZ + .16), (6.53, 12.80, SZ + .03), (6.62, 12.80, SZ + .006), (6.655, 12.81, SZ + .05), (6.655, 12.836, SZ + .11)], 6), .0036); cable(g, soft([(6.055, 11.52, SZ + .62), (6.085, 11.53, SZ + .30), (6.120, 11.56, SZ + .012), (6.180, 11.75, SZ + .005), (6.185, 12.45, SZ + .005), (6.20, 12.80, SZ + .006), (6.45, 12.862, SZ + .006), (6.66, 12.83, SZ + .007), (6.712, 12.82, SZ + .05), (6.712, 12.836, SZ + .11)], 6), .0036)
    g.box((6.170, 11.36, SZ + .024), (.085, .120, .042), "sage_gloss", .006); [g.box((6.17, y, SZ + .0065), (.115, .045, .003), "ink", 0) for y in (10.95, 11.85, 12.35)]; g.box((6.34, 10.42, SZ + .0065), (.045, .10, .003), "ink", 0)                       # direct box, tape over the bundle
    for n_ in ("Monitor left", "Monitor right"):                                                                           # wedges towards the players
        q = F_[n_]; a, b, y0, y1 = q["x0"], q["x1"], q["y0"], q["y1"]; g.prism([(y0, 0), (y1, 0), (y1, .10), (y0 + .06, .33), (y0, .33)], b - a, "black", T(a, 0, SZ) @ M_yz); th = math.degrees(math.atan2(.23, y1 - y0 - .06)); Mf = T((a + b) / 2, (y0 + .06 + y1) / 2, SZ + .215) @ R(180, "Z") @ R(90 - (90 - th), "X"); g.box(Mf @ Vector((0, 0, .003)), (b - a - .05, .27, .006), "grille", .002, Mf.to_3x3().to_4x4())
    b = F_["Stage box"]; g.span(b["x0"], b["x1"], 12.82, 12.899, Z + b["z0"], Z + b["z1"], "iron", .004); [g.cyl((b["x0"] + .025 + .05 * (k % 2), 12.815, Z + b["z0"] + .06 + .055 * (k // 2)), .016, .008, "steel", 16, axis="Y") for k in range(12)]; g.span(6.10, 6.16, 12.86, 12.90, Z + b["z1"], -P.SLAB - .06, "galv", .002)
    q = F_["Subwoofer"]; g.span(q["x0"], q["x1"], q["y0"], q["y1"], Z + .02, Z + .50, "black", .010); g.box(((q["x0"] + q["x1"]) / 2, q["y0"] - .001, Z + .26), (.48, .004, .42), "grille", .002)
    for n_, a_ in (("House loudspeaker, left", 9), ("House loudspeaker, right", -9)):
        q = F_[n_]; x, y = (q["x0"] + q["x1"]) / 2, (q["y0"] + q["y1"]) / 2; M = T(x, y, Z + (q["z0"] + q["z1"]) / 2) @ R(a_, "Z") @ R(15, "X"); Rm = M.to_3x3().to_4x4(); g.box(M.translation, (.40, .34, .56), "black", .012, Rm); g.box(M @ Vector((0, -.172, 0)), (.37, .006, .53), "grille", .004, Rm); g.box(M @ Vector((0, -.1755, -.235)), (.09, .002, .020), "cream", 0, Rm); g.tube([(x, y, Z + q["z1"] - .03), (x, y, -P.SLAB)], .014, "iron", 12); g.box((x, y, -P.SLAB - .006), (.14, .14, .012), "iron", .002)
    for lb, y, zb in ((F_["Lighting bar"], LB_Y, 2.94), (F_["Back light bar"], BB_Y, 2.975)): g.tube([(lb["x0"], y, Z + zb), (lb["x1"], y, Z + zb)], .024, "iron", 18); [g.tube([(x, y, Z + zb), (x, y, -P.SLAB)], .010, "iron", 10) for x in (lb["x0"] + .2, (lb["x0"] + lb["x1"]) / 2, lb["x1"] - .2)]
    for p, t, _c in STAGE_LAMPS + BACK_LAMPS:
        q = (Vector(t) - Vector(p)).to_track_quat("Z", "Y").to_matrix().to_4x4(); g.tube([(p[0], p[1], Z + 2.93), (p[0], p[1], p[2] + .10)], .010, "black", 8); [g.tube([(p[0], p[1], p[2] + .10), tuple(Vector(p) + (q @ Vector((s * .10, 0, 0))) * 1.0 + Vector((0, 0, .06))), tuple(Vector(p) + q @ Vector((s * .10, 0, 0)))], .006, "black", 8) for s in (-1, 1)]
        g.lathe([(1e-4, -.13), (.055, -.13), (.070, -.10), (.082, -.02), (.082, .10), (.076, .10), (.074, .02), (1e-4, .018)], "black", T(*p) @ q, 32); g.lathe([(1e-4, .024), (.070, .024)], "bulb", T(*p) @ q, 24); [g.box(T(*p) @ q @ Vector((sx * .088, sy * .088, .125)), (.14 if sx == 0 else .003, .14 if sy == 0 else .003, .06), "black", 0, q) for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    g.obj("SideB_Stage", C_VENUE)


def arrival():
    """Foot of the stair, sound lobby with coats, signs and safety on the level."""
    g = G(440); BACK_ = R(180, "Z") @ FACE_FRONT
    for k, y in enumerate((3.86, 3.36)): framed(g, T(.004, y, Z + 1.55) @ FACE_RIGHT, (4, 5)[k], .40)                                                     # concerts of the month, on the wall opposite the lobby door
    g.text("TONIGHT & NEXT", .050, "yellow", T(.004, 3.61, Z + 2.01) @ FACE_RIGHT, .002, bold=.014, fit=.62)
    g.box((.020, 3.61, Z + .74), (.030, .80, .40), "mid", .004); g.span(.004, .045, 3.21, 4.01, Z + .94, Z + .965, "walnut", .003); [g.box((.016, y, Z + .955), (.020, .05, .05), "brass", .002) for y in (3.31, 3.91)]; g.box((.0362, 3.61, Z + .84), (.0030, .38, .070), "cream", .001); g.text("DOOR & TICKETS", .034, "ink", T(.0379, 3.61, Z + .84) @ FACE_RIGHT, .0005, bold=.014, fit=.32)          # ticket shelf, folded down against the wall until the doors open
    f = F_["Coat hooks"]; g.span(f["x0"], f["x1"], 4.405, 4.438, Z + 1.66, Z + 1.76, "walnut", .004); g.span(f["x0"] + .02, f["x1"] - .02, 4.411, 4.432, Z + 1.7601, Z + 1.768, "strip", 0)
    for k in range(8): x = f["x0"] + .10 + k * .172; g.tube([(x, 4.405, Z + 1.72), (x, 4.345, Z + 1.715), (x, 4.335, Z + 1.745)], .006, "brass", 8); g.cyl((x, 4.40, Z + 1.72), .014, .006, "brass", 14, axis="Y")
    for k, m, l_ in ((0, "coat", .82), (3, "mustard", .66), (6, "brick", .74)): x = f["x0"] + .10 + k * .172; garment(g, T(x, 4.325, Z + 1.73), m, l_, .160)
    for x, y, a_, w in ((3.80, 12.885, 0, .44), (5.530, 3.45, 90, .44), (3.80, D - .012, 0, .40), (2.24, 4.30, 0, .44)):                                                                  # green exit signs on both ways out
        M = T(x, y, Z + 2.30) @ R(a_, "Z"); g.box(M.translation, (w, .024, .14), "exit", .004, M.to_3x3().to_4x4()); g.box((M @ T(0, .0185, 0)).translation, (w + .012, .014, .152), "black", .002, M.to_3x3().to_4x4()); [g.tube([tuple(M @ Vector((q_, .018, .07))), tuple((M @ Vector((q_, .018, 0))).to_2d()) + (-P.SLAB,)], .005, "black", 8) for q_ in (-.14, .14)] if y < 4.5 else None; g.text("非常口  EXIT", .060, "exit_text", M @ T(0, -.0128, 0) @ FACE_FRONT, .001, bold=.01, fit=w - .06)
    for x, y, a_ in ((.10, 4.34, 0), (4.42, 12.80, 0)):                                                                                                      # extinguishers
        g.lathe([(1e-4, 0), (.050, 0), (.055, .01), (.055, .30), (.030, .345), (.014, .355), (.014, .38), (1e-4, .38)], "tube_ext", T(x, y, Z + .12), 28); g.box((x, y, Z + .52), (.07, .03, .03), "black", .004); g.tube([(x + .015, y, Z + .51), (x + .07, y, Z + .44), (x + .065, y, Z + .24)], .008, "black", 8)
    for x, y in ((4.4, 3.0), (7.4, 4.0), (6.2, 7.4), (8.6, 7.4), (3.9, 10.4)): g.lathe([(1e-4, -.036), (.026, -.034), (.034, -.024), (.050, -.016), (.052, 0), (1e-4, 0)], "cream", T(x, y, -P.SLAB), 28)
    a, b, c, d = P.LANE_                                                                                                    # the way out stays free of standing guests: brass line and words in the floor
    g.span(b - .012, b, c, d, Z + .0002, Z + .0020, "brass", 0); g.span(a, b, d - .012, d, Z + .0002, Z + .0020, "brass", 0); g.text("KEEP THIS WAY CLEAR", .075, "brass", T(b - .10, (c + d) / 2 + .30, Z + .0004) @ R(90, "Z"), .0014, bold=.012); g.text("通路", .13, "brass", T(b - .09, c + .30, Z + .0004) @ R(90, "Z"), .0014, bold=.008)
    a, b, c, d = P.REFUGE                                                                                                    # waiting place beside the lift, with a call point that rings at the bar and the till
    for q in ((a, b, c, c + .04), (a, b, d - .04, d), (a, a + .04, c, d), (b - .04, b, c, d)): g.span(*q, Z + .0002, Z + .0020, "yellow", 0)
    x = (a + b) / 2; g.box((x + .02, 14.362, Z + 1.62), (.46, .012, .24), "exit", .003); g.text("避難待機場所", .054, "exit_text", T(x + .02, 14.3685, Z + 1.665) @ BACK_, .0008, bold=.008, fit=.40); g.text("REFUGE, PLEASE CALL", .030, "exit_text", T(x + .02, 14.3685, Z + 1.585) @ BACK_, .0008, bold=.014, fit=.36)
    g.box((x + .02, 14.372, Z + 1.02), (.110, .036, .150), "tube_ext", .008); g.lathe([(1e-4, .010), (.022, .009), (.026, .004), (.027, 0)], "paper", T(x + .02, 14.3905, Z + 1.000) @ BACK_, 32); g.text("CALL", .020, "exit_text", T(x + .02, 14.3903, Z + 1.062) @ BACK_, .0005, bold=.014); g.cyl((x + .062, 14.391, Z + 1.082), .004, .003, "led", 12, axis="Y")
    g.box((4.555, 12.865, Z + 1.45), (.23, .068, .24), "paper", .010); [g.box((4.555, 12.829, Z + 1.462), q, "exit", .001) for q in ((.105, .004, .035), (.035, .004, .105))]; g.text("FIRST AID  救急箱", .022, "ink", T(4.555, 12.8305, Z + 1.362) @ FACE_FRONT, .0005, bold=.012, fit=.19)
    g.obj("SideB_Arrival", C_VENUE)


CEILING_LAMPS = [(x, y, -P.SLAB) for x, y in ((4.28, 3.45), (5.02, 3.45), (.95, 3.65), (2.30, 3.65), (6.4, 3.4), (8.2, 3.4), (4.50, 5.25), (4.50, 7.65), (7.1, 5.4), (8.8, 5.4), (7.1, 7.8), (8.8, 7.8), (4.50, 9.6), (4.50, 11.4))]


def build():
    seating(); selector(); bar(); stage(); arrival(); g = G(450)
    for x, y, z in CEILING_LAMPS: g.lathe([(1e-4, 0), (.055, 0), (.055, -.11), (.050, -.115), (.046, -.11), (.046, -.05), (1e-4, -.048)], "brass" if y > 4.4 else "black", T(x, y, z), 28); g.lathe([(1e-4, -.052), (.045, -.052)], "bulb", T(x, y, z), 22)
    g.obj("SideB_Ceiling_Lamps", C_VENUE)
