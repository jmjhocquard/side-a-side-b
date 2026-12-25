"""Copies what may be published into an empty folder and refuses anything private.

    python -X utf8 scripts/stage_public.py TARGET            the repository: page, scripts, drawings, documents, music with its licence
    python -X utf8 scripts/stage_public.py TARGET --large    the files for the release: scenes, models, full size stills, films, print sheets

Every picture loses its notes (Blender writes the path of the scene into them) and Blender files lose the name of the user's folder.
Then every byte is searched for the names in PRIVATE, given by the environment, so that they do not stand in this file either.
"""
import os, re, shutil, struct, sys, zipfile
from compression import zstd                                        # Python 3.14
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); T = os.path.abspath(sys.argv[1]); LARGE = "--large" in sys.argv
if os.path.exists(T) and [q for q in os.listdir(T) if q != ".git"]: raise SystemExit(f"{T} is not empty")
os.makedirs(T, exist_ok=True); USER = os.path.basename(os.path.expanduser("~")); PRIVATE = [q for q in (USER, *os.environ.get("PRIVATE", "").split(",")) if len(q) > 3]
SKIP = re.compile(r"__pycache__|album_cover\.jpg$|\.blend\d$|^docs/BRIEF|/\.old|/\.new|_tmp\.")
REPO = ["README.md", "LICENSE", "LICENSE-ARTWORK.md", ".github", "site", "scripts", "docs/v3", "docs/versions", "assets", "audio/source"]


def files(p):
    if os.path.isfile(p): yield p; return
    for d, _s, F in os.walk(p):
        for f in F: yield os.path.join(d, f).replace("\\", "/")


def png(src, dst):
    """Copies a PNG without its text, time and EXIF chunks."""
    b = open(src, "rb").read(); out, i = bytearray(b[:8]), 8
    while i < len(b):
        n = struct.unpack(">I", b[i:i + 4])[0]; k = b[i + 4:i + 8]
        if k not in (b"tEXt", b"zTXt", b"iTXt", b"tIME", b"eXIf"): out += b[i:i + 12 + n]
        i += 12 + n
    open(dst, "wb").write(out)


def jpg(src, dst):
    """Copies a JPEG without its comments, EXIF and other notes; the colour profile and the Adobe colour mark stay."""
    b = open(src, "rb").read(); out, i = bytearray(b[:2]), 2
    while b[i] == 0xFF and b[i + 1] != 0xDA:
        n = struct.unpack(">H", b[i + 2:i + 4])[0]; k = b[i + 1]
        if not (k == 0xFE or 0xE1 <= k <= 0xEF and k not in (0xE2, 0xEE)): out += b[i:i + 2 + n]
        i += 2 + n
    open(dst, "wb").write(out + b[i:])


def put(src, rel):
    dst = os.path.join(T, rel); os.makedirs(os.path.dirname(dst) or ".", exist_ok=True); {".png": png, ".jpg": jpg}.get(os.path.splitext(src)[1].lower(), shutil.copyfile)(src, dst); return dst


if not LARGE:
    for r in REPO:
        for f in files(r):
            if not SKIP.search(f): put(f, f)
    open(os.path.join(T, ".gitignore"), "w", newline="\n").write("__pycache__/\n*.blend\n*.blend1\n*.glb.tmp\nblender/\nrenders/\nanimation/\nexports/\nbuild_web/\naudio/*_mix.wav\n!site/data/*.glb\n")
    open(os.path.join(T, ".gitattributes"), "w", newline="\n").write("* text=auto eol=lf\n*.glb binary\n*.bin binary\n*.webp binary\n*.png binary\n*.jpg binary\n*.mp3 binary\n*.mp4 binary\n*.ttf binary\n*.otf binary\n*.woff2 binary\n")
else:
    for name, P in (("stills.zip", ["renders"]), ("print_sheets.zip", ["blender/textures"])):
        os.makedirs(os.path.join(T, "_z"), exist_ok=True)
        with zipfile.ZipFile(os.path.join(T, name), "w", zipfile.ZIP_STORED) as z:
            for r in P:
                for f in files(r):
                    if SKIP.search(f) or f.endswith("STATUS.txt"): continue
                    q = put(f, "_z/x" + os.path.splitext(f)[1]); z.write(q, os.path.relpath(f, "blender") if f.startswith("blender") else f); os.remove(q)
        shutil.rmtree(os.path.join(T, "_z"))
    for f in ("animation/showcase.mp4", "animation/walkthrough.mp4", "animation/loop.mp4", "animation/loop_music.mp4", "animation/doors.mp4", "exports/side_a_side_b.glb", "exports/side_a_side_b_draco.glb", "blender/side_a.blend"):
        if f.endswith(".mp4") and not os.path.exists(f): print("not finished yet:", f); continue
        put(f, os.path.basename(f))
    # Blender files keep the folder they were saved in: unpacked, the name is replaced by one of the same length, then packed again
    for f in [q for q in os.listdir(T) if q.endswith(".blend")]:
        p = os.path.join(T, f); b = open(p, "rb").read(); packed = b[:4] == bytes.fromhex("28b52ffd"); b = zstd.decompress(b) if packed else b
        for q in PRIVATE: b = b.replace(q.encode(), (b"studio" * 9)[:len(q.encode())])
        open(p, "wb").write(zstd.compress(b, level=6) if packed else b)

bad, big, total = [], [], 0
for f in files(T.replace("\\", "/")):
    if "/.git/" in f: continue
    b = open(f, "rb").read(); total += len(b); b = zstd.decompress(b) if f.endswith(".blend") else b; low = b.lower(); rel = f[len(T) + 1:]
    if len(b) > 95e6 and not LARGE: big.append((rel, len(b)))
    for q in PRIVATE:
        k = low.find(q.lower().encode())
        if k >= 0 and not (rel in ("LICENSE", "LICENSE-ARTWORK.md", "README.md") or rel.startswith("site/index")): bad.append((rel, q[:2] + "...", b[max(0, k - 30):k + 40]))
    for m in re.finditer(rb"[\w.+-]+@[\w-]+\.[\w.]{2,6}", b if len(b) < 3e6 and not f.endswith((".png", ".jpg", ".webp", ".glb", ".bin", ".mp3", ".mp4", ".ttf", ".otf", ".woff2")) else b""): bad.append((rel, "mail address", m.group()[:60]))
print("STAGED", T, round(total / 1e6, 1), "MB"); [print("LOOK AT", *q) for q in bad[:60]]; [print("TOO LARGE", *q) for q in big]
