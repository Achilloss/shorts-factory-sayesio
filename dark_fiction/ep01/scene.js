// DARK FICTION — Episode 1: BREATH
// Blocky "cube-head" characters with photoreal faces, a moonlit room, a mirror-like TV,
// breath in the cold air, and a rigid-body vase. Everything is a pure function of time t,
// except physics, which is stepped forward deterministically.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { Reflector } from 'three/addons/objects/Reflector.js';
import * as CANNON from 'cannon-es';

const W = 1080, H = 1920, FPS = 30;
const LINES = await (await fetch('build/lines.json')).json();
const FACES = await (await fetch('build/faces/faces.json')).json();

// ---------------------------------------------------------------- timeline
const CUE = { L1: 2.4, L2: 6.5, L3: 10.3, L4: 13.7, L5: 19.4, L6: 24.3, L7: 27.0, L8: 44.35, L9: 47.6 };
const SPEAKER = { walter: 'WALTER', kyle: 'KYLE', dana: 'DANA' };
const END = 52.0, BLACK = 49.4, REVEAL = 41.75;

// ---------------------------------------------------------------- helpers
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const smooth = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const lerp = (a, b, k) => a + (b - a) * k;
// keyframes [[t, v], ...] with smoothstep easing between keys
function kf(t, ks) {
  if (t <= ks[0][0]) return ks[0][1];
  for (let i = 1; i < ks.length; i++) {
    if (t <= ks[i][0]) {
      const [t0, v0] = ks[i - 1], [t1, v1] = ks[i];
      return lerp(v0, v1, smooth((t - t0) / (t1 - t0)));
    }
  }
  return ks[ks.length - 1][1];
}
function rng(seed) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
const noise = (t, f, seed) => Math.sin(t * f + seed) * 0.6 + Math.sin(t * f * 2.31 + seed * 1.7) * 0.3 + Math.sin(t * f * 5.17 + seed * 3.1) * 0.1;

function canvasTex(w, h, draw, repeat = [1, 1], srgb = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat);
  t.anisotropy = 8;
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
function speckle(ctx, w, h, n, alpha, r = rng(3)) {
  for (let i = 0; i < n; i++) {
    const v = Math.floor(r() * 255);
    ctx.fillStyle = `rgba(${v},${v},${v},${alpha})`;
    ctx.fillRect(r() * w, r() * h, 1 + r() * 2, 1 + r() * 2);
  }
}
const fabric = (base, seed = 1) => canvasTex(256, 256, (c, w, h) => {
  c.fillStyle = base; c.fillRect(0, 0, w, h);
  const r = rng(seed);
  for (let y = 0; y < h; y += 2) { c.fillStyle = `rgba(0,0,0,${0.05 + r() * 0.06})`; c.fillRect(0, y, w, 1); }
  for (let x = 0; x < w; x += 3) { c.fillStyle = `rgba(255,255,255,${0.02 + r() * 0.03})`; c.fillRect(x, 0, 1, h); }
  speckle(c, w, h, 2500, 0.06, r);
}, [2, 2]);

// ---------------------------------------------------------------- renderer / scene
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.62;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.getElementById('wrap').prepend(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x020306);
scene.fog = new THREE.FogExp2(0x05070d, 0.022);

const camera = new THREE.PerspectiveCamera(45, W / H, 0.05, 80);
// layers: 0 = world, 1 = what only the dead see in the mirror (partners + body), 2 = Kyle (the ghost)
camera.layers.set(0); camera.layers.enable(2);

// ---------------------------------------------------------------- lights
const moon = new THREE.DirectionalLight(0xa9bcff, 3.2);
moon.position.set(17, 15, 3); moon.target.position.set(-2, 0, -2);
moon.castShadow = true;
moon.shadow.mapSize.set(2048, 2048);
Object.assign(moon.shadow.camera, { left: -13, right: 13, top: 13, bottom: -13, near: 1, far: 50 });
moon.shadow.bias = -0.0004; moon.shadow.normalBias = 0.03; moon.shadow.radius = 3;
scene.add(moon, moon.target);
const hemi = new THREE.HemisphereLight(0x3a4c74, 0x0e0b09, 0.95);
scene.add(hemi);
const lampLight = new THREE.PointLight(0xffd6b8, 5, 14, 1.8);
lampLight.position.set(6.9, 3.4, -0.6);
scene.add(lampLight);
const fill = new THREE.SpotLight(0x6f86c9, 40, 30, 0.7, 0.8, 1.5);   // cool bounce off the floor in the beam
fill.position.set(0, 0.5, 0); fill.target.position.set(-2, 6, -3);
scene.add(fill, fill.target);
const hall = new THREE.SpotLight(0x8fa2d8, 160, 18, 0.75, 0.9, 1.4);
hall.position.set(-5.0, 6.6, -9.6); hall.target.position.set(-5.4, 0, -4.4);
hall.castShadow = true; hall.shadow.mapSize.set(1024, 1024); hall.shadow.bias = -0.0005;
scene.add(hall, hall.target);
const keyL = new THREE.SpotLight(0xaebdf0, 55, 0, 0.32, 1.0, 1.4);
scene.add(keyL, keyL.target);
for (const l of [moon, hemi, lampLight, fill, keyL, hall]) l.layers.enableAll();

// ---------------------------------------------------------------- room
const room = new THREE.Group(); scene.add(room);
const RW = 9, RD = 8, RH = 9;           // half width (x), half depth (z), height

const floorTex = canvasTex(1024, 1024, (c, w, h) => {
  const r = rng(11), plank = 64;
  for (let y = 0; y < h; y += plank) {
    let x = -r() * 300;
    while (x < w) {
      const len = 260 + r() * 340, tone = 70 + r() * 35;
      c.fillStyle = `rgb(${tone},${tone * 0.62},${tone * 0.4})`; c.fillRect(x, y, len, plank);
      for (let g = 0; g < 26; g++) {
        c.strokeStyle = `rgba(30,15,6,${0.05 + r() * 0.12})`; c.lineWidth = 1 + r() * 2;
        c.beginPath(); const gy = y + r() * plank; c.moveTo(x, gy);
        c.bezierCurveTo(x + len * .3, gy + (r() - .5) * 10, x + len * .6, gy + (r() - .5) * 10, x + len, gy + (r() - .5) * 6); c.stroke();
      }
      c.fillStyle = 'rgba(10,5,2,.85)'; c.fillRect(x, y, 3, plank);
      x += len;
    }
    c.fillStyle = 'rgba(10,5,2,.9)'; c.fillRect(0, y, w, 3);
  }
  speckle(c, w, h, 9000, 0.05, r);
}, [3, 3]);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(RW * 2, RD * 2),
  new THREE.MeshStandardMaterial({ map: floorTex, roughness: 0.55, metalness: 0.0 }));
floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; room.add(floor);

const wallTex = canvasTex(512, 512, (c, w, h) => {
  c.fillStyle = '#3d3a33'; c.fillRect(0, 0, w, h);
  const r = rng(5);
  for (let x = 0; x < w; x += 64) {
    c.fillStyle = 'rgba(25,22,18,.35)'; c.fillRect(x, 0, 30, h);
    for (let y = 0; y < h; y += 64) {
      c.strokeStyle = 'rgba(110,100,80,.18)'; c.lineWidth = 2;
      c.beginPath(); c.ellipse(x + 47, y + 32, 9, 20, 0, 0, Math.PI * 2); c.stroke();
    }
  }
  for (let i = 0; i < 60; i++) {   // stains
    const g = c.createRadialGradient(0, 0, 0, 0, 0, 30 + r() * 80);
    g.addColorStop(0, 'rgba(20,16,10,.18)'); g.addColorStop(1, 'rgba(20,16,10,0)');
    c.save(); c.translate(r() * w, r() * h); c.fillStyle = g; c.fillRect(-120, -120, 240, 240); c.restore();
  }
  speckle(c, w, h, 6000, 0.05, r);
}, [4, 2]);
const wallMat = new THREE.MeshStandardMaterial({ map: wallTex, roughness: 0.92 });
const trimMat = new THREE.MeshStandardMaterial({ color: 0x1e1812, roughness: 0.6 });
function box(w, h, d, mat, x, y, z, parent = room, cast = true) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  m.position.set(x, y, z); m.castShadow = cast; m.receiveShadow = true; parent.add(m); return m;
}
// back wall (z=-RD) with door opening x∈[-6.3,-3.7], y<6.4
box(RW * 2, RH - 6.4, 0.3, wallMat, 0, 6.4 + (RH - 6.4) / 2, -RD);
box(RW - 6.3, 6.4, 0.3, wallMat, -RW + (RW - 6.3) / 2, 3.2, -RD);
box(RW + 3.7, 6.4, 0.3, wallMat, -3.7 + (RW + 3.7) / 2, 3.2, -RD);
// front wall (z=+RD)
box(RW * 2, RH, 0.3, wallMat, 0, RH / 2, RD);
// left wall
box(0.3, RH, RD * 2, wallMat, -RW, RH / 2, 0);
// right wall with window z∈[-1.5,2.5], y∈[2.8,7.6]
box(0.3, 2.8, RD * 2, wallMat, RW, 1.4, 0);
box(0.3, RH - 7.6, RD * 2, wallMat, RW, 7.6 + (RH - 7.6) / 2, 0);
box(0.3, 4.8, RD - 1.5, wallMat, RW, 5.2, -1.5 - (RD - 1.5) / 2);
box(0.3, 4.8, RD - 2.5, wallMat, RW, 5.2, 2.5 + (RD - 2.5) / 2);
const ceil = new THREE.Mesh(new THREE.PlaneGeometry(RW * 2, RD * 2), new THREE.MeshStandardMaterial({ color: 0x1b1a18, roughness: 1 }));
ceil.rotation.x = Math.PI / 2; ceil.position.y = RH; room.add(ceil);
// skirting boards
box(RW * 2, 0.5, 0.12, trimMat, 0, 0.25, RD - 0.2, room, false);
box(0.12, 0.5, RD * 2, trimMat, -RW + 0.2, 0.25, 0, room, false);
// window frame + mullions
const frameMat = new THREE.MeshStandardMaterial({ color: 0x2a2219, roughness: 0.7 });
box(0.35, 0.25, 4.3, frameMat, RW - 0.05, 2.8, 0.5); box(0.35, 0.25, 4.3, frameMat, RW - 0.05, 7.6, 0.5);
box(0.35, 5.0, 0.22, frameMat, RW - 0.05, 5.2, -1.55); box(0.35, 5.0, 0.22, frameMat, RW - 0.05, 5.2, 2.55);
box(0.2, 4.8, 0.12, frameMat, RW - 0.05, 5.2, 0.5); box(0.2, 0.12, 4.0, frameMat, RW - 0.05, 5.2, 0.5);
const sill = box(0.9, 0.15, 4.6, frameMat, RW - 0.35, 2.72, 0.5);
// night outside: sky, moon, bare branches
const skyTex = canvasTex(1024, 1024, (c, w, h) => {
  const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#0b1430'); g.addColorStop(1, '#2a3550');
  c.fillStyle = g; c.fillRect(0, 0, w, h);
  const m = c.createRadialGradient(640, 300, 10, 640, 300, 260);
  m.addColorStop(0, 'rgba(255,255,240,1)'); m.addColorStop(0.18, 'rgba(235,240,255,.95)'); m.addColorStop(0.22, 'rgba(160,180,230,.35)'); m.addColorStop(1, 'rgba(60,80,140,0)');
  c.fillStyle = m; c.fillRect(0, 0, w, h);
  const r = rng(9);
  c.strokeStyle = '#05070c'; c.lineCap = 'round';
  const branch = (x, y, a, len, wdt, d) => {
    if (d > 7 || len < 6) return;
    const x2 = x + Math.cos(a) * len, y2 = y + Math.sin(a) * len;
    c.lineWidth = wdt; c.beginPath(); c.moveTo(x, y); c.lineTo(x2, y2); c.stroke();
    branch(x2, y2, a - 0.3 - r() * 0.4, len * (0.62 + r() * 0.2), wdt * 0.68, d + 1);
    branch(x2, y2, a + 0.3 + r() * 0.4, len * (0.62 + r() * 0.2), wdt * 0.68, d + 1);
  };
  branch(150, 1024, -1.35, 260, 34, 0); branch(980, 1024, -1.9, 220, 26, 0);
}, [1, 1]);
const sky = new THREE.Mesh(new THREE.PlaneGeometry(16, 12), new THREE.MeshBasicMaterial({ map: skyTex, fog: false }));
sky.position.set(RW + 5, 5.5, 0.5); sky.rotation.y = -Math.PI / 2; room.add(sky);

