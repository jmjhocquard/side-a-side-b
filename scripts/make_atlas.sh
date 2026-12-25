#!/usr/bin/env bash
# Prints every flat thing in the shop from scripts/sleeves with headless Chrome and installs the result in blender/textures:
#   side_a_atlas.png     8192 x 8192   60 sleeves, 8 posters, window labels, inner sleeve, 13 seven-inch company bags and labels, cards, menu, flyers
#   side_a_atlas_b.png   4096 x 4096   120 spines, 15 centre labels
#   side_a_atlas_c.png   4096 x 7680   120 reverse sides
#   atlas_map.json       where everything is, read by sheet_uv() in sidea_lib.py
#   heroes/, heroes.json 12 releases with their own front, back, spine, inner sleeve and centre label
# Everything is made and checked in a staging folder first; blender/textures is only touched when the whole set is good.
#   bash scripts/make_atlas.sh            build, check, install
#   STAGE=/some/folder bash scripts/make_atlas.sh --check     build and check only, and keep the folder
# Needs node 22 or newer, Chrome and ffmpeg. CHROME=/path/to/chrome overrides the browser, JOBS=n the number of pages printed at once (default 2).
set -euo pipefail
cd "$(dirname "$0")/.."; ROOT=$(pwd -W 2>/dev/null || pwd); KEEP=${STAGE:-}; T=${STAGE:-$(mktemp -d)}; mkdir -p "$T"; W=$(cygpath -m "$T" 2>/dev/null || echo "$T")
[ -n "$KEEP" ] || trap 'rm -rf "$T"' EXIT
command -v node >/dev/null && command -v ffmpeg >/dev/null || { echo "node and ffmpeg are needed"; exit 1; }
U="file:///${ROOT#/}/scripts/sleeves/sheet.html"; mkdir -p "$T/out/heroes"
cat > "$T/jobs.json" <<J
[{"url":"$U?map=1","pre":"$W/out/atlas_map.json"},{"url":"$U?map=heroes","pre":"$W/out/heroes.json"},
{"url":"$U?sheet=a&x=0&y=0","w":4096,"h":4096,"png":"$W/a0.png"},{"url":"$U?sheet=a&x=4096&y=0","w":4096,"h":4096,"png":"$W/a1.png"},
{"url":"$U?sheet=a&x=0&y=4096","w":4096,"h":4096,"png":"$W/a2.png"},{"url":"$U?sheet=a&x=4096&y=4096","w":4096,"h":4096,"png":"$W/a3.png"},
{"url":"$U?sheet=b","w":4096,"h":4096,"png":"$W/b.png"},{"url":"$U?sheet=c&h=7680","w":4096,"h":7680,"png":"$W/c.png"}]
J
node scripts/sleeves/shot.mjs "$W/chrome" "$W/jobs.json"
node -e 'const fs=require("fs"),[,W,U]=process.argv,H=JSON.parse(fs.readFileSync(W+"/out/heroes.json","utf8")).heroes;fs.writeFileSync(W+"/jobs2.json",JSON.stringify(H.map(h=>({url:U+"?hero="+h.slug,w:4096,h:3138,png:W+"/h_"+h.slug+".png"}))));fs.writeFileSync(W+"/slugs",H.map(h=>h.slug).join("\n")+"\n")' "$W" "$U"
node scripts/sleeves/shot.mjs "$W/chrome" "$W/jobs2.json"
FF="ffmpeg -v error -nostdin -y"
$FF -i "$W/a0.png" -i "$W/a1.png" -i "$W/a2.png" -i "$W/a3.png" -filter_complex "[0][1]hstack[a];[2][3]hstack[b];[a][b]vstack,format=rgb24" -frames:v 1 "$W/out/side_a_atlas.png"
$FF -i "$W/b.png" -vf format=rgb24 -frames:v 1 "$W/out/side_a_atlas_b.png"; $FF -i "$W/c.png" -vf format=rgb24 -frames:v 1 "$W/out/side_a_atlas_c.png"
while read -r s; do O="$W/out/heroes/$s"; J="-frames:v 1 -q:v 2 -pix_fmt yuvj444p"
  $FF -i "$W/h_$s.png" -filter_complex "[0]split=5[a][b][c][d][e];[a]crop=2048:2048:0:0[f];[b]crop=2048:2048:2048:0[k];[c]crop=1024:1024:0:2048[i];[d]crop=1024:1024:1024:2048[l];[e]crop=4096:66:0:3072[s]" \
    -map "[f]" $J "${O}_front.jpg" -map "[k]" $J "${O}_back.jpg" -map "[i]" $J "${O}_inner.jpg" -map "[l]" $J "${O}_label.jpg" -map "[s]" $J "${O}_spine.jpg"; done < "$T/slugs"
