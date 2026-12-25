// Print shop: every canvas here is a plate, a sheet of paper or an ink film. Faults belong to the process that makes them.
let RS = 1.25;                                                    // raster pixels per unit; a sleeve is 1000 units (315 mm) wide. Heroes print at 2.048
const mk = (w, h) => { const k = document.createElement('canvas'); k.width = Math.round(w * RS); k.height = Math.round(h * RS); return k; };
const cv = (fn, w = 1000, h = 1000) => { const k = mk(w, h), x = k.getContext('2d', { willReadFrequently: true }); x.scale(RS, RS); x.lineCap = x.lineJoin = 'round'; fn(x); return k; };
const img = (k, x = 0, y = 0, w = 1000, h = 1000, q = .94) => `<image x="${x}" y="${y}" width="${w}" height="${h}" preserveAspectRatio="none" href="${q ? k.toDataURL('image/jpeg', q) : k.toDataURL()}"/>`;
const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, mix = (a, b, k) => a + (b - a) * k, sst = (a, b, v) => { v = clamp((v - a) / (b - a)); return v * v * (3 - 2 * v); };
const TAU = Math.PI * 2, rad = d => d * Math.PI / 180;

// ---- noise: smooth lattices, made once per seed
const _lat = {}, _fib = {};
let SHEET_NO = 1;                                                 // which sleeve is on the press: paper and ink faults follow it, so no two sleeves share a speck
const nextSheet = n => { SHEET_NO = n; for (const m of [_lat, _fib]) for (const k in m) delete m[k]; };
function noise(sd, sx, sy = sx) {                                 // value noise 0..1 with cells of sx by sy units
  const L = _lat[sd] || (_lat[sd] = (() => { let q = sd * 7919 + 13; const a = new Float32Array(65536); for (let i = 0; i < 65536; i++) { q = (q * 16807) % 2147483647; a[i] = q / 2147483647; } return a; })());
  return (x, y) => { x = x / sx + 700; y = y / sy + 700; const X = Math.floor(x), Y = Math.floor(y); let u = x - X, v = y - Y; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); const a = X & 255, b = (X + 1) & 255, c0 = (Y & 255) << 8, d = ((Y + 1) & 255) << 8; return (L[c0 + a] * (1 - u) + L[c0 + b] * u) * (1 - v) + (L[d + a] * (1 - u) + L[d + b] * u) * v; };
}
const fbm = (sd, s, n = 4) => { const q = rng(n).map(i => noise(sd + i, s / 2 ** i)); return (x, y) => { let v = 0, a = .5, t = 0; for (const f of q) { v += f(x, y) * a; t += a; a *= .5; } return v / t; }; };