// curtains (cloth, displaced each frame)
const curtainTex = fabric('#4a1416', 21);
const curtains = [];
for (const side of [-1, 1]) {
  const g = new THREE.PlaneGeometry(1.7, 6.4, 18, 40);
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: curtainTex, roughness: 0.95, side: THREE.DoubleSide }));
  m.position.set(RW - 0.45, 4.6, 0.5 + side * 2.75); m.rotation.y = -Math.PI / 2;
  m.castShadow = true; m.receiveShadow = true;
  m.userData.base = g.attributes.position.array.slice(); m.userData.side = side;
  room.add(m); curtains.push(m);
}
box(0.12, 0.12, 6.6, new THREE.MeshStandardMaterial({ color: 0x3a2b1a, metalness: 0.6, roughness: 0.4 }), RW - 0.45, 7.85, 0.5);

// moon beam + dust
const beamDir = new THREE.Vector3().subVectors(moon.target.position, moon.position).normalize();
const beamTex = canvasTex(64, 256, (c, w, h) => {
  const img = c.createImageData(w, h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const u = x / (w - 1), v = y / (h - 1);
    const a = Math.pow(Math.sin(Math.PI * u), 3) * Math.min(1, (1 - v) / 0.15) * Math.pow(v, 1.3);
    const i = (y * w + x) * 4; img.data[i] = img.data[i + 1] = img.data[i + 2] = 255 * a; img.data[i + 3] = 255;
  }
  c.putImageData(img, 0, 0);
}, [1, 1], false);
const beamMat = new THREE.MeshBasicMaterial({ color: 0x8ea4dd, transparent: true, opacity: 0.05, alphaMap: beamTex, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false });
const beam = new THREE.Group(); scene.add(beam);
for (let i = 0; i < 4; i++) {
  const p = new THREE.Mesh(new THREE.PlaneGeometry(4 - i * 0.5, 13), beamMat);
  p.position.y = -6.5; p.rotation.y = i * Math.PI / 4;
  beam.add(p);
}
beam.position.set(RW, 5.2, 0.5);
beam.quaternion.setFromUnitVectors(new THREE.Vector3(0, -1, 0), beamDir);
const DUST = 700, dustGeo = new THREE.BufferGeometry();
const dustBase = new Float32Array(DUST * 3), dustPos = new Float32Array(DUST * 3);
{ const r = rng(77);
  for (let i = 0; i < DUST; i++) {
    const s = r() * 12, off = new THREE.Vector3((r() - .5) * 3, 0, (r() - .5) * 3.5);
    const p = new THREE.Vector3(RW, 5.2, 0.5).addScaledVector(beamDir, s).add(off);
    dustBase.set([p.x, p.y, p.z], i * 3);
  } }
dustGeo.setAttribute('position', new THREE.BufferAttribute(dustPos, 3));
const dotTex = canvasTex(32, 32, (c, w, h) => {
  const g = c.createRadialGradient(16, 16, 0, 16, 16, 16); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  c.fillStyle = g; c.fillRect(0, 0, w, h);
}, [1, 1], false);
const dust = new THREE.Points(dustGeo, new THREE.PointsMaterial({ size: 0.035, map: dotTex, color: 0xc8d4ff, transparent: true, opacity: 0.55, blending: THREE.AdditiveBlending, depthWrite: false }));
scene.add(dust);

// rug
const rugTex = canvasTex(512, 768, (c, w, h) => {
  c.fillStyle = '#3b1a14'; c.fillRect(0, 0, w, h);
  c.strokeStyle = '#7a5a2a'; c.lineWidth = 14; c.strokeRect(30, 30, w - 60, h - 60);
  c.strokeStyle = '#1d2a3a'; c.lineWidth = 8; c.strokeRect(60, 60, w - 120, h - 120);
  for (let i = 0; i < 9; i++) { c.save(); c.translate(w / 2, h / 2); c.rotate(i * Math.PI / 9); c.strokeStyle = 'rgba(160,120,60,.35)'; c.lineWidth = 6; c.strokeRect(-110, -60, 220, 120); c.restore(); }
  speckle(c, w, h, 12000, 0.08);
});
const rug = new THREE.Mesh(new THREE.PlaneGeometry(7, 10), new THREE.MeshStandardMaterial({ map: rugTex, roughness: 1 }));
rug.rotation.x = -Math.PI / 2; rug.rotation.z = 0.5; rug.position.set(0.5, 0.012, -0.5); rug.receiveShadow = true; room.add(rug);

// armchair
const chairMat = new THREE.MeshStandardMaterial({ map: fabric('#3b4a32', 4), roughness: 0.9 });
const chair = new THREE.Group(); room.add(chair);
const rbox = (w, h, d, r, mat, x, y, z, parent) => {
  const m = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, r), mat);
  m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; parent.add(m); return m;
};
rbox(3.2, 0.7, 2.6, 0.2, chairMat, 0, 0.6, 0, chair);          // seat
rbox(3.2, 3.2, 0.7, 0.25, chairMat, 0, 2.0, -1.2, chair);      // back
rbox(0.6, 1.4, 2.6, 0.2, chairMat, -1.6, 1.3, 0, chair);       // arms
rbox(0.6, 1.4, 2.6, 0.2, chairMat, 1.6, 1.3, 0, chair);
rbox(2.1, 0.35, 2.0, 0.15, chairMat, 0, 1.1, 0.15, chair);     // cushion

// side table + lamp
const woodMat = new THREE.MeshStandardMaterial({ color: 0x2b1b10, roughness: 0.45, metalness: 0.05 });
const st = new THREE.Group(); st.position.set(6.9, 0, -0.6); room.add(st);
rbox(1.6, 0.12, 1.6, 0.04, woodMat, 0, 2.2, 0, st);
for (const [a, b] of [[-.65, -.65], [.65, -.65], [-.65, .65], [.65, .65]]) box(0.12, 2.2, 0.12, woodMat, a, 1.1, b, st);
const lampBase = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.3, 0.9, 16), new THREE.MeshStandardMaterial({ color: 0x6b5a3a, metalness: 0.7, roughness: 0.35 }));
lampBase.position.set(0, 2.7, 0); lampBase.castShadow = true; st.add(lampBase);
const shadeMat = new THREE.MeshStandardMaterial({ color: 0xe8c99a, emissive: 0xffa04a, emissiveIntensity: 1.2, side: THREE.DoubleSide, roughness: 1, transparent: true, opacity: 0.96 });
const shade = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.65, 0.8, 24, 1, true), shadeMat);
shade.position.set(0, 3.45, 0); st.add(shade);

