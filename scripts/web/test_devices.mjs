// The whole visit on phones and tablets, and every film really played: picture, sound, seeking, end.
// Phones and tablets are simulated by Playwright (screen, touch, browser engine); they are not real devices.
//   NODE_PATH_WEB=folder with playwright  node scripts/web/test_devices.mjs http://127.0.0.1:8123/ OUTDIR chromium|firefox|webkit [report.json]
//   ONLY="iPhone 16" visits with that device only
import { createRequire } from 'node:module'; import { join, resolve } from 'node:path'; import { writeFileSync, mkdirSync } from 'node:fs';
const pw = createRequire(join(resolve(process.env.NODE_PATH_WEB || '.'), 'x.js'))('playwright'), [url, out, name = 'chromium', file] = process.argv.slice(2);
mkdirSync(out, { recursive: true });
// Loudest moment within 1.5 s of what the film really puts out; null where the browser has no Web Audio (WebKit as Playwright builds it for Windows)
const PEAK = async i => { if (!window.AudioContext) return null; const v = document.querySelectorAll('video')[i], c = new AudioContext(), a = c.createAnalyser(); c.createMediaElementSource(v).connect(a); a.connect(c.destination); await Promise.race([c.resume(), new Promise(r => setTimeout(r, 2000))]); let m = 0; const d = new Float32Array(a.fftSize); for (let k = 0; k < 25; k++) { a.getFloatTimeDomainData(d); for (const x of d) m = Math.max(m, Math.abs(x)); await new Promise(r => setTimeout(r, 60)); } return m; };
const LENGTH = { showcase: 60.5, walkthrough: 186, loop: 9 }, SILENT = ['loop'];
const DEVICES = { chromium: ['Desktop', 'Pixel 9', 'Galaxy Tab S9 landscape'], firefox: ['Desktop', 'Phone 412 x 915'], webkit: ['Desktop', 'iPhone 16', 'iPhone 16 landscape', 'iPad Pro 11'] }[name];
const R = {}; let bad = 0;
const b = await pw[name].launch({ headless: true, args: name === 'chromium' ? ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] : [] });

