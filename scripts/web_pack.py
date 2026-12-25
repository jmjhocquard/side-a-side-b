"""Third step of the browser version: everything becomes small files. Needs numpy only (Blender's own Python has it) and ffmpeg for WebP.

    PYTHON -X utf8 scripts/web_pack.py BAKEDIR SITE/data

GLB, one per part of the house, with integer attributes (KHR_mesh_quantization):
    POSITION u16, NORMAL i8, TEXCOORD_0 u16 (printed boards: place on the sheet, everything else: metres / 32), TEXCOORD_1 u16 (light map)
    _MAT u8x4 = material, tint of the single board, room, flags (1 end grain, 2 has a light map, 4 party wall, 8 record sleeve, 16 solid building part); _LD, _LN u8x4 = light by day and by night, cube root of value / maximum
scripts/web_compress.mjs then reorders and compresses them (EXT_meshopt_compression).
"""
import sys, os, json, struct, subprocess, glob, zlib
import numpy as np
SRC, DST = sys.argv[1], sys.argv[2]; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TEX = os.path.join(ROOT, "blender", "textures"); os.makedirs(DST, exist_ok=True)
meta = json.load(open(os.path.join(SRC, "meta.json"))); look = json.load(open(os.path.join(SRC, "look.json"), encoding="utf8")); MATS, KIND, EXPORT = meta["materials"], meta["kinds"], meta["export"]; say = lambda *a: print("PACK", *a, flush=True)
rnd = np.random.default_rng(1)
lin = lambda h: [round((lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4)(int(h[k:k + 2], 16) / 255), 5) for k in (1, 3, 5)]


def webp(a, name, q=88):
    """uint8 rows x columns x 3, first row first."""
    h, w = a.shape[:2]; p = os.path.join(DST, name); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-i", "-", "-c:v", "libwebp", "-quality", str(q), "-compression_level", "6", p], input=a.tobytes(), check=True); return os.path.getsize(p)


def scaled(src, w, h):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", f"scale={w}:{h}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True); return np.frombuffer(r.stdout, "u1").reshape(h, w, 3)