// TV (the mirror) — placed so that from Kyle's spot its glass shows the body by the door
const TVX = -2.5, TVY = 2.75, TVZ = RD - 0.55;
const tv = new THREE.Group(); room.add(tv);
rbox(5.6, 1.5, 1.4, 0.06, woodMat, TVX, 0.75, TVZ + 0.05, tv);
const tvBody = rbox(4.6, 2.75, 0.35, 0.05, new THREE.MeshStandardMaterial({ color: 0x0b0b0c, roughness: 0.35, metalness: 0.3 }), TVX, TVY, TVZ + 0.2, tv);
const screen = new Reflector(new THREE.PlaneGeometry(4.25, 2.4), {
  textureWidth: 1400, textureHeight: 790, color: 0xc4c4cc, clipBias: 0.003,
});
screen.position.set(TVX, TVY, TVZ); screen.rotation.y = Math.PI;
screen.camera.layers.set(0); screen.camera.layers.enable(1);   // the mirror sees the dead's world, never Kyle
tv.add(screen);
const glare = new THREE.Mesh(new THREE.PlaneGeometry(4.25, 2.4), new THREE.MeshBasicMaterial({
  map: canvasTex(256, 128, (c, w, h) => { const g = c.createLinearGradient(0, 0, w, h); g.addColorStop(0, 'rgba(255,255,255,.10)'); g.addColorStop(0.4, 'rgba(255,255,255,0)'); g.addColorStop(1, 'rgba(255,255,255,.03)'); c.fillStyle = g; c.fillRect(0, 0, w, h); }),
  transparent: true, depthWrite: false, fog: false }));
glare.position.set(TVX, TVY, TVZ - 0.01); glare.rotation.y = Math.PI; tv.add(glare);

// bookshelf, frames, clock
const shelf = new THREE.Group(); shelf.position.set(3.5, 0, -RD + 0.6); room.add(shelf);
rbox(4, 6.5, 1, 0.05, woodMat, 0, 3.25, 0, shelf);
{ const r = rng(31);
  for (let s = 0; s < 4; s++) {
    let x = -1.8;
    while (x < 1.7) {
      const bw = 0.15 + r() * 0.2, bh = 0.9 + r() * 0.4, col = new THREE.Color().setHSL(r(), 0.35, 0.12 + r() * 0.12);
      box(bw, bh, 0.7, new THREE.MeshStandardMaterial({ color: col, roughness: 0.8 }), x + bw / 2, 0.75 + s * 1.5 + bh / 2, 0.45, shelf);
      x += bw + 0.02;
    }
  } }
const frameGeo = (w, h, x, y, z, ry, hue) => {
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; room.add(g);
  box(w, h, 0.1, new THREE.MeshStandardMaterial({ color: 0x3a2a14, metalness: 0.5, roughness: 0.4 }), 0, 0, 0, g);
  const pic = canvasTex(128, 160, (c, cw, ch) => { const gr = c.createLinearGradient(0, 0, 0, ch); gr.addColorStop(0, `hsl(${hue},20%,25%)`); gr.addColorStop(1, `hsl(${hue},25%,8%)`); c.fillStyle = gr; c.fillRect(0, 0, cw, ch); c.fillStyle = 'rgba(0,0,0,.5)'; c.beginPath(); c.ellipse(cw / 2, ch * .45, cw * .22, ch * .25, 0, 0, 7); c.fill(); c.fillRect(cw * .2, ch * .7, cw * .6, ch * .3); });
  const p = new THREE.Mesh(new THREE.PlaneGeometry(w - 0.25, h - 0.25), new THREE.MeshStandardMaterial({ map: pic, roughness: 0.3 }));
  p.position.z = 0.06; g.add(p);
};
frameGeo(1.4, 1.8, -RW + 0.2, 5.4, -2.5, Math.PI / 2, 30);
frameGeo(1.1, 1.4, -RW + 0.2, 5.6, 0.0, Math.PI / 2, 200);
frameGeo(1.6, 1.2, 0.8, 6.2, RD - 0.2, Math.PI, 120);
const clock = new THREE.Group(); clock.position.set(-0.8, 6.2, -RD + 0.2); room.add(clock);
const face = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 0.12, 32), new THREE.MeshStandardMaterial({ map: canvasTex(128, 128, (c, w, h) => { c.fillStyle = '#d9cfb8'; c.fillRect(0, 0, w, h); c.fillStyle = '#222'; for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; c.fillRect(64 + Math.cos(a) * 52 - 2, 64 + Math.sin(a) * 52 - 4, 4, 8); } }), roughness: 0.5 }));
face.rotation.x = Math.PI / 2; clock.add(face);
const pendulum = new THREE.Group(); pendulum.position.y = -0.6; clock.add(pendulum);
box(0.04, 1.2, 0.04, new THREE.MeshStandardMaterial({ color: 0x8a6a2a, metalness: 0.8, roughness: 0.3 }), 0, -0.6, 0.1, pendulum);
const bob = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.05, 24), new THREE.MeshStandardMaterial({ color: 0xb08a3a, metalness: 0.9, roughness: 0.25 }));
bob.rotation.x = Math.PI / 2; bob.position.set(0, -1.2, 0.1); pendulum.add(bob);
const hands = [0.4, 0.28].map((l, i) => { const h = box(0.05, l, 0.03, new THREE.MeshStandardMaterial({ color: 0x111111 }), 0, l / 2, 0.08, new THREE.Group(), false); const g = new THREE.Group(); g.add(h); g.rotation.z = i ? -2.2 : 0.7; clock.add(g); return g; });

// door (hinge at x=-6.3)
const doorPivot = new THREE.Group(); doorPivot.position.set(-6.3, 0, -RD + 0.05); room.add(doorPivot);
const doorMat = new THREE.MeshStandardMaterial({ map: fabric('#2a1c12', 8), roughness: 0.6 });
box(2.55, 6.35, 0.18, doorMat, 1.3, 3.18, 0, doorPivot);
const knob = new THREE.Mesh(new THREE.SphereGeometry(0.1, 16, 12), new THREE.MeshStandardMaterial({ color: 0xa08040, metalness: 0.9, roughness: 0.25 }));
knob.position.set(2.3, 3.1, 0.15); doorPivot.add(knob);
box(0.2, 6.5, 0.4, trimMat, -6.4, 3.25, -RD + 0.1); box(0.2, 6.5, 0.4, trimMat, -3.6, 3.25, -RD + 0.1); box(3.0, 0.25, 0.4, trimMat, -5, 6.5, -RD + 0.1);
// dark hallway behind
box(4, 7, 0.2, new THREE.MeshStandardMaterial({ color: 0x050505 }), -5, 3.5, -RD - 3);

// ---------------------------------------------------------------- characters
const faceTex = {};
for (const n of Object.keys(FACES)) {
  faceTex[n] = {};
  for (const [k, suf] of [['n', ''], ['f', '_fear'], ['a', '_anger']]) {
    const tx = new THREE.TextureLoader().load(`build/faces/${n}${suf}.png`);
    tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8; faceTex[n][k] = tx;
  }
}
await new Promise(r => setTimeout(r, 300));

const HEAD = { w: 1.32, h: 1.36, d: 1.22, r: 0.24 };
function setLayer(obj, layer) { obj.traverse(o => o.layers.set(layer)); }

