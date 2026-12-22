// DARK FICTION — Episode 9: THE ELEVATOR
// An elevator jolts to a stop. The display reads "CAPACITY: 1 PERSON". Two people inside: a man and a
// pregnant woman. "The sensor's broken." "And what if it isn't?" He checks her pulse: nothing. His own:
// nothing. "Then who?" Her belly moves once. "Him." The doors are forced open: a crushed car, two bodies,
// flashlights. "We've got a live one! The baby's alive!" Their ghosts watch, hand in hand. The display: 1 -> 0.
// Rewind clues: the mirror is cracked from the first frame, blood drips from the ceiling, the coffee doesn't steam.
import {
  THREE, scene, camera, renderer, V, UP, P, cam, faceCam, kf, smooth, clamp, lerp, noise, rng, yawTo,
  makeRoom, TEX, PROPS, HELD, std, box, rbox, cyl, plane, canvasTex, makeChar, hold, stand, sit, walk, lie,
  walkPath, blink, setExpr, speakAll, hp, fwd, lookAt, reach, dust, beam, run,
} from 'engine';

const CUE = { L1: 3.0, L2: 7.4, L3: 15.2, L4: 20.0, L5: 24.4 };
const JOLT = 0.5, PULSE1 = 9.4, PULSE2 = 12.2, KICK = 18.4, WRECK = 21.6, BABY = 28.2, GHOST = 30.6, ZERO = 34.0, REVEAL = 21.6;
renderer.toneMappingExposure = 1.4;

// ================================================================ the elevator car
const EL = new THREE.Group(); scene.add(EL);
const steel = new THREE.MeshStandardMaterial({ map: TEX.brushed ? TEX.brushed('#9aa0a6') : null, color: 0x9aa0a6, roughness: 0.32, metalness: 0.85 });
makeRoom({ w: 5.4, d: 4.2, h: 8.6, floor: TEX.tiles('#2a2a2c', '#232325', 64, [3, 3]), wall: TEX.plaster('#8a8c88', 31), ceil: 0x2a2a2a, skirting: 0x555555, parent: EL });
for (const x of [-5.35, 5.35]) for (let i = 0; i < 3; i++) box(0.04, 7.6, 2.2, steel, x, 4.0, -2.4 + i * 2.4, EL);
box(10.6, 0.12, 0.25, std(0xc8b070, 0.3, 0.9), 0, 3.0, -4.05, EL);   // handrail
EL.add(new THREE.HemisphereLight(0xfff4e0, 0x202020, 0.45));
const panelL = new THREE.PointLight(0xfff0d8, 26, 14, 1.4); panelL.position.set(0, 7.6, 0); panelL.castShadow = true; EL.add(panelL);
const ceilGlow = plane(6, 2.4, new THREE.MeshBasicMaterial({ color: 0xfff2dc, toneMapped: false }), 0, 8.55, 0, 0, EL); ceilGlow.rotation.x = Math.PI / 2;
// the cracked mirror on the back wall
const mirror = plane(7.4, 5.2, new THREE.MeshStandardMaterial({ roughness: 0.25, metalness: 0.15, color: 0xffffff, map: canvasTex(512, 360, (c, w, h) => {
  c.fillStyle = '#a8b4c0'; c.fillRect(0, 0, w, h); const g = c.createLinearGradient(0, 0, w, h); g.addColorStop(0, 'rgba(255,255,255,.25)'); g.addColorStop(1, 'rgba(0,0,0,.2)'); c.fillStyle = g; c.fillRect(0, 0, w, h);
  const r = rng(12); const cx = w * 0.68, cy = h * 0.35; c.strokeStyle = 'rgba(30,34,40,.9)'; c.lineWidth = 2.5;
  for (let k = 0; k < 11; k++) { let x = cx, y = cy, a = k / 11 * Math.PI * 2; c.beginPath(); c.moveTo(x, y); for (let i = 0; i < 14; i++) { a += (r() - 0.5) * 0.5; x += Math.cos(a) * 16; y += Math.sin(a) * 16; c.lineTo(x, y); } c.stroke(); }
  for (let ring = 1; ring < 4; ring++) { c.beginPath(); for (let k = 0; k <= 11; k++) { const a = k / 11 * Math.PI * 2; c.lineTo(cx + Math.cos(a) * ring * 34 * (0.8 + r() * 0.4), cy + Math.sin(a) * ring * 34 * (0.8 + r() * 0.4)); } c.stroke(); }
}, [1, 1]) }), 0, 4.8, -3.95, 0, EL);
// the doors (front, +z) and the display above them
const doorM = std(0xa8aeb4, 0.3, 0.85);
const doorL = box(5.2, 7.8, 0.2, doorM, -2.6, 3.9, 4.12, EL), doorR = box(5.2, 7.8, 0.2, doorM, 2.6, 3.9, 4.12, EL);
const disp = PROPS.screen(2.4, 0.9, 0, 8.05, 4.0, Math.PI, EL, 512);
let dispKey = '';
function drawDisp(t) {
  const n = t >= ZERO ? '0' : '1', fl = (t > ZERO - 0.8 && t < ZERO) ? (Math.floor(t * 14) % 2 ? 'x' : '') : '';
  const key = n + fl + (t > JOLT + 0.2 ? 'r' : 'g'); if (key === dispKey) return; dispKey = key;
  disp.draw((c, w, h) => {
    c.fillStyle = '#050505'; c.fillRect(0, 0, w, h); if (fl) return;
    c.fillStyle = t > JOLT + 0.2 ? '#ff3030' : '#7aff9a'; c.textAlign = 'center';
    c.font = 'bold 54px DejaVu Sans Mono'; c.fillText('CAPACITY: ' + n, w / 2, 86);
    c.font = 'bold 40px DejaVu Sans Mono'; c.fillText(n === '1' ? 'PERSON' : 'PERSONS', w / 2, 150);
  });
}
// blood seeping from the ceiling seam (the clue)
const drops = []; for (let i = 0; i < 3; i++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.035, 8, 6), std(0x6a0408, 0.1, 0.2)); d.scale.y = 1.6; EL.add(d); drops.push(d); }
{ const st = new THREE.Mesh(new THREE.CircleGeometry(0.5, 16), std(0x4a0408, 0.2)); st.rotation.x = Math.PI / 2; st.position.set(3.1, 8.54, -2.6); EL.add(st);
  const pud = new THREE.Mesh(new THREE.CircleGeometry(0.35, 16), std(0x4a0408, 0.1, 0.2)); pud.rotation.x = -Math.PI / 2; pud.position.set(3.1, 0.03, -2.6); EL.add(pud); }

