// Blocky-character skit renderer. Loaded by render/index.html; driven frame-by-frame from render.js.
import * as THREE from 'three';

const W = 1080, H = 1920;
let TL, FPS, renderer, scene, camera, overlay, ctx, chars = {};

const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const ease = x => x < 0 ? 0 : x > 1 ? 1 : x * x * (3 - 2 * x);
const backOut = x => { x = clamp(x, 0, 1); const c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2; };
const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.75, metalness: 0, ...o });

function box(w, h, d, color, x = 0, y = 0, z = 0, opts) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), typeof color === 'string' || typeof color === 'number' ? mat(color, opts) : color);
  m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true;
  return m;
}

// ------------------------------------------------------------------ characters
function makeChar(key, c, idx) {
  const g = new THREE.Group();
  const s = c.scale;
  const shoe = '#1d1f24';
  const legs = [];
  for (const sx of [-1, 1]) {
    const hip = new THREE.Group(); hip.position.set(0.19 * sx, 0.75, 0);
    hip.add(box(0.36, 0.62, 0.38, c.pants, 0, -0.31, 0));
    hip.add(box(0.37, 0.14, 0.42, shoe, 0, -0.68, 0.02));
    g.add(hip); legs.push(hip);
  }
  const body = new THREE.Group(); body.position.y = 0.75; g.add(body);
  body.add(box(0.82, 0.8, 0.44, c.shirt, 0, 0.4, 0));
  const arms = [];
  for (const sx of [-1, 1]) {
    const sh = new THREE.Group(); sh.position.set(0.56 * sx, 0.74, 0);
    sh.add(box(0.29, 0.56, 0.32, c.shirt, 0, -0.24, 0));
    sh.add(box(0.27, 0.22, 0.3, c.skin, 0, -0.62, 0));
    body.add(sh); arms.push(sh);
  }
  const neck = new THREE.Group(); neck.position.y = 0.82; body.add(neck);
  const head = new THREE.Group(); head.position.y = 0.36; neck.add(head);
  head.add(box(0.68, 0.68, 0.68, c.skin));
  const F = 0.342;
  const eyes = [], brows = [];
  for (const sx of [-1, 1]) {
    const e = new THREE.Group(); e.position.set(0.15 * sx, 0.06, F);
    e.add(box(0.1, 0.15, 0.02, '#14161a'));
    e.add(box(0.035, 0.045, 0.02, '#ffffff', 0.02, 0.035, 0.006));
    head.add(e); eyes.push(e);
    const b = box(0.16, 0.035, 0.02, c.hair, 0.15 * sx, 0.19, F); head.add(b); brows.push(b);
  }
  const mouth = box(0.2, 0.06, 0.02, '#3b1a16', 0, -0.15, F + 0.004); head.add(mouth);
  const teeth = box(0.17, 0.03, 0.02, '#f4f4f0', 0, -0.13, F + 0.008); head.add(teeth);
  // hair
  head.add(box(0.72, 0.14, 0.72, c.hair, 0, 0.36, 0));
  head.add(box(0.72, 0.42, 0.1, c.hair, 0, 0.16, -0.32));
  for (const sx of [-1, 1]) head.add(box(0.06, 0.2, 0.5, c.hair, 0.35 * sx, 0.24, -0.08));
  const extras = {};
  const ex = c.extra || [];
  if (ex.includes('mustache')) head.add(box(0.34, 0.07, 0.04, c.hair, 0, -0.065, F + 0.01));
  if (ex.includes('beard')) {
    head.add(box(0.7, 0.2, 0.7, c.hair, 0, -0.27, 0.01));
    for (const sx of [-1, 1]) head.add(box(0.06, 0.34, 0.5, c.hair, 0.35 * sx, -0.12, 0.08));
    head.add(box(0.36, 0.06, 0.04, c.hair, 0, -0.07, F + 0.01));
  }
  if (ex.includes('glasses')) {
    for (const sx of [-1, 1]) {
      const fr = new THREE.Group(); fr.position.set(0.15 * sx, 0.06, F + 0.03);
      fr.add(box(0.22, 0.03, 0.02, '#202020', 0, 0.1, 0)); fr.add(box(0.22, 0.03, 0.02, '#202020', 0, -0.1, 0));
      fr.add(box(0.03, 0.22, 0.02, '#202020', -0.1, 0, 0)); fr.add(box(0.03, 0.22, 0.02, '#202020', 0.1, 0, 0));
      fr.add(new THREE.Mesh(new THREE.PlaneGeometry(0.19, 0.19), new THREE.MeshStandardMaterial({ color: '#bfe6ff', transparent: true, opacity: 0.25 })));
      head.add(fr);
    }
    head.add(box(0.08, 0.03, 0.02, '#202020', 0, 0.06, F + 0.03));
  }
  if (ex.includes('cap') || ex.includes('propeller')) {
    const capc = ex.includes('propeller') ? '#e2463c' : '#f2f2f2';
    head.add(box(0.74, 0.18, 0.74, capc, 0, 0.42, 0));
    head.add(box(0.6, 0.04, 0.32, capc, 0, 0.34, 0.5));
    if (ex.includes('propeller')) {
      const p = new THREE.Group(); p.position.y = 0.62;
      p.add(box(0.05, 0.12, 0.05, '#ffd21f', 0, -0.06, 0));
      p.add(box(0.7, 0.02, 0.1, '#2f8cff')); p.add(box(0.1, 0.02, 0.7, '#ffd21f'));
      head.add(p); extras.prop = p;
    }
  }
  if (ex.includes('backpack')) {
    body.add(box(0.62, 0.62, 0.22, '#ff8a1f', 0, 0.42, -0.32));
    for (const sx of [-1, 1]) body.add(box(0.08, 0.7, 0.04, '#d46a12', 0.25 * sx, 0.42, 0.23));
  }
  g.scale.setScalar(s);
  g.position.set(c.x, 0, c.z);
  g.rotation.y = c.face;
  scene.add(g);
  return { key, c, idx, g, s, legs, body, arms, neck, head, eyes, brows, mouth, teeth, extras, look: 0 };
}

