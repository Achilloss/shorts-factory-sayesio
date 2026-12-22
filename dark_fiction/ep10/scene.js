// DARK FICTION — Episode 10: MY FATHER'S FUNERAL
// A coffin is lowered into a grave. The son's phone rings: "DAD". "Son! Don't let them bury it!" "Dad... you're
// dead." "No, son. Turn around." At the cemetery gate his father stands alive, phone at his ear, eyes red from
// crying, the mourners holding him. Through the coffin's glass window: the son's own face. His hands begin to
// fade. "Your phone is ringing inside the coffin. Can you hear it?" Cut: pitch dark, a phone lights a face. The
// son is inside the coffin, alive. Scratches on the lid. Battery: 1%. "Dad..." Shovels of earth from above.
// Rewind clues: nobody comforts the son, everyone hugs the father; the headstone carries the son's name.
import {
  THREE, scene, camera, renderer, V, UP, P, cam, faceCam, kf, smooth, clamp, lerp, noise, rng, yawTo,
  makeRoom, TEX, PROPS, HELD, std, box, rbox, cyl, plane, canvasTex, makeChar, hold, stand, sit, walk, lie,
  walkPath, blink, setExpr, speakAll, hp, fwd, lookAt, reach, dust, beam, run,
} from 'engine';

const CUE = { L1: 3.2, L2: 6.6, L3: 9.0, L4: 24.0, L5: 32.0 };
const RING = 0.3, EAR = 2.4, TURN = 12.0, BACK = 18.6, GLASS = 19.8, FADE = 22.0, DARK = 28.6, SHOVEL = 33.0, REVEAL = 13.4;
renderer.toneMappingExposure = 1.35;
const loader = new THREE.TextureLoader();
const FT = await loader.loadAsync('build/faces/son.png'); FT.colorSpace = THREE.SRGBColorSpace;

