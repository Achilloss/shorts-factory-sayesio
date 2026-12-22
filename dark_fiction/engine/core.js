// DARK FICTION engine: renderer, helpers, materials, props, cube-head characters, poses,
// trailer edit (story time -> screen time), cameras, subtitles, hook overlay.
// An episode's scene.js imports this, builds its set and cast, then calls run({...}).
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
export { THREE, RoundedBoxGeometry };

export const W = 1080, H = 1920, FPS = 30;
export const LINES = await (await fetch('build/lines.json')).json();
export const FACES = await (await fetch('build/faces/faces.json')).json();

// ------------------------------------------------------------------ helpers
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = x => { x = clamp(x); return x * x * (3 - 2 * x); };
export const lerp = (a, b, k) => a + (b - a) * k;
export function kf(t, ks) {           // keyframes [[t, v], ...], smoothstep between keys
  if (t <= ks[0][0]) return ks[0][1];
  for (let i = 1; i < ks.length; i++) if (t <= ks[i][0]) {
    const [t0, v0] = ks[i - 1], [t1, v1] = ks[i];
    return lerp(v0, v1, smooth((t - t0) / (t1 - t0)));
  }
  return ks[ks.length - 1][1];
}
export function rng(seed) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
export const noise = (t, f, seed) => Math.sin(t * f + seed) * 0.6 + Math.sin(t * f * 2.31 + seed * 1.7) * 0.3 + Math.sin(t * f * 5.17 + seed * 3.1) * 0.1;
export const V = (x, y, z) => new THREE.Vector3(x, y, z);
export const UP = V(0, 1, 0);
export const yawTo = (from, to) => Math.atan2(to.x - from.x, to.z - from.z);
export const P = (base, ...terms) => { const v = base.clone(); for (let i = 0; i < terms.length; i += 2) v.addScaledVector(terms[i], terms[i + 1]); return v; };

export function canvasTex(w, h, draw, repeat = [1, 1], srgb = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat); t.anisotropy = 8;
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
export function speckle(ctx, w, h, n, alpha, r = rng(3)) {
  for (let i = 0; i < n; i++) { const v = Math.floor(r() * 255); ctx.fillStyle = `rgba(${v},${v},${v},${alpha})`; ctx.fillRect(r() * w, r() * h, 1 + r() * 2, 1 + r() * 2); }
}
export const fabric = (base, seed = 1, rep = [2, 2]) => canvasTex(256, 256, (c, w, h) => {
  c.fillStyle = base; c.fillRect(0, 0, w, h);
  const r = rng(seed);
  for (let y = 0; y < h; y += 2) { c.fillStyle = `rgba(0,0,0,${0.05 + r() * 0.06})`; c.fillRect(0, y, w, 1); }
  for (let x = 0; x < w; x += 3) { c.fillStyle = `rgba(255,255,255,${0.02 + r() * 0.03})`; c.fillRect(x, 0, 1, h); }
  speckle(c, w, h, 2500, 0.06, r);
}, rep);
// text / UI panels (screens, signs, papers)
export function textTex(w, h, draw) { return canvasTex(w, h, draw, [1, 1]); }

// ------------------------------------------------------------------ renderer / scene / camera
export const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.6;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.getElementById('wrap').prepend(renderer.domElement);
export const scene = new THREE.Scene();
scene.background = new THREE.Color(0x020306);
export const camera = new THREE.PerspectiveCamera(45, W / H, 0.05, 200);
camera.layers.enableAll();
// camera-following key light (keeps faces readable in dark sets)
export const keyL = new THREE.SpotLight(0xd8def0, 55, 0, 0.32, 1.0, 1.4);
keyL.layers.enableAll(); scene.add(keyL, keyL.target);

// ------------------------------------------------------------------ geometry helpers
export function box(w, h, d, mat, x, y, z, parent = scene, cast = true) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  m.position.set(x, y, z); m.castShadow = cast; m.receiveShadow = true; parent.add(m); return m;
}
export function rbox(w, h, d, r, mat, x, y, z, parent = scene) {
  const m = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2, h / 2, d / 2)), mat);
  m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; parent.add(m); return m;
}
export function cyl(rt, rb, h, mat, x, y, z, parent = scene, seg = 24) {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), mat);
  m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; parent.add(m); return m;
}
export function plane(w, h, mat, x, y, z, ry = 0, parent = scene) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat);
  m.position.set(x, y, z); m.rotation.y = ry; m.receiveShadow = true; parent.add(m); return m;
}
export const std = (color, roughness = 0.7, metalness = 0, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness, metalness, ...extra });

