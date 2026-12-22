// DARK FICTION — Episode 6: VERIFY YOU ARE HUMAN
// A captcha: "Select all squares with HUMANS". His mother's face is in the grid. Every answer is wrong,
// selecting nobody passes. The webcam adds his own face as a tenth square: not human. His mother brings
// tea, opens a hatch at the back of his head ("MY SON — VERSION 7") and presses reset.
// Rewind clues: Leo never blinks; six untouched cups of cold tea on the desk.
import {
  THREE, scene, camera, renderer, V, UP, P, cam, faceCam, kf, smooth, clamp, lerp, noise, rng, yawTo,
  makeRoom, TEX, PROPS, HELD, std, box, rbox, cyl, plane, canvasTex, makeChar, hold, stand, sit, walk, HEAD,
  walkPath, blink, setExpr, speakAll, hp, fwd, lookAt, reach, dust, beam, run,
} from 'engine';

const CUE = { L1: 15.0, L2: 25.2, L3: 30.0, L4: 33.8 };
const HATCH = 36.9, PRESS = 38.9, REVEAL = 18.0;
renderer.toneMappingExposure = 1.5;

// ================================================================ the bedroom at night
makeRoom({ w: 6, d: 5, h: 8.5, openings: [{ wall: 'right', a: -2.6, b: 0.0, y0: 0, y1: 6.4 }], floor: TEX.wood(23, 40, [3, 3]), wall: TEX.wallpaper('#1f2a3a', 'rgba(120,150,200,.12)', 6), ceil: 0x0c0f14, skirting: 0x10141a });
scene.add(new THREE.HemisphereLight(0x5a6a8a, 0x0c0c10, 0.5));
const glow = new THREE.PointLight(0xa8c8ff, 30, 12, 1.4); glow.position.set(0, 4.6, -3.0); scene.add(glow);
const lamp = PROPS.lamp(-2.0, 3.3, -4.2, { color: 0xffb870, intensity: 5, dist: 9 });
const hall = new THREE.PointLight(0xffd8a0, 0, 12, 1.4); hall.position.set(7.2, 4.5, -1.3); scene.add(hall);
const roomDust = dust(V(0, 4, -1), V(11, 7, 9), { color: 0xb8ccff, n: 400 });
// posters
PROPS.frame(1.6, 2.2, -3.6, 5.4, -4.83, 0, (c, w, h) => { const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#e0621a'); g.addColorStop(1, '#3a1060'); c.fillStyle = g; c.fillRect(0, 0, w, h); c.fillStyle = '#fff'; c.beginPath(); c.arc(w / 2, h * 0.4, w * 0.22, 0, 7); c.fill(); });
PROPS.frame(1.4, 1.9, 3.6, 5.6, -4.83, 0, (c, w, h) => { c.fillStyle = '#0f9199'; c.fillRect(0, 0, w, h); c.fillStyle = '#d9a514'; for (let i = 0; i < 6; i++) c.fillRect(20, 30 + i * 40, w - 40 - i * 10, 14); });
// a bed in the corner
PROPS.bed(-4.2, 1.8, Math.PI / 2, '#7434c2');

// ---------------------------------------------------------------- desk, monitor, webcam, mouse, cups
const desk = PROPS.table(0, -3.85, { w: 5.0, d: 1.9, h: 2.6, mat: std(0x2a2a30, 0.45) });
const DESK_Y = 2.68;
const SCR = V(0, 4.55, -4.25);
box(3.35, 2.25, 0.16, std(0x0d0d10, 0.35, 0.4), SCR.x, SCR.y, SCR.z - 0.1);
box(0.25, 1.2, 0.2, std(0x0d0d10, 0.35), 0, 3.25, -4.4); box(1.2, 0.08, 0.7, std(0x0d0d10, 0.35), 0, DESK_Y + 0.04, -4.3);
const scr = PROPS.screen(3.15, 2.05, SCR.x, SCR.y, SCR.z, 0, scene, 1024);
const cam0 = new THREE.Group(); cam0.position.set(0, 5.82, -4.25); scene.add(cam0);
rbox(0.5, 0.22, 0.22, 0.05, std(0x111111, 0.3, 0.5), 0, 0, 0, cam0);
const lens = new THREE.Mesh(new THREE.CircleGeometry(0.07, 20), std(0x222a3a, 0.05, 0.8)); lens.position.z = 0.115; cam0.add(lens);
const led = new THREE.Mesh(new THREE.SphereGeometry(0.025, 8, 6), new THREE.MeshBasicMaterial({ color: 0x113311, toneMapped: false })); led.position.set(0.16, 0, 0.115); cam0.add(led);
const mouse = new THREE.Group(); mouse.position.set(-1.15, DESK_Y + 0.06, -3.15); scene.add(mouse); rbox(0.26, 0.12, 0.4, 0.05, std(0x202024, 0.3), 0, 0, 0, mouse);
box(2.0, 0.06, 0.6, std(0x18181c, 0.4), -0.1, DESK_Y + 0.03, -3.3);   // keyboard
const CUPS = [[2.15, -3.25], [1.75, -3.35], [2.2, -3.75], [1.8, -3.8], [2.0, -4.25], [1.55, -4.3]];
for (const [x, z] of CUPS) { const c = HELD.cup(0xf2efe8); c.position.set(x, DESK_Y + 0.21, z); c.scale.setScalar(0.9); scene.add(c); }
const newCup = HELD.cup(0xf2efe8); newCup.scale.setScalar(0.9);
// steam on the new cup only
const steam = dust(V(0, 0.6, 0), V(0.2, 0.8, 0.2), { color: 0xffffff, n: 24, opacity: 0.35, sz: 0.06, seed: 5 });
newCup.add(steam);
// chair
PROPS.chair(0, -1.9, Math.PI, { mat: std(0x1b1b20, 0.5) });
const door = PROPS.door(5.95, -1.3, -Math.PI / 2, { color: '#24303f', w: 2.6, h: 6.4 });

// ---------------------------------------------------------------- the faces for the captcha
const IMG = {};
for (const n of ['t1', 't2', 't3', 't4', 'mom', 't5', 't6', 't7', 't8', 'leo']) { const im = new Image(); im.src = `build/faces/${n}.png`; await im.decode(); IMG[n] = im; }
const GRID = ['t1', 't2', 't3', 't4', 'mom', 't5', 't6', 't7', 't8'];
let scrKey = '';
function drawScreen(t) {
  let st, sel = 0;
  if (t < 3.0) st = 'grid';
  else if (t < 6.0) { st = 'grid'; sel = Math.floor((t - 3.0) / 0.3); }
  else if (t < 7.6) st = 'wrong';
  else if (t < 10.6) { st = 'grid'; sel = Math.floor((t - 7.6) / 0.3); }
  else if (t < 12.2) st = 'wrong';
  else if (t < 13.1) st = 'grid';
  else if (t < 17.8) st = 'verified';
  else if (t < 20.2) st = 'self';
  else if (t < 20.6) st = 'selfsel';
  else if (t < PRESS + 0.3) st = 'fail';
  else st = 'reset';
  sel = Math.min(sel, 9);
  const glitch = st === 'reset' ? Math.floor(t * 10) % 4 : (st === 'fail' ? Math.floor(t * 3) % 7 === 0 ? 1 : 0 : 0);
  const key = st + sel + glitch; if (key === scrKey) return; scrKey = key;
  scr.draw((c, w, h) => {
    c.fillStyle = '#e9edf2'; c.fillRect(0, 0, w, h);
    const panel = (x, y, pw, ph) => { c.fillStyle = '#ffffff'; c.fillRect(x, y, pw, ph); c.strokeStyle = '#c8ccd2'; c.lineWidth = 3; c.strokeRect(x, y, pw, ph); };
    const PX = 262, PW = 500;
    panel(PX, 20, PW, h - 40);
    c.fillStyle = '#1a73e8'; c.fillRect(PX + 10, 30, PW - 20, 110);
    c.fillStyle = '#fff'; c.textAlign = 'left'; c.font = '22px DejaVu Sans';
    const tiles = (list, selected, n) => {
      const sz = 140, gx = PX + (PW - 3 * sz - 8) / 2, gy = 150;
      list.forEach((f, i) => {
        const x = gx + (i % 3) * (sz + 4), y = gy + Math.floor(i / 3) * (sz + 4);
        c.fillStyle = '#6b6f78'; c.fillRect(x, y, sz, sz);
        const im = IMG[f]; if (im) c.drawImage(im, x + 6, y + 4, sz - 12, sz - 8);
        if (i < selected) { c.strokeStyle = '#1a73e8'; c.lineWidth = 8; c.strokeRect(x + 4, y + 4, sz - 8, sz - 8); c.fillStyle = '#1a73e8'; c.beginPath(); c.arc(x + 22, y + 22, 16, 0, 7); c.fill(); c.strokeStyle = '#fff'; c.lineWidth = 4; c.beginPath(); c.moveTo(x + 14, y + 22); c.lineTo(x + 20, y + 28); c.lineTo(x + 30, y + 16); c.stroke(); }
      });
    };
    const btn = (label, col = '#1a73e8') => { c.fillStyle = col; c.fillRect(PX + PW - 150, h - 90, 130, 52); c.fillStyle = '#fff'; c.font = 'bold 24px DejaVu Sans'; c.textAlign = 'center'; c.fillText(label, PX + PW - 85, h - 55); c.textAlign = 'left'; };
    if (st === 'grid' || st === 'wrong') {
      c.fillStyle = '#fff'; c.font = '22px DejaVu Sans'; c.fillText('Select all squares with', PX + 26, 70); c.font = 'bold 40px DejaVu Sans'; c.fillText('HUMANS', PX + 26, 118);
      tiles(GRID, st === 'wrong' ? 9 : sel);
      btn('VERIFY');
      if (st === 'wrong') { c.fillStyle = 'rgba(255,255,255,.82)'; c.fillRect(PX + 10, 150, PW - 20, 432); c.fillStyle = '#d93025'; c.font = 'bold 54px DejaVu Sans'; c.textAlign = 'center'; c.fillText('✗ WRONG', PX + PW / 2, 350); c.font = '24px DejaVu Sans'; c.fillText('Please try again.', PX + PW / 2, 400); c.textAlign = 'left'; }
    }
    if (st === 'verified') {
      c.fillStyle = '#fff'; c.font = '22px DejaVu Sans'; c.fillText('Select all squares with', PX + 26, 70); c.font = 'bold 40px DejaVu Sans'; c.fillText('HUMANS', PX + 26, 118);
      c.fillStyle = '#1e8e3e'; c.beginPath(); c.arc(PX + PW / 2, 330, 90, 0, 7); c.fill(); c.strokeStyle = '#fff'; c.lineWidth = 18; c.lineCap = 'round'; c.beginPath(); c.moveTo(PX + PW / 2 - 42, 332); c.lineTo(PX + PW / 2 - 8, 366); c.lineTo(PX + PW / 2 + 48, 296); c.stroke();
      c.fillStyle = '#1e8e3e'; c.font = 'bold 46px DejaVu Sans'; c.textAlign = 'center'; c.fillText('Verified.', PX + PW / 2, 490); c.textAlign = 'left';
    }
    if (st === 'self' || st === 'selfsel' || st === 'fail') {
      c.fillStyle = '#fff'; c.font = '22px DejaVu Sans'; c.fillText('Now', PX + 26, 70); c.font = 'bold 40px DejaVu Sans'; c.fillText('VERIFY YOURSELF', PX + 26, 118);
      const sz = 300, x = PX + (PW - sz) / 2, y = 170;
      c.fillStyle = '#6b6f78'; c.fillRect(x, y, sz, sz); c.drawImage(IMG.leo, x + 10, y + 8, sz - 20, sz - 16);
      c.fillStyle = '#d93025'; c.beginPath(); c.arc(x + sz - 24, y + 22, 9, 0, 7); c.fill(); c.font = 'bold 16px DejaVu Sans'; c.fillText('LIVE', x + sz - 80, y + 28);
      if (st !== 'self') { c.strokeStyle = '#1a73e8'; c.lineWidth = 10; c.strokeRect(x + 5, y + 5, sz - 10, sz - 10); }
      btn('VERIFY');
      if (st === 'fail') {
        c.fillStyle = 'rgba(255,255,255,.85)'; c.fillRect(PX + 10, 150, PW - 20, 432);
        c.fillStyle = '#d93025'; c.textAlign = 'center'; c.font = 'bold 120px DejaVu Sans'; c.fillText('✗', PX + PW / 2, 330);
        c.font = 'bold 34px DejaVu Sans'; c.fillText('NO HUMAN', PX + PW / 2, 400); c.fillText('DETECTED', PX + PW / 2, 444); c.textAlign = 'left';
      }
    }
    if (st === 'reset') {
      c.fillStyle = '#04060a'; c.fillRect(0, 0, w, h);
      c.fillStyle = '#7cffb2'; c.font = 'bold 40px DejaVu Sans Mono'; c.textAlign = 'center';
      c.fillText('RESET COMPLETE', w / 2 + (glitch - 1) * 8, h / 2 - 40); c.fillText('INSTALLING: SON v8', w / 2 - (glitch - 1) * 8, h / 2 + 20);
      c.fillRect(w / 2 - 200, h / 2 + 60, 400 * clamp((t - PRESS) / 1.6), 16); c.textAlign = 'left';
    }
    if (glitch) for (let i = 0; i < 7; i++) { c.fillStyle = `rgba(${st === 'reset' ? '124,255,178' : '217,48,37'},${0.1 + 0.05 * i})`; c.fillRect(0, (i * 83 + glitch * 41) % h, w, 5 + i * 2); }
    c.fillStyle = 'rgba(0,0,0,.05)'; for (let y = 0; y < h; y += 4) c.fillRect(0, y, w, 1);
  });
}

// ================================================================ cast (vivid, distinct colours)
const leo = makeChar('leo', { face: 'leo', top: 'orange', legs: 'denim', hat: { type: 'beanie', color: 'navy' }, shoe: '#e8e6e0', seed: 60 });
const mom = makeChar('mom', { face: 'mom', top: 'violet', legs: 'khaki', glasses: true, glassesColor: 'mustard', necklace: '#f2efe8', pendant: '#14905a', earrings: '#d4af37', shoe: '#2a1a10', seed: 61 });
hold(mom, 'R', newCup); newCup.position.set(0, -0.7, 0.25);

// the hatch at the back of his head: MY SON — VERSION 7, a red reset button
const hatch = new THREE.Group(); hatch.position.set(0, 0.0, -HEAD.d / 2 - 0.005); leo.head.add(hatch);
const recess = plane(0.78, 0.62, new THREE.MeshStandardMaterial({ roughness: 0.6, map: canvasTex(256, 200, (c, w, h) => {
  c.fillStyle = '#0d1014'; c.fillRect(0, 0, w, h); c.fillStyle = '#e8e2d0'; c.fillRect(14, 14, w - 28, 74);
  c.fillStyle = '#111'; c.font = 'bold 26px DejaVu Sans'; c.textAlign = 'center'; c.fillText('MY SON', w / 2, 46); c.font = 'bold 22px DejaVu Sans'; c.fillText('— VERSION 7 —', w / 2, 76);
  c.strokeStyle = '#3a4a5a'; c.lineWidth = 3; for (let i = 0; i < 5; i++) { c.beginPath(); c.moveTo(20, 110 + i * 16); c.lineTo(110, 110 + i * 16); c.stroke(); }
  c.fillStyle = '#7cffb2'; c.fillRect(20, 180, 8, 8); c.fillRect(36, 180, 8, 8);
}, [1, 1]) }), 0, -0.02, 0, Math.PI, hatch);
const button = cyl(0.09, 0.09, 0.06, std(0xd02a1c, 0.35), 0.18, -0.16, -0.03, hatch, 20); button.rotation.x = Math.PI / 2;
const hinge = new THREE.Group(); hinge.position.set(0, 0.32, -0.01); hatch.add(hinge);
const lid = rbox(0.82, 0.66, 0.04, 0.02, std(0x000000, 0.6), 0, -0.33, -0.02, hinge);   // matched to his hair colour below
lid.material = leo.headMesh.material[5] ? leo.headMesh.material[5].clone() : std(0x2a1a10, 0.8);

// ================================================================ blocking
const SEAT = V(0, 0, -1.9), MOM_DOOR = V(7.4, 0, -1.3), MOM_AT = V(2.05, 0, -2.0), MOM_BEHIND = V(0.95, 0, -0.35);
function update(t) {
  for (const c of [leo, mom]) stand(c);
  drawScreen(t);
  // ---- Leo at the desk. He never blinks.
  const l = leo;
  l.root.position.copy(SEAT); l.root.rotation.y = Math.PI; sit(l, 1.3);
  l.armL.rotation.x = -1.15; l.elbowL.rotation.x = -0.35; l.armL.rotation.z = -0.12;
  l.armR.rotation.x = -1.05; l.elbowR.rotation.x = -0.4; l.armR.rotation.z = 0.22;
  // clicks: a little tap of the right hand
  const clicks = [3.0, 3.3, 3.6, 3.9, 4.2, 4.5, 4.8, 5.1, 5.4, 5.95, 7.6, 7.9, 8.2, 8.5, 8.8, 9.1, 9.4, 9.7, 10.0, 10.55, 13.0, 20.0, 20.5];
  let tap = 0; for (const c of clicks) tap = Math.max(tap, Math.max(0, 1 - Math.abs(t - c) / 0.08));
  l.handR.rotation.x = 0.25 * tap;
  // head: on the screen; to her for L3; down when reset
  const turnK = kf(t, [[25, 0], [25.6, 0.25], [29.6, 0.25], [30.1, 0.9], [33.4, 0.9], [34.0, 0.3], [36.0, 0]]); l.torso.rotation.y = -0.45 * turnK;
  if (t > 25.0 && t < 36.8) lookAt(l, hp(mom), kf(t, [[25, 0], [25.6, 0.25], [29.6, 0.25], [30.1, 0.9], [33.4, 0.9], [34.0, 0.3]]));
  if (t > 18.2 && t < 21) l.neck.rotation.x += 0.04 * Math.sin(t * 2);
  if (t > HATCH - 0.4 && t < PRESS) l.neck.rotation.x += 0.35 * smooth(clamp((t - HATCH + 0.4) / 0.6));   // she tips his head forward
  const off = smooth(clamp((t - PRESS - 0.25) / 0.6));
  if (off > 0) { l.neck.rotation.x = lerp(l.neck.rotation.x, 0.75, off); l.torso.rotation.x = 0.18 * off; l.armL.rotation.x = lerp(l.armL.rotation.x, -0.4, off); l.armR.rotation.x = lerp(l.armR.rotation.x, -0.4, off); l.elbowL.rotation.x = l.elbowR.rotation.x = 0; }
  setExpr(l, kf(t, [[0, 0.2], [6.2, 0.45], [10.8, 0.55], [13.3, 0.25], [18.4, 0.7], [21, 0.85], [30, 0.6]]), 0);
  l.lids.forEach(x => x.scale.y = off > 0.5 ? 1 : 0.001);   // no blinking, ever (eyes shut only when switched off)
  speakAll(l, t, CUE);
  // the hatch
  hinge.rotation.x = 1.8 * smooth(clamp((t - HATCH) / 0.6));
  button.position.z = -0.03 + 0.03 * Math.max(0, 1 - Math.abs(t - PRESS) / 0.2);

  // ---- mother: tea, the talk, the hatch, the button
  const m = mom;
  if (t < 22.9) { m.root.position.copy(MOM_DOOR); m.root.rotation.y = -Math.PI / 2; }
  else if (t < 36.0) { walkPath(m, t, 22.9, 25.0, [MOM_DOOR, V(4.4, 0, -1.2), MOM_AT], { speed: 5.0, amt: 0.8 }); if (t >= 25.0) m.root.rotation.y = yawTo(MOM_AT, V(0.2, 0, -2.6)); }
  else { walkPath(m, t, 36.0, 36.8, [MOM_AT, MOM_BEHIND], { speed: 4.0, amt: 0.6 }); if (t >= 36.8) m.root.rotation.y = yawTo(MOM_BEHIND, SEAT); }
  m.root.visible = t > 22.6;
  // the cup goes down beside the other six
  const put = kf(t, [[26.6, 0], [27.3, 1], [27.8, 1], [28.3, 0]]);
  if (t < 27.55) { m.armR.rotation.x = lerp(-0.9, -1.25, put); m.elbowR.rotation.x = lerp(-0.6, -0.1, put); }
  else if (newCup.parent !== scene) { scene.add(newCup); newCup.position.set(1.4, DESK_Y + 0.21, -3.0); newCup.rotation.set(0, 0, 0); }
  else { m.armR.rotation.x = -0.9 * put; }
  // hatch and the button
  const open = kf(t, [[36.6, 0], [37.0, 1], [38.4, 1], [38.6, 0.6], [38.9, 1], [39.4, 0]]);
  if (open > 0) { reach(m, 'R', open, 0.15); m.armR.rotation.y = -0.15 * open; m.armL.rotation.x = -1.2 * open; m.elbowL.rotation.x = -0.4 * open; m.armL.rotation.z = 0.3 * open; }
  if (t > 25.2 && t < 36.4) lookAt(m, hp(l), 0.8);
  if (t > 36.8) lookAt(m, hp(l).add(V(0, -0.2, 0)), 0.7);
  setExpr(m, kf(t, [[0, 0], [33.8, 0], [36, 0.05]]), 0); blink(m, t, 5); speakAll(m, t, CUE);

  // ---- room
  door.pivot.rotation.y = -1.5 * kf(t, [[22.4, 0], [23.4, 1]]);
  hall.intensity = 14 * kf(t, [[22.4, 0], [23.4, 1]]);
  led.material.color.set(t > 17.4 && t < PRESS + 0.3 ? 0x33ff66 : 0x113311);
  const flick = st => 1;
  glow.intensity = t > PRESS + 0.3 ? 14 + 8 * Math.abs(Math.sin(t * 23)) : 30;
  glow.color.set(t > 20.6 && t < PRESS ? 0xffd2c8 : t >= PRESS ? 0x9cffc8 : 0xa8c8ff);
  roomDust.userData.update(t);
}

// ================================================================ trailer edit
const L = () => hp(leo);
const EDIT = [
  { d: 2.7, s: 0.2, c: () => cam(V(0.0, 4.6, -2.3), V(0.0, 4.6, -2.75), V(0, 4.55, SCR.z), null, 46, 42, 0.01) },                                             // HOOK: the captcha, his mother's face in it
  { d: 1.2, s: 2.9, c: () => { const h = L(); return cam(h.clone().add(V(0.9, 0.15, -2.05)), h.clone().add(V(0.8, 0.12, -1.95)), h.clone().add(V(0, -0.2, 0)), null, 60, 58, 0.01); } },   // his face in the screen light
  { d: 1.9, s: 4.1, c: () => cam(V(1.7, 5.8, -0.2), V(1.5, 5.7, -0.6), V(0, 4.55, SCR.z), null, 44, 42, 0.02) },                                              // OTS: selects all nine
  { d: 1.2, s: 6.1, c: () => cam(V(0.0, 4.55, -2.0), V(0.0, 4.55, -2.3), V(0, 4.55, SCR.z), null, 44, 40, 0.01) },                                            // WRONG
  { d: 1.5, s: 7.7, c: () => cam(V(-3.4, 4.5, -3.7), V(-3.2, 4.4, -3.6), V(-1.1, DESK_Y + 0.1, -3.1), null, 36, 32, 0.01) },                                         // the hand, click click click
  { d: 1.2, s: 9.4, c: () => cam(V(-1.1, 5.0, -0.6), V(-0.9, 4.9, -1.0), V(0, 4.55, SCR.z), null, 44, 42, 0.02) },
  { d: 1.2, s: 10.8, c: () => cam(V(0.0, 4.55, -2.0), V(0.0, 4.55, -2.3), V(0, 4.55, SCR.z), null, 44, 40, 0.01) },                                           // WRONG again
  { d: 2.0, s: 12.3, c: () => cam(V(1.7, 5.8, -0.2), V(1.5, 5.7, -0.6), V(0, 4.55, SCR.z), null, 44, 42, 0.02) },                                             // selects nobody: Verified.
  { d: 1.9, s: 14.6, c: () => { const h = L(); return cam(h.clone().add(V(-0.9, 0.15, -2.05)), h.clone().add(V(-0.8, 0.12, -1.95)), h.clone().add(V(0, -0.2, 0)), null, 60, 58, 0.01); } },   // L1
  { d: 0.9, s: 17.1, whoosh: 0, c: () => cam(V(0.25, 5.85, -3.2), V(0.2, 5.84, -3.45), V(0.1, 5.82, -4.25), null, 30, 26, 0.005) },                           // the webcam switches on
  { d: 1.9, s: 18.0, c: () => cam(V(0.0, 4.6, -2.4), V(0.0, 4.6, -2.8), V(0, 4.6, SCR.z), null, 46, 40, 0.01) },                                              // his face is the tenth square
  { d: 1.5, s: 19.9, c: () => cam(V(1.7, 5.8, -0.2), V(1.5, 5.7, -0.6), V(0, 4.55, SCR.z), null, 44, 42, 0.02) },                                             // he picks himself: NO HUMAN
  { d: 1.6, s: 21.4, c: () => { const h = L(); return cam(h.clone().add(V(0.3, 0.1, -2.1)), h.clone().add(V(0.25, 0.08, -1.95)), h.clone().add(V(0, -0.2, 0)), null, 60, 52, 0.005); } },   // he does not blink
  { d: 1.3, s: 22.9, c: () => cam(V(-3.4, 5.6, 3.6), V(-3.0, 5.4, 3.1), V(4.0, 3.4, -1.3), null, 50, 48, 0.02) },                                              // she comes in with tea
  { d: 1.2, s: 24.0, c: () => cam(V(1.0, 4.0, -2.2), V(1.1, 3.9, -2.45), V(1.9, DESK_Y + 0.3, -3.8), null, 40, 36, 0.01) },                                // six cold cups
  { d: 4.5, s: 25.2, c: () => (() => { const h = hp(leo); return cam(h.clone().add(V(-0.6, 0.6, 1.8)), h.clone().add(V(-0.55, 0.55, 1.6)), hp(mom).add(V(0, -0.35, 0)), null, 44, 42, 0.02); })() },                                                                  // L2
  { d: 3.5, s: 29.8, c: () => (() => { const h = hp(mom); return cam(h.clone().add(V(0.9, 0.3, 1.6)), h.clone().add(V(0.85, 0.28, 1.45)), hp(leo).add(V(0, -0.3, 0)), null, 46, 44, 0.02); })() },                                                                 // L3
  { d: 2.8, s: 33.6, c: () => (() => { const h = hp(leo); return cam(h.clone().add(V(-0.45, 0.55, 1.7)), h.clone().add(V(-0.4, 0.5, 1.55)), hp(mom).add(V(0, -0.3, 0)), null, 36, 34, 0.01); })() },                                                                // L4
  { d: 1.2, s: 36.3, c: () => cam(V(4.2, 4.8, 1.8), V(3.8, 4.7, 1.4), V(0.4, 3.6, -1.4), null, 46, 44, 0.02) },                                                // she steps behind him
  { d: 1.6, s: 37.2, c: () => { const h = L(); return cam(h.clone().add(V(-0.9, 0.7, 1.5)), h.clone().add(V(-0.75, 0.55, 1.25)), h.clone().add(V(0, -0.15, 0.4)), null, 40, 36, 0.005); } },   // MY SON — VERSION 7
  { d: 0.8, s: 38.8, c: () => { const h = L(); return cam(h.clone().add(V(-0.6, 0.4, 1.1)), h.clone().add(V(-0.55, 0.35, 1.0)), h.clone().add(V(0.1, -0.25, 0.5)), null, 36, 34, 0.005); } },   // press
  { d: 1.5, s: 39.3, c: () => cam(V(1.6, 4.8, -1.2), V(1.3, 4.6, -1.0), V(0, 3.9, -2.6), null, 48, 44, 0.01) },                                               // he switches off; SON v8
  { d: 1.6, s: 40.9, black: true, c: () => cam(V(1.3, 4.6, -1.0), V(1.3, 4.6, -0.95), V(0, 3.9, -2.6), null, 44) },
];
const SFX = [
  { type: 'hum', t: 0.0, d: 22, f: 60, gain: -18 },
  ...[3.0, 3.3, 3.6, 3.9, 4.2, 4.5, 4.8, 5.1, 5.4, 5.95, 7.6, 7.9, 8.2, 8.5, 8.8, 9.1, 9.4, 9.7, 10.0, 10.55, 13.0, 20.0, 20.5].map(t => ({ type: 'click', t, gain: -6 })),
  { type: 'buzz', t: 6.1, d: 0.35, gain: -12 }, { type: 'buzz', t: 10.7, d: 0.35, gain: -12 }, { type: 'ding', t: 13.2, f: 1320, gain: -10 },
  { type: 'beep', t: 17.4, f: 1800, d: 0.1, gain: -14 }, { type: 'buzz', t: 20.7, d: 0.6, gain: -9 },
  { type: 'creak', t: 22.4, d: 0.9, gain: -6 }, { type: 'steps', t: 22.9, d: 2.0, every: 0.5, gain: -9 }, { type: 'click', t: 27.5, gain: -10 },
  { type: 'click', t: HATCH, gain: -4 }, { type: 'click', t: PRESS, gain: 0 }, { type: 'glitch', t: PRESS + 0.2, d: 0.7, gain: -8 }, { type: 'drone', t: PRESS + 0.2, d: 3, f: 38, gain: -10 },
];
const SPEAKER = { leo: 'LEO', mom: 'MOTHER' };
run({ CUE, SPEAKER, EDIT, update, REVEAL, SFX, KEY: 40,
  HOOK: { text: 'Select all squares<br>with <b>humans.</b>', until: 2.7 }, TAG: 'DARK FICTION · EP 6' });
