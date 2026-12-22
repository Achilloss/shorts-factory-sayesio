// DARK FICTION — Episode 18: UNDO ONE MINUTE
// A device with one button on the pavement; a purple, bruised hand sets it down and pulls away. Ethan picks it up.
// Spilled coffee flows back into the cup ("Huh. It actually works."), lost chips come back and he wins, a car about to
// hit him rolls backwards. Then, behind him, a hurt man with his face. Another. "You thought you turned back time?
// You left us there." Dozens of copies close in; the one in front has a purple hand. "I'm the one who made you find it."
// "Why?" "Because when you undo a minute... someone has to take your place." The copy presses the button. The copies
// are gone; Ethan stands in the middle of a highway, in a truck's headlights. Black. A horn.
// Rewind clue: the purple hand in the first shot is the front copy's hand — this is already the end of a loop.
import {
  THREE, scene, camera, renderer, V, UP, P, cam, faceCam, kf, smooth, clamp, lerp, noise, rng, yawTo,
  makeRoom, TEX, PROPS, HELD, std, box, rbox, cyl, plane, canvasTex, makeChar, hold, stand, sit, walk, lie,
  walkPath, blink, setExpr, speakAll, hp, fwd, lookAt, reach, dust, beam, run,
} from 'engine';

const CUE = { L0: 6.3, L1: 17.4, L2: 23.6, L3: 26.0, L4: 27.0 };
const DROP = 0.5, PICK = 2.3, CAFE = 3.2, SPILL = 3.8, UNDO1 = 5.2, CASINO = 9.0, LOSE = 9.5, UNDO2 = 10.3, WIN = 11.0,
  ROADT = 12.4, CAR0 = 12.6, UNDO3 = 13.5, COPIES = 15.4, C1 = 15.8, C2 = 16.6, CROWD = 21.4, PRESS = 31.4, HWY = 31.9, BLACK = 35.0, REVEAL = 15.8;
const UNDOS = [UNDO1, UNDO2, UNDO3, PRESS];
const SX = 0, CX = 40, KX = 80, HX = 120;
renderer.toneMappingExposure = 1.3;
const seg = t => t < CAFE ? 'walk' : t < CASINO ? 'cafe' : t < ROADT ? 'casino' : t < HWY ? 'street' : 'hwy';
// a value that goes forward, then snaps back during an undo (0.7 s rewind)
const rewound = (t, f, t0) => t < t0 ? f(t) : t < t0 + 0.7 ? f(t0 - (t - t0) / 0.7 * (t0 - (t0 - 1.0))) * 0 + f(lerp(t0, t0 - 1.2, (t - t0) / 0.7)) : f(t0 - 1.2);

// ================================================================ the rewind overlay: blue tint + scanlines on the camera
scene.add(camera);
const rwTex = canvasTex(64, 256, (c, w, h) => { for (let y = 0; y < h; y += 4) { c.fillStyle = 'rgba(120,180,255,.55)'; c.fillRect(0, y, w, 2); } c.fillStyle = 'rgba(255,255,255,.9)'; c.font = 'bold 18px DejaVu Sans'; }, [1, 1]);
const rw = new THREE.Mesh(new THREE.PlaneGeometry(2, 3.6), new THREE.MeshBasicMaterial({ color: 0x4a8aff, map: rwTex, transparent: true, opacity: 0, depthTest: false, toneMapped: false }));
rw.position.z = -1; rw.renderOrder = 999; camera.add(rw);
const rwLabel = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.14), new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, depthTest: false, toneMapped: false, map: canvasTex(256, 72, (c, w, h) => { c.fillStyle = '#fff'; c.font = 'bold 50px DejaVu Sans Mono'; c.textAlign = 'center'; c.fillText('◀◀ −1:00', w / 2, 54); }, [1, 1]) }));
rwLabel.position.set(0, 0.7, -0.99); rwLabel.renderOrder = 1000; camera.add(rwLabel);

