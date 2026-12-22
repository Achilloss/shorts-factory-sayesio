// DARK FICTION — Episode 14: SMILE FOR THE PHOTO
// An antique instant camera spits out a family photo: behind the family stands an old woman. In the second she
// is closer. In the third her hand is on the mother's shoulder. The father hurls the camera to the floor.
// "But that's Grandma." "Grandma died twenty years ago, sweetheart." "I know. She always stands behind you."
// The broken camera prints one last photo by itself: the old woman at the top of the stairs, her hands on the
// father's throat. On the back, handwriting: "My son pushed me down these stairs. 2006."
// He raises his head: his daughter stands at the very edge of the landing. "Grandma says it's your turn."
// Rewind clue: he never once goes near the stairs.
// The old woman exists only in the photos: she lives on render layer 1, which only the photo camera can see.
import {
  THREE, scene, camera, renderer, V, UP, P, cam, faceCam, kf, smooth, clamp, lerp, noise, rng, yawTo,
  makeRoom, TEX, PROPS, HELD, std, box, rbox, cyl, plane, canvasTex, makeChar, hold, stand, sit, walk, lie,
  walkPath, blink, setExpr, speakAll, hp, fwd, lookAt, reach, dust, beam, run,
} from 'engine';

const CUE = { L1: 15.0, L2: 16.6, L3: 19.6, L4: 33.6 };
const SNAP = [0.2, 4.6, 9.0, 22.6], THROW = 13.0, LAND = 13.9, FLIP = 27.2, LOOKUP = 30.2, BLACK = 36.0, REVEAL = 22.6;
renderer.toneMappingExposure = 1.4;

// ================================================================ the old house: living room + stairs + landing
makeRoom({ w: 9, d: 7, h: 14, floor: TEX.wood(3, 34, [6, 5]), wall: TEX.wallpaper('#6a3a4a', 'rgba(255,220,200,.16)', 5, [4, 3]), ceil: 0x1a1412, skirting: 0x2a1a10 });
scene.add(new THREE.HemisphereLight(0xffe8d0, 0x2a2018, 0.7));
const chand = new THREE.PointLight(0xffd8a8, 40, 22, 1.3); chand.position.set(0, 9.5, 0); chand.castShadow = true; scene.add(chand);
const flash = new THREE.PointLight(0xffffff, 0, 30, 1.2); flash.position.set(1.6, 4.4, 3.4); scene.add(flash);
const woodM = std(0x4a2a18, 0.55);
// landing along the back wall, open edge (no railing), and the stairs along the left wall
box(9.2, 0.5, 2.6, woodM, -4.4, 5.75, -5.7);
for (let i = 0; i < 12; i++) { const y = (i + 1) * 0.5; box(2.6, y, 0.52, woodM, -7.7, y / 2, 1.6 - i * 0.52 - 0.26); box(2.62, 0.06, 0.56, std(0x6a3a22, 0.4), -7.7, y + 0.03, 1.6 - i * 0.52 - 0.26); }
box(0.12, 6.2, 0.12, woodM, -6.4, 3.1, 1.4);
// furniture: sofa, side table, lamp, old frames
PROPS.sofa?.(0, -3.8, 0, { color: '#2a5a8a' });
PROPS.lamp(5.6, 5.2, -4.8, { color: 0xffc890, intensity: 10, dist: 12 });
box(1.4, 2.2, 1.4, woodM, 5.6, 1.1, -4.8);
for (let i = 0; i < 3; i++) { const g = new THREE.Group(); g.position.set(2.6 + i * 2.2, 8.6, -6.85); scene.add(g); box(1.4, 1.8, 0.08, std(0x6a4a20, 0.4, 0.4), 0, 0, 0, g); plane(1.1, 1.5, std([0x8a7a6a, 0x6a6a7a, 0x7a6a5a][i], 0.9), 0, 0, 0.05, 0, g); }