function makeChar(name, o) {
  const F = FACES[o.face];
  const skin = new THREE.MeshStandardMaterial({ color: F.skin, roughness: 0.55 });
  const top = new THREE.MeshStandardMaterial({ map: fabric(o.top, o.seed), roughness: 0.92 });
  const legs = new THREE.MeshStandardMaterial({ map: fabric(o.legs, o.seed + 1), roughness: 0.9 });
  const shoe = new THREE.MeshStandardMaterial({ color: o.shoe || 0x161412, roughness: 0.5 });
  const hand = o.gloves ? new THREE.MeshStandardMaterial({ color: 0x0d0d0e, roughness: 0.6 }) : skin;
  const root = new THREE.Group(); root.name = name;
  const hips = new THREE.Group(); hips.position.y = 1.95; root.add(hips);
  const parts = { root, hips };
  for (const s of [-1, 1]) {
    const thigh = new THREE.Group(); thigh.position.set(s * 0.48, 0, 0); hips.add(thigh);
    rbox(0.92, 1.0, 0.92, 0.08, legs, 0, -0.5, 0, thigh);
    const knee = new THREE.Group(); knee.position.y = -1.0; thigh.add(knee);
    rbox(0.9, 0.78, 0.9, 0.08, legs, 0, -0.39, 0, knee);
    rbox(0.94, 0.2, 1.1, 0.06, shoe, 0, -0.85, 0.08, knee);
    parts[s < 0 ? 'thighL' : 'thighR'] = thigh; parts[s < 0 ? 'kneeL' : 'kneeR'] = knee;
  }
  const torso = new THREE.Group(); hips.add(torso); parts.torso = torso;
  rbox(1.98, 1.98, 0.98, 0.12, top, 0, 0.99, 0, torso);
  for (const s of [-1, 1]) {
    const sh = new THREE.Group(); sh.position.set(s * 1.44, 1.78, 0); torso.add(sh);
    rbox(0.88, 1.0, 0.88, 0.1, top, 0, -0.42, 0, sh);
    const el = new THREE.Group(); el.position.y = -0.95; sh.add(el);
    rbox(0.84, 0.75, 0.84, 0.1, top, 0, -0.32, 0, el);
    rbox(0.72, 0.36, 0.72, 0.12, hand, 0, -0.86, 0, el);
    parts[s < 0 ? 'armL' : 'armR'] = sh; parts[s < 0 ? 'elbowL' : 'elbowR'] = el;
  }
  const neck = new THREE.Group(); neck.position.y = 1.98; torso.add(neck); parts.neck = neck;
  rbox(0.6, 0.18, 0.6, 0.05, skin, 0, 0.06, 0, neck);
  const head = new THREE.Group(); head.position.y = 0.76; neck.add(head); parts.head = head;
  const scalp = new THREE.MeshStandardMaterial({ color: F.scalp, roughness: 0.5 });
  const hm = new THREE.Mesh(new RoundedBoxGeometry(HEAD.w, HEAD.h, HEAD.d, 5, HEAD.r), [skin, skin, scalp, skin, skin, skin]);
  hm.castShadow = hm.receiveShadow = true; head.add(hm);
  // ears
  for (const s of [-1, 1]) { const e = rbox(0.12, 0.34, 0.22, 0.05, skin, s * (HEAD.w / 2 + 0.03), -0.02, 0.02, head); e.castShadow = false; }

  // face: upper half + jaw split at the mouth line, a gap strip and a dark mouth that show when the jaw drops
  const fh = HEAD.h * 0.93, fw = fh * F.aspect, fz = HEAD.d / 2 + 0.006, fy = -0.03;
  const m = F.mouth;
  const tint = new THREE.Color(1, 1, 1);
  const expr = { wF: { value: 0 }, wA: { value: 0 } };
  parts.expr = expr;
  const faceMat = () => {
    const m = new THREE.MeshStandardMaterial({ map: faceTex[o.face].n, transparent: true, roughness: 0.5, color: tint, depthWrite: false });
    m.onBeforeCompile = sh => {
      sh.uniforms.mapF = { value: faceTex[o.face].f }; sh.uniforms.mapA = { value: faceTex[o.face].a };
      sh.uniforms.wF = expr.wF; sh.uniforms.wA = expr.wA;
      sh.fragmentShader = 'uniform sampler2D mapF;\nuniform sampler2D mapA;\nuniform float wF;\nuniform float wA;\n' +
        sh.fragmentShader.replace('#include <map_fragment>', `
          vec4 sN = texture2D( map, vMapUv ); vec4 sF = texture2D( mapF, vMapUv ); vec4 sA = texture2D( mapA, vMapUv );
          diffuseColor *= sN * ( 1.0 - wF - wA ) + sF * wF + sA * wA;`);
    };
    return m;
  };
  const uvPlane = (w, h, v0, v1) => {
    const g = new THREE.PlaneGeometry(w, h); const uv = g.attributes.uv;
    for (let i = 0; i < uv.count; i++) uv.setY(i, v0 + uv.getY(i) * (v1 - v0));
    return g;
  };
  const upper = new THREE.Mesh(uvPlane(fw, fh * m, 1 - m, 1), faceMat());
  upper.position.set(0, fy + fh / 2 - fh * m / 2, fz + 0.004); upper.renderOrder = 3; head.add(upper);
  const jaw = new THREE.Mesh(uvPlane(fw, fh * (1 - m), 0, 1 - m), faceMat());
  const jawY = fy - fh / 2 + fh * (1 - m) / 2; jaw.position.set(0, jawY, fz + 0.004); jaw.renderOrder = 3; head.add(jaw);
  const strip = new THREE.Mesh(uvPlane(fw, 1, 1 - m - 0.004, 1 - m + 0.004), faceMat());
  strip.position.set(0, fy + fh / 2 - fh * m, fz + 0.002); strip.renderOrder = 1; head.add(strip);
  const mouthTex = canvasTex(128, 64, (c, w, h) => { const g = c.createRadialGradient(64, 32, 2, 64, 32, 60); g.addColorStop(0, 'rgba(20,4,4,1)'); g.addColorStop(0.55, 'rgba(45,10,10,.95)'); g.addColorStop(1, 'rgba(60,20,18,0)'); c.save(); c.scale(1, 0.5); c.translate(0, 32); c.fillStyle = g; c.fillRect(0, 0, w, h * 2); c.restore(); }, [1, 1]);
  const mouth = new THREE.Mesh(new THREE.PlaneGeometry(fw * 0.36, 1), new THREE.MeshBasicMaterial({ map: mouthTex, transparent: true, depthWrite: false }));
  mouth.position.set(0, strip.position.y, fz + 0.003); mouth.renderOrder = 2; head.add(mouth);
  parts.face = { upper, jaw, strip, mouth, jawY, fh, fw, fy, fz, mouthY: fy + fh / 2 - fh * m, tint };
  // eyelids (blink)
  const lidMat = new THREE.MeshStandardMaterial({ color: new THREE.Color(F.skin).multiplyScalar(0.92), roughness: 0.6 });
  parts.lids = F.eyes.map(([ex, ey]) => {
    const g = new THREE.PlaneGeometry(fw * 0.17, fh * 0.075); g.translate(0, -fh * 0.0375, 0);
    const l = new THREE.Mesh(g, lidMat); l.position.set((ex - 0.5) * fw, fy + (0.5 - ey) * fh + fh * 0.04, fz + 0.009);
    l.renderOrder = 4; l.scale.y = 0.001; head.add(l); return l;
  });
  // accessories
  if (o.beanie) {
    const bm = new THREE.MeshStandardMaterial({ map: canvasTex(128, 128, (c, w, h) => { c.fillStyle = '#121214'; c.fillRect(0, 0, w, h); for (let x = 0; x < w; x += 8) { c.fillStyle = 'rgba(255,255,255,.05)'; c.fillRect(x, 0, 3, h); } }, [3, 1]), roughness: 1 });
    rbox(HEAD.w + 0.08, 0.6, HEAD.d + 0.08, 0.25, bm, 0, HEAD.h / 2 - 0.12, 0, head);
    rbox(HEAD.w + 0.12, 0.2, HEAD.d + 0.12, 0.08, bm, 0, HEAD.h / 2 - 0.4, 0, head);
  }
  if (o.hair) {
    const hmat = new THREE.MeshStandardMaterial({ color: o.hair, roughness: 0.75 });
    rbox(HEAD.w + 0.1, 0.42, HEAD.d + 0.1, 0.2, hmat, 0, HEAD.h / 2 - 0.08, 0, head);
    rbox(HEAD.w + 0.1, 1.35, 0.32, 0.12, hmat, 0, -0.05, -HEAD.d / 2 + 0.06, head);
    for (const s of [-1, 1]) rbox(0.18, 1.2, HEAD.d * 0.75, 0.08, hmat, s * (HEAD.w / 2 + 0.04), -0.02, -0.12, head);
  }
  if (o.glasses) {
    const gm = new THREE.MeshStandardMaterial({ color: 0x050505, roughness: 0.08, metalness: 0.6 });
    const rim = new THREE.MeshStandardMaterial({ color: 0x1b1b1b, metalness: 0.9, roughness: 0.3 });
    for (const [ex, ey] of F.eyes) {
      const lens = new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.19, 0.03, 28), gm);
      lens.rotation.x = Math.PI / 2; lens.position.set((ex - 0.5) * fw, fy + (0.5 - ey) * fh, fz + 0.05); head.add(lens);
      const ring = new THREE.Mesh(new THREE.TorusGeometry(0.195, 0.022, 8, 32), rim);
      ring.position.copy(lens.position); head.add(ring);
    }
    const br = box(0.2, 0.03, 0.03, rim, 0, fy + (0.5 - F.eyes[0][1]) * fh + 0.05, fz + 0.06, head, false);
    for (const s of [-1, 1]) box(0.03, 0.03, HEAD.d * 0.8, rim, s * (HEAD.w / 2 + 0.01), fy + (0.5 - F.eyes[0][1]) * fh, 0.15, head, false);
  }
  if (o.gun) {
    const gun = new THREE.Group(); gun.position.set(0, -0.95, 0.2); parts.elbowR.add(gun);
    const gmat = new THREE.MeshStandardMaterial({ color: 0x1a1a1c, metalness: 0.85, roughness: 0.35 });
    box(0.22, 0.62, 0.3, gmat, 0, -0.05, 0, gun); box(0.22, 0.26, 1.05, gmat, 0, 0.28, 0.38, gun);
    box(0.1, 0.1, 0.25, gmat, 0, 0.32, 0.98, gun);
    gun.rotation.x = Math.PI / 2; parts.gun = gun;
  }
  setJaw(parts, 0);
  root.traverse(c => { if (c.isMesh && c.renderOrder === 0) c.castShadow = c.castShadow !== false; });
  scene.add(root);
  parts.name = name;
  return parts;
}

const walter = makeChar('walter', { face: 'walter', top: '#4c1f22', legs: '#3a3a3c', shoe: 0x2a1a10, seed: 40, glasses: true });
const kyle = makeChar('kyle', { face: 'kyle', top: '#18181b', legs: '#1d2433', seed: 50, beanie: true, gloves: true, gun: true });
const rick = makeChar('rick', { face: 'rick', top: '#2a2a31', legs: '#3a3630', seed: 60, gloves: true, hair: 0x15100c });
const dana = makeChar('dana', { face: 'dana', top: '#1f3326', legs: '#151515', seed: 70, hair: 0x1c120c, gloves: true });
const body = makeChar('body', { face: 'kyle', top: '#18181b', legs: '#1d2433', seed: 50, beanie: true, gloves: true });
// the ghost casts no shadow
kyle.root.traverse(c => { c.castShadow = false; });
setLayer(kyle.root, 2);
for (const c of [rick, dana, body]) setLayer(c.root, 1);

// the dead body: pale, eyes shut, bullet wound, blood
body.face.tint.setRGB(0.78, 0.82, 0.9);
for (const l of body.lids) l.scale.y = 1;
body.lids.forEach(l => l.material = new THREE.MeshStandardMaterial({ color: 0x9a8f8a, roughness: 0.7 }));
{ const hole = new THREE.Mesh(new THREE.CircleGeometry(0.055, 20), new THREE.MeshBasicMaterial({ color: 0x120000 }));
  hole.position.set(0.12, 0.28, HEAD.d / 2 + 0.02); hole.renderOrder = 5; body.head.add(hole);
  const trail = new THREE.Mesh(new THREE.PlaneGeometry(0.05, 0.5), new THREE.MeshBasicMaterial({ color: 0x3a0303 }));
  trail.position.set(0.16, 0.05, HEAD.d / 2 + 0.019); trail.rotation.z = 0.35; trail.renderOrder = 5; body.head.add(trail);
  hole.layers.set(1); trail.layers.set(1); }