// ------------------------------------------------------------------ surfaces
export const TEX = {
  wood: (seed = 11, tone = 70, rep = [3, 3]) => canvasTex(1024, 1024, (c, w, h) => {
    const r = rng(seed), plank = 64;
    for (let y = 0; y < h; y += plank) {
      let x = -r() * 300;
      while (x < w) {
        const len = 260 + r() * 340, tn = tone + r() * 35;
        c.fillStyle = `rgb(${tn},${tn * 0.62},${tn * 0.4})`; c.fillRect(x, y, len, plank);
        for (let g = 0; g < 26; g++) {
          c.strokeStyle = `rgba(30,15,6,${0.05 + r() * 0.12})`; c.lineWidth = 1 + r() * 2;
          c.beginPath(); const gy = y + r() * plank; c.moveTo(x, gy);
          c.bezierCurveTo(x + len * .3, gy + (r() - .5) * 10, x + len * .6, gy + (r() - .5) * 10, x + len, gy + (r() - .5) * 6); c.stroke();
        }
        c.fillStyle = 'rgba(10,5,2,.85)'; c.fillRect(x, y, 3, plank); x += len;
      }
      c.fillStyle = 'rgba(10,5,2,.9)'; c.fillRect(0, y, w, 3);
    }
    speckle(c, w, h, 9000, 0.05, r);
  }, rep),
  tiles: (a = '#bfc3c4', b = '#a9aeb0', size = 64, rep = [4, 4]) => canvasTex(512, 512, (c, w, h) => {
    for (let y = 0; y < h; y += size) for (let x = 0; x < w; x += size) { c.fillStyle = ((x + y) / size) % 2 ? a : b; c.fillRect(x, y, size, size); }
    c.strokeStyle = 'rgba(0,0,0,.35)'; c.lineWidth = 3;
    for (let p = 0; p <= w; p += size) { c.beginPath(); c.moveTo(p, 0); c.lineTo(p, h); c.stroke(); c.beginPath(); c.moveTo(0, p); c.lineTo(w, p); c.stroke(); }
    speckle(c, w, h, 6000, 0.05);
  }, rep),
  wallpaper: (base = '#3d3a33', line = 'rgba(110,100,80,.18)', seed = 5, rep = [4, 2]) => canvasTex(512, 512, (c, w, h) => {
    c.fillStyle = base; c.fillRect(0, 0, w, h); const r = rng(seed);
    for (let x = 0; x < w; x += 64) {
      c.fillStyle = 'rgba(0,0,0,.18)'; c.fillRect(x, 0, 30, h);
      for (let y = 0; y < h; y += 64) { c.strokeStyle = line; c.lineWidth = 2; c.beginPath(); c.ellipse(x + 47, y + 32, 9, 20, 0, 0, Math.PI * 2); c.stroke(); }
    }
    for (let i = 0; i < 60; i++) { const g = c.createRadialGradient(0, 0, 0, 0, 0, 30 + r() * 80); g.addColorStop(0, 'rgba(20,16,10,.18)'); g.addColorStop(1, 'rgba(20,16,10,0)'); c.save(); c.translate(r() * w, r() * h); c.fillStyle = g; c.fillRect(-120, -120, 240, 240); c.restore(); }
    speckle(c, w, h, 6000, 0.05, r);
  }, rep),
  plaster: (base = '#8d8a84', seed = 7, rep = [3, 2]) => canvasTex(512, 512, (c, w, h) => {
    c.fillStyle = base; c.fillRect(0, 0, w, h); const r = rng(seed);
    for (let i = 0; i < 90; i++) { const g = c.createRadialGradient(0, 0, 0, 0, 0, 20 + r() * 90); g.addColorStop(0, `rgba(0,0,0,${0.05 + r() * 0.08})`); g.addColorStop(1, 'rgba(0,0,0,0)'); c.save(); c.translate(r() * w, r() * h); c.fillStyle = g; c.fillRect(-120, -120, 240, 240); c.restore(); }
    speckle(c, w, h, 12000, 0.06, r);
  }, rep),
  concrete: (base = '#6b6b6b', seed = 9, rep = [4, 4]) => canvasTex(512, 512, (c, w, h) => {
    c.fillStyle = base; c.fillRect(0, 0, w, h); const r = rng(seed);
    for (let i = 0; i < 200; i++) { c.fillStyle = `rgba(${r() < .5 ? 0 : 255},${r() < .5 ? 0 : 255},${r() < .5 ? 0 : 255},0.02)`; c.beginPath(); c.arc(r() * w, r() * h, 5 + r() * 40, 0, 7); c.fill(); }
    speckle(c, w, h, 20000, 0.07, r);
  }, rep),
  grass: (seed = 4, rep = [6, 6]) => canvasTex(512, 512, (c, w, h) => {
    c.fillStyle = '#26361c'; c.fillRect(0, 0, w, h); const r = rng(seed);
    for (let i = 0; i < 9000; i++) { const g = 40 + r() * 70; c.strokeStyle = `rgba(${g * 0.5},${g},${g * 0.35},.7)`; c.lineWidth = 1; const x = r() * w, y = r() * h; c.beginPath(); c.moveTo(x, y); c.lineTo(x + (r() - .5) * 4, y - 4 - r() * 6); c.stroke(); }
  }, rep),
  carpet: (base = '#3b1a14', trim = '#7a5a2a', rep = [1, 1]) => canvasTex(512, 768, (c, w, h) => {
    c.fillStyle = base; c.fillRect(0, 0, w, h);
    c.strokeStyle = trim; c.lineWidth = 14; c.strokeRect(30, 30, w - 60, h - 60);
    c.strokeStyle = 'rgba(20,30,50,.8)'; c.lineWidth = 8; c.strokeRect(60, 60, w - 120, h - 120);
    for (let i = 0; i < 9; i++) { c.save(); c.translate(w / 2, h / 2); c.rotate(i * Math.PI / 9); c.strokeStyle = 'rgba(160,120,60,.35)'; c.lineWidth = 6; c.strokeRect(-110, -60, 220, 120); c.restore(); }
    speckle(c, w, h, 12000, 0.08);
  }, rep),
};

// a box room: floor, 4 walls, ceiling. Openings: [{wall:'back'|'front'|'left'|'right', a, b, y0, y1}]
export function makeRoom({ w = 9, d = 8, h = 9, floor, wall, ceil = 0x1b1a18, openings = [], skirting = 0x1e1812, parent = scene }) {
  const g = new THREE.Group(); parent.add(g);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(w * 2, d * 2), floor.isMaterial ? floor : new THREE.MeshStandardMaterial({ map: floor, roughness: 0.55 }));
  fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; g.add(fl);
  const wm = wall.isMaterial ? wall : new THREE.MeshStandardMaterial({ map: wall, roughness: 0.92 });
  const walls = { back: [0, -d, 0, w], front: [0, d, Math.PI, w], left: [-w, 0, Math.PI / 2, d], right: [w, 0, -Math.PI / 2, d] };
  for (const [name, [x, z, ry, half]] of Object.entries(walls)) {
    const ops = openings.filter(o => o.wall === name).sort((p, q) => p.a - q.a);
    const wg = new THREE.Group(); wg.position.set(x, 0, z); wg.rotation.y = ry; g.add(wg);
    const seg = (a, b, y0, y1) => { if (b - a < 1e-3 || y1 - y0 < 1e-3) return; box(b - a, y1 - y0, 0.3, wm, (a + b) / 2, (y0 + y1) / 2, 0, wg); };
    let cur = -half;
    for (const o of ops) { seg(cur, o.a, 0, h); seg(o.a, o.b, 0, o.y0); seg(o.a, o.b, o.y1, h); cur = o.b; }
    seg(cur, half, 0, h);
    if (skirting !== null) box(half * 2, 0.45, 0.1, std(skirting, 0.6), 0, 0.22, 0.18, wg, false);
  }
  const c = new THREE.Mesh(new THREE.PlaneGeometry(w * 2, d * 2), std(ceil, 1)); c.rotation.x = Math.PI / 2; c.position.y = h; g.add(c);
  return g;
}

