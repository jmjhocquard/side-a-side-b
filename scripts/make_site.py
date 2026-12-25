"""Fifth step of the browser version: page, record pictures, stills, drawings and films, all made from the project files.

    python -X utf8 scripts/make_site.py [part ...]        parts: records tour sheets stills films versions page (default: all)

Needs ffmpeg. The 3D data in site/data comes from web_bake.py, web_look.py, web_pack.py, web_compress.mjs and web_nav.py.
"""
import json, os, subprocess, sys, html, math, shutil
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); SITE = "site"; TEX = "blender/textures"; DO = set(sys.argv[1:]) or set("records tour sheets stills films versions page".split()); E = html.escape; URL = "https://jmjhocquard.github.io/side-a-side-b/"
load = lambda p, d=None: json.load(open(p, encoding="utf8")) if os.path.exists(p) else d
run = lambda a: subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)
def many(jobs):
    with ThreadPoolExecutor(4) as ex: list(ex.map(run, jobs))
def newer(src, dst): return not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src)
def size(p): r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", p], capture_output=True, text=True, check=True).stdout.strip().split(","); return int(r[0]), int(r[1])
for d in ("records", "media", "plans", "stills", "films", "data"): os.makedirs(f"{SITE}/{d}", exist_ok=True)
A = load(f"{TEX}/atlas_map.json"); H = {h["i"]: h for h in load(f"{TEX}/heroes.json")["heroes"]}
STYLE = dict(jazz="Jazz", spiritual="Spiritual jazz", ambient="Ambient", electronic="Electronic", citypop="City pop", dreampop="Dream pop", postpunk="Post-punk", shoegaze="Shoegaze", indie="Indie", house="House", techno="Techno", dub="Dub", experimental="Experimental")