// ---- text and strokes on a plate
function tx(x, s, X, Y, font, size, o = {}) {
  x.save(); x.textAlign = o.a || 'left'; x.textBaseline = o.b || 'alphabetic'; const ls = o.ls || 0;
  if (o.fit) { x.letterSpacing = ls * 100 + 'px'; x.font = css(font, 100); size = Math.min(o.max || 1e4, o.fit / x.measureText(s).width * 100); }
  x.font = css(font, size); x.letterSpacing = ls * size + 'px'; x.translate(X, Y); if (o.rot) x.rotate(rad(o.rot)); if (o.sx || o.sy || o.skew) x.transform(o.sx || 1, 0, o.skew || 0, o.sy || 1, 0, 0);
  if (o.f) x.fillStyle = o.f; if (o.stroke) { x.lineWidth = o.stroke; x.strokeStyle = o.sc || x.fillStyle; x.strokeText(s, 0, 0); } if (!o.hollow) x.fillText(s, 0, 0); x.restore(); return size;
}
const tw = (x, s, font, size, ls = 0) => { x.save(); x.font = css(font, size); x.letterSpacing = ls * size + 'px'; const w = x.measureText(s).width; x.restore(); return w; };
function smooth(P, n = 14) {                                      // Catmull-Rom through points [x, y, width]
  const out = []; for (let i = 0; i < P.length - 1; i++) { const a = P[Math.max(0, i - 1)], b = P[i], c1 = P[i + 1], d = P[Math.min(P.length - 1, i + 2)]; for (let k = 0; k < n; k++) { const q = k / n, q2 = q * q, q3 = q2 * q; out.push(b.map((_, j) => .5 * (2 * b[j] + (c1[j] - a[j]) * q + (2 * a[j] - 5 * b[j] + 4 * c1[j] - d[j]) * q2 + (3 * b[j] - a[j] - 3 * c1[j] + d[j]) * q3))); } } out.push(P[P.length - 1]); return out;
}
function gouge(x, x0, y0, x1, y1, w, bend = 0) {                   // one cut of a V tool: enters fine, widens, leaves fine
  const dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L, mx = (x0 + x1) / 2 + nx * bend, my = (y0 + y1) / 2 + ny * bend;
  x.beginPath(); x.moveTo(x0, y0); x.quadraticCurveTo(mx + nx * w, my + ny * w, x1, y1); x.quadraticCurveTo(mx - nx * w, my - ny * w, x0, y0); x.fill();
}
const fillP = (x, P, close = 1) => { x.beginPath(); P.forEach((q, i) => i ? x.lineTo(q[0], q[1]) : x.moveTo(q[0], q[1])); if (close) x.closePath(); x.fill(); };
const blob = (x, cx, cy, a, b, rot = 0) => { x.beginPath(); x.ellipse(cx, cy, a, b, rad(rot), 0, TAU); x.fill(); };

