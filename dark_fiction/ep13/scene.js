// DARK FICTION — Episode 13: THE MAN I SAVED
// A bridge at night. A young man stands outside the railing; on his phone a countdown: 00:30. Noah runs and grabs
// his arm. "Let go! If I don't jump, the one who holds me has to!" "Don't be stupid!" He pulls him back over.
// The crowd applauds. The countdown hits zero. Noah's phone buzzes in his pocket: a new countdown, 01:00.
// The applause stops. The whole crowd turns to Noah. Nobody moves. "I saved someone last week too."
// In the front row, a man who looks exactly like Jake stands calm, his phone empty. Noah looks at the railing: 00:09.
// Rewind clue: none of the people applauding ever ran to help. They all watched from a distance: they know the rule.
import {
  THREE, scene, camera, renderer, V, UP, P, cam, faceCam, kf, smooth, clamp, lerp, noise, rng, yawTo,
  makeRoom, TEX, PROPS, HELD, std, box, rbox, cyl, plane, canvasTex, makeChar, hold, stand, sit, walk, lie,
  walkPath, blink, setExpr, speakAll, hp, fwd, lookAt, reach, dust, beam, run,
} from 'engine';

const CUE = { L1: 6.7, L2: 10.1, L3: 25.0 };
const RUN = 4.3, GRAB = 6.3, PULL = 11.3, LAND = 12.6, ZERO = 14.0, BUZZ = 15.4, NEW = 16.4, SILENCE = 19.6, TWIN = 27.2, RAIL = 29.4, BLACK = 32.4, REVEAL = 16.4;
renderer.toneMappingExposure = 1.35;

// ================================================================ the bridge at night
scene.background = new THREE.Color(0x0a1020); scene.fog = new THREE.Fog(0x0a1020, 40, 160);
scene.add(new THREE.HemisphereLight(0x8aa0d0, 0x1a1a22, 0.75));
const moon = new THREE.DirectionalLight(0xb8c8f0, 1.1); moon.position.set(-20, 30, -30); moon.castShadow = true; moon.shadow.mapSize.set(2048, 2048);
Object.assign(moon.shadow.camera, { left: -20, right: 20, top: 20, bottom: -20, near: 1, far: 90 }); scene.add(moon, moon.target);
const deckM = new THREE.MeshStandardMaterial({ map: TEX.concrete('#5a5854', 6, [16, 2]), roughness: 0.9 });
const deck = box(120, 1.2, 13, deckM, 0, -0.6, 2.1); deck.receiveShadow = true;
box(120, 0.08, 0.3, std(0xe8d04a, 0.6), 0, 0.02, 5.6);                    // road line
box(120, 2.4, 0.6, std(0x4a4844, 0.9), 0, -1.8, -4.4);                      // edge beam
// railing at z=-3: posts + two rails
const railM = std(0x2a3a4a, 0.35, 0.7);
for (let x = -40; x <= 40; x += 2.2) box(0.18, 2.6, 0.18, railM, x, 1.3, -3.0);
box(84, 0.2, 0.26, railM, 0, 2.6, -3.0); box(84, 0.12, 0.16, railM, 0, 1.3, -3.0);
// lamps
for (const x of [-16, 0, 16]) { cyl(0.12, 0.16, 8, std(0x2a2a30, 0.4, 0.6), x + 4, 4, -2.6, scene, 8); const b = new THREE.Mesh(new THREE.SphereGeometry(0.35, 12, 8), new THREE.MeshBasicMaterial({ color: 0xffe0a8, toneMapped: false })); b.position.set(x + 4, 8.1, -2.6); scene.add(b);
  const l = new THREE.PointLight(0xffd8a0, 40, 22, 1.4); l.position.set(x + 4, 7.8, -2.4); scene.add(l); }
// river far below, city across
const water = new THREE.Mesh(new THREE.PlaneGeometry(600, 400), new THREE.MeshStandardMaterial({ color: 0x0a1628, roughness: 0.15, metalness: 0.6 })); water.rotation.x = -Math.PI / 2; water.position.y = -40; scene.add(water);
{ const r = rng(13), win = canvasTex(64, 128, (c, w, h) => { c.fillStyle = '#0c1018'; c.fillRect(0, 0, w, h); for (let y = 4; y < h; y += 8) for (let x = 4; x < w; x += 8) if (r() > 0.55) { c.fillStyle = r() > 0.5 ? '#ffd890' : '#a8c8ff'; c.fillRect(x, y, 4, 5); } }, [1, 1]);
  for (let i = 0; i < 30; i++) { const h = 20 + r() * 60, w = 8 + r() * 10; const m = new THREE.MeshBasicMaterial({ map: win, color: 0x9a9aa0 }); box(w, h, 8, m, -150 + i * 10 + r() * 4, -40 + h / 2, -150 - r() * 30); } }