// ================================================================ STREET: night pavement, a road, street lamps
const night = new THREE.HemisphereLight(0x6a7ab8, 0x1a1820, 0.55); scene.add(night);
const st = new THREE.Group(); st.position.x = SX; scene.add(st);
plane(70, 50, new THREE.MeshStandardMaterial({ map: TEX.concrete('#34343a', 3, [10, 8]), roughness: 0.85 }), 0, 0, 0, 0, st).rotation.x = -Math.PI / 2;
box(70, 0.3, 8, new THREE.MeshStandardMaterial({ map: TEX.concrete('#8a8680', 5, [12, 2]), roughness: 0.9 }), 0, 0.15, -6, st);   // the pavement z -10..-2
for (let i = -7; i <= 7; i++) plane(1.6, 0.2, std(0xe8e0c0, 0.6), i * 4.5, 0.02, 4, 0, st).rotation.x = -Math.PI / 2;
box(70, 10, 1, new THREE.MeshStandardMaterial({ map: TEX.plaster('#4a4a58', 6, [8, 2]), roughness: 0.9 }), 0, 5, -10.5, st);
for (const x of [-17, -8, 9]) { cyl(0.12, 0.16, 9, std(0x2a2a2e, 0.4, 0.7), x, 4.5, -2.6, st, 10); const l = new THREE.PointLight(0xffc888, 40, 18, 1.4); l.position.set(x, 8.6, -2.0); st.add(l); box(1.2, 0.3, 0.6, std(0xfff0d0, 0.3, 0, { emissive: 0xffd8a0, emissiveIntensity: 2 }), x, 8.8, -2.2, st); }
const car = new THREE.Group(); st.add(car);
{ const paint = std(0xc82030, 0.3, 0.4); rbox(5, 1.2, 2.4, 0.3, paint, 0, 1.0, 0, car); rbox(2.8, 1.0, 2.2, 0.3, std(0x1a2430, 0.1, 0.5), -0.3, 2.0, 0, car);
  for (const [x, z] of [[-1.6, -1.2], [1.6, -1.2], [-1.6, 1.2], [1.6, 1.2]]) { const w = cyl(0.5, 0.5, 0.4, std(0x111111, 0.8), x, 0.5, z, car, 16); w.rotation.x = Math.PI / 2; }
  for (const z of [-0.8, 0.8]) { const h = cyl(0.22, 0.22, 0.1, new THREE.MeshBasicMaterial({ color: 0xfff4d0, toneMapped: false }), 2.52, 1.1, z, car, 16); h.rotation.z = Math.PI / 2; }
  const hl = new THREE.SpotLight(0xfff0d0, 120, 30, 0.5, 0.5, 1.2); hl.position.set(2.6, 1.2, 0); hl.target.position.set(12, 0, 0); car.add(hl, hl.target); }

// ================================================================ CAFE: a table, a cup, a puddle that un-spills
const cafe = new THREE.Group(); cafe.position.x = CX; scene.add(cafe);
makeRoom({ w: 8, d: 7, h: 8, floor: TEX.wood(7, 30, [5, 4]), wall: TEX.wallpaper('#5a3a2a', 'rgba(255,230,200,.1)', 3, [4, 2]), ceil: 0x2a2018, parent: cafe });
const cafeL = new THREE.PointLight(0xffd8a8, 36, 18, 1.3); cafeL.position.set(CX, 6.6, 0); scene.add(cafeL);
PROPS.table(0, -1.0, { w: 3.6, d: 2.4, h: 2.4, mat: std(0xe8e0d0, 0.4), parent: cafe });
const cup = HELD.cup(); cup.position.set(CX + 1.1, 2.7, -1.3); scene.add(cup);
const puddle = new THREE.Mesh(new THREE.CircleGeometry(1, 24), std(0x3a1a08, 0.15)); puddle.rotation.x = -Math.PI / 2; puddle.position.set(CX + 0.9, 2.495, -1.1); scene.add(puddle);
PROPS.chair(-1.2, 0.6, Math.PI, { parent: cafe });