// ---- paper: colour and a relief that ink has to sit on
function fibres(sd, n, l0, l1, w = .55, bend = .5) {               // n short hairs lying any way they like, some darker and some lighter than the pulp; -1 .. 1
  const key = [sd, n, l0, l1, w, RS].join(), F = _fib[key] || (_fib[key] = (() => { const k = mk(1000, 1000), x = k.getContext('2d', { willReadFrequently: true }), W = k.width, keep = seed; srand(sd + 31); rng(9).forEach(() => rnd()); x.scale(RS, RS); x.fillStyle = '#808080'; x.fillRect(0, 0, 1000, 1000); x.lineCap = 'round'; for (let i = 0; i < n; i++) { const X = rnd(-5, 1005), Y = rnd(-5, 1005), a = rnd(TAU), l = rnd(l0, l1), b = a + rnd(-bend, bend); x.strokeStyle = (rnd() < .56 ? 'rgba(0,0,0,' : 'rgba(255,255,255,') + rnd(.16, .62).toFixed(2) + ')'; x.lineWidth = w * rnd(.6, 1.5); x.beginPath(); x.moveTo(X, Y); x.quadraticCurveTo(X + Math.cos(a) * l / 2, Y + Math.sin(a) * l / 2, X + Math.cos(b) * l, Y + Math.sin(b) * l); x.stroke(); } seed = keep; const d = x.getImageData(0, 0, W, W).data, v = new Int8Array(W * W); for (let i = 0; i < v.length; i++) v[i] = clamp(d[i * 4] - 128, -127, 127); return [v, W]; })());
  const [v, W] = F; return (x, y) => v[Math.min(W - 1, Math.max(0, Math.floor(y * RS + .5))) * W + Math.min(W - 1, Math.max(0, Math.floor(x * RS + .5)))] / 127;
}
const PAPER = {
  coated: () => () => 1,
  uncoated: sd => { const a = noise(sd, 3), b = fbm(sd + 5, 90, 3); return (x, y) => .985 + .022 * a(x, y) + .025 * (b(x, y) - .5); },
  washi: sd => { const a = noise(sd, 60, 3), b = noise(sd + 2, 3, 46), c0 = fbm(sd + 5, 120, 4); return (x, y) => { const f = a(x + y * .3, y), g0 = b(x, y + x * .2); return .975 + .03 * c0(x, y) - (f > .86 ? (f - .86) * .35 : 0) - (g0 > .88 ? (g0 - .88) * .3 : 0); }; },
  kraft: sd => { const a = fibres(sd, 15000, 3, 10), b = noise(sd + 1, 2.3), c0 = fbm(sd + 5, 46, 3), l = fbm(sd + 9, 300, 2); return (x, y) => .955 + .17 * a(x, y) + .035 * (b(x, y) - .5) + .06 * (c0(x, y) - .5) + .035 * (l(x, y) - .5); },
  chip: sd => { const a = fibres(sd, 7000, 2, 7, .7), b = noise(sd + 1, 1.8), c0 = fbm(sd + 5, 24, 3), d = noise(sd + 8, 3.4); return (x, y) => { const q = d(x, y); return .95 + .13 * a(x, y) + .05 * (b(x, y) - .5) + .035 * (c0(x, y) - .5) - (q > .95 ? (q - .95) * 5 : 0) + (q < .04 ? (.04 - q) * 3 : 0); }; },              // recycled board: flecks of whatever it was before
  sugar: sd => { const a = fibres(sd, 9000, 5, 16, .8, 1.2), b = noise(sd + 1, 2), c0 = fbm(sd + 5, 11, 3), d = noise(sd + 8, 2.6); return (x, y) => { const q = d(x, y); return .955 + .14 * a(x, y) + .075 * (b(x, y) - .5) + .10 * (c0(x, y) - .5) - (q > .965 ? .16 : 0); }; },                                                                                      // coarse school paper, dyed in the pulp
  news: sd => { const a = fibres(sd, 5200, 2, 6, .45), b = noise(sd + 1, 1.7), c0 = fbm(sd + 5, 6, 3), d = noise(sd + 8, 2.1), l = fbm(sd + 11, 260, 2); return (x, y) => .965 + .10 * a(x, y) + .04 * (b(x, y) - .5) + .06 * (c0(x, y) - .5) + .05 * (l(x, y) - .5) - (d(x, y) > .985 ? .14 : 0); },
  board: sd => { const a = noise(sd, 5), b = noise(sd + 1, 3), c0 = fbm(sd + 5, 60, 4), d = noise(sd + 8, 5, 4); return (x, y) => { const q = d(x, y); return .95 + .05 * (a(x, y) - .5) + .06 * (b(x, y) - .5) + .05 * (c0(x, y) - .5) - (q > .93 ? (q - .93) * 3 : 0) + (q < .05 ? (.05 - q) * 2.2 : 0); }; } };