if "records" in DO:
    L, one, two, three, multi = [], [], [], [], []
    a, b, c = (f"{TEX}/side_a_atlas{k}.png" for k in ("", "_b", "_c")); fmt = lambda q: ["-c:v", "libwebp", "-quality", str(q), "-compression_level", "6"]
    def cut(src, rects):
        """All crops of one sheet in one pass: the big sheets are decoded only a few times."""
        for k in range(0, len(rects), 15):
            part = rects[k:k + 15]; f = f"[0]format=rgb24,split={len(part)}" + "".join(f"[s{i}]" for i in range(len(part))) + ";" + ";".join(f"[s{i}]crop={w}:{h}:{x}:{y}:exact=1{',scale=' + str(sc) + ':-1:flags=lanczos' if sc else ''}[o{i}]" for i, ((x, y, w, h), sc, _o) in enumerate(part)); multi.append(["-i", src, "-filter_complex", f, *[v for i, (_r, _s, o) in enumerate(part) for v in ("-map", f"[o{i}]", *fmt(86), "-frames:v", "1", o)]])
    for i, r in enumerate(A["art"]):
        h = H.get(i); q = dict(title=r["title"], artist=r["artist"], cat=r["cat"], label=r["label"], style=STYLE.get(r["genre"], r["genre"]), year=r.get("year"), discs=r.get("discs", 1), minutes=r.get("minutes")); base = f"{SITE}/records/{i:03d}"; url = f"records/{i:03d}"
        if i < 60:
            q["small"] = url + "_s.webp"; one.append((A["sleeves"][i], 320, base + "_s.webp"))
            if h: multi.append(["-i", f"{TEX}/heroes/{h['front']}", "-vf", "scale=1600:1600:flags=lanczos", *fmt(86), base + "_f.webp"])
            else: one.append((A["sleeves"][i], 0, base + "_f.webp"))
            q["front"] = url + "_f.webp"
        if h: multi.append(["-i", f"{TEX}/heroes/{h['back']}", "-vf", "scale=1600:1600:flags=lanczos", *fmt(88), base + "_b.webp"]); [multi.append(["-i", f"{TEX}/heroes/{h[k]}", *fmt(86), f"{base}_{k}.webp"]) or q.__setitem__(n, f"{url}_{k}.webp") for k, n in (("inner", "inner"), ("centre", "label_"))]
        else: three.append((A["c"]["backs"][i], 0, base + "_b.webp"))
        q["back"] = url + "_b.webp"
        if A["b"]["spines"]: two.append((A["b"]["spines"][i], 0, base + "_p.webp")); q["spine"] = url + "_p.webp"
        L.append(q)
    for q in L:                                                   # "label" is the name of the record company, "disc" the picture of the centre label
        if "label_" in q: q["disc"] = q.pop("label_")
    cut(a, one); cut(b, two); cut(c, three); many(multi); json.dump(L, open(f"{SITE}/data/records.json", "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":")); print("SITE records", len(L))

LEAD = 5.5      # seconds of the film before the view of the house is free: the page starts there
if "tour" in DO:
    d = load("docs/v3/walkthrough_path.json"); go = int(LEAD / .25); stop = next((int((a - 1) / 24 / .25) for a, t in d["captions"] if t == "Whole house"), None)      # the film ends with the camera in the air; the page turns to the whole house by itself
    json.dump(dict(revision=d["scene"], dt=.25, captions=[[max(0, round((a - 1) / 24 - LEAD, 2)), t] for a, t in d["captions"] if t != "Whole house"], path=[q if len(q) == 6 else [*q, 0, 1, 0] for q in d["path"][go:stop]]), open(f"{SITE}/data/tour.json", "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":")); print("SITE tour", len(d["path"][go:stop]), "points of", len(d["path"]))

SHEETS = load("scripts/web/sheets.json"); STILLS = load("scripts/web/stills.json"); FILMS = load("scripts/web/films.json"); VERS = load("scripts/web/versions.json")
if "sheets" in DO: many([["-i", f"docs/v3/drawings/{s['file']}.png", "-vf", f"scale={w}:-1:flags=lanczos", "-c:v", "libwebp", "-quality", "82", f"{SITE}/plans/{s['file']}{e}.webp"] for s in SHEETS for w, e in ((2600, ""), (620, "_s"))]); print("SITE drawings", len(SHEETS))
if "stills" in DO:
    J = [(s, f"renders/{s['file']}.png") for s in STILLS]; miss = [p for _s, p in J if not os.path.exists(p)]; print("SITE stills", len(J) - len(miss), "missing", miss)
    many([["-i", p, "-vf", f"scale='min({w},iw)':-2:flags=lanczos", "-c:v", "libwebp", "-quality", q, f"{SITE}/stills/{s['file']}{e}.webp"] for s, p in J if os.path.exists(p) for w, e, q in ((2400, "", "86"), (1000, "_s", "82"))])
    if os.path.exists("renders/Hero.png"): run(["-i", "renders/Hero.png", "-vf", "scale=1200:-2:flags=lanczos,crop=1200:630", "-q:v", "3", f"{SITE}/media/share.jpg"])
if "films" in DO:
    for f in FILMS:
        s = f"animation/{f['src']}"
        if not os.path.exists(s): print("SITE film missing", s); continue
        if newer(s, f"{SITE}/films/{f['file']}.mp4"): run(["-i", s, "-c:v", "libx264", "-preset", "slow", "-crf", "22", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", f"{SITE}/films/{f['file']}.mp4"])      # a lighter copy for the page
        run(["-ss", str(f.get("at", 1)), "-i", s, "-frames:v", "1", "-vf", "scale=1280:-2", "-c:v", "libwebp", "-quality", "82", f"{SITE}/films/{f['file']}.webp"])
    print("SITE films", [f["file"] for f in FILMS])
if "versions" in DO: many([["-i", v["src"], "-vf", "scale=1000:-2:flags=lanczos", "-c:v", "libwebp", "-quality", "82", f"{SITE}/media/{v['file']}.webp"] for v in VERS if os.path.exists(v["src"])])

if "page" in DO:
    house = load(f"{SITE}/data/house.json", {}); plan = load("docs/v3/plan_check.json"); walk = load("docs/v3/walk_test.json", {}); links = load("scripts/web/links.json", {}); T = open("scripts/web/index.template.html", encoding="utf8").read(); R = plan["routes"]
    def fig(s, group, folder, cls="", ratio=None): p = f"{SITE}/{folder}/{s['file']}_s.webp"; w, h = size(p) if os.path.exists(p) else (1000, 667); return f'<figure{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}><a href="{folder}/{s["file"]}.webp" data-large="{group}"><img src="{folder}/{s["file"]}_s.webp" alt="{E(s["alt"])}" loading="lazy" width="{w}" height="{h}"></a><figcaption>{E(s["text"])}</figcaption></figure>'
    films = "".join(f'<figure><video controls preload="none" playsinline{" loop" if f.get("loop") else ""} poster="films/{f["file"]}.webp" src="films/{f["file"]}.mp4" width="1920" height="1080" aria-label="{E(f["title"])}"></video><figcaption><b>{E(f["title"])}</b> {E(f["text"])}</figcaption></figure>' for f in FILMS if os.path.exists(f"{SITE}/films/{f['file']}.mp4"))      # a film that is not finished yet is not shown
    vers = "".join(f'<figure{" class=old" if v.get("old") else ""}><img src="media/{v["file"]}.webp" alt="{E(v["alt"])}" loading="lazy" width="1000" height="667"><h3>{E(v["title"])}</h3><p>{E(v["text"])}</p></figure>' for v in VERS)
    MW = lambda k: walk["routes"][k]["width_m"]                                              # measured between the surfaces of the finished model, not read from the plan
    pick = [("Street to checkout", "Street to the checkout"), ("Browsing, middle aisle", "Middle aisle between the browsers"), ("Browsing, right aisle", "Aisle along the party wall"), *[(k, k) for k in R if k not in ("Street to checkout", "Browsing, middle aisle", "Browsing, right aisle")]]; widths = "".join(f"<tr><td>{E(n)}</td><td>{MW(k):.2f} m</td><td>{R[k]['aim_m']:.2f} m</td></tr>" for k, n in pick if k in R)
    cred = "".join(f"<div><h3>{E(q[0])}</h3>" + "".join(f"<p>{E(t)}</p>" for t in q[1:]) + "</div>" for q in load("scripts/credits.json")); down = "".join(f'<a class="go" href="{E(q["url"])}">{E(q["text"])}</a>' for q in links.get("downloads", []))
    fails = walk.get("failures", walk.get("bad", [])); res = links.get("walk", "Every route, door and seat came out free.") if walk and not fails else "The test on the final model is still to be repeated."
    by = lambda *n: sum(os.path.getsize(f"{SITE}/data/{q}") for q in n); lights = lambda *n: by(*[house["pages"][q][t]["file"] for q in n for t in ("day", "night")])      # what the loading line counts
    first = by("house.json", house["lut"]["file"], house["env"]["day"]["file"], house["env"]["night"]["file"], "core.glb", *[q["low"] for q in house["prints"]]) + lights("out", "core", "core_up", "core_low"); rest = by(*[f"{q}.glb" for q in ("moving", "shop", "records_shop", "loft", "venue", "records_loft", "records_venue", "context")], house["cut"]["file"], "records.bin", "walk.json") + lights("moving", "shop", "loft", "venue", "ground")
    for k, v in dict(SLEEVES=f"{links.get('sleeves', 9759):,}", FILMS=f'<section id="films" class="wood"><div class="w"><h2>Films</h2><div class="films">{films}</div></div></section>' if films else "", FILMLINK='<a href="#films">Films</a>' if films else "", STILLS="".join(fig(s, "stills", "stills", s.get("size", "")) for s in STILLS), SHEETS="".join(fig(s, "plans", "plans") for s in SHEETS), ROUTES=str(links.get("routes", 27)), WALKRESULT=E(res), WIDTHS=widths, VERSIONS=vers, DOWNLOADS=down, CREDITS=cred, REVISION=E(house.get("revision", "")), SITEURL=URL, FIRST=first, ALL=first + rest).items(): T = T.replace("{{" + k + "}}", str(v))
    assert "{{" not in T, T[T.find("{{"):][:40]; open(f"{SITE}/index.html", "w", encoding="utf8").write(T); print("SITE page", len(T))
