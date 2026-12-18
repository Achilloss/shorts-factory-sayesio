// Renders a skit: node skits/render.js out/skits/<slug> [--stills 30,200,...]
const http = require('http'), fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const { chromium } = require('playwright');
const ROOT = path.resolve(__dirname, '..');
const outdir = path.resolve(process.argv[2]);
const si = process.argv.indexOf('--stills');
const stills = si > 0 ? process.argv[si + 1].split(',').map(Number) : null;
const types = { '.js': 'text/javascript', '.html': 'text/html', '.ttf': 'font/ttf' };

const srv = http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(ROOT) || !fs.existsSync(p)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': types[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
}).listen(0, async () => {
  const port = srv.address().port;
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const page = await browser.newPage();
  page.on('console', m => console.log('[page]', m.text()));
  page.on('pageerror', e => console.log('[page error]', e.message));
  await page.goto(`http://127.0.0.1:${port}/skits/render/index.html`);
  await page.waitForFunction(() => window.setup);
  const tl = JSON.parse(fs.readFileSync(path.join(outdir, 'timeline.json')));
  const n = await page.evaluate(t => window.setup(t), tl);
  if (process.env.DBG) await page.evaluate(() => { window.DBG = 1; });
  if (stills) {
    for (const f of stills) {
      const b64 = await page.evaluate(f => window.frame(f), f);
      fs.writeFileSync(path.join(outdir, `still_${f}.jpg`), Buffer.from(b64, 'base64'));
    }
  } else {
    const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(tl.fps), '-c:v', 'mjpeg', '-i', '-',
      '-i', path.join(outdir, 'audio.wav'), '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
      '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', path.join(outdir, 'video.mp4')], { stdio: ['pipe', 'inherit', 'inherit'] });
    const t0 = Date.now();
    for (let f = 0; f < n; f++) {
      const b64 = await page.evaluate(f => window.frame(f), f);
      if (!ff.stdin.write(Buffer.from(b64, 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
      if (f % 60 === 0) console.log(`frame ${f}/${n}  ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
    ff.stdin.end();
    await new Promise(r => ff.on('close', r));
    console.log('video ->', path.join(outdir, 'video.mp4'));
  }
  await browser.close(); srv.close();
});