// ---- how each process lays ink: gets coverage c, blurred coverage e (for edges) and the place; gives the film of ink left on paper
const LAY = {
  offset: () => c => c,
  silk: sd => { const b = fbm(sd + 1, 130, 2); return (c, e, x, y) => c * (.955 + .045 * b(x, y)); },
  worn: sd => { const a = noise(sd, 1.6), d = fbm(sd + 2, 90, 3); return (c, e, x, y) => c * (a(x, y) > 1.04 - .12 * d(x, y) ? .25 : 1) * (.94 + .06 * d(y, x)); },                              // a tired screen: pinholes where the stencil has gone
  letter: sd => { const a = fbm(sd, 22, 3), b = noise(sd + 3, 2); return (c, e, x, y) => { const rim = clamp((1 - e) * 2.2); return c * clamp(.80 + .2 * rim + .16 * (a(x, y) - .5) - (b(x, y) > .9 ? .22 * (1 - rim) : 0)); }; },
  lino: sd => { const a = fbm(sd, 30, 3), b = noise(sd + 3, 2.2), d = noise(sd + 7, 7); return (c, e, x, y) => { const m = a(x, y), s = b(x, y); return c * clamp(.93 + .30 * (m - .5) - (s > .78 && d(x, y) > .55 ? (s - .78) * 3.4 : 0)); }; },
  wood: sd => { const a = noise(sd, 240, 3), b = noise(sd + 3, 2.4), d = fbm(sd + 7, 60, 2); return (c, e, x, y) => { const s = a(x + 14 * d(x, y), y + 10 * d(x, y)); return c * clamp(1 - (s > .72 ? (s - .72) * 1.9 : 0) - (b(x, y) > .82 ? .3 : 0) + .1 * (d(x, y) - .5)); }; },
  riso: sd => { const a = noise(sd, 1.5), b = fbm(sd + 3, 160, 2), l = noise(sd + 6, 900, 30); return (c, e, x, y) => c * clamp(.74 + .36 * a(x, y) + .22 * (b(x, y) - .5) + .10 * (l(x, y) - .5)); },
  stamp: sd => { const a = fbm(sd, 70, 3), b = noise(sd + 3, 2.6); return (c, e, x, y) => { const rim = clamp((1 - e) * 2); return c * clamp((a(x, y) - .30) * 2.6 + .25 * rim) * (b(x, y) > .72 ? .45 : 1); }; },
  dab: sd => { const a = fbm(sd, 60, 3), b = noise(sd + 3, 2.6); return (c, e, x, y) => c * clamp((a(x, y) - .16) * 2.8 + .3 * clamp((1 - e) * 2)) * (b(x, y) > .80 ? .6 : 1); },                                                   // a rubber stamp by somebody who re-inks the pad
  brush: sd => { const a = noise(sd, 90, 3), b = fbm(sd + 2, 40, 2); return (c, e, x, y) => c * clamp(.95 + .024 * (a(x, y) - .5) + .06 * (b(y, x) - .5)); },
  pencil: sd => { const a = noise(sd, 1.7), b = noise(sd + 1, 3.2); return (c, e, x, y) => c * clamp((a(x, y) * .6 + b(x, y) * .5) * 1.9 - .38); } };
const OPAQUE = { silk: .96, worn: .96, brush: .97 };

function press(paper, plates, o = {}) {                           // plates: { k: canvas, ink, how, dx, dy, rot, op, over }
  const w = o.w || 1000, h = o.h || 1000, W = Math.round(w * RS), H = Math.round(h * RS), out = document.createElement('canvas'); out.width = W; out.height = H;
  const q = out.getContext('2d'), D = q.createImageData(W, H), d = D.data, P = hex(paper.col), tex = PAPER[paper.kind || 'uncoated'](paper.seed || SHEET_NO + 700), shade = paper.shade, base = paper.k && paper.k.getContext('2d').getImageData(0, 0, W, H).data;
  for (let y = 0, i = 0; y < H; y++) for (let x = 0; x < W; x++, i += 4) { const s = tex(x / RS, y / RS) * (shade ? shade(x / RS, y / RS) : 1); if (base) { d[i] = base[i] * s; d[i + 1] = base[i + 1] * s; d[i + 2] = base[i + 2] * s; } else { d[i] = P[0] * s; d[i + 1] = P[1] * s; d[i + 2] = P[2] * s; } d[i + 3] = 255; }
  plates.forEach((pl, n) => {
    const need = ['letter', 'stamp', 'dab'].includes(pl.how), t0 = document.createElement('canvas'); t0.width = W; t0.height = H; const u = t0.getContext('2d', { willReadFrequently: true });
    u.translate(W / 2 + (pl.dx || 0) * RS, H / 2 + (pl.dy || 0) * RS); u.rotate(rad(pl.rot || 0)); { const m = pl.bleed ? Math.ceil(Math.max(Math.abs(pl.dx || 0), Math.abs(pl.dy || 0)) * RS + 1) : 0; if (m) { u.drawImage(pl.k, 0, 0, W, H, -W / 2 - m, -H / 2 - m, W + 2 * m, H + 2 * m); } else u.drawImage(pl.k, -W / 2, -H / 2, W, H); } u.setTransform(1, 0, 0, 1, 0, 0); const A = u.getImageData(0, 0, W, H).data;
    let E = null; if (need) { const b = document.createElement('canvas'); b.width = W; b.height = H; const v = b.getContext('2d', { willReadFrequently: true }); v.filter = `blur(${2.4 * RS}px)`; v.drawImage(t0, 0, 0); E = v.getImageData(0, 0, W, H).data; }
    const I = hex(pl.ink), lay = LAY[pl.how || 'offset']((pl.seed || 2000 + (paper.seed || SHEET_NO) * 131 + SHEET_NO * 7) + n * 17), op = pl.op ?? 1, cover = pl.over ?? OPAQUE[pl.how] ?? 0, film = pl.film;
    for (let y = 0, i = 0; y < H; y++) for (let x = 0; x < W; x++, i += 4) { const a = A[i + 3]; if (!a) continue; const X = x / RS, Y = y / RS; let c = lay(a / 255, E ? E[i + 3] / 255 : 1, X, Y) * op; if (film) c *= film(X, Y); if (c <= 0) continue;
      for (let j = 0; j < 3; j++) { const p0 = d[i + j], m = p0 * (1 - c * (1 - I[j] / 255)); d[i + j] = cover ? mix(m, mix(p0, I[j], c), cover) : m; } }
  });
  q.putImageData(D, 0, 0); return out;
}

