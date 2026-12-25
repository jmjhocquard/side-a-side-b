// Photographs local pages with headless Chrome once they say READY. No packages: node 22 or later.
//   node shot.mjs PROFILE_DIR JOBS.json     JOBS: [{ url, w, h, png } or { url, pre }]   pre: save the text of <pre> instead
import { spawn } from 'node:child_process'; import { readFileSync, writeFileSync, rmSync, existsSync } from 'node:fs'; import path from 'node:path';
const [dir, file] = process.argv.slice(2), jobs = JSON.parse(readFileSync(file, 'utf8')), many = +(process.env.JOBS || 2), wait = ms => new Promise(q => setTimeout(q, ms));
const exe = process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe', port = path.join(dir, 'DevToolsActivePort'); rmSync(port, { force: true });
const chrome = spawn(exe, ['--headless=new', '--disable-gpu', '--allow-file-access-from-files', '--hide-scrollbars', '--no-first-run', '--remote-debugging-port=0', '--remote-debugging-address=127.0.0.1', `--user-data-dir=${dir}`, 'about:blank'], { stdio: 'ignore' });
let bad = 0;
try {
  for (let i = 0; i < 200 && !existsSync(port); i++) await wait(100); await wait(200);
  const [p, ws] = readFileSync(port, 'utf8').trim().split('\n'), s = new WebSocket(`ws://127.0.0.1:${p}${ws}`), open = new Map(); let id = 0;
  await new Promise((ok, no) => { s.onopen = ok; s.onerror = () => no(new Error('no connection to Chrome')); });
  s.onmessage = e => { const m = JSON.parse(e.data), q = open.get(m.id); if (!q) return; open.delete(m.id); m.error ? q[1](new Error(m.error.message)) : q[0](m.result); };
  const send = (method, params = {}, sessionId) => new Promise((ok, no) => { open.set(++id, [ok, no]); s.send(JSON.stringify({ id, method, params, sessionId })); });
  const run = async j => {
    const t0 = Date.now(), { targetId } = await send('Target.createTarget', { url: 'about:blank' }), { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true }), ev = async x => (await send('Runtime.evaluate', { expression: x, returnByValue: true }, sessionId)).result.value;
    if (j.w) await send('Emulation.setDeviceMetricsOverride', { width: j.w, height: j.h, deviceScaleFactor: 1, mobile: false }, sessionId); await send('Page.navigate', { url: j.url }, sessionId);
    let t = ''; while (!['READY', 'ERROR'].includes(t)) { if (Date.now() - t0 > 900000) { t = 'ERROR'; break; } await wait(150); t = await ev('document.title').catch(() => ''); }
    const err = await ev('(document.querySelector("pre")?.textContent.startsWith("ERROR") ? document.querySelector("pre").textContent : "") + [...document.querySelectorAll("text[fill=red]")].map(e => e.textContent).join("\\n")');
    if (t === 'ERROR' || err) { await send('Target.closeTarget', { targetId }); throw new Error(err || 'timed out'); }
    if (j.pre) writeFileSync(j.pre, await ev('document.querySelector("pre").textContent')); else { await wait(250); const { data } = await send('Page.captureScreenshot', { format: 'png', clip: { x: 0, y: 0, width: j.w, height: j.h, scale: 1 }, captureBeyondViewport: true }, sessionId); writeFileSync(j.png, Buffer.from(data, 'base64')); }
    console.log('OK', path.basename(j.png || j.pre), ((Date.now() - t0) / 1000).toFixed(1) + ' s'); await send('Target.closeTarget', { targetId });
  };
  const q = jobs.slice(); await Promise.all(Array.from({ length: Math.min(many, q.length) }, async () => { while (q.length) { const j = q.shift(); try { await run(j); } catch (e) { if (!j.twice) { console.log('AGAIN', path.basename(j.png || j.pre), e.message.split('\n')[0]); j.twice = 1; q.push(j); } else { bad++; console.log('ERROR', j.png || j.pre, e.message); } } } }));
  await send('Browser.close').catch(() => 0); s.close();
} catch (e) { bad++; console.log('ERROR', e.message); } finally { chrome.kill(); }
process.exit(bad ? 1 : 0);
