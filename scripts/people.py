"""Figures for scale and life: capsule bodies fused into one skin, all in plain limewood like the carved people of an architect's model. Height, place and pose come from plan.PEOPLE; hands reach for what they hold."""
from shell import *

C_SHOPPERS, C_GUESTS = col("People_Shop_And_Loft", C_PEOPLE), col("People_SIDE_B", C_PEOPLE)
SKIN, HAIR = ("fig_1", "fig_2", "fig_3", "fig_4"), ("ink", "bark", "char", "galv_soft")
TOPS, LEGS = ("indigo", "cream", "brick", "wool", "mustard", "ink", "coat", "plum", "sage_gloss_soft"), ("ink", "coat", "kraft", "indigo", "char")
for n_, h_ in (("fig_1", "#E3BC98"), ("fig_2", "#C99670"), ("fig_3", "#8E5F42"), ("fig_4", "#5F4030")): plain(n_, h_, .7)
plain("figure", "#74695A", .86); plain("galv_soft", "#9C9890", .8); plain("sage_gloss_soft", "#6F8568", .8)


def capsule_pts(a, b, ra, rb, n=14, m=5):
    """Closed mesh of a capsule with two radii."""
    a, b = Vector(a), Vector(b); d = b - a; L_ = d.length; ax = d / L_ if L_ > 1e-6 else Vector((0, 0, 1)); u = ax.orthogonal().normalized(); w = ax.cross(u); rows = [(a, -math.cos(q) * ra, math.sin(q) * ra) for q in (math.pi / 2 * i / m for i in range(m + 1))] + [(b, math.sin(q) * rb, math.cos(q) * rb) for q in (math.pi / 2 * i / m for i in range(m + 1))]
    vs = [c + ax * h + (u * math.cos(TAU * k / n) + w * math.sin(TAU * k / n)) * max(r, 1e-5) for c, h, r in rows for k in range(n)]
    return vs, [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(rows) - 1) for k in range(n)]


def reach(S, W_, s, l1=.170, l2=.150):
    """Two-bone arm from the shoulder S to a palm at W_ (body heights): elbow down, outwards and a little back."""
    S, W_ = Vector(S), Vector(W_); d = W_ - S; u = d.normalized(); L_ = min(d.length - .032, (l1 + l2) * .985); a = (l1 * l1 - l2 * l2 + L_ * L_) / (2 * L_); r = math.sqrt(max(0, l1 * l1 - a * a)); p = Vector((-.25, s * .75, -1)); p = (p - u * p.dot(u)).normalized(); return tuple(S + u * a + p * r), tuple(S + u * L_)


