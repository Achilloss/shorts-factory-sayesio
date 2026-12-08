// usage: node render.js outDir w h startFrame endFrame step
const { chromium } = require('playwright'); const fs=require('fs');
(async()=>{
  const [out,w,h,a,b,step]=[process.argv[2],+process.argv[3],+process.argv[4],+process.argv[5],+process.argv[6],+(process.argv[7]||1)];
  fs.mkdirSync(out,{recursive:true});
  const br=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--enable-webgl']});
  const p=await br.newPage({viewport:{width:w,height:h}});
  p.on('pageerror',e=>console.log('PAGEERR',e.message.slice(0,300)));
  p.on('console',m=>{if(m.type()==='error')console.log('ERR',m.text().slice(0,200))});
  await p.goto(`http://localhost:8766/index.html?w=${w}&h=${h}`);
  await p.waitForFunction('window.__ready',null,{timeout:120000});
  for(let f=a;f<b;f+=step){
    const t0=Date.now();
    const d=await p.evaluate(t=>{window.renderAt(t);return document.querySelector('canvas').toDataURL('image/jpeg',0.93)},f/24);
    fs.writeFileSync(`${out}/f${String(f).padStart(4,'0')}.jpg`,Buffer.from(d.split(',')[1],'base64'));
    if(f===a)console.log('first frame ms',Date.now()-t0);
  }
  await br.close();
})();
