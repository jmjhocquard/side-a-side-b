"""Dimensioned plans, sections and route diagrams drawn from plan.py, before anything is modelled.

    python scripts/draw_plan.py [docs/v3/drawings]
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from plan import *
OUT = sys.argv[1] if len(sys.argv) > 1 else "docs/v3/drawings"; os.makedirs(OUT, exist_ok=True)
K = 100; INK, CUT, PAPER, SAGE, WOOD, GREY = "#22302F", "#B4472B", "#FBF7EE", "#CFDACB", "#EAD9BC", "#8A928E"; PUB, STAFF, OUTW = "#E0A21B", "#2F6E8E", "#4F8A4C"
esc = lambda t: t.replace("&", "&amp;").replace("<", "&lt;")


class Sheet:
    def __init__(s, title, note, u0, u1, v0, v1, flip=False):      # u right; v up when flip (sections), v down the sheet otherwise (plans: street at the bottom)
        s.t, s.n, s.u0, s.u1, s.v0, s.v1 = title, note, u0, u1, v0, v1; s.o = []; s.w, s.h = (u1 - u0) * K + 260, (v1 - v0) * K + 330
    def X(s, u): return 130 + (u - s.u0) * K
    def Y(s, v): return 190 + (s.v1 - v) * K
    def rect(s, a, b, c_, d, fill="none", st=INK, sw=1.5, extra=""): s.o.append(f'<rect x="{s.X(a):.1f}" y="{s.Y(d):.1f}" width="{(b - a) * K:.1f}" height="{(d - c_) * K:.1f}" fill="{fill}" stroke="{st}" stroke-width="{sw}" {extra}/>')
    def circ(s, u, v, r, fill="none", st=INK, sw=1.5): s.o.append(f'<circle cx="{s.X(u):.1f}" cy="{s.Y(v):.1f}" r="{r * K:.1f}" fill="{fill}" stroke="{st}" stroke-width="{sw}"/>')
    def line(s, P, st=INK, sw=1.5, dash="", fill="none", extra=""): s.o.append(f'<polyline points="{" ".join(f"{s.X(u):.1f},{s.Y(v):.1f}" for u, v in P)}" fill="{fill}" stroke="{st}" stroke-width="{sw}" stroke-dasharray="{dash}" stroke-linejoin="round" stroke-linecap="round" {extra}/>')
    def text(s, u, v, t, size=15, fill=INK, anchor="middle", w=400, rot=0, halo=True):
        h = f'paint-order="stroke" stroke="{PAPER}" stroke-width="4" stroke-linejoin="round"' if halo else ""; tr = f'transform="rotate({rot} {s.X(u):.1f} {s.Y(v):.1f})"' if rot else ""
        for k, q in enumerate(t.split("\n")): s.o.append(f'<text x="{s.X(u):.1f}" y="{s.Y(v) + size * .35 + k * size * 1.18:.1f}" font-size="{size}" text-anchor="{anchor}" font-weight="{w}" fill="{fill}" {h} {tr}>{esc(q)}</text>')
    def dim(s, a, b, at, axis="u", t=None, col=INK, size=14):
        q = f"{b - a:.2f}" if t is None else t; e = .05
        if axis == "u": s.line([(a, at), (b, at)], col, 1.2); [s.line([(p - e, at - e), (p + e, at + e)], col, 1.8) for p in (a, b)]; s.text((a + b) / 2, at + .11, q, size, col)
        else: s.line([(at, a), (at, b)], col, 1.2); [s.line([(at - e, p - e), (at + e, p + e)], col, 1.8) for p in (a, b)]; s.text(at - .11, (a + b) / 2, q, size, col, rot=-90)
    def save(s, name):
        L_ = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s.w:.0f} {s.h:.0f}" font-family="Zen Kaku Gothic New, Segoe UI, Arial, sans-serif"><rect width="100%" height="100%" fill="{PAPER}"/>', f'<text x="130" y="72" font-size="{min(40, (s.w - 200) / (len(s.t) * .56)):.0f}" font-weight="700" fill="{INK}">{esc(s.t)}</text>', f'<text x="130" y="108" font-size="19" fill="{INK}">{esc(s.n)}</text>',
              f'<text x="130" y="{s.h - 46:.0f}" font-size="15" fill="{GREY}">SIDE A / SIDE B, version 3. Drawn from scripts/plan.py, the same data the model is built from. Metres. A design for a model: plausible, not checked by an authority.</text>', f'<g transform="translate({s.w - 640:.0f} {s.h - 104:.0f})">' + "".join(f'<rect x="{k * K}" width="{K}" height="9" fill="{INK if k % 2 == 0 else PAPER}" stroke="{INK}"/><text x="{k * K}" y="28" font-size="14" text-anchor="middle" fill="{INK}">{k}</text>' for k in range(5)) + '<text x="418" y="28" font-size="14">metres</text></g>']
        open(os.path.join(OUT, name + ".svg"), "w", encoding="utf8", newline="\n").write("\n".join(L_ + s.o + ["</svg>"])); print("DRAWN", name, round(s.w), round(s.h))


def person(s, x, y, a, h, pose):
    k = h / 1.75
    if pose == "wheelchair": s.o.append(f'<g transform="translate({s.X(x):.1f} {s.Y(y):.1f}) rotate({-a})"><rect x="-55" y="-35" width="115" height="70" rx="12" fill="#fff" stroke="{INK}" stroke-width="1.6" fill-opacity=".85"/></g>')
    s.o.append(f'<g transform="translate({s.X(x):.1f} {s.Y(y):.1f}) rotate({-a + 90}) scale({k:.2f})"><ellipse rx="24" ry="14" fill="#fff" stroke="{INK}" stroke-width="1.8"/><circle r="9.5" cy="-2" fill="{INK}"/>' + (f'<path d="M-13 -8 v-30 M13 -8 v-30" stroke="{INK}" stroke-width="5" stroke-linecap="round" fill="none" opacity=".55"/>' if pose in ("sit", "stool", "wheelchair") else "") + "</g>")


LABEL = {("G", "Record shop"): (3.85, 7.95), ("G", "Checkout"): (7.4, 11.75), ("G", "Entrance hall"): (.75, 1.9), ("G", "Singles"): (1.1, 10.4), ("G", "Corridor"): (3.8, 14.35), ("G", "Stock room"): (6.3, 14.75), ("G", "Staff lobby"): (2.2, 13.85),
         ("B", "Listening bar and venue"): (6.9, 7.35), ("B", "Standing room"): (7.6, 4.55), ("B", "Selector"): (9.2, .95), ("B", "Bar"): (1.27, 10.2), ("B", "Sound lobby"): (4.4, 2.95), ("B", "Arrival"): (1.5, 4.02), ("B", "Washroom"): (.9, .75), ("B", "WC 1"): (1.9, 1.32), ("B", "WC 2"): (1.9, 2.36), ("B", "Accessible WC"): (4.3, 2.15),
         ("B", "Court"): (3.85, 17.75), ("B", "Backstage"): (5.4, 14.6), ("B", "Green room"): (8.9, 14.55), ("B", "Corridor"): (3.85, 13.95), ("B", "Drinks store"): (1.6, 13.45), ("L", "Library"): (1.2, 1.4), ("L", "Listening room"): (4.6, 4.75), ("L", "Open to the shop"): (6.35, 7.2), ("G", "Staff WC"): (1.05, 13.4)}
SHORT = {"Toilet extract, across": "", "Toilet extract, WC 2": "", "Edge strip beside the pianist": "", "Bar counter, service end": "", "Piano bench": "", "Bin and beer keg, clear top": "bin, keg", "Absorbers on the party wall": "",  "Banquette table 1": "table", "Banquette table 2": "table", "Banquette table 3": "table", "Subwoofer": "", "Green room sofa": "sofa", "Tatami platform": "", "Step chest 1, 1 high": "", "Step chest 2, 2 high": "", "Step chest 3, 2 high": "", "Till": "till", "Counter return": "", "Low listening place, deck": "", "Low listening place": "low place", "Hand basin": "hand basin", "Two-bowl sink": "sink", "Ice well and bottle rail": "ice, bottles", "Dirty glasses and two bins": "waste", "Glass washer": "washer", "Low bar ledge": "low ledge", "Selector riser": "", "Lighting bar": "", "Absorbers above the banquette": "", "Absorbers behind the drums": "", "Extract duct": "", "Supply duct": "", "Fresh and used air to the court": "",
         "Face-out rack on the stair screen": "", "Curtain, window side": "curtain", "Curtain, glass side": "curtain", "Turntable shelf on the wall": "", "Back bar with refrigerators": "Back bar with refrigerators", "Vocal microphone": "voice", "Bass amplifier": "amp", "Stage box": "", "Checkout counter": "", "Records bought in, on the counter": "records\nbought in", "Face-out stand towards the door": "", "Crates for empties": "empties", "Heat recovery unit": "heat recovery\n(ceiling)", "Booth monitor, left": "", "Booth monitor, right": "", "Bar counter": "", "Reserved records shelf": "", "Singles wall shelves": "", "Bottle and record shelves": "", "Listening bar, decks": "", "Backstage step": "", "Backstage platform": "platform +0.36", "Stage": ""}


def plan(lv, title, note, name, y0, y1, routes=None, dims=()):
    s = Sheet(title, note, -.9 if lv != "G" else -.9, W + .9, y0, y1); m = {"B": .9, "G": 1.1, "L": 1.2}[lv]
    if lv == "G": s.rect(-.6, W + .3, PAVE, -TF, "#E9E6DE", GREY, 1); s.rect(-.6, W + .3, D + TF, LANE, "#E9E6DE", GREY, 1); s.rect(XS, W, D + TF, COURT[3], PAPER, INK, 1.5); s.rect(*BRIDGE, D + TF, COURT[3], "#E9E6DE", INK, 1.5); s.text(6.2, -1.45, "STREET", 17, GREY, w=700); s.text(4.8, 19.4, "REAR LANE", 17, GREY, w=700); s.text(8.35, 17.45, "sunken court below,\nopen to the sky", 14, GREY)
    if lv == "L": s.rect(-TW, W, 8.7, y1 - .2, "#F1EEE6", GREY, 1); s.text(4.8, 10.6, "flat roof over the rear part, 3.45 above the shop floor", 15, GREY)
    if lv == "B": s.rect(*COURT, "#EEF1EA", INK, 1.5)
    for l_, n, a, b, p, q in ROOMS:
        if l_ == lv and n == "Open to the shop": s.rect(a, b, p, q, "none", GREY, 1, 'stroke-dasharray="8 7"'); s.line([(a, p), (b, q)], GREY, .8, "8 7"); s.line([(a, q), (b, p)], GREY, .8, "8 7")
    # stairs
    for F_ in FLIGHTS:
        zz = (F_.z0, F_.z1); court = F_.name.startswith("Court")
        show = {"B": zz[0] < -.1, "G": zz[1] <= 0.01 and not court and "upper" in F_.name or F_.name == "Loft, lower flight" or F_.name == "Court, upper flight", "L": F_.name.startswith("Loft")}[lv]
        if not show: continue
        T_ = F_.treads(); s.rect(min(q[0] for q in T_), max(q[1] for q in T_), min(q[2] for q in T_), max(q[3] for q in T_), "#F4EDDD", INK, 1.2)
        for q in T_: s.line([(q[0], q[2]), (q[0], q[3])] if F_.axis == "x" else [(q[0], q[2]), (q[1], q[2])], INK, 1)
        cx, cy = (F_.x0 + F_.x1) / 2, (F_.y0 + F_.y1) / 2; up = F_.z0 >= FLOOR[lv] - .01 or lv == "B"; a, b = ((F_.x0, cy), (F_.x1, cy)) if F_.axis == "x" else ((cx, F_.y0), (cx, F_.y1))
        if not up: a, b = b, a
        d = ((b[0] - a[0]) * .08, (b[1] - a[1]) * .08); p, q = (a[0] + d[0], a[1] + d[1]), (b[0] - d[0], b[1] - d[1]); s.line([p, q], INK, 2); L_ = math.hypot(*d); ux, uy = d[0] / L_ * .16, d[1] / L_ * .16
        s.line([(q[0] - ux - uy * .6, q[1] - uy + ux * .6), q, (q[0] - ux + uy * .6, q[1] - uy - ux * .6)], INK, 2); s.text((a[0] + b[0]) / 2 + (.0 if F_.axis == "x" else -.30 if up and lv == "G" else .32), (a[1] + b[1]) / 2 + (.2 if F_.axis == "x" else 0), ("up" if up else "down") + f" {F_.n} x {F_.riser * 1000:.0f}", 13)
    for n, a, b, p, q, z in LANDINGS:
        if (lv == "B" and z < 0) or (lv == "G" and n == "SIDE B half landing") or (lv == "L" and z > 0): s.rect(a, b, p, q, "#F4EDDD", INK, 1.2); s.text((a + b) / 2, (p + q) / 2, f"landing {z:+.2f}", 13)
    # furniture
    fill = {"stock": WOOD, "seat": "#E3B9A6", "chair": "#E3B9A6", "table": "#F3E7CF", "stage": "#E7D6B8", "gear": "#D7D5CF", "guard": INK, "hung": "none"}
    for q in sorted((q for q in FURN if q["lv"] == lv), key=lambda q: (q["kind"] != "stage", q["z1"])):
        fc = fill.get(q["kind"], SAGE); hung = q["z0"] > 1.2
        if q["round"]: s.circ((q["x0"] + q["x1"]) / 2, (q["y0"] + q["y1"]) / 2, (q["x1"] - q["x0"]) / 2, fc, INK, 1.4)
        else: s.rect(q["x0"], q["x1"], q["y0"], q["y1"], "none" if hung else fc, INK, 1.3, 'stroke-dasharray="6 5"' if hung else "")
    if lv == "G":
        for a, b in IS: s.line([((a + b) / 2, IY[0]), ((a + b) / 2, IY[1])], INK, 1.4); [s.line([(a, IY[0] + k * BAY), (b, IY[0] + k * BAY)], INK, .9) for k in range(1, 12)]
        s.rect(0, 1.6, 14.45, 15.95, "none", INK, 1)
    if lv in "BG": a, b, p, q = CAR; s.rect(a, b, p, q, "#fff", INK, 1.4); s.line([(a, p), (b, q)], INK, .8); s.line([(a, q), (b, p)], INK, .8); s.text((a + b) / 2, (p + q) / 2 - .05, "LIFT", 14, w=700)
    if lv == "B": s.circ(4.18, 1.55, .75, "none", STAFF, 1.4); s.text(4.18, 1.10, "turning 1.50", 12, STAFF)
    # walls
    for w in WALLS:
        if w["lv"] != lv: continue
        X = w["x1"] - w["x0"] > w["y1"] - w["y0"]; A, Z = ("x0", "x1") if X else ("y0", "y1"); t = w[A]; col = {"partition": "#5B6664", "glazed": "#6FA0AE"}.get(w["mat"], INK)
        def put(p, q, f_=col):
            if q - p > .004: s.rect(*((p, q, w["y0"], w["y1"]) if X else (w["x0"], w["x1"], p, q)), f_, col, 1)
        for o in sorted(w["op"]): put(t, o[0]); (put(o[0], o[1], "#DCEBF0") if o[2] > .4 else None); t = o[1]
        put(t, w[Z])
    s.line([(W, y0 + .1), (W, y1 - .1)], CUT, 3, "26 8 6 8"); s.text(W + .17, y1 - 1.6, "section plane of the model", 14, CUT, rot=90)
    if lv == "B":
        for y in YF[1:4]: s.line([(XR, y - .15), (W, y - .15)], GREY, 1, "10 6"); s.line([(XR, y + .15), (W, y + .15)], GREY, 1, "10 6")
    if lv == "G": s.rect(*SKY, "none", STAFF, 1.4, 'stroke-dasharray="10 6"'); s.text(6.1, 9.98, "skylight above", 12, STAFF); s.line([(XR, LOFT_Y), (W, LOFT_Y)], GREY, 1.4, "10 6"); s.text(9.0, LOFT_Y - .12, "loft edge above", 12, GREY); s.line([(-TW, PENT[0]), (W, PENT[0])], GREY, 1.4, "10 6"); s.text(8.9, PENT[0] - .14, "pent roof above", 12, GREY); s.line([(3.05, .08), (3.05, 4.29)], CUT, 2, "3 6"); s.text(3.17, 1.1, "roller grille, closes the shop", 12, CUT, rot=-90)
    if lv == "B":
        for q_, t_, rot in ((LANE_, "kept clear for the way out", -90), (REFUGE, "refuge,\ncall point", 0)): s.rect(*q_, OUTW, OUTW, 1.4, 'fill-opacity=".13" stroke-dasharray="8 5"'); s.text(q_[1] - .12 if rot else (q_[0] + q_[1]) / 2, (q_[2] + q_[3]) / 2, t_, 12, OUTW, rot=rot)
    pads = [(q, k) for v_ in POWERED.values() for k, q in enumerate(v_) if q[0] == lv]                       # push pads of the two doors with a drive
    for (_l, a, b, side), k in pads:
        s.rect(*((a - .07, a + .07, b - .035, b + .035) if side == "front" else (a - .035, a + .035, b - .07, b + .07)), STAFF, STAFF, 1)
        if side == "front": s.text(a + (.10 if lv == "B" else -.10), b - .16, "push pad, door drive", 11, STAFF, "start" if lv == "B" else "end")
    # doors
    for d in DOORS:
        if d["lv"] != lv: continue
        col = PUB if d["use"] == "public" else STAFF
        if d["kind"] == "swing":
            hx, hy = d["hinge"]; P = [(hx, hy)] + [(hx + d["w"] * math.cos(math.radians(d["closed"] + (d["open"] - d["closed"]) * k / 24)), hy + d["w"] * math.sin(math.radians(d["closed"] + (d["open"] - d["closed"]) * k / 24))) for k in range(25)] + [(hx, hy)]
            s.line(P, col, 1.4, "", col, 'fill-opacity=".14"'); s.line([P[0], P[25]], col, 4)
        else: x0, x1, a, b = d["rect"]; mx, my = d["move"]; s.rect(x0, x1, a, b, col, col, 1); s.rect(x0 + mx, x1 + mx, a + my, b + my, "none", col, 1.4, 'stroke-dasharray="5 4"')
    if routes is None:
        for q in FURN:
            if q["lv"] != lv or q["kind"] == "guard" or q["kind"] in ("chair",) or "stool" in q["name"] or q["name"] in SHORT and not SHORT[q["name"]]: continue
            t = SHORT.get(q["name"], q["name"]); w_, h_ = q["x1"] - q["x0"], q["y1"] - q["y0"]; tall = h_ > w_ * 1.3; run = max(w_, h_); short = min(w_, h_); size = 13 if len(t) * .068 < run else 11; words = t.split(" "); lines = t
            if len(t) * size * .0052 > run and len(words) > 1: k = (len(words) + 1) // 2; lines = " ".join(words[:k]) + "\n" + " ".join(words[k:])
            s.text((q["x0"] + q["x1"]) / 2, (q["y0"] + q["y1"]) / 2 + (.06 if "\n" in lines and not tall else 0), lines, size, INK if q["kind"] != "gear" else "#333", rot=-90 if tall and len(t) * .06 > w_ else 0)
        for l_, n, a, b, p, q in ROOMS:
            if l_ != lv or n in ("Lift", "Stage"): continue
            u, v_ = LABEL.get((lv, n), ((a + b) / 2, (p + q) / 2)); s.text(u, v_, n.upper() + (f"\n{(b - a) * (q - p):.0f} m2" if (b - a) * (q - p) > 6 else ""), 16 if (b - a) * (q - p) > 6 else 12, CUT, w=700)
        for q in dims: s.dim(*q)
    if routes:
        for n in routes:
            legs, use, aim = ROUTES[n]; col = PUB if use == "public" else STAFF
            if n.startswith("Second"): col = OUTW
            for l_, P in legs:
                if l_ != lv: continue
                s.line(P, col, 9, "", "none", 'opacity=".85"'); (x0, a0), (x1, a1) = P[-2:]; L_ = math.hypot(x1 - x0, a1 - a0); ux, uy = (x1 - x0) / L_ * .2, (a1 - a0) / L_ * .2; s.line([(x1 - ux - uy * .7, a1 - uy + ux * .7), (x1, a1), (x1 - ux + uy * .7, a1 - uy - ux * .7)], col, 9)
        for k, (c_, t) in enumerate(((PUB, "customers and audience"), (STAFF, "staff, musicians, deliveries"), (OUTW, "second way out"))): s.line([(k * 3.4 - .3, y0 + .02), (k * 3.4 + .2, y0 + .02)], c_, 9); s.text(k * 3.4 + .32, y0 + .02, t, 16, anchor="start")
    if lv == "B" and not routes: [s.circ(x, y, .35, "none", GREY, 1.2) for x, y in CONCERT["stored_tables"]]; [s.rect(x - .2, x + .2, y - .22, y + .22, "none", GREY, 1.2, 'stroke-dasharray="6 5"') for x, y in CONCERT["stored_chairs"]]; s.text(.70, 8.12, "on concert nights:\ntwo tables, four chairs", 11, GREY)
    for l_, *q in PEOPLE:
        if l_ == lv: person(s, *q)
    s.save(name)


def figure(s, u, z, h, pose, side):
    """Standing or seated person in elevation, feet (or seat) at z."""
    k = h * K; X, Y = s.X(u), s.Y(z)
    if pose in ("sit", "stool", "wheelchair"):
        st = {"sit": .43, "stool": .68, "wheelchair": .50}[pose] * K; top = st + .52 * k
        s.o.append(f'<g transform="translate({X:.1f} {Y:.1f}) scale({side} 1)" fill="#fff" stroke="{INK}" stroke-width="2" stroke-linejoin="round"><path d="M-10 {-st:.0f} L-12 {-top + .2 * k:.0f} Q0 {-top + .13 * k:.0f} 12 {-top + .2 * k:.0f} L12 {-st - 12:.0f} L{.25 * k:.0f} {-st - 10:.0f} L{.27 * k:.0f} {-max(0, st - 45):.0f} L{.21 * k:.0f} {-max(0, st - 45):.0f} L{.19 * k:.0f} {-st + 4:.0f} Z"/><circle cy="{-top + .065 * k:.0f}" r="{.062 * k:.0f}"/></g>')
    else: s.o.append(f'<g transform="translate({X:.1f} {Y:.1f}) scale({side} 1)" fill="#fff" stroke="{INK}" stroke-width="2" stroke-linejoin="round"><path d="M-9 0 L-11 {-.47 * k:.0f} L-14 {-.80 * k:.0f} Q0 {-.87 * k:.0f} 14 {-.80 * k:.0f} L11 {-.47 * k:.0f} L10 0 Z"/><circle cy="{-.935 * k:.0f}" r="{.062 * k:.0f}"/></g>')


def section(axis, at, title, note, name, depth=99, dims=(), look=-1):
    """axis x: cut at x = at, looking left, y runs to the right. axis y: cut at y = at, looking to the rear, x runs to the right."""
    lo, hi = (PAVE - .2, LANE + .2) if axis == "x" else (-.9, W + .9); s = Sheet(title, note, lo, hi, BASE - .15, 4.2 if axis == "y" and at > 8.9 else 8.15)
    U = (lambda q: (q[2], q[3])) if axis == "x" else (lambda q: (q[0], q[1])); N = (lambda q: (q[0], q[1])) if axis == "x" else (lambda q: (q[2], q[3])); col = {"structure": "#DAD8D0", "wall": "#EEEAE0", "timber": "#DDBF92", "stair": "#E8D7B7", "furniture": SAGE, "gear": "#D3D1CB", "guard": "#EDEFEA", "glass": "#DCEBF0", "glazed": "#DDEBEE", "steel": "#9AA3A2", "roof": "#C9D0CC"}
    # ground
    s.rect(lo, hi, BASE, 0, "#D9CDB8", "none", 0)
    if axis == "x": s.rect(-TR, D + TF, B - .3, 0, PAPER, "none", 0); s.rect(D + TF, COURT[3], B, .0, PAPER, "none", 0) if at > XS else None
    else: s.rect(-TW, W, B - .3, 0, PAPER, "none", 0)
    S_ = solids(); far = [q for q in S_ if (N(q)[1] <= at + 1e-6 if axis == "x" else N(q)[0] >= at - 1e-6)]
    if axis == "x": rp = [(EAVES[0], roof_z(EAVES[0])), (RIDGE_Y, roof_z(RIDGE_Y)), (EAVES[1], roof_z(EAVES[1]))]; s.line(rp + [(u, v + .24) for u, v in rp[::-1]] + rp[:1], INK, 1.2, "", CUT)
    else:
        if at < 8.9: z = roof_z(at); s.rect(-TW - .2, W, z, z + .24, CUT, INK, 1.2)
        if at < RIDGE_Y: s.rect(-TW - .2, W, roof_z(at) + .24, roof_z(RIDGE_Y) + .24, "#C9D0CC", INK, .8)
    items = [(N(q)[1] if axis == "x" else -N(q)[0], 0, q) for q in far]                              # back to front, people among the walls: nobody shows through one
    for p_ in PEOPLE: n = p_[1] if axis == "x" else p_[2]; dd = (at - n) if axis == "x" else (n - at); (items.append((n if axis == "x" else -n, 1, p_)) if -.05 < dd < depth else None)
    for _k, who, q in sorted(items, key=lambda i: i[:2]):
        if not who: s.rect(*U(q), q[4], q[5], col.get(q[6], "#eee"), "#6B7673", .8, 'opacity="1"'); continue
        l_, x, y, a, h, pose = q; z = FLOOR[l_] + (STAGE[4] if l_ == "B" and STAGE[0] < x < STAGE[1] and STAGE[2] < y < STAGE[3] else .20 if l_ == "B" and x > 6 and y < 2.2 else 0); v = math.sin(math.radians(a)) if axis == "x" else math.cos(math.radians(a)); figure(s, y if axis == "x" else x, z, h, pose, 1 if v >= 0 else -1)
    for q in S_:
        a, b = N(q)
        if a < at - 1e-6 and b > at + 1e-6: s.rect(*U(q), q[4], q[5], {"structure": CUT, "wall": CUT, "timber": "#B98545", "stair": CUT, "steel": "#3E4A4C", "roof": CUT, "glazed": "#6FA0AE", "guard": "#7C8583"}.get(q[6], "#A8BBA2"), INK, 1.6)
    s.line([(lo, 0), (-TF, 0)], INK, 3) if axis == "x" else None
    if axis == "y" and at < 8.9: s.rect(-TW, 0, EAVE - .02, roof_z(at), CUT, INK, 1.6)                  # the party wall runs up to the underside of the roof
    if axis == "y": s.rect(W, W + TW, B - .30, EAVE if at < 8.9 else FLAT, "none", CUT, 1.4, 'stroke-dasharray="9 7"'); s.text(W + TW / 2, (B + (EAVE if at < 8.9 else FLAT)) / 2, "party wall, left out of the model", 13, CUT, rot=90)
    for q in dims: s.dim(*q)
    for z, t in ((B, "SIDE B"), (0, "SIDE A, street"), (L, "listening loft"), (EAVE, "eaves"), (roof_z(RIDGE_Y), "ridge")):
        if axis == "y" and at > 8.9 and z > 1: continue                                              # no loft over the rear part
        s.line([(lo, z), (lo + .55, z)], INK, 1.4); s.text(lo + .02, z + .13, f"{z:+.2f}  {t}", 14, anchor="start")
    s.save(name)


d = "u"; v = "v"; FU = {q["name"]: q for q in FURN if q["lv"] == "B"}; A0, A1 = FU["Back bar with refrigerators"]["x1"], FU["Glass washer"]["x0"]; CT = FU["Bar counter"]; COL = max((w for w in WALLS if w["lv"] == "B" and w["name"].startswith("column") and w["x0"] < XS), key=lambda w: w["y0"]); PASS = (FU["Bar stool 1"]["x1"], STAGE[0])      # every dimension of the bar is taken from the furniture
plan("B", "SIDE B, plan at -3.45", "Listening bar and venue under the shop. Main stair, lift and an open court with the second stair.", "01_plan_side_b", -.7, 19.2, dims=[(0, XS, 19.0, d), (XR, W, 19.0, d), (0, D, -.55, v), (A0, A1, 10.3, d, f"work aisle {A1 - A0:.2f}"), (*PASS, 11.75, d, f"passage {PASS[1] - PASS[0]:.2f}"), (4.90, 9.58, 10.40, d, "stage 4.68"), (9.90, 12.90, 5.02, v, "3.00"), (4.86, 6.35, 6.45, d, "1.49"), (2.75, 4.15, 5.75, v, "1.40"), (0, SW, 6.9, d), (LA[0], LA[1], 6.9, d), (XR, 5.15, .1, d), (0, 2.35, 5.0, v), (3.25, 4.35, 13.35, d, "1.10"), (CT["x0"], CT["x1"], 8.65, d, f"top {CT['x1'] - CT['x0']:.2f}"), (FU["Low bar ledge"]["y1"], COL["y0"], 2.95, v, f"{COL['y0'] - FU['Low bar ledge']['y1']:.2f}")])
plan("G", "SIDE A, plan at 0.00", "Record shop. Step-free from the pavement. Checkout with stock room and rear delivery behind it.", "02_plan_side_a", -2.9, 20.3, dims=[(0, XS, 20.1, d), (XR, W, 20.1, d), (0, D, -.55, v), (3.00, 4.65, 7.0, d, "1.65"), (5.55, 7.00, 7.0, d, "1.45"), (7.90, W, 7.0, d, "1.70"), (4.65, 5.55, 7.85, d, "0.90"), (IY[0], IY[1], 4.5, v), (7.70, 10.20, 6.15, v, "2.50"), (10.90, 12.42, 5.1, v, "staff 1.52"), (.90, 2.70, -.35, d, "1.80, clear 1.70"), (.48, 1.75, 11.75, d, "1.27"), (3.25, 4.45, 16.3, d, "1.20"), (0, SW, 6.9, d), (LA[0], LA[1], 6.35, d), (1.95, 3.30, 4.55, v, "1.35")])
plan("L", "Listening loft, plan at +3.10", "A quiet glazed room over the front of the shop, with a view down into it. Clear height 2.25 at the eaves, 4.21 at the ridge.", "03_plan_loft", -.7, 11.6, dims=[(0, XS, 9.6, d), (XR, W, 9.6, d), (0, LOFT_Y, -.55, v), (LOFT_Y, 8.70, 9.9 - .0, v), (3.90, 6.00, 1.15, d, "2.10"), (1.70, 4.30, 4.3, v, "loudspeakers 2.60"), (6.85, 7.82, 1.75, d, ".97"), (4.77, 5.80, 8.6, v, "1.03")])
section("x", 8.98, "Long section near the open side, looking left", "What the model shows: listening bar, browsers, checkout, stock room; below: tables, stage, green room, court.", "04_section_long_front", 9, dims=[(B, -SLAB, 3.0, v, "3.20"), (B, -SLAB - BEAM, 4.85, v, "2.80 under beams"), (0, L - LOFT_T, 2.6, v, "2.80"), (L, EAVE, .25, v, "2.25"), (0, FLAT, 12.0, v, "3.00"), (0, roof_z(7.4), 7.4, v), (B + STAGE[4], -SLAB - BEAM + .4, 12.3, v, "2.84")])
section("x", .70, "Long section through the outer stair lane, looking left", "Down to SIDE B on the lower flight, up to the loft on the upper flight. Lift at the rear.", "05_section_stair_outer", 9, dims=[(L / 2 - .2 - 3.07, L / 2 - .2, 7.9, v, "headroom 3.07"), (B, B / 2 - .2, 7.9, v), (Y0, DN_L, .18, d, "9 x 0.28"), (DN_L, DN_L + SW, -1.45, d, "1.40")])
section("x", 2.20, "Long section through the shop-side stair lane, looking left", "Up to the loft landing; below it the last flight arrives in SIDE B in front of a plain wall.", "06_section_stair_inner", 9, dims=[(Y0, UP_L, 1.95, d, "8 x 0.28"), (3.0, 4.40, -3.2, d, "arrival 1.40")])
section("y", 2.60, "Cross section through the entrance end, looking to the rear", "Entrance hall and browsers; loft with loudspeakers and listeners; selector and arrival below.", "07_section_cross_front", 6.2, dims=[(0, W, 7.9, d), (B, -SLAB, 5.6, v), (0, L - LOFT_T, 6.3, v, "2.80")])
section("y", 5.60, "Cross section through the browsers and the stair, looking to the rear", "Aisles of 1.45 to 1.70 m, loft edge above, tables and banquette below.", "08_section_cross_shop", 3.6, dims=[(3.0, 4.65, 1.95, d, "1.65"), (5.55, 7.0, 1.95, d, "1.45"), (7.9, W, 1.95, d, "1.70"), (L, roof_z(5.6), 9.35, v)])
section("y", 10.60, "Cross section through checkout, bar and stage, looking to the rear", f"Checkout under the skylight; below, bar aisle {A1 - A0:.2f}, passage {PASS[1] - PASS[0]:.2f} and the stage.", "09_section_cross_bar", 2.6, dims=[(A0, A1, -1.05, d), (*PASS, -1.05, d), (4.90, 9.58, -.95, d, "4.68"), (0, FLAT, 9.35, v, "3.00")])
section("y", 14.80, "Cross section through the service rooms, looking to the rear", "Lift, corridor and stock room; below: lift, corridor, backstage and green room.", "10_section_cross_rear", 2.0, dims=[(XR, 4.55, 2.3, d, "1.45"), (XR, 4.55, -1.15, d, "1.45"), (0, FLAT, 9.35, v, "3.00"), (B, -SLAB, 9.35, v, "3.20")])
plan("B", "SIDE B, who walks where", "Audience and staff share the sound lobby and the marked way out; behind the bar and beside the stage staff walk alone.", "11_routes_side_b", -.7, 19.2, [n for n in ROUTES if any(l == "B" for l, _ in ROUTES[n][0])])
plan("G", "SIDE A, who walks where", "After closing time SIDE B is reached straight from the door, without crossing the shop.", "12_routes_side_a", -2.9, 20.3, [n for n in ROUTES if any(l == "G" for l, _ in ROUTES[n][0])])
plan("L", "Listening loft, who walks where", "One stair serves the loft.", "13_routes_loft", -.7, 11.6, [n for n in ROUTES if any(l == "L" for l, _ in ROUTES[n][0])])
