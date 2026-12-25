"""Overlay for the walkthrough and the door film: key plans cut from the model, a dot that follows the camera, captions.

    blender -b blender/THE_WALKTHROUGH.blend -P scripts/make_titles.py                  -> animation/titles/key/key_*.svg, animation/titles/*.ass
Sizes are for a 1600 x 900 frame; libass scales them with the video. Levels, risers and door widths are read from scripts/plan.py, so a caption cannot disagree with the building.
TITLES_OUT=folder writes somewhere else, for a trial.
In a file without the camera CAM_Walkthrough only the key plans and the door captions are written.
"""
import bpy, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from scene_geo import Geo
import plan as P
from film import ROOT
TO = os.environ.get("TITLES_OUT", ROOT); OUT, TIT = os.path.join(TO, "animation", "titles", "key"), os.path.join(TO, "animation", "titles")
for d in (OUT, TIT): os.makedirs(d, exist_ok=True)
S, X0, X1, Y0, Y1 = 19, -.75, P.W + .75, P.PAVE - .2, P.COURT[3] + .4                                             # pixels per metre and what the key plan shows
G = Geo(); W, H = (X1 - X0) * S, (Y1 - Y0) * S; PADX, PADY = 1600 - W - 46, 900 - H - 46                        # bottom right
FLOORS = {"sideb": ("地下1階", "SIDE B", P.B + 1.0), "sidea": ("1階", "SIDE A", P.G + 1.0), "loft": ("2階", "Loft", P.L + .85)}     # Japanese name, English name, height of the cut
for k, (_, _, at) in FLOORS.items():
    d = {"wall": [], "fit": []}
    for c, n, t in zip(G.C, G.N, G.F):
        if n.startswith("GN_") or "Rain_Chain" in n: continue
        v = [G.V[i] for i in t]; h = [q.z - at for q in v]
        if min(h) > 0 or max(h) < 0: continue
        p = []
        for i in range(3):
            j = (i + 1) % 3
            if (h[i] > 0) != (h[j] > 0): q = v[i].lerp(v[j], h[i] / (h[i] - h[j])); p.append(((q.x - X0) * S, (Y1 - q.y) * S))
        if len(p) == 2 and abs(p[0][0] - p[1][0]) + abs(p[0][1] - p[1][1]) > .25: d["wall" if c == "01" else "fit"].append("M%.1f %.1fL%.1f %.1f" % (*p[0], *p[1]))
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-134 -14 {W + 148:.0f} {H + 28:.0f}" width="{W + 148:.0f}" height="{H + 28:.0f}"><rect x="-134" y="-14" width="100%" height="100%" rx="10" fill="#15130f" fill-opacity=".62"/>'
    svg += f'<path d="{"".join(d["fit"])}" stroke="#F3E9D6" stroke-opacity=".5" stroke-width=".9" fill="none"/><path d="{"".join(d["wall"])}" stroke="#F3E9D6" stroke-width="2.4" stroke-linecap="round" fill="none"/></svg>'
    open(os.path.join(OUT, f"key_{k}.svg"), "w", encoding="utf8", newline="\n").write(svg)