// ------------------------------------------------------------------ props
export const PROPS = {
  table(x, z, { w = 4, d = 2.4, h = 2.4, mat = std(0x2b1b10, 0.45), parent = scene } = {}) {
    const g = new THREE.Group(); g.position.set(x, 0, z); parent.add(g);
    rbox(w, 0.16, d, 0.05, mat, 0, h, 0, g);
    for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) box(0.16, h, 0.16, mat, a * (w / 2 - 0.25), h / 2, b * (d / 2 - 0.25), g);
    return g;
  },
  chair(x, z, ry = 0, { mat = std(0x2b1b10, 0.5), parent = scene } = {}) {
    const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; parent.add(g);
    rbox(1.6, 0.14, 1.5, 0.04, mat, 0, 1.3, 0, g);
    for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) box(0.12, 1.3, 0.12, mat, a * 0.68, 0.65, b * 0.62, g);
    rbox(1.6, 1.8, 0.14, 0.04, mat, 0, 2.3, -0.7, g);
    return g;
  },
  armchair(x, z, ry = 0, color = '#3b4a32', parent = scene) {
    const m = std(0xffffff, 0.9); m.map = fabric(color, 4);
    const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; parent.add(g);
    rbox(3.2, 0.7, 2.6, 0.2, m, 0, 0.6, 0, g); rbox(3.2, 3.2, 0.7, 0.25, m, 0, 2.0, -1.2, g);
    rbox(0.6, 1.4, 2.6, 0.2, m, -1.6, 1.3, 0, g); rbox(0.6, 1.4, 2.6, 0.2, m, 1.6, 1.3, 0, g);
    rbox(2.1, 0.35, 2.0, 0.15, m, 0, 1.1, 0.15, g);
    return g;
  },
  sofa(x, z, ry = 0, color = '#5a2a2a', parent = scene) {
    const m = std(0xffffff, 0.9); m.map = fabric(color, 6, [4, 2]);
    const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; parent.add(g);
    rbox(6, 0.8, 2.6, 0.2, m, 0, 0.6, 0, g); rbox(6, 2.6, 0.7, 0.25, m, 0, 1.7, -1.2, g);
    rbox(0.6, 1.5, 2.6, 0.2, m, -3, 1.2, 0, g); rbox(0.6, 1.5, 2.6, 0.2, m, 3, 1.2, 0, g);
    for (const s of [-1.4, 1.4]) rbox(2.7, 0.35, 2.0, 0.15, m, s, 1.15, 0.15, g);
    return g;
  },
  bed(x, z, ry = 0, color = '#3a5a8a', parent = scene) {
    const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; parent.add(g);
    const wood = std(0x3a2616, 0.5), sheet = std(0xffffff, 0.9); sheet.map = fabric(color, 12);
    rbox(4, 0.9, 7, 0.1, wood, 0, 0.6, 0, g); rbox(3.8, 0.6, 6.8, 0.2, std(0xe8e4da, 0.95), 0, 1.3, 0, g);
    rbox(3.9, 0.3, 4.8, 0.15, sheet, 0, 1.65, 0.9, g); rbox(2.4, 0.45, 1.0, 0.2, std(0xf4f0e8, 0.95), 0, 1.75, -2.7, g);
    rbox(4.2, 3.2, 0.3, 0.08, wood, 0, 1.6, -3.5, g);
    return g;
  },
  lamp(x, y, z, { color = 0xffd6b8, intensity = 5, dist = 14, parent = scene } = {}) {
    const g = new THREE.Group(); g.position.set(x, y, z); parent.add(g);
    cyl(0.12, 0.3, 0.9, std(0x6b5a3a, 0.35, 0.7), 0, 0.45, 0, g);
    const shadeMat = std(0xe8c99a, 1, 0, { emissive: 0xffa04a, emissiveIntensity: 1.2, side: THREE.DoubleSide });
    const shade = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.65, 0.8, 24, 1, true), shadeMat); shade.position.y = 1.2; g.add(shade);
    const light = new THREE.PointLight(color, intensity, dist, 1.8); light.position.y = 1.2; light.layers.enableAll(); g.add(light);
    g.userData = { light, shadeMat, base: intensity };
    return g;
  },
  frame(w, h, x, y, z, ry, draw, parent = scene) {   // picture on the wall; draw(ctx,w,h) paints it
    const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; parent.add(g);
    box(w, h, 0.1, std(0x3a2a14, 0.4, 0.5), 0, 0, 0, g);
    const tex = canvasTex(256, Math.round(256 * h / w), draw);
    const p = new THREE.Mesh(new THREE.PlaneGeometry(w - 0.22, h - 0.22), std(0xffffff, 0.35)); p.material.map = tex; p.position.z = 0.06; g.add(p);
    g.userData.pic = p; return g;
  },
  screen(w, h, x, y, z, ry, parent = scene, res = 512) {   // glowing display; returns {mesh, ctx, tex, draw(fn)}
    const c = document.createElement('canvas'); c.width = res; c.height = Math.round(res * h / w);
    const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex, toneMapped: false }));
    m.position.set(x, y, z); m.rotation.y = ry; parent.add(m);
    const ctx = c.getContext('2d');
    return { mesh: m, ctx, tex, w: c.width, h: c.height, draw(fn) { fn(ctx, c.width, c.height); tex.needsUpdate = true; } };
  },
  door(x, z, ry = 0, { color = '#2a1c12', w = 2.6, h = 6.4, parent = scene } = {}) {   // pivot group; rotate .rotation.y to open
    const holder = new THREE.Group(); holder.position.set(x, 0, z); holder.rotation.y = ry; parent.add(holder);
    const pivot = new THREE.Group(); pivot.position.x = -w / 2; holder.add(pivot);
    const m = std(0xffffff, 0.6); m.map = fabric(color, 8);
    box(w - 0.05, h - 0.05, 0.18, m, w / 2, h / 2, 0, pivot);
    const knob = new THREE.Mesh(new THREE.SphereGeometry(0.1, 16, 12), std(0xa08040, 0.25, 0.9)); knob.position.set(w - 0.3, h * 0.48, 0.15); pivot.add(knob);
    const trim = std(0x1e1812, 0.6);
    box(0.2, h + 0.1, 0.4, trim, -w / 2 - 0.1, h / 2, 0, holder); box(0.2, h + 0.1, 0.4, trim, w / 2 + 0.1, h / 2, 0, holder); box(w + 0.4, 0.25, 0.4, trim, 0, h + 0.1, 0, holder);
    return { holder, pivot };
  },
  photo(w, h, draw) {   // loose photo/paper you can hold: plane with both sides
    const tex = canvasTex(256, Math.round(256 * h / w), draw);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.6, side: THREE.DoubleSide }));
    m.castShadow = true; return m;
  },
};

// soft light shafts (moon/spot beams) and dust
export function beam(from, to, { color = 0x8ea4dd, width = 4, opacity = 0.05, len = 13 } = {}) {
  const dir = new THREE.Vector3().subVectors(to, from).normalize();
  const tex = canvasTex(64, 256, (c, w, h) => {
    const img = c.createImageData(w, h);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const u = x / (w - 1), v = y / (h - 1); const a = Math.pow(Math.sin(Math.PI * u), 3) * Math.min(1, (1 - v) / 0.15) * Math.pow(v, 1.3);
      const i = (y * w + x) * 4; img.data[i] = img.data[i + 1] = img.data[i + 2] = 255 * a; img.data[i + 3] = 255;
    }
    c.putImageData(img, 0, 0);
  }, [1, 1], false);
  const mat = new THREE.MeshBasicMaterial({ color, transparent: true, opacity, alphaMap: tex, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false });
  const g = new THREE.Group(); scene.add(g);
  for (let i = 0; i < 4; i++) { const p = new THREE.Mesh(new THREE.PlaneGeometry(width - i * 0.5, len), mat); p.position.y = -len / 2; p.rotation.y = i * Math.PI / 4; g.add(p); }
  g.position.copy(from); g.quaternion.setFromUnitVectors(V(0, -1, 0), dir);
  return g;
}
export const dotTex = canvasTex(32, 32, (c, w, h) => { const g = c.createRadialGradient(16, 16, 0, 16, 16, 16); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, w, h); }, [1, 1], false);
export function dust(center, size, { n = 600, color = 0xc8d4ff, opacity = 0.5, sz = 0.035, seed = 77 } = {}) {
  const geo = new THREE.BufferGeometry(), base = new Float32Array(n * 3), pos = new Float32Array(n * 3), r = rng(seed);
  for (let i = 0; i < n; i++) base.set([center.x + (r() - .5) * size.x, center.y + (r() - .5) * size.y, center.z + (r() - .5) * size.z], i * 3);
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const pts = new THREE.Points(geo, new THREE.PointsMaterial({ size: sz, map: dotTex, color, transparent: true, opacity, blending: THREE.AdditiveBlending, depthWrite: false }));
  scene.add(pts);
  pts.userData.update = t => {
    for (let i = 0; i < n; i++) {
      pos[i * 3] = base[i * 3] + Math.sin(t * 0.21 + i) * 0.25;
      pos[i * 3 + 1] = base[i * 3 + 1] + Math.sin(t * 0.13 + i * 1.7) * 0.3 - ((t * 0.05 + i * 0.01) % 0.6);
      pos[i * 3 + 2] = base[i * 3 + 2] + Math.cos(t * 0.17 + i * 0.3) * 0.25;
    }
    geo.attributes.position.needsUpdate = true;
  };
  return pts;
}