const BODY_POS = new THREE.Vector3(-5.9, 0, -4.6);           // torso centre
body.root.position.set(-3.0, 0.49, -4.6);
body.root.rotation.order = 'YXZ';
body.root.rotation.set(-Math.PI / 2, Math.PI / 2, 0);        // on his back, head toward the left wall
body.neck.rotation.y = 0.5; body.armL.rotation.z = -1.2; body.armR.rotation.z = 0.9; body.armR.rotation.x = -0.3;
body.thighL.rotation.z = -0.12; body.thighR.rotation.z = 0.2; body.kneeR.rotation.x = 0.35;
const blood = new THREE.Mesh(new THREE.CircleGeometry(1.25, 48), new THREE.MeshStandardMaterial({ color: 0x2a0202, roughness: 0.12, metalness: 0.15 }));
blood.rotation.x = -Math.PI / 2; blood.scale.set(1.3, 0.85, 1);
{ const hp = new THREE.Vector3(); body.root.updateMatrixWorld(true); body.head.getWorldPosition(hp); blood.position.set(hp.x - 0.3, 0.02, hp.z); }
blood.layers.set(1); scene.add(blood);
// loot: a bag and cash
const bag = new THREE.Mesh(new RoundedBoxGeometry(1.4, 0.9, 0.9, 4, 0.3), new THREE.MeshStandardMaterial({ map: fabric('#16130f', 90), roughness: 0.9 }));
bag.position.set(-4.0, 0.45, -6.4); bag.rotation.y = 0.4; bag.castShadow = true; bag.layers.set(1); scene.add(bag);
{ const r = rng(55), cash = new THREE.MeshStandardMaterial({ color: 0x4d6b45, roughness: 0.8 });
  for (let i = 0; i < 14; i++) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.05, 0.3), cash); b.position.set(-4.6 + r() * 1.4, 0.03 + i * 0.012, -6.2 + r() * 0.9); b.rotation.y = r() * 3; b.castShadow = true; b.layers.set(1); scene.add(b); } }

// ---------------------------------------------------------------- breath (fog puffs)
const puffTex = canvasTex(64, 64, (c, w, h) => {
  const g = c.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,.9)'); g.addColorStop(0.5, 'rgba(255,255,255,.35)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  c.fillStyle = g; c.fillRect(0, 0, w, h);
}, [1, 1], false);
const PUFFS = [];   // {who, t0}
for (let t = 0.3; t < END; t += 3.3) PUFFS.push({ who: walter, t0: t });
for (const t of [21.55, 22.2]) PUFFS.push({ who: walter, t0: t });
for (const k of ['L1', 'L3', 'L4', 'L6', 'L7', 'L9']) for (let t = 0; t < LINES[k].dur; t += 0.45) PUFFS.push({ who: walter, t0: CUE[k] + t + 0.1 });
for (let t = 0.9; t < END; t += 2.7) PUFFS.push({ who: rick, t0: t });
for (let t = 2.1; t < END; t += 3.0) PUFFS.push({ who: dana, t0: t });
for (let t = 0; t < LINES.L8.dur; t += 0.4) PUFFS.push({ who: dana, t0: CUE.L8 + t + 0.05 });
// Kyle never breathes.
const LIFE = 2.3, PER = 9;
const sprites = new Map();
for (const c of [walter, rick, dana]) {
  const pool = [];
  for (let i = 0; i < 220; i++) {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: puffTex, color: 0xdfe7ff, transparent: true, depthWrite: false, opacity: 0 }));
    s.visible = false; s.layers.set(c === walter ? 0 : 1); scene.add(s); pool.push(s);
  }
  sprites.set(c, pool);
}
const _v = new THREE.Vector3(), _f = new THREE.Vector3();
function updateBreath(t) {
  const used = new Map([[walter, 0], [rick, 0], [dana, 0]]);
  for (const p of PUFFS) {
    const a = t - p.t0; if (a < 0 || a > LIFE) continue;
    const c = p.who, pool = sprites.get(c);
    c.head.localToWorld(_v.set(0, c.face.mouthY - 0.05, HEAD.d / 2 + 0.12));
    c.head.getWorldDirection(_f);
    const r = rng(Math.floor(p.t0 * 1000) + c.name.length * 7919);
    for (let i = 0; i < PER; i++) {
      const s = pool[used.get(c)]; if (!s) break; used.set(c, used.get(c) + 1);
      const sp = 0.35 + r() * 0.45, drag = (1 - Math.exp(-a * 1.6)) / 1.6;
      s.position.set(
        _v.x + (_f.x * sp + (r() - .5) * 0.25) * drag,
        _v.y + ((r() - .3) * 0.12) * drag + 0.12 * a * a * 0.2,
        _v.z + (_f.z * sp + (r() - .5) * 0.25) * drag);
      const sz = 0.12 + a * (0.35 + r() * 0.3);
      s.scale.set(sz, sz, 1);
      s.material.opacity = 0.2 * Math.min(1, a / 0.2) * Math.pow(1 - a / LIFE, 1.6);
      s.visible = true;
    }
  }
  for (const [c, pool] of sprites) for (let i = used.get(c); i < pool.length; i++) pool[i].visible = false;
}

// ---------------------------------------------------------------- physics: table + vase
const TABLE_POS = new THREE.Vector3(-2.65, 0, 1.03);
const vaseMat = new THREE.MeshStandardMaterial({ color: 0x1f3d63, roughness: 0.18, metalness: 0.05 });
const vasePts = []; for (let i = 0; i <= 16; i++) { const y = i / 16; vasePts.push(new THREE.Vector2(0.14 + Math.sin(y * Math.PI) * 0.2 + (y > 0.85 ? (y - 0.85) * 0.8 : 0), y * 1.0 - 0.5)); }
const vaseMesh = new THREE.Mesh(new THREE.LatheGeometry(vasePts, 32), vaseMat); vaseMesh.castShadow = true; scene.add(vaseMesh);
const tableMesh = new THREE.Group(); scene.add(tableMesh);
rbox(1.3, 0.12, 1.3, 0.05, woodMat, 0, 1.2, 0, tableMesh);
const tleg = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.12, 2.3, 12), woodMat); tleg.castShadow = true; tableMesh.add(tleg);
rbox(0.9, 0.1, 0.9, 0.04, woodMat, 0, -1.15, 0, tableMesh);
// the twin table Kyle walks through: never moves
const tableStatic = tableMesh.clone(); tableStatic.position.set(TABLE_POS.x, 1.2, TABLE_POS.z); scene.add(tableStatic);
const vaseStatic = vaseMesh.clone(); vaseStatic.position.set(TABLE_POS.x, 2.96, TABLE_POS.z); scene.add(vaseStatic);
const PED_POS = new THREE.Vector3(-1.3, 0, -7.1);   // the one Rick knocks over
const shards = [];
{ const r = rng(123);
  for (let i = 0; i < 16; i++) {
    const g = new THREE.TetrahedronGeometry(0.1 + r() * 0.12); g.scale(1, 0.35, 1.3);
    const m = new THREE.Mesh(g, vaseMat); m.castShadow = true; m.visible = false; scene.add(m); shards.push(m);
  } }
let world, tableBody, vaseBody, shardBodies, physT, broken, EVENTS;
function resetPhysics() {
  world = new CANNON.World({ gravity: new CANNON.Vec3(0, -9.82 * 1.6, 0) });  // scene units ~ 0.6 m
  world.allowSleep = true;
  world.defaultContactMaterial.friction = 0.5; world.defaultContactMaterial.restitution = 0.15;
  const ground = new CANNON.Body({ mass: 0, shape: new CANNON.Plane() });
  ground.quaternion.setFromEuler(-Math.PI / 2, 0, 0); world.addBody(ground);
  tableBody = new CANNON.Body({ mass: 6, position: new CANNON.Vec3(PED_POS.x, 1.2, PED_POS.z) });
  tableBody.addShape(new CANNON.Box(new CANNON.Vec3(0.65, 0.06, 0.65)), new CANNON.Vec3(0, 1.2, 0));
  tableBody.addShape(new CANNON.Cylinder(0.1, 0.1, 2.3, 8));
  tableBody.addShape(new CANNON.Box(new CANNON.Vec3(0.45, 0.05, 0.45)), new CANNON.Vec3(0, -1.15, 0));
  tableBody.position.y = 1.2 + 0.001; world.addBody(tableBody);
  vaseBody = new CANNON.Body({ mass: 1.2, position: new CANNON.Vec3(PED_POS.x, 2.4 + 0.5 + 0.06, PED_POS.z) });
  vaseBody.addShape(new CANNON.Cylinder(0.26, 0.2, 1.0, 12)); world.addBody(vaseBody);
  vaseBody.addEventListener('collide', e => {
    if (broken || e.body !== ground) return;
    const v = Math.abs(e.contact.getImpactVelocityAlongNormal());
    if (v > 2.5) { broken = physT; EVENTS.push({ type: 'crash', t: physT, v }); }
  });
  shardBodies = []; broken = 0; physT = 0; EVENTS = [];
  vaseMesh.visible = true; shards.forEach(s => s.visible = false);
}
function stepPhysics(t) {
  if (t < physT - 1e-6) resetPhysics();
  const dt = 1 / 240;
  while (physT + dt <= t + 1e-9) {
    physT += dt;
    if (Math.abs(physT - 42.85) < dt / 2) {   // Rick backs into the table
      tableBody.wakeUp(); vaseBody.wakeUp();
      tableBody.applyImpulse(new CANNON.Vec3(16, 0, 14), new CANNON.Vec3(PED_POS.x - 0.45, 2.3, PED_POS.z - 0.2));
      vaseBody.velocity.set(2.6, 0.8, 2.2); vaseBody.angularVelocity.set(3, 0, -4);
      EVENTS.push({ type: 'bump', t: physT });
    }
    if (broken && !shardBodies.length) {
      const r = rng(9001), p = vaseBody.position;
      shards.forEach((m, i) => {
        const b = new CANNON.Body({ mass: 0.08, position: new CANNON.Vec3(p.x + (r() - .5) * 0.4, 0.25 + r() * 0.4, p.z + (r() - .5) * 0.4) });
        b.addShape(new CANNON.Box(new CANNON.Vec3(0.07, 0.03, 0.09)));
        b.velocity.set((r() - .5) * 7 + vaseBody.velocity.x * 0.5, 2 + r() * 4, (r() - .5) * 7 + vaseBody.velocity.z * 0.5);
        b.angularVelocity.set((r() - .5) * 20, (r() - .5) * 20, (r() - .5) * 20);
        b.linearDamping = 0.2; world.addBody(b); shardBodies.push(b); m.visible = true;
      });
      world.removeBody(vaseBody); vaseMesh.visible = false;
    }
    world.step(dt);
  }
  tableMesh.position.copy(tableBody.position); tableMesh.quaternion.copy(tableBody.quaternion);
  vaseMesh.position.copy(vaseBody.position); vaseMesh.quaternion.copy(vaseBody.quaternion);
  shardBodies.forEach((b, i) => { shards[i].position.copy(b.position); shards[i].quaternion.copy(b.quaternion); });
}
resetPhysics();