def body(h, pose, arms, dress, seat=.45, hands={}):
    """Capsules (a, b, ra, rb, part) in metres, facing +X, feet on z 0."""
    C = []; add = lambda a, b, ra, rb, p: C.append((tuple(v * h for v in a), tuple(v * h for v in b), ra * h, rb * h, p)); s0 = seat / h
    sit = pose in ("sit", "stool", "wheelchair"); zh = s0 + .055 if sit else .515; dz = zh - .515; lean = .02 if sit else 0
    P_ = lambda x, y, z: (x + (lean * (z - .515) * 3), y, z + dz)
    # trousers, then a straight shirt that hangs over them, chest wider than deep, sloping shoulders
    add(P_(-.002, -.040, .515), P_(-.002, .040, .515), .058, .058, "leg"); add(P_(0, -.040, .60), P_(0, .040, .60), .057, .057, "leg")
    prof = ((.526, .046, .066), (.580, .045, .065), (.635, .044, .064), (.690, .050, .066), (.745, .058, .063)); at_ = lambda z, i: next(a[i] + (b[i] - a[i]) * (z - a[0]) / (b[0] - a[0]) for a, b in zip(prof, prof[1:]) if z <= b[0] + 1e-6)
    for z_, w_, r_ in ((z, at_(z, 1), at_(z, 2)) for z in (.526 + .0146 * i for i in range(16))): add(P_(-.002, -w_, z_), P_(-.002, w_, z_), r_, r_, "top")
    add(P_(-.004, -.078, .785), P_(-.004, .078, .785), .036, .036, "top"); add(P_(-.004, 0, .790), P_(-.002, 0, .826), .058, .037, "top")
    add(P_(.000, 0, .80), P_(.006, 0, .880), .029, .028, "skin"); add(P_(.012, 0, .902), P_(.006, 0, .945), .040, .049, "skin"); add(P_(.030, 0, .885), P_(.034, 0, .888), .022, .022, "skin"); add(P_(.054, 0, .922), P_(.061, 0, .912), .006, .008, "skin"); [add(P_(.004, q * .049, .920), P_(.002, q * .051, .930), .009, .010, "skin") for q in (-1, 1)]
    add(P_(-.013, 0, .930), P_(-.004, 0, .955), .0525, .0530, "hair"); add(P_(-.004, 0, .962), P_(.018, 0, .968), .046, .034, "hair")
    if dress % 3 == 1: add(P_(-.026, 0, .850), P_(-.016, 0, .94), .044, .052, "hair"); [add(P_(-.012, q * .034, .862), P_(-.010, q * .036, .94), .026, .030, "hair") for q in (-1, 1)]
    if dress % 3 == 2: add(P_(-.060, 0, .965), P_(-.066, 0, .975), .026, .026, "hair")
    if dress % 4 == 3: add(P_(-.004, 0, .968), P_(-.004, 0, .980), .058, .052, "hat"); add(P_(-.004, 0, .955), P_(-.004, 0, .960), .058, .058, "hat")
    for s in (-1, 1):
        if not sit: k, a_ = (.008, s * .050, .285), (-.006, s * .054, .050); add((0, s * .044, .50), k, .054, .040, "leg"); add(k, a_, .040, .034, "leg"); add((-.014, s * .055, .020), (.078, s * .064, .016), .023, .019, "shoe"); add((-.010, s * .054, .045), (-.006, s * .054, .025), .022, .022, "shoe")
        else:
            zk = zh - .005 if pose != "stool" else zh - .035; k = (.235, s * .058, zk); foot = {"stool": max(.025, zh - (.346 if seat > .7 else .30)), "wheelchair": .088}.get(pose, .025); a_ = (.215, s * .056, foot + .030); add((.0, s * .044, zh), k, .055, .041, "leg"); add(k, a_, .041, .034, "leg"); add((.200, s * .056, foot - .004), (.290, s * .062, foot - .009), .023, .019, "shoe")
        sh = P_(-.004, s * .098, .782); e, w = arms(s); e, w = reach(sh, tuple(v / h for v in hands[s]), s) if s in hands else (P_(e[0], e[1] * .90, e[2]), P_(*w)); long = dress % 5 != 0; add(sh, e, .034, .028, "top"); m_ = tuple(Vector(e) + (Vector(w) - Vector(e)) * (1 if long else .12)); add(e, m_, .028, .023 if long else .027, "top"); d_ = (Vector(w) - Vector(e)).normalized(); add(e if not long else tuple(Vector(w) - d_ * .01), w, .020 if not long else .015, .015, "skin"); add(w, tuple(Vector(w) + d_ * .042), .016, .017, "skin"); add(tuple(Vector(w) + d_ * .015), tuple(Vector(w) + d_ * .040 + Vector((.012, -s * .012, .010))), .008, .007, "skin")
    if dress % 5 == 3 and not sit: add((0, 0, .53), (0, 0, .34), .078, .108, "leg")
    if pose == "wheelchair": C = [((a[0] - .085, *a[1:]), (b[0] - .085, *b[1:]), *q) for a, b, *q in C]                          # back against the backrest
    return C


ARMS = {"rest": lambda s: ((-.012, s * .145, .645), (.030, s * .140, .505)), "browse": lambda s: ((.020, s * .150, .660), (.150, s * .075, .610)), "hold": lambda s: ((.015, s * .150, .650), (.130, s * .035, .660)), "drink": lambda s: ((.030, s * .150, .660), (.140, s * .100, .735)) if s < 0 else ((-.012, s * .145, .645), (.030, s * .140, .505)),
        "counter": lambda s: ((.030, s * .155, .660), (.170, s * .110, .590)), "lap": lambda s: ((.020, s * .140, .650), (.150, s * .060, .590)), "phones": lambda s: ((.060, s * .175, .760), (.020, s * .085, .905)) if s > 0 else ((.030, s * .155, .660), (.170, s * .110, .620)), "bass": lambda s: ((.060, s * .185, .770), (.165, s * .060, .860)) if s > 0 else ((.075, s * .165, .680), (.185, s * .030, .590)),
        "keys": lambda s: ((.025, s * .150, .650), (.185, s * .100, .600)), "drums": lambda s: ((.045, s * .160, .660), (.190, s * .110, .640)), "mic": lambda s: ((.050, s * .150, .690), (.140, s * .020, .800)) if s < 0 else ((-.012, s * .145, .645), (.050, s * .130, .515))}