// ================================================================ the wreck (the shaft bottom), at x=40
const WR = new THREE.Group(); WR.position.x = 40; scene.add(WR);
WR.add(new THREE.HemisphereLight(0x8090b0, 0x181818, 0.7));
const wfill = new THREE.PointLight(0xa8b8e0, 90, 24, 1.3); wfill.position.set(3, 8, 5); WR.add(wfill);
const wfill2 = new THREE.PointLight(0xffd8b0, 18, 14, 1.4); wfill2.position.set(-3, 5, -1); WR.add(wfill2);
const rub = std(0x4a4a48, 0.9);
const wfloor = box(9.6, 0.4, 7.6, std(0x2a2a2c, 0.8), 0, 0.2, 0, WR); wfloor.rotation.z = 0.08;
box(0.3, 6.0, 7.6, std(0x7a7e82, 0.4, 0.8), -4.7, 2.6, 0, WR).rotation.z = 0.22;
box(0.3, 5.2, 7.6, std(0x7a7e82, 0.4, 0.8), 4.6, 2.2, 0, WR).rotation.z = -0.3;
const slab = box(6, 0.4, 3, std(0x6a6a6c, 0.6, 0.5), 2.6, 1.2, -3.4, WR); slab.rotation.set(0.5, 0.3, -0.5);
{ const r = rng(44); for (let i = 0; i < 26; i++) { const s = 0.3 + r() * 0.9; const b = box(s, s * 0.7, s, rub, (r() - 0.5) * 8.6, 0.5 + r() * 0.5, (r() - 0.5) * 6.4, WR); b.rotation.set(r() * 3, r() * 3, r() * 3); } }
for (let i = 0; i < 0; i++) { const c = cyl(0.04, 0.04, 6, std(0x222222, 0.4, 0.8), -2 + i * 1.3, 5.6, -1 + i * 0.4, WR, 6); c.rotation.set(0.4 * i, 0, 0.6 - i * 0.3); }
// the forced-open doors (front, the rescuers stand outside)
const wDoorL = box(2.0, 7.8, 0.2, doorM, -5.2, 3.9, 4.4, WR); wDoorL.rotation.y = 0.9;
const wDoorR = box(2.0, 7.8, 0.2, doorM, 5.2, 3.9, 4.4, WR); wDoorR.rotation.y = -0.9;
const wdisp = PROPS.screen(2.4, 0.9, 0, 7.0, 3.7, Math.PI, WR, 512);
const smoke = new THREE.Group();