// ------------------------------------------------------------------ room
function planks() {
  const cv = document.createElement('canvas'); cv.width = 512; cv.height = 512;
  const x = cv.getContext('2d');
  const cols = ['#b07a4a', '#a8713f', '#b98552', '#a36b3c'];
  for (let r = 0; r < 8; r++) {
    let off = (r * 137) % 512;
    for (let k = -1; k < 3; k++) {
      x.fillStyle = cols[(r + k + 4) % 4]; x.fillRect(off + k * 256, r * 64, 256, 64);
      x.fillStyle = 'rgba(0,0,0,0.25)'; x.fillRect(off + k * 256, r * 64, 3, 64);
    }
    x.fillStyle = 'rgba(0,0,0,0.3)'; x.fillRect(0, r * 64, 512, 3);
  }
  const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(6, 6);
  t.colorSpace = THREE.SRGBColorSpace; return t;
}

function stripes() {
  const cv = document.createElement('canvas'); cv.width = 256; cv.height = 256;
  const x = cv.getContext('2d');
  x.fillStyle = '#e9dcc4'; x.fillRect(0, 0, 256, 256);
  x.fillStyle = '#e1d1b5'; for (let i = 0; i < 256; i += 64) x.fillRect(i, 0, 32, 256);
  const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(10, 3);
  t.colorSpace = THREE.SRGBColorSpace; return t;
}