// ================================================================ the antique instant camera on a tripod
const CAMP = new THREE.Group(); CAMP.position.set(1.6, 0, 3.6); CAMP.rotation.y = Math.PI + 0.2; scene.add(CAMP);
const legs = new THREE.Group(); CAMP.add(legs);
for (let i = 0; i < 3; i++) { const l = cyl(0.05, 0.05, 4.2, std(0x3a2a1a, 0.5), 0, 2.0, 0, legs, 6); l.rotation.z = 0.18; l.rotation.y = i * 2.1; l.position.set(Math.sin(i * 2.1) * 0.35, 2.0, Math.cos(i * 2.1) * 0.35); }
const body = new THREE.Group(); body.position.y = 4.2; CAMP.add(body);
rbox(1.4, 1.0, 0.9, 0.08, std(0x5a3418, 0.45), 0, 0, 0, body);
cyl(0.32, 0.36, 0.5, std(0x111111, 0.3, 0.6), 0, 0.05, 0.6, body, 20).rotation.x = Math.PI / 2;
cyl(0.36, 0.36, 0.06, std(0xc8a040, 0.25, 0.9), 0, 0.05, 0.85, body, 20).rotation.x = Math.PI / 2;
const lens = new THREE.Mesh(new THREE.CircleGeometry(0.26, 20), new THREE.MeshStandardMaterial({ color: 0x0a1020, roughness: 0.05, metalness: 0.6 })); lens.position.set(0, 0.05, 0.87); body.add(lens);
box(0.3, 0.2, 0.2, std(0xc8a040, 0.25, 0.9), 0.4, 0.6, 0.2, body); box(1.0, 0.06, 0.1, std(0x0a0a0a), 0, -0.42, 0.46, body);   // flash + print slot
const crackM = new THREE.MeshBasicMaterial({ transparent: true, map: canvasTex(128, 128, (c, w, h) => { c.strokeStyle = 'rgba(220,230,255,.9)'; c.lineWidth = 2; for (let i = 0; i < 9; i++) { c.beginPath(); c.moveTo(64, 64); let x = 64, y = 64; for (let k = 0; k < 4; k++) { x += Math.cos(i * 0.7 + k) * 14; y += Math.sin(i * 0.7 + k * 0.6) * 14; c.lineTo(x, y); } c.stroke(); } }, [1, 1]) });
const crack = plane(0.5, 0.5, crackM, 0, 0.05, 0.875, 0, body); crack.visible = false;

// ================================================================ the photos: render targets from a camera at the lens
const RT = SNAP.map(() => { const r = new THREE.WebGLRenderTarget(512, 512, { samples: 4 }); return r; });
const photoCam = new THREE.PerspectiveCamera(46, 1, 0.1, 100); photoCam.layers.enable(1);
const noteTex = canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#efe6d2'; c.fillRect(0, 0, w, h); c.fillStyle = 'rgba(120,90,60,.15)'; for (let i = 0; i < 40; i++) c.fillRect(Math.random() * w, Math.random() * h, 3, 3);
  c.fillStyle = '#2a1a4a'; c.font = 'italic 25px DejaVu Serif'; c.textAlign = 'center'; ['My son', 'pushed me down', 'these stairs.'].forEach((l, i) => c.fillText(l, w / 2, 80 + i * 36)); c.font = 'italic bold 30px DejaVu Serif'; c.fillText('2006', w / 2, 210); }, [1, 1]);
function makePrint(i) {
  const g = new THREE.Group();
  plane(1.1, 1.3, new THREE.MeshBasicMaterial({ color: 0xf2ede2, side: THREE.FrontSide }), 0, 0, 0, 0, g);
  const img = plane(0.96, 0.96, new THREE.MeshBasicMaterial({ map: RT[i].texture, color: 0xf8e8d0, toneMapped: false }), 0, 0.1, 0.005, 0, g);
  plane(1.1, 1.3, new THREE.MeshBasicMaterial({ color: 0xefe6d2, map: i === 3 ? noteTex : null }), 0, 0, -0.005, Math.PI, g);
  return g;
}
// ejecting prints (slide out of the slot) and the print in the father's hand
const ejects = SNAP.map((_, i) => { const p = makePrint(i); p.scale.setScalar(0.85); body.add(p); p.visible = false; return p; });
const held = SNAP.map((_, i) => { const p = makePrint(i); p.visible = false; return p; });

