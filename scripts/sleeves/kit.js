// Drawing kit for the SIDE A print atlas. Every sheet is an SVG in a 1000-unit square.
const FONTS = [
  ['Anton', 'anton/Anton-Regular.ttf'], ['Archivo', 'archivo/Archivo[wdth,wght].ttf', '100 900', '62% 125%'], ['Abril', 'abrilfatface/AbrilFatface-Regular.ttf'],
  ['Bowlby', 'bowlbyone/BowlbyOne-Regular.ttf'], ['DMSerif', 'dmserifdisplay/DMSerifDisplay-Regular.ttf'], ['DMSerifI', 'dmserifdisplay/DMSerifDisplay-Italic.ttf'],
  ['Grotesk', 'spacegrotesk/SpaceGrotesk[wght].ttf', '300 700'], ['Mono', 'spacemono/SpaceMono-Regular.ttf'], ['MonoB', 'spacemono/SpaceMono-Bold.ttf'],
  ['Fraunces', 'fraunces/Fraunces[SOFT,WONK,opsz,wght].ttf', '100 900'], ['Jost', 'jost/Jost[wght].ttf', '100 900'],
  ['Limelight', 'limelight/Limelight-Regular.ttf'], ['Dela', 'delagothicone/DelaGothicOne-Regular.ttf'],
  ['Mincho', 'zenoldmincho/ZenOldMincho-Regular.ttf'], ['MinchoB', 'zenoldmincho/ZenOldMincho-Black.ttf'], ['Yomogi', 'yomogi/Yomogi-Regular.ttf'],
  ['Caveat', 'caveat/Caveat[wght].ttf', '400 700'], ['Kaku', 'zenkakugothicnew/ZenKakuGothicNew-Bold.ttf'], ['KakuR', 'zenkakugothicnew/ZenKakuGothicNew-Regular.ttf'],
  ['Unica', 'unicaone/UnicaOne-Regular.ttf'], ['Courier', 'courierprime/CourierPrime-Regular.ttf'], ['CourierB', 'courierprime/CourierPrime-Bold.ttf'], ['Reenie', 'reeniebeanie/ReenieBeanie.ttf'], ['Nanum', 'nanumpenscript/NanumPenScript-Regular.ttf'],
  ['Yuji', 'yujisyuku/YujiSyuku-Regular.ttf'], ['Bevan', 'bevan/Bevan-Regular.ttf'], ['Bodoni', 'bodonimoda/BodoniModa[opsz,wght].ttf', '400 900'], ['PlexC', 'ibmplexsanscondensed/IBMPlexSansCondensed-Regular.ttf'], ['PlexCB', 'ibmplexsanscondensed/IBMPlexSansCondensed-SemiBold.ttf'],
  ['Dot16', 'dotgothic16/DotGothic16-Regular.ttf'], ['Rock', 'rocknrollone/RocknRollOne-Regular.ttf'], ['Chango', 'chango/Chango-Regular.ttf'], ['Monoton', 'monoton/Monoton-Regular.ttf'],
  ['News', 'newsreader/Newsreader[opsz,wght].ttf', '200 800'], ['NewsI', 'newsreader/Newsreader-Italic[opsz,wght].ttf', '200 800'], ['Kaushan', 'kaushanscript/KaushanScript-Regular.ttf']];
const PHOTOS = 'bass kit stylus stairs wheel tiles cup sea ridges windows cloth glasses straps lanterns roof duo lane crossing street doors eggs mats cups shed lantern'.split(' ');
const PHOTOS2 = ['lanterns.jpg', 'swivel.jpg', 'curtain.jpg', 'blocks.jpg', 'blocks_id.png', 'desk.jpg'];                 // the second session, in scripts/sleeves/photos; these win over older pictures of the same name
const IMG = {};
const cx2d = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
let seed = 1;
const srand = s => { seed = s * 7919 + 17; };
const rnd = (a = 1, b) => { seed = (seed * 16807) % 2147483647; const r = seed / 2147483647; return b === undefined ? r * a : a + r * (b - a); };
const pick = a => a[Math.floor(rnd(a.length))];
const rng = n => [...Array(n).keys()];
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
const f1 = v => Math.round(v * 10) / 10;

async function loadKit(root) {
  await Promise.all(FONTS.map(async ([n, p, w, st]) => {
    const f = new FontFace(n, `url("${root}/fonts/${encodeURI(p).replace(/\[/g, '%5B').replace(/\]/g, '%5D')}")`, { weight: w || 'normal', stretch: st || 'normal' });
    await f.load(); document.fonts.add(f);
  }));
  const own = PHOTOS2.map(f => f.split('.')[0]), get = (n, src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => { IMG[n] = i; ok(); }; i.onerror = () => no(new Error('photo ' + n)); i.src = src; });
  await Promise.all([...PHOTOS.filter(n => !own.includes(n)).map(n => get(n, `${root}/photos/${n}.jpg`)), ...PHOTOS2.map((f, i) => get(own[i], `photos/${f}`))]);
}