// ---- photographs as tone: 0 black .. 1 white
function tone(n, o = {}) {
  const w = o.w || 1000, h = o.h || 1000, k = mk(w, h), W = k.width, H = k.height, q = k.getContext('2d', { willReadFrequently: true }), im = typeof n === 'string' ? IMG[n] : n, z = o.zoom || 1, s = Math.max(W / im.width, H / im.height) * z;
  if (o.blur) q.filter = `blur(${o.blur * RS}px)`; q.translate(W / 2, H / 2); if (o.turn) q.rotate(rad(o.turn)); if (o.flip) q.scale(-1, 1); q.drawImage(im, -im.width * s * (o.cx ?? .5), -im.height * s * (o.cy ?? .5), im.width * s, im.height * s);
  const a = q.getImageData(0, 0, W, H).data, v = new Float32Array(W * H), lo = o.lo ?? .03, hi = o.hi ?? .95, gm = o.gamma || 1; let gr = null; if (o.grain) { const g1 = noise(o.seed || 9, 1.5), g2 = noise((o.seed || 9) + 1, 2.6); gr = (x, y) => (g1(x, y) * .6 + g2(x, y) * .4 - .5) * o.grain; }
  for (let i = 0; i < v.length; i++) { let t0 = (a[i * 4] * .3 + a[i * 4 + 1] * .59 + a[i * 4 + 2] * .11) / 255; t0 = Math.pow(clamp((t0 - lo) / (hi - lo)), gm); if (o.steep) t0 = 1 / (1 + Math.exp(-(t0 - (o.cut ?? .5)) * o.steep)); if (gr) t0 += gr(i % W / RS, Math.floor(i / W) / RS) * (1 - Math.abs(t0 - .45) * .9); v[i] = clamp(t0); }
  return { W, H, w, h, v };
}
const plateOf = (T, f) => { const k = document.createElement('canvas'); k.width = T.W; k.height = T.H; const q = k.getContext('2d'), D = q.createImageData(T.W, T.H); for (let i = 0; i < T.v.length; i++) D.data[i * 4 + 3] = 255 * clamp(f(T.v[i], i % T.W / RS, Math.floor(i / T.W) / RS)); q.putImageData(D, 0, 0); return k; };
function screenOf(T, pitch, ang, f = v => 1 - v) {                 // a real round-dot screen from a tone
  const c0 = Math.cos(rad(ang)), s0 = Math.sin(rad(ang)), w = TAU / pitch, aa = 1.1 / (pitch * RS) * 3.2;
  return plateOf(T, (v, x, y) => { const u = (x * c0 + y * s0) * w, k = (-x * s0 + y * c0) * w, th = .5 - (Math.cos(u) + Math.cos(k)) * .25; return (f(v, x, y) - th) / aa + .5; });
}
const lay = (...ks) => cv(x => { x.setTransform(1, 0, 0, 1, 0, 0); ks.forEach(k => x.drawImage(k, 0, 0)); });

