// Shared set pieces for the Pixar-3D episodes 3-10: rooms, furniture, a phone with a live screen, a dog,
// a street, a bus interior, a classroom. Everything is procedural, built from lib.js primitives.
import {THREE, mat, add, rbox, sph, cyl, cap, group, v3, canvasTex, redraw, E} from './lib.js';

export const WOOD = () => mat(0x7a4a2c, {rough: 0.45, coat: 0.5});
export const DARKWOOD = () => mat(0x4a2c1c, {rough: 0.4, coat: 0.6});
export const METAL = () => mat(0x8a8a90, {metal: 0.85, rough: 0.3});

// ------------------------------------------------------------------ room shell
// back wall at z=z0 (facing +z), left wall at x=x0 (facing +x), floor from z0 forward. Returns handles.
export function room(scene, o = {}) {
  o = Object.assign({x0: -2.5, x1: 2.5, z0: -0.6, z1: 4, h: 3.2, wall: 0xe6d6bc, floor: 0x8a5a3a, planks: true, side: true, wainscot: null}, o);
  const R = {};
  const fl = o.planks ? canvasTex(512, 512, g => {
    for (let i = 0; i < 8; i++) { const c = 0.82 + ((i * 37) % 7) / 40; g.fillStyle = `rgb(${138 * c | 0},${90 * c | 0},${58 * c | 0})`;
      g.fillRect(0, i * 64, 512, 62); g.fillStyle = 'rgba(0,0,0,0.25)'; g.fillRect(0, i * 64 + 62, 512, 2);
      g.fillRect(((i * 173) % 400) + 50, i * 64, 2, 62); } }) : null;
  if (fl) { fl.wrapS = fl.wrapT = THREE.RepeatWrapping; fl.repeat.set(3, 3); }
  const W = o.x1 - o.x0, D = o.z1 - o.z0;
  R.floor = add(scene, rbox(W + 2, 0.2, D + 2, 0.01), mat(fl ? 0xffffff : o.floor, {map: fl, rough: 0.5, coat: 0.3}), (o.x0 + o.x1) / 2, -0.1, (o.z0 + o.z1) / 2);
  R.wallM = mat(o.wall, {rough: 0.92});
  R.back = add(scene, rbox(W + 2, o.h, 0.2, 0.01), R.wallM, (o.x0 + o.x1) / 2, o.h / 2, o.z0 - 0.1);
  if (o.side) R.left = add(scene, rbox(0.2, o.h, D + 2, 0.01), R.wallM, o.x0 - 0.1, o.h / 2, (o.z0 + o.z1) / 2);
  add(scene, rbox(W + 2, 0.1, 0.03, 0.005), mat(0xf2ebe0), (o.x0 + o.x1) / 2, 0.05, o.z0 + 0.01);
  if (o.wainscot) add(scene, rbox(W + 2, 0.9, 0.03, 0.005), mat(o.wainscot, {rough: 0.7}), (o.x0 + o.x1) / 2, 0.45, o.z0 + 0.012);
  return R;
}

// a window cut into the back wall: frame + sky plane behind (day/night/dawn colors via setSky)
export function windowOn(scene, x, y, w, h, z, o = {}) {
  const g = group(scene, x, y, z);
  const sky = canvasTex(64, 256, () => {});
  const skyM = new THREE.MeshBasicMaterial({map: sky});
  const out = add(g, new THREE.PlaneGeometry(w * 3, h * 3), skyM, 0, 0, -1.2, false);
  // the wall around the opening is the room's back wall: we paint the opening by a slightly lighter inset
  const FR = mat(o.frame ?? 0xf4efe6, {rough: 0.5, coat: 0.3});
  for (const [px, py, ww, hh] of [[0, h / 2, w + 0.1, 0.07], [0, -h / 2, w + 0.12, 0.08], [-w / 2, 0, 0.07, h], [w / 2, 0, 0.07, h], [0, 0, 0.04, h], [0, 0, w, 0.04]])
    add(g, rbox(ww, hh, 0.08, 0.01), FR, px, py, 0.04);
  add(g, rbox(w + 0.2, 0.04, 0.16, 0.01), FR, 0, -h / 2 - 0.03, 0.08);
  // glass pane hole: a dark plane replaced by sky: we draw sky on a plane exactly in the opening
  const pane = add(g, new THREE.PlaneGeometry(w, h), skyM, 0, 0, 0.006, false);
  const glass = add(g, new THREE.PlaneGeometry(w, h), new THREE.MeshPhysicalMaterial({color: 0xffffff, transparent: true, opacity: 0.08, roughness: 0.05}), 0, 0, 0.012, false);
  g.userData.setSky = (top, bot, stars = 0, extra) => redraw(sky, (c, W, H) => {
    const gr = c.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, top); gr.addColorStop(1, bot); c.fillStyle = gr; c.fillRect(0, 0, W, H);
    c.fillStyle = 'rgba(255,255,240,0.9)'; for (let i = 0; i < stars; i++) c.fillRect((i * 37) % W, (i * 71) % (H * 0.6), 1, 1);
    if (extra) extra(c, W, H); });
  g.userData.setSky('#9cc4ea', '#e8f1f8');
  return g;
}