// ================================================================ CASINO: green felt, chips that come back
const cas = new THREE.Group(); cas.position.x = KX; scene.add(cas);
makeRoom({ w: 9, d: 8, h: 8, floor: TEX.carpet('#4a0a14', '#c8a040', [1, 1]), wall: TEX.wallpaper('#3a0a1a', 'rgba(255,200,80,.15)', 8, [4, 2]), ceil: 0x1a0a0a, parent: cas });
const casL = new THREE.SpotLight(0xffe8c0, 220, 20, 0.7, 0.5, 1.2); casL.position.set(KX, 7.6, 0); casL.target.position.set(KX, 0, -0.6); scene.add(casL, casL.target);
rbox(6, 0.3, 3.4, 0.4, std(0x0a5a2a, 0.9), 0, 2.4, -0.8, cas); rbox(6.3, 2.3, 3.7, 0.4, std(0x3a1a0a, 0.5), 0, 1.15, -0.8, cas);
const chipCols = [0xc82020, 0x2050c8, 0x101010, 0xe8e8e8];
function chips(n, x, z) { const g = new THREE.Group(); g.position.set(x, 2.58, z); cas.add(g); for (let i = 0; i < n; i++) { const s = Math.floor(i / 10), k = i % 10; const c = cyl(0.22, 0.22, 0.06, std(chipCols[s % 4], 0.4), (s % 4) * 0.5 - 0.75, k * 0.065, Math.floor(s / 4) * 0.5, g, 16); } return g; }
const myChips = chips(20, -0.8, 0.0), bigWin = chips(80, -0.6, -0.4);
const cards = [0, 1].map(i => { const m = plane(0.5, 0.7, new THREE.MeshStandardMaterial({ roughness: 0.5, map: canvasTex(100, 140, (c, w, h) => { c.fillStyle = '#fff'; c.fillRect(0, 0, w, h); c.fillStyle = '#c82020'; c.font = 'bold 54px DejaVu Sans'; c.fillText(i ? 'A' : 'K', 20, 80); c.font = '40px DejaVu Sans'; c.fillText('♥', 50, 125); }, [1, 1]) }), 0.4 + i * 0.6, 2.57, -1.2, 0, cas); m.rotation.x = -Math.PI / 2; return m; });

// ================================================================ HIGHWAY: the end of the loop
const hw = new THREE.Group(); hw.position.x = HX; scene.add(hw);
plane(40, 200, new THREE.MeshStandardMaterial({ map: TEX.concrete('#2a2a2e', 13, [6, 30]), roughness: 0.85 }), 0, 0, -60, 0, hw).rotation.x = -Math.PI / 2;
for (let i = 0; i < 30; i++) for (const x of [-4, 4]) plane(0.25, 2.4, std(0xe8e0c0, 0.6), x, 0.02, 10 - i * 6, 0, hw).rotation.x = -Math.PI / 2;
const truck = new THREE.Group(); hw.add(truck);
for (const z of [6, -14, -34]) for (const x of [-9, 9]) { cyl(0.12, 0.16, 9, std(0x2a2a2e, 0.4, 0.7), x, 4.5, z, hw, 10); const l = new THREE.PointLight(0xffb070, 30, 18, 1.4); l.position.set(x * 0.8, 8.6, z); hw.add(l); }
{ rbox(5, 6, 6, 0.3, std(0xd8d8d0, 0.5, 0.3), 0, 3.6, 0, truck); rbox(5.2, 1.4, 0.4, 0.1, std(0x888888, 0.3, 0.8), 0, 1.2, 3.1, truck);
  for (const x of [-1.8, 1.8]) { const h = cyl(0.45, 0.45, 0.2, new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false }), x, 1.9, 3.05, truck, 20); h.rotation.x = Math.PI / 2; }
  const hl = new THREE.SpotLight(0xffffff, 600, 80, 0.45, 0.4, 1.2); hl.position.set(0, 2, 3.2); hl.target.position.set(0, 0, 40); truck.add(hl, hl.target); }
const glare = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, depthTest: false, toneMapped: false })); glare.position.z = -0.9; glare.renderOrder = 998; camera.add(glare);