# the check: numbers, sizes, rectangles inside their sheet, no empty print, every hero part there
node - "$W/out" <<'C'
const fs = require('fs'), { execFileSync } = require('child_process'), O = process.argv[2], bad = [], M = JSON.parse(fs.readFileSync(O + '/atlas_map.json', 'utf8')), H = JSON.parse(fs.readFileSync(O + '/heroes.json', 'utf8')).heroes;
const want = (n, a, b) => { if (a !== b) bad.push(`${n}: ${a}, expected ${b}`); }, size = f => execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', O + '/' + f]).toString().trim();
want('sleeves', M.sleeves.length, 60); want('titles', M.art.length, 120); want('spines', M.b.spines.length, 120); want('backs', M.c.backs.length, 120); want('company', M.company.length, 13); want('companies', M.companies.length, 13); want('labels', M.b.labels.length, 15); want('posters', M.posters.length, 8); want('cards', M.cards.length, 15); want('flyers', M.flyers.length, 3); want('window', M.window.length, 2); want('heroes', H.length, 12); want('labels45', (M.labels45 || []).length, 13); want('yen', (M.yen || []).length, 60); want('sticker', (M.sticker || []).length, 60);
(M.yen || []).forEach((v, i) => { if (!Number.isInteger(v) || v < 1200 || v > 6800) bad.push(`yen ${i}: ${v}`); }); (M.sticker || []).forEach((v, i) => { if (!['tl', 'tr', 'bl', 'br'].includes(v)) bad.push(`sticker ${i}: ${v}`); });
const flat = [...M.sleeves, ...M.posters, ...M.window, ...M.inner, ...M.company, ...M.labels45, ...M.cards, M.menu, ...M.flyers]; flat.forEach((a, i) => flat.slice(i + 1).forEach((b, j) => { if (Math.min(a[0] + a[2], b[0] + b[2]) - Math.max(a[0], b[0]) > 1 && Math.min(a[1] + a[3], b[1] + b[3]) - Math.max(a[1], b[1]) > 1) bad.push(`sheet a: print ${i} and print ${i + 1 + j} overlap`); }));
want('sheet a', size('side_a_atlas.png'), '8192,8192'); want('sheet b', size('side_a_atlas_b.png'), '4096,4096'); want('sheet c', size('side_a_atlas_c.png'), '4096,7680');
const look = (f, w, h, L, n) => { const k = 8, a = execFileSync('ffmpeg', ['-v', 'error', '-i', O + '/' + f, '-vf', `scale=${w / k}:${h / k}:flags=neighbor,format=gray`, '-f', 'rawvideo', '-'], { maxBuffer: 1 << 28 }); L.forEach((r, i) => { const [x, y, rw, rh] = r; if (x < 0 || y < 0 || x + rw > w || y + rh > h) bad.push(`${n} ${i} leaves the sheet`); let s = 0, q = 0, m = 0; for (let v = Math.ceil(y / k); v < (y + rh) / k - 1; v++) for (let u = Math.ceil(x / k); u < (x + rw) / k - 1; u++) { const z = a[v * w / k + u]; s += z; q += z * z; m++; } if (m > 8 && Math.sqrt(Math.max(0, q / m - (s / m) ** 2)) < .6) bad.push(`${n} ${i} looks empty`); }); };
look('side_a_atlas.png', 8192, 8192, flat, 'sheet a'); look('side_a_atlas_b.png', 4096, 4096, [...M.b.spines, ...M.b.labels], 'sheet b'); look('side_a_atlas_c.png', 4096, 7680, M.c.backs, 'sheet c');
for (const h of H) { want(h.slug, M.art[h.i].title, h.title); for (const [p, s] of [['front', '2048,2048'], ['back', '2048,2048'], ['inner', '1024,1024'], ['centre', '1024,1024'], ['spine', '4096,66']]) { if (!fs.existsSync(O + '/heroes/' + h[p])) bad.push('missing ' + h[p]); else want(h[p], size('heroes/' + h[p]), s); } }
if (bad.length) { console.error('NOT INSTALLED\n' + bad.join('\n')); process.exit(1); } console.log('CHECK ok: 60 sleeves, 120 titles, 13 bags and singles, 15 labels, 12 heroes');
C
[ "${1:-}" = "--check" ] && { echo "kept in $W/out"; exit 0; }
D=blender/textures; rm -rf "$D/.new"; cp -r "$T/out" "$D/.new"; rm -rf "$D/.old"; [ -d "$D/heroes" ] && mv "$D/heroes" "$D/.old"
mv "$D/.new/heroes" "$D/heroes"; mv -f "$D/.new/heroes.json" "$D/.new/side_a_atlas.png" "$D/.new/side_a_atlas_b.png" "$D/.new/side_a_atlas_c.png" "$D/.new/atlas_map.json" "$D/"; rm -rf "$D/.new" "$D/.old"; ls -la "$D"