// ---------------------------------------------------------------- blocking
const W_POS = new THREE.Vector3(4.5, 0, 2.6);
chair.position.set(W_POS.x, 0, W_POS.z);
const E_POS = new THREE.Vector3(-5.2, 0, 0.8), K_POS = new THREE.Vector3(-0.4, 0, -0.2);
const yawTo = (from, to) => Math.atan2(to.x - from.x, to.z - from.z);
const W_YAW = yawTo(W_POS, K_POS);
chair.rotation.y = W_YAW;
const RICK_POS = new THREE.Vector3(-3.5, 0, -6.6), DANA_POS = new THREE.Vector3(-5.6, 0, -6.6);

function kneel(c, lean) {
  c.hips.position.y = 1.38;
  c.thighL.rotation.x = c.thighR.rotation.x = 0.05;
  c.kneeL.rotation.x = c.kneeR.rotation.x = Math.PI / 2;
  c.torso.rotation.x = lean;
}
function stand(c) {
  c.hips.position.y = 1.95;
  for (const k of ['thighL', 'thighR', 'kneeL', 'kneeR']) c[k].rotation.set(0, 0, 0);
  c.torso.rotation.set(0, 0, 0);
}
function walk(c, phase, amt) {
  const s = Math.sin(phase) * amt;
  c.thighL.rotation.x = s * 0.55; c.thighR.rotation.x = -s * 0.55;
  c.kneeL.rotation.x = Math.max(0, -Math.sin(phase + 0.9)) * amt * 0.7;
  c.kneeR.rotation.x = Math.max(0, Math.sin(phase + 0.9)) * amt * 0.7;
  c.armL.rotation.x = -s * 0.35; if (!c.aiming) c.armR.rotation.x = s * 0.35;
  c.hips.position.y = 1.95 - Math.abs(Math.cos(phase)) * 0.06 * amt;
}
function blinkAt(c, t, seed) {
  const period = 3.1 + (seed % 5) * 0.37, ph = (t + seed * 0.71) % period;
  const v = ph < 0.16 ? Math.sin(ph / 0.16 * Math.PI) : 0;
  c.lids.forEach(l => l.scale.y = Math.max(0.001, v));
}
function talk(c, key, t) {
  const L = LINES[key], a = t - CUE[key];
  let e = 0;
  if (a >= 0 && a < L.dur) e = L.env[Math.min(L.env.length - 1, Math.floor(a * FPS))] || 0;
  return e;
}
function setExpr(c, f, a) { const s = Math.max(1, f + a); c.expr.wF.value = f / s; c.expr.wA.value = a / s; }
function setJaw(c, open) {
  const f = c.face, d = open * f.fh * 0.04;
  f.jaw.position.y = f.jawY - d;
  f.strip.scale.y = Math.max(0.0001, d); f.strip.position.y = f.mouthY - d / 2;
  f.mouth.scale.y = Math.max(0.0001, d * 1.25); f.mouth.position.y = f.mouthY - d / 2; f.mouth.visible = d > 0.002;
}

function pose(t) {
  // ---- Walter: seated, blind, listening
  stand(walter);
  walter.root.position.set(W_POS.x, 0.05, W_POS.z); walter.root.rotation.y = W_YAW;
  walter.root.translateZ(0.25);
  walter.hips.position.y = 1.28;
  walter.thighL.rotation.x = walter.thighR.rotation.x = -Math.PI / 2;
  walter.kneeL.rotation.x = walter.kneeR.rotation.x = Math.PI / 2 - 0.1;
  walter.thighL.rotation.y = 0.08; walter.thighR.rotation.y = -0.08;
  walter.armL.rotation.x = walter.armR.rotation.x = -0.55; walter.elbowL.rotation.x = walter.elbowR.rotation.x = -0.6;
  walter.armL.rotation.z = -0.12; walter.armR.rotation.z = 0.12;
  const lean = kf(t, [[0, -0.12], [23.8, -0.12], [25.2, 0.2], [46, 0.2], [47.4, 0.08]]);
  walter.torso.rotation.x = lean + Math.sin(t * 1.9) * 0.008;
  walter.neck.rotation.y = kf(t, [[0, -0.55], [2.1, -0.55], [2.35, 0.06], [40, 0.06], [43.6, 0.32], [46.6, 0.32], [47.2, 0.04]]);
  walter.neck.rotation.x = kf(t, [[0, 0.12], [2.2, -0.05], [9.6, -0.05], [10.2, 0.05], [46, 0.05], [48.6, -0.08]]) + noise(t, 0.7, 2) * 0.015;
  walter.neck.rotation.z = kf(t, [[0, 0], [1.6, 0], [2.0, 0.12], [3.6, 0.04], [43.5, 0.04], [44.2, 0.16], [46.5, 0.03]]);
  const wj = Math.max(...['L1', 'L3', 'L4', 'L6', 'L7', 'L9'].map(k => talk(walter, k, t)));
  setJaw(walter, wj); walter.neck.rotation.x += wj * 0.03;
  setExpr(walter, 0, kf(t, [[0, 0], [2.2, 0.35], [13.5, 0.45], [14.2, 0.8], [26.8, 0.8], [27.4, 1], [46.5, 0.6], [47.5, 1]]));
  walter.lids.forEach(l => l.scale.y = 0.001);

  // ---- Kyle: the ghost
  stand(kyle); kyle.aiming = false;
  let kp, kyaw;
  if (t < 4.4) {      // walks in through the door, over his own body
    const k = (t - 0.6) / 3.7 < 0 ? 0 : smooth((t - 0.6) / 3.7);
    kp = new THREE.Vector3(-5.0, 0, -9.4).lerp(E_POS, k);
    kyaw = yawTo(new THREE.Vector3(-5.0, 0, -9.4), E_POS);
    if (t > 0.6) walk(kyle, (t - 0.6) * 6.8, Math.min(1, Math.sin(clamp((t - 0.6) / 3.7) * Math.PI) * 1.6));
  } else if (t < 8.3) {
    kp = E_POS.clone(); kyaw = yawTo(E_POS, W_POS);
  } else if (t < 10.4) {  // steps forward, straight through the table and vase
    const k = smooth((t - 8.3) / 2.1);
    kp = E_POS.clone().lerp(K_POS, k); kyaw = yawTo(E_POS, K_POS);
    walk(kyle, (t - 8.3) * 5.0, Math.sin(clamp((t - 8.3) / 2.1) * Math.PI));
  } else { kp = K_POS.clone(); kyaw = yawTo(K_POS, W_POS); }
  const toTV = yawTo(K_POS, new THREE.Vector3(TVX, 0, TVZ)), toBody = yawTo(K_POS, BODY_POS);
  if (t > 8.3 && t < 10.4) kyaw = lerp(yawTo(E_POS, K_POS), yawTo(K_POS, W_POS), smooth((t - 9.6) / 0.8));
  kyaw = kf(t, [[0, kyaw], [30.2, kyaw]]);
  if (t >= 30.2) kyaw = lerp(yawTo(K_POS, W_POS), toTV, smooth((t - 30.4) / 1.2));
  if (t >= 40.2) kyaw = lerp(toTV, toBody + 2 * Math.PI * (toBody < toTV - Math.PI ? 1 : 0), smooth((t - 40.4) / 1.4));
  kyle.root.position.copy(kp); kyle.root.rotation.y = kyaw;
  // head: looks around, then flinches
  kyle.neck.rotation.y = kf(t, [[0, 0], [4.6, 0], [4.85, 0.62], [5.3, 0.62], [5.55, -0.55], [5.95, -0.55], [6.2, 0], [29.9, 0], [30.3, 0.35], [31.0, 0], [40.0, 0], [40.3, 0.5], [41.4, 0]]);
  kyle.neck.rotation.x = kf(t, [[0, 0], [14.8, 0], [15.4, 0.06], [17.4, 0.06], [17.8, 0], [36, 0], [37.5, 0.12], [40, 0.12], [40.5, 0]]);
  // gun
  const aim = kf(t, [[0, 0], [17.7, 0], [18.4, 1], [29.6, 1], [30.6, 0.35], [41.5, 0.35], [44.5, 0.05]]);
  const shake = (0.02 + 0.03 * smooth((t - 18) / 6)) * aim;
  kyle.aiming = true;
  kyle.armR.rotation.x = lerp(-0.12, -Math.PI / 2 + 0.06, aim) + noise(t, 23, 1) * shake;
  kyle.armR.rotation.y = lerp(0, -0.22, aim) + noise(t, 19, 4) * shake;
  kyle.armL.rotation.x = lerp(-0.12, -Math.PI / 2 + 0.25, aim * kf(t, [[0, 1], [29.6, 1], [30.6, 0]]));
  kyle.armL.rotation.y = lerp(0, 0.55, aim * kf(t, [[0, 1], [29.6, 1], [30.6, 0]]));
  kyle.elbowR.rotation.x = lerp(-0.25, 0, aim);
  if (t > 0.6 && t < 4.4) { kyle.armR.rotation.x = Math.sin((t - 0.6) * 6.8) * 0.3; }
  kyle.torso.rotation.x = Math.sin(t * 2.2) * 0.004;     // no breathing rhythm, just stillness
  blinkAt(kyle, t, 3);
  const kj = Math.max(talk(kyle, 'L2', t), talk(kyle, 'L5', t));
  setJaw(kyle, kj); kyle.neck.rotation.x += kj * 0.04;
  setExpr(kyle, kf(t, [[0, 0], [10.6, 0], [12.8, 0.55], [19.0, 0.35], [19.25, 0], [20.6, 0], [21.6, 0.45], [29.5, 0.5], [31.5, 0.8], [36, 1]]),
                kf(t, [[0, 0], [18.9, 0], [19.25, 1], [20.4, 1], [21.0, 0]]));

  // ---- Rick & Dana: robbing the body
  stand(rick); stand(dana);
  const rickYaw = yawTo(RICK_POS, new THREE.Vector3(-4.0, 0, -4.6));
  rick.root.position.copy(RICK_POS); rick.root.rotation.y = rickYaw;
  const up = smooth((t - 41.9) / 0.6), back = clamp((t - 42.3) / 0.75);
  if (up < 1) kneel(rick, lerp(0.45, 0, up));
  if (up > 0) rick.hips.position.y = lerp(1.38, 1.95, up);
  rick.thighL.rotation.x = rick.thighR.rotation.x = lerp(0.05, 0, up);
  rick.kneeL.rotation.x = rick.kneeR.rotation.x = lerp(Math.PI / 2, 0, up);
  rick.root.translateX(1.15 * back);
  if (back > 0 && back < 1) { walk(rick, (t - 42.3) * 10, 0.6); rick.root.rotateY(0.5 * Math.sin(back * Math.PI)); }
  rick.armR.rotation.x = lerp(-0.9 + Math.sin(t * 3.1) * 0.25, -0.2, up); rick.elbowR.rotation.x = lerp(-0.6, 0, up);
  rick.armL.rotation.x = lerp(-0.7 + Math.sin(t * 2.3 + 1) * 0.2, -0.3, up);
  rick.neck.rotation.y = kf(t, [[0, 0], [42.8, 0], [43.2, 0.9], [44.4, 0.9], [45.4, 0.2]]);
  rick.neck.rotation.x = lerp(0.35, 0, up);
  blinkAt(rick, t, 7);
  const danaYaw = yawTo(DANA_POS, new THREE.Vector3(-5.3, 0, -4.0));
  dana.root.position.copy(DANA_POS); dana.root.rotation.y = danaYaw;
  kneel(dana, kf(t, [[0, 0.5], [42.8, 0.5], [43.2, 0.12]]));
  dana.armR.rotation.x = -0.95 + Math.sin(t * 2.7) * 0.2 * (t < 42.8 ? 1 : 0); dana.elbowR.rotation.x = -0.4;
  dana.armL.rotation.x = -0.8 + Math.sin(t * 2.1 + 2) * 0.15 * (t < 42.8 ? 1 : 0); dana.armL.rotation.z = -0.15;
  dana.neck.rotation.y = kf(t, [[0, 0.1], [43.5, 0.1], [43.8, -0.4], [44.05, -0.4], [44.35, 0.55], [46, 0.55]]);
  dana.neck.rotation.x = kf(t, [[0, 0.45], [42.8, 0.45], [43.1, 0.0]]);
  blinkAt(dana, t, 11);
  const dj = talk(dana, 'L8', t);
  setJaw(dana, dj); dana.neck.rotation.x += dj * 0.04;
  setExpr(dana, kf(t, [[0, 0], [43.6, 0], [43.8, 0.85], [44.2, 0.1]]), kf(t, [[0, 0], [44.0, 0], [44.35, 0.9]]));
  setExpr(rick, kf(t, [[0, 0], [43.65, 0], [43.85, 0.9], [46, 0.7]]), kf(t, [[0, 0.25], [43.6, 0.25], [43.8, 0]]));
}

