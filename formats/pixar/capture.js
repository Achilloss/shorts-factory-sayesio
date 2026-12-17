// Render frames [a, b) of a page at FPS to outDir/fNNNN.png (headless Chromium, SwiftShader WebGL).
const { chromium } = require('playwright');
(async () => {
  const [url, outDir, a, b, fps] = [process.argv[2], process.argv[3], +process.argv[4], +process.argv[5], +process.argv[6] || 30];
  const fs = require('fs');
  const br = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await br.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => console.log('error:', e.message));
  await p.goto(url);
  await p.waitForFunction('window.ready === true', null, { timeout: 60000 });
  for (let f = a; f < b; f++) {
    const out = `${outDir}/f${String(f).padStart(4, '0')}.png`;
    if (fs.existsSync(out)) continue;
    await p.evaluate(t => window.renderAt(t), f / fps);
    await p.screenshot({ path: out });
    if (f % 50 === 0) console.log('frame', f);
  }
  await br.close();
})();