// ------------------------------------------------------------------ characters
// Vivid outfit palette: each character in an episode gets clearly different colours.
export const PALETTE = {
  crimson: '#b3202c', cobalt: '#1f56c4', emerald: '#14905a', mustard: '#d9a514', violet: '#7434c2',
  orange: '#e0621a', teal: '#0f9199', magenta: '#bf2f7a', sky: '#3b9ae0', lime: '#7cb82a',
  white: '#e8e6e0', black: '#1a1a1e', navy: '#1b2a55', denim: '#355a8c', khaki: '#a8905a',
  charcoal: '#33343a', cream: '#e6d8b8', brown: '#5c3a22', grey: '#7d8087', pink: '#e88aa8', red: '#d02a1c',
};
const col = c => (c && c[0] !== '#' && PALETTE[c]) ? PALETTE[c] : c;

const faceTex = {};
for (const n of Object.keys(FACES)) {
  faceTex[n] = {};
  for (const [k, suf] of [['n', ''], ['f', '_fear'], ['a', '_anger']]) {
    const tx = new THREE.TextureLoader().load(`build/faces/${n}${suf}.png`);
    tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8; faceTex[n][k] = tx;
  }
}
await new Promise(r => setTimeout(r, 400));

export const HEAD = { w: 1.32, h: 1.36, d: 1.22, r: 0.24 };
export function setLayer(obj, layer) { obj.traverse(o => o.layers.set(layer)); }
const mouthTex = canvasTex(128, 64, (c, w, h) => { const g = c.createRadialGradient(64, 32, 2, 64, 32, 60); g.addColorStop(0, 'rgba(20,4,4,1)'); g.addColorStop(0.55, 'rgba(45,10,10,.95)'); g.addColorStop(1, 'rgba(60,20,18,0)'); c.save(); c.scale(1, 0.5); c.translate(0, 32); c.fillStyle = g; c.fillRect(0, 0, w, h * 2); c.restore(); }, [1, 1]);
const knit = color => canvasTex(128, 128, (c, w, h) => { c.fillStyle = color; c.fillRect(0, 0, w, h); for (let x = 0; x < w; x += 8) { c.fillStyle = 'rgba(255,255,255,.07)'; c.fillRect(x, 0, 3, h); } }, [3, 1]);