// ================================================================ cast
const woman = makeChar('woman', { face: 'woman', top: 'sky', legs: 'navy', scarf: 'magenta', earrings: '#d4af37', hat: { type: 'beanie', color: 'mustard' }, shoe: '#3a2a20', seed: 90 });
const man = makeChar('man', { face: 'man', top: 'white', legs: 'charcoal', suit: 'emerald', tie: 'crimson', glasses: true, glassesColor: '#2a2a2a', watch: true, shoe: '#111111', seed: 91 });
const wbody = makeChar('wbody', { face: 'woman', top: 'sky', legs: 'navy', scarf: 'magenta', hat: { type: 'beanie', color: 'mustard' }, seed: 90 });
const mbody = makeChar('mbody', { face: 'man', top: 'white', legs: 'charcoal', suit: 'emerald', tie: 'crimson', glasses: true, glassesColor: '#2a2a2a', seed: 91 });
const res1 = makeChar('res1', { face: 'res1', top: 'orange', legs: 'navy', hat: { type: 'helmet', color: 'red' }, gloves: true, badge: true, shoe: '#111111', seed: 92 });
const res2 = makeChar('res2', { face: 'res2', top: 'orange', legs: 'navy', hat: { type: 'helmet', color: 'mustard' }, gloves: true, shoe: '#111111', seed: 93 });
// the pregnant belly
const belly = rbox(1.6, 1.15, 0.7, 0.3, woman.torso.children[0].material, 0, 0.62, 0.62, woman.torso);
rbox(1.6, 1.15, 0.7, 0.3, wbody.torso.children[0].material, 0, 0.62, 0.62, wbody.torso);
// coffee, no steam
hold(woman, 'R', HELD.cup(0xd8452a)).position.set(0, -0.12, 0.2);
hold(man, 'L', HELD.cup(0xf2efe8)).position.set(0, -0.12, 0.2);
// flashlights, and the baby in a blanket
const fl1 = hold(res2, 'R', HELD.flashlight()); fl1.position.set(0, -0.1, 0.3);
const fl2 = HELD.flashlight(); WR.add(fl2); fl2.position.set(-1.0, 7.0, 7.0); fl2.lookAt(V(40, 0.8, -0.4)); fl2.userData.light.intensity = 90;
const baby = new THREE.Group(); hold(res1, 'R', baby); baby.position.set(-0.9, 0.1, 0.5);
rbox(1.3, 0.75, 0.75, 0.3, std(0xf2c8d8, 0.9), 0, 0, 0, baby); rbox(0.5, 0.5, 0.5, 0.18, std(0xe8b898, 0.6), 0.55, 0.12, 0.05, baby);
const ghosts = [woman, man];
const MAN_AT = V(-2.3, 0, -1.2), WOMAN_AT = V(2.3, 0, -1.2);