// ================================================================ cast: Ethan, and the copies he left behind
const outfit = { top: 'cobalt', legs: 'khaki', hat: { type: 'beanie', color: 'orange' }, glasses: 'square', glassesColor: '#1a1a1a', shoe: '#e8e6e0' };
const ethan = makeChar('ethan', { face: 'ethan', ...outfit, watch: true, seed: 180 });
const lead = makeChar('lead', { face: 'lead', ...outfit, seed: 181 });
const c1 = makeChar('c1', { face: 'c1', ...outfit, seed: 182 });
const c2 = makeChar('c2', { face: 'c2', ...outfit, seed: 183 });
const crowd = Array.from({ length: 14 }, (_, i) => makeChar('crowd', { face: 'crowd', ...outfit, glasses: i % 3 ? 'square' : false, hat: i % 4 === 3 ? false : outfit.hat, seed: 190 + i }));
const COPIES_ALL = [lead, c1, c2, ...crowd];
// the purple hand; blood and coffee on the copies' clothes
lead.handR.traverse(o => { if (o.isMesh) o.material = std(0x6a3a8a, 0.6); }); lead.elbowR.traverse(o => { if (o.isMesh && o !== lead.elbowR) o.material = std(0x6a3a8a, 0.6); });
const stain = (c, col, x, y) => { const m = plane(0.6, 0.8, std(col, 0.9), x, y, 0.62, 0, c.torso); m.rotation.z = 0.4; };
COPIES_ALL.forEach((c, i) => { stain(c, i % 2 ? 0x6a0a0a : 0x3a1a08, (i % 3 - 1) * 0.3, 0.3 + (i % 2) * 0.4); c.root.rotation.z = 0; });
const device = new THREE.Group();
{ rbox(0.55, 0.22, 0.8, 0.06, std(0x5a5e64, 0.3, 0.7), 0, 0, 0, device); const b = cyl(0.14, 0.14, 0.1, new THREE.MeshStandardMaterial({ color: 0xff2020, emissive: 0xff1010, emissiveIntensity: 1.6 }), 0, 0.14, 0.12, device, 20);
  plane(0.36, 0.16, new THREE.MeshBasicMaterial({ toneMapped: false, map: canvasTex(128, 56, (c, w, h) => { c.fillStyle = '#081008'; c.fillRect(0, 0, w, h); c.fillStyle = '#40ff60'; c.font = 'bold 34px DejaVu Sans Mono'; c.fillText('-1:00', 12, 42); }, [1, 1]) }), 0, 0.115, -0.2, 0, device).rotation.x = -Math.PI / 2; }
scene.add(device);
const pHand = new THREE.Group(); scene.add(pHand);
{ const sk = std(0x6a3a8a, 0.6); box(2.6, 0.42, 0.42, std(0x2050c8, 0.8), 1.7, 0, 0, pHand); box(0.5, 0.42, 0.5, sk, 0.15, 0, 0, pHand); for (let i = 0; i < 4; i++) box(0.3, 0.1, 0.1, sk, -0.22, -0.08, -0.18 + i * 0.12, pHand); }

// ================================================================ blocking
function bend(c, k) { c.torso.rotation.x = 0.85 * k; c.hips.position.y -= 0.3 * k; c.kneeL.rotation.x = c.kneeR.rotation.x = 0.6 * k; c.thighL.rotation.x = c.thighR.rotation.x = -0.5 * k; }
function place(c, x, z, yaw, y = 0) { c.root.position.set(x, y, z); c.root.rotation.y = yaw; }
function holdDevice(c) { if (device.parent !== c.handR) { c.handR.add(device); device.position.set(0, -0.2, 0.25); device.rotation.set(-0.9, 0, 0); } }
function pressPose(c, t, tp) { reach(c, 'R', 0.6, 0.2); reach(c, 'L', 0.55, 0.25); const k = Math.max(0, 1 - Math.abs(t - tp) / 0.2); c.armL.rotation.x -= 0.15 * k; }
const DEV_GROUND = V(SX + 0.6, 0.32, -4.6);
const RING = COPIES_ALL.map((c, i) => { if (i === 0) return V(SX + 1.6, 0.3, -3.4); if (i < 3) return V(SX - 1.6 + (i - 1) * 3.2, 0.3, -6.6); const a = Math.PI * (0.15 + 0.7 * (i - 3) / 13); return V(SX + Math.cos(a) * 6.5 * (i % 2 ? 1 : 1.25), 0.3, -4.8 - Math.sin(a) * 4.5 + (i % 2) * 6); });