// ------------------------------------------------------------------ furniture
export function table(scene, x, z, o = {}) {
  o = Object.assign({w: 1.1, d: 0.7, h: 0.74, round: false, m: WOOD()}, o);
  const g = group(scene, x, 0, z);
  if (o.round) { add(g, cyl(o.w / 2, o.w / 2, 0.04, 48), o.m, 0, o.h, 0); add(g, cyl(0.04, 0.05, o.h, 12), DARKWOOD(), 0, o.h / 2, 0); add(g, cyl(0.25, 0.28, 0.03, 32), DARKWOOD(), 0, 0.015, 0); }
  else { add(g, rbox(o.w, 0.05, o.d, 0.015), o.m, 0, o.h, 0);
    for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) add(g, rbox(0.05, o.h, 0.05, 0.01), o.m, a * (o.w / 2 - 0.06), o.h / 2, b * (o.d / 2 - 0.06)); }
  g.userData.top = o.h + 0.025;
  return g;
}
export function chair(scene, x, z, rot = 0, m = WOOD()) {
  const g = group(scene, x, 0, z); g.rotation.y = rot;
  add(g, rbox(0.42, 0.05, 0.42, 0.02), m, 0, 0.46, 0);
  add(g, rbox(0.42, 0.5, 0.04, 0.02), m, 0, 0.75, -0.2);
  for (const [a, b] of [[-0.18, -0.18], [0.18, -0.18], [-0.18, 0.18], [0.18, 0.18]]) add(g, cyl(0.018, 0.018, 0.46, 10), m, a, 0.23, b);
  return g;
}
export function armchair(scene, x, z, rot = 0, color = 0x7a8f6a) {
  const g = group(scene, x, 0, z); g.rotation.y = rot;
  const F = mat(color, {rough: 0.85, sheen: 0.6});
  add(g, rbox(0.8, 0.42, 0.75, 0.08), F, 0, 0.32, 0);
  add(g, rbox(0.8, 0.65, 0.2, 0.08), F, 0, 0.75, -0.3);
  for (const s of [-1, 1]) add(g, rbox(0.16, 0.3, 0.75, 0.07), F, s * 0.38, 0.6, 0);
  for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) add(g, cyl(0.025, 0.02, 0.12, 8), DARKWOOD(), a * 0.33, 0.06, b * 0.3);
  return g;
}
export function bed(scene, x, z, rot = 0, o = {}) {
  o = Object.assign({w: 1.5, l: 2.0, blanket: 0x5f7fa8}, o);
  const g = group(scene, x, 0, z); g.rotation.y = rot;
  add(g, rbox(o.w + 0.08, 0.3, o.l + 0.08, 0.03), DARKWOOD(), 0, 0.2, 0);
  add(g, rbox(o.w + 0.1, 1.0, 0.08, 0.03), DARKWOOD(), 0, 0.55, -o.l / 2 - 0.02);
  add(g, rbox(o.w, 0.22, o.l, 0.08), mat(0xf4f0e8, {rough: 0.9}), 0, 0.45, 0);
  g.userData.blanket = add(g, rbox(o.w + 0.04, 0.1, o.l * 0.68, 0.05), mat(o.blanket, {rough: 0.9, sheen: 0.6}), 0, 0.56, o.l * 0.16);
  for (const s of [-1, 1]) add(g, rbox(o.w * 0.42, 0.13, 0.38, 0.06), mat(0xffffff, {rough: 0.9}), s * o.w * 0.24, 0.62, -o.l / 2 + 0.28);
  return g;
}
export function nightstand(scene, x, z, withLamp = true) {
  const g = group(scene, x, 0, z);
  add(g, rbox(0.45, 0.5, 0.4, 0.02), WOOD(), 0, 0.25, 0);
  add(g, rbox(0.38, 0.02, 0.02, 0.005), mat(0xd9b46a, {metal: 0.8, rough: 0.3}), 0, 0.38, 0.205);
  if (withLamp) { g.userData.lamp = lamp(g, 0, 0.5, 0, 0.45); }
  return g;
}
export function lamp(parent, x, y, z, h = 1.5, shade = 0xf3e6cc) {
  const g = group(parent, x, y, z);
  add(g, cyl(0.1, 0.12, 0.03, 24), mat(0x3a2a20), 0, 0.015, 0);
  add(g, cyl(0.012, 0.012, h - 0.2, 10), mat(0xc9a25a, {metal: 0.8, rough: 0.3}), 0, (h - 0.2) / 2, 0);
  const sh = add(g, cyl(0.1, 0.17, 0.22, 32, true), mat(shade, {rough: 0.8, side: THREE.DoubleSide, emissive: 0xffd9a0, ei: 0.0}), 0, h - 0.12, 0);
  const L = new THREE.PointLight(0xffc27a, 0, 4, 1.6); L.position.set(0, h - 0.15, 0); g.add(L);
  g.userData.set = (k) => { L.intensity = 2.2 * k; sh.material.emissiveIntensity = 0.9 * k; };
  g.userData.light = L;
  return g;
}
export function shelf(scene, x, y, z, w = 1.0, rot = 0) {
  const g = group(scene, x, y, z); g.rotation.y = rot;
  add(g, rbox(w, 0.03, 0.22, 0.01), WOOD(), 0, 0, 0);
  const cols = [0x8a3a2a, 0x2f5a7a, 0xc8a04a, 0x4a6a4a, 0x6a4a7a];
  let cx = -w / 2 + 0.06;
  for (let i = 0; cx < w / 2 - 0.08; i++) { const bw = 0.035 + (i % 3) * 0.012, bh = 0.18 + ((i * 7) % 5) * 0.02;
    add(g, rbox(bw, bh, 0.16, 0.004), mat(cols[i % 5], {rough: 0.7}), cx, bh / 2 + 0.015, 0); cx += bw + 0.004; }
  return g;
}
export function frameOnWall(scene, x, y, z, w, h, tex, rot = 0) {
  const g = group(scene, x, y, z); g.rotation.y = rot;
  add(g, rbox(w + 0.06, h + 0.06, 0.03, 0.008), DARKWOOD(), 0, 0, 0);
  add(g, new THREE.PlaneGeometry(w, h), mat(0xffffff, {map: tex, rough: 0.7}), 0, 0, 0.017, false);
  return g;
}
export function door(scene, x, z, rot = 0, color = 0x6a4028) {
  const g = group(scene, x, 0, z); g.rotation.y = rot;
  const FR = mat(0xf2ebe0, {rough: 0.6});
  add(g, rbox(0.08, 2.2, 0.12, 0.01), FR, -0.5, 1.1, 0); add(g, rbox(0.08, 2.2, 0.12, 0.01), FR, 0.5, 1.1, 0); add(g, rbox(1.08, 0.08, 0.12, 0.01), FR, 0, 2.2, 0);
  const hinge = group(g, -0.46, 0, 0);
  const leaf = add(hinge, rbox(0.92, 2.14, 0.05, 0.015), mat(color, {rough: 0.45, coat: 0.5}), 0.46, 1.07, 0);
  for (const [py, ph] of [[1.55, 0.7], [0.6, 0.8]]) add(hinge, rbox(0.7, ph, 0.02, 0.01), mat(new THREE.Color(color).multiplyScalar(0.85).getHex(), {rough: 0.5}), 0.46, py, 0.03);
  add(hinge, sph(0.035, 16, 12), mat(0xd9b46a, {metal: 0.9, rough: 0.25}), 0.82, 1.0, 0.05);
  const outside = add(g, new THREE.PlaneGeometry(0.92, 2.14), mat(0xffffff, {emissive: 0xfff0d8, ei: 0.9}), 0, 1.07, -0.08, false);
  outside.rotation.y = Math.PI; outside.rotation.y = 0;
  g.userData.hinge = hinge; g.userData.open = (k) => hinge.rotation.y = -k * 1.4; g.userData.outside = outside;
  return g;
}