for (const device of DEVICES.filter(d => !process.env.ONLY || d === process.env.ONLY)) {
  const desktop = device === 'Desktop', { defaultBrowserType, ...known } = pw.devices[device] || {}, r = R[device] = {}, tag = join(out, `${name}_${device.replace(/\W+/g, '_')}`);
  const ok = (k, v, note = '') => { r[k] = v ? note || true : false; if (!v) bad++; console.log(name, '|', device, '|', v ? 'ok  ' : 'FAIL', k, note); };
  const step = async (k, f) => { try { await f(); } catch (e) { ok(k, false, e.message.split('\n')[0].slice(0, 200)); console.log(e.message.split('\n').slice(1).join('\n').slice(0, 2500)); } };
  const c = await b.newContext(desktop ? { viewport: { width: 1440, height: 900 } } : pw.devices[device] ? known : { viewport: { width: 412, height: 915 }, hasTouch: true });
  const p = await c.newPage(), wrong = [], lost = []; p.on('pageerror', e => wrong.push(e.message)); p.on('response', q => q.status() >= 400 && lost.push(q.status() + ' ' + q.url()));
  const press = s => desktop ? p.click(s) : p.tap(s), shot = n => p.screenshot({ path: `${tag}_${n}.png` }), H = f => p.evaluate(f);

  if (!desktop) await step('visit', async () => {
    const t0 = Date.now(); await p.goto(url); await p.waitForFunction(() => ['ready', 'done'].includes(document.querySelector('#stage').dataset.state), null, { timeout: 120000 }); ok('3D view starts', true, ((Date.now() - t0) / 1000).toFixed(1) + ' s');
    await p.waitForFunction(() => !document.querySelector('#enter').disabled, null, { timeout: 120000 }); await p.waitForTimeout(1200); await shot('1_house');
    // the title is hidden for a moment: behind it there must be nothing but the plain background
    const box = await H(() => { const e = document.querySelector('.head'), q = [...e.children].map(k => k.getBoundingClientRect()).filter(k => k.width > 2 && k.height > 2), g = document.createRange(); g.selectNodeContents(e.querySelector('p')); const t = g.getBoundingClientRect(), all = t.width ? [...q.filter(k => k.width < 300), t] : q; e.style.visibility = 'hidden'; return { x: Math.min(...all.map(k => k.left)), y: Math.min(...all.map(k => k.top)), r: Math.max(...all.map(k => k.right)), b: Math.max(...all.map(k => k.bottom)) }; });
    const png = (await p.screenshot({ clip: { x: box.x, y: box.y, width: box.r - box.x, height: box.b - box.y } })).toString('base64'); await H(() => { document.querySelector('.head').style.visibility = ''; });
    const spread = await p.evaluate(async s => { const m = new Image(); m.src = 'data:image/png;base64,' + s; await m.decode(); const g = document.createElement('canvas'); g.width = m.width; g.height = m.height; const x = g.getContext('2d'); x.drawImage(m, 0, 0); const d = x.getImageData(0, 0, m.width, m.height).data; let n = 0; for (let k = 0; k < d.length; k += 4) if (Math.abs(d[k] - d[0]) + Math.abs(d[k + 1] - d[1]) + Math.abs(d[k + 2] - d[2]) > 40) n++; return n / (d.length / 4); }, png);
    ok('the house does not stand behind the title', spread < .01, (spread * 100).toFixed(1) + ' % covered');
    const small = await H(() => [...document.querySelectorAll('#dock button, #dock select, #menu a')].filter(e => e.getClientRects().length).map(e => { const q = e.getBoundingClientRect(); return [Math.round(Math.min(q.width, q.height)), e.textContent.trim().slice(0, 20) || e.id]; }).sort((a, c) => a[0] - c[0])[0]);
    ok('controls are large enough for a finger (24 px at least)', small[0] >= 24, `smallest ${small.join(' px, ')}`);
    await press('[data-time-to="1"]'); await p.waitForTimeout(2200); ok('night', await H(() => window.house.night > .98)); await shot('2_night');
    await press('[data-floor="venue"]'); await p.waitForTimeout(2600); ok('cut to the basement', await H(() => document.querySelector('[data-floor="venue"]').getAttribute('aria-pressed') === 'true')); await shot('3_basement');
    await press('[data-floor="all"]'); await press('[data-time-to="0"]'); await p.waitForTimeout(2200);
    await press('#enter'); await p.waitForTimeout(1300); ok('goes inside, walking buttons are there', await H(() => window.house.mode === 'inside') && await p.isVisible('#pad'));
    const at = () => H(() => window.house.camera.position.toArray()), far = (a, q) => Math.hypot(a[0] - q[0], a[2] - q[2]), a = await at(), q = await p.locator('[data-hold="f"]').boundingBox();
    await p.mouse.move(q.x + q.width / 2, q.y + q.height / 2); await p.mouse.down(); await p.waitForTimeout(1200); await p.mouse.up(); await p.waitForTimeout(300); const e = await at(); ok('walks while the button is held', far(a, e) > .4, far(a, e).toFixed(2) + ' m'); ok('and stops', far(e, (await p.waitForTimeout(500), await at())) < .05);
    const keys = await H(() => [...document.querySelectorAll('#go option')].map(o => o.value)), loft = keys.find(k => /^Loft/.test(k));
    for (const k of ['Shop', loft, 'Venue']) { await p.selectOption('#go', k); await p.waitForTimeout(1500); ok('place ' + k, await H(() => window.house.mode === 'inside') && !!(await p.textContent('#where b')), await p.textContent('#where b')); await shot('4_' + k); }
    await press('#guide'); await p.waitForTimeout(2500); ok('guided walk', await H(() => window.house.guide?.t > 1)); await press('#leave'); await p.waitForTimeout(1200); ok('back outside', await H(() => window.house.mode === 'orbit'));
    await p.locator('#crate button').nth(3).scrollIntoViewIfNeeded(); await p.locator('#crate button').nth(3).tap(); await p.waitForSelector('#record[open]'); await p.waitForTimeout(600); await shot('5_record'); await press('#record .close'); await p.waitForTimeout(300); ok('a record opens and closes', !await p.isVisible('#record'));
    ok('nothing sticks out sideways', await H(() => document.documentElement.scrollWidth <= innerWidth + 1));
  });
  else await p.goto(url);

  const films = await H(() => [...document.querySelectorAll('video')].map(v => v.getAttribute('src').replace(/.*\/|\.mp4/g, '')));
  ok('films on the page', films.length > 0, films.join(', '));
  for (const [i, f] of films.entries()) await step('film ' + f, async () => {
    const v = p.locator('video').nth(i); await v.scrollIntoViewIfNeeded(); await p.waitForTimeout(500); await shot('6_film_' + f + '_before');
    // sound may only start after a real press, so the film is started by one
    await p.evaluate(i => { const v = document.querySelectorAll('video')[i]; v.ended_ = 0; v.addEventListener('ended', () => v.ended_++); document.addEventListener('pointerup', () => v.play().catch(e => { v.why = e.message; }), { once: true }); }, i);
    const cap = p.locator('.films figcaption').nth(i); desktop ? await cap.click() : await cap.tap();
    await p.waitForFunction(i => document.querySelectorAll('video')[i].currentTime > .3 || document.querySelectorAll('video')[i].why, i, { timeout: 30000 });
    const s = () => p.evaluate(i => { const v = document.querySelectorAll('video')[i], q = v.getVideoPlaybackQuality?.() || {}, g = document.createElement('canvas'); g.width = 32; g.height = 18; const x = g.getContext('2d'); x.drawImage(v, 0, 0, 32, 18); const d = x.getImageData(0, 0, 32, 18).data; let l = 0; for (let k = 0; k < d.length; k += 4) l += (d[k] + d[k + 1] + d[k + 2]) / 3; return { t: v.currentTime, n: v.duration, w: v.videoWidth, h: v.videoHeight, light: l / (d.length / 4), muted: v.muted, all: q.totalVideoFrames, drop: q.droppedVideoFrames, why: v.why, ended: v.ended_, err: v.error?.message }; }, i);
    const a = await s(); await p.waitForTimeout(2500); const e = await s(); ok(`${f}: plays`, !e.why && !e.err && e.t - a.t > 1.6, `${e.w} x ${e.h}, ${(e.t - a.t).toFixed(1)} s in 2.5 s, ${e.drop ?? '?'} of ${e.all ?? '?'} pictures dropped ${e.why || ''}`);
    ok(`${f}: length`, Math.abs(e.n - LENGTH[f]) < .1, e.n.toFixed(2) + ' s'); const peak = await p.evaluate(PEAK, i), quiet = SILENT.includes(f);
    if (peak === null) ok(`${f}: sound`, !e.muted, 'not muted; the level cannot be measured in this browser'); else ok(`${f}: ${quiet ? 'silent, as written' : 'has sound'}`, quiet ? peak < 1e-4 : peak > .02 && !e.muted, `peak ${peak.toFixed(3)}`);
    for (const [k, part] of [.35, .7].entries()) { await p.evaluate(([i, t]) => new Promise((y, n) => { const v = document.querySelectorAll('video')[i]; v.addEventListener('seeked', y, { once: true }); setTimeout(() => n(Error('seeking takes more than 20 s')), 20000); v.currentTime = t; }), [i, LENGTH[f] * part]); await p.waitForTimeout(900); const z = await s(); ok(`${f}: jump to ${(LENGTH[f] * part).toFixed(0)} s`, z.t >= LENGTH[f] * part && z.t < LENGTH[f] * part + 3 && z.light > 4, `picture brightness ${z.light.toFixed(0)}`); await v.scrollIntoViewIfNeeded(); await shot(`6_film_${f}_${k + 1}`); }
    if (!SILENT.includes(f)) { await p.evaluate(([i, t]) => { document.querySelectorAll('video')[i].currentTime = t; }, [i, LENGTH[f] - 2]); await p.waitForFunction(i => document.querySelectorAll('video')[i].ended, i, { timeout: 20000 }); ok(`${f}: ends`, true); }
    else { const z = await s(); await p.waitForFunction(([i, t]) => document.querySelectorAll('video')[i].currentTime < t, [i, z.t - 1], { timeout: 20000 }); ok(`${f}: starts again by itself`, true); }
    await p.evaluate(i => document.querySelectorAll('video')[i].pause(), i);
  });
  ok('no script error, no lost file', !wrong.length && !lost.length, [...wrong, ...lost].slice(0, 3).join(' ; ')); await c.close();
}
await b.close(); console.log(name, 'devices', bad ? bad + ' FAILED' : 'ALL OK'); if (file) writeFileSync(file, JSON.stringify(R, null, 1)); process.exit(bad ? 1 : 0);