ts = lambda f: "%d:%02d:%05.2f" % ((f / 24) // 3600, (f / 24) % 3600 // 60, (f / 24) % 60)
HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 1600
PlayResY: 900
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: cap,Zen Kaku Gothic New,40,&H00EAF3F7,&H0,&H60101316,&H0,-1,0,0,0,100,100,0,0,1,2.2,0,1,60,60,56,1
Style: sub,Zen Kaku Gothic New,29,&H00EAF3F7,&H0,&H40101316,&H0,0,0,0,0,100,100,0,0,1,2.4,0,1,60,60,56,1
Style: lev,Zen Kaku Gothic New,23,&H00D6E9F3,&H0,&H60101316,&H0,0,0,0,0,100,100,0,0,1,1.4,0,1,0,0,0,1
Style: dot,Arial,20,&H00407CF0,&H0,&H00EAF3F7,&H0,0,0,0,0,100,100,0,0,1,2.4,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
CIRCLE = "m 0 -8 b 4.4 -8 8 -4.4 8 0 b 8 4.4 4.4 8 0 8 b -4.4 8 -8 4.4 -8 0 b -8 -4.4 -4.4 -8 0 -8"
E = lambda a, b, st, tx, la=0: f"Dialogue: {la},{ts(a)},{ts(b)},{st},,0,0,0,,{tx}"
LEAF = lambda *names: sum(abs(d["move"][0]) + abs(d["move"][1]) if d["kind"] == "slide" else d["w"] for d in P.DOORS if d["name"] in names)
RISE = lambda s: (sum(q.n for q in P.FLIGHTS if q.name.startswith(s)), max(q.riser for q in P.FLIGHTS if q.name.startswith(s)) * 100)
ENTRY = LEAF("Street entrance, left leaf", "Street entrance, right leaf")
SUB = {"Street entrance": f"Two sliding leaves, {ENTRY:.2f} m clear, level with the pavement", "SIDE A, record shop": "Two browser islands, listening bar at the window, singles, checkout", "Stair to the loft": "%d risers of %.1f cm" % RISE("Loft"),
       "Listening loft": f"+{P.L:.2f} m, a quiet room with a view down into the shop", "Stair to SIDE B": "%d risers of %.1f cm, " % RISE("SIDE B") + f"{-P.B:.2f} m down", "SIDE B, listening bar": f"-{-P.B:.2f} m, 20 seats, standing room for 14 more, stage {P.STAGE[1] - P.STAGE[0]:.1f} x {P.STAGE[3] - P.STAGE[2]:.1f} m",
       "Court": "Open to the sky, the second way out of SIDE B"}
DS = [("Street entrance", f"Two leaves slide apart, {ENTRY:.2f} m clear"), ("Loft stair gate", f"Closes the loft while only SIDE B is open, {LEAF('Loft stair gate'):.2f} m"), ("Listening room", f"Slides along the wall, {LEAF('Listening room'):.2f} m clear"), ("Sound lobby", f"Two leaves, {LEAF('Sound lobby, leaf 1', 'Sound lobby, leaf 2'):.2f} m, keep the music downstairs"),
      ("Platform lift", "Between SIDE A and SIDE B, for wheelchairs, stock and instruments"), ("Court door", f"Second way out of SIDE B, {LEAF('Court door'):.2f} m")]          # in the order of the door film
ev = []
for i, (t, u) in enumerate(DS): a = i * 108; ev += [E(a + 4, a + 104, "cap", "{\\fad(200,200)\\pos(60,800)}" + t), E(a + 4, a + 104, "sub", "{\\fad(200,200)\\pos(60,842)}" + u)]
open(os.path.join(TIT, "doors.ass"), "w", encoding="utf8", newline="\n").write(HEAD + "\n".join(ev) + "\n")
s = bpy.context.scene; cam = bpy.data.objects.get("CAM_Walkthrough")
if not cam: print("TITLES key plans and door captions only: no CAM_Walkthrough in this file"); sys.exit(0)
R = json.load(open(os.path.join(ROOT, "docs", "v3", "walkthrough_path.json"), encoding="utf8")); END = R["frames"]
ev, cap = [], R["captions"]
MUS = "{\\an3\\pos(1540,842)\\fad(500,500)}Music: %s, Leandro Perpiñán Quartet (2012), CC BY 3.0"
BIG = "{\\an3\\pos(1540,842)\\fs38\\fad(500,500)}Music: %s\\NLeandro Perpiñán Quartet (2012), CC BY 3.0"          # two lines, large enough for a phone
ev.append(E(END - 150, END - 8, "sub", BIG % "Lovers Again"))
for i, (f, t) in enumerate(cap):
    a, b = f - 1 + (10 if i else 14), min((cap[i + 1][0] - 4) if i + 1 < len(cap) else END, f + 150)
    ev += [E(a, b, "cap", "{\\fad(350,350)\\pos(60,%d)}%s" % (800 if t in SUB else 842, t))] + ([E(a, b, "sub", "{\\fad(350,350)\\pos(60,842)}" + SUB[t])] if t in SUB else [])
first, lev, runs = cap[1][0], None, []
def inside(f): s.frame_set(f); return cam.matrix_world.translation.x < P.W - .02
last = next(f for f in range(cap[-1][0], END) if not inside(f) or cam.matrix_world.translation.z > 1.9)                       # the plan stays until the visitor's feet leave the ground
for f in range(first, last, 2):
    s.frame_set(f); p = cam.matrix_world.translation; k = "loft" if p.z > P.L + .9 else "sideb" if p.z < P.B / 2 + 1.5 else "sidea"                                  # eye height, changes on the half landings
    if k != lev: runs.append([k, f, f]); lev = k
    runs[-1][2] = f + 2; x = min(X1 - .1, max(X0 + .1, p.x)); y = max(Y0 + .1, p.y)
    ev.append(E(f - 1, f + 1, "dot", "{\\an7\\pos(%.1f,%.1f)\\p1}%s" % (PADX + (x - X0) * S, PADY + (Y1 - y) * S, CIRCLE), 3))
for k, a, b in runs:
    for i, n in enumerate(("loft", "sidea", "sideb")): ev.append(E(a - 1, b - 1, "lev", "{\\an3\\pos(%.0f,%.0f)%s}%s  %s" % (PADX - 10, PADY + 44 + 30 * i, "\\b1\\c&H407CF0&" if n == k else "\\alpha&H28&", FLOORS[n][1], FLOORS[n][0]), 2))
open(os.path.join(TIT, "walkthrough.ass"), "w", encoding="utf8", newline="\n").write(HEAD + "\n".join(ev) + "\n")
for n, a, b, t in (("showcase", 54.6 * 24, 60.1 * 24, BIG % "Balada a la Esllingtraytonhorn"), ("loop_music", 29.5 * 24, 35.6 * 24, MUS % "Lovers Again")): open(os.path.join(TIT, n + ".ass"), "w", encoding="utf8", newline="\n").write(HEAD + E(a, b, "sub", t) + "\n")
json.dump({"runs": runs, "x": round(PADX - 134), "w": round(W + 148), "y": round(PADY - 14)}, open(os.path.join(OUT, "key.json"), "w")); print("TITLES", runs, END)