// ------------------------------------------------------------------ small props
export function mug(parent, x, y, z, color = 0xe8e2d6) {
  const g = group(parent, x, y, z);
  add(g, cyl(0.04, 0.036, 0.09, 24, true), mat(color, {coat: 0.8, side: THREE.DoubleSide}), 0, 0.045, 0);
  add(g, cyl(0.036, 0.036, 0.004, 24), mat(color), 0, 0.004, 0);
  add(g, cyl(0.036, 0.036, 0.002, 24), mat(0x4a2a18, {coat: 1}), 0, 0.075, 0);
  add(g, new THREE.TorusGeometry(0.022, 0.006, 8, 16), mat(color, {coat: 0.8}), 0.045, 0.05, 0);
  return g;
}
export function envelope(parent, w = 0.22, h = 0.14, color = 0xf2e8d2, label = '') {
  const g = group(parent);
  const tex = canvasTex(256, 164, c => { c.fillStyle = '#f4ead6'; c.fillRect(0, 0, 256, 164);
    c.strokeStyle = 'rgba(120,90,60,0.35)'; c.lineWidth = 2; c.beginPath(); c.moveTo(0, 0); c.lineTo(128, 80); c.lineTo(256, 0); c.stroke();
    c.fillStyle = '#c0392b'; c.fillRect(206, 12, 34, 40); c.fillStyle = '#f4ead6'; c.fillRect(210, 16, 26, 32);
    c.fillStyle = '#c0392b'; c.beginPath(); c.arc(223, 32, 8, 0, 7); c.fill();
    if (label) { c.fillStyle = '#23407a'; c.font = '34px Caveat'; c.textAlign = 'center'; c.fillText(label, 128, 120); } });
  add(g, rbox(w, h, 0.004, 0.002), mat(color, {map: tex, rough: 0.85}), 0, 0, 0);
  return g;
}