// ================================================================ blocking
function update(t) {
  for (const c of [woman, man, wbody, mbody, res1, res2]) { stand(c); c.root.visible = false; c.root.rotation.x = 0; }
  drawDisp(t);
  const inside = t < WRECK;
  EL.visible = inside; WR.visible = !inside; smoke.visible = !inside;
  // the jolt, and a faint sway
  const jolt = t > JOLT && t < JOLT + 0.7 ? Math.sin((t - JOLT) * 40) * 0.12 * (1 - (t - JOLT) / 0.7) : 0;
  EL.position.y = jolt;
  panelL.intensity = 26 * (t > JOLT && t < JOLT + 0.5 ? (Math.sin(t * 60) > 0 ? 0.3 : 1) : 1) * (t > 12 && t < 12.2 ? 0.4 : 1);
  drops.forEach((d, i) => { const k = ((t * 0.55 + i / 3) % 1); d.position.set(3.1, 8.5 - k * 8.5, -2.6); d.visible = inside; });
  if (inside) {
    for (const [c, p, ry] of [[man, MAN_AT, 0.0], [woman, WOMAN_AT, 0.0]]) { c.root.visible = true; c.root.position.copy(p); c.root.rotation.y = ry; c.root.position.y = jolt; }
    // she holds her belly with the left hand, coffee in the right
    woman.armL.rotation.x = -0.7; woman.armL.rotation.z = -0.55; woman.elbowL.rotation.x = -0.9;
    woman.armR.rotation.x = -0.7; woman.elbowR.rotation.x = -0.9; woman.armR.rotation.z = -0.1;
    man.armL.rotation.x = -0.6; man.elbowL.rotation.x = -0.9;
    // they look at the display, then at each other
    const up = V(0, 8.05, 4.0);
    const look = t < 2.6 ? up : null;
    if (look) { lookAt(man, look, 0.9); lookAt(woman, look, 0.9); }
    else { lookAt(man, hp(woman), 0.8); lookAt(woman, hp(man), 0.8); }
    // he takes her wrist
    const p1 = kf(t, [[PULSE1, 0], [PULSE1 + 0.6, 1], [PULSE2 - 0.4, 1], [PULSE2, 0]]);
    if (p1 > 0) {
      man.root.rotation.y = 0.5 * p1; man.armR.rotation.x = -1.1 * p1; man.armR.rotation.z = 0.35 * p1; man.elbowR.rotation.x = -0.4 * p1;
      woman.root.rotation.y = -0.4 * p1; woman.armL.rotation.x = lerp(-0.7, -1.0, p1); woman.armL.rotation.z = lerp(-0.55, -0.15, p1); woman.elbowL.rotation.x = lerp(-0.9, -0.3, p1);
      lookAt(man, man.handR.getWorldPosition(new THREE.Vector3()), 0.8 * p1);
    }
    // his own wrist
    const p2 = kf(t, [[PULSE2, 0], [PULSE2 + 0.5, 1], [14.6, 1], [15.0, 0.3]]);
    if (p2 > 0) {
      man.armL.rotation.x = lerp(-0.6, -1.2, p2); man.armL.rotation.z = lerp(0, 0.5, p2); man.elbowL.rotation.x = lerp(-0.9, -1.3, p2);
      man.armR.rotation.x = -1.1 * p2; man.armR.rotation.z = -0.55 * p2; man.elbowR.rotation.x = -1.1 * p2;
      lookAt(man, man.handL.getWorldPosition(new THREE.Vector3()), 0.9 * p2);
    }
    // she looks down at her belly; it moves once
    const down = kf(t, [[16.4, 0], [17.0, 1], [19.8, 1], [20.4, 0.4]]);
    if (down > 0) { woman.neck.rotation.x += 0.55 * down; woman.neck.rotation.y *= 1 - down; }
    const kick = Math.max(0, Math.sin(clamp((t - KICK) / 0.35) * Math.PI));
    belly.scale.set(1 + 0.04 * kick, 1 + 0.06 * kick, 1 + 0.25 * kick); belly.position.x = 0.12 * kick;
    setExpr(man, kf(t, [[0, 0.2], [JOLT, 0.5], [9, 0.3], [11, 0.9], [15, 1], [20, 0.8]]), 0);
    setExpr(woman, kf(t, [[0, 0.3], [JOLT, 0.7], [10, 0.7], [12, 1], [18.4, 1], [19.2, 0.75]]), 0);
    for (const c of ghosts) c.face.tint.setRGB(1, 1, 1);
  } else {
    // the wreck: bodies under the slab, rescuers at the doors, the ghosts at the back
    wbody.root.visible = mbody.root.visible = true;
    wbody.root.position.set(41.6, 0.9, -0.2); wbody.root.rotation.y = 1.9; lie(wbody, 0.95); wbody.armL.rotation.x = -0.4; wbody.armL.rotation.z = -0.9;
    mbody.root.position.set(38.0, 0.9, 0.2); mbody.root.rotation.y = -1.6; lie(mbody, 0.95); mbody.armR.rotation.x = -2.0; mbody.armR.rotation.z = 0.8; mbody.neck.rotation.y = 0.6;
    for (const b of [wbody, mbody]) { b.face.tint.setRGB(0.7, 0.72, 0.78); b.lids.forEach(l => l.scale.y = 1); setExpr(b, 0.2, 0); }
    res1.root.visible = res2.root.visible = true;
    const enter = smooth(clamp((t - WRECK - 0.2) / 1.6));
    res1.root.position.set(43.2, 0.4, lerp(6.0, 1.8, enter)); res1.root.rotation.y = Math.PI + 0.6;
    res2.root.position.set(36.6, 0.4, lerp(7.2, 3.0, enter)); res2.root.rotation.y = Math.PI - 0.6;
    res2.armR.rotation.x = -1.4; res2.elbowR.rotation.x = -0.2;
    lookAt(res2, V(39, 1.0, 0), 0.8); res2.root.rotation.y = yawTo(res2.root.position, V(39, 0, 0));
    // she pulls the baby from the wreck and lifts it
    const lift = kf(t, [[BABY - 0.6, 0], [BABY + 0.6, 1], [40, 1]]);
    baby.visible = t > BABY - 0.6;
    if (t < BABY - 0.4) { const talk = t > 24.0 ? 1 : 0; res1.torso.rotation.x = (0.5 - 0.35 * talk) * smooth(clamp((t - WRECK - 1.6) / 0.8)); reach(res1, 'R', 0.9); reach(res1, 'L', 0.9); lookAt(res1, talk ? V(38.0, 5.0, 4.0) : V(41.4, 1.2, 0.6), 0.9); }
    else { res1.torso.rotation.x = 0.5 * (1 - lift); res1.armR.rotation.x = res1.armL.rotation.x = lerp(-0.8, -1.15, lift); res1.elbowR.rotation.x = res1.elbowL.rotation.x = -0.9; res1.armR.rotation.z = 0.35; res1.armL.rotation.z = -0.35; lookAt(res1, V(38.5, 4, 8), 0.6 * lift); }
    setExpr(res1, 0.7, 0); setExpr(res2, 0.6, 0);
    // the ghosts, hand in hand, pale, behind the wreck
    if (t > GHOST - 0.2) {
      for (const [c, x] of [[man, 39.0], [woman, 40.9]]) { c.root.visible = true; c.root.position.set(x, 0.4, -2.6); c.root.rotation.y = 0; c.face.tint.setRGB(0.75, 0.85, 1.0); }
      man.armR.rotation.z = 0.32; woman.armL.rotation.z = -0.32; man.armR.rotation.x = woman.armL.rotation.x = -0.2;
      woman.armR.rotation.x = -0.4; woman.armR.rotation.z = -0.5; woman.elbowR.rotation.x = -0.9;
      lookAt(man, V(40.9, 4, 4), 0.6); lookAt(woman, V(40.9, 4, 4), 0.6);
      setExpr(man, 0.5, 0); setExpr(woman, 0.6, 0);
    }
    const wk = t >= ZERO ? '0' : '1';
    if (wdisp.userData.k !== wk) { wdisp.userData.k = wk; wdisp.draw((c, w, h) => { c.fillStyle = '#050505'; c.fillRect(0, 0, w, h); c.fillStyle = '#ff3030'; c.textAlign = 'center'; c.font = 'bold 54px DejaVu Sans Mono'; c.fillText('CAPACITY: ' + wk, w / 2, 86); c.font = 'bold 40px DejaVu Sans Mono'; c.fillText(wk === '1' ? 'PERSON' : 'PERSONS', w / 2, 150); }); }
    fl2.userData.light.intensity = 90 + 20 * Math.sin(t * 5.3) * Math.sin(t * 2.1);
  }
  for (const [c, s] of [[man, 3], [woman, 5], [res1, 7], [res2, 9]]) { blink(c, t, s); speakAll(c, t, CUE); }
  doorL.position.x = -2.6; doorR.position.x = 2.6;
}
wdisp.userData = wdisp.userData || {};

