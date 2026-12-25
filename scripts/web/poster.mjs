// The first picture of the page is the model itself, photographed in the browser, so nothing jumps when the 3D view takes over.
//   NODE_PATH_WEB=folder with playwright  node scripts/web/poster.mjs http://127.0.0.1:8123/ site/media
import { createRequire } from 'node:module'; import { join, resolve } from 'node:path'; import { execFileSync } from 'node:child_process'; import { rmSync } from 'node:fs';
const { chromium } = createRequire(join(resolve(process.env.NODE_PATH_WEB || '.'), 'x.js'))('playwright'), [url, out] = process.argv.slice(2);
const b = await chromium.launch({ headless: true, args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] });
for (const [name, width, height] of [['poster', 1920, 1200], ['poster_tall', 1000, 1800]]) {
  const p = await (await b.newContext({ viewport: { width, height }, reducedMotion: 'reduce' })).newPage(); await p.goto(url); await p.addStyleTag({ content: '#stage{height:100vh!important;max-height:none!important}#stage>:not(#frame){visibility:hidden!important}#menu{display:none!important}' });
  await p.waitForFunction(() => document.querySelector('#stage').dataset.state === 'done', null, { timeout: 120000 }); await p.waitForTimeout(1500); const f = join(out, name + '.png'); await p.screenshot({ path: f }); execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', f, '-c:v', 'libwebp', '-quality', '84', join(out, name + '.webp')]); rmSync(f); console.log('POSTER', name, width, height); await p.close();
}
await b.close();