// a phone whose screen is a canvas texture; draw(c, W, H) paints the screen
export function phone(parent) {
  const g = group(parent);
  add(g, rbox(0.078, 0.16, 0.009, 0.01), mat(0x1c1c22, {coat: 1, rough: 0.2}), 0, 0, 0);
  const tex = canvasTex(360, 740, () => {});
  const scr = add(g, new THREE.PlaneGeometry(0.072, 0.15), new THREE.MeshBasicMaterial({map: tex, toneMapped: false}), 0, 0, 0.0047, false);
  const glow = new THREE.PointLight(0xa8c8ff, 0, 0.6, 2); glow.position.set(0, 0.04, 0.12); g.add(glow);
  g.userData.paint = (fn) => redraw(tex, fn);
  g.userData.on = (k) => { scr.material.color.setScalar(0.08 + 0.92 * k); glow.intensity = 0.08 * k; };
  g.userData.screen = scr; g.userData.glow = glow;
  return g;
}
// chat screen painter: msgs = [{me: bool, text, a (0..1 appear)}]; header = contact name
export function paintChat(c, W, H, header, msgs, o = {}) {
  c.fillStyle = o.bg ?? '#f3f1ee'; c.fillRect(0, 0, W, H);
  c.fillStyle = '#ffffff'; c.fillRect(0, 0, W, 96); c.fillStyle = 'rgba(0,0,0,0.08)'; c.fillRect(0, 96, W, 2);
  c.fillStyle = '#c9ccd3'; c.beginPath(); c.arc(52, 56, 24, 0, 7); c.fill();
  c.fillStyle = '#222'; c.font = 'bold 28px Inter, sans-serif'; c.textAlign = 'left'; c.fillText(header, 90, 66);
  c.fillStyle = '#888'; c.font = '20px Inter, sans-serif'; c.fillText(o.time ?? '', 260, 40);
  let y = H - 40;
  const lines = [];
  for (const m of msgs.slice().reverse()) {
    if (m.a <= 0) continue;
    c.font = '26px Inter, sans-serif';
    const words = m.text.split(' '); const rows = []; let cur = '';
    for (const w of words) { const tst = cur ? cur + ' ' + w : w; if (c.measureText(tst).width > 230 && cur) { rows.push(cur); cur = w; } else cur = tst; }
    rows.push(cur);
    const bw = Math.max(...rows.map(r => c.measureText(r).width)) + 36, bh = rows.length * 32 + 22;
    y -= bh + 14; if (y < 110) break;
    const x = m.me ? W - bw - 18 : 18;
    c.globalAlpha = Math.min(1, m.a * 1.5);
    c.fillStyle = m.me ? '#2f7cf6' : '#ffffff';
    c.beginPath(); c.roundRect(x, y + (1 - Math.min(1, m.a)) * 20, bw, bh, 20); c.fill();
    c.fillStyle = m.me ? '#ffffff' : '#1d1d1f';
    rows.forEach((r, i) => c.fillText(r, x + 18, y + (1 - Math.min(1, m.a)) * 20 + 38 + i * 32));
    c.globalAlpha = 1;
  }
}
export function paintLock(c, W, H, time, note) {
  const gr = c.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#1b2440'); gr.addColorStop(1, '#3c2e52');
  c.fillStyle = gr; c.fillRect(0, 0, W, H);
  c.fillStyle = '#fff'; c.textAlign = 'center'; c.font = '200 96px Inter, sans-serif'; c.fillText(time, W / 2, 190);
  if (note) { c.fillStyle = 'rgba(255,255,255,0.85)'; c.beginPath(); c.roundRect(20, 260, W - 40, 120, 22); c.fill();
    c.fillStyle = '#111'; c.textAlign = 'left'; c.font = 'bold 24px Inter, sans-serif'; c.fillText(note[0], 44, 304);
    c.font = '26px Inter, sans-serif'; c.fillText(note[1], 44, 346); }
}

