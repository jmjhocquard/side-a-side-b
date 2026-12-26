// The 3D side of the page: loads the house part by part, draws it only when something changes, and moves the visitor.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { VERT, SOLID, GLASS, GROUND_V, GROUND_F, CAP_V, CAP_F, MIRROR_V, MIRROR_F } from './shader.js';

const V3 = THREE.Vector3, clamp = (v, a, b) => Math.min(b, Math.max(a, v)), ease = t => t * t * (3 - 2 * t), mix = (a, b, t) => a + (b - a) * t;
const toWorld = p => new V3(p[0], p[2], -p[1]), toHouse = v => [v.x, -v.z, v.y];                        // the model is drawn z up, three.js thinks y up
const TURN = new THREE.Quaternion().setFromAxisAngle(new V3(1, 0, 0), -Math.PI / 2), EYE = 1.58;
const ROOMS = ['outside', 'shop', 'loft', 'venue', 'stores', 'backstage', 'stair', 'context'];
const DEEP = new Set(['venue', 'backstage', 'stores']);      // rooms that do not see the evening come
const SPOTS = { venue: [['bar', 0, 5.3, 8.4, 12.95]], backstage: [['washroom', 0, 3, -1, 2.95], ['wc', 3, 5.3, -1, 2.95], ['green', 6.4, 9.62, 12.95, 16]] };      // spot, x from, x to, y from, y to
const SPOT_OF = { outside: 'outside', shop: 'shop', loft: 'loft', venue: 'venue', stores: 'stores', backstage: 'backstage', stair: 'stair', context: 'outside' };
const TRIM = { outside: [.08, .22], shop: [.06, .3], venue: [.27, .27] };      // what the page lacks in brightness against the rendered pictures, measured by day and by night
const PLACE = { outside: { ev: 0, wb: 0 }, shop: { ev: -.05, wb: 5750 }, loft: { ev: -.05, wb: 5750 }, stair: { ev: .15, wb: 5600 }, stores: { ev: 0, wb: 5750 }, venue: { ev: .8, wb: 4900 }, backstage: { ev: .5, wb: 5400 } };