/* makeChar(name, o)
   face: key in faces.json         top / legs / shoe: colours (palette names ok)   seed
   child: true (smaller body)       hair: {color, style: 'short'|'long'|'bob'|'bun'|'curly'|'buzz'}
   hat: {type:'beanie'|'cap'|'fedora'|'tophat'|'hood'|'helmet'|'headband'|'veil'|'chef', color}
   glasses: 'dark'|'clear'|'square'   necklace: colour   tie: colour   bowtie: colour   scarf: colour
   earrings: colour   watch: true      badge: true (police)   gloves: colour|true   suit: lapel colour
   vest: colour (hi-vis/apron etc. over torso)   coat: colour (longer jacket)
*/
export function makeChar(name, o) {
  const F = FACES[o.face];
  if (!F) throw new Error('no face ' + o.face);
  const skin = std(F.skin, 0.55);
  const top = std(0xffffff, 0.92); top.map = fabric(col(o.top), o.seed || 1);
  const legs = std(0xffffff, 0.9); legs.map = fabric(col(o.legs), (o.seed || 1) + 1);
  const shoe = std(col(o.shoe) || 0x161412, 0.5);
  const hand = o.gloves ? std(o.gloves === true ? 0x0d0d0e : col(o.gloves), 0.6) : skin;
  const root = new THREE.Group(); root.name = name;
  const hips = new THREE.Group(); hips.position.y = 1.95; root.add(hips);
  const parts = { root, hips, name, o };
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
    const grip = new THREE.Group(); grip.position.set(0, -0.95, 0.1); el.add(grip);   // hold props here
    parts[s < 0 ? 'armL' : 'armR'] = sh; parts[s < 0 ? 'elbowL' : 'elbowR'] = el; parts[s < 0 ? 'handL' : 'handR'] = grip;
  }
  const neck = new THREE.Group(); neck.position.y = 1.98; torso.add(neck); parts.neck = neck;
  rbox(0.6, 0.18, 0.6, 0.05, skin, 0, 0.06, 0, neck);
  const head = new THREE.Group(); head.position.y = 0.76; neck.add(head); parts.head = head;
  const scalp = std(F.scalp, 0.5);
  // block heads (photographed whole head): hair colour on top / back, hair-to-skin on the sides, ears are in the photo
  let sideM = skin, backM = skin;
  if (F.block) {
    const sideTex = canvasTex(64, 128, (c, w, h) => { const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, F.hair); g.addColorStop(0.36, F.hair); g.addColorStop(0.46, F.skin); g.addColorStop(1, F.skin); c.fillStyle = g; c.fillRect(0, 0, w, h); }, [1, 1]);
    sideM = std(0xffffff, 0.6); sideM.map = sideTex; backM = std(F.hair, 0.75);
  }
  const hm = new THREE.Mesh(new RoundedBoxGeometry(HEAD.w, HEAD.h, HEAD.d, 5, HEAD.r), [sideM, sideM, scalp, skin, skin, F.block ? backM : skin]);
  hm.castShadow = hm.receiveShadow = true; head.add(hm); parts.headMesh = hm;
  if (!F.block) for (const s of [-1, 1]) { const e = rbox(0.12, 0.34, 0.22, 0.05, skin, s * (HEAD.w / 2 + 0.03), -0.02, 0.02, head); e.castShadow = false; }

  // face: upper + jaw split at the mouth line, gap strip + dark mouth behind
  // the face covers the whole front of the block head, edge to edge
  const fh = HEAD.h * (F.block ? 1.0 : 0.96), fw = HEAD.w * (F.block ? 1.0 : 0.96), fz = HEAD.d / 2 + 0.006, fy = F.block ? 0 : -0.01, m = F.mouth;
  const tint = new THREE.Color(1, 1, 1);
  const expr = { wF: { value: 0 }, wA: { value: 0 } }; parts.expr = expr;
  const faceMat = () => {
    const mt = new THREE.MeshStandardMaterial({ map: faceTex[o.face].n, transparent: true, roughness: 0.95, color: tint, depthWrite: false });
    mt.onBeforeCompile = sh => {
      sh.uniforms.mapF = { value: faceTex[o.face].f }; sh.uniforms.mapA = { value: faceTex[o.face].a };
      sh.uniforms.wF = expr.wF; sh.uniforms.wA = expr.wA;
      sh.fragmentShader = 'uniform sampler2D mapF;\nuniform sampler2D mapA;\nuniform float wF;\nuniform float wA;\n' +
        sh.fragmentShader.replace('#include <map_fragment>', `
          vec4 sN = texture2D( map, vMapUv ); vec4 sF = texture2D( mapF, vMapUv ); vec4 sA = texture2D( mapA, vMapUv );
          diffuseColor *= sN * ( 1.0 - wF - wA ) + sF * wF + sA * wA;`);
    };
    return mt;
  };
  const uvPlane = (w, h, v0, v1) => { const g = new THREE.PlaneGeometry(w, h); const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setY(i, v0 + uv.getY(i) * (v1 - v0)); return g; };
  const upper = new THREE.Mesh(uvPlane(fw, fh * m, 1 - m, 1), faceMat());
  upper.position.set(0, fy + fh / 2 - fh * m / 2, fz + 0.004); upper.renderOrder = 3; head.add(upper);
  const jaw = new THREE.Mesh(uvPlane(fw, fh * (1 - m), 0, 1 - m), faceMat());
  const jawY = fy - fh / 2 + fh * (1 - m) / 2; jaw.position.set(0, jawY, fz + 0.004); jaw.renderOrder = 3; head.add(jaw);
  const strip = new THREE.Mesh(uvPlane(fw, 1, 1 - m - 0.004, 1 - m + 0.004), faceMat());
  strip.position.set(0, fy + fh / 2 - fh * m, fz + 0.002); strip.renderOrder = 1; head.add(strip);
  const mouth = new THREE.Mesh(new THREE.PlaneGeometry(fw * 0.36, 1), new THREE.MeshBasicMaterial({ map: mouthTex, transparent: true, depthWrite: false }));
  mouth.position.set(0, strip.position.y, fz + 0.003); mouth.renderOrder = 2; head.add(mouth);
  parts.face = { upper, jaw, strip, mouth, jawY, fh, fw, fy, fz, mouthY: fy + fh / 2 - fh * m, tint };
  const lidMat = std(new THREE.Color(F.skin).multiplyScalar(0.92), 0.6);
  parts.lids = F.eyes.map(([ex, ey]) => {
    const g = new THREE.PlaneGeometry(fw * 0.17, fh * 0.075); g.translate(0, -fh * 0.0375, 0);
    const l = new THREE.Mesh(g, lidMat); l.position.set((ex - 0.5) * fw, fy + (0.5 - ey) * fh + fh * 0.04, fz + 0.009);
    l.renderOrder = 4; l.scale.y = 0.001; head.add(l); return l;
  });
  const eyeY = fy + (0.5 - F.eyes[0][1]) * fh;

  // ---- hair
  if (o.hair && !F.block) {
    const hmat = std(col(o.hair.color || o.hair), 0.75), st = o.hair.style || 'short';
    if (st === 'buzz') rbox(HEAD.w + 0.03, 0.2, HEAD.d + 0.03, 0.1, hmat, 0, HEAD.h / 2 - 0.05, 0, head);
    else {
      rbox(HEAD.w + 0.1, 0.42, HEAD.d + 0.1, 0.2, hmat, 0, HEAD.h / 2 - 0.08, 0, head);
      rbox(HEAD.w + 0.1, 1.0, 0.3, 0.12, hmat, 0, 0.1, -HEAD.d / 2 + 0.06, head);
    }
    if (st === 'curly') for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2; const s = new THREE.Mesh(new THREE.SphereGeometry(0.2, 10, 8), hmat); s.position.set(Math.cos(a) * 0.55, HEAD.h / 2 + 0.05, Math.sin(a) * 0.5); s.castShadow = true; head.add(s); }
    if (st === 'long' || st === 'bob') {
      const L = st === 'long' ? 2.2 : 1.3;
      for (const s of [-1, 1]) rbox(0.22, L, HEAD.d * 0.8, 0.08, hmat, s * (HEAD.w / 2 + 0.06), HEAD.h / 2 - L / 2 - 0.02, -0.1, head);
      rbox(HEAD.w + 0.14, L, 0.34, 0.12, hmat, 0, HEAD.h / 2 - L / 2, -HEAD.d / 2 - 0.02, head);
      if (st === 'bob') rbox(HEAD.w + 0.12, 0.22, 0.2, 0.08, hmat, 0, HEAD.h / 2 - 0.2, HEAD.d / 2 - 0.02, head);
    } else if (st !== 'buzz') for (const s of [-1, 1]) rbox(0.16, 0.8, HEAD.d * 0.75, 0.08, hmat, s * (HEAD.w / 2 + 0.04), 0.25, -0.12, head);
    if (st === 'bun') { const b = new THREE.Mesh(new THREE.SphereGeometry(0.34, 16, 12), hmat); b.position.set(0, HEAD.h / 2 + 0.2, -0.35); b.castShadow = true; head.add(b); }
  }
  // ---- hats
  if (o.hat) {
    const t = o.hat.type || o.hat, hc = col(o.hat.color) || '#121214', hmat = std(hc, 0.85);
    if (t === 'beanie') {
      const bm = std(0xffffff, 1); bm.map = knit(hc);
      rbox(HEAD.w + 0.08, 0.6, HEAD.d + 0.08, 0.25, bm, 0, HEAD.h / 2 - 0.12, 0, head); rbox(HEAD.w + 0.12, 0.2, HEAD.d + 0.12, 0.08, bm, 0, HEAD.h / 2 - 0.4, 0, head);
    } else if (t === 'cap') {
      rbox(HEAD.w + 0.06, 0.45, HEAD.d + 0.06, 0.2, hmat, 0, HEAD.h / 2 + 0.02, 0, head);
      rbox(HEAD.w * 0.9, 0.06, 0.7, 0.03, hmat, 0, HEAD.h / 2 - 0.12, HEAD.d / 2 + 0.3, head);
    } else if (t === 'fedora') {
      cyl(1.15, 1.15, 0.06, hmat, 0, HEAD.h / 2 + 0.02, 0, head, 32);
      cyl(0.62, 0.7, 0.62, hmat, 0, HEAD.h / 2 + 0.33, 0, head, 32);
      cyl(0.71, 0.71, 0.13, std(0x111111, 0.5), 0, HEAD.h / 2 + 0.1, 0, head, 32);
    } else if (t === 'tophat') {
      cyl(1.0, 1.0, 0.06, hmat, 0, HEAD.h / 2 + 0.02, 0, head, 32); cyl(0.6, 0.6, 1.2, hmat, 0, HEAD.h / 2 + 0.62, 0, head, 32);
    } else if (t === 'hood') {
      rbox(HEAD.w + 0.3, HEAD.h + 0.25, HEAD.d + 0.3, 0.3, hmat, 0, 0.12, -0.18, head);
    } else if (t === 'helmet') {
      const hl = new THREE.Mesh(new THREE.SphereGeometry(0.95, 24, 16, 0, Math.PI * 2, 0, Math.PI / 2), std(hc, 0.4, 0.2)); hl.position.y = HEAD.h / 2 - 0.25; hl.scale.set(1, 0.8, 1); hl.castShadow = true; head.add(hl);
    } else if (t === 'headband') {
      rbox(HEAD.w + 0.06, 0.14, HEAD.d + 0.06, 0.06, hmat, 0, HEAD.h / 2 - 0.32, 0, head);
    } else if (t === 'veil') {
      const v = new THREE.Mesh(new THREE.PlaneGeometry(HEAD.w + 0.6, 2.8), std(0xffffff, 0.9, 0, { transparent: true, opacity: 0.55, side: THREE.DoubleSide }));
      v.position.set(0, HEAD.h / 2 - 1.3, -HEAD.d / 2 - 0.12); head.add(v);
      rbox(HEAD.w + 0.06, 0.12, HEAD.d + 0.06, 0.06, std(0xf0e6c8, 0.4, 0.4), 0, HEAD.h / 2 - 0.1, 0, head);
    } else if (t === 'chef') {
      cyl(0.62, 0.55, 0.9, std(0xf2f2ee, 0.9), 0, HEAD.h / 2 + 0.42, 0, head, 24);
    }
  }
  // ---- glasses
  if (o.glasses) {
    const dark = o.glasses === 'dark';
    const lensMat = dark ? std(0x050505, 0.08, 0.6) : new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.05, transmission: 0, transparent: true, opacity: 0.12 });
    const rim = std(o.glassesColor ? col(o.glassesColor) : 0x1b1b1b, 0.3, 0.9);
    for (const [ex] of F.eyes) {
      const x = (ex - 0.5) * fw;
      if (o.glasses === 'square') {
        const fr = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.02, 4, 4), rim); fr.rotation.z = Math.PI / 4; fr.scale.set(1.15, 0.8, 1); fr.position.set(x, eyeY, fz + 0.05); head.add(fr);
      } else {
        const ring = new THREE.Mesh(new THREE.TorusGeometry(0.195, 0.02, 8, 32), rim); ring.position.set(x, eyeY, fz + 0.05); head.add(ring);
      }
      if (dark) { const lens = new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.19, 0.02, 28), lensMat); lens.rotation.x = Math.PI / 2; lens.position.set(x, eyeY, fz + 0.05); lens.renderOrder = 5; head.add(lens); }
    }
    box(0.2, 0.03, 0.03, rim, 0, eyeY + 0.05, fz + 0.06, head, false);
    for (const s of [-1, 1]) box(0.03, 0.03, HEAD.d * 0.8, rim, s * (HEAD.w / 2 + 0.01), eyeY, 0.15, head, false);
  }
  // ---- neck / torso accessories (front of torso is +z at 0.49)
  const front = 0.5;
  if (o.suit) {   // lapels + shirt
    box(0.5, 1.2, 0.02, std(0xf2f2f0, 0.7), 0, 1.4, front + 0.005, torso, false);
    for (const s of [-1, 1]) { const l = box(0.34, 1.3, 0.04, std(col(o.suit), 0.6), s * 0.3, 1.35, front + 0.02, torso, false); l.rotation.z = s * 0.25; }
  }
  if (o.tie) { box(0.18, 0.2, 0.05, std(col(o.tie), 0.5), 0, 1.86, front + 0.04, torso, false); const tb = box(0.22, 0.95, 0.04, std(col(o.tie), 0.5), 0, 1.3, front + 0.04, torso, false); }
  if (o.bowtie) for (const s of [-1, 1]) { const b = box(0.26, 0.2, 0.06, std(col(o.bowtie), 0.5), s * 0.13, 1.86, front + 0.04, torso, false); b.rotation.z = s * 0.3; }
  if (o.necklace) {
    const nm = std(col(o.necklace), 0.25, 0.9);
    const ch = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.025, 6, 40, Math.PI), nm); ch.rotation.z = Math.PI; ch.position.set(0, 1.95, front + 0.02); torso.add(ch);
    const pd = new THREE.Mesh(new THREE.OctahedronGeometry(0.09), std(o.pendant ? col(o.pendant) : 0xc8102e, 0.15, 0.5)); pd.position.set(0, 1.5, front + 0.05); torso.add(pd);
  }
  if (o.scarf) { const sm = std(0xffffff, 0.95); sm.map = knit(col(o.scarf)); rbox(1.3, 0.35, 1.2, 0.15, sm, 0, 2.0, 0, torso); rbox(0.36, 1.0, 0.12, 0.06, sm, 0.35, 1.45, front + 0.06, torso); }
  if (o.vest) { const vm = std(col(o.vest), 0.8); rbox(2.04, 1.5, 1.04, 0.12, vm, 0, 1.1, 0, torso); }
  if (o.coat) { const cm = std(0xffffff, 0.9); cm.map = fabric(col(o.coat), (o.seed || 1) + 5); rbox(2.06, 0.9, 1.06, 0.12, cm, 0, -0.35, 0, torso); }
  if (o.badge) { const b = new THREE.Mesh(new THREE.CircleGeometry(0.13, 6), std(0xd4af37, 0.25, 0.9)); b.position.set(-0.55, 1.55, front + 0.02); torso.add(b); }
  if (o.earrings) for (const s of [-1, 1]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.06, 10, 8), std(col(o.earrings), 0.2, 0.9)); e.position.set(s * (HEAD.w / 2 + 0.06), -0.25, 0.05); head.add(e); }
  if (o.watch) { rbox(0.76, 0.14, 0.76, 0.05, std(0x222222, 0.3, 0.7), 0, -0.62, 0, parts.elbowL); const wf = cyl(0.2, 0.2, 0.05, std(0xd4af37, 0.25, 0.9), 0, -0.62, 0.4, parts.elbowL, 20); wf.rotation.x = Math.PI / 2; }
  if (o.child) { root.scale.setScalar(0.62); head.scale.setScalar(1.28); }

  setJaw(parts, 0);
  root.traverse(c => { if (c.isMesh && c.renderOrder === 0 && c.castShadow !== false) c.castShadow = true; });
  scene.add(root);
  return parts;
}

