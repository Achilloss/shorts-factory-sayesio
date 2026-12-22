// Render an episode's scene.html frame by frame (headless Chromium) and pipe JPEG frames to ffmpeg.
//   node render.js ep01 still 3.0 10.5 ...      -> build/still_<t>.jpg   (screen time)
//   node render.js ep01 video [fps] [from] [to] -> build/frames.mp4 + build/events.json
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path'), { spawn } = require('child_process');

const [ep, mode, ...rest] = process.argv.slice(2);
const ROOT = __dirname, BUILD = path.join(ROOT, ep, 'build');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg' };

const server = http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': TYPES[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});

(async () => {
  await new Promise(r => server.listen(0, r));
  const port = server.address().port;
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  page.on('console', m => console.log('[page]', m.text()));
  page.on('pageerror', e => console.log('[pageerror]', e.message));
  await page.goto(`http://localhost:${port}/${ep}/scene.html`);
  await page.waitForFunction('window.ready === true', null, { timeout: 120000 });
  await page.waitForTimeout(500);

  if (process.env.CAM) await page.evaluate(c => { window.overrideCam = JSON.parse(c); }, process.env.CAM);
  if (mode === 'info') {
    fs.writeFileSync(path.join(BUILD, 'edit.json'), JSON.stringify(await page.evaluate(() => window.edit())));
    console.log('DURATION', await page.evaluate(() => window.DURATION));
  } else if (mode === 'still') {
    for (const t of rest.map(Number)) {
      // physics needs to be stepped from 0; renderAt handles that.
      const t0 = Date.now();
      await page.evaluate(t => window.renderAt(t), t);
      await page.screenshot({ path: path.join(BUILD, `still_${t}.jpg`), type: 'jpeg', quality: 88 });
      console.log(`still ${t} (${Date.now() - t0} ms)`);
    }
    console.log('events', JSON.stringify(await page.evaluate(() => window.events())));
  } else {
    const dur = await page.evaluate(() => window.DURATION);
    const fps = Number(rest[0] || 30), from = Number(rest[1] || 0), to = Math.min(dur, Number(rest[2] || dur));
    const out = path.join(BUILD, rest[3] || 'frames.mp4');
    const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    const n = Math.round((to - from) * fps), t0 = Date.now();
    for (let i = 0; i < n; i++) {
      const t = from + i / fps;
      await page.evaluate(t => window.renderAt(t), t);
      const buf = await page.screenshot({ type: 'jpeg', quality: 93 });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (i % 60 === 0) console.log(`frame ${i}/${n}  t=${t.toFixed(2)}  ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
    ff.stdin.end();
    await new Promise(r => ff.on('close', r));
    const ev = await page.evaluate(() => window.events());
    if (ev.length) fs.writeFileSync(path.join(BUILD, 'events.json'), JSON.stringify(ev));
    fs.writeFileSync(path.join(BUILD, 'edit.json'), JSON.stringify(await page.evaluate(() => window.edit())));
    console.log('done', out);
  }
  await browser.close(); server.close();
})();