// ------------------------------------------------------------------ dog
export function makeDog(scene, o = {}) {
  o = Object.assign({fur: 0xc08a4e, belly: 0xf0dcc0, s: 1}, o);
  const D = {root: group(scene)}; D.root.scale.setScalar(o.s);
  const F = mat(o.fur, {rough: 0.8, sheen: 0.8}), B = mat(o.belly, {rough: 0.8, sheen: 0.8});
  const body = group(D.root, 0, 0.42, 0); D.body = body;
  add(body, cap(0.15, 0.36, 24).rotateX(Math.PI / 2), F, 0, 0, 0);
  add(body, cap(0.11, 0.26, 20).rotateX(Math.PI / 2), B, 0, -0.06, 0.02);
  const head = group(body, 0, 0.2, 0.33); D.head = head;
  add(head, sph(0.14, 40, 28), F).scale.set(1, 0.95, 1.05);
  add(head, cap(0.07, 0.09, 20).rotateX(Math.PI / 2), B, 0, -0.04, 0.14);
  add(head, sph(0.03, 16, 12), mat(0x1a1210, {coat: 1, rough: 0.2}), 0, -0.005, 0.245);
  for (const s of [-1, 1]) {
    const e = group(head, s * 0.06, 0.03, 0.12);
    add(e, sph(0.032, 20, 14), mat(0x2a1a12, {coat: 1, rough: 0.1})).scale.set(1, 1.1, 0.7);
    add(e, sph(0.009, 10, 8), mat(0xffffff, {emissive: 0xffffff, ei: 2}), 0.01, 0.012, 0.022);
    const ear = add(head, cap(0.045, 0.09, 12), mat(new THREE.Color(o.fur).multiplyScalar(0.75).getHex(), {rough: 0.8}), s * 0.12, 0.02, -0.01);
    ear.rotation.z = s * 0.35;
  }
  D.tail = group(body, 0, 0.06, -0.3);
  add(D.tail, cap(0.03, 0.2, 10), F, 0, 0.11, 0);
  D.legs = [];
  for (const [x, z] of [[-0.08, 0.2], [0.08, 0.2], [-0.08, -0.2], [0.08, -0.2]]) {
    const lg = group(D.root, x, 0.36, z); D.legs.push(lg);
    add(lg, cap(0.045, 0.24, 12), F, 0, -0.17, 0);
    add(lg, sph(0.05, 14, 10), B, 0, -0.33, 0.02).scale.set(1, 0.6, 1.3);
  }
  D.walk = (ph, amp = 0.5) => D.legs.forEach((lg, i) => lg.rotation.x = Math.sin(ph + (i === 0 || i === 3 ? 0 : Math.PI)) * amp);
  D.sit = (k) => { body.rotation.x = -0.6 * k; body.position.y = 0.42 - 0.08 * k; body.position.z = -0.08 * k;
    D.legs[2].rotation.x = -1.2 * k; D.legs[3].rotation.x = -1.2 * k; D.legs[2].position.y = D.legs[3].position.y = 0.36 - 0.12 * k;
    head.rotation.x = 0.55 * k; };
  D.wag = (t, a = 1) => D.tail.rotation.z = Math.sin(t * 14) * 0.5 * a;
  D.look = (target) => { const hp = head.getWorldPosition(v3()); const d = target.clone().sub(hp);
    const inv = new THREE.Quaternion(); D.root.getWorldQuaternion(inv); inv.invert(); d.applyQuaternion(inv);
    head.rotation.y = Math.max(-0.8, Math.min(0.8, Math.atan2(d.x, d.z))); };
  D.setVisible = (v) => D.root.visible = v;
  return D;
}

