// DARK FICTION — Episode 7: THE PERFECT MURDER
// A man walks into a police station: "I killed my wife." "When?" "Tomorrow night. 11:57." The detective
// sends him home. The next night she is found exactly as he said and he is arrested. In his car the
// detective peels off bloody gloves: the perfect witness. In the cell: "I saw your dream. I saw the next
// one too. Yours. Tomorrow night, 11:57." His watch reads 11:56. The door behind him opens.
// Rewind clue: on the detective's desk, a photo of him with the man's wife.
import {
  THREE, scene, camera, renderer, V, UP, P, cam, faceCam, kf, smooth, clamp, lerp, noise, rng, yawTo,
  makeRoom, TEX, PROPS, HELD, std, box, rbox, cyl, plane, canvasTex, makeChar, hold, stand, sit, walk, lie,
  walkPath, blink, setExpr, speakAll, hp, fwd, lookAt, reach, dust, beam, run,
} from 'engine';

const CUE = { L1: 0.7, L2: 2.6, L3: 3.6, L4: 10.8, L5: 21.4, L6: 32.5, L7: 34.0, L8: 38.2 };
const GLOVES = 26.6, FREEZE = 37.4, WATCH = 46.0, DOOR = 46.9, REVEAL = 26.6;
renderer.toneMappingExposure = 1.5;
const set = x => { const g = new THREE.Group(); g.position.x = x; scene.add(g); return g; };
const ST = set(0), KI = set(40), CAR = set(80), CE = set(120);
const loader = new THREE.TextureLoader();
const FT = {}; for (const n of ['det', 'wife']) { FT[n] = await loader.loadAsync(`build/faces/${n}.png`); FT[n].colorSpace = THREE.SRGBColorSpace; }
function clockFace(g, x, y, z, ry, hh, mm, r = 0.6) {
  const c = new THREE.Group(); c.position.set(x, y, z); c.rotation.y = ry; g.add(c);
  cyl(r + 0.08, r + 0.08, 0.12, std(0x1a1a1a, 0.4), 0, 0, 0, c, 32).rotation.x = Math.PI / 2;
  const f = new THREE.Mesh(new THREE.CircleGeometry(r, 40), std(0xf2eee2, 0.6)); f.position.z = 0.07; c.add(f);
  for (let i = 0; i < 12; i++) { const m = box(0.03, 0.1, 0.01, std(0x111111), Math.sin(i * Math.PI / 6) * r * 0.84, Math.cos(i * Math.PI / 6) * r * 0.84, 0.08, c, false); m.rotation.z = -i * Math.PI / 6; }
  const H = new THREE.Group(), M = new THREE.Group(); H.position.z = M.position.z = 0.09; c.add(H, M);
  box(0.05, r * 0.5, 0.01, std(0x111111), 0, r * 0.25, 0, H, false); box(0.035, r * 0.8, 0.01, std(0x111111), 0, r * 0.4, 0, M, false);
  const set_ = (h, m) => { M.rotation.z = -m / 60 * Math.PI * 2; H.rotation.z = -((h % 12) + m / 60) / 12 * Math.PI * 2; };
  set_(hh, mm); return { c, set: set_ };
}