function buildRoom() {
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.MeshStandardMaterial({ map: planks(), roughness: 0.8 }));
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(40, 12), new THREE.MeshStandardMaterial({ map: stripes(), roughness: 0.95 }));
  wall.position.set(0, 6, -3.2); wall.receiveShadow = true; scene.add(wall);
  scene.add(box(40, 0.3, 0.1, '#fbf7ef', 0, 0.15, -3.14));
  const side = new THREE.Mesh(new THREE.PlaneGeometry(20, 12), mat('#dccdb2'));
  side.position.set(-6.5, 6, 4); side.rotation.y = Math.PI / 2; scene.add(side);

  // window behind son/kevin
  const win = new THREE.Group(); win.position.set(0.6, 3.0, -3.12);
  const sky = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 1.6), new THREE.MeshBasicMaterial({ color: '#8fd3ff' }));
  win.add(sky);
  win.add(box(1.0, 0.5, 0.01, '#bfe9ff', -0.5, -0.45, 0.01, { emissive: '#bfe9ff', emissiveIntensity: 0.1 }));
  win.add(box(2.4, 0.12, 0.12, '#ffffff', 0, 0.86, 0.05)); win.add(box(2.4, 0.12, 0.12, '#ffffff', 0, -0.86, 0.05));
  win.add(box(0.12, 1.8, 0.12, '#ffffff', -1.16, 0, 0.05)); win.add(box(0.12, 1.8, 0.12, '#ffffff', 1.16, 0, 0.05));
  win.add(box(0.08, 1.6, 0.08, '#ffffff', 0, 0, 0.05)); win.add(box(2.2, 0.08, 0.08, '#ffffff', 0, 0, 0.05));
  win.add(box(2.6, 0.1, 0.3, '#ffffff', 0, -0.95, 0.12));
  // curtains
  win.add(box(0.5, 2.2, 0.08, '#d9534f', -1.45, -0.1, 0.15)); win.add(box(0.5, 2.2, 0.08, '#d9534f', 1.45, -0.1, 0.15));
  scene.add(win);
  // clouds + sun in window
  for (const [cx, cy] of [[-0.5, 0.3], [0.5, 0.45]]) for (let k = 0; k < 3; k++)
    win.add(box(0.28, 0.18, 0.01, '#ffffff', cx + k * 0.18 - 0.18, cy + (k === 1 ? 0.06 : 0), 0.005));

  // couch behind Mike
  const couch = new THREE.Group(); couch.position.set(3.4, 0, -2.4);
  couch.add(box(3.2, 0.5, 1.0, '#5a7d6c', 0, 0.45, 0)); couch.add(box(3.2, 0.9, 0.3, '#4f6f60', 0, 0.95, -0.38));
  couch.add(box(0.3, 0.75, 1.0, '#4f6f60', -1.6, 0.6, 0)); couch.add(box(0.3, 0.75, 1.0, '#4f6f60', 1.6, 0.6, 0));
  couch.add(box(0.5, 0.45, 0.14, '#f2c14e', -0.9, 0.95, -0.18)); couch.add(box(0.5, 0.45, 0.14, '#e76f51', 0.8, 0.95, -0.18));
  scene.add(couch);
  // picture frames
  const pic = (x, y, w, h, c1, c2) => {
    const p = new THREE.Group(); p.position.set(x, y, -3.12);
    p.add(box(w + 0.16, h + 0.16, 0.06, '#5b3a22')); p.add(box(w, h, 0.07, c1));
    p.add(box(w * 0.5, h * 0.35, 0.08, c2, -w * 0.1, -h * 0.15, 0)); scene.add(p);
  };
  pic(3.4, 2.6, 1.1, 0.8, '#7fc8a9', '#3c6e57');
  pic(5.6, 3.0, 0.7, 0.9, '#f4d58d', '#e07a5f');
  pic(-2.4, 3.1, 0.9, 1.1, '#9db4ff', '#2d3a8c');
  // lamp + plant
  const lamp = new THREE.Group(); lamp.position.set(-3.6, 0, -2.4);
  lamp.add(box(0.5, 0.08, 0.5, '#333')); lamp.add(box(0.08, 2.2, 0.08, '#333', 0, 1.1, 0));
  lamp.add(box(0.7, 0.5, 0.7, '#fff1c9', 0, 2.3, 0, { emissive: '#ffe7a3', emissiveIntensity: 0.8 })); scene.add(lamp);
  const plant = new THREE.Group(); plant.position.set(6.6, 0, -2.4);
  plant.add(box(0.6, 0.6, 0.6, '#c4683b', 0, 0.3, 0));
  for (const [px, py, pz] of [[0, 0.9, 0], [-0.25, 1.2, 0.1], [0.25, 1.35, -0.1], [0, 1.6, 0.05]])
    plant.add(box(0.4, 0.4, 0.4, '#3f9b4b', px, py, pz));
  scene.add(plant);
  // rug
  const rug = box(6, 0.02, 3.2, '#c84b4b', 1.6, 0.01, 0.1); rug.castShadow = false; scene.add(rug);
  const rug2 = box(5.6, 0.025, 2.8, '#e6b35a', 1.6, 0.012, 0.1); rug2.castShadow = false; scene.add(rug2);
}