// ------------------------------------------------------------------ street (houses along x at z=zHouse, facing +z)
export function street(scene, o = {}) {
  o = Object.assign({zHouse: -1.5, x0: -8, x1: 8}, o);
  const S = {};
  add(scene, rbox(o.x1 - o.x0 + 10, 0.2, 30, 0.01), mat(0x5a5a5e, {rough: 0.9}), 0, -0.12, 6);     // road
  const swTex = canvasTex(256, 256, c => { c.fillStyle = '#b8b0a4'; c.fillRect(0, 0, 256, 256); c.fillStyle = 'rgba(0,0,0,0.18)';
    c.fillRect(0, 126, 256, 3); c.fillRect(126, 0, 3, 256); });
  swTex.wrapS = swTex.wrapT = THREE.RepeatWrapping; swTex.repeat.set((o.x1 - o.x0 + 10) / 1.2, 3);
  add(scene, rbox(o.x1 - o.x0 + 10, 0.14, 3.6, 0.01), mat(0xffffff, {map: swTex, rough: 0.85}), 0, -0.05, o.zHouse + 1.8);
  add(scene, rbox(o.x1 - o.x0 + 10, 0.16, 0.18, 0.02), mat(0x8a8680), 0, -0.04, o.zHouse + 3.6);
  const cols = [0xd8b48a, 0xa8b8c0, 0xc89878, 0xe0d0a8, 0x9aa88a];
  S.houses = [];
  for (let i = 0, x = o.x0; x < o.x1; i++) {
    const w = 2.4 + (i % 3) * 0.4, h = 4.2 + ((i * 5) % 3) * 0.6;
    const hg = group(scene, x + w / 2, 0, o.zHouse);
    add(hg, new THREE.BoxGeometry(w, h, 2), mat(cols[i % 5], {rough: 0.9}), 0, h / 2, -1);
    add(hg, new THREE.BoxGeometry(w + 0.1, 0.15, 2.1), mat(0x6a4a3a), 0, h, -1);
    const dr = add(hg, rbox(0.9, 2.0, 0.06, 0.02), mat([0x6a3a28, 0x2f4a6a, 0x4a5a3a][i % 3], {rough: 0.5, coat: 0.4}), -w / 4, 1.0, 0.02);
    add(hg, rbox(1.1, 0.1, 0.3, 0.02), mat(0x9a948a), -w / 4, 0.05, 0.15);
    for (const [wx, wy] of [[w / 5, 1.4], [-w / 5, 3.2], [w / 5, 3.2]]) {
      add(hg, rbox(0.7, 0.9, 0.06, 0.02), mat(0xf4efe6), wx, wy, 0.02);
      const wl = add(hg, new THREE.PlaneGeometry(0.58, 0.78), mat(0x2a3440, {emissive: 0xffc878, ei: 0, rough: 0.2}), wx, wy, 0.06, false);
      wl.userData.lit = ((i * 3 + wx * 10 + wy) | 0) % 2 === 0;
      (S.windows = S.windows || []).push(wl);
    }
    S.houses.push({g: hg, door: dr, w, x: x + w / 2});
    x += w + 0.05;
  }
  S.lamps = [];
  for (let x = o.x0 + 1.5; x < o.x1; x += 4.5) {
    const lg = group(scene, x, 0, o.zHouse + 3.3);
    add(lg, cyl(0.04, 0.06, 3.2, 12), mat(0x2a2a2e, {metal: 0.6, rough: 0.4}), 0, 1.6, 0);
    add(lg, cyl(0.12, 0.2, 0.25, 16), mat(0x2a2a2e), 0, 3.25, 0);
    const bulb = add(lg, sph(0.09, 16, 12), mat(0xfff0c8, {emissive: 0xffd890, ei: 0}), 0, 3.1, 0);
    const L = new THREE.PointLight(0xffc880, 0, 7, 1.4); L.position.set(0, 3.0, 0); lg.add(L);
    S.lamps.push({bulb, L});
  }
  S.night = (k) => { S.lamps.forEach(l => { l.L.intensity = 4 * k; l.bulb.material.emissiveIntensity = 2.5 * k; });
    S.windows.forEach(w => w.material.emissiveIntensity = w.userData.lit ? 1.2 * k : 0); };
  return S;
}