# ------------------------------------------------------------------ printed sheets: three big ones and one with the twelve hero releases
SHEETS = {"side_a_atlas.png": 0, "side_a_atlas_b.png": 1, "side_a_atlas_c.png": 2}; SIZE = {0: (4096, 4096), 1: (2048, 2048), 2: (2048, 3840)}; hero = sorted({EXPORT[m][5] for m in EXPORT if EXPORT[m][5] and EXPORT[m][5] not in SHEETS}); big = [f for f in hero if "label" not in f]; lab = [f for f in hero if "label" in f]; C = 512; HW = 2048; rows = -(-len(big) // 4); lrows = -(-len(lab) // 8); HH = rows * C + lrows * C // 2; RECT = {}
sheet = np.zeros((max(HH, 4), HW, 3), "u1")
for k, f in enumerate(big): x, y = k % 4 * C, k // 4 * C; sheet[y:y + C, x:x + C] = scaled(os.path.join(TEX, f), C, C); RECT[f] = (x, y, C)
for k, f in enumerate(lab): c = C // 2; x, y = k % 8 * c, rows * C + k // 8 * c; sheet[y:y + c, x:x + c] = scaled(os.path.join(TEX, f), c, c); RECT[f] = (x, y, c)
prints = []
for f, k in SHEETS.items():
    w, h = SIZE[k]; a = scaled(os.path.join(TEX, f), w, h); prints.append(dict(file=f"print_{k}.webp", low=f"print_{k}_low.webp", bytes=webp(a, f"print_{k}.webp", 86), low_bytes=webp(scaled(os.path.join(TEX, f), w // 4, h // 4), f"print_{k}_low.webp", 80), size=[w, h]))
prints.append(dict(file="print_3.webp", low="print_3_low.webp", bytes=webp(sheet, "print_3.webp", 86), low_bytes=webp(sheet[::4, ::4], "print_3_low.webp", 80), size=[HW, HH])); say("printed sheets", [(p["file"], p["bytes"] // 1024) for p in prints], "KiB")


def print_uv(m, uv):
    """Place on the sheet, v counted downwards as in the picture file."""
    f = EXPORT[m][5]; u, v = uv[..., 0], 1 - uv[..., 1]
    if f in SHEETS: return np.stack((u, v), -1)
    x, y, c = RECT[f]; return np.stack(((x + .5 + np.clip(u, 0, 1) * (c - 1)) / HW, (y + .5 + np.clip(v, 0, 1) * (c - 1)) / HH), -1)


# ------------------------------------------------------------------ materials as numbers for the shader
KID = dict(plain=0, wood=1, mottled=2, dado=3, fabric=4, tatami=5, atlas_mat=6, vinyl=7, strata=8, glow=9, glass=10, liquid_glass=11); mats = []
for m in MATS:
    hexc, rough, metal, emis, alpha, atlas = EXPORT[m]; fn, a = KIND[m]; k = KID.get(fn, 0); q = dict(name=m[2:], kind=k, color=lin(hexc), rough=rough, metal=metal, alpha=alpha, p=[0, 0, 0, 0], coat=a.get("coat", 0), tint=a.get("tint", 0) if not isinstance(a.get("tint", 0), str) else 0)
    if fn == "wood": q["p"] = [a["contrast"], a["grain"], a["bump"], 0]
    if fn == "mottled": q["p"] = [a["scale"], a["contrast"], a["fine"], a["bump"]]
    if fn == "dado": q["p"] = [*a["size"], a["top"], a["low"]]; q["paint"] = lin(a["paint"]); q["joint"] = lin(a["joint"])
    if fn == "fabric": q["p"] = [a["pile"], a["slub"], 0, 0]; q["tint"] = a["tint"]
    if atlas: q["p"][0] = SHEETS.get(atlas, 3)
    if emis: q["emit"] = lin(emis[0]); q["night"], q["day"] = emis[1], emis[2]
    if fn == "liquid_glass": q["alpha"] = a["tint"]; q["tint"] = 0
    if fn == "glass": q["alpha"] = a["alpha"]
    mats.append(q)
PRINT = np.array([m["kind"] == 6 for m in mats]); GLASS = np.array([m["kind"] in (10, 11) for m in mats])


# ------------------------------------------------------------------ GLB
class Glb:
    def __init__(s): s.j = dict(asset=dict(version="2.0", generator="SIDE A / SIDE B web_pack.py"), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[], extensionsUsed=["KHR_mesh_quantization"], extensionsRequired=["KHR_mesh_quantization"]); s.b = bytearray()

    def acc(s, a, ctype, typ, norm=False, target=34962, bounds=False):
        while len(s.b) % 4: s.b.append(0)
        v = dict(buffer=0, byteOffset=len(s.b), byteLength=a.nbytes, target=target)
        if target == 34962: v["byteStride"] = a.strides[0]
        s.b += a.tobytes(); s.j["bufferViews"].append(v); q = dict(bufferView=len(s.j["bufferViews"]) - 1, componentType=ctype, count=len(a), type=typ)
        if norm: q["normalized"] = True
        if bounds: q["min"], q["max"] = a[:, :3].min(0).tolist(), a[:, :3].max(0).tolist()
        s.j["accessors"].append(q); return len(s.j["accessors"]) - 1

    def mesh(s, name, prims, extras, matrix=None):
        """prims: [(material name, arrays)]; positions in metres, z up as in Blender; turned to y up here."""
        lo = np.min([q["p"].reshape(-1, 3).min(0) for _n, q in prims], 0); e = float(np.max([q["p"].reshape(-1, 3).max(0) for _n, q in prims] - lo)) or 1; P_ = []
        for mn, q in prims:
            n = len(q["p"]) * 3; r = np.zeros(n, dtype=[("p", "<u2", 4), ("n", "i1", 4), ("u", "<u2", 2), ("w", "<u2", 2), ("m", "u1", 4), ("d", "u1", 4), ("k", "u1", 4)])
            r["p"][:, :3] = np.round((q["p"].reshape(-1, 3) - lo) / e * 65535); r["n"][:, :3] = np.round(np.clip(q["n"].reshape(-1, 3), -1, 1) * 127); r["u"] = np.round(np.clip(q["u"].reshape(-1, 2), 0, 1) * 65535); r["w"] = np.round(np.clip(q["w"].reshape(-1, 2), 0, 1) * 65535); r["m"] = q["m"].reshape(-1, 4); r["d"][:, :3] = q["d"].reshape(-1, 3); r["k"][:, :3] = q["k"].reshape(-1, 3)
            rv = r.view(np.dtype((np.void, r.dtype.itemsize))).ravel(); _u, first, inv = np.unique(rv, return_index=True, return_inverse=True); u = r[first]; ix = inv.ravel().astype("<u4").reshape(-1, 3); ix = ix[(ix[:, 0] != ix[:, 1]) & (ix[:, 1] != ix[:, 2]) & (ix[:, 0] != ix[:, 2])]; c = lambda f: np.ascontiguousarray(u[f])
            if mn not in [m["name"] for m in s.j["materials"]]: s.j["materials"].append(dict(name=mn, doubleSided=True, **(dict(alphaMode="BLEND") if "glass" in mn else {})))
            P_.append(dict(attributes=dict(POSITION=s.acc(c("p"), 5123, "VEC3", bounds=True), NORMAL=s.acc(c("n"), 5120, "VEC3", True), TEXCOORD_0=s.acc(c("u"), 5123, "VEC2", True), TEXCOORD_1=s.acc(c("w"), 5123, "VEC2", True), _MAT=s.acc(c("m"), 5121, "VEC4"), _LD=s.acc(c("d"), 5121, "VEC4", True), _LN=s.acc(c("k"), 5121, "VEC4", True)), indices=s.acc(ix.ravel(), 5125, "SCALAR", target=34963), material=[m["name"] for m in s.j["materials"]].index(mn))); s.count = getattr(s, "count", 0) + len(ix); s.verts = getattr(s, "verts", 0) + len(u)
        s.j["meshes"].append(dict(name=name, primitives=P_, extras=extras)); f = e / 65535; kid = dict(name=name + "_q", mesh=len(s.j["meshes"]) - 1, translation=lo.tolist(), scale=[f] * 3); s.j["nodes"].append(kid)      # stays z up inside; the page turns the whole house
        if matrix is not None: s.j["nodes"].append(dict(name=name, children=[len(s.j["nodes"]) - 1], matrix=np.array(matrix).T.ravel().tolist()))
        s.j["scenes"][0]["nodes"].append(len(s.j["nodes"]) - 1)

    def save(s, path):
        while len(s.b) % 4: s.b.append(0)
        s.j["buffers"] = [dict(byteLength=len(s.b))]; t = json.dumps(s.j, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4); open(path, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(t) + len(s.b)) + struct.pack("<II", len(t), 0x4E4F534A) + t + struct.pack("<II", len(s.b), 0x004E4942) + bytes(s.b))


tame = lambda e, m: (lambda v: v * np.minimum(1, m / np.maximum(v.max(-1, keepdims=True), 1e-6)))(np.clip(e, 0, None))      # light above the top of the scale keeps its colour
enc = lambda e, m: np.clip(np.round(np.cbrt(tame(e, m) / m) * 255), 0, 255).astype("u1")


def arrays(z, top):
    """One baked part as quantised-to-be arrays."""
    n = len(z["p"]); mat = z["mat"]; uv = z["uv"].astype("f8").copy(); pr = PRINT[mat]; end = uv[..., 0].min(1) > 500; uv[end, :, 0] -= 1000; o = ~pr
    for k in np.unique(mat[pr]): w = mat == k; uv[w] = print_uv(MATS[k], uv[w])
    if o.any():
        po = z["poly"]; ids, inv = np.unique(po, return_inverse=True); mn = np.full((len(ids), 2), 1e9); [np.minimum.at(mn[:, a], np.repeat(inv.ravel(), 3), uv[..., a].ravel()) for a in (0, 1)]; uv[o] -= np.floor(mn[inv.ravel()][o])[:, None]; uv[o] /= 32
    fl = end * 1 + (z["page"] != "") * 2 + (z["wall"] if "wall" in z else np.zeros(n, bool)) * 4 + (np.isin(z["home"], ("01", "02", "16")) if "home" in z else np.zeros(n, bool)) * 16; m = np.stack((mat, np.round(np.clip(z["tint"], 0, 1) * 255), z["zone"], fl), -1).astype("u1")
    return dict(p=z["p"], n=z["n"], u=uv, w=z["uv2"], m=np.repeat(m[:, None], 3, 1), d=enc(z["day"], top[0]), k=enc(z["night"], top[1]))


def tops(z): w = z["page"] == ""; return [round(float(max(np.percentile(z[s][w], 99.7), .02)), 4) if w.any() else 1.0 for s in ("day", "night")]


sel = lambda q, w: {k: v[w] for k, v in q.items()}; parts = {}
for f in sorted(glob.glob(os.path.join(SRC, "part_*.npz"))):
    name = os.path.basename(f)[5:-4]; z = dict(np.load(f)); t = tops(z); q = arrays(z, t); g = Glb(); prims = []
    gl, wl = GLASS[z["mat"]], z["wall"]
    for label, own in ((name, ~wl), ("party_wall", wl)):                           # the party wall stays apart so that the page can take it away
        prims = [("solid_" + (pg or "none"), sel(q, w)) for pg in sorted(set(z["page"].tolist())) if (w := (z["page"] == pg) & ~gl & own).any()] + ([("glass", sel(q, gl & own))] if (gl & own).any() else [])
        if prims: g.mesh(label, prims, dict(top=t))
    g.save(os.path.join(DST, name + ".glb")); parts[name] = dict(triangles=g.count, vertices=g.verts, top=t); say(name, parts[name], os.path.getsize(os.path.join(DST, name + ".glb")) // 1024, "KiB raw")
g = Glb(); mv = []
for q_ in meta["moving"]:
    z = dict(np.load(os.path.join(SRC, f"move_{q_['name']}.npz")))
    if not len(z["p"]): continue
    t = tops(z); I = np.linalg.inv(np.array(q_["stored"])); z["p"] = z["p"] @ I[:3, :3].T + I[:3, 3]; n = z["n"] @ np.linalg.inv(I[:3, :3]); z["n"] = n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9); q = arrays(z, t); w = GLASS[z["mat"]]; pg = z["page"] != ""; prims = [(a, sel(q, b)) for a, b in (("solid_none", ~w & ~pg), ("solid_moving", ~w & pg), ("glass", w)) if b.any()]; g.mesh(q_["name"], prims, dict(top=t), q_["day"]); mv.append({k: q_[k] for k in ("name", "day", "night", "spin", "kind", "door", "sweep", "rest") if k in q_})
g.save(os.path.join(DST, "moving.glb")); parts["moving"] = dict(triangles=g.count, vertices=g.verts); say("moving", parts["moving"])

# ------------------------------------------------------------------ records: 9,800 sleeves as plain boxes, one file for each floor
z = np.load(os.path.join(SRC, "sleeves.npz")); M, sid = z["M"], z["id"]; lib = [meta["sleeve_mesh"][n] for n in meta["sleeves"]]; zc = M[:, 2, 3]; floor = np.where(zc > 2.9, 2, np.where(zc < -.3, 3, 1)); mid = {n: k for k, n in enumerate(MATS)}; index = []


def strip(L_):
    """Front and back get a row of corners 14 mm under the top edge: where sleeves stand close together, the light ends within a finger's breadth."""
    hi = max(v[2] for q in L_ for v in q["p"]); r = []; k = 0; mix = lambda a, b, t: [x + (y - x) * t for x, y in zip(a, b)]
    while k < len(L_):
        q, o = L_[k], L_[k + 1] if k + 1 < len(L_) else None
        if abs(q["n"][1]) < .7 or o is None or o["p"][:2] != [q["p"][0], q["p"][2]] or q["p"][0][2] != q["p"][1][2]: r.append(q); k += 1; continue
        a, b, c, d = ((v, u) for v, u in zip(q["p"] + o["p"][2:], q["uv"] + o["uv"][2:])); t = 1 - .014 / (hi - a[0][2]); e, f = ((mix(x[0], y[0], t), mix(x[1], y[1], t)) for x, y in ((a, d), (b, c)))
        r += [dict(q, p=[v[0] for v in T_], uv=[v[1] for v in T_]) for T_ in ((a, b, f), (a, f, e), (e, f, c), (e, c, d))]; k += 2
    return r


lib = [strip(q) for q in lib]
for fl, name in ((1, "records_shop"), (2, "records_loft"), (3, "records_venue")):
    R = {k: [] for k in ("p", "n", "u", "w", "m", "d", "k")}; t = [round(float(max(np.percentile(z[s][floor == fl], 99.7), .02)), 4) for s in ("day", "night")]
    for s in np.unique(sid[floor == fl]):
        w = np.nonzero((sid == s) & (floor == fl))[0]; L_ = lib[s]; p = np.array([q["p"] for q in L_]); n = np.array([q["n"] for q in L_]); u = np.array([q["uv"] for q in L_], "f8"); mk = np.array([mid.get(q["mat"], 0) for q in L_]); lo, hi = p.reshape(-1, 3).min(0), p.reshape(-1, 3).max(0)
        for k in range(len(L_)):
            if PRINT[mk[k]]: u[k] = print_uv(MATS[mk[k]], u[k])
            else: u[k] = (u[k] - np.floor(u[k].min(0))) / 32
        A = M[w][:, :3, :3]; pw = np.einsum("aij,bcj->abci", A, p) + M[w][:, None, None, :3, 3]; nw = np.einsum("aij,bj->abi", A, n); nw /= np.linalg.norm(nw, axis=-1, keepdims=True); nw = np.repeat(nw[:, :, None], 3, 2)
        h = hi[2] - lo[2]; g_ = (hi[2] - p[..., 2]).round(5); a = min(.35, .35 * h / (.65 * h - .014)); wt = np.select([(g_ < .001)[..., None], (g_ < .02)[..., None]], [np.array((14 / 11, -3 / 11, 0)), np.array((0, 1., 0))], np.array((0, -a, 1 + a)))      # how much each corner takes from the three points of its side
        for key, src, tp in (("d", "day", t[0]), ("k", "night", t[1])):
            L4 = z[src][w]; e = np.where((n[:, 1] > 0)[None, :, None, None], np.einsum("aic,bvi->abvc", L4[:, 3:6], wt), np.einsum("aic,bvi->abvc", L4[:, :3], wt)); e = np.clip(e, 0, L4.max(1)[:, None, None])
            for c, a, s2 in ((6, 0, -1), (7, 0, 1), (8, 2, 1)): e[:, n[:, a] * s2 > .7] = L4[:, None, None, c]      # the spine and the other edges have light of their own
            R[key].append(enc(e, tp).reshape(-1, 3, 3))
        k = len(w); nt = len(L_); R["p"].append(pw.reshape(-1, 3, 3)); R["n"].append(nw.reshape(-1, 3, 3)); R["u"].append(np.broadcast_to(u, (k, nt, 3, 2)).reshape(-1, 3, 2)); R["w"].append(np.zeros((k * nt, 3, 2)))
        m = np.zeros((k, nt, 3, 4), "u1"); m[..., 0] = mk[None, :, None]; m[..., 1] = rnd.integers(40, 216, (k, 1, 1)); m[..., 2] = fl; m[..., 3] = 8 + 4 * z["right"][w][:, None, None]; R["m"].append(m.reshape(-1, 3, 4))
        c = (np.array(((lo + hi) / 2).tolist() + [1.])); [index.append((int(s), fl, *np.round(M[a] @ c, 2)[:3].tolist())) for a in w]
    q = {k: np.concatenate(v) for k, v in R.items()}; g = Glb(); r = (q["m"][:, 0, 3] & 4) > 0; g.mesh(name, [("solid_none", sel(q, ~r))], dict(top=t)); (g.mesh(name + "_wall", [("solid_none", sel(q, r))], dict(top=t)) if r.any() else None); g.save(os.path.join(DST, name + ".glb")); parts[name] = dict(triangles=g.count, vertices=g.verts, top=t); say(name, parts[name], os.path.getsize(os.path.join(DST, name + ".glb")) // 1024, "KiB raw")
a = np.array([(s, f, round(x * 100), round(y * 100), round(zz * 100)) for s, f, x, y, zz in index], "<i2"); open(os.path.join(DST, "records.bin"), "wb").write(a.tobytes()); say("records", len(a))

# ------------------------------------------------------------------ light maps, surroundings, colour
pages = {}
for pg in meta["pages"] + ["ground"]:
    q = {}
    for st in ("day", "night"):
        a = np.load(os.path.join(SRC, f"clean_{pg}_{st}.npy")).astype("f4"); lit = a[a.max(-1) > 1e-4]; t = float(max(np.percentile(lit.max(-1), 99.8), .05)); v = np.cbrt(tame(a, t) / t) * 255 + rnd.random(a.shape) - .5; f = f"light_{pg}_{st}.webp"; q[st] = dict(file=f, top=round(t, 4), bytes=webp(np.clip(np.round(v), 0, 255).astype("u1"), f, 90))
    pages[pg] = q
say("light maps", {k: (v["day"]["bytes"] // 1024, v["night"]["bytes"] // 1024) for k, v in pages.items()}, "KiB")
env = {}
for st in ("day", "night"): a = np.concatenate([np.load(os.path.join(SRC, f"env_{k}_{st}.npy")) for k in look["env"]]); a = np.repeat(np.repeat(a, 1, 0), 1, 1); t = 10.0; v = np.cbrt(np.clip(a, 0, None) / t) * 255; env[st] = dict(file=f"env_{st}.webp", top=t, bytes=webp(np.clip(np.round(v), 0, 255).astype("u1"), f"env_{st}.webp", 84))
c_ = np.load(os.path.join(SRC, "cut.npz")); a = c_["a"]; nl, ch, cw = a.shape[:3]; cols = int(np.ceil(np.sqrt(nl * ch / cw))); rows_ = -(-nl // cols); q = np.zeros((rows_ * ch, cols * cw, 3), "u1")
for k in range(nl): y, x = k // cols * ch, k % cols * cw; q[y:y + ch, x:x + cw, :2] = a[k]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{q.shape[1]}x{q.shape[0]}", "-i", "-", "-c:v", "libwebp", "-lossless", "1", "-pix_fmt", "bgra", os.path.join(DST, "cut.webp")], input=q.tobytes(), check=True); cutj = dict(file="cut.webp", cols=cols, w=cw, h=ch, n=nl, x0=float(c_["x0"]), y0=float(c_["y0"]), cell=float(c_["cell"]), z0=float(c_["z0"]), dz=float(c_["dz"])); say("section fills", os.path.getsize(os.path.join(DST, "cut.webp")) // 1024, "KiB")
lut = np.clip(np.round(np.load(os.path.join(SRC, "lut.npy")) * 255), 0, 255).astype("u1"); q = np.full((*lut.shape[:3], 4), 255, "u1"); q[..., :3] = lut; open(os.path.join(DST, "agx.bin"), "wb").write(q.tobytes())
out = dict(revision=meta["revision"], materials=mats, zones=meta["zones"], pages=pages, prints=prints, env=dict(spots=look["env"], **env), lut=dict(file="agx.bin", n=lut.shape[0], lo=-10, hi=6.5), wb=look["wb"], cameras=look["cameras"], parts=parts, moving=mv, sleeves=meta["sleeves"], ground=meta["ground"], cut=cutj, texel_mm={k: round(1000 / v, 1) for k, v in meta["density"].items()})
json.dump(out, open(os.path.join(DST, "house.json"), "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":")); say("house.json", os.path.getsize(os.path.join(DST, "house.json")) // 1024, "KiB; total", sum(os.path.getsize(os.path.join(DST, f)) for f in os.listdir(DST)) // 1024, "KiB before mesh compression")