// ================================================================ 1. the police station (night)
makeRoom({ w: 7, d: 6, h: 9, floor: TEX.tiles('#3a4048', '#323840', 96, [6, 6]), wall: TEX.plaster('#5c6a66', 11), ceil: 0x15181a, skirting: 0x22282a, parent: ST });
ST.add(new THREE.HemisphereLight(0x8a9a9a, 0x1a1c1e, 0.5));
const stLamp = new THREE.PointLight(0xffd8a0, 22, 12, 1.4); stLamp.position.set(-1.6, 4.4, -2.2); stLamp.castShadow = true; ST.add(stLamp);
const stTop = new THREE.SpotLight(0xdfe8ff, 120, 22, 0.6, 0.6, 1.3); stTop.position.set(0, 8.8, 0.5); stTop.target.position.set(0, 0, -0.5); ST.add(stTop, stTop.target);
PROPS.table(0, -1.6, { w: 5.2, d: 2.4, h: 2.6, mat: std(0x4a3420, 0.5), parent: ST });
PROPS.chair(0, -3.2, 0, { mat: std(0x222226, 0.5), parent: ST });
{ const l = new THREE.Group(); l.position.set(-1.8, 2.7, -2.2); ST.add(l); cyl(0.3, 0.35, 0.08, std(0x2a5a3a, 0.4), 0, 0.04, 0, l); cyl(0.04, 0.04, 1.2, std(0x2a5a3a, 0.4), 0, 0.6, 0, l); const sh = cyl(0.15, 0.5, 0.45, std(0x2a7a4a, 0.4, 0.2, { side: THREE.DoubleSide }), 0.2, 1.25, 0.1, l); sh.rotation.z = 0.5; }
// files, typewriter-ish keyboard, the photo (him and her)
for (let i = 0; i < 4; i++) box(0.9, 0.06, 1.2, std([0xd9c48a, 0xc8b070, 0xe2d6a8, 0xb89c5a][i], 0.8), 1.6, 2.72 + i * 0.07, -1.8 + (i % 2) * 0.05, ST);
const photo = new THREE.Group(); photo.position.set(-0.9, 2.95, -2.35); photo.rotation.set(-0.15, 0.35, 0); ST.add(photo);
rbox(0.95, 0.72, 0.06, 0.02, std(0x7a5a2a, 0.35, 0.6), 0, 0, 0, photo);
{ const t = canvasTex(256, 192, (c, w, h) => { const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#7ab0d8'); g.addColorStop(1, '#e8d6a8'); c.fillStyle = g; c.fillRect(0, 0, w, h); c.fillStyle = '#d8b04a'; c.fillRect(0, h * 0.72, w, h); }, [1, 1]);
  plane(0.8, 0.58, new THREE.MeshStandardMaterial({ map: t, roughness: 0.5 }), 0, 0, 0.035, 0, photo);
  plane(0.3, 0.3, new THREE.MeshStandardMaterial({ map: FT.det, alphaTest: 0.5, roughness: 0.5 }), -0.17, 0.05, 0.04, 0, photo);
  plane(0.28, 0.28, new THREE.MeshStandardMaterial({ map: FT.wife, alphaTest: 0.5, roughness: 0.5 }), 0.17, 0.04, 0.041, 0, photo);
  plane(0.32, 0.18, std(0x1b2a55, 0.8), -0.17, -0.2, 0.04, 0, photo); plane(0.3, 0.18, std(0xbf2f7a, 0.8), 0.17, -0.2, 0.04, 0, photo); }
const stClock = clockFace(ST, 3.0, 6.6, -5.82, 0, 23, 4);
PROPS.door(-4.0, 5.85, Math.PI, { color: '#3a4a4a', parent: ST });
PROPS.frame(3.2, 2.0, -2.6, 6.0, -5.82, 0, (c, w, h) => { c.fillStyle = '#e8e4d8'; c.fillRect(0, 0, w, h); c.fillStyle = '#1b2a55'; c.font = 'bold 44px DejaVu Sans'; c.textAlign = 'center'; c.fillText('POLICE', w / 2, 90); c.font = '22px DejaVu Sans'; c.fillText('PRECINCT 12 · HOMICIDE', w / 2, 140); }, ST);

// ================================================================ 2. the kitchen (the next night, 11:57)
makeRoom({ w: 6, d: 5, h: 8.5, floor: TEX.tiles('#d8d0bc', '#a89c86', 64, [5, 5]), wall: TEX.plaster('#a8b8a0', 12), ceil: 0x1a1c18, parent: KI });
KI.add(new THREE.HemisphereLight(0x6a7a8a, 0x101012, 0.35));
const kiCold = new THREE.SpotLight(0xc8d8ff, 60, 20, 0.6, 0.7, 1.3); kiCold.position.set(0, 8.3, 1.5); kiCold.target.position.set(0, 0, -1.0); KI.add(kiCold, kiCold.target);
const siren = new THREE.PointLight(0xff2a2a, 0, 16, 1.4); siren.position.set(4.6, 4.5, 3.6); KI.add(siren);
rbox(11.6, 2.8, 1.8, 0.05, std(0x2f6a7a, 0.55), 0, 1.4, -4.0, KI); rbox(11.8, 0.16, 2.0, 0.04, std(0xd8d4cc, 0.3), 0, 2.88, -4.0, KI);
rbox(2.2, 7.0, 1.8, 0.1, std(0xe8e8e4, 0.35, 0.2), 4.7, 3.5, -4.0, KI);   // fridge
const kiClock = clockFace(KI, -1.0, 6.4, -4.82, 0, 23, 57, 0.7);
// window with flashing police lights
const win = plane(2.6, 2.4, new THREE.MeshBasicMaterial({ color: 0x0a1020, toneMapped: false }), 5.84, 4.6, 2.2, -Math.PI / 2, KI);
// the knife block (one knife missing), the bread knife on the floor, the blood
for (let i = 0; i < 4; i++) box(0.08, 0.5, 0.06, std(0x1a1a1a, 0.4), -3.2 + i * 0.15, 3.25, -4.2, KI);
rbox(0.8, 0.8, 0.5, 0.05, std(0x5a3a20, 0.5), -3.0, 3.3, -4.3, KI);
const blood = new THREE.Mesh(new THREE.CircleGeometry(1.5, 32), std(0x4a0408, 0.15, 0.1)); blood.rotation.x = -Math.PI / 2; blood.position.set(-0.6, 0.02, 0.0); blood.scale.set(1.3, 0.9, 1); KI.add(blood);
const kKnife = HELD.knife(); kKnife.position.set(0.9, 0.08, 0.9); kKnife.rotation.set(0, 0.7, Math.PI / 2); KI.add(kKnife);
// police tape across the door frame
box(6.0, 0.25, 0.02, std(0xf2c21a, 0.5), -2.0, 3.2, 4.8, KI).rotation.z = 0.12;

// ================================================================ 3. the car (night, rain)
const carBody = std(0x1b1b1e, 0.4, 0.2);
CAR.add(new THREE.HemisphereLight(0x3a4a6a, 0x080808, 0.4));
const dashLight = new THREE.PointLight(0x7ab0ff, 8, 6, 1.5); dashLight.position.set(0, 3.6, -1.6); CAR.add(dashLight);
const street = new THREE.PointLight(0xffb060, 14, 14, 1.5); street.position.set(2.5, 7, 1.5); CAR.add(street);
rbox(2.0, 1.4, 1.8, 0.2, std(0x5a1a12, 0.8), 0, 0.7 + 0.6, 0.1, CAR);   // seat
rbox(2.0, 2.6, 0.5, 0.2, std(0x5a1a12, 0.8), 0, 2.7, 1.0, CAR);
rbox(2.0, 1.4, 1.8, 0.2, std(0x5a1a12, 0.8), 2.4, 1.3, 0.1, CAR);       // passenger seat
rbox(5.2, 1.2, 1.4, 0.2, carBody, 1.0, 2.9, -2.1, CAR);               // dashboard
const wheel = new THREE.Mesh(new THREE.TorusGeometry(0.62, 0.07, 10, 32), std(0x0c0c0c, 0.4)); wheel.position.set(0, 3.55, -1.35); wheel.rotation.x = -0.5; CAR.add(wheel);
const glass = plane(5.6, 2.6, new THREE.MeshBasicMaterial({ map: canvasTex(512, 256, (c, w, h) => { c.fillStyle = '#0a0f1c'; c.fillRect(0, 0, w, h); const r = rng(9); for (let i = 0; i < 40; i++) { c.fillStyle = `rgba(255,${150 + r() * 80},${60 + r() * 60},${0.2 + r() * 0.5})`; c.beginPath(); c.arc(r() * w, h * 0.45 + r() * h * 0.4, 2 + r() * 8, 0, 7); c.fill(); } c.strokeStyle = 'rgba(180,200,255,.25)'; for (let i = 0; i < 120; i++) { const x = r() * w, y = r() * h; c.beginPath(); c.moveTo(x, y); c.lineTo(x + 1, y + 6 + r() * 10); c.stroke(); } }, [1, 1]), toneMapped: false }), 1.0, 4.8, -2.9, 0, CAR);
glass.rotation.x = -0.35;
rbox(0.3, 3.2, 0.3, 0.08, carBody, -1.7, 4.6, -2.6, CAR); rbox(5.6, 0.3, 3.6, 0.1, carBody, 1.0, 6.2, -0.8, CAR);

// ================================================================ 4. the cell
makeRoom({ w: 5, d: 4, h: 8, floor: TEX.concrete('#4a4a48', 13), wall: TEX.concrete('#5a5a56', 14, [3, 2]), ceil: 0x121212, parent: CE });
CE.add(new THREE.HemisphereLight(0x6a7480, 0x0c0c0c, 0.4));
const bulb = new THREE.PointLight(0xffe2b0, 22, 12, 1.4); bulb.position.set(0, 7.0, -0.8); bulb.castShadow = true; CE.add(bulb);
{ const b = new THREE.Mesh(new THREE.SphereGeometry(0.16, 12, 8), new THREE.MeshBasicMaterial({ color: 0xffe8c0, toneMapped: false })); b.position.set(0, 7.3, -0.8); CE.add(b); }
const barM = std(0x2a2c30, 0.35, 0.85);
const BARZ = 1.6;
for (let i = -9; i <= 9; i++) if (i < 2 || i > 5) cyl(0.07, 0.07, 8, barM, i * 0.5, 4, BARZ, CE, 10);
box(10, 0.2, 0.2, barM, 0, 3.0, BARZ, CE); box(10, 0.2, 0.2, barM, 0, 6.8, BARZ, CE);
rbox(4.2, 0.4, 1.8, 0.05, std(0x3a3a3a, 0.7), -2.6, 1.6, -2.8, CE);   // bunk
// the corridor door behind the detective (it opens at the end)
const cdoor = PROPS.door(2.8, 3.95, Math.PI, { color: '#2a2e30', parent: CE });
const beyond = plane(2.6, 6.4, new THREE.MeshBasicMaterial({ color: 0x2a0606, toneMapped: false }), 2.8, 3.2, 5.6, Math.PI, CE);
// someone stands in the dark corridor
const shade = new THREE.Group(); shade.position.set(2.8, 0, 5.0); CE.add(shade); { const sm = new THREE.MeshBasicMaterial({ color: 0x000000 }); box(2.0, 2.0, 0.9, sm, 0, 2.9, 0, shade); box(1.3, 1.36, 1.2, sm, 0, 4.6, 0, shade); box(0.9, 1.9, 0.9, sm, -0.5, 0.95, 0, shade); box(0.9, 1.9, 0.9, sm, 0.5, 0.95, 0, shade); box(0.8, 1.8, 0.8, sm, -1.45, 2.9, 0, shade); box(0.8, 1.8, 0.8, sm, 1.45, 2.9, 0, shade);
  const knf = HELD.knife(); knf.position.set(1.45, 1.8, 0.1); knf.rotation.set(Math.PI, 0, 0); shade.add(knf); }
box(2.6, 0.3, 1.6, std(0x111111), 2.8, 6.55, 4.8, CE); box(0.3, 6.6, 1.6, std(0x111111), 1.35, 3.3, 4.8, CE); box(0.3, 6.6, 1.6, std(0x111111), 4.25, 3.3, 4.8, CE);

// stand-in wrist for the 11:56 insert (out of sight, in the cell's far corner)
const WRIST = V(CE.position.x - 4.0, 5.6, 2.2);
{ const g = new THREE.Group(); g.position.copy(WRIST); g.rotation.y = 0.6; scene.add(g);
  rbox(1.0, 0.9, 2.4, 0.15, std(0x1b2a55, 0.8), 0, 0, -1.4, g); rbox(0.82, 0.72, 1.2, 0.12, std(0x5c3a22, 0.6), 0, 0, 0.2, g);
  rbox(0.9, 0.18, 0.86, 0.05, std(0x1a1a1a, 0.4), 0, 0.38, 0.1, g);
  const wf = new THREE.Mesh(new THREE.CircleGeometry(0.3, 32), new THREE.MeshStandardMaterial({ roughness: 0.3, map: canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#d4af37'; c.beginPath(); c.arc(128, 128, 128, 0, 7); c.fill(); c.fillStyle = '#f2eee2'; c.beginPath(); c.arc(128, 128, 112, 0, 7); c.fill(); c.fillStyle = '#111'; for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; c.fillRect(128 + Math.sin(a) * 92 - 4, 128 - Math.cos(a) * 92 - 4, 8, 8); } c.strokeStyle = '#111'; c.lineCap = 'round'; c.lineWidth = 12; c.beginPath(); c.moveTo(128, 128); const ah = -((11 + 56 / 60) / 12) * Math.PI * 2; c.lineTo(128 - Math.sin(ah) * 55, 128 - Math.cos(ah) * 55); c.stroke(); c.lineWidth = 7; c.beginPath(); c.moveTo(128, 128); const am = -(56 / 60) * Math.PI * 2; c.lineTo(128 - Math.sin(am) * 88, 128 - Math.cos(am) * 88); c.stroke(); c.strokeStyle = '#b3202c'; c.lineWidth = 3; c.beginPath(); c.moveTo(128, 128); c.lineTo(128 + 20, 128 - 95); c.stroke(); }, [1, 1]) }));
  wf.rotation.x = -Math.PI / 2; wf.position.set(0, 0.48, 0.1); g.add(wf);
  const wl = new THREE.PointLight(0xffe2b0, 6, 4, 1.5); wl.position.set(0, 1.8, 0.6); g.add(wl); }
const corridor = new THREE.PointLight(0xff3a2a, 0, 10, 1.4); corridor.position.set(2.8, 4.5, 7.0); CE.add(corridor);
const fillC = new THREE.PointLight(0x8aa0c0, 10, 12, 1.5); fillC.position.set(0, 5.5, 2.8); CE.add(fillC);

// ================================================================ cast
const man = makeChar('man', { face: 'man', top: 'mustard', legs: 'brown', coat: 'khaki', scarf: 'crimson', hat: { type: 'fedora', color: 'brown' }, shoe: '#2a1a10', seed: 70 });
const det = makeChar('det', { face: 'det', top: 'white', legs: 'navy', suit: 'navy', tie: 'teal', badge: true, watch: true, shoe: '#111111', seed: 71 });
const wife = makeChar('wife', { face: 'wife', top: 'magenta', legs: 'black', necklace: '#d4af37', earrings: '#d4af37', seed: 72 });
for (const c of [man, det, wife]) c.root.visible = false;
// leather gloves (bloody) over his hands
const gloveTex = canvasTex(64, 64, (c, w, h) => { c.fillStyle = '#0c0a0a'; c.fillRect(0, 0, w, h); const r = rng(4); for (let i = 0; i < 18; i++) { c.fillStyle = `rgba(${170 + r() * 60},${r() * 10},${r() * 10},${0.75 + r() * 0.25})`; c.beginPath(); c.arc(r() * w, r() * h, 3 + r() * 9, 0, 7); c.fill(); } }, [1, 1]);
const gloveM = std(0xffffff, 0.25, 0.1); gloveM.map = gloveTex;
const gloves = [det.elbowL, det.elbowR].map(e => rbox(0.8, 0.5, 0.8, 0.12, gloveM, 0, -0.86, 0, e));

// ================================================================ blocking
function place(c, g, x, z, ry) { c.root.visible = true; c.root.position.set(g.position.x + x, 0, z); c.root.rotation.y = ry; }
function update(t) {
  for (const c of [man, det, wife]) { stand(c); c.root.visible = false; c.root.rotation.x = 0; }
  const station = t < 15.6, kitchen = t >= 15.6 && t < 21.2, cellA = t >= 21.2 && t < 24.9, car = t >= 24.9 && t < 31.4, cellB = t >= 31.4;
  if (station) {
    // he holds his wrists out to be cuffed; the detective sits, then points at the door
    place(det, ST, 0, -3.2, 0); sit(det, 1.3); det.armL.rotation.x = det.armR.rotation.x = -1.1; det.elbowL.rotation.x = det.elbowR.rotation.x = -0.4;
    const point = kf(t, [[11.2, 0], [11.7, 1], [13.6, 1], [14.2, 0]]);
    if (point > 0) { reach(det, 'R', point, 0.15); det.armR.rotation.y = -0.5 * point; }
    lookAt(det, hp(man), 0.8);
    if (t < 14.4) { place(man, ST, 0, 1.0, Math.PI); }
    else { man.root.visible = true; walkPath(man, t, 14.4, 15.6, [V(0, 0, 1.0), V(-2.6, 0, 3.6), V(-4.0, 0, 5.4)], { speed: 5.5, amt: 0.8 }); }
    const wrists = kf(t, [[0, 0.3], [0.5, 1], [9.8, 1], [10.6, 0]]);
    if (wrists > 0) { reach(man, 'L', wrists, -0.1); reach(man, 'R', wrists, -0.1); man.armL.rotation.z = 0.28 * wrists; man.armR.rotation.z = -0.28 * wrists; }
    if (t < 14.4) lookAt(man, hp(det), 0.7);
    setExpr(det, kf(t, [[0, 0.1], [4, 0.2], [10.6, 0.05]]), 0);
    setExpr(man, 0.65, 0);
  }
  if (kitchen) { place(wife, KI, -0.6, 0.0, Math.PI * 0.7); lie(wife); wife.armL.rotation.x = -2.2; wife.armR.rotation.z = 0.5; wife.neck.rotation.y = 0.5; setExpr(wife, 0.6, 0); wife.lids.forEach(l => l.scale.y = 1); }
  if (cellA) { place(man, CE, 0, BARZ - 0.75, 0); man.armL.rotation.x = man.armR.rotation.x = -1.75; man.armL.rotation.z = 0.35; man.armR.rotation.z = -0.35; man.elbowL.rotation.x = man.elbowR.rotation.x = -0.4; man.torso.rotation.x = 0.06 * Math.sin(t * 9); setExpr(man, 1, 0.3); }
  if (car) {
    place(det, CAR, 0, 0.1, Math.PI); sit(det, 1.95);
    det.armL.rotation.x = det.armR.rotation.x = -1.05; det.elbowL.rotation.x = det.elbowR.rotation.x = -0.6;
    // peels the left glove with the right hand, then the right; drops them on the passenger seat
    const a = kf(t, [[GLOVES, 0], [GLOVES + 0.5, 1], [GLOVES + 1.4, 1], [GLOVES + 1.8, 0]]);
    det.armL.rotation.z = -0.5 * a; det.armR.rotation.z = 0.5 * a; det.elbowL.rotation.x -= 0.6 * a; det.elbowR.rotation.x -= 0.6 * a;
    lookAt(det, det.handL.getWorldPosition(new THREE.Vector3()), t > GLOVES && t < GLOVES + 3.6 ? 0.9 : 0);
    setExpr(det, 0, 0.15);
  }
  gloves.forEach((g, i) => g.visible = !(car && t > GLOVES + 1.7 + i * 0.5) && !cellB);
  if (cellB) {
    place(man, CE, -2.3, -2.5, 0.4); sit(man, 1.9); man.armL.rotation.x = man.armR.rotation.x = -0.6; man.elbowL.rotation.x = man.elbowR.rotation.x = -0.9;
    man.root.position.y = 0;
    const DP = V(CE.position.x - 0.5, 0, 0.6);
    walkPath(det, t, 31.4, 32.4, [V(CE.position.x + 2.6, 0, 3.4), V(CE.position.x + 1.8, 0, 1.6), DP], { speed: 4.5, amt: 0.7 }); det.root.visible = true;
    if (t >= 32.4) det.root.rotation.y = yawTo(DP, man.root.position);
    lookAt(man, hp(det), 0.8); lookAt(det, hp(man), 0.8);
    // he looks at his watch
    const w = kf(t, [[WATCH - 0.5, 0], [WATCH, 1], [DOOR + 0.6, 1]]);
    if (w > 0) { det.armL.rotation.x = lerp(0, -1.0, w); det.elbowL.rotation.x = lerp(0, -1.55, w); det.armL.rotation.z = -0.55 * w; det.neck.rotation.x += 0.4 * w; det.neck.rotation.y += 0.3 * w; }
    if (t > DOOR + 0.5) { const k = smooth(clamp((t - DOOR - 0.5) / 0.6)); det.neck.rotation.y = lerp(det.neck.rotation.y, 1.0, k); }
    setExpr(det, kf(t, [[31.4, 0.05], [FREEZE - 0.2, 0.05], [FREEZE + 0.3, 0.9], [WATCH, 1]]), 0);
    setExpr(man, 0.15, 0);
  }
  for (const [c, s] of [[man, 3], [det, 7]]) { blink(c, t, s); speakAll(c, t, CUE); }
  if (kitchen) { const f = Math.sin(t * 9) > 0; siren.color.set(f ? 0xff2a2a : 0x2a4aff); siren.intensity = 30; win.material.color.set(f ? 0x3a0a10 : 0x0a1a4a); }
  cdoor.pivot.rotation.y = -1.3 * smooth(clamp((t - DOOR) / 1.6)); corridor.intensity = 26 * smooth(clamp((t - DOOR) / 1.2));
  stClock.set(23, 4 + Math.floor(t / 4));
}

// ================================================================ trailer edit
const EDIT = [
  { d: 2.2, s: 0.0, c: () => { const h = hp(man); return cam(P(h, V(0, 0, -1), 3.5, V(1, 0, 0), 1.0, UP, 0.2), P(h, V(0, 0, -1), 3.0, V(1, 0, 0), 0.8, UP, 0.1), h.clone().add(V(0, -0.9, 0)), null, 56, 52, 0.01); } },   // HOOK: wrists out, "I killed my wife."
  { d: 1.0, s: 2.3, c: () => { const h = hp(det); return cam(h.clone().add(V(0.78, 0.4, 3.90)), h.clone().add(V(0.65, 0.35, 3.51)), h.clone().add(V(0, -0.3, 0)), null, 46, 44, 0.02); } },   // L2
  { d: 3.6, s: 3.5, c: () => { const h = hp(man); return cam(h.clone().add(V(-1.17, 0.1, -3.90)), h.clone().add(V(-0.91, 0.05, -3.12)), h.clone().add(V(0, -0.3, 0)), null, 46, 42, 0.01); } },   // L3 part 1
  { d: 1.2, s: 7.2, c: () => cam(V(-0.2, 4.0, -0.6), V(-0.3, 3.9, -0.9), V(-0.9, 2.95, -2.35), null, 36, 32, 0.01) },                                                                 // the photo on his desk
  { d: 2.0, s: 8.4, c: () => { const h = hp(man); return cam(h.clone().add(V(1.1, 0.1, -3.7)), h.clone().add(V(0.9, 0.05, -3.3)), h.clone().add(V(0, -0.3, 0)), null, 44, 42, 0.01); } },
  { d: 3.8, s: 10.6, c: () => { const h = hp(det); return cam(h.clone().add(V(-0.78, 0.4, 3.90)), h.clone().add(V(-0.65, 0.35, 3.38)), h.clone().add(V(0, -0.3, 0)), null, 46, 44, 0.02); } },   // L4
  { d: 1.2, s: 14.4, c: () => cam(V(4.0, 5.6, -2.0), V(3.6, 5.4, -1.6), V(-2.8, 3.0, 3.8), null, 50, 48, 0.02) },                                                                      // he leaves
  { d: 1.8, s: 15.7, whoosh: 0, c: () => cam(V(44.0, 6.8, 4.0), V(43.4, 6.4, 3.4), V(39.4, 0.8, 0.0), null, 50, 46, 0.02) },                                                          // the next night: the kitchen
  { d: 1.2, s: 17.6, c: () => cam(V(39.6, 5.8, -1.2), V(39.4, 5.9, -1.8), V(39.0, 6.2, -4.82), null, 40, 34, 0.01) },                                                                   // the clock stopped at 11:57
  { d: 1.2, s: 18.9, c: () => cam(V(41.6, 1.6, 2.4), V(41.4, 1.5, 2.1), V(40.9, 0.1, 0.9), null, 40, 36, 0.01) },                                                                       // the bread knife
  { d: 3.3, s: 21.3, whoosh: 0, c: () => { const h = hp(man); return cam(h.clone().add(V(0.6, 0.1, 2.2)), h.clone().add(V(0.5, 0.05, 1.9)), h.clone().add(V(0, -0.2, 0)), null, 56, 52, 0.03); } },   // L5 through the bars
  { d: 1.6, s: 25.0, whoosh: 0, c: () => cam(V(82.6, 4.9, -1.4), V(82.3, 4.8, -1.2), V(80, 4.0, 0.1), null, 50, 48, 0.01) },                                                            // his car, rain
  { d: 2.2, s: GLOVES + 0.2, c: () => { const p = det.handL.getWorldPosition(new THREE.Vector3()); return cam(p.clone().add(V(1.3, 1.4, -1.2)), p.clone().add(V(1.1, 1.2, -1.0)), p, null, 42, 36, 0.01); } },   // the gloves: blood
  { d: 1.8, s: 29.2, c: () => faceCam(det, 3.4, 3.0, { side: 0.6, fov: 56, tgtUp: -0.3 }) },                                                                                            // no expression at all
  { d: 1.4, s: 31.3, whoosh: 0, c: () => cam(V(118.4, 4.8, -1.0), V(118.6, 4.7, -0.6), V(122.0, 3.6, 2.2), null, 48, 46, 0.02) },                                                      // the cell: he comes in
  { d: 1.4, s: 32.4, c: () => { const h = hp(det); return cam(P(h, fwd(det), 3.8, V(0, 1, 0), 0.1), P(h, fwd(det), 3.4), h.clone().add(V(0, -0.3, 0)), null, 46, 44, 0.02); } },          // L6
  { d: 3.4, s: 33.9, c: () => faceCam(man, 3.9, 3.4, { side: 0.7, fov: 52, tgtUp: -0.3 }) },                                                                                           // L7
  { d: 1.0, s: 37.3, c: () => { const h = hp(det); return cam(P(h, fwd(det), 3.2), P(h, fwd(det), 2.8), h.clone().add(V(0, -0.2, 0)), null, 42, 38, 0.005); } },                        // his face freezes
  { d: 4.0, s: 38.2, c: () => faceCam(man, 3.4, 2.7, { side: -0.5, fov: 52, tgtUp: -0.3 }) },                                                                                          // L8
  { d: 2.0, s: 42.6, c: () => { const h = hp(det); return cam(P(h, fwd(det), 3.5, V(0, 1, 0), 0.1), P(h, fwd(det), 2.7), h.clone().add(V(0, -0.3, 0)), null, 46, 40, 0.005); } },
  { d: 1.2, s: WATCH + 0.1, c: () => cam(WRIST.clone().add(V(0.35, 1.5, 0.9)), WRIST.clone().add(V(0.3, 1.25, 0.75)), WRIST.clone().add(V(0, 0.45, 0.1)), null, 40, 34, 0.004) },   // 11:56
  { d: 2.0, s: DOOR + 0.1, c: () => cam(V(118.6, 4.8, -1.8), V(118.8, 4.7, -1.5), V(122.8, 3.6, 3.9), null, 50, 46, 0.01) },                                                         // the door behind him opens
  { d: 1.6, s: DOOR + 2.2, black: true, c: () => cam(V(118.8, 4.7, -1.5), V(118.8, 4.7, -1.45), V(122.8, 3.6, 3.9), null, 46) },
];
// the watch face says 11:56
const watchFace = canvasTex(64, 64, (c, w, h) => { c.fillStyle = '#e8e2d0'; c.beginPath(); c.arc(32, 32, 31, 0, 7); c.fill(); c.strokeStyle = '#111'; c.lineWidth = 4; c.lineCap = 'round'; c.beginPath(); c.moveTo(32, 32); c.lineTo(31, 12); c.stroke(); c.lineWidth = 3; c.beginPath(); c.moveTo(32, 32); c.lineTo(27, 6); c.stroke(); }, [1, 1]);
det.elbowL.traverse(o => { if (o.isMesh && o.geometry.type === 'CylinderGeometry') { o.material = std(0xffffff, 0.3); o.material.map = watchFace; } });
const SFX = [
  { type: 'hum', t: 0, d: 15, f: 50, gain: -18 }, { type: 'steps', t: 14.4, d: 1.2, every: 0.45, gain: -8 },
  { type: 'whoosh', t: 15.6, gain: -2 }, { type: 'drone', t: 15.6, d: 5.6, f: 40, gain: -10 },
  { type: 'thud', t: 21.2, gain: -6 }, { type: 'rain', t: 24.9, d: 6.5, gain: -14 },
  { type: 'creak', t: 31.4, d: 1.2, gain: -6 }, { type: 'steps', t: 31.4, d: 1.0, every: 0.5, gain: -8 }, { type: 'tick', t: 38.2, d: 10, every: 1, gain: -12 },
  { type: 'creak', t: DOOR, d: 1.8, gain: -2 },
];
const SPEAKER = { man: 'MR. HALE', det: 'DETECTIVE' };
run({ CUE, SPEAKER, EDIT, update, REVEAL, SFX, KEY: 40,
  HOOK: { text: '"I killed my wife."<br><b>Tomorrow night.</b>', until: 2.2 }, TAG: 'DARK FICTION · EP 7' });