// ------------------------------------------------------------------ timeline helpers
function lineAt(t) {
  for (let i = 0; i < TL.lines.length; i++) {
    const l = TL.lines[i], next = TL.lines[i + 1];
    if (t < (next ? next.start : Infinity)) return { l, i };
  }
  return { l: TL.lines[TL.lines.length - 1], i: TL.lines.length - 1 };
}
function appearTime(key) {
  const l = TL.lines.find(l => l.tag === key);
  return l ? l.start : -1;
}
const headPos = ch => new THREE.Vector3(ch.c.x, 1.93 * ch.s, ch.c.z);

// ------------------------------------------------------------------ camera
function shotCam(l, t) {
  const lt = t - l.start, ld = Math.max(l.end - l.start, 0.5);
  const sh = l.shot;
  let pos, look, fov = 42;
  const single = (key, dist = 3.1, yoff = -0.36, side = 0.55) => {
    const ch = chars[key];
    const hp = headPos(ch);
    const a = ch.c.face * side;
    const d = dist * ch.s;
    pos = hp.clone().add(new THREE.Vector3(Math.sin(a) * d, 0.02 * ch.s, Math.cos(a) * d));
    look = hp.clone().add(new THREE.Vector3(0, yoff * ch.s, 0));
  };
  if (sh === 'dad_son') {
    look = new THREE.Vector3(-1.05, 1.7, 0.6);
    pos = new THREE.Vector3(-0.2, 2.3, 7.6);
  } else if (sh === 'mike_low') {
    single('mike', 2.9, -0.45);
    pos.y = 0.9; look.y = 1.9 * 1.6 - 0.4; fov = 46;
  } else if (sh === 'dad_stare') {
    single('dad', 3.0, -0.42, 0.6);
    const k = ease(lt / 1.4);
    const hp = headPos(chars.dad);
    const a = chars.dad.c.face * 0.8;
    pos.lerp(hp.clone().add(new THREE.Vector3(Math.sin(a) * 2.7, 0.05, Math.cos(a) * 2.7)), k);
    look.lerp(hp.clone().add(new THREE.Vector3(0, -0.12, 0)), k);
  } else {
    single(sh);
  }
  // slow push-in + handheld drift
  const push = 1 - 0.05 * ease(lt / Math.max(ld, 1));
  pos = look.clone().add(pos.clone().sub(look).multiplyScalar(push));
  const n = t * 0.9;
  pos.x += Math.sin(n * 1.3) * 0.02 + Math.sin(n * 2.9) * 0.008;
  pos.y += Math.sin(n * 1.7 + 1) * 0.015;
  // punch-zoom on boom lines
  if (l.mouth && l.who === 'mike') fov -= 6 * Math.exp(-lt * 6) - 0;
  if (sh === 'dad_stare') fov -= 3 * Math.exp(-lt * 5);
  return { pos, look, fov };
}