ROLE = ["rest", "browse", "hold", "browse", "counter", "counter", "phones", "lap", "counter", "lap", "lap", "phones", "browse", "counter", "counter", "drink", "drink", "lap", "lap", "drink", "lap", "drink", "rest", "mic", "bass", "drums", "keys", "counter", "lap", "rest"]
SEAT = {"sit": .46, "stool": .66, "wheelchair": .50}
Z_ = P.FLOOR["B"]; SZ_ = Z_ + P.STAGE[4]
HANDS = {1: {1: (4.79, 4.72, 1.005), -1: (4.76, 4.46, 1.005)}, 3: {1: (7.14, 6.23, 1.005), -1: (7.11, 5.97, 1.005)}, 4: {1: (7.62, 10.27, .975), -1: (7.97, 10.26, .975)}, 5: {1: (6.90, 10.86, .975), -1: (6.52, 10.84, .975)}, 6: {-1: (7.62, .50, .945)}, 8: {1: (7.44, 15.45, .945), -1: (7.76, 15.45, .945)},
         11: {-1: (6.30, 5.80, P.FLOOR["L"] + .765)}, 12: {1: (.34, 2.16, P.FLOOR["L"] + 1.06), -1: (.36, 2.42, P.FLOOR["L"] + 1.40)}, 13: {1: (1.95, 9.22, Z_ + .925), -1: (1.95, 8.90, Z_ + .925)}, 14: {1: (1.99, 11.12, Z_ + .915), -1: (1.99, 10.88, Z_ + .915)}, 15: {-1: (2.645, 9.835, Z_ + 1.11), 1: (2.70, 9.60, Z_ + 1.08)}, 16: {-1: (3.83, 5.10, Z_ + .745), 1: (3.82, 5.40, Z_ + .745)},
         23: {-1: (7.935, 10.575, SZ_ + 1.16)}, 24: {1: (6.905, 12.045, SZ_ + 1.52), -1: (6.815, 11.80, SZ_ + 1.13)}, 25: {1: (8.77, 12.17, SZ_ + .76), -1: (8.31, 12.06, SZ_ + .90)}, 26: {1: (5.80, 11.20, SZ_ + .765), -1: (5.80, 10.74, SZ_ + .765)}, 27: {1: (7.24, 1.62, Z_ + 1.29), -1: (7.55, 1.62, Z_ + 1.29)}}      # palms, in the building's coordinates