// ------------------------------------------------------------------ props held in hands
export const HELD = {
  gun(mat = std(0x1a1a1c, 0.35, 0.85)) { const g = new THREE.Group(); box(0.22, 0.62, 0.3, mat, 0, -0.05, 0, g); box(0.22, 0.26, 1.05, mat, 0, 0.28, 0.38, g); box(0.1, 0.1, 0.25, mat, 0, 0.32, 0.98, g); g.rotation.x = Math.PI / 2; return g; },
  knife() { const g = new THREE.Group(); box(0.12, 0.45, 0.16, std(0x2a1a10, 0.6), 0, 0, 0, g); const b = box(0.05, 0.9, 0.2, std(0xcfd4d8, 0.15, 1), 0, 0.65, 0.02, g); g.rotation.x = Math.PI / 2; return g; },
  phone(screenColor = 0x4a7ad0) { const g = new THREE.Group(); rbox(0.5, 0.95, 0.08, 0.06, std(0x111111, 0.3, 0.5), 0, 0, 0, g); const s = plane(0.44, 0.86, new THREE.MeshBasicMaterial({ color: screenColor, toneMapped: false }), 0, 0, 0.045, 0, g); g.userData.screen = s; return g; },
  cup(color = 0xf2efe8) { const g = new THREE.Group(); cyl(0.2, 0.16, 0.42, std(color, 0.4), 0, 0, 0, g); cyl(0.17, 0.17, 0.02, std(0x5a3010, 0.2), 0, 0.2, 0, g); return g; },
  flowers() { const g = new THREE.Group(); for (let i = 0; i < 7; i++) { const s = cyl(0.015, 0.015, 1.0, std(0x2f6a2a, 0.7), (i - 3) * 0.03, 0.5, 0, g, 6); const f = new THREE.Mesh(new THREE.SphereGeometry(0.11, 10, 8), std([0xd8243a, 0xf2d24a, 0xf4f0f2, 0xc04aa0][i % 4], 0.7)); f.position.set((i - 3) * 0.06, 1.0 + (i % 3) * 0.06, (i % 2) * 0.06); g.add(f); } return g; },
  stone() { const m = new THREE.Mesh(new THREE.DodecahedronGeometry(0.2), std(0x6a6a66, 0.95)); m.scale.set(1, 0.8, 1.4); m.castShadow = true; return m; },
  paper(draw) { return PROPS.photo(0.9, 1.2, draw || ((c, w, h) => { c.fillStyle = '#f2efe6'; c.fillRect(0, 0, w, h); c.fillStyle = '#333'; for (let y = 30; y < h - 20; y += 16) c.fillRect(20, y, w - 40 - (y % 3) * 20, 4); })); },
  gavel() { const g = new THREE.Group(); cyl(0.04, 0.04, 0.9, std(0x3a2010, 0.5), 0, 0.3, 0, g, 8); const hd = cyl(0.14, 0.14, 0.5, std(0x4a2a14, 0.4), 0, 0.75, 0, g, 16); hd.rotation.z = Math.PI / 2; return g; },
  flashlight() { const g = new THREE.Group(); const b = cyl(0.09, 0.09, 0.7, std(0x222222, 0.4, 0.6), 0, 0, 0, g, 12); b.rotation.x = Math.PI / 2; const l = new THREE.SpotLight(0xfff2d8, 60, 30, 0.35, 0.5, 1.2); l.position.set(0, 0, 0.4); l.target.position.set(0, 0, 5); l.layers.enableAll(); g.add(l, l.target); g.userData.light = l; return g; },
};
export function hold(c, side, obj) { c[side === 'L' ? 'handL' : 'handR'].add(obj); return obj; }