// ---------------------------------------------------------------- cameras
let keyGain = 1;
const hp = c => { const v = new THREE.Vector3(); c.head.getWorldPosition(v); return v; };
const fwd = c => { const v = new THREE.Vector3(); c.root.getWorldDirection(v); v.y = 0; return v.normalize(); };
// Trailer edit: each entry shows a window of story time [s, s + d*sp) for d seconds of screen time.
const V = (x, y, z) => new THREE.Vector3(x, y, z);
function ctx() {
  const Wh = hp(walter), Kh = hp(kyle);
  const wf = V(Math.sin(W_YAW), 0, Math.cos(W_YAW)), wr = V(wf.z, 0, -wf.x);
  const eHead = E_POS.clone().setY(4.5), kHead = K_POS.clone().setY(4.5);
  const kfw = new THREE.Vector3().subVectors(W_POS, K_POS).setY(0).normalize(), kr = V(kfw.z, 0, -kfw.x);
  const ef = new THREE.Vector3().subVectors(W_POS, E_POS).setY(0).normalize(), er = V(ef.z, 0, -ef.x);
  const tvC = V(TVX, TVY, TVZ), u = new THREE.Vector3().subVectors(tvC, kHead).normalize(), ur = V(u.z, 0, -u.x).normalize();
  const T = TABLE_POS, walkDir = new THREE.Vector3().subVectors(K_POS, E_POS).normalize(), side = V(-walkDir.z, 0, walkDir.x);
  return { Wh, Kh, wf, wr, eHead, kHead, kfw, kr, ef, er, tvC, u, ur, T, walkDir, side };
}
const P = (base, ...terms) => { const v = base.clone(); for (let i = 0; i < terms.length; i += 2) v.addScaledVector(terms[i], terms[i + 1]); return v; };
const UP = V(0, 1, 0);
const cam = (a, b, ta, tb, fa, fb = fa, shake = 0.03) => ({ a, b, ta, tb: tb || ta, fa, fb, shake });
const EDIT = [
  { d: 1.1, s: 0.0, c: x => cam(V(-0.4, 5.3, -5.4), V(-0.6, 5.5, -6.0), V(-0.8, 5.5, -7.8), null, 40, 34, 0.01) },             // clock
  { d: 1.4, s: 0.5, c: x => cam(P(x.Wh, x.wf, -3.6, x.wr, 0.5, UP, 1.0), P(x.Wh, x.wf, -2.3, x.wr, 0.4, UP, 0.75), V(-5, 3.0, -8), null, 46, 38) },   // door opens
  { d: 2.0, s: 2.05, c: x => cam(P(x.Wh, x.wf, 4.8, x.wr, 0.7, UP, 0.1), P(x.Wh, x.wf, 3.4, x.wr, 0.45, UP, 0.05), x.Wh.clone().add(V(0, -0.3, 0)), null, 42) },   // L1
  { d: 1.5, s: 4.5, c: x => cam(P(x.eHead, x.ef, 6.2, x.er, 3.2, UP, -0.4), P(x.eHead, x.ef, 6.0, x.er, 1.2, UP, -0.45), P(x.eHead, UP, -0.9), null, 48, 46, 0.045) },   // Kyle freezes
  { d: 1.6, s: 6.3, c: x => cam(P(x.eHead, x.ef, 4.6, x.er, 1.1), P(x.eHead, x.ef, 3.7, x.er, 0.9), P(x.eHead, UP, -0.35), null, 42) },   // L2
  { d: 1.7, s: 8.4, c: x => cam(P(x.T, x.walkDir, 7.4, x.side, -2.4, UP, 2.6), P(x.T, x.walkDir, 6.6, x.side, -2.0, UP, 2.4), P(x.T, UP, 2.5), null, 52, 48) },   // walks through the table
  { d: 2.9, s: 10.2, c: x => cam(P(x.Wh, x.wf, 4.4, x.wr, -0.6, UP, 0.15), P(x.Wh, x.wf, 3.0, x.wr, -0.4, UP, 0.1), x.Wh.clone().add(V(0, -0.3, 0)), null, 42) },   // L3
  { d: 0.7, s: 13.0, c: x => cam(P(x.kHead, x.kfw, 3.4, x.kr, -0.4), P(x.kHead, x.kfw, 3.0, x.kr, -0.35), P(x.kHead, UP, -0.2), null, 40, 38, 0.04) },   // Kyle reacts
  { d: 2.4, s: 13.55, c: x => cam(P(x.Wh, x.wf, 3.0, x.wr, 0.35, UP, 0.1), P(x.Wh, x.wf, 2.25, x.wr, 0.25, UP, 0.05), x.Wh.clone().add(V(0, -0.15, 0)), null, 40) },   // L4
  { d: 1.2, s: 17.6, c: x => cam(P(x.kHead, x.kfw, 3.6, x.kr, 3.6, UP, -0.8), P(x.kHead, x.kfw, 3.2, x.kr, 3.0, UP, -0.6), P(x.kHead, x.kfw, 1.2, UP, -1.0), null, 50, 46, 0.05) },   // gun up
  { d: 1.1, s: 19.2, c: x => cam(P(x.kHead, x.kfw, 3.5, x.kr, 0.9, UP, -0.2), P(x.kHead, x.kfw, 2.9, x.kr, 0.8, UP, -0.25), P(x.kHead, UP, -0.35), null, 42, 40, 0.06) },   // L5
  { d: 1.4, s: 21.4, c: x => cam(P(x.kHead, x.kfw, -3.2, x.kr, 1.9, UP, 0.45), P(x.kHead, x.kfw, -2.6, x.kr, 1.7, UP, 0.35), x.Wh.clone().add(V(0, -0.7, 0)), null, 38, 32) },   // gun on Walter, his breath
  { d: 2.3, s: 23.9, c: x => cam(P(x.Wh, x.wf, 3.8, x.wr, -0.3, UP, 0.1), P(x.Wh, x.wf, 2.6, x.wr, -0.2, UP, 0.05), x.Wh.clone().add(V(0, -0.25, 0)), null, 42) },   // L6
  { d: 1.9, s: 26.85, c: x => cam(P(x.Wh, x.wf, 3.2, x.wr, 0.2), P(x.Wh, x.wf, 2.6, x.wr, 0.15), x.Wh.clone().add(V(0, -0.1, 0)), null, 38) },   // L7
  { d: 1.4, s: 30.1, c: x => cam(P(x.kHead, x.kfw, 3.8, x.kr, -0.6), P(x.kHead, x.kfw, 3.2, x.kr, -0.5), P(x.kHead, UP, -0.3), null, 40, 38, 0.05) },   // Kyle turns to the TV
  { d: 3.6, s: 31.6, sp: 1.5, c: x => cam(P(x.kHead, x.u, -3.2, x.ur, 1.5, UP, 0.6), P(x.tvC, x.u, -3.3, UP, 0.05), x.tvC, x.tvC.clone().add(V(0.1, -0.1, 0)), 46, 38, 0.02) },   // into the glass
  { d: 1.4, s: 40.35, c: x => { const b = new THREE.Vector3().subVectors(BODY_POS, K_POS).setY(0).normalize(), br = V(b.z, 0, -b.x); return cam(P(x.kHead, b, 4.6, br, 0.9, UP, -0.2), P(x.kHead, b, 3.7, br, 0.7, UP, -0.25), P(x.kHead, UP, -0.4), null, 42, 40, 0.05); } },   // Kyle turns around
  { d: 1.1, s: 41.75, c: x => cam(V(2.9, 6.3, -2.4), V(2.5, 6.0, -2.7), V(-4.2, 1.3, -5.4), V(-4.1, 1.5, -5.5), 54, 50, 0.05) },   // the reveal
  { d: 1.4, s: 42.6, vase: true, c: x => cam(P(PED_POS, V(1, 0, 0), 5.1, V(0, 0, 1), 5.6, UP, 3.4), P(PED_POS, V(1, 0, 0), 4.8, V(0, 0, 1), 5.3, UP, 3.0), PED_POS.clone().add(V(0.6, 1.6, 0.9)), null, 56, 54, 0.05) },   // vase
  { d: 2.2, s: 44.15, c: x => cam(V(2.5, 6.0, -2.7), V(2.0, 5.6, -3.1), V(-4.1, 1.7, -5.6), V(-4.4, 2.1, -6.0), 46, 40, 0.035) },   // L8
  { d: 2.0, s: 47.4, c: x => cam(P(x.Wh, x.wf, 4.2, x.wr, 0.3, UP, 0.1), P(x.Wh, x.wf, 3.3, x.wr, 0.2, UP, 0.05), x.Wh.clone().add(V(0, -0.3, 0)), null, 40, 38) },   // L9, lamp dies
  { d: 1.8, s: 49.4, black: true, c: x => cam(P(x.Wh, x.wf, 2.3), P(x.Wh, x.wf, 2.2), x.Wh, null, 36) },
];
{ let o = 0; for (const e of EDIT) { e.sp = e.sp || 1; e.o = o; o += e.d; } }
const DURATION = EDIT.reduce((a, e) => a + e.d, 0);
const entryAt = T => EDIT.find(e => T >= e.o && T < e.o + e.d) || EDIT[EDIT.length - 1];
const storyAt = T => { const e = entryAt(T); return e.s + (T - e.o) * e.sp; };
function storyToOut(ts) {
  for (const e of EDIT) if (ts >= e.s - 1e-6 && ts < e.s + e.d * e.sp) return e.o + (ts - e.s) / e.sp;
  return null;
}
let curEntry = EDIT[0];
function shots(t, T) {
  if (window.overrideCam) { const o = window.overrideCam; camera.position.set(...o.pos); camera.lookAt(new THREE.Vector3(...o.tgt)); camera.fov = o.fov || 50; camera.updateProjectionMatrix(); camera.layers.enableAll(); if (o.bright) hemi.intensity = 4; return; }
  const e = curEntry, x = ctx(), sp = e.c(x);
  const lin = (T - e.o) / e.d, k = smooth(lin) * 0.35 + lin * 0.65;   // keeps moving right to the cut
  const pos = sp.a.clone().lerp(sp.b, k), tgt = sp.ta.clone().lerp(sp.tb, k);
  if (e.vase) {
    const v = vaseMesh.visible ? vaseMesh.position.clone() : shards.reduce((a, m) => a.add(m.position), new THREE.Vector3()).multiplyScalar(1 / shards.length);
    tgt.lerp(v, 0.8);
  }
  const sh = sp.shake;
  pos.x += noise(t, 1.3, 1) * sh; pos.y += noise(t, 1.7, 2) * sh; pos.z += noise(t, 1.1, 3) * sh;
  camera.position.copy(pos); camera.lookAt(tgt);
  camera.rotation.z += noise(t, 0.9, 5) * 0.006;
  camera.fov = lerp(sp.fa, sp.fb, k); camera.updateProjectionMatrix();
  const right = new THREE.Vector3().subVectors(tgt, pos).cross(UP).normalize();
  keyL.position.copy(pos).addScaledVector(right, 2.2).add(V(0, 2.2, 0));
  keyL.target.position.copy(tgt); keyL.target.updateMatrixWorld();
  keyL.intensity = 55 * (tgt.distanceTo(hp(kyle)) < 2.2 ? 0.5 : 1);
}