// ================================================================ the cemetery (overcast)
const CEM = new THREE.Group(); scene.add(CEM);
scene.fog = new THREE.Fog(0x9aa4ac, 18, 70);
CEM.add(new THREE.HemisphereLight(0xc8d0d8, 0x3a4030, 1.0));
const sun = new THREE.DirectionalLight(0xe8ecf0, 1.1); sun.position.set(-10, 24, 12); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -16, right: 16, top: 16, bottom: -16, near: 1, far: 70 }); CEM.add(sun, sun.target);
const skyM = new THREE.MeshBasicMaterial({ color: 0x9aa4ac, side: THREE.BackSide, fog: false }); CEM.add(new THREE.Mesh(new THREE.SphereGeometry(90, 24, 12), skyM));
const grassM = new THREE.MeshStandardMaterial({ map: TEX.grass(7, [6, 6]), roughness: 0.95, color: 0x8a9a7a });
const soilM = std(0x3a2a1c, 0.95);
// the ground, with the grave cut into it (hole: x -3.8..3.8, z -1.8..1.8, 6 deep)
const HX = 3.8, HZ = 1.8;
for (const [w, d, x, z] of [[120, 60, 0, -HZ - 30], [120, 60, 0, HZ + 30], [60 - HX, 2 * HZ, -HX - (60 - HX) / 2, 0], [60 - HX, 2 * HZ, HX + (60 - HX) / 2, 0]]) {
  const g = box(w, 6, d, [soilM, soilM, grassM, soilM, soilM, soilM], x, -3, z, CEM); g.receiveShadow = true;
}
box(2 * HX, 0.4, 2 * HZ, soilM, 0, -6, 0, CEM);
// the soil heap and the straps
for (let i = 0; i < 9; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(1.2 + (i % 3) * 0.4, 10, 6), soilM); m.position.set(-3 + i * 0.8, 0, -3.8 - (i % 2) * 0.6); m.scale.y = 0.5; CEM.add(m); }
// the headstone (the son's name)
const stone = new THREE.Group(); stone.position.set(-5.4, 0, 0); stone.rotation.y = Math.PI / 2; CEM.add(stone);
rbox(3.0, 4.2, 0.6, 0.3, std(0x8a8a88, 0.8), 0, 2.1, 0, stone);
plane(2.4, 2.4, new THREE.MeshStandardMaterial({ roughness: 0.8, transparent: true, map: canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#2a2a2a'; c.textAlign = 'center'; c.font = 'bold 34px DejaVu Serif'; c.fillText('OWEN', w / 2, 70); c.fillText('HART', w / 2, 112); c.font = '22px DejaVu Serif'; c.fillText('1998 – 2026', w / 2, 156); c.font = 'italic 18px DejaVu Serif'; c.fillText('beloved son', w / 2, 196); }, [1, 1]) }), 0, 2.4, 0.31, 0, stone);
// other graves, trees, the gate
{ const r = rng(5); for (let i = 0; i < 26; i++) { const x = -22 + (i % 9) * 5.4 + r() * 1.2, z = -8 - Math.floor(i / 9) * 6 + r(); const s = rbox(1.8, 2.4 + r() * 1.2, 0.4, 0.15, std(0x7a7a78 + Math.floor(r() * 3) * 0x080808, 0.85), x, 1.2, z, CEM); s.rotation.y = (r() - 0.5) * 0.3; } }
for (const [x, z] of [[-14, 8], [12, 6], [-20, 18], [18, 16], [-8, -20], [10, -24]]) { cyl(0.5, 0.6, 6, std(0x3a2a20, 0.9), x, 3, z, CEM, 8); const c = new THREE.Mesh(new THREE.SphereGeometry(3.4, 10, 8), std(0x2a3a2a, 0.9)); c.position.set(x, 8, z); c.castShadow = true; CEM.add(c); }
const GATE_Z = 24;
const iron = std(0x1a1a1c, 0.4, 0.7);
for (const x of [-4.5, 4.5]) rbox(1.0, 8, 1.0, 0.05, std(0x6a6a68, 0.8), x, 4, GATE_Z + 0.6, CEM);
for (let i = -14; i <= 14; i++) if (Math.abs(i) > 6 || Math.abs(i) < 0) cyl(0.06, 0.06, 6, iron, i * 0.65, 3, GATE_Z + 0.6, CEM, 6);
box(36, 0.2, 0.2, iron, 0, 5.8, GATE_Z + 0.6, CEM);

// ---------------------------------------------------------------- the coffin, with a glass window over the face
const coffin = new THREE.Group(); CEM.add(coffin);
const wood = std(0x5a2e18, 0.4, 0.1);
rbox(6.6, 1.5, 2.6, 0.12, wood, 0, 0.75, 0, coffin);
rbox(6.8, 0.2, 2.8, 0.08, std(0x6a3a20, 0.35, 0.1), 0, 1.55, 0, coffin);
for (const x of [-2.6, 0, 2.6]) for (const z of [-1.32, 1.32]) cyl(0.08, 0.08, 0.5, std(0xc8a850, 0.3, 0.9), x, 0.8, z, coffin, 8).rotation.x = Math.PI / 2;
plane(1.9, 1.6, new THREE.MeshStandardMaterial({ color: 0xf2eee6, roughness: 0.9 }), -2.1, 1.67, 0, 0, coffin).rotation.x = -Math.PI / 2;
const inFace = plane(1.1, 1.1, new THREE.MeshStandardMaterial({ map: FT, alphaTest: 0.5, roughness: 0.6, color: 0xc8ccd4 }), -2.1, 1.69, 0, 0, coffin);
inFace.rotation.set(-Math.PI / 2, 0, Math.PI / 2);
const glassTop = plane(1.9, 1.6, new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.05, transparent: true, opacity: 0.18, clearcoat: 1 }), -2.1, 1.72, 0, 0, coffin); glassTop.rotation.x = -Math.PI / 2;
box(2.0, 0.06, 0.08, std(0xc8a850, 0.3, 0.9), -2.1, 1.72, 0.82, coffin); box(2.0, 0.06, 0.08, std(0xc8a850, 0.3, 0.9), -2.1, 1.72, -0.82, coffin);

// the son's phone (in the cemetery) and its screen
function phoneTex(label, battery) { return canvasTex(128, 256, (c, w, h) => { const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#1a3a6a'); g.addColorStop(1, '#0a1428'); c.fillStyle = g; c.fillRect(0, 0, w, h); c.fillStyle = '#fff'; c.textAlign = 'center'; c.font = 'bold 30px DejaVu Sans'; c.fillText(label, w / 2, 96); c.font = '15px DejaVu Sans'; c.fillText('incoming call', w / 2, 122); c.fillStyle = '#3ad07a'; c.beginPath(); c.arc(w * 0.72, 210, 18, 0, 7); c.fill(); c.fillStyle = '#e04040'; c.beginPath(); c.arc(w * 0.28, 210, 18, 0, 7); c.fill(); c.fillStyle = battery < 5 ? '#ff4040' : '#fff'; c.font = 'bold 14px DejaVu Sans'; c.textAlign = 'right'; c.fillText(battery + '%', w - 8, 18); }, [1, 1]); }
function makePhone(battery) { const g = new THREE.Group(); rbox(0.5, 0.95, 0.08, 0.06, std(0x111111, 0.3, 0.5), 0, 0, 0, g); plane(0.44, 0.86, new THREE.MeshBasicMaterial({ map: phoneTex('DAD', battery), toneMapped: false }), 0, 0, 0.045, 0, g); return g; }

// ================================================================ the coffin interior (pitch dark), at x=60
const IN = new THREE.Group(); IN.position.x = 60; scene.add(IN);
const lining = std(0x6a6258, 0.95);
box(7.2, 0.3, 3.0, lining, -2.4, 0.15, 0, IN);
box(7.2, 2.6, 0.2, wood, -2.4, 1.3, -1.6, IN); box(7.2, 2.6, 0.2, wood, -2.4, 1.3, 1.6, IN); box(0.2, 2.6, 3.0, wood, -6.0, 1.3, 0, IN); box(0.2, 2.6, 3.0, wood, 1.2, 1.3, 0, IN);
const lid = plane(7.2, 3.0, new THREE.MeshStandardMaterial({ roughness: 0.9, map: canvasTex(512, 220, (c, w, h) => { c.fillStyle = '#7a7268'; c.fillRect(0, 0, w, h); const r = rng(31); c.strokeStyle = 'rgba(90,20,20,.8)'; c.lineCap = 'round'; for (let k = 0; k < 9; k++) { const x0 = 40 + r() * 160, y0 = 40 + r() * 140; for (let f = 0; f < 4; f++) { c.lineWidth = 2 + r() * 2; c.beginPath(); c.moveTo(x0 + f * 7, y0); c.lineTo(x0 + f * 7 + (r() - 0.5) * 10, y0 + 30 + r() * 30); c.stroke(); } } }, [1, 1]) }), -2.4, 2.55, 0, 0, IN);
lid.rotation.x = Math.PI / 2;
const darkPhone = makePhone(1); IN.add(darkPhone);
const glow = new THREE.PointLight(0x8ab0ff, 4, 4, 1.6); IN.add(glow);
IN.visible = false;

// ================================================================ cast
const son = makeChar('son', { face: 'son', top: 'white', legs: 'black', suit: 'charcoal', tie: 'black', scarf: false, glasses: true, glassesColor: '#2a2a2a', watch: true, shoe: '#111111', seed: 100 });
const dad = makeChar('dad', { face: 'dad', top: 'cream', legs: 'navy', coat: 'brown', hat: { type: 'fedora', color: 'black' }, scarf: 'crimson', shoe: '#2a1a10', seed: 101 });
const m1 = makeChar('m1', { face: 'm1', top: 'violet', legs: 'black', coat: 'black', hat: { type: 'veil', color: 'black' }, necklace: '#e8e8e8', seed: 102 });
const m2 = makeChar('m2', { face: 'm2', top: 'teal', legs: 'black', coat: 'navy', earrings: '#d4af37', seed: 103 });
const m3 = makeChar('m3', { face: 'm3', top: 'mustard', legs: 'charcoal', suit: 'black', glasses: true, seed: 104 });
const sonPhone = hold(son, 'R', makePhone(14)); sonPhone.position.set(0, -0.05, 0.3);
const dadPhone = hold(dad, 'R', HELD.phone()); dadPhone.position.set(0, -0.05, 0.25);
// fading hands
const handMats = [son.elbowL, son.elbowR].map(e => { const m = e.children[1].material.clone(); m.transparent = true; e.children[1].material = m; return m; });
const SON_AT = V(0.4, 0, 3.4), DAD_AT = V(0.2, 0, GATE_Z - 1.4);

// ================================================================ blocking
function update(t) {
  for (const c of [son, dad, m1, m2, m3]) { stand(c); c.root.visible = true; c.root.rotation.x = 0; }
  const dark = t >= DARK;
  CEM.visible = !dark; IN.visible = dark;
  scene.fog = dark ? null : scene.fog || new THREE.Fog(0x9aa4ac, 18, 70);
  // the coffin goes down
  const dn = smooth(clamp((t - 0) / 26));
  coffin.position.y = lerp(0.2, -4.4, dn);
  // ---- the son at the graveside
  son.root.position.copy(SON_AT);
  const turn = kf(t, [[TURN, 0], [TURN + 1.2, 1], [BACK, 1], [BACK + 1.0, 0]]);
  son.root.rotation.y = Math.PI + Math.PI * turn;
  // phone: looks at it while ringing, then to his ear
  const ear = kf(t, [[EAR, 0], [EAR + 0.6, 1], [DARK, 1]]);
  son.armR.rotation.x = lerp(-1.1, -2.45, ear); son.elbowR.rotation.x = lerp(-0.9, -1.75, ear); son.armR.rotation.z = lerp(0.25, -0.15, ear);
  sonPhone.rotation.set(lerp(0.4, 1.4, ear), lerp(0, -1.5, ear), 0);
  if (t < EAR + 0.4) lookAt(son, son.handR.getWorldPosition(new THREE.Vector3()), 0.8);
  else if (t < TURN) lookAt(son, V(-1.0, 0.6, 0), 0.7);
  else if (t < BACK) lookAt(son, hp(dad), 0.6);
  else lookAt(son, V(-2.1, coffin.position.y + 1.6, 0), 0.9);
  setExpr(son, kf(t, [[0, 0.5], [3.4, 0.85], [9, 0.6], [13.4, 1], [GLASS, 1], [FADE, 0.8]]), 0);
  const fade = smooth(clamp((t - FADE) / 4));
  handMats.forEach(m => m.opacity = 1 - 0.75 * fade);
  const raise = kf(t, [[FADE - 0.4, 0], [FADE + 0.4, 1], [DARK, 1]]); son.elbowL.rotation.x = -1.3 * raise; son.armL.rotation.x = -1.2 * raise; if (raise > 0 && t > FADE) lookAt(son, son.handL.getWorldPosition(new THREE.Vector3()), 0.9 * raise);
  // ---- the father at the gate, alive, with the mourners holding him
  dad.root.position.copy(DAD_AT); dad.root.rotation.y = Math.PI;
  dad.armR.rotation.x = -2.45; dad.elbowR.rotation.x = -1.75; dad.armR.rotation.z = -0.15;
  dadPhone.rotation.set(1.4, -1.5, 0);
  lookAt(dad, hp(son), 0.6); dad.neck.rotation.x += 0.15;
  dad.face.tint.setRGB(1.0, 0.9, 0.88);
  setExpr(dad, 1, 0);
  for (const [c, dx, dz, side] of [[m1, -2.2, 0.6, 'R'], [m2, 2.2, 0.8, 'L'], [m3, 0.4, 2.2, 'R']]) {
    c.root.position.set(DAD_AT.x + dx, 0, DAD_AT.z + dz); c.root.rotation.y = yawTo(c.root.position, DAD_AT);
    reach(c, side, 0.8, 0.2); lookAt(c, hp(dad), 0.6); setExpr(c, 0.8, 0);
  }
  m3.root.rotation.y += 0.4;
  if (dark) {
    // inside: he lies on his back, face lit by the phone
    for (const c of [dad, m1, m2, m3]) c.root.visible = false;
    son.root.position.set(60 + 0.6, 0.85, 0); son.root.rotation.y = Math.PI / 2; lie(son, 0.85);
    son.armR.rotation.x = -1.4; son.elbowR.rotation.x = -1.4; son.armR.rotation.z = 0.2; son.armL.rotation.x = -0.3; son.elbowL.rotation.x = 0;
    son.neck.rotation.set(0, 0, 0); handMats.forEach(m => m.opacity = 1);
    const hd = hp(son);
    darkPhone.position.copy(hd).add(V(1.0, 1.0, 0.1)).sub(IN.position); darkPhone.lookAt(hd.clone().add(V(0, 0, 0)).sub(IN.position).add(IN.position)); darkPhone.rotation.set(-1.0, 0, 0);
    darkPhone.position.set(hd.x - 60 + 1.3, 1.85, 0.1); darkPhone.rotation.set(Math.PI / 2 - 0.4, 0, Math.PI / 2);
    glow.position.set(hd.x - 60 + 1.0, 1.7, 0.1); glow.intensity = 2.6 + 0.4 * Math.sin(t * 2);
    setExpr(son, 1, 0); son.face.tint.setRGB(0.8, 0.86, 1.0);
  } else son.face.tint.setRGB(1, 1, 1);
  for (const [c, s] of [[son, 3], [dad, 6], [m1, 8], [m2, 9], [m3, 4]]) { blink(c, t, s); speakAll(c, t, CUE); }
}

// ================================================================ trailer edit
const EDIT = [
  { d: 2.4, s: RING, c: () => { const p = son.handR.getWorldPosition(new THREE.Vector3()); return cam(p.clone().add(V(-0.4, 0.9, -1.3)), p.clone().add(V(-0.35, 0.8, -1.1)), p, null, 40, 34, 0.01); } },   // HOOK: the phone rings: DAD
  { d: 1.4, s: 1.0, c: () => cam(V(7.0, 3.0, -5.0), V(6.6, 2.9, -4.6), V(0, 0.2, 0.6), null, 52, 50, 0.01) },                                                // the coffin going down
  { d: 2.8, s: CUE.L1 - 0.1, c: () => faceCam(son, 3.6, 3.2, { side: 0.9, fov: 54, tgtUp: -0.3 }) },                                                       // L1 (voice on the phone)
  { d: 1.8, s: CUE.L2 - 0.1, c: () => faceCam(son, 2.9, 2.6, { side: -0.6, fov: 50, tgtUp: -0.3 }) },                                                      // L2
  { d: 1.2, s: 8.2, c: () => cam(V(-2.2, 4.6, 4.0), V(-2.4, 4.4, 3.6), V(-2.1, coffin.position.y + 1.6, 0), null, 46, 44, 0.01) },                          // the window in the lid
  { d: 2.8, s: CUE.L3 - 0.1, c: () => faceCam(son, 3.2, 2.7, { side: 0.5, fov: 50, tgtUp: -0.3 }) },                                                       // L3
  { d: 1.4, s: TURN, c: () => cam(V(-6.5, 4.2, -3.0), V(-6.3, 4.0, -2.6), V(0.4, 3.2, 3.4), null, 54, 52, 0.01) },                                          // he turns (headstone in frame)
  { d: 2.2, s: 13.4, whoosh: 0, c: () => cam(V(0.6, 4.4, 5.4), V(0.5, 4.3, 7.0), DAD_AT.clone().add(V(0, 3.2, 0)), null, 38, 26, 0.01) },                    // his father at the gate, alive
  { d: 1.8, s: 15.6, c: () => faceCam(dad, 4.0, 3.4, { side: 0.6, fov: 50, tgtUp: -0.4 }) },                                                               // red eyes, the mourners hold him
  { d: 1.2, s: 17.4, c: () => faceCam(son, 3.0, 2.7, { side: -0.6, fov: 50, tgtUp: -0.3 }) },
  { d: 2.2, s: GLASS, c: () => { const p = new THREE.Vector3(-2.1, coffin.position.y + 1.66, 0); return cam(p.clone().add(V(0.3, 2.4, 0.4)), p.clone().add(V(0.2, 1.7, 0.3)), p, null, 46, 40, 0.005); } },   // his own face under the glass
  { d: 2.0, s: FADE + 0.6, c: () => { const p = son.handL.getWorldPosition(new THREE.Vector3()); return faceCam(son, 4.6, 4.0, { side: 0.9, fov: 56, tgtUp: -0.8 }); } },   // his hands fade
  { d: 4.4, s: CUE.L4 - 0.1, c: () => faceCam(dad, 3.4, 2.8, { side: -0.6, fov: 50, tgtUp: -0.4 }) },                                                      // L4
  { d: 0.6, s: DARK - 0.2, black: true, c: () => cam(V(0, 3, 8), V(0, 3, 8), V(0, 2, 0), null, 50) },
  { d: 2.8, s: DARK + 0.4, c: () => { const h = hp(son); return cam(h.clone().add(V(1.3, 1.65, 0)), h.clone().add(V(1.1, 1.55, 0)), h.clone().add(V(-0.1, 0, 0)), null, 52, 46, 0.005); } },   // pitch dark: his face in the phone light
  { d: 1.6, s: 31.0, c: () => { const p = darkPhone.getWorldPosition(new THREE.Vector3()); const h = hp(son); return cam(h.clone().add(V(0.5, 0.75, 0.2)), h.clone().add(V(0.55, 0.75, 0.18)), p, null, 44, 40, 0.005); } },   // 1%
  { d: 1.6, s: CUE.L5 - 0.2, c: () => { const h = hp(son); return cam(h.clone().add(V(1.0, 1.5, 0.15)), h.clone().add(V(0.9, 1.45, 0.12)), h.clone().add(V(-0.1, 0, 0)), null, 50, 46, 0.004); } },   // L5
  { d: 2.2, s: SHOVEL - 0.2, c: () => { const h = hp(son); return cam(h.clone().add(V(0.8, 0.3, 1.0)), h.clone().add(V(0.7, 0.35, 0.9)), V(60 - 2.6, 2.55, 0), null, 60, 56, 0.004); } },   // the scratches on the lid
  { d: 1.8, s: SHOVEL + 2.2, black: true, c: () => cam(V(58, 1.5, 1), V(58, 1.5, 1.01), V(58, 2.55, 0), null, 56) },
];
const SFX = [
  { type: 'wind', t: 0, d: DARK, gain: -12 }, { type: 'ring', t: RING, d: 2.0, gain: -8 }, { type: 'creak', t: 1.0, d: 2.0, gain: -14 },
  { type: 'whoosh', t: 13.4, gain: -4 }, { type: 'drone', t: 12, d: 16, f: 38, gain: -10 }, { type: 'ring', t: 24.6, d: 3.0, gain: -20 },
  { type: 'thud', t: DARK, gain: 0 }, { type: 'ring', t: DARK + 0.2, d: 2.0, gain: -14 },
  { type: 'shovel', t: SHOVEL }, { type: 'shovel', t: SHOVEL + 1.1, gain: -2 }, { type: 'shovel', t: SHOVEL + 2.2, gain: -4 }, { type: 'thud', t: SHOVEL + 2.3, gain: -10 },
];
const SPEAKER = { son: 'OWEN', dad: 'DAD' };
run({ CUE, SPEAKER, EDIT, update, REVEAL, SFX, KEY: 38,
  HOOK: { text: 'At my father\'s funeral,<br>my phone rang.<br><b>"DAD"</b>', until: 2.4 }, TAG: 'DARK FICTION · EP 10' });