// ================================================================ phones with live countdowns
function timerPhone(frame = 0x111111) {
  const g = new THREE.Group(); rbox(0.5, 0.95, 0.08, 0.06, std(frame, 0.3, 0.5), 0, 0, 0, g);
  const cv = document.createElement('canvas'); cv.width = 128; cv.height = 256; const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace;
  plane(0.44, 0.86, new THREE.MeshBasicMaterial({ map: tx, toneMapped: false }), 0, 0, 0.045, 0, g);
  let last = null;
  g.userData.set = (txt, col = '#ff3040', sub = '') => {
    const key = txt + col + sub; if (key === last) return; last = key; const c = cv.getContext('2d');
    c.fillStyle = '#05060a'; c.fillRect(0, 0, 128, 256);
    if (txt) { c.fillStyle = col; c.font = 'bold 34px DejaVu Sans Mono'; c.textAlign = 'center'; c.fillText(txt, 64, 140); if (sub) { c.font = '13px DejaVu Sans'; c.fillStyle = '#9aa0b0'; c.fillText(sub, 64, 172); } }
    tx.needsUpdate = true;
  };
  g.userData.set('');
  return g;
}
const mmss = s => { s = Math.max(0, Math.ceil(s)); return `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`; };

// ================================================================ cast (vivid, each with accessories)
const hero = makeChar('hero', { face: 'hero', top: 'sky', legs: 'black', coat: 'crimson', hat: { type: 'cap', color: 'navy' }, watch: true, shoe: '#e8e6e0', seed: 130 });
const kid = makeChar('kid', { face: 'kid', top: 'mustard', legs: 'denim', hat: { type: 'hood', color: 'violet' }, scarf: 'orange', shoe: '#1a1a1a', seed: 131 });
const twin = makeChar('twin', { face: 'kid', top: 'lime', legs: 'khaki', hat: { type: 'hood', color: 'violet' }, watch: true, shoe: '#2a1a10', seed: 132 });
const crowd = [
  makeChar('c1', { face: 'c1', top: 'emerald', legs: 'navy', hat: { type: 'beanie', color: 'orange' }, seed: 133 }),
  makeChar('c2', { face: 'c2', top: 'magenta', legs: 'black', earrings: '#d4af37', glasses: 'square', glassesColor: '#1a1a1a', seed: 134 }),
  makeChar('c3', { face: 'c3', top: 'cobalt', legs: 'khaki', coat: 'khaki', hat: { type: 'fedora', color: 'black' }, seed: 135 }),
  makeChar('c4', { face: 'c4', top: 'teal', legs: 'denim', scarf: 'crimson', glasses: true, seed: 136 }),
  makeChar('c5', { face: 'c5', top: 'orange', legs: 'black', hat: { type: 'beanie', color: 'teal' }, seed: 137 }),
  makeChar('c6', { face: 'c6', top: 'violet', legs: 'navy', necklace: '#e8e8e8', hat: { type: 'cap', color: 'red' }, seed: 138 }),
];
const CROWD_AT = [V(-6.5, 0, 6.6), V(-3.8, 0, 7.6), V(-1.4, 0, 8.0), V(3.6, 0, 7.4), V(6.2, 0, 6.8), V(8.6, 0, 7.8)];
const TWIN_AT = V(1.2, 0, 5.6);
const kPhone = hold(kid, 'L', timerPhone()); kPhone.position.set(0, -0.1, 0.22); kPhone.rotation.set(-Math.PI / 2 + 0.3, Math.PI, Math.PI);
const hPhone = hold(hero, 'R', timerPhone(0x223344)); hPhone.position.set(0, -0.1, 0.22); hPhone.rotation.set(-Math.PI / 2 + 0.3, Math.PI, Math.PI);
const tPhone = hold(twin, 'R', timerPhone()); tPhone.position.set(0, -0.1, 0.22); tPhone.rotation.set(-Math.PI / 2 + 0.3, Math.PI, Math.PI);
const K0 = V(0, 0, -3.85), KSAFE = V(-3.0, 0, -0.6), H0 = V(16, 0, 2.6), HG = V(-0.9, 0, -1.3);

