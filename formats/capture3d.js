// Renders formats/lowpoly.html frame by frame in headless Chromium (WebGL via SwiftShader).
const { chromium } = require('playwright');
(async () => {
  const [url, outDir, n, fps] = [process.argv[2], process.argv[3], +process.argv[4], +process.argv[5]];
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('console', m => console.log('page:', m.text()));
  p.on('pageerror', e => console.log('error:', e.message));
  await p.goto(url);
  await p.waitForFunction('window.ready === true', null, { timeout: 30000 });
  for (let f = 0; f < n; f++) {
    await p.evaluate(t => window.renderAt(t), f / fps);
    await p.screenshot({ path: `${outDir}/f${String(f).padStart(4, '0')}.png` });
    if (f % 40 === 0) console.log('frame', f);
  }
  await b.close();
})();