function update(t) {
  const sg = seg(t);
  pHand.visible = false;
  for (const c of [ethan, ...COPIES_ALL]) { stand(c); c.root.visible = false; c.root.rotation.x = 0; }
  // ---- the undo overlay
  const rwk = Math.max(...UNDOS.map(u => t > u && t < u + 0.75 ? Math.sin((t - u) / 0.75 * Math.PI) : 0));
  rw.material.opacity = 0.35 * rwk; rwLabel.material.opacity = rwk; rw.position.y = ((t * 2.3) % 0.2);
  night.intensity = sg === 'hwy' ? 0.5 : 0.55;
  // ---- WALK: the hand sets the device down; Ethan picks it up
  if (sg === 'walk') {
    const hk = t < 1.1 ? smooth(clamp((t - 0.1) / 0.6)) : 1 - smooth(clamp((t - 1.15) / 0.35));
    pHand.visible = true; pHand.position.copy(DEV_GROUND).add(V(0.35 + 3.4 * (1 - hk), 0.5 + 0.4 * (1 - hk) - (t < 1.1 ? 0.25 * smooth(clamp((t - 0.6) / 0.4)) : 0), 0.05));
    if (t < 1.1) { if (device.parent !== scene) scene.add(device); device.position.copy(pHand.position).add(V(-0.1, -0.3, 0)); device.rotation.set(0, 0.5, 0); }
    else if (t < PICK + 0.3) { if (device.parent !== scene) scene.add(device);
const pHand = new THREE.Group(); scene.add(pHand);
{ const sk = std(0x6a3a8a, 0.6); box(2.6, 0.42, 0.42, std(0x2050c8, 0.8), 1.7, 0, 0, pHand); box(0.5, 0.42, 0.5, sk, 0.15, 0, 0, pHand); for (let i = 0; i < 4; i++) box(0.3, 0.1, 0.1, sk, -0.22, -0.08, -0.18 + i * 0.12, pHand); } device.position.copy(DEV_GROUND); device.rotation.set(0, 0.5, 0); }
    ethan.root.visible = t > 1.2;
    walkPath(ethan, t, 1.2, PICK - 0.2, [V(SX - 6, 0.3, -4.4), V(SX - 0.4, 0.3, -4.6)], { speed: 5 });
    if (t > PICK - 0.2) { place(ethan, SX - 0.4, -4.6, Math.PI / 2, 0.3); const k = kf(t, [[PICK - 0.2, 0], [PICK + 0.2, 1], [PICK + 0.6, 0]]); bend(ethan, k); reach(ethan, 'R', 0.9 * k, -0.9); if (t > PICK + 0.3) holdDevice(ethan); }
    lookAt(ethan, DEV_GROUND, 0.9);
  } else holdDevice(ethan);
  // ---- CAFE: knocks the cup, the puddle spreads, undo
  const spill = t < UNDO1 ? smooth(clamp((t - SPILL) / 0.8)) : t < UNDO1 + 0.7 ? 1 - smooth((t - UNDO1) / 0.7) : 0;
  cup.rotation.z = Math.PI / 2 * (t < UNDO1 ? smooth(clamp((t - SPILL) / 0.25)) : t < UNDO1 + 0.7 ? 1 - smooth(clamp((t - UNDO1) / 0.5)) : 0);
  cup.position.y = 2.7 - 0.08 * Math.sin(cup.rotation.z); puddle.scale.setScalar(Math.max(0.001, spill * 1.0)); puddle.visible = spill > 0.01;
  if (sg === 'cafe') {
    ethan.root.visible = true; place(ethan, CX - 1.2, 0.8, Math.PI); sit(ethan, 1.3);
    const knock = kf(t, [[SPILL - 0.3, 0], [SPILL, 1], [SPILL + 0.4, 0.2]]); reach(ethan, 'L', 0.5 + 0.4 * knock, 0.0); ethan.armL.rotation.z = -0.6 * knock;
    if (t > UNDO1 - 0.6) pressPose(ethan, t, UNDO1);
    lookAt(ethan, t < UNDO1 - 0.6 ? cup.position : t < UNDO1 + 0.9 ? V(CX - 1.2, 3.8, 0.0) : V(CX + 1.1, 2.7, -1.3), 0.8);
    setExpr(ethan, kf(t, [[SPILL, 0], [SPILL + 0.3, 0.7], [UNDO1 + 0.8, 0.9], [CUE.L0 + 1.5, 0.4]]), 0);
  }
  // ---- CASINO: loses, undo, wins
  myChips.visible = t < LOSE + 0.2 || (t > UNDO2 + 0.4 && t < WIN); myChips.position.z = t < UNDO2 ? -2.4 * smooth(clamp((t - LOSE) / 0.6)) : 0;
  bigWin.visible = t > WIN; bigWin.position.z = -0.4 + (t > WIN ? 0.4 * (1 - smooth(clamp((t - WIN) / 0.5))) : 0);
  if (sg === 'casino') {
    ethan.root.visible = true; place(ethan, KX - 0.6, 1.6, Math.PI); sit(ethan, 1.6);
    if (t > UNDO2 - 0.5 && t < UNDO2 + 0.6) pressPose(ethan, t, UNDO2); else { reach(ethan, 'L', 0.5, 0); }
    if (t > WIN) { ethan.armL.rotation.x = -2.6; ethan.armR.rotation.x = -2.2; }
    lookAt(ethan, V(KX - 0.6, 2.6, -0.8), 0.8);
    setExpr(ethan, t < UNDO2 ? kf(t, [[LOSE, 0], [LOSE + 0.4, 0.8]]) : 0.3, t > WIN ? 0.3 : 0);
  }
  // ---- STREET: steps into the road, the car, undo
  const carX = t < UNDO3 ? lerp(-26, -3.2, clamp((t - CAR0) / 0.9)) : t < UNDO3 + 0.7 ? lerp(-3.2, -26, smooth(clamp((t - UNDO3) / 0.7))) : lerp(-26, 30, clamp((t - UNDO3 - 1.0) / 1.4));
  car.position.set(carX, 0, t < UNDO3 + 0.7 ? 2.4 : 6.0); car.visible = sg === 'street' && t < COPIES + 0.5;
  if (sg === 'street') {
    ethan.root.visible = true;
    const fwdPath = [V(SX, 0.3, -3.0), V(SX, 0, 2.4)];
    if (t < UNDO3) { walkPath(ethan, t, ROADT, CAR0 + 0.4, fwdPath, { speed: 5 }); if (t > CAR0 + 0.4) place(ethan, SX, 2.4, -Math.PI / 2); }
    else if (t < UNDO3 + 0.7) { const k = smooth((t - UNDO3) / 0.7); ethan.root.position.copy(fwdPath[1]).lerp(fwdPath[0], k); ethan.root.rotation.y = Math.PI; walk(ethan, t, -1); }
    else place(ethan, SX, -3.0, 0, 0.3);
    if (t > UNDO3 - 0.5 && t < UNDO3 + 0.4) pressPose(ethan, t, UNDO3);
    lookAt(ethan, t < UNDO3 + 0.7 ? V(SX + carX, 1.5, 2.4) : t < COPIES ? V(SX + carX, 1.5, 6) : V(SX, 4, 6), 0.8);
    setExpr(ethan, t < UNDO3 + 0.7 ? kf(t, [[CAR0, 0], [CAR0 + 0.5, 1]]) : t < C1 + 0.4 ? 0.2 : 1, 0);
    // ---- the copies: behind him, one, two... then a crowd; the one in front has the purple hand
    if (t > C1) { c1.root.visible = true; place(c1, SX - 1.6, -6.6, 0, 0.3); }
    if (t > C2) { c2.root.visible = true; place(c2, SX + 1.6, -6.6, 0, 0.3); c2.root.rotation.z = 0.08; }
    if (t > CROWD) crowd.forEach((c, i) => { const ti = CROWD + i * 0.12; c.root.visible = t > ti; const p = RING[i + 3]; place(c, p.x, p.z, yawTo(p, ethan.root.position), 0.3); c.root.position.y = p.z > -2 ? 0 : 0.3; walk(c, t + i, 0.3 * clamp(1 - (t - ti) / 1.2)); lookAt(c, hp(ethan), 0.7); setExpr(c, 0.6, 0.3); blink(c, t, 20 + i); });
    if (t > CROWD + 0.8) { lead.root.visible = true; const p = V(SX + 1.2, 0.3, -1.4); walkPath(lead, t, CROWD + 0.8, CUE.L2 - 0.2, [V(SX + 3.2, 0.3, -5.4), p], { speed: 3 }); if (t > CUE.L2 - 0.2) place(lead, p.x, p.z, yawTo(p, ethan.root.position), 0.3); }
    if (t > COPIES) { place(ethan, SX, -3.0, t < CROWD ? Math.PI * 0.85 : yawTo(V(SX, 0, -3), V(SX + 1.2, 0, -1.4)), 0.3); if (t < C1 + 0.8) ethan.root.rotation.y = 0; }
    for (const c of [c1, c2]) { lookAt(c, hp(ethan), 0.8); setExpr(c, 0.5, 0.4); }
    if (t > PRESS - 0.6) { device.parent !== lead.handR && (lead.handR.add(device), device.position.set(0, -0.2, 0.25), device.rotation.set(-0.9, 0, 0)); pressPose(lead, t, PRESS); }
    else if (t > CUE.L4 + 1.5) { reach(lead, 'R', 0.7 * smooth(clamp((t - CUE.L4 - 1.5) / 0.6)), 0.1); }
    if (t > CROWD) lookAt(ethan, hp(lead), 0.85); else if (t > C1 + 0.6) lookAt(ethan, hp(c1), 0.85);
    if (t > CUE.L4 + 2.0 && t < PRESS - 0.6) { reach(ethan, 'R', 0.6, 0.0); }   // he offers it, or it is taken
    lookAt(lead, hp(ethan), 0.85); setExpr(lead, 0.2, 0.6);
  }
  // ---- HIGHWAY
  if (sg === 'hwy') {
    ethan.root.visible = true; place(ethan, HX, 0, Math.PI); lookAt(ethan, V(HX, 3, -40), 0.6);
    const k = clamp((t - HWY) / (BLACK - HWY)); truck.position.set(0, 0, -90 + 82 * Math.pow(k, 1.6)); setExpr(ethan, 1, 0);
    if (t > HWY + 1.4) ethan.root.rotation.y = lerp(Math.PI, Math.PI * 2, smooth(clamp((t - HWY - 1.4) / 0.6)));
    glare.material.opacity = 0.85 * Math.pow(k, 4);
  } else glare.material.opacity = 0;
  for (const [c, s] of [[ethan, 1], [lead, 2], [c1, 3], [c2, 4]]) { blink(c, t, s); speakAll(c, t, CUE); }
}