// type: font is "style|Family", e.g. "900 expanded|Archivo"
const css = (font, size) => { const [st, fam] = font.includes('|') ? font.split('|') : ['', font]; return `${st} ${size}px ${fam}, Kaku`.trim(); };
const width = (s, font, ls = 0) => { cx2d.font = css(font, 200); return cx2d.measureText(s).width / 200 + ls * s.length; };
const widthAt = (s, font, size) => { cx2d.font = css(font, size); return cx2d.measureText(s).width; };      // optical sizes change the width, so measure at the real size
function t(x, y, s, font, size, fill, o = {}) {
  const ls = o.ls || 0;
  if (o.fit) size = Math.min(o.max || 1e4, o.fit / width(s, font, ls));
  const tr = o.rot ? ` transform="rotate(${o.rot} ${f1(x)} ${f1(y)})"` : '';
  return `<text x="${f1(x)}" y="${f1(y)}" style='font:${css(font, f1(size))};letter-spacing:${ls}em;white-space:pre${o.v ? ';writing-mode:vertical-rl' : ''}' fill="${fill}" text-anchor="${o.a || 'start'}"${o.op ? ` opacity="${o.op}"` : ''}${o.stroke ? ` stroke="${o.stroke}" stroke-width="${o.sw || 4}" paint-order="stroke"` : ''}${tr}>${esc(s)}</text>`;
}
const lines = (x, y, arr, font, size, fill, lead = 1.3, o = {}) => arr.map((s, i) => t(x, y + i * size * lead, s, font, size, fill, o)).join('');
const r = (x, y, w, h, fill, o = '') => `<rect x="${f1(x)}" y="${f1(y)}" width="${f1(w)}" height="${f1(h)}" fill="${fill}" ${o}/>`;
const c = (x, y, q, fill, o = '') => `<circle cx="${f1(x)}" cy="${f1(y)}" r="${f1(q)}" fill="${fill}" ${o}/>`;
const ring = (x, y, q, w, col, o = '') => `<circle cx="${f1(x)}" cy="${f1(y)}" r="${f1(q)}" fill="none" stroke="${col}" stroke-width="${w}" ${o}/>`;
const p = (d, fill, o = '') => `<path d="${d}" fill="${fill}" ${o}/>`;
const ln = (d, col, w, o = '') => `<path d="${d}" fill="none" stroke="${col}" stroke-width="${w}" ${o}/>`;
const g = (tr, s, o = '') => `<g transform="${tr}" ${o}>${s}</g>`;
const poly = a => 'M' + a.map(q => f1(q[0]) + ' ' + f1(q[1])).join('L') + 'Z';
const curve = (f, a, b, n = 80) => 'M' + rng(n + 1).map(i => { const x = a + (b - a) * i / n; return f1(x) + ' ' + f1(f(x)); }).join('L');