function phoneUp(c, side, k) { c['arm' + side].rotation.x = -1.25 * k; c['elbow' + side].rotation.x = -0.9 * k; c['arm' + side].rotation.z = (side === 'L' ? 0.35 : -0.35) * k; }

// ================================================================ blocking
function update(t) {
  for (const c of [hero, kid, twin, ...crowd]) stand(c);
  // ---- Jake: outside the railing, phone in hand
  const kidTime = 30 * (1 - t / ZERO);
  kPhone.userData.set(t < ZERO ? mmss(kidTime) : t < ZERO + 1.6 ? '00:00' : '', '#ff3040');
  if (t < PULL) {
    kid.root.position.copy(K0); kid.root.rotation.y = t < GRAB - 0.3 ? Math.PI : lerp(Math.PI, Math.PI * 2 - 0.5, smooth(clamp((t - GRAB + 0.3) / 0.6)));
    phoneUp(kid, 'L', t < GRAB ? 1 : 0.5);
    kid.armR.rotation.x = t < GRAB ? 0.55 : -1.2; kid.elbowR.rotation.x = t < GRAB ? -0.3 : -0.2;
    lookAt(kid, t < RUN + 1 ? kPhone.getWorldPosition(new THREE.Vector3()) : hp(hero), 0.7);
    kid.root.position.x += 0.04 * Math.sin(t * 9) * (t > GRAB ? 1 : 0.3);
  } else {
    // pulled back over the railing
    const k = smooth(clamp((t - PULL) / (LAND - PULL)));
    kid.root.position.copy(K0).lerp(KSAFE, k); kid.root.position.y = Math.sin(k * Math.PI) * 2.4; kid.root.rotation.y = lerp(Math.PI * 2 - 0.5, 0.4, k);
    kid.thighL.rotation.x = kid.thighR.rotation.x = -0.9 * Math.sin(k * Math.PI);
    phoneUp(kid, 'L', t > ZERO - 0.6 && t < ZERO + 1.6 ? 1 : 0.4);
    if (t > LAND) { lookAt(kid, t < ZERO + 1.6 ? kPhone.getWorldPosition(new THREE.Vector3()) : hp(hero), 0.7); kid.torso.rotation.x = 0.15; }
  }
  setExpr(kid, kf(t, [[0, 0.8], [GRAB, 1], [LAND, 0.9], [ZERO + 1, 0.6], [CUE.L3, 0.8]]), 0);
  // ---- Noah: runs in, grabs, pulls, then his phone
  hero.root.visible = true;
  if (t < RUN) { hero.root.position.copy(H0); hero.root.visible = t > RUN - 0.6; hero.root.rotation.y = -Math.PI / 2; }
  else if (t < GRAB) walkPath(hero, t, RUN, GRAB, [H0, V(6, 0, 0.6), HG], { speed: 10, amt: 1.4 });
  else { hero.root.position.copy(HG); hero.root.rotation.y = lerp((t < LAND ? yawTo(HG, kid.root.position) : lerp(yawTo(HG, KSAFE), 0.15, smooth(clamp((t - LAND - 0.6) / 0.8)))), yawTo(HG, V(-1.4, 0, -4)), smooth(clamp((t - RAIL) / 0.8))); }
  if (t > GRAB - 0.2 && t < LAND + 0.4) {
    const pull = kf(t, [[PULL - 0.2, 0], [LAND, 1]]);
    reach(hero, 'R', 1, -0.15 + 0.9 * pull); reach(hero, 'L', 0.9, -0.3 + 0.9 * pull);
    hero.torso.rotation.x = 0.25 - 0.45 * pull; lookAt(hero, hp(kid), 0.8);
  }
  hPhone.visible = t > BUZZ + 0.4;
  if (t > BUZZ + 0.3) {
    phoneUp(hero, 'R', smooth(clamp((t - BUZZ - 0.3) / 0.5)) * 1);
    hPhone.userData.set(t < NEW ? '' : mmss(60 - (t - NEW) * 3.6), '#ff3040');
    lookAt(hero, t > SILENCE + 0.4 && t < TWIN ? hp(crowd[2]) : t > RAIL ? V(-0.7, 2.4, -3.4) : hPhone.getWorldPosition(new THREE.Vector3()), 0.8);
    if (t > CUE.L3 - 0.4 && t < TWIN) lookAt(hero, hp(kid), 0.8);
    if (t > TWIN && t < RAIL) lookAt(hero, hp(twin), 0.8);
  }
  if (t > BUZZ && t < BUZZ + 0.5) hero.root.position.x += 0.03 * Math.sin(t * 80);
  setExpr(hero, kf(t, [[0, 0.5], [GRAB, 0.8], [LAND, 0.3], [BUZZ, 0.5], [NEW + 0.4, 1], [BLACK, 1]]), kf(t, [[GRAB, 0], [GRAB + 0.4, 0.6], [LAND, 0]]));
  // ---- the crowd: far back, watching; applause; then silence, every face on Noah
  crowd.forEach((c, i) => {
    c.root.position.copy(CROWD_AT[i]); c.root.rotation.y = yawTo(CROWD_AT[i], V(0, 0, -3));
    const clap = t > LAND && t < SILENCE ? 1 : 0;
    if (clap) { c.armL.rotation.x = c.armR.rotation.x = -1.2; c.elbowL.rotation.x = c.elbowR.rotation.x = -0.5; const s = Math.abs(Math.sin(t * 11 + i)); c.armL.rotation.z = 0.55 - 0.35 * s; c.armR.rotation.z = -0.55 + 0.35 * s; }
    lookAt(c, t > SILENCE - 0.2 + i * 0.12 ? hp(hero) : hp(kid), 0.85);
    setExpr(c, t > SILENCE ? 0.25 : 0.1, 0); blink(c, t, 20 + i);
  });
  // ---- the twin: front row, calm, phone empty
  twin.root.position.copy(TWIN_AT); twin.root.rotation.y = yawTo(TWIN_AT, HG);
  phoneUp(twin, 'R', 0.6); tPhone.userData.set('');
  if (t > LAND && t < SILENCE) { twin.armL.rotation.x = -1.2; twin.elbowL.rotation.x = -0.5; twin.armL.rotation.z = 0.4 - 0.3 * Math.abs(Math.sin(t * 11)); }
  lookAt(twin, hp(hero), 0.8); setExpr(twin, 0, 0); blink(twin, t, 40);
  for (const [c, s] of [[hero, 3], [kid, 5]]) { blink(c, t, s); speakAll(c, t, CUE); }
}