// ================================================================ trailer edit
const EDIT = [
  { d: 2.0, s: 0.2, c: () => cam(V(SX + 0.2, 1.6, -1.2), V(SX + 0.3, 1.4, -1.6), V(SX + 1.0, 0.6, -4.6), null, 50, 44, 0.004) },               // HOOK: a purple hand, a device
  { d: 1.0, s: PICK - 0.3, c: () => cam(V(SX - 3.6, 4.0, 1.4), V(SX - 3.3, 3.9, 1.0), V(SX - 0.2, 1.6, -4.6), null, 54, 52, 0.004) },        // he picks it up
  { d: 1.6, s: SPILL - 0.4, whoosh: 0, c: () => cam(V(CX + 1.6, 4.4, -4.4), V(CX + 1.5, 4.3, -4.0), V(CX + 0.0, 2.8, -0.2), null, 52, 48, 0.004) },   // the spill
  { d: 1.2, s: UNDO1 - 0.2, c: () => cam(V(CX + 3.8, 4.4, -2.2), V(CX + 3.5, 4.3, -2.0), V(CX + 1.0, 2.6, -1.2), null, 48, 44, 0.004) },       // it flows back
  { d: 2.8, s: CUE.L0 - 0.3, c: () => faceCam(ethan, 3.0, 2.6, { side: 0.4, fov: 50, tgtUp: -0.3 }) },                                       // L0
  { d: 1.0, s: LOSE - 0.1, whoosh: 0, c: () => cam(V(KX + 1.8, 5.2, -4.4), V(KX + 1.7, 5.1, -4.1), V(KX - 0.4, 2.8, 0.4), null, 52, 50, 0.004) },   // lost
  { d: 0.9, s: UNDO2 - 0.1, c: () => cam(V(KX + 1.2, 4.6, -3.6), V(KX + 1.1, 4.5, -3.3), V(KX - 0.5, 3.0, 0.6), null, 50, 46, 0.004) },     // undo
  { d: 1.2, s: WIN - 0.1, c: () => faceCam(ethan, 3.2, 2.8, { side: -0.4, fov: 52, tgtUp: -0.5 }) },                                         // win
  { d: 1.0, s: CAR0 + 0.1, whoosh: 0, c: () => cam(V(SX + 7.0, 4.0, 11.0), V(SX + 6.6, 3.8, 10.4), V(SX - 2.0, 2.0, 2.4), null, 56, 52, 0.02) },   // the car
  { d: 1.4, s: UNDO3 - 0.2, c: () => faceCam(ethan, 2.6, 2.4, { side: 0.4, fov: 52, tgtUp: -0.4 }) },                                         // undo
  { d: 1.2, s: UNDO3 + 1.0, c: () => cam(V(SX - 3.4, 3.4, 9.0), V(SX - 3.2, 3.4, 8.6), V(SX - 0.6, 2.4, 0.0), null, 56, 54, 0.006) },       // it passes him by
  { d: 1.6, s: C1 - 0.2, c: () => cam(V(SX + 5.0, 4.4, 1.6), V(SX + 4.6, 4.3, 1.2), V(SX - 0.6, 3.6, -5.4), null, 52, 46, 0.004) },        // behind him: a hurt man with his face
  { d: 4.0, s: CUE.L1 - 0.2, c: () => faceCam(c1, 3.2, 2.4, { side: 0.4, fov: 50, tgtUp: -0.3 }) },                                           // L1
  { d: 2.4, s: CROWD + 0.2, c: () => cam(V(SX + 2.6, 10.4, 6.4), V(SX + 2.4, 9.6, 5.4), V(SX + 0.6, 1.6, -4.2), null, 60, 56, 0.004) },            // dozens of him
  { d: 2.0, s: CUE.L2 - 0.1, c: () => faceCam(lead, 2.2, 2.0, { side: 1.3, fov: 50, tgtUp: -0.3 }) },                                        // L2
  { d: 0.9, s: CUE.L3 - 0.1, c: () => faceCam(ethan, 2.2, 2.0, { side: -1.3, fov: 50, tgtUp: -0.3 }) },                                       // "Why?"
  { d: 4.2, s: CUE.L4 - 0.1, c: () => faceCam(lead, 2.4, 2.0, { side: 1.3, fov: 50, tgtUp: -0.3 }) },                                        // L4
  { d: 1.2, s: PRESS - 0.6, c: () => cam(V(SX + 0.6, 22, -0.4), V(SX + 0.6, 17, -0.9), V(SX + 0.6, 0, -2.4), null, 56, 50, 0.004) },   // the purple hand presses
  { d: 3.1, s: HWY + 0.1, whoosh: 0, c: () => cam(V(HX + 3.4, 5.0, 9.0), V(HX + 2.8, 4.8, 8.0), V(HX, 2.6, -30), null, 56, 52, 0.02) },     // the highway, the headlights
  { d: 1.8, s: BLACK, black: true, c: () => cam(V(HX, 3, 5), V(HX, 3, 5), V(HX, 3, -20), null, 50) },
];
const SFX = [
  { type: 'click', t: DROP + 0.5, gain: -6 }, { type: 'steps', t: 1.2, d: 1.0, every: 0.4, gain: -12 },
  { type: 'glitch', t: UNDO1, d: 0.7, gain: -4 }, { type: 'glitch', t: UNDO2, d: 0.7, gain: -4 }, { type: 'glitch', t: UNDO3, d: 0.7, gain: -4 }, { type: 'glitch', t: PRESS, d: 0.7, gain: 0 },
  { type: 'click', t: UNDO1 - 0.05, gain: -2 }, { type: 'click', t: UNDO2 - 0.05, gain: -2 }, { type: 'click', t: UNDO3 - 0.05, gain: -2 }, { type: 'click', t: PRESS - 0.05, gain: 0 },
  { type: 'crowd', t: WIN, d: 1.2, gain: -8 }, { type: 'engine', t: CAR0 - 0.2, d: 1.0, gain: -2 }, { type: 'horn', t: CAR0 + 0.5, d: 0.5, gain: -6 }, { type: 'engine', t: UNDO3 + 1.0, d: 1.4, gain: -8 },
  { type: 'drone', t: C1, d: PRESS - C1, f: 40, gain: -10 }, { type: 'steps', t: CROWD, d: 2, every: 0.15, gain: -12 },
  { type: 'engine', t: HWY, d: BLACK - HWY, gain: 0 }, { type: 'horn', t: BLACK - 1.0, d: 2.4, gain: 4 },
];
const SPEAKER = { ethan: 'ETHAN', lead: 'COPY' };
run({ CUE, SPEAKER, EDIT, update, REVEAL, SFX, KEY: 31,
  HOOK: { text: 'This button undoes<br>the last minute.<br><b>Never press it.</b>', until: 2.4 }, TAG: 'DARK FICTION · EP 18' });