// ------------------------------------------------------------------ animate characters
function animChars(t, f) {
  const { l } = lineAt(t);
  const speaker = chars[l.who];
  for (const key in chars) {
    const ch = chars[key];
    const at = appearTime(key);
    let sc = 1;
    if (at >= 0) sc = t < at - 0.05 ? 0 : backOut((t - at + 0.05) / 0.35);
    ch.g.visible = sc > 0.001;
    ch.g.scale.setScalar(ch.s * Math.max(sc, 0.001));

    const ph = ch.idx * 1.7;
    const talking = l.who === key && t >= l.start && t <= l.end && l.mouth.length;
    let amp = 0;
    if (talking) amp = l.mouth[Math.floor((t - l.start) * FPS)] || 0;
    // breathing
    ch.body.position.y = 0.75 + Math.sin(t * 2.2 + ph) * 0.008;
    ch.body.rotation.z = Math.sin(t * 1.1 + ph) * 0.012;
    // mouth
    ch.mouth.scale.y = 0.6 + amp * 2.6;
    ch.mouth.position.y = -0.15 - amp * 0.045;
    ch.teeth.visible = amp > 0.25;
    // head: nod while talking, look toward speaker
    let targetLook = 0;
    if (speaker && speaker !== ch) {
      const dx = speaker.c.x - ch.c.x, dz = speaker.c.z - ch.c.z;
      targetLook = clamp(Math.atan2(dx, dz) - ch.c.face, -0.7, 0.7) * 0.6;
    }
    ch.look += (targetLook - ch.look) * 0.12;
    ch.neck.rotation.y = ch.look;
    ch.neck.rotation.x = talking ? amp * 0.09 + Math.sin(t * 7) * 0.02 * amp : Math.sin(t * 0.8 + ph) * 0.015;
    ch.neck.rotation.z = talking ? Math.sin(t * 3.1 + ph) * 0.04 : 0;
    // arms: idle sway, gesture when talking
    const g = talking ? 1 : 0;
    ch.arms[0].rotation.x = Math.sin(t * 1.3 + ph) * 0.04 - g * (0.5 + 0.25 * Math.sin(t * 4.5));
    ch.arms[0].rotation.z = -0.06 - g * 0.15;
    ch.arms[1].rotation.x = Math.sin(t * 1.3 + ph + 1) * 0.04;
    ch.arms[1].rotation.z = 0.06;
    // wave when introduced
    if (at >= 0 && t >= at && t < at + 1.3) {
      const w = Math.sin(Math.PI * clamp((t - at) / 1.3, 0, 1));
      ch.arms[1].rotation.z = 0.06 + w * 2.6;
      ch.arms[1].rotation.x = 0;
    }
    // blink
    const bp = (f + ch.idx * 37) % 97;
    const blink = bp < 3 ? 0.12 : 1;
    // expressions
    let eyeS = 1, browY = 0.19, browR = 0;
    if (key === 'dad') {
      if (l.shot === 'dad_stare') { eyeS = 1.35; browY = 0.17; }
      else if (l.who === 'dad' && l.text.startsWith('Tyler')) { browY = 0.23; }
      else if (l.who === 'tyler') { browY = 0.2; browR = 0.15; }
    }
    if (key === 'mike' && talking) { ch.neck.rotation.x = -0.25 * Math.sin(Math.PI * clamp((t - l.start) / 0.7, 0, 1)); }
    for (let i = 0; i < 2; i++) {
      ch.eyes[i].scale.set(eyeS, eyeS * (l.shot === 'dad_stare' && key === 'dad' ? 1 : blink), 1);
      ch.brows[i].position.y = browY;
      ch.brows[i].rotation.z = browR * (i ? 1 : -1);
    }
    if (ch.extras.prop) ch.extras.prop.rotation.y = t * 14;
  }
}

// ------------------------------------------------------------------ 2D overlay
function strokeText(txt, x, y, size, fill, stroke = 14) {
  ctx.font = `${size}px Anton`;
  ctx.lineJoin = 'round'; ctx.lineWidth = stroke; ctx.strokeStyle = '#000';
  ctx.strokeText(txt, x, y); ctx.fillStyle = fill; ctx.fillText(txt, x, y);
}

function wrapWords(words, size, maxW) {
  ctx.font = `${size}px Anton`;
  const rows = [[]]; let w = 0;
  const sp = ctx.measureText(' ').width;
  for (const wd of words) {
    const ww = ctx.measureText(wd.t).width;
    if (w + ww > maxW && rows[rows.length - 1].length) { rows.push([]); w = 0; }
    rows[rows.length - 1].push({ ...wd, w: ww }); w += ww + sp;
  }
  return { rows, sp };
}