// ---- photocopier: each generation blurs, gains contrast and picks up dirt
function xerox(k, gens = 1, o = {}) {
  const W = k.width, H = k.height; let cur = k;
  for (let n = 0; n < gens; n++) {
    const b = document.createElement('canvas'); b.width = W; b.height = H; const q = b.getContext('2d', { willReadFrequently: true }); q.fillStyle = '#fff'; q.fillRect(0, 0, W, H); q.filter = `blur(${(o.blur || .8) * RS}px)`; const s = 1 + (o.grow || 0) * .004; q.translate(W / 2, H / 2); q.rotate(rad((o.turn || 0) * (n % 2 ? -1 : 1))); q.scale(s, s); q.drawImage(cur, -W / 2, -H / 2); q.setTransform(1, 0, 0, 1, 0, 0);
    const D = q.getImageData(0, 0, W, H), d = D.data, a = noise(60 + n, 1.6), c0 = fbm(70 + n, 120, 3), e = noise(80 + n, 2.4), str = noise(90 + n, 5, 900);
    for (let i = 0; i < d.length; i += 4) { const x = (i / 4 % W) / RS, y = Math.floor(i / 4 / W) / RS; let v = d[i] / 255 + (a(x, y) - .5) * (o.rough || .34) + (c0(x, y) - .5) * (o.uneven || .22); if (str(x, y) > .955) v -= .10; v = 1 / (1 + Math.exp(-(v - (o.cut || .52)) * 15)); if (e(x, y) > (o.dirt || .990)) v = Math.min(v, .25); d[i] = d[i + 1] = d[i + 2] = 255 * v; }
    q.putImageData(D, 0, 0); cur = b;
  } return cur;
}
const inkOf = k => plateOf({ W: k.width, H: k.height, v: (() => { const a = k.getContext('2d', { willReadFrequently: true }).getImageData(0, 0, k.width, k.height).data, v = new Float32Array(k.width * k.height); for (let i = 0; i < v.length; i++) v[i] = a[i * 4] / 255 * (a[i * 4 + 3] / 255) + (1 - a[i * 4 + 3] / 255); return v; })() }, v => 1 - v);

// ---- relief: a height field lit from the upper left (embossing, cut board, folds)
function relief(f, o = {}) { const w = o.w || 1000, h = o.h || 1000, W = Math.round(w * RS), H = Math.round(h * RS), z = new Float32Array(W * H), s = new Float32Array(W * H); for (let i = 0; i < z.length; i++) z[i] = f(i % W / RS, Math.floor(i / W) / RS); const g0 = (o.gain || 1) * RS; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = y * W + x, a = z[i], l = x ? z[i - 1] : a, u = y ? z[i - W] : a; s[i] = 1 + ((a - l) + (a - u)) * g0; } return (x, y) => s[Math.min(H - 1, Math.round(y * RS)) * W + Math.min(W - 1, Math.round(x * RS))]; }
const field = k => { const a = k.getContext('2d', { willReadFrequently: true }).getImageData(0, 0, k.width, k.height).data, W = k.width, H = k.height; return (x, y) => a[(clamp(Math.round(y * RS), 0, H - 1) * W + clamp(Math.round(x * RS), 0, W - 1)) * 4 + 3] / 255; };
const soft = (k, r0) => { const b = document.createElement('canvas'); b.width = k.width; b.height = k.height; const q = b.getContext('2d', { willReadFrequently: true }); q.filter = `blur(${r0 * RS}px)`; q.drawImage(k, 0, 0); return b; };