// photo treatments, all worked out on a canvas so the atlas needs no SVG filters
const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
function photo(n, x, y, w, h, o = {}) {
  const S = o.res || 1.6, W = Math.round(w * S), H = Math.round(h * S), cv = document.createElement('canvas'); cv.width = W; cv.height = H;
  const q = cv.getContext('2d', { willReadFrequently: true }), im = IMG[n], z = o.zoom || 1, k = Math.max(W / im.width, H / im.height) * z;
  if (o.blur) q.filter = `blur(${o.blur * S}px)`;
  q.save(); q.translate(W / 2, H / 2); if (o.turn) q.rotate(o.turn * Math.PI / 180); if (o.flip) q.scale(-1, 1);
  q.drawImage(im, -im.width * k * (o.cx ?? .5) - (z > 1 || o.turn ? 0 : 0), -im.height * k * (o.cy ?? .5), im.width * k, im.height * k); q.restore(); q.filter = 'none';
  const d = q.getImageData(0, 0, W, H), a = d.data, A = hex(o.dark || '#111111'), B = hex(o.light || '#f4efe4'), M = o.mid && hex(o.mid);
  const lo = o.lo ?? .04, hi = o.hi ?? .92, gm = o.gamma || 1, gr = o.grain ?? .05;
  for (let i = 0; i < a.length; i += 4) {
    let v = (a[i] / 255 - lo) / (hi - lo); v = Math.pow(Math.min(1, Math.max(0, v)), gm);
    if (o.steep) v = 1 / (1 + Math.exp(-(v - (o.cut ?? .5)) * o.steep));
    v = Math.min(1, Math.max(0, v + (rnd() - .5) * gr * 2)); if (o.inv) v = 1 - v;
    for (let j = 0; j < 3; j++) a[i + j] = M ? (v < .5 ? A[j] + (M[j] - A[j]) * v * 2 : M[j] + (B[j] - M[j]) * (v - .5) * 2) : A[j] + (B[j] - A[j]) * v;
    a[i + 3] = 255;
  }
  q.putImageData(d, 0, 0);
  return `<image x="${x}" y="${y}" width="${w}" height="${h}" href="${cv.toDataURL('image/jpeg', .93)}" ${o.attr || ''}/>`;
}
function halftone(n, x, y, w, h, o = {}) {                       // real dot screen at an angle, one ink on whatever is below
  const S = 1.6, W = Math.round(w * S), H = Math.round(h * S), cv = document.createElement('canvas'); cv.width = 260; cv.height = Math.round(260 * h / w);
  const q = cv.getContext('2d', { willReadFrequently: true }), im = IMG[n], k = Math.max(cv.width / im.width, cv.height / im.height) * (o.zoom || 1);
  q.drawImage(im, cv.width / 2 - im.width * k * (o.cx ?? .5), cv.height / 2 - im.height * k * (o.cy ?? .5), im.width * k, im.height * k);
  const a = q.getImageData(0, 0, cv.width, cv.height).data, out = document.createElement('canvas'); out.width = W; out.height = H; const u = out.getContext('2d'); u.fillStyle = o.ink || '#111';
  const st = (o.pitch || 11) * S, an = (o.angle ?? 45) * Math.PI / 180, R = Math.hypot(W, H) / 2, ca = Math.cos(an), sa = Math.sin(an);
  for (let i = -R; i < R; i += st) for (let j = -R; j < R; j += st) {
    const X = W / 2 + i * ca - j * sa, Y = H / 2 + i * sa + j * ca; if (X < -st || Y < -st || X > W + st || Y > H + st) continue;
    const sx = Math.min(cv.width - 1, Math.max(0, Math.floor(X / W * cv.width))), sy = Math.min(cv.height - 1, Math.max(0, Math.floor(Y / H * cv.height)));
    let v = 1 - Math.min(1, Math.max(0, (a[(sy * cv.width + sx) * 4] / 255 - (o.lo ?? .05)) / ((o.hi ?? .8) - (o.lo ?? .05)))); if (o.inv) v = 1 - v;
    const q2 = st * .74 * Math.sqrt(v); if (q2 > .5) { u.beginPath(); u.arc(X, Y, q2, 0, 7); u.fill(); }
  }
  return `<image x="${x}" y="${y}" width="${w}" height="${h}" href="${out.toDataURL('image/png')}"/>`;
}
let nid = 0;
const clip = (shape, s) => { const i = 'k' + (++nid); return `<clipPath id="${i}">${shape}</clipPath><g clip-path="url(#${i})">${s}</g>`; };
const grad = (stops, o = {}) => { const i = 'g' + (++nid), T = o.radial ? 'radialGradient' : 'linearGradient'; return [`<${T} id="${i}" ${o.at || (o.radial ? '' : 'x1="0" y1="0" x2="0" y2="1"')}>${stops.map(([q, col, op]) => `<stop offset="${q}" stop-color="${col}" stop-opacity="${op ?? 1}"/>`).join('')}</${T}>`, `url(#${i})`]; };
const arcText = (x, y, q, s, font, size, fill, o = {}) => { const i = 'a' + (++nid), sw = o.under ? 0 : 1; return `<path id="${i}" d="M${x - q} ${y}A${q} ${q} 0 0 ${sw} ${x + q} ${y}" fill="none"/><text style='font:${css(font, size)};letter-spacing:${o.ls || 0}em' fill="${fill}" text-anchor="middle"><textPath href="#${i}" startOffset="50%">${esc(s)}</textPath></text>`; };
const obi = (col, ink, jp, sub, cat, o = {}) => {               // paper band as on Japanese pressings
  const w = o.w || 168, x = o.right ? 1000 - w : 0, m = x + w / 2;
  return r(x, 0, w, 1000, col) + r(x + (o.right ? -2 : w), 0, 2, 1000, '#0003') + `<g>${t(m + 8, 58, jp, 'MinchoB', Math.min(74, 640 / jp.length), ink, { v: 1 })}</g>` + `${t(x + 34, 62, sub, 'Kaku', 19, ink, { v: 1 })}`
    + r(x + 20, 838, w - 40, 2, ink) + t(m, 872, cat, 'Mono', 20, ink, { a: 'middle' }) + t(m, 908, '¥2,800', 'Archivo', 28, ink, { a: 'middle' }) + t(m, 936, '（税込）', 'Kaku', 17, ink, { a: 'middle' }) + t(m, 966, 'STEREO 33⅓', 'Kaku', 15, ink, { a: 'middle' });
};