def figure(k, lv, x, y, hd, h, pose, role):
    rnd = random.Random(100 + k); seat = SEAT.get(pose, 0)
    if pose == "stool": seat = .64 if lv == "G" else .76
    if role == "keys": seat = .48
    base = P.FLOOR[lv] + (P.STAGE[4] if lv == "B" and P.STAGE[0] < x < P.STAGE[1] and P.STAGE[2] < y < P.STAGE[3] else .20 if lv == "B" and y < 2.25 and 6 < x < 8.8 else 0); M_ = T(x, y, base) @ R(hd, "Z"); inv = M_.inverted(); C = body(h, pose, ARMS[role], rnd.randrange(30), seat, {s: tuple(inv @ Vector(q)) for s, q in HANDS.get(k, {}).items()})
    g = G(700 + k); vs, fs = [], []
    for a, b, ra, rb, _q in C: v, f = capsule_pts(a, b, ra, rb, 18, 6); fs += [[i + len(vs) for i in q] for q in f]; vs += v
    me = bpy.data.meshes.new("t"); me.from_pydata(vs, [], fs); ob = bpy.data.objects.new("t", me); scene.collection.objects.link(ob); m = ob.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = .0065; q = ob.modifiers.new("s", "SMOOTH"); q.factor, q.iterations = .5, 5; q = ob.modifiers.new("d", "DECIMATE"); q.ratio = .16
    ev = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); g.add([tuple(v.co) for v in ev.vertices], [list(f.vertices) for f in ev.polygons], "figure", None, None, True); bpy.data.meshes.remove(ev)
    zh = seat + .055 * h - .515 * h if pose in ("sit", "stool", "wheelchair") else 0
    if role == "phones": headphones(g, T(.004 * h, 0, .930 * h + zh + .030) @ R(90, "Z") @ Matrix.Scale(1.14, 4))
    if role == "hold": w = Vector((.150 * h, 0, .665 * h)); Ms = T(*(w + Vector((.052, 0, .10)))) @ R(-8, "Y"); g.box(Ms.translation, (.005, .315, .315), "paper", .001, R(-8, "Y")); g.quad_uv(.3148, .3148, cover_uv(24, .003), "print", Ms @ T(.0027, 0, 0) @ FACE_RIGHT); g.quad_uv(.3148, .3148, sheet_uv("backs", 24, .003), "print_c", Ms @ R(180, "Z") @ T(.0027, 0, 0) @ FACE_RIGHT)      # a real title in the hand
    if role == "drink" and k not in HANDS: w = Vector((.172 * h, -.090 * h, .765 * h + zh)); g.lathe([(1e-4, -.045), (.030, -.045), (.036, .045), (1e-4, .045)], "figure", T(*w), 28)
    if role == "drums":
        for a, b in (((8.738, 12.158, SZ_ + .800), (8.80, 11.98, SZ_ + .606)), ((8.354, 12.066, SZ_ + .962), (8.18, 11.76, SZ_ + .975))): b = Vector(b); a = Vector(a); a = b + (a - b).normalized() * .40; a, b = inv @ a, inv @ b; g.tube([a, b], .0065, "pale", 12); g.lathe([(1e-4, -.012), (.005, -.008), (.005, .006), (1e-4, .012)], "pale", T(*b) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4(), 12)
    if pose == "wheelchair":
        for s in (-1, 1): g.tube([(-.02 + .30 * math.cos(q), s * .29, .30 + .30 * math.sin(q)) for q in (TAU * i / 40 for i in range(40))], .014, "rubber", 8, closed=True); g.tube([(-.02 + .27 * math.cos(q), s * .315, .30 + .27 * math.sin(q)) for q in (TAU * i / 40 for i in range(40))], .008, "steel", 8, closed=True); g.cyl((-.02, s * .29 - .02, .30), .03, .04, "steel", 14, axis="Y"); [g.tube([(-.02, s * .29, .30), (-.02 + .29 * math.cos(q), s * .29, .30 + .29 * math.sin(q))], .003, "steel", 4) for q in (TAU * i / 12 for i in range(12))]; g.tube([(-.22, s * .24, .95), (-.20, s * .24, .52), (.24, s * .24, .52), (.29, s * .22, .12), (.33, s * .20, .085)], .013, "terra_gloss", 10); g.tube([(-.20, s * .24, .72), (.16, s * .24, .72), (.18, s * .24, .52)], .012, "terra_gloss", 10); g.lathe([(.05, -.014), (.075, -.014), (.075, .014), (.05, .014)], "rubber", T(.20, s * .265, .075) @ R(90, "X"), 24); g.lathe([(1e-4, -.010), (.051, -.010), (.051, .010), (1e-4, .010)], "steel", T(.20, s * .265, .075) @ R(90, "X"), 24); [g.box((.215, s * .265 + e * .021, .125), (.026, .006, .125), "iron", .001) for e in (-1, 1)]; g.box((.225, s * .265, .188), (.034, .050, .010), "iron", .002); g.cyl((.225, s * .262, .188), .011, .30, "iron", 14); g.box((.350, s * .095, .085), (.17, .15, .012), "iron", .003)
        g.box((.02, 0, .49), (.44, .44, .035), "black", .012); g.box((-.225, 0, .74), (.03, .44, .42), "black", .012, R(-4, "Y"))
    g.obj(f"Figure_{k + 1:02d}_{role}", C_SHOPPERS if lv in "GL" else C_GUESTS, M_)


def build():
    for k, (q, role) in enumerate(zip(P.PEOPLE, ROLE)): figure(k, *q, role)