// ------------------------------------------------------------------ poses
export function stand(c) {
  c.hips.position.y = 1.95; c.hips.rotation.set(0, 0, 0);
  for (const k of ['thighL', 'thighR', 'kneeL', 'kneeR', 'armL', 'armR', 'elbowL', 'elbowR', 'neck']) c[k].rotation.set(0, 0, 0);
  c.torso.rotation.set(0, 0, 0); c.torso.position.set(0, 0, 0);
  c.armL.rotation.z = -0.06; c.armR.rotation.z = 0.06;
}
export function sit(c, seatY = 1.3) {
  c.hips.position.y = seatY;
  c.thighL.rotation.x = c.thighR.rotation.x = -Math.PI / 2;
  c.kneeL.rotation.x = c.kneeR.rotation.x = Math.PI / 2 - 0.1;
  c.thighL.rotation.y = 0.08; c.thighR.rotation.y = -0.08;
  c.armL.rotation.x = c.armR.rotation.x = -0.55; c.elbowL.rotation.x = c.elbowR.rotation.x = -0.6;
}
export function kneel(c, lean = 0.3) {
  c.hips.position.y = 1.38; c.thighL.rotation.x = c.thighR.rotation.x = 0.05;
  c.kneeL.rotation.x = c.kneeR.rotation.x = Math.PI / 2; c.torso.rotation.x = lean;
}
export function walk(c, phase, amt = 1, arms = true) {
  const s = Math.sin(phase) * amt;
  c.thighL.rotation.x = s * 0.55; c.thighR.rotation.x = -s * 0.55;
  c.kneeL.rotation.x = Math.max(0, -Math.sin(phase + 0.9)) * amt * 0.7;
  c.kneeR.rotation.x = Math.max(0, Math.sin(phase + 0.9)) * amt * 0.7;
  if (arms) { c.armL.rotation.x = -s * 0.35; c.armR.rotation.x = s * 0.35; }
  c.hips.position.y = 1.95 - Math.abs(Math.cos(phase)) * 0.06 * amt;
}
export function runCycle(c, phase, amt = 1) {
  walk(c, phase, amt * 1.6, false);
  const s = Math.sin(phase) * amt; c.armL.rotation.x = -s * 0.9; c.armR.rotation.x = s * 0.9;
  c.elbowL.rotation.x = c.elbowR.rotation.x = -1.1 * amt; c.torso.rotation.x = 0.18 * amt;
}
export function lie(c, y = 0.49) {   // on the back, along the root's facing; set root yaw after
  c.root.rotation.order = 'YXZ'; c.root.rotation.x = -Math.PI / 2; c.root.position.y = y;
}
// moves a character along a path of points between t0..t1, walking; returns true while moving
export function walkPath(c, t, t0, t1, pts, { speed = 6.5, amt = 1 } = {}) {
  const k = clamp((t - t0) / (t1 - t0)), e = smooth(k);
  const segs = []; let L = 0; for (let i = 1; i < pts.length; i++) { const l = pts[i].distanceTo(pts[i - 1]); segs.push(l); L += l; }
  let d = e * L, i = 0; while (i < segs.length - 1 && d > segs[i]) { d -= segs[i]; i++; }
  const a = pts[i], b = pts[i + 1], p = a.clone().lerp(b, segs[i] ? d / segs[i] : 0);
  c.root.position.set(p.x, c.root.position.y, p.z); c.root.rotation.y = yawTo(a, b);
  if (k > 0 && k < 1) walk(c, (t - t0) * speed, Math.min(1, Math.sin(k * Math.PI) * 1.8) * amt);
  return k > 0 && k < 1;
}
export function blink(c, t, seed = 1) {
  const period = 3.1 + (seed % 5) * 0.37, ph = (t + seed * 0.71) % period;
  const v = ph < 0.16 ? Math.sin(ph / 0.16 * Math.PI) : 0;
  c.lids.forEach(l => l.scale.y = Math.max(0.001, v));
}
export function setExpr(c, f, a) { const s = Math.max(1, f + a); c.expr.wF.value = f / s; c.expr.wA.value = a / s; }
export function setJaw(c, open) {
  const f = c.face, d = open * f.fh * 0.04;
  f.jaw.position.y = f.jawY - d;
  f.strip.scale.y = Math.max(0.0001, d); f.strip.position.y = f.mouthY - d / 2;
  f.mouth.scale.y = Math.max(0.0001, d * 1.25); f.mouth.position.y = f.mouthY - d / 2; f.mouth.visible = d > 0.002;
}
export const hp = c => { const v = new THREE.Vector3(); c.head.getWorldPosition(v); return v; };
export const fwd = c => { const v = new THREE.Vector3(); c.root.getWorldDirection(v); v.y = 0; return v.normalize(); };
// turn the head toward a world point (yaw + pitch on the neck), weighted by k
export function lookAt(c, target, k = 1, maxYaw = 1.2) {
  c.root.updateMatrixWorld(true);
  const h = hp(c), ry = c.root.rotation.y + c.torso.rotation.y;
  let yaw = Math.atan2(target.x - h.x, target.z - h.z) - ry;
  yaw = Math.atan2(Math.sin(yaw), Math.cos(yaw));
  const pitch = -Math.atan2(target.y - h.y, Math.hypot(target.x - h.x, target.z - h.z));
  c.neck.rotation.y += clamp(yaw, -maxYaw, maxYaw) * k; c.neck.rotation.x += clamp(pitch, -0.6, 0.6) * k;
}
// arm pointing forward (aim / reach), side 'R'|'L', amount 0..1
export function reach(c, side, k, up = 0) {
  const a = c['arm' + side], e = c['elbow' + side];
  a.rotation.x = lerp(a.rotation.x, -Math.PI / 2 + 0.06 - up, k); e.rotation.x = lerp(e.rotation.x, 0, k);
}

// ------------------------------------------------------------------ breath puffs (cold air)
const puffTex = canvasTex(64, 64, (c, w, h) => { const g = c.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,.9)'); g.addColorStop(0.5, 'rgba(255,255,255,.35)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, w, h); }, [1, 1], false);
export function breath(chars) {   // chars: [{c, every, offset}] -> update(t)
  const pools = chars.map(({ c }) => Array.from({ length: 160 }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: puffTex, color: 0xdfe7ff, transparent: true, depthWrite: false, opacity: 0 })); s.visible = false; scene.add(s); return s; }));
  const _v = new THREE.Vector3(), _f = new THREE.Vector3();
  return t => chars.forEach(({ c, every = 3, offset = 0 }, ci) => {
    let used = 0; const pool = pools[ci];
    for (let t0 = offset - 3; t0 < t; t0 += every) {
      const a = t - t0; if (a < 0 || a > 2.3) continue;
      c.head.localToWorld(_v.set(0, c.face.mouthY - 0.05, HEAD.d / 2 + 0.12)); c.head.getWorldDirection(_f);
      const r = rng(Math.floor(t0 * 1000) + ci * 7919);
      for (let i = 0; i < 8 && used < pool.length; i++) {
        const s = pool[used++], sp = 0.35 + r() * 0.45, drag = (1 - Math.exp(-a * 1.6)) / 1.6;
        s.position.set(_v.x + (_f.x * sp + (r() - .5) * 0.25) * drag, _v.y + (r() - .3) * 0.12 * drag + 0.024 * a * a, _v.z + (_f.z * sp + (r() - .5) * 0.25) * drag);
        const sz = 0.12 + a * (0.35 + r() * 0.3); s.scale.set(sz, sz, 1);
        s.material.opacity = 0.2 * Math.min(1, a / 0.2) * Math.pow(1 - a / 2.3, 1.6); s.visible = true;
      }
    }
    for (let i = used; i < pool.length; i++) pool[i].visible = false;
  });
}