// ================================================================ cast
const dad = makeChar('dad', { face: 'dad', top: 'white', legs: 'navy', vest: 'teal', tie: 'mustard', glasses: 'square', glassesColor: '#1a1a1a', watch: true, shoe: '#2a1a10', seed: 140 });
const mom = makeChar('mom', { face: 'mom', top: 'crimson', legs: 'black', necklace: '#d4af37', earrings: '#d4af37', hat: { type: 'headband', color: 'cream' }, shoe: '#1a1a1a', seed: 141 });
const girl = makeChar('girl', { face: 'girl', top: 'lime', legs: 'pink', hat: { type: 'headband', color: 'magenta' }, necklace: '#e8e8e8', child: true, shoe: '#e84a8a', seed: 142 });
const gran = makeChar('gran', { face: 'gran', top: 'violet', legs: 'black', coat: 'black', scarf: 'cream', necklace: '#e8e8e8', glasses: true, glassesColor: '#c8a040', shoe: '#1a1a1a', seed: 143 });
gran.root.traverse(o => o.layers.set(1));
held.forEach((p, i) => { hold(dad, 'R', p); p.position.set(0, -0.1, 0.55); p.rotation.set(-1.25, Math.PI, 0); });
const girlPrint = hold(girl, 'R', makePrint(2)); girlPrint.position.set(0, -0.1, 0.55); girlPrint.rotation.set(-1.25, Math.PI, 0); girlPrint.scale.setScalar(1.3);
// insert set far away: the print filmed straight on, in his fingers
const INS = new THREE.Group(); INS.position.set(40, 3, 0); scene.add(INS);
plane(6, 6, std(0x3a2418, 0.7), 0, 0, -0.6, 0, INS);
const insP = SNAP.map((_, i) => { const g = makePrint(i); INS.add(g); g.visible = false; return g; });
const thumbM = std(0xd8a888, 0.6); rbox(0.3, 0.5, 0.2, 0.08, thumbM, 0.4, -0.62, 0.08, INS); rbox(0.3, 0.5, 0.2, 0.08, thumbM, -0.4, -0.62, 0.08, INS);
const insL = new THREE.PointLight(0xffe0c0, 6, 6, 1.2); insL.position.set(0.8, 1.2, 2.2); INS.add(insL);
const DAD_AT = V(0.9, 0, -1.5), MOM_AT = V(-1.5, 0, -1.6), GIRL_AT = V(-0.3, 0, -0.2), GIRL_TOP = V(-3.0, 6.0, -4.75);
const GRAN_AT = [V(-6.0, 0, -5.6), V(-3.9, 0, -3.4), V(-3.4, 0, -2.4), V(-5.5, 6.0, -5.5)];

// ---- the family as it stood for each photo, and the old woman's place in it
function posePhoto(i) {
  for (const c of [dad, mom, girl, gran]) { stand(c); c.root.visible = true; }
  dad.root.position.copy(DAD_AT); dad.root.rotation.y = 0.1; mom.root.position.copy(MOM_AT); mom.root.rotation.y = 0.15; girl.root.position.copy(GIRL_AT); girl.root.rotation.y = 0.1;
  mom.armR.rotation.x = -0.3; mom.armR.rotation.z = -0.5; dad.armL.rotation.z = 0.5; dad.armL.rotation.x = -0.2;
  setExpr(dad, i === 0 ? 0 : 0.4 + 0.2 * i, 0); setExpr(mom, i === 0 ? 0 : 0.5, 0); setExpr(girl, 0, 0);
  for (const c of [dad, mom, girl]) { c.lids && (c.lids.visible = false); }
  gran.root.position.copy(GRAN_AT[i]); gran.root.rotation.y = yawTo(GRAN_AT[i], V(1.6, 0, 3.6)); setExpr(gran, 0.1, i >= 2 ? 0.35 : 0.1);
  if (i < 3) lookAt(gran, V(1.6, 4.3, 3.6), 0.8);
  if (i === 2) { reach(gran, 'R', 1, 0.5); gran.root.rotation.y += 0.5; }
  if (i === 3) {      // the last photo: him at the top of the stairs, her hands on his throat
    dad.root.position.set(-3.5, 6.0, -5.3); dad.root.rotation.y = 0.3; setExpr(dad, 1, 0);
    gran.root.rotation.y = yawTo(GRAN_AT[3], V(-5.0, 0, 1.6)) + 0.6; reach(gran, 'L', 1, 0.15); reach(gran, 'R', 1, 0.15); gran.armL.rotation.z = 0.25; gran.armR.rotation.z = -0.25;
    mom.root.visible = false; girl.root.visible = false; gran.neck.rotation.set(0, 0, 0); lookAt(gran, V(-5.0, 10.2, 1.6), 0.9);
    dad.armL.rotation.x = dad.armR.rotation.x = -0.7; dad.elbowL.rotation.x = dad.elbowR.rotation.x = -1.5; dad.armL.rotation.z = 0.5; dad.armR.rotation.z = -0.5;
  }
}
function shootPhotos(t) {
  const was = []; [...ejects, ...held, girlPrint, INS].forEach(p => { was.push(p.visible); p.visible = false; }); const cv = CAMP.visible; CAMP.visible = false;
  for (let i = 0; i < SNAP.length; i++) {
    if (t < SNAP[i] - 0.1) continue;
    posePhoto(i);
    if (i < 3) { photoCam.position.set(2.0, 5.0, 6.5); photoCam.lookAt(-1.6, 3.6, -2.6); photoCam.fov = 52; }
    else { photoCam.position.set(-5.0, 10.2, 1.6); photoCam.lookAt(-4.5, 9.0, -5.4); photoCam.fov = 54; }
    photoCam.updateProjectionMatrix();
    flash.intensity = 120;
    renderer.setRenderTarget(RT[i]); renderer.render(scene, photoCam); renderer.setRenderTarget(null);
  }
  [...ejects, ...held, girlPrint, INS].forEach((p, k) => p.visible = was[k]); CAMP.visible = cv;
  for (const c of [dad, mom, girl]) { c.lids && (c.lids.visible = true); }
}