const VIEWS = { Over_Loft: { p: [27, -9, 24], at: [5.0, 6.6, .9], lens: 40 }, Over_Shop: { p: [27, -8.5, 27], at: [4.7, 7.4, -1.5], lens: 41 }, Over_Venue: { p: [26, -7.5, 25], at: [4.7, 8.2, -4.1], lens: 43 }, Front: { p: [4.6, -34, 5], at: [4.6, 0, 1.6], lens: 50 }, Cut: { p: [66, 9.15, 1.85], at: [4.6, 9.15, 1.85], lens: 80 }, Lane: { p: [-14, 44, 17], at: [4.6, 12, 0], lens: 50 } };
// The rear is filmed from the air, where the page has the neighbours' roofs in the way: here one stands in the lane.
const EYES = { Rear: { p: [1.9, 19.6, 1.62], at: [4.75, 14.0, 1.35], lens: 20, shift: 0, ev: 0, wb: 0 } };
const canvas = (w, h) => typeof OffscreenCanvas === 'undefined' ? Object.assign(document.createElement('canvas'), { width: w, height: h }) : new OffscreenCanvas(w, h);      // some builds of WebKit have no canvas off the page
export class House extends EventTarget {
  constructor(canvas, base = 'data/') {
    super(); this.canvas = canvas; this.base = base; this.night = 0; this.nightTo = 0; this.cut = 99; this.wallOn = false; this.mode = 'orbit'; this.motion = !matchMedia('(prefers-reduced-motion: reduce)').matches; this.dirty = 3; this.time = 0; this.parts = {}; this.moving = []; this.keys = new Set(); this.ev = 0; this.wbNow = null; this.bytes = 0; this.rest = 0; this.seen = true; this.paused = false;
    const small = Math.min(screen.width, screen.height) < 700 || (navigator.deviceMemory && navigator.deviceMemory <= 4); this.small = small;
    const r = this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance', alpha: true });
    this.sharp = small ? Math.min(devicePixelRatio || 1, 1.5) : 2; r.setPixelRatio(Math.min(devicePixelRatio || 1, 2)); r.toneMapping = THREE.NoToneMapping; r.outputColorSpace = THREE.LinearSRGBColorSpace; r.setClearColor(0, 0); r.info.autoReset = true;
    this.scene = new THREE.Scene(); this.root = new THREE.Group(); this.root.quaternion.copy(TURN); this.scene.add(this.root); this.camera = new THREE.PerspectiveCamera(30, 1.6, .3, 400);
    const o = this.orbit = new OrbitControls(this.camera, canvas); o.enableDamping = true; o.dampingFactor = .08; o.minDistance = 11; o.maxDistance = 95; o.maxPolarAngle = 1.56; o.minPolarAngle = .12; o.rotateSpeed = .55; o.panSpeed = .6; o.addEventListener('change', () => this.touch()); this.hands();
    canvas.parentElement.addEventListener('wheel', e => { if (e.ctrlKey || e.metaKey) return; e.stopPropagation(); if (this.mode === 'orbit') this.say('wheel'); }, { capture: true, passive: true });      // the plain wheel scrolls the page, with Ctrl (or two fingers on a trackpad) it zooms
    if (typeof IntersectionObserver !== 'undefined') new IntersectionObserver(q => { this.seen = q.at(-1).isIntersecting; this.touch(); }).observe(canvas.parentElement);
    this.yaw = 0; this.pitch = 0; this.look(); addEventListener('resize', () => this.resize()); new ResizeObserver(() => this.resize()).observe(canvas.parentElement);
    canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); this.dispatchEvent(new CustomEvent('lost')); });
    this.last = performance.now(); r.setAnimationLoop(t => this.frame(t));
  }
  touch(n = 2) { if (n > 1) this.rest = 0; this.dirty = Math.max(this.dirty, n); }
  say(k, d) { this.dispatchEvent(new CustomEvent(k, { detail: d })); }

  hands() { this.canvas.style.touchAction = this.mode === 'orbit' ? 'pan-y' : 'none'; }                   // outside, a finger moving up or down scrolls the page

  // ---------------------------------------------------------------- loading
  count(n) { this.bytes += n; this.say('bytes', this.bytes); }
  async get(f) { const r = await fetch(this.base + f); if (!r.ok) throw new Error(f + ' ' + r.status); return r; }
  async bin(f) { const b = await (await this.get(f)).arrayBuffer(); this.count(b.byteLength); return b; }
  async json(f) { return JSON.parse(new TextDecoder().decode(await this.bin(f))); }
  async bitmap(f, size) { const b = await (await this.get(f)).blob(); this.count(b.size); return createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none', ...(size ? { resizeWidth: size, resizeHeight: size * 1.75, resizeQuality: 'high' } : {}) }); }
  async picture(f, opt = {}) {
    const im = await this.bitmap(f, opt.size), t = new THREE.Texture(im); t.onUpdate = () => { t.onUpdate = null; im.close(); };      // on the graphics card now, the copy in memory can go
    t.flipY = false; if (opt.grey) t.format = THREE.RedFormat; t.colorSpace = opt.srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.generateMipmaps = !!opt.mips; t.minFilter = opt.mips ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = opt.mips ? Math.min(8, this.renderer.capabilities.getMaxAnisotropy()) : 1; t.needsUpdate = true; return t;
  }
  async layers(f, w, h, cols = 1, n = 0) { const im = await this.bitmap(f), c = canvas(im.width, im.height), x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0); const d = x.getImageData(0, 0, im.width, im.height).data;
    if (cols > 1) { const o = new Uint8Array(w * h * n * 2); for (let k = 0; k < n; k++) { const X = k % cols * w, Y = Math.floor(k / cols) * h; for (let y = 0; y < h; y++) for (let i = 0; i < w; i++) { const a = ((Y + y) * im.width + X + i) * 4, b = (k * w * h + y * w + i) * 2; o[b] = d[a]; o[b + 1] = d[a + 1]; } } const t = new THREE.DataArrayTexture(o, w, h, n); t.format = THREE.RGFormat; t.unpackAlignment = 1; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t; }
    const t = new THREE.DataArrayTexture(new Uint8Array(d.buffer), w, h, im.height / h); t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.wrapS = THREE.RepeatWrapping; t.generateMipmaps = true; t.needsUpdate = true; return t; }

  async load() {
    const m = this.meta = await this.json('house.json'), n = m.materials.length, d = new Float32Array(n * 7 * 4), put = (row, k, v) => d.set(v, (row * n + k) * 4);
    m.materials.forEach((q, k) => { put(0, k, [...q.color, q.rough]); put(1, k, q.kind === 8 ? [m.ground[2] + .14, 0, 0, 0] : q.p); put(2, k, [...(q.emit || [0, 0, 0]), q.metal]); put(3, k, [q.kind, q.alpha, q.tint, q.coat]); put(4, k, [q.day || 0, q.night || 0, 0, 0]); put(5, k, [...(q.paint || [0, 0, 0]), 0]); put(6, k, [...(q.joint || [0, 0, 0]), 0]); });
    const mat = new THREE.DataTexture(d, n, 7, THREE.RGBAFormat, THREE.FloatType); mat.needsUpdate = true;
    const [lut, envD, envN, ...low] = await Promise.all([this.bin(m.lut.file), this.layers(m.env.day.file, 512, 256), this.layers(m.env.night.file, 512, 256), ...m.prints.map(p => this.picture(p.low, { srgb: true, mips: true }))]);
    const L = new THREE.Data3DTexture(new Uint8Array(lut), m.lut.n, m.lut.n, m.lut.n); L.minFilter = L.magFilter = THREE.LinearFilter; L.unpackAlignment = 1; L.needsUpdate = true;
    const u = this.u = { uMat: { value: mat }, uEnvD: { value: envD }, uEnvN: { value: envN }, uLut: { value: L }, uNight: { value: 0 }, uEv: { value: 1 }, uEnvTop: { value: m.env.day.top }, uCut: { value: 99 }, uTime: { value: 0 }, uEye: { value: new V3() }, uWb: { value: new THREE.Matrix3() }, uGain: { value: ROOMS.map(() => new V3(1, 1, 1)) }, uSpot: { value: ROOMS.map(r => m.env.spots.indexOf(SPOT_OF[r])) }, uRef: { value: ROOMS.map(() => new THREE.Vector2(.5, .2)) }, ...Object.fromEntries(['uAt', 'uBoxA', 'uBoxB'].map((k, i) => [k, { value: m.env.spots.map(s => new V3(...(m.env.rooms[s]?.[i] || [0, 0, 0]))) }])), uEyeOut: { value: 1 }, uP0: { value: low[0] }, uP1: { value: low[1] }, uP2: { value: low[2] }, uP3: { value: low[3] } };
    this.reference(envD, envN); this.mirrors(m.mirrors); this.loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder); this.black = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); this.black.needsUpdate = true; this.pages = {};
    this.resize(); await this.part('core', ['out', 'core', 'core_up', 'core_low', 'moving']); for (const [k, f] of [['the floor around the house', this.ground()], ['the cut surfaces', this.cap()]]) f.catch(e => { console.warn(k, e); this.say('missing', k); }); this.say('ready'); this.touch(4); this.probe = [];
    for (const [f, pages] of [['moving', ['moving']], ['shop', ['shop']], ['records_shop', []], ['loft', ['loft']], ['venue', ['venue']], ['records_loft', []], ['records_venue', []], ['context', []]]) { try { await this.part(f, pages); this.say('part', f); } catch (e) { console.warn('part', f, e); this.say('missing', f); } }
    const late = async (name, f) => { try { await f(); } catch (e) { console.warn(name, e); this.say('missing', name); } };      // what fails from here on leaves the house standing
    await late('records.bin', async () => { this.rec = new Int16Array(await this.bin('records.bin')); }); await late('walk.json', async () => this.walkable(await this.json('walk.json'))); this.say('complete');
    for (let k = 0; k < m.prints.length; k++) { if (this.small && k === 0) continue; await late('prints', async () => { const t = await this.picture(m.prints[k].file, { srgb: true, mips: true }), old = this.u['uP' + k].value; this.u['uP' + k].value = t; this.touch(3); setTimeout(() => old.dispose(), 400); }); }
    this.say('sharp');
  }
  reference(a, b) { const f = t => { const d = t.image.data, n = 512 * 256, o = []; for (let l = 0; l < t.image.depth; l++) { let s = 0, c = 0; for (let k = 0; k < n; k += 37) { const i = (l * n + k) * 4, g = q => Math.pow(d[i + q] / 255, 3); s += Math.min(.2126 * g(0) + .7152 * g(1) + .0722 * g(2), .2); c++; } o.push(s / c * this.meta.env.day.top); } return o; }, x = f(a), y = f(b); this.refs = () => this.u.uRef.value.forEach((v, i) => { const s = this.u.uSpot.value[i]; v.set(x[s] * .8, y[s] * .8); }); this.refs(); }
  material(name, top, page) {
    const glass = name.includes('glass'), m = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: VERT, fragmentShader: glass ? GLASS : SOLID, uniforms: { ...this.u, uTop: { value: new THREE.Vector4(page?.top[0] ?? 1, page?.top[1] ?? 1, top[0], top[1]) }, uLD: { value: page?.day ?? this.black }, uLN: { value: page?.night ?? this.black } }, side: THREE.DoubleSide, transparent: glass, depthWrite: !glass }); return m;
  }
  async page(k) { if (!this.pages[k]) { const q = this.meta.pages[k], o = { grey: true, size: this.small ? 1024 : 0 }, [a, b] = await Promise.all([this.picture(q.day.file, o), this.picture(q.night.file, o)]); this.pages[k] = { day: a, night: b, top: [q.day.top, q.night.top] }; } return this.pages[k]; }
  async part(f, pages) {
    let had = 0; const [g] = await Promise.all([this.loader.loadAsync(this.base + f + '.glb', e => { this.count(e.loaded - had); had = e.loaded; }), ...pages.map(p => this.page(p))]), grp = new THREE.Group(); grp.name = f;
    g.scene.updateMatrixWorld(true); const nodes = []; g.scene.traverse(o => { if (o.isMesh) nodes.push(o); });
    for (const o of nodes) { let top = null; for (let q = o; q; q = q.parent) if (q.userData?.top) { top = q.userData.top; break; } const n = o.material.name, k = n.replace('solid_', ''); o.material = this.material(n, top || [1, 1], this.pages[k]); if (n.includes('glass')) o.renderOrder = 2; o.frustumCulled = f === 'moving'; o.matrixAutoUpdate = false; }
    if (f === 'moving') this.rig(g.scene); else for (const c of g.scene.children) { let nm = ''; c.traverse(o => { if (!nm && o.name) nm = o.name; }); if (/party_wall|_wall/.test(nm)) { c.userData.wall = true; c.visible = this.wallOn; } }
    grp.add(g.scene); this.root.add(grp); this.parts[f] = grp; this.shown(); this.touch(4);
  }
  ground() { const [x, y, z, h] = this.meta.ground, g = new THREE.PlaneGeometry(2 * h, 2 * h), p = this.pagesGround, q = this.meta.pages.ground; return Promise.all([this.picture(q.day.file, { grey: true }), this.picture(q.night.file, { grey: true })]).then(([a, b]) => { const m = new THREE.Mesh(g, new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: GROUND_V, fragmentShader: GROUND_F, transparent: true, depthWrite: false, uniforms: { uLD: { value: a }, uLN: { value: b }, uTop: { value: new THREE.Vector2(q.day.top, q.night.top) }, uNight: this.u.uNight, uPaper: { value: new V3(.17, .22, .19) } } })); m.position.set(x, y, z); m.renderOrder = -2; this.floor = m; this.root.add(m); this.shown(); this.touch(4); }); }

  async cap() { const c = this.meta.cut, t = await this.layers(c.file, c.w, c.h, c.cols, c.n), g = new THREE.PlaneGeometry(c.w * c.cell, c.h * c.cell), m = this.capMesh = new THREE.Mesh(g, new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: CAP_V, fragmentShader: CAP_F, side: THREE.DoubleSide, uniforms: { uMap: { value: t }, uLayer: { value: 0 }, uNight: this.u.uNight } })); m.position.set(c.x0 + c.w * c.cell / 2, c.y0 + c.h * c.cell / 2, 0); m.visible = false; m.frustumCulled = false; this.root.add(m); }

  // ---------------------------------------------------------------- things that move
  rig(scene) {
    const M = a => new THREE.Matrix4().set(...a.flat()), box = new THREE.Box3();
    for (const q of this.meta.moving) { const o = scene.getObjectByName(q.name); if (!o) continue; o.matrixAutoUpdate = false; const a = M(q.day), b = M(q.night), r = { o, q, a, b, t: q.rest ?? 0, to: q.rest ?? 0, ang: 0 }; o.matrix.copy(a); if (q.kind === 'door') { box.setFromObject(o); r.c = new V3(); } this.moving.push(r); }
    const by = {}; for (const r of this.moving) if (r.q.kind === 'door') { const c = this.leaf(r, 0).elements; const s = by[r.q.door] ||= { n: 0, x: 0, y: 0, z: 0, l: [] }; s.l.push(r); const g = r.o.children[0]?.geometry || r.o.geometry; let bb = new THREE.Box3(); r.o.traverse(k => { if (k.isMesh) { k.geometry.computeBoundingBox(); bb.union(k.geometry.boundingBox.clone().applyMatrix4(k.matrix)); } }); const m = bb.getCenter(new V3()).applyMatrix4(this.leaf(r, 0)); s.x += m.x; s.y += m.y; s.z += m.z; s.n++; }
    this.doors = Object.entries(by).map(([name, s]) => ({ name, at: [s.x / s.n, s.y / s.n, s.z / s.n], leaves: s.l }));
  }
  leaf(r, t) { const k = Math.min(23, Math.floor(t * 24)), f = t * 24 - k, a = r.q.sweep[k], b = r.q.sweep[k + 1], v = a.map((x, i) => mix(x, b[i], f)); return new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(v[3], v[4], v[5], 'ZYX')).setPosition(v[0], v[1], v[2]); }
  animate(dt) {
    let busy = false; this.spin = false; const e = toHouse(this.camera.position), inside = this.mode === 'inside';
    for (const d of this.doors || []) { const near = inside && Math.hypot(d.at[0] - e[0], d.at[1] - e[1]) < 1.65 && Math.abs(d.at[2] - (e[2] - .5)) < 1.6; for (const r of d.leaves) { const to = near ? 1 : r.q.rest; if (Math.abs(to - r.t) > .002) { r.t += clamp(to - r.t, -dt / .8, dt / .8); r.o.matrix.copy(this.leaf(r, ease(clamp(r.t, 0, 1)))); r.o.matrixWorldNeedsUpdate = true; busy = true; } } }
    const N = this.night;
    for (const r of this.moving) {
      if (r.q.kind === 'grille' || r.q.kind === 'gate') { const c = r.at ||= new V3().setFromMatrixPosition(r.b), near = inside && Math.hypot(4.0 - e[0], c.y - e[1]) < 3.0 && e[2] > -1 && e[2] < 3, t = near ? 0 : N; if (r.cur === undefined) r.cur = -1; if (Math.abs(r.cur - t) > .001) { r.cur = r.cur < 0 || !this.motion ? t : r.cur + clamp(t - r.cur, -dt, dt); const p = new V3(), q = new THREE.Quaternion(), s = new V3(), p2 = new V3(), q2 = new THREE.Quaternion(), s2 = new V3(); r.a.decompose(p, q, s); r.b.decompose(p2, q2, s2); r.o.matrix.compose(p.lerp(p2, r.cur), q.slerp(q2, r.cur), s.lerp(s2, r.cur)); r.o.matrixWorldNeedsUpdate = true; busy = true; } }
      else if (r.q.kind === 'spin' && this.motion && r.q.spin) { const win = r.q.name === 'Window_Record', c = r.at ||= new V3().setFromMatrixPosition(r.a); if (this.rest > 40 || (inside ? Math.abs(c.z - e[2]) > 2.6 || Math.hypot(c.x - e[0], c.y - e[1]) > 9 : !win || e[1] > -.5)) continue; r.ang -= dt * (win ? .698 : 3.4907); r.o.matrix.copy(r.a).multiply(new THREE.Matrix4().makeRotationZ(r.ang)); r.o.matrixWorldNeedsUpdate = true; this.spin = true; }
    }
    return busy;
  }

  // ---------------------------------------------------------------- state
  setNight(v, now) { this.nightTo = clamp(v, 0, 1); if (now || !this.motion) this.night = this.nightTo; this.touch(); }
  setCut(z) { this.cut = z; this.touch(); }
  setWall(on) { this.wallOn = on; this.shown(); this.touch(); }
  setMotion(on) { this.motion = on; this.touch(); }
  shown() {
    const inside = this.mode === 'inside', wall = inside || this.wallOn, z = toHouse(this.camera.position)[2], r = this.room;
    for (const [k, g] of Object.entries(this.parts)) { g.visible = k === 'context' ? inside : inside && /venue/.test(k) ? z < .9 || r === 'stair' : inside && /loft/.test(k) ? z > -.6 : true; g.traverse(o => { if (o.userData.wall) o.visible = wall; }); }
    if (this.floor) this.floor.visible = !inside; this.canvas.parentElement.classList.toggle('inside', inside);
  }
  roomAt([x, y, z]) {
    if (x < 0 || x > 9.62 || y < 0 || y > 16) return 'outside'; const lv = z < .2 ? 'B' : z < 3.3 ? 'G' : 'L'; if (x < 3.02 && y > 4.38 && y < 8.4) return 'stair';
    if (lv === 'L') return 'loft'; if (lv === 'G') return y > 13.05 ? 'stores' : 'shop'; return y > 12.95 || (x < 3 && y < 2.95) ? 'backstage' : 'venue';
  }
  // Things reflect the panorama of the spot where one stands: the bar, a washroom, the green room.
  around(h) {
    const near = z => { const all = SPOTS[z], k = this.mode === 'inside' && this.room === z ? all.find(([, x0, x1, y0, y1]) => h[0] > x0 && h[0] < x1 && h[1] > y0 && h[1] < y1) : null, i = this.meta.env.spots.indexOf(k ? k[0] : SPOT_OF[z]), j = ROOMS.indexOf(z), s = this.u.uSpot.value; if (i >= 0 && s[j] !== i) { s[j] = i; this.refs(); this.touch(2); } };
    near('venue'); near('backstage');
  }
  expose(dt, now) {
    const h = toHouse(this.camera.position); this.room = this.mode === 'inside' ? this.roomAt(h) : 'outside'; const fix = this.fixed, p = fix || PLACE[this.room], k = now ? 1 : 1 - Math.exp(-dt * 2.6), N = this.night; let moved = false;
    const trim = this.mode === 'inside' && TRIM[this.room] || [0, 0], ev = p.ev + mix(trim[0], trim[1], N) + (this.mode === 'orbit' ? .3 * N : 0); if (Math.abs(ev - this.ev) > .003) { this.ev = mix(this.ev, ev, k); moved = true; }
    const wbs = this.meta.wb, at = t => { if (!t) return [1, 0, 0, 0, 1, 0, 0, 0, 1]; const c = String(t); const m = wbs[c] || wbs[Object.keys(wbs).sort((a, b) => Math.abs(a - t) - Math.abs(b - t))[0]]; return m.flat(); }, a = at(p.wb), b = p.wb && !DEEP.has(this.room) ? at(p.wb - 700) : a, w = a.map((v, i) => mix(v, b[i], N)); if (!this.wbNow) this.wbNow = w; let d = 0; this.wbNow = this.wbNow.map((v, i) => { const n = mix(v, w[i], k); d = Math.max(d, Math.abs(w[i] - v)); return n; }); if (d > .002) moved = true;
    this.u.uEv.value = Math.pow(2, this.ev); this.u.uWb.value.set(...this.wbNow);
    this.u.uEyeOut.value = this.mode === 'orbit' ? 1 : 0;
    this.around(h); ROOMS.forEach((r, i) => { let g = 1; if (this.mode === 'orbit' && r !== 'outside' && r !== 'context') g = mix({ shop: 2.0, loft: 2.0, venue: 3.0, stores: 2.0, backstage: 2.6, stair: 2.2 }[r], { shop: 1.5, loft: 1.5, venue: 2.4, stores: 1.6, backstage: 2.0, stair: 1.7 }[r], N); else if (this.mode === 'inside' && r === 'outside' && this.room !== 'outside') g = mix(.55, 1.6, N); this.u.uGain.value[i].setScalar(g); });
    return moved;
  }
  // Thin joints and record spines need more points than the screen has: up to four for each, fewer when the graphics card cannot keep up.
  resize() { const w = this.canvas.parentElement.clientWidth, h = this.canvas.parentElement.clientHeight; if (!w || !h) return; this.renderer.setPixelRatio(Math.max(Math.min(this.sharp, Math.sqrt(6e6 / (w * h))), Math.min(this.sharp, devicePixelRatio || 1, 1.5))); this.renderer.setSize(w, h, false); this.camera.aspect = w / h; this.fit(); this.touch(3); }
  fit() { const a = this.camera.aspect, lens = this.lens || 40, hf = 18 / lens; let t = hf / 1.6; if (a < 1.6) t = Math.min(hf / a * (this.mode === 'orbit' ? 1 : .72 + .28 * a / 1.6), this.mode === 'orbit' ? 9 : .84); t = Math.max(t, hf / 1.6); const low = this.mode === 'orbit' ? Math.min(.5, (this.below?.() || 0) / (this.canvas.parentElement.clientHeight || 1)) : 0; const tall = this.mode === 'orbit' && a <= 1.1, high = tall ? Math.min(.45, (this.above?.() || 0) / (this.canvas.parentElement.clientHeight || 1)) : 0; if (a > 1.1) t *= Math.max(1, .86 / (1 - low)); else if (tall) t *= Math.max(1, .5 * a / Math.max(.15, 1 - low - high));      // the house stands above the controls, on a tall screen also below the title
    this.camera.fov = 2 * Math.atan(t) * 180 / Math.PI; this.camera.near = this.mode === 'inside' ? .06 : 1; this.camera.far = this.mode === 'inside' ? 160 : 400; this.camera.updateProjectionMatrix(); const side = this.mode === 'orbit' && a > 1.25 ? -.12 : 0; if (side || low || high) { this.camera.projectionMatrix.elements[8] = side; this.camera.projectionMatrix.elements[9] = high - low; this.camera.projectionMatrixInverse.copy(this.camera.projectionMatrix).invert(); } if (this.shift) { this.camera.projectionMatrix.elements[9] = this.shift * 36 / lens / t; this.camera.projectionMatrixInverse.copy(this.camera.projectionMatrix).invert(); } }

  // ---------------------------------------------------------------- places
  place(name) { return VIEWS[name] || this.meta.cameras.find(c => c.name === name); }
  goOutside(name = 'Hero', now) {
    this.stopTour(); const c = this.place(name) || this.place('Hero'), p = toWorld(c.p), f = c.at ? toWorld(c.at).sub(p).normalize() : new V3(0, 0, -1).applyQuaternion(TURN.clone().multiply(new THREE.Quaternion(c.q[1], c.q[2], c.q[3], c.q[0]))), was = this.mode; this.mode = 'orbit'; this.fixed = null; this.path = null; this.shift = 0; this.lens = c.lens;
    const hc = new V3(4.6, 1.2, -8.4), k = Math.max(8, hc.clone().sub(p).dot(f)), tg = c.at ? toWorld(c.at) : p.clone().addScaledVector(f, k); this.orbit.enabled = true; this.fit(); const wide = this.camera.aspect > 1.25 ? 1.1 : this.camera.aspect < 1 ? 1.04 : 1.1; p.sub(tg).multiplyScalar(wide).add(tg);
    if (now || was !== 'orbit' || !this.motion) { this.camera.position.copy(p); this.orbit.target.copy(tg); this.orbit.update(); this.fly = null; } else this.fly = { t: 0, d: 1.8, p0: this.camera.position.clone(), g0: this.orbit.target.clone(), p1: p, g1: tg };
    this.hands(); this.expose(0, true); this.shown(); this.touch(4); this.say('mode', this.mode);
  }
  goInside(name) {
    const c = EYES[name] || this.place(name); if (!c) return; this.mode = 'inside'; this.placed = true; this.hands(); this.orbit.enabled = false; this.fly = null; this.path = null; this.lens = c.lens; this.shift = c.shift; this.fixed = { ev: c.ev, wb: c.wb };
    this.camera.position.copy(toWorld(c.p)); if (c.at) this.camera.lookAt(toWorld(c.at)); else this.camera.quaternion.copy(TURN).multiply(new THREE.Quaternion(c.q[1], c.q[2], c.q[3], c.q[0])); const f = new V3(0, 0, -1).applyQuaternion(this.camera.quaternion); this.yaw = Math.atan2(-f.x, -f.z); this.pitch = Math.asin(clamp(f.y, -1, 1)); this.aimed(); this.fit(); this.expose(0, true); this.shown(); this.touch(4); this.say('mode', this.mode);
  }
  away() { if (this.placed) { this.placed = false; this.say('left'); } }
  aimed() { this.camera.quaternion.setFromEuler(new THREE.Euler(this.pitch, this.yaw, 0, 'YXZ')); }

  turn(a, b) { const o = this.orbit, v = this.camera.position.clone().sub(o.target), s = new THREE.Spherical().setFromVector3(v); s.theta += a; s.phi = clamp(s.phi + b, o.minPolarAngle, o.maxPolarAngle); this.camera.position.setFromSpherical(s).add(o.target); o.update(); this.touch(); }
  zoom(k) { const o = this.orbit, v = this.camera.position.clone().sub(o.target); v.setLength(clamp(v.length() * k, o.minDistance, o.maxDistance)); this.camera.position.copy(v).add(o.target); o.update(); this.touch(); }

  // ---------------------------------------------------------------- walking
  walkable(w) { this.nav = w; const m = this.cells = new Map(); for (let i = 0; i < w.cells.length; i += 2) { const k = w.cells[i], z = w.cells[i + 1] / 100, l = m.get(k); if (l) l.push(z); else m.set(k, [z]); } }
  cell(x, y) { const w = this.nav, i = Math.floor((x - w.x0) / w.cell), j = Math.floor((y - w.y0) / w.cell); return i < 0 || j < 0 || i >= w.nx || j >= w.ny ? -1 : j * w.nx + i; }
  foot(x, y, z, tol = .24) { const l = this.cells?.get(this.cell(x, y)); if (!l) return null; let b = null; for (const q of l) if (Math.abs(q - z) <= tol && (b === null || Math.abs(q - z) < Math.abs(b - z))) b = q; return b; }
  nearest(x, y, z, reach = 1.2, dz = .6) { const w = this.nav; if (!w) return null; let best = null, bd = 1e9; const n = Math.ceil(reach / w.cell), i0 = Math.floor((x - w.x0) / w.cell), j0 = Math.floor((y - w.y0) / w.cell); for (let j = j0 - n; j <= j0 + n; j++) for (let i = i0 - n; i <= i0 + n; i++) { if (i < 0 || j < 0 || i >= w.nx || j >= w.ny) continue; const l = this.cells.get(j * w.nx + i); if (!l) continue; const cx = w.x0 + (i + .5) * w.cell, cy = w.y0 + (j + .5) * w.cell; for (const q of l) { if (Math.abs(q - z) > dz) continue; const d = Math.hypot(cx - x, cy - y) + Math.abs(q - z) * .5; if (d < bd) { bd = d; best = [cx, cy, q]; } } } return best; }
  stand() { const h = toHouse(this.camera.position); let s = this.foot(h[0], h[1], h[2] - EYE, .5); if (s !== null) return [h[0], h[1], s]; return this.nearest(h[0], h[1], h[2] - EYE, 2.2, 1.7) || this.nearest(h[0], h[1], h[2] - EYE, 6, 1.7); }      // the second try: views from the middle of the street
  route(to) {
    const w = this.nav, a = this.stand(); if (!a || !to) return null; const id = p => this.cell(p[0], p[1]) + '|' + Math.round(p[2] * 100), pos = (k, z) => [w.x0 + (k % w.nx + .5) * w.cell, w.y0 + (Math.floor(k / w.nx) + .5) * w.cell, z], h = p => Math.hypot(p[0] - to[0], p[1] - to[1]) + Math.abs(p[2] - to[2]) * 1.6, open = [], from = new Map(), cost = new Map(), start = [...pos(this.cell(a[0], a[1]), a[2])], goal = id(to);
    const push = (f, p) => { let i = open.length; open.push([f, p]); while (i) { const q = (i - 1) >> 1; if (open[q][0] <= open[i][0]) break; [open[q], open[i]] = [open[i], open[q]]; i = q; } }, pop = () => { const t = open[0], e = open.pop(); if (open.length) { open[0] = e; let i = 0; for (;;) { let c = 2 * i + 1; if (c >= open.length) break; if (c + 1 < open.length && open[c + 1][0] < open[c][0]) c++; if (open[i][0] <= open[c][0]) break; [open[i], open[c]] = [open[c], open[i]]; i = c; } } return t[1]; };
    push(h(start), start); cost.set(id(start), 0); let n = 0, end = null; while (open.length && n++ < 90000) { const p = pop(), k = id(p); if (k === goal) { end = p; break; } const c0 = cost.get(k); for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]) { const x = p[0] + dx * w.cell, y = p[1] + dy * w.cell, l = this.cells.get(this.cell(x, y)); if (!l) continue; if (dx && dy && (!this.cells.has(this.cell(x, p[1])) || !this.cells.has(this.cell(p[0], y)))) continue; for (const z of l) { if (Math.abs(z - p[2]) > .2) continue; let tight = 0; for (const [a1, b1] of [[2, 0], [-2, 0], [0, 2], [0, -2]]) if (!this.cells.has(this.cell(x + a1 * w.cell, y + b1 * w.cell))) tight += .35; const q = [x, y, z], g = c0 + Math.hypot(dx, dy) * w.cell * (1 + tight), kk = id(q); if (g < (cost.get(kk) ?? 1e9)) { cost.set(kk, g); from.set(kk, p); push(g + h(q), q); } } } }
    if (!end) return null; const P = [end]; let c = end; while (from.has(id(c))) { c = from.get(id(c)); P.push(c); } P.reverse(); const S = P.map((p, i) => { let x = 0, y = 0, z = 0, n = 0; for (let j = Math.max(0, i - 3); j <= Math.min(P.length - 1, i + 3); j++) { x += P[j][0]; y += P[j][1]; z += P[j][2]; n++; } return i && i < P.length - 1 ? [x / n, y / n, z / n] : p; }); return S;
  }
  walkTo(to) { const r = this.route(to); if (!r || r.length < 2) return false; this.away(); this.fixed = null; this.shift = 0; this.lens = Math.min(this.lens || 24, 24); this.fit(); if (!this.motion) { const e = r.at(-1), b = r.at(-Math.min(8, r.length)); this.camera.position.copy(toWorld([e[0], e[1], e[2] + EYE])); this.yaw = Math.atan2(-(e[0] - b[0]), e[1] - b[1]); this.pitch = 0; this.aimed(); this.after(); return true; } const o = toHouse(this.camera.position); if (Math.hypot(o[0] - r[0][0], o[1] - r[0][1]) > .3) r.unshift([o[0], o[1], o[2] - EYE]); this.path = { p: r, i: 0, s: 0 }; this.touch(); return true; }
  after() { this.expose(0, false); this.shown(); this.touch(3); this.say('moved', { room: this.room }); }
  steps(t) { let go = false; do { go = this.step(Math.min(t, .05)) || go; t -= .05; } while (t > .001); return go; }      // a slow device walks as fast as a quick one, in several short steps that all look out for walls
  step(dt) {
    const K = this.keys, f = (K.has('f') ? 1 : 0) - (K.has('b') ? 1 : 0), s = (K.has('r') ? 1 : 0) - (K.has('l') ? 1 : 0), t = (K.has('tl') ? 1 : 0) - (K.has('tr') ? 1 : 0); let go = false;
    if (t) { this.yaw += t * dt * 1.5; this.aimed(); go = true; }
    if ((f || s) && this.nav) {
      this.path = null; if (this.fixed) { const p = this.stand(); if (!p) return go; this.away(); this.fixed = null; this.shift = 0; this.lens = Math.min(this.lens, 24); this.fit(); this.at = p; }
      const h = toHouse(this.camera.position), z = (this.at ||= this.stand() || [h[0], h[1], h[2] - EYE])[2], v = (K.has('run') ? 2.6 : 1.5) * dt / Math.hypot(f, s), fx = -Math.sin(this.yaw), fy = Math.cos(this.yaw), dx = (fx * f + fy * s) * v, dy = (fy * f - fx * s) * v; let x = this.at[0], y = this.at[1], q;
      if ((q = this.foot(x + dx, y + dy, z)) !== null) { x += dx; y += dy; } else if ((q = this.foot(x + dx, y, z)) !== null) x += dx; else if ((q = this.foot(x, y + dy, z)) !== null) y += dy; else q = z; this.at = [x, y, q]; go = true;
    } else if (this.path) {
      const P = this.path, v = 1.7 * dt; let left = v; P.s += v; while (P.i < P.p.length - 1) { const a = P.pos || P.p[P.i], b = P.p[P.i + 1], d = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]); if (d > left) { P.pos = a.map((q, i) => q + (b[i] - q) * left / d); break; } left -= d; P.i++; P.pos = b; }
      const c = P.pos, a = P.p[Math.min(P.p.length - 1, P.i + 9)], dx = a[0] - c[0], dy = a[1] - c[1]; if (Math.hypot(dx, dy) > .12 && !this.drag) { const y = Math.atan2(-dx, dy); let d = y - this.yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); this.yaw += clamp(d, -dt * 2.2, dt * 2.2) * clamp(Math.abs(d) * 2, .2, 1); this.pitch = mix(this.pitch, clamp((a[2] - c[2]) * .25, -.3, .2), 1 - Math.exp(-dt * 2)); this.aimed(); } this.at = c; go = true; if (P.i >= P.p.length - 1) { this.path = null; this.say('arrived', { room: this.room }); }
    }
    if (go && this.at && !this.fixed) { const h = toHouse(this.camera.position), k = 1 - Math.exp(-dt * 14), far = Math.hypot(h[0] - this.at[0], h[1] - this.at[1]) > .35 ? k * .4 : 1; this.camera.position.copy(toWorld([mix(h[0], this.at[0], far), mix(h[1], this.at[1], far), mix(h[2], this.at[2] + EYE, k)])); }
    return go;
  }
  look() {
    const c = this.canvas; let p = null, moved = 0; c.addEventListener('pointerdown', e => { if (!e.isPrimary) return; moved = 0; p = [e.clientX, e.clientY]; this.drag = this.mode === 'inside'; if (this.drag) c.setPointerCapture(e.pointerId); });
    c.addEventListener('pointermove', e => { if (!p || !e.isPrimary) return; const dx = e.clientX - p[0], dy = e.clientY - p[1]; moved += Math.abs(dx) + Math.abs(dy); if (this.mode !== 'inside') { p = [e.clientX, e.clientY]; return; } if (moved < 5) return; this.away(); p = [e.clientX, e.clientY]; const k = this.camera.fov * Math.PI / 180 / c.clientHeight * 1.15; if (this.shift) { this.pitch += Math.atan(this.shift * 36 / this.lens); this.shift = 0; this.fit(); } this.yaw += dx * k; this.pitch = clamp(this.pitch + dy * k, -1.35, 1.35); this.aimed(); this.touch(); });
    const up = e => { if (!e.isPrimary) return; if (p && moved < 6 && e.type === 'pointerup') this.tap(e); p = null; this.drag = false; }; c.addEventListener('pointerup', up); c.addEventListener('pointercancel', up);
  }
  hit(e, only) { const r = this.canvas.getBoundingClientRect(), n = new THREE.Vector2((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2), R = new THREE.Raycaster(); R.setFromCamera(n, this.camera); const L = []; for (const [k, g] of Object.entries(this.parts)) if (g.visible && (!only || only.test(k))) L.push(...R.intersectObject(g, true).filter(h => { let o = h.object, v = true; for (; o; o = o.parent) if (!o.visible) v = false; return v && h.object.renderOrder !== 2 && toHouse(h.point)[2] <= this.cut; }).map(h => ({ ...h, part: k }))); L.sort((a, b) => a.distance - b.distance); return L[0]; }
  tap(e) { const h = this.hit(e); if (!h) return; const p = toHouse(h.point); if (/^records/.test(h.part)) { const r = this.record(p); if (r) { this.say('record', r); return; } } if (this.mode === 'inside' && this.nav) { let t = this.foot(p[0], p[1], p[2], .3) !== null ? [p[0], p[1], this.foot(p[0], p[1], p[2], .3)] : null; if (!t) { const lv = this.stand()?.[2] ?? p[2]; t = this.nearest(p[0], p[1], Math.min(p[2], lv + .2), 1.5, 1.2); } if (t) { this.stopTour(); this.walkTo(t); } } else if (this.mode === 'orbit') this.say('room', { room: this.roomAt([Math.min(p[0], 9.5), p[1], p[2] + .05]), point: p }); }
  record(p) { const a = this.rec; if (!a) return null; let b = -1, bd = 1e9; for (let i = 0; i < a.length; i += 5) { const d = (a[i + 2] / 100 - p[0]) ** 2 + (a[i + 3] / 100 - p[1]) ** 2 + ((a[i + 4] / 100 - p[2]) * .35) ** 2; if (d < bd) { bd = d; b = i; } } return b >= 0 && bd < .08 ? { sleeve: this.meta.sleeves[a[b]] } : null; }

  // ---------------------------------------------------------------- the walk through the house, along the line of the film
  tour(path, onStep) { this.mode = 'inside'; this.away(); this.hands(); this.orbit.enabled = false; this.fixed = null; this.path = null; this.shift = 0; this.lens = 22; this.fit(); this.guide = { path, t: 0, play: true, onStep }; this.shown(); this.touch(); this.say('mode', this.mode); }
  guided(dt) { const g = this.guide; if (!g) return false; if (g.play) g.t += dt; const n = g.path.length, i = clamp(g.t / g.path.dt, 0, n - 1.001), k = Math.floor(i), f = i - k, C = (a, b, c, d) => .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f * f * f), q = j => g.path[clamp(k + j, 0, n - 1)], v = [0, 1, 2, 3, 4, 5].map(m => C(q(-1)[m], q(0)[m], q(1)[m], q(2)[m])); this.camera.position.copy(toWorld(v)); const d = v.slice(3); if (!this.drag) { this.yaw = Math.atan2(-d[0], d[1]); this.pitch = Math.atan2(d[2], Math.hypot(d[0], d[1])); } this.aimed(); g.onStep?.(g.t, (n - 1) * g.path.dt); if (g.t >= (n - 1) * g.path.dt) this.stopTour(true); return g.play; }
  stopTour(end) { if (!this.guide) return; this.guide = null; this.at = null; this.say('tourend', { end }); }

  timing() { const g = this.renderer.getContext(), t = performance.now(); this.renderer.render(this.scene, this.camera); g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, new Uint8Array(4)); this.probe.push(performance.now() - t); if (this.probe.length < 4) return this.touch(2); const d = this.probe.slice(1).sort((a, b) => a - b)[1]; this.probe = null; this.slowness = Math.round(d); if (d > 450) this.say('slow'); }      // reading one pixel waits until the picture is really finished; without a graphics card that takes seconds

  // ---------------------------------------------------------------- one frame, only when there is something new to see
  // Flat mirrors: while one is in view, the room is drawn a second time as it is seen from behind the glass.
  mirrors(list) {
    const dir = a => new V3(a[0], a[2], -a[1]), seen = this.seenIn = { uMap: { value: null }, uSee: { value: new THREE.Matrix4() } };
    this.panes = (list || []).map(q => { const m = new THREE.Mesh(new THREE.PlaneGeometry(q.w, q.h), new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: MIRROR_V, fragmentShader: MIRROR_F, uniforms: seen })), n = dir(q.n), u = dir(q.u); m.matrixAutoUpdate = true; m.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(u, n.clone().cross(u), n)); m.position.copy(toWorld(q.c)).addScaledVector(n, .0015); m.n = n; m.visible = false; this.scene.add(m); m.updateMatrixWorld(); return m; });
  }
  reflect() {
    if (!this.panes?.length) return; const c = this.camera, e = c.position; c.updateMatrixWorld(); let best = null, near = 6; this.view ||= new THREE.Frustum(); this.view.setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse));
    for (const m of this.panes) { m.visible = false; const d = e.clone().sub(m.position), l = d.length(); if (this.mode === 'inside' && l < near && d.dot(m.n) > .03 && Math.abs(d.y) < 1.8 && this.view.intersectsObject(m)) { near = l; best = m; } }
    if (!best) return; const r = this.renderer, z = r.getDrawingBufferSize(new THREE.Vector2()), s = Math.min(1, 1400 / Math.max(z.x, z.y)), t = this.pane ||= new THREE.WebGLRenderTarget(4, 4, { samples: 4 }), n = best.n, flip = v => v.addScaledVector(n, -2 * v.dot(n)), v = this.back ||= new THREE.PerspectiveCamera(); t.setSize(Math.round(z.x * s), Math.round(z.y * s));
    v.position.copy(e).addScaledVector(n, -2 * e.clone().sub(best.position).dot(n)); v.up.copy(flip(new V3(0, 1, 0).applyQuaternion(c.quaternion))); v.lookAt(flip(new V3(0, 0, -1).applyQuaternion(c.quaternion)).add(v.position)); v.updateMatrixWorld(); v.projectionMatrix.copy(c.projectionMatrix); this.seenIn.uSee.value.multiplyMatrices(v.projectionMatrix, v.matrixWorldInverse);
    const p = new THREE.Plane().setFromNormalAndCoplanarPoint(n, best.position).applyMatrix4(v.matrixWorldInverse), k = new THREE.Vector4(p.normal.x, p.normal.y, p.normal.z, p.constant), a = v.projectionMatrix.elements, q = new THREE.Vector4((Math.sign(k.x) + a[8]) / a[0], (Math.sign(k.y) + a[9]) / a[5], -1, (1 + a[10]) / a[14]); k.multiplyScalar(2 / k.dot(q)); a[2] = k.x; a[6] = k.y; a[10] = k.z + 1; a[14] = k.w; v.projectionMatrixInverse.copy(v.projectionMatrix).invert();      // nothing between the eye and the glass is drawn
    this.u.uEye.value.set(...toHouse(v.position)); r.setRenderTarget(t); r.clear(); r.render(this.scene, v); r.setRenderTarget(null); this.u.uEye.value.set(...toHouse(e)); this.seenIn.uMap.value = t.texture; best.visible = true;
  }
  frame(now) {
    const gap = now - this.last, real = Math.min(.5, gap / 1000); if (this.drawn === this.last && gap < 400) { this.pace = mix(this.pace || 16, gap, .06); this.run = (this.run || 0) + 1; if (this.run > 40 && this.pace > 40 && this.sharp > .8) { this.sharp = Math.max(.75, this.renderer.getPixelRatio() * .8); this.run = 0; this.pace = 16; this.resize(); } } else this.run = 0; this.last = now; if (!this.u || document.hidden || !this.seen || this.paused) return; let busy = false; this.rest += real;
    if (Math.abs(this.nightTo - this.night) > .0005) { this.night += clamp(this.nightTo - this.night, -real / 1.4, real / 1.4); busy = true; } this.u.uNight.value = this.night;
    if (this.fly) { const f = this.fly; f.t = Math.min(1, f.t + real / f.d); const k = ease(f.t), a = f.p0.clone().sub(f.g0), b = f.p1.clone().sub(f.g1), s = new THREE.Spherical().setFromVector3(a), e = new THREE.Spherical().setFromVector3(b); let dth = e.theta - s.theta; dth = Math.atan2(Math.sin(dth), Math.cos(dth)); this.orbit.target.lerpVectors(f.g0, f.g1, k); this.camera.position.setFromSpherical(new THREE.Spherical(mix(s.radius, e.radius, k), mix(s.phi, e.phi, k), s.theta + dth * k)).add(this.orbit.target); this.camera.lookAt(this.orbit.target); if (f.t >= 1) this.fly = null; busy = true; } else if (this.mode === 'orbit') this.orbit.update();
    if (this.guide) { this.at = null; if (this.guided(real)) busy = true; }      // a slow device shows fewer pictures, not a slower walk
    else if (this.mode === 'inside' && this.steps(real)) { busy = true; if (this.room !== this.roomAt(toHouse(this.camera.position))) this.say('moved', { room: this.roomAt(toHouse(this.camera.position)) }); }
    if (this.moving.length && this.animate(real)) busy = true; if (this.expose(real)) busy = true; this.u.uCut.value = this.cut; if (this.capMesh) { const c = this.meta.cut, l = Math.round((this.cut - c.z0) / c.dz); this.capMesh.visible = this.mode === 'orbit' && l >= 0 && l < c.n; this.capMesh.material.uniforms.uLayer.value = l; this.capMesh.position.z = this.cut; }
    if (busy) { this.touch(1); if (this.mode === 'inside') this.shown(); } else if (this.spin && now - (this.drawn || 0) > 32) this.touch(1);      // a turning record alone: 30 pictures a second, and none after 40 quiet seconds
    if (this.dirty <= 0) return; this.dirty--; this.drawn = now; this.u.uEye.value.set(...toHouse(this.camera.position)); this.u.uTime.value = this.motion ? now % 1000 / 1000 : 0; this.reflect(); if (this.probe) this.timing(); else this.renderer.render(this.scene, this.camera); this.frames = (this.frames || 0) + 1;
  }
}