// ---------------------------------------------------------------- frame
const subEl = document.getElementById('sub'), blackEl = document.getElementById('black');
function subtitles(T) {
  let html = '';
  for (const [k, c] of Object.entries(CUE)) {
    const L = LINES[k], o = storyToOut(c);
    if (o !== null && T >= o - 0.03 && T < Math.min(o + L.dur + 0.3, entryAt(o).o + entryAt(o).d)) html = `<span class="who">${SPEAKER[L.who]}</span>${L.text}`;
  }
  subEl.innerHTML = html;
}
function renderOut(T) {
  curEntry = entryAt(T);
  renderAt(storyAt(T), T);
}
function renderAt(t, T = t) {
  pose(t);
  scene.updateMatrixWorld(true);
  stepPhysics(t);
  updateBreath(t);
  // door
  doorPivot.rotation.y = kf(t, [[0, 0], [0.5, 0], [1.6, 1.35], [3.0, 1.45]]);
  // clock
  pendulum.rotation.z = Math.sin(t * Math.PI) * 0.16;
  // curtains in the draught
  for (const c of curtains) {
    const p = c.geometry.attributes.position, b = c.userData.base;
    for (let i = 0; i < p.count; i++) {
      const x = b[i * 3], y = b[i * 3 + 1], hang = (3.2 - y) / 6.4;
      p.setZ(i, Math.sin(x * 5 + c.userData.side) * 0.12 + Math.sin(t * 1.3 + y * 0.8 + x * 2) * 0.12 * hang + Math.sin(t * 2.9 + y * 2.1) * 0.03 * hang);
    }
    p.needsUpdate = true; c.geometry.computeVertexNormals();
  }
  // dust
  for (let i = 0; i < DUST; i++) {
    dustPos[i * 3] = dustBase[i * 3] + Math.sin(t * 0.21 + i) * 0.25;
    dustPos[i * 3 + 1] = dustBase[i * 3 + 1] + Math.sin(t * 0.13 + i * 1.7) * 0.3 - ((t * 0.05 + i * 0.01) % 0.6);
    dustPos[i * 3 + 2] = dustBase[i * 3 + 2] + Math.cos(t * 0.17 + i * 0.3) * 0.25;
  }
  dustGeo.attributes.position.needsUpdate = true;
  // lamp: steady, flickers out at the end
  let lamp = 1;
  if (t > 48.7) lamp = (Math.sin(t * 61) > 0.1 ? 0.25 : 1) * (t > 49.25 ? 0 : 1);
  lampLight.intensity = 5 * lamp; shadeMat.emissiveIntensity = 1.2 * lamp;
  // the mirror world joins ours at the reveal
  if (t >= REVEAL) camera.layers.enable(1); else camera.layers.disable(1);
  shots(t, T);
  subtitles(T);
  blackEl.style.opacity = T < 0.25 ? 1 - T / 0.25 : (curEntry.black ? 1 : 0);
  renderer.render(scene, camera);
}
window.renderAt = renderOut;
window.DURATION = DURATION;
window.camDbg = () => [camera.position.toArray(), camera.getWorldDirection(new THREE.Vector3()).toArray(), camera.fov, vaseMesh.position.toArray(), vaseMesh.visible];
window.edit = () => ({ entries: EDIT.map(({ d, s, sp, o }) => ({ d, s, sp, o })), cues: Object.fromEntries(Object.entries(CUE).map(([k, c]) => [k, storyToOut(c)])), duration: DURATION });
window.events = () => EVENTS;
window.ready = true;