// ------------------------------------------------------------------ bus interior (aisle along z, seats on both sides)
export function busInterior(scene) {
  const B = {};
  const G = mat(0xd9d4c8, {rough: 0.6});
  add(scene, rbox(2.6, 0.1, 12, 0.01), mat(0x4a4a50, {rough: 0.8}), 0, -0.05, 0);
  add(scene, rbox(2.6, 0.1, 12, 0.01), G, 0, 2.35, 0);
  const cityTex = canvasTex(1024, 256, c => {
    const gr = c.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, '#f2b884'); gr.addColorStop(1, '#f6dcb4'); c.fillStyle = gr; c.fillRect(0, 0, 1024, 256);
    for (let i = 0; i < 40; i++) { const x = i * 26 + (i * 13) % 17, h = 60 + (i * 53) % 150; c.fillStyle = ['#7a6a7a', '#8a7a6a', '#6a6a80', '#9a8070'][i % 4];
      c.fillRect(x, 256 - h, 24, h); c.fillStyle = 'rgba(255,230,160,0.7)'; for (let r = 256 - h + 10; r < 246; r += 18) c.fillRect(x + 5, r, 5, 7), c.fillRect(x + 14, r, 5, 7); }
    c.fillStyle = '#3a3a40'; c.fillRect(0, 236, 1024, 20); });
  cityTex.wrapS = THREE.RepeatWrapping; cityTex.repeat.set(1.5, 1);
  B.city = cityTex;
  const outM = new THREE.MeshBasicMaterial({map: cityTex});
  for (const s of [-1, 1]) {
    add(scene, rbox(0.1, 0.9, 12, 0.01), G, s * 1.3, 0.45, 0);
    add(scene, rbox(0.1, 0.4, 12, 0.01), G, s * 1.3, 2.15, 0);
    const o = add(scene, new THREE.PlaneGeometry(12, 1.1), outM, s * 1.6, 1.45, 0, false); o.rotation.y = -s * Math.PI / 2;
    for (let z = -5.5; z <= 5.5; z += 1.1) add(scene, rbox(0.08, 1.0, 0.08, 0.01), mat(0x9a9aa0, {metal: 0.6, rough: 0.3}), s * 1.28, 1.45, z);
  }
  B.seats = [];
  const SEAT = mat(0x2f5a8a, {rough: 0.75, sheen: 0.5});
  for (let z = -4.5; z <= 4.5; z += 0.9) for (const s of [-1, 1]) for (const k of [0, 1]) {
    const x = s * (0.55 + k * 0.45), g = group(scene, x, 0, z);
    add(g, rbox(0.42, 0.1, 0.42, 0.03), SEAT, 0, 0.45, 0); add(g, rbox(0.42, 0.55, 0.08, 0.03), SEAT, 0, 0.78, -0.2);
    add(g, cyl(0.02, 0.02, 0.42, 8), METAL(), 0, 0.22, 0);
    B.seats.push(g);
  }
  for (let z = -4.5; z <= 4.5; z += 1.8) for (const s of [-1, 1]) add(scene, cyl(0.02, 0.02, 2.3, 10), mat(0xe8c040, {metal: 0.6, rough: 0.3}), s * 0.3, 1.15, z + 0.45);
  for (const s of [-1, 1]) add(scene, cyl(0.018, 0.018, 12, 10).rotateX(Math.PI / 2), METAL(), s * 0.3, 2.0, 0);
  const lights = [];
  for (let z = -4.5; z <= 4.5; z += 1.5) { add(scene, rbox(0.6, 0.03, 0.2, 0.01), mat(0xffffff, {emissive: 0xfff4e0, ei: 1.2}), 0, 2.29, z); }
  B.update = (t) => { cityTex.offset.x = t * 0.08; };
  return B;
}