// ================================================================ trailer edit
const phoneShot = (ph, d0, d1, fa, fb) => () => { const p = ph.getWorldPosition(new THREE.Vector3()); const n = new THREE.Vector3(0, 0, 1).applyQuaternion(ph.getWorldQuaternion(new THREE.Quaternion())); return cam(p.clone().addScaledVector(n, d0).add(V(0, 0.05, 0)), p.clone().addScaledVector(n, d1), p, null, fa, fb, 0.004); };
const fwdOf = c => { const f = new THREE.Vector3(0, 0, 1).applyQuaternion(c.head.getWorldQuaternion(new THREE.Quaternion())); f.y = 0; return f.normalize(); };
const ots = (c, a, b, fa, fb) => () => { const h = hp(c), f = fwdOf(c), r = V(f.z, 0, -f.x); return cam(h.clone().addScaledVector(f, -a).addScaledVector(r, 1.5).add(V(0, 1.4, 0)), h.clone().addScaledVector(f, -b).addScaledVector(r, 1.4).add(V(0, 1.3, 0)), h.clone().addScaledVector(f, 1.0).add(V(0, -1.6, 0)), null, fa, fb, 0.004); };
const EDIT = [
  { d: 2.4, s: 0.1, c: phoneShot(kPhone, 1.6, 1.1, 40, 36) },                                                                                          // HOOK: 00:30
  { d: 1.9, s: 2.4, c: () => cam(V(9, 9, -12), V(8, 8.6, -11), V(0, 3, -2), null, 50, 48, 0.006) },                                                   // outside the railing; the crowd far back
  { d: 2.1, s: RUN, whoosh: 0, c: () => cam(V(-6, 4.4, 2.5), V(-5, 4.2, 2.0), hero.root.position.clone().add(V(0, 3.4, 0)), null, 52, 50, 0.03) },     // he runs
  { d: 0.9, s: GRAB - 0.3, c: () => { const p = kid.root.position.clone().add(V(0, 3.4, 0)); return cam(p.clone().add(V(4.6, 1.4, 0.4)), p.clone().add(V(4.0, 1.3, 0.3)), p.clone().add(V(-0.4, 0, 0.8)), null, 50, 46, 0.03); } },   // the grab
  { d: 3.4, s: CUE.L1 - 0.1, c: () => faceCam(kid, 1.9, 1.6, { side: -0.5, up: 0.2, fov: 66, tgtUp: -0.4 }) },                                                // L1
  { d: 1.2, s: CUE.L2 - 0.1, c: () => faceCam(hero, 1.9, 1.7, { side: 0.5, up: 0.2, fov: 66, tgtUp: -0.4 }) },                                               // L2
  { d: 1.4, s: PULL, c: () => cam(V(4.6, 5.4, 3.4), V(4.2, 5.2, 3.0), V(-1.4, 3.6, -1.8), null, 54, 52, 0.02) },                                          // over the railing
  { d: 1.4, s: LAND - 0.1, c: () => cam(V(1, 6, -1), V(1.2, 6.2, -0.6), V(0, 4, 7), null, 58, 56, 0.01) },                                            // applause
  { d: 1.4, s: ZERO - 0.5, c: phoneShot(kPhone, 1.4, 1.1, 40, 36) },                                                                                // 00:00
  { d: 1.6, s: BUZZ - 0.2, c: () => cam(V(1.4, 4.6, 2.2), V(1.1, 4.4, 1.6), V(-0.7, 3.4, -2.1), null, 54, 50, 0.01) },                             // buzz in his pocket
  { d: 2.2, s: NEW - 0.2, c: phoneShot(hPhone, 0.75, 0.6, 72, 64) },                                                                                  // 01:00
  { d: 1.6, s: 18.4, c: () => cam(V(1, 6, -1), V(1.1, 6.1, -0.8), V(0, 4, 7), null, 58, 56, 0.01) },                                                  // ...still clapping
  { d: 1.6, s: SILENCE, c: () => cam(V(1, 6, -1), V(0.8, 5.8, -0.2), V(0, 4.4, 7), null, 56, 50, 0.004) },                                             // silence: every head turns
  { d: 1.1, s: 21.2, c: () => faceCam(crowd[1], 3.0, 2.6, { fov: 46, tgtUp: -0.3 }) },
  { d: 1.0, s: 22.3, c: () => faceCam(crowd[3], 3.0, 2.6, { fov: 46, tgtUp: -0.3 }) },
  { d: 1.6, s: 23.3, c: () => faceCam(hero, 3.6, 3.0, { side: 0.8, fov: 52, tgtUp: -0.3 }) },
  { d: 2.2, s: CUE.L3 - 0.1, c: () => faceCam(kid, 3.6, 3.2, { side: 0.8, fov: 52, tgtUp: -0.3 }) },                                                // L3
  { d: 2.2, s: TWIN, c: () => faceCam(twin, 6.0, 3.4, { side: 0.2, fov: 52, tgtUp: -0.6 }) },                                                       // the twin, phone empty
  { d: 1.4, s: RAIL, c: () => cam(V(-2.0, 3.4, -6.0), V(-1.8, 3.6, -5.4), hp(hero).add(V(0, -0.6, 0)), null, 50, 46, 0.006) },                                // the railing
  { d: 1.6, s: 30.8, c: phoneShot(hPhone, 0.75, 0.6, 72, 64) },                                                                                     // 00:09
  { d: 1.8, s: BLACK, black: true, c: phoneShot(hPhone, 0.6, 0.58, 64, 64) },
];
const SFX = [
  { type: 'wind', t: 0, d: 34, gain: -10 }, { type: 'tick', t: 0.2, d: 2.2, every: 1.0, gain: -6 }, { type: 'steps', t: RUN, d: 2.0, every: 0.26, gain: -6 },
  { type: 'thud', t: GRAB, gain: -4 }, { type: 'thud', t: LAND, gain: -6 }, { type: 'applause', t: LAND + 0.1, d: SILENCE - LAND - 0.1, gain: -6 },
  { type: 'beep', t: ZERO, gain: -10 }, { type: 'buzz', t: BUZZ, d: 0.5, gain: -4 }, { type: 'buzz', t: BUZZ + 0.7, d: 0.4, gain: -6 },
  { type: 'drone', t: SILENCE, d: 14, f: 38, gain: -10 }, { type: 'tick', t: 30.8, d: 1.6, every: 0.5, gain: -6 },
];
const SPEAKER = { hero: 'NOAH', kid: 'JAKE' };
run({ CUE, SPEAKER, EDIT, update, REVEAL, SFX, KEY: 40,
  HOOK: { text: 'His phone says<br>he has <b>30 seconds.</b>', until: 2.4 }, TAG: 'DARK FICTION · EP 13' });