// ================================================================ trailer edit
const EDIT = [
  { d: 2.4, s: JOLT - 0.2, c: () => cam(V(0, 5.2, -1.6), V(0, 5.6, -0.6), V(0, 8.05, 4.0), null, 40, 32, 0.03) },                                            // HOOK: the jolt, CAPACITY: 1
  { d: 1.6, s: 2.7, c: () => cam(V(0.4, 7.6, 3.6), V(0.3, 7.4, 3.3), V(0, 3.4, -1.4), null, 70, 66, 0.01) },                                                     // two of them
  { d: 2.8, s: CUE.L1, c: () => faceCam(man, 3.6, 3.2, { side: 0.9, fov: 54, tgtUp: -0.3 }) },                                                                 // L1
  { d: 1.6, s: 6.9, c: () => faceCam(woman, 3.6, 3.1, { side: -0.9, fov: 54, tgtUp: -0.4 }) },                                                                 // L2
  { d: 1.0, s: 8.6, c: () => cam(V(2.4, 6.0, -1.0), V(2.5, 6.1, -1.3), V(3.1, 7.6, -2.6), null, 46, 40, 0.01) },                                              // blood from the ceiling seam
  { d: 2.6, s: PULSE1 + 0.3, c: () => cam(V(0, 6.0, 3.9), V(0, 5.9, 3.6), V(0, 3.8, -1.2), null, 70, 66, 0.01) },                                              // her pulse: nothing
  { d: 2.2, s: PULSE2 + 0.6, c: () => faceCam(man, 5.0, 4.4, { side: 1.4, fov: 56, tgtUp: -1.3 }) },                                                           // his own: nothing
  { d: 1.2, s: 14.8, c: () => cam(V(0, 5.2, 3.9), V(0, 5.2, 3.7), V(0, 4.4, -1.2), null, 64, 62, 0.005) },                                                     // they look at each other
  { d: 1.2, s: CUE.L3 - 0.1, c: () => faceCam(man, 3.0, 2.8, { side: 0.6, fov: 52, tgtUp: -0.3 }) },                                                          // L3
  { d: 1.6, s: 16.6, c: () => cam(V(0, 6.8, 2.6), V(0, 6.7, 2.2), V(0, 5.4, -4.18), null, 50, 46, 0.005) },                                                   // the cracked mirror (clue)
  { d: 1.8, s: KICK - 0.6, c: () => { const p = belly.getWorldPosition(new THREE.Vector3()); return cam(p.clone().add(V(-0.4, 1.0, 3.8)), p.clone().add(V(-0.35, 0.9, 3.4)), p.clone().add(V(0, 0.6, 0)), null, 50, 46, 0.01); } },   // it moves
  { d: 1.8, s: CUE.L4 - 0.6, c: () => faceCam(woman, 2.9, 2.5, { side: -0.4, fov: 52, tgtUp: -0.3 }) },                                                       // L4: "Him."
  { d: 2.4, s: WRECK, whoosh: 0, c: () => cam(V(40, 7.6, 10.0), V(40, 7.2, 9.0), V(40, 1.6, -0.5), null, 60, 56, 0.03) },                                      // the doors forced open, flashlights
  { d: 1.6, s: WRECK + 2.4, c: () => cam(V(40.4, 7.0, 4.6), V(40.4, 6.6, 4.2), V(40, 0.8, 0), null, 56, 52, 0.02) },                                         // two bodies
  { d: 3.6, s: CUE.L5 - 0.1, c: () => { const h = hp(res1); return cam(h.clone().add(V(-3.6, 0.3, 0.4)), h.clone().add(V(-3.2, 0.3, 0.5)), h.clone().add(V(0, -0.4, 0)), null, 54, 50, 0.02); } },                                                          // L5
  { d: 2.2, s: BABY, c: () => { const p = baby.getWorldPosition(new THREE.Vector3()); return cam(p.clone().add(V(-4.0, 1.2, -3.6)), p.clone().add(V(-3.6, 1.1, -3.2)), p.clone().add(V(0, 0.8, 0)), null, 56, 52, 0.02); } },   // the baby
  { d: 3.2, s: GHOST, c: () => cam(V(40.0, 5.2, 4.2), V(40.0, 5.1, 3.4), V(40.0, 4.4, -2.6), null, 58, 52, 0.005) },                                           // the ghosts, hand in hand
  { d: 1.6, s: ZERO - 0.6, c: () => cam(V(40, 6.2, -0.6), V(40, 6.3, 0.0), V(40, 7.0, 3.7), null, 46, 40, 0.005) },                                              // CAPACITY: 0
  { d: 1.6, s: ZERO + 1.0, black: true, c: () => cam(V(40, 6.3, 0.0), V(40, 6.3, 0.05), V(40, 7.0, 3.7), null, 40) },
];
const SFX = [
  { type: 'thud', t: JOLT, gain: 2 }, { type: 'creak', t: JOLT + 0.1, d: 1.4, gain: -4 }, { type: 'hum', t: 0, d: WRECK, f: 55, gain: -12 },
  { type: 'buzz', t: JOLT + 0.15, d: 0.4, gain: -10 }, { type: 'tick', t: 8.6, d: 1.0, every: 0.33, gain: -12 },
  { type: 'whoosh', t: WRECK, gain: -2 }, { type: 'creak', t: WRECK + 0.1, d: 1.6, gain: 0 }, { type: 'drone', t: WRECK, d: 13, f: 38, gain: -10 },
  { type: 'static', t: WRECK + 0.4, d: 2.4, gain: -16 }, { type: 'beep', t: ZERO, gain: -6 },
];
const SPEAKER = { woman: 'CLAIRE', man: 'FRANK', res1: 'RESCUER' };
run({ CUE, SPEAKER, EDIT, update, REVEAL, SFX, KEY: 40,
  HOOK: { text: 'Capacity:<br><b>1 person.</b><br>There are two of us.', until: 2.4 }, TAG: 'DARK FICTION · EP 9' });