// ------------------------------------------------------------------ classroom: chalkboard on the back wall + desks
export function classroom(scene, z0) {
  const C = {};
  const bt = canvasTex(1024, 400, c => { c.fillStyle = '#2f4a3a'; c.fillRect(0, 0, 1024, 400);
    c.strokeStyle = 'rgba(255,255,255,0.12)'; for (let i = 0; i < 30; i++) { c.beginPath(); c.moveTo(Math.random() * 1024, Math.random() * 400); c.lineTo(Math.random() * 1024, Math.random() * 400); c.stroke(); }
    c.fillStyle = 'rgba(245,245,235,0.92)'; c.font = '64px Caveat'; c.fillText('Monday', 60, 90); c.font = '54px Caveat';
    c.fillText('2 + 3 = 5', 80, 190); c.fillText('apple  ·  bread  ·  milk', 380, 190); c.fillText('A  B  C', 80, 290); });
  add(scene, rbox(2.6, 1.1, 0.05, 0.01), mat(0x6a4a30), 0, 1.6, z0 + 0.03);
  add(scene, new THREE.PlaneGeometry(2.45, 0.98), mat(0xffffff, {map: bt, rough: 0.95}), 0, 1.6, z0 + 0.06, false);
  add(scene, rbox(2.5, 0.04, 0.1, 0.01), mat(0x6a4a30), 0, 1.03, z0 + 0.1);
  C.desks = [];
  for (const [x, z] of [[-1.1, 1.0], [0, 1.0], [1.1, 1.0], [-1.1, 2.1], [0, 2.1], [1.1, 2.1]]) {
    const d = group(scene, x, 0, z);
    add(d, rbox(0.75, 0.04, 0.5, 0.01), mat(0xc89a6a, {rough: 0.5, coat: 0.3}), 0, 0.68, 0);
    add(d, rbox(0.7, 0.2, 0.45, 0.01), mat(0x8a8a90, {metal: 0.5, rough: 0.4}), 0, 0.56, 0);
    for (const a of [-1, 1]) add(d, cyl(0.02, 0.02, 0.66, 8), METAL(), a * 0.33, 0.33, 0.2);
    for (const a of [-1, 1]) add(d, cyl(0.02, 0.02, 0.66, 8), METAL(), a * 0.33, 0.33, -0.2);
    const ch = group(d, 0, 0, 0.42); ch.rotation.y = Math.PI;
    add(ch, rbox(0.38, 0.04, 0.36, 0.01), mat(0xc89a6a), 0, 0.42, 0); add(ch, rbox(0.38, 0.32, 0.03, 0.01), mat(0xc89a6a), 0, 0.62, 0.17);
    for (const [a, b] of [[-0.16, -0.15], [0.16, -0.15], [-0.16, 0.15], [0.16, 0.15]]) add(ch, cyl(0.014, 0.014, 0.42, 8), METAL(), a, 0.21, b);
    C.desks.push(d);
  }
  return C;
}
export function lunchbox(parent, color = 0x3a78c8) {
  const g = group(parent);
  const M = mat(color, {metal: 0.5, rough: 0.35, coat: 0.6});
  add(g, rbox(0.26, 0.16, 0.12, 0.02), M, 0, 0.08, 0);
  const lid = group(g, 0, 0.16, -0.06);
  add(lid, rbox(0.26, 0.04, 0.12, 0.02), M, 0, 0.0, 0.06);
  add(g, new THREE.TorusGeometry(0.045, 0.008, 8, 20, Math.PI), mat(0x2a2a2e, {metal: 0.6}), 0, 0.18, 0);
  const inner = add(g, rbox(0.235, 0.004, 0.1, 0.002), mat(0x1a2a40, {rough: 0.6}), 0, 0.161, 0);
  g.userData.lid = lid; g.userData.inner = inner;
  return g;
}
export function sandwich(parent) {
  const g = group(parent);
  add(g, rbox(0.1, 0.018, 0.1, 0.008), mat(0xe8c890, {rough: 0.8}), 0, 0.009, 0);
  add(g, rbox(0.104, 0.01, 0.104, 0.004), mat(0x6aa84a, {rough: 0.7}), 0, 0.022, 0);
  add(g, rbox(0.1, 0.012, 0.1, 0.004), mat(0xe8a060, {rough: 0.6}), 0, 0.032, 0);
  add(g, rbox(0.1, 0.018, 0.1, 0.008), mat(0xe8c890, {rough: 0.8}), 0, 0.047, 0);
  return g;
}
export function mailbox(scene, x, z, rot = 0) {
  const g = group(scene, x, 0, z); g.rotation.y = rot;
  add(g, cyl(0.035, 0.035, 1.0, 10), DARKWOOD(), 0, 0.5, 0);
  add(g, rbox(0.3, 0.26, 0.45, 0.05), mat(0x2f5a8a, {metal: 0.4, rough: 0.4, coat: 0.5}), 0, 1.12, 0);
  const flag = group(g, 0.16, 1.1, -0.1); add(flag, rbox(0.01, 0.2, 0.04, 0.005), mat(0xc0392b), 0, 0.1, 0);
  g.userData.flag = flag;
  return g;
}