const CAP_Y = 1560;
function drawOverlay(t) {
  ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
  // title
  ctx.textAlign = 'center';
  ctx.textAlign = 'left';

  const { l, i } = lineAt(t);
  // speaker name tags (pop) for introductions
  const tagLine = l.tag ? l : (TL.lines[i - 1] && TL.lines[i - 1].tag === l.who ? TL.lines[i - 1] : null);
  const nRows = l.text ? wrapWords(l.text.split(/\s+/).map(x => ({ t: x.toUpperCase() })), 52, 860).rows.length : 1;
  const tagY = CAP_Y - (nRows - 1) * 58 - 85;
  if (tagLine) {
    const c = TL.episode.cast[tagLine.tag];
    const k = backOut((t - tagLine.start) / 0.3);
    ctx.save(); ctx.translate(W / 2, tagY); ctx.scale(k, k); ctx.rotate(-0.04);
    ctx.font = '50px Anton';
    const tw = ctx.measureText(c.name).width + 44;
    ctx.fillStyle = '#000'; roundRect(-tw / 2 + 5, -36 + 6, tw, 72, 16); ctx.fill();
    ctx.fillStyle = c.shirt; roundRect(-tw / 2, -36, tw, 72, 16); ctx.fill();
    ctx.lineWidth = 5; ctx.strokeStyle = '#000'; ctx.stroke();
    ctx.textAlign = 'center'; strokeText(c.name, 0, 3, 50, '#fff', 7);
    ctx.restore();
  }
  // captions
  if (t >= l.start - 0.05 && t <= l.end + 0.25 && l.text) {
    let words;
    const shownTokens = l.text.split(/\s+/);
    if (l.words.length) {
      // map displayed tokens to spoken word timings by index (counts usually match)
      words = shownTokens.map((tok, k) => {
        const sw = l.words[Math.min(k, l.words.length - 1)];
        return { t: tok.toUpperCase(), s: sw.start, e: sw.end };
      });
    } else words = shownTokens.map(tok => ({ t: tok.toUpperCase(), s: l.start, e: l.end }));
    const size = 52;
    const { rows, sp } = wrapWords(words, size, 860);
    const lh = size * 1.12;
    let y = CAP_Y - (rows.length - 1) * lh;
    const pop = backOut((t - l.start) / 0.18);
    for (const r of rows) {
      const rw = r.reduce((a, b) => a + b.w, 0) + sp * (r.length - 1);
      let x = W / 2 - rw / 2;
      for (const wd of r) {
        const active = t >= wd.s - 0.02 && t < wd.e + 0.12;
        const said = t >= wd.s - 0.02;
        ctx.save();
        ctx.translate(x + wd.w / 2, y);
        const sc = (active ? 1.05 : 1) * (0.85 + 0.15 * pop);
        ctx.scale(sc, sc);
        ctx.textAlign = 'center';
        strokeText(wd.t, 0, 0, size, active ? '#ffe14d' : said ? '#ffffff' : 'rgba(255,255,255,0.85)', 9);
        ctx.restore();
        x += wd.w + sp;
      }
      y += lh;
    }
  }
  // stare vignette
  if (l.shot === 'dad_stare') {
    const k = ease((t - l.start) / 1.2);
    const g = ctx.createRadialGradient(W / 2, H * 0.45, W * 0.3, W / 2, H * 0.45, H * 0.75);
    g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(0,0,0,${0.7 * k})`);
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  }
}
function roundRect(x, y, w, h, r) {
  ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath();
}

// ------------------------------------------------------------------ API
window.setup = async (timeline) => {
  TL = timeline; FPS = TL.fps;
  const font = new FontFace('Anton', 'url(/assets/Anton-Regular.ttf)'); await font.load(); document.fonts.add(font);
  renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(W, H);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  scene = new THREE.Scene(); scene.background = new THREE.Color('#e9dcc4');
  camera = new THREE.PerspectiveCamera(42, W / H, 0.1, 100);
  scene.add(new THREE.HemisphereLight('#fff6e8', '#8a6a4a', 1.4));
  const key = new THREE.DirectionalLight('#fff2dc', 2.4); key.position.set(-4, 9, 7); key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -9, right: 9, top: 9, bottom: -9, near: 1, far: 30 });
  key.shadow.bias = -0.0005; key.shadow.radius = 4; scene.add(key);
  const rim = new THREE.DirectionalLight('#cfe6ff', 0.8); rim.position.set(5, 5, -6); scene.add(rim);
  const fill = new THREE.PointLight('#ffd9a0', 6, 12); fill.position.set(-3.6, 2.4, -1.9); scene.add(fill);
  buildRoom();
  let idx = 0;
  for (const [k, c] of Object.entries(TL.episode.cast)) chars[k] = makeChar(k, c, idx++);
  overlay = document.createElement('canvas'); overlay.width = W; overlay.height = H;
  ctx = overlay.getContext('2d');
  return Math.ceil(TL.total * FPS);
};

window.frame = (f) => {
  const t = f / FPS;
  animChars(t, f);
  const { l } = lineAt(t);
  const cam = shotCam(l, t);
  camera.fov = cam.fov; camera.updateProjectionMatrix();
  camera.position.copy(cam.pos); camera.lookAt(cam.look);
  if (window.DBG) console.log(f, l.shot, cam.pos.toArray().map(v=>v.toFixed(2)).join(","), cam.look.toArray().map(v=>v.toFixed(2)).join(","), cam.fov.toFixed(1));
  renderer.render(scene, camera);
  ctx.clearRect(0, 0, W, H);
  ctx.drawImage(renderer.domElement, 0, 0);
  drawOverlay(t);
  return overlay.toDataURL('image/jpeg', 0.92).slice(23);
};