// ------------------------------------------------------------------ dialogue
export function talk(key, t, CUE) {
  const L = LINES[key], a = t - CUE[key];
  if (!L || a < 0 || a >= L.dur) return 0;
  return L.env[Math.min(L.env.length - 1, Math.floor(a * FPS))] || 0;
}
// jaw + nod for every line a character speaks
export function speakAll(c, t, CUE) {
  let j = 0; for (const k of Object.keys(CUE)) if (LINES[k] && LINES[k].who === c.name) j = Math.max(j, talk(k, t, CUE));
  setJaw(c, j); c.neck.rotation.x += j * 0.035; return j;
}

// ------------------------------------------------------------------ trailer edit + cameras + overlays
// cam(a, b, ta, tb, fovA, fovB, shake): camera moves a->b looking ta->tb over the shot
export const cam = (a, b, ta, tb, fa, fb = fa, shake = 0.03) => ({ a, b, ta, tb: tb || ta, fa, fb, shake });
// a camera framing a character's face: dist in front, side offset, height offset
export function faceCam(c, d0, d1, { side = 0.3, up = 0.05, fov = 40, fov1, shake = 0.03, tgtUp = -0.15 } = {}) {
  const h = hp(c), f = new THREE.Vector3(0, 0, 1).applyQuaternion(c.head.getWorldQuaternion(new THREE.Quaternion())); f.y = 0; f.normalize();
  const r = V(f.z, 0, -f.x);
  return cam(P(h, f, d0, r, side, UP, up), P(h, f, d1, r, side * 0.8, UP, up * 0.6), h.clone().add(V(0, tgtUp, 0)), null, fov, fov1 || fov, shake);
}

const subEl = document.getElementById('sub'), blackEl = document.getElementById('black');
const hookEl = document.getElementById('hook'), tagEl = document.getElementById('tag');

/* run({ CUE, SPEAKER, EDIT, update(t, T), HOOK:{text, until}, TAG, REVEAL, SFX:[{type,t,gain,pan}], onShot })
   EDIT entries: { d, s, sp, c: ctx => cam(...), black, track: (pos,tgt,t)=>{} , key: scale } */
export function run(ep) {
  const { EDIT, CUE } = ep;
  let o = 0; for (const e of EDIT) { e.sp = e.sp || 1; e.o = o; o += e.d; }
  const DURATION = o;
  const entryAt = T => EDIT.find(e => T >= e.o && T < e.o + e.d) || EDIT[EDIT.length - 1];
  const storyAt = T => { const e = entryAt(T); return e.s + (T - e.o) * e.sp; };
  const storyToOut = ts => { for (const e of EDIT) if (ts >= e.s - 1e-6 && ts < e.s + e.d * e.sp) return e.o + (ts - e.s) / e.sp; return null; };
  let cur = EDIT[0];
  function shots(t, T) {
    if (window.overrideCam) { const q = window.overrideCam; camera.position.set(...q.pos); camera.lookAt(V(...q.tgt)); camera.fov = q.fov || 50; camera.updateProjectionMatrix(); return; }
    const sp = cur.c(t);
    const lin = (T - cur.o) / cur.d, k = smooth(lin) * 0.35 + lin * 0.65;
    const pos = sp.a.clone().lerp(sp.b, k), tgt = sp.ta.clone().lerp(sp.tb, k);
    if (cur.track) cur.track(pos, tgt, t);
    const sh = sp.shake;
    pos.x += noise(t, 1.3, 1) * sh; pos.y += noise(t, 1.7, 2) * sh; pos.z += noise(t, 1.1, 3) * sh;
    camera.position.copy(pos); camera.lookAt(tgt); camera.rotation.z += noise(t, 0.9, 5) * 0.006 + (sp.roll || 0);
    camera.fov = lerp(sp.fa, sp.fb, k); camera.updateProjectionMatrix();
    const right = new THREE.Vector3().subVectors(tgt, pos).cross(UP).normalize();
    keyL.position.copy(pos).addScaledVector(right, 2.2).add(V(0, 2.2, 0));
    keyL.target.position.copy(tgt); keyL.target.updateMatrixWorld();
    keyL.intensity = (ep.KEY || 55) * (cur.key ?? 1);
  }
  function subtitles(T) {
    let html = '';
    for (const [k, c] of Object.entries(CUE)) {
      const L = LINES[k]; if (!L) continue; const oo = storyToOut(c);
      if (oo !== null && T >= oo - 0.03 && T < Math.min(oo + L.dur + 0.3, entryAt(oo).o + entryAt(oo).d)) html = `<span class="who">${ep.SPEAKER[L.who] || L.who.toUpperCase()}</span>${L.text}`;
    }
    subEl.innerHTML = html;
  }
  function renderOut(T) {
    cur = entryAt(T); const t = storyAt(T);
    ep.update(t, T, cur);
    scene.updateMatrixWorld(true);
    shots(t, T);
    subtitles(T);
    // hook: big line over the first seconds, series tag top-left
    if (hookEl && ep.HOOK) { const a = T < ep.HOOK.until ? clamp(T / 0.25) * clamp((ep.HOOK.until - T) / 0.3) : 0; hookEl.style.opacity = a; hookEl.innerHTML = ep.HOOK.text; hookEl.style.transform = `scale(${1.06 - 0.06 * clamp(T / ep.HOOK.until)})`; }
    if (tagEl && ep.TAG) { tagEl.textContent = ep.TAG; tagEl.style.opacity = T < 4 ? clamp((T - 0.3) / 0.3) * clamp((4 - T) / 0.5) : 0; }
    blackEl.style.opacity = T < 0.2 ? 1 - T / 0.2 : (cur.black ? 1 : (cur.flash ? 0 : 0));
    if (ep.overlay) ep.overlay(t, T, cur);
    renderer.render(scene, camera);
  }
  window.renderAt = renderOut;
  window.DURATION = DURATION;
  window.events = () => ep.events ? ep.events() : [];
  window.edit = () => {
    const sfx = [];
    for (const s of ep.SFX || []) { const oo = s.screen ? s.t : storyToOut(s.t); if (oo !== null && oo !== undefined) sfx.push({ ...s, o: oo }); }
    for (const e of EDIT) if (e.whoosh) sfx.push({ type: 'whoosh', o: e.o - 0.3, gain: e.whoosh });
    const black = EDIT.find(e => e.black);
    return {
      entries: EDIT.map(({ d, s, sp, o }) => ({ d, s, sp, o })), duration: DURATION,
      cues: Object.fromEntries(Object.entries(CUE).map(([k, c]) => [k, storyToOut(c)])),
      sfx, black: black ? black.o : DURATION, reveal: ep.REVEAL !== undefined ? storyToOut(ep.REVEAL) : DURATION * 0.75,
      score: ep.SCORE || {},
    };
  };
  window.ready = true;
  return { storyToOut, entryAt };
}