// ================================================================ blocking
function update(t, T, cur) {
  shootPhotos(t);
  const ii = cur && cur.ins !== undefined ? cur.ins : -1; INS.visible = ii >= 0;
  insP.forEach((p, i) => { p.visible = i === ii; p.rotation.set(0, i === 3 && t > FLIP ? Math.PI * smooth(clamp((t - FLIP) / 0.6)) : 0, 0.04 * Math.sin(t * 0.7)); });
  for (const c of [dad, mom, girl]) { stand(c); c.root.visible = true; }
  gran.root.visible = false;
  // flash
  flash.intensity = Math.max(...SNAP.map(s => t > s && t < s + 0.25 ? 260 * (1 - (t - s) / 0.25) : 0));
  // the camera: on its tripod, then hurled to the floor (it lies there, cracked, and prints once more)
  if (t < THROW + 0.2) { CAMP.position.set(1.6, 0, 3.6); CAMP.rotation.set(0, Math.PI + 0.2, 0); legs.visible = true; body.position.set(0, 4.2, 0); body.rotation.set(0, 0, 0); }
  else {
    const k = smooth(clamp((t - THROW - 0.2) / (LAND - THROW - 0.2)));
    legs.visible = false; CAMP.position.set(lerp(1.6, 3.4, k), 0, lerp(3.6, 1.4, k));
    body.position.set(0, lerp(4.2, 0.48, k) + Math.sin(k * Math.PI) * 1.4, 0); body.rotation.set(k * 0.3, k * 2.2, k * 0.25 + (t > LAND ? 0 : 0));
    if (t > LAND) { body.rotation.set(0.02, 2.2, 0.08); }
  }
  crack.visible = t > LAND;
  ejects.forEach((p, i) => { const k = clamp((t - SNAP[i] - 0.1) / 1.0); p.visible = k > 0 && t < SNAP[i] + 2.6 && !(i < 3 && t > SNAP[i] + 1.9); p.position.set(0, -0.42 - 0.6 * k, 0.5 + 0.05 * k); p.rotation.set(0.1, 0, 0); });
  // ---- the father holds each print as it comes
  const HOLD = [[1.4, 4.6], [5.6, 9.0], [10.0, THROW - 0.1], [24.2, 40]];
  held.forEach((p, i) => p.visible = t > HOLD[i][0] && t < HOLD[i][1]);
  const holding = HOLD.some(([a, b]) => t > a && t < b);
  dad.root.position.copy(DAD_AT); dad.root.rotation.y = 0.1;
  if (holding) {
    dad.armR.rotation.x = -1.2; dad.elbowR.rotation.x = -0.9; dad.armR.rotation.z = -0.3;
    const pr = held.find(p => p.visible); lookAt(dad, pr.getWorldPosition(new THREE.Vector3()), 0.85);
    // flip the last one over
    if (t > FLIP) { const f = smooth(clamp((t - FLIP) / 0.6)); held[3].rotation.y = Math.PI + Math.PI * f; }
  }
  if (t > THROW - 0.3 && t < LAND) { const k = kf(t, [[THROW - 0.3, 0], [THROW, 1], [THROW + 0.4, 0.2]]); reach(dad, 'R', k, 0.6); reach(dad, 'L', k, 0.4); dad.root.rotation.y = 0.6; }
  if (t > LAND && t < 24) { lookAt(dad, t < CUE.L1 - 0.3 ? body.getWorldPosition(new THREE.Vector3()) : hp(girl), 0.8); }
  if (t > 22.4 && t < 24.2) lookAt(dad, body.getWorldPosition(new THREE.Vector3()), 0.9);
  if (t > LOOKUP) { held[3].visible = t < LOOKUP + 0.6; dad.armR.rotation.x = lerp(-1.2, -0.2, smooth(clamp((t - LOOKUP) / 0.6))); lookAt(dad, hp(girl), smooth(clamp((t - LOOKUP) / 1.4)) * 0.95); }
  setExpr(dad, kf(t, [[0, 0], [1.6, 0.4], [6, 0.7], [10.5, 1], [THROW + 1, 0.8], [CUE.L3 + 1, 1], [24.5, 1], [40, 1]]), kf(t, [[THROW - 0.4, 0], [THROW, 0.9], [LAND + 0.6, 0.2], [CUE.L2, 0.3], [CUE.L3, 0]]));
  // ---- mom
  mom.root.position.copy(MOM_AT); mom.root.rotation.y = 0.15;
  lookAt(mom, t < THROW ? hp(dad) : t < 23 ? body.getWorldPosition(new THREE.Vector3()) : hp(dad), 0.7);
  if (t > 11.2 && t < THROW) { lookAt(mom, mom.root.position.clone().add(V(0.9, 4.6, 0)), 0.9); }
  setExpr(mom, kf(t, [[0, 0], [6, 0.5], [11.2, 1], [40, 0.9]]), 0);
  // ---- the girl: picks up the third print; later, at the very edge of the landing
  girlPrint.visible = false;
  if (t < 23.0) {
    girl.root.position.copy(GIRL_AT); girl.root.rotation.y = t < CUE.L2 ? 0.1 : yawTo(GIRL_AT, DAD_AT);
    if (girlPrint.visible) { girl.armR.rotation.x = -1.25; girl.elbowR.rotation.x = -0.8; }
    lookAt(girl, t < CUE.L2 && t > LAND ? V(0.6, 1.8, 2.6) : hp(dad), 0.8);
  } else {
    girl.root.position.copy(GIRL_TOP); girl.root.rotation.y = yawTo(GIRL_TOP, DAD_AT) * 0.6;
    girl.root.position.x += 0.03 * Math.sin(t * 2.3);
    lookAt(girl, hp(dad), 0.8);
  }
  setExpr(girl, 0, 0);
  for (const [c, s] of [[dad, 3], [mom, 4], [girl, 9]]) { blink(c, t, s); speakAll(c, t, CUE); }
}

