"""Flat pictures of the printed matter, laid out from blender/textures with ffmpeg:

    python -X utf8 scripts/make_sleeves.py
    renders/Sleeves_Fronts.png   the twelve releases that are printed large, front covers
    renders/Sleeves_Backs.png    the same twelve from behind
    renders/Sleeves_Release.png  one release complete: front, back, inner sleeve, centre label, spine
    renders/Sleeves_Sixty.png    the front of all sixty sleeve designs
"""
import json, os, subprocess
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); T = "blender/textures"; BG, SH = "0xB9BFB2", "0x8E9789"
H = json.load(open(f"{T}/heroes.json", encoding="utf8"))["heroes"]; A = json.load(open(f"{T}/atlas_map.json", encoding="utf8"))["sleeves"]


def sheet(out, w, h, items):
    """items: (input number, crop or None, x, y, width, height) on a plain ground, each with a thin shadow below and to the right."""
    files, tiles = [], []
    for f, *_r in items: files += [f] if f not in files else []
    n = {f: sum(q[0] == f for q in items) for f in files}; g = [f"[{k}]split={n[f]}" + "".join(f"[s{k}_{i}]" for i in range(n[f])) for k, f in enumerate(files)]; use = dict.fromkeys(files, 0); last = "[bg]"; g.append(f"color=c={BG}:s={w}x{h}:d=1:r=1,format=rgb24" + "".join(f",drawbox=x={x + 6}:y={y + 8}:w={ww}:h={hh}:color={SH}:t=fill" for _f, _c, x, y, ww, hh in items) + "[bg]")
    for j, (f, c, x, y, ww, hh) in enumerate(items):
        k = files.index(f); i = use[f]; use[f] += 1; g.append(f"[s{k}_{i}]" + (f"crop={c[2]}:{c[3]}:{c[0]}:{c[1]}," if c else "") + f"scale={ww}:{hh}:flags=lanczos,format=rgb24[t{j}]"); g.append(f"{last}[t{j}]overlay={x}:{y}:format=gbrp[o{j}]"); last = f"[o{j}]"
    subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", *[q for f in files for q in ("-i", f)], "-filter_complex", ";".join(g), "-map", last, "-frames:v", "1", "-pix_fmt", "rgb24", "-update", "1", out], check=True); print("SLEEVES", out, w, h)


def grid(n, cols, s, gap, m): return [(m + i % cols * (s + gap), m + i // cols * (s + gap)) for i in range(n)], 2 * m + cols * (s + gap) - gap, 2 * m + -(-n // cols) * (s + gap) - gap


P, w, h = grid(12, 4, 660, 48, 90)
for side, name in (("front", "Fronts"), ("back", "Backs")): sheet(f"renders/Sleeves_{name}.png", w, h, [(f"{T}/heroes/{os.path.basename(q[side])}", None, x, y, 660, 660) for q, (x, y) in zip(H, P)])
q = {k: f"{T}/heroes/{os.path.basename(H[0][k])}" for k in ("front", "back", "inner", "centre", "spine")}
sheet("renders/Sleeves_Release.png", 2976, 1460, [(q["front"], None, 90, 90, 1100, 1100), (q["back"], None, 1246, 90, 1100, 1100), (q["inner"], None, 2402, 90, 484, 484), (q["centre"], None, 2402, 630, 484, 484), (q["spine"], None, 90, 1290, 2256, 36)])
P, w, h = grid(60, 12, 230, 20, 60); sheet("renders/Sleeves_Sixty.png", w, h, [(f"{T}/side_a_atlas.png", [int(v) for v in a[:4]], x, y, 230, 230) for a, (x, y) in zip(A, P)])