// ================================================================ trailer edit
const printShot = (p, d0, d1, fa, fb, back = false) => () => { const w = p.getWorldPosition(new THREE.Vector3()).add(V(0, 0, 0)); const n = new THREE.Vector3(0, 0, back ? -1 : 1).applyQuaternion(p.getWorldQuaternion(new THREE.Quaternion())); const up = new THREE.Vector3(0, 1, 0).applyQuaternion(p.getWorldQuaternion(new THREE.Quaternion())); const c = w.clone().addScaledVector(up, 0.08); return cam(c.clone().addScaledVector(n, d0), c.clone().addScaledVector(n, d1), c, null, fa, fb, 0.003); };
const slotShot = () => { const s = body.localToWorld(V(0, -0.8, 0.5)); const n = new THREE.Vector3(0, 0, 1).applyQuaternion(body.getWorldQuaternion(new THREE.Quaternion())); return cam(s.clone().addScaledVector(n, 2.2).add(V(0, 0.3, 0)), s.clone().addScaledVector(n, 1.8).add(V(0, 0.25, 0)), s, null, 42, 40, 0.004); };
const EDIT = [
  { d: 1.4, s: 0.1, c: slotShot },                                                                                                                       // HOOK: a print slides out
  { d: 1.4, s: 1.5, ins: 0, c: () => cam(V(40, 3.1, 2.2), V(40, 3.1, 1.9), V(40, 3.1, 0), null, 40, 38, 0.004) },                                                                                          // ...an old woman behind them
  { d: 1.8, s: 2.9, c: () => cam(V(4.6, 5.6, 6.4), V(4.2, 5.4, 5.8), V(-0.6, 3.2, -1.6), null, 54, 52, 0.006) },                                         // the family, puzzled
  { d: 1.2, s: SNAP[1] - 0.1, c: slotShot },                                                                                                            // second photo
  { d: 1.8, s: 5.8, ins: 1, c: () => cam(V(40, 3.1, 2.2), V(40, 3.1, 1.7), V(40, 3.1, 0), null, 40, 38, 0.004) },                                                                                          // she's closer
  { d: 1.2, s: 7.6, c: () => faceCam(dad, 3.2, 2.8, { side: 0.6, fov: 50, tgtUp: -0.3 }) },
  { d: 1.0, s: SNAP[2] - 0.1, whoosh: 0, c: slotShot },                                                                                                 // third
  { d: 1.8, s: 10.2, ins: 2, c: () => cam(V(40.1, 3.15, 2.0), V(40.05, 3.12, 1.5), V(40, 3.1, 0), null, 40, 36, 0.004) },                                                                                         // her hand on mom's shoulder
  { d: 1.0, s: 12.0, c: () => faceCam(mom, 3.0, 2.6, { side: -0.6, fov: 50, tgtUp: -0.3 }) },
  { d: 1.6, s: THROW - 0.2, c: () => cam(V(6.4, 3.4, 4.4), V(6.0, 3.2, 4.2), V(2.4, 2.4, 2.4), null, 56, 54, 0.05) },                                 // he hurls it
  { d: 1.7, s: CUE.L1 - 0.1, c: () => faceCam(girl, 2.4, 2.1, { side: 0.4, fov: 56, tgtUp: -0.2 }) },                                                  // L1
  { d: 2.9, s: CUE.L2 - 0.1, c: () => faceCam(dad, 3.4, 3.0, { side: -0.6, fov: 50, tgtUp: -0.3 }) },                                                  // L2
  { d: 3.0, s: CUE.L3 - 0.1, c: () => faceCam(girl, 1.8, 1.5, { side: -0.4, fov: 60, tgtUp: -0.2 }) },                                                 // L3
  { d: 1.4, s: 22.4, c: () => { const s = body.getWorldPosition(new THREE.Vector3()); return cam(s.clone().add(V(1.8, 1.4, 2.2)), s.clone().add(V(1.4, 1.1, 1.8)), s, null, 46, 42, 0.008); } },   // the broken camera prints by itself
  { d: 2.4, s: 24.6, ins: 3, c: () => cam(V(40, 3.1, 2.2), V(40, 3.1, 1.7), V(40, 3.1, 0), null, 40, 36, 0.004) },                                                                                         // her hands on his throat
  { d: 2.6, s: FLIP + 0.5, ins: 3, c: () => cam(V(40, 3.0, 2.2), V(40, 3.0, 1.8), V(40, 3.0, 0), null, 40, 38, 0.004) },                                                                             // "My son pushed me down these stairs. 2006."
  { d: 1.6, s: LOOKUP, c: () => faceCam(dad, 3.0, 2.4, { side: 0.3, fov: 50, tgtUp: -0.3 }) },                                                         // he raises his head
  { d: 1.8, s: 31.8, whoosh: 0, c: () => cam(V(-4.4, 2.8, 2.6), V(-4.2, 2.9, 2.0), V(-3.0, 7.0, -4.75), null, 56, 48, 0.006) },                          // she is at the edge
  { d: 2.4, s: CUE.L4 - 0.1, c: () => faceCam(girl, 2.6, 2.1, { side: 0.4, fov: 50, tgtUp: -0.2 }) },                                                  // L4
  { d: 1.6, s: BLACK, black: true, c: () => faceCam(girl, 2.1, 2.05, { side: 0.4, fov: 50, tgtUp: -0.2 }) },
];
const SFX = [
  { type: 'click', t: SNAP[0], gain: 0 }, { type: 'whoosh', t: SNAP[0] + 0.1, gain: -6 }, { type: 'click', t: SNAP[1], gain: 0 }, { type: 'click', t: SNAP[2], gain: 0 },
  { type: 'thud', t: LAND, gain: 6 }, { type: 'shatter', t: LAND + 0.05, gain: -6 }, { type: 'hum', t: 0, d: 37, f: 55, gain: -16 },
  { type: 'glitch', t: SNAP[3] - 0.4, d: 0.6, gain: -6 }, { type: 'click', t: SNAP[3], gain: 2 }, { type: 'creak', t: 31.6, d: 1.4, gain: -4 },
  { type: 'drone', t: SNAP[3], d: 14, f: 36, gain: -10 },
];
const SPEAKER = { dad: 'DAD', girl: 'ROSE' };
run({ CUE, SPEAKER, EDIT, update, REVEAL, SFX, KEY: 40,
  HOOK: { text: 'Every photo we take,<br>there\'s <b>one more person.</b>', until: 2.6 }, TAG: 'DARK FICTION · EP 14' });
