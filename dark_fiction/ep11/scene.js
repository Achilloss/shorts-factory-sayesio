// DARK FICTION — Episode 11: THE LIE DETECTOR
// A toy lie detector on the dinner table, its light green. A game. "Do you love us?" "More than anything."
// GREEN. "Are you my real dad?" "Of course." RED. "Then... who am I?" "My fourth dad." GREEN. "Where are the
// others?" "They asked that question too." GREEN. Mom comes in, strokes her hair: "Is this one broken too?"
// "Yes, Mom. His smile isn't like Dad's." "Order a new one. Tell them to get the smell right this time."
// From the basement, in the same man's voice, three mouths: "My daughter..."
// Rewind clues: in the family photos the father's face is slightly different in every frame; three plates on
// the table, none in front of the father.
import {
  THREE, scene, camera, renderer, V, UP, P, cam, faceCam, kf, smooth, clamp, lerp, noise, rng, yawTo,
  makeRoom, TEX, PROPS, HELD, std, box, rbox, cyl, plane, canvasTex, makeChar, hold, stand, sit, walk, lie,
  walkPath, blink, setExpr, speakAll, hp, fwd, lookAt, reach, dust, beam, run,
} from 'engine';

const CUE = { L1: 3.0, L2: 4.6, L3: 7.6, L4: 9.6, L5: 12.8, L6: 14.6, L7: 17.0, L8: 18.4, L9: 23.6, L10: 25.4, L11: 30.4, L12: 34.6, L13: 35.0, L14: 35.3 };
const G1 = 6.5, RED = 10.7, G2 = 16.2, G3 = 20.8, MOM_IN = 21.2, REVEAL = 14.6;
renderer.toneMappingExposure = 1.45;
const loader = new THREE.TextureLoader();
const FT = await loader.loadAsync('build/faces/dad.png'); FT.colorSpace = THREE.SRGBColorSpace;
const FG = await loader.loadAsync('build/faces/girl.png'); FG.colorSpace = THREE.SRGBColorSpace;
const FM = await loader.loadAsync('build/faces/mom.png'); FM.colorSpace = THREE.SRGBColorSpace;

// ================================================================ the dining room (night)
makeRoom({ w: 7.5, d: 6, h: 9, floor: TEX.wood(3, 34, [5, 5]), wall: TEX.wallpaper('#3a5a4a', 'rgba(255,230,180,.18)', 5, [4, 3]), ceil: 0x1a1612, skirting: 0x2a1a10 });
scene.add(new THREE.HemisphereLight(0xffe8c8, 0x2a2018, 0.75));
const wallL = new THREE.PointLight(0xffc890, 16, 12, 1.3); wallL.position.set(0, 6.8, 4.6); scene.add(wallL);
const wallL2 = new THREE.PointLight(0xffc890, 10, 12, 1.3); wallL2.position.set(0, 6.8, -4.6); scene.add(wallL2);
const pend = new THREE.PointLight(0xffd8a0, 34, 16, 1.4); pend.position.set(0, 6.4, -0.6); pend.castShadow = true; scene.add(pend);
{ const sh = cyl(0.3, 1.1, 0.8, std(0xb3202c, 0.5, 0.2, { side: THREE.DoubleSide }), 0, 7.0, -0.6, scene, 24); cyl(0.02, 0.02, 2, std(0x111111), 0, 8.2, -0.6, scene, 4);
  const b = new THREE.Mesh(new THREE.SphereGeometry(0.2, 12, 8), new THREE.MeshBasicMaterial({ color: 0xfff0c8, toneMapped: false })); b.position.set(0, 6.65, -0.6); scene.add(b); }
const fill = new THREE.PointLight(0x9ab0d0, 8, 18, 1.5); fill.position.set(5, 5, 4); scene.add(fill);
PROPS.table(0, -0.6, { w: 5.6, d: 3.2, h: 2.6, mat: std(0x5a3a22, 0.45) });
box(1.8, 0.75, 1.6, std(0xb3202c, 0.9), 0, 1.7, 2.3);
for (const [x, z, ry] of [[0, -3.4, 0], [0, 2.2, Math.PI], [3.6, -0.6, -Math.PI / 2], [-3.6, -0.6, Math.PI / 2]]) PROPS.chair(x, z, ry, { mat: std(0x3a2414, 0.5) });
// three plates: the girl's, mom's, one more; none in front of the father
const plateM = std(0xf2efe8, 0.3);
for (const [x, z] of [[0, 0.9], [2.4, -0.6], [-2.4, -0.6]]) { cyl(0.6, 0.5, 0.06, plateM, x, 2.66, z, scene, 28); cyl(0.32, 0.32, 0.07, std(0xb86a3a, 0.6), x, 2.69, z, scene, 16); box(0.06, 0.02, 0.9, std(0xc8c8c8, 0.2, 0.9), x + 0.8, 2.64, z, scene); }
cyl(0.16, 0.12, 0.5, std(0xd8e8f0, 0.1, 0.1, { transparent: true, opacity: 0.6 }), -0.6, 2.85, 1.0, scene, 12);
// the toy lie detector: a little box with a big bulb and a cable to his finger
const det = new THREE.Group(); det.position.set(-1.2, 2.6, -1.6); det.rotation.y = 0.5; scene.add(det);
rbox(1.0, 0.5, 0.7, 0.08, std(0xf2c21a, 0.5), 0, 0.25, 0, det);
cyl(0.12, 0.12, 0.08, std(0x111111), -0.25, 0.52, 0.2, det, 12); cyl(0.12, 0.12, 0.08, std(0x111111), 0.25, 0.52, 0.2, det, 12);
plane(0.7, 0.18, new THREE.MeshStandardMaterial({ roughness: 0.6, map: canvasTex(256, 64, (c, w, h) => { c.fillStyle = '#1b2a55'; c.fillRect(0, 0, w, h); c.fillStyle = '#fff'; c.font = 'bold 28px DejaVu Sans'; c.textAlign = 'center'; c.fillText('TRUTH-O-MATIC', w / 2, 42); }, [1, 1]) }), 0, 0.3, 0.36, 0, det);
const bulbM = new THREE.MeshBasicMaterial({ color: 0x30ff60, toneMapped: false });
const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.26, 20, 14), bulbM); bulb.position.set(0, 0.72, -0.05); det.add(bulb);
const bulbL = new THREE.PointLight(0x30ff60, 6, 5, 1.6); bulbL.position.set(0, 0.9, 0); det.add(bulbL);
// family photos on the back wall (his face a little different in each)
const photoMats = [];
for (let i = 0; i < 4; i++) {
  const g = new THREE.Group(); g.position.set(-4.6 + i * 3.0, 5.6 + (i % 2) * 0.5, -5.78); scene.add(g);
  rbox(1.8, 1.5, 0.08, 0.02, std(0x2a1a10, 0.4), 0, 0, 0, g);
  plane(1.6, 1.3, new THREE.MeshStandardMaterial({ roughness: 0.6, map: canvasTex(128, 104, (c, w, h) => { const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, ['#8ab0d8', '#d8b08a', '#a8d0a0', '#d8a8c0'][i]); gr.addColorStop(1, '#f2e8d0'); c.fillStyle = gr; c.fillRect(0, 0, w, h); }, [1, 1]) }), 0, 0, 0.045, 0, g);
  const s = [1.0, 0.92, 1.08, 0.97][i];
  const m = new THREE.MeshStandardMaterial({ map: FT, alphaTest: 0.5, roughness: 0.6, color: [0xffffff, 0xf0d8c8, 0xd8e0f0, 0xffe0d0][i] });
  const f = plane(0.5 * s, 0.5 * s * [1, 1.1, 0.9, 1.05][i], m, -0.4 + [0, 0.04, -0.03, 0.02][i], 0.08, 0.07, 0, g); f.rotation.z = [0, 0.06, -0.05, 0.03][i]; photoMats.push(f);
  plane(0.42, 0.42, new THREE.MeshStandardMaterial({ map: FM, alphaTest: 0.5, roughness: 0.6 }), 0.1, 0.06, 0.07, 0, g);
  plane(0.3, 0.3, new THREE.MeshStandardMaterial({ map: FG, alphaTest: 0.5, roughness: 0.6 }), 0.5, -0.12, 0.07, 0, g);
}
// the kitchen doorway (right) and the basement door (left wall), light leaking under it
PROPS.door(7.45, 2.4, -Math.PI / 2, { color: '#e8e0d0' });
const bdoor = PROPS.door(-7.25, 2.6, Math.PI / 2, { color: '#6a4a30' });
const under = plane(2.4, 0.12, new THREE.MeshBasicMaterial({ color: 0xff7040, toneMapped: false }), -7.22, 0.08, 2.6, Math.PI / 2);
const basementL = new THREE.PointLight(0xff6030, 3, 5, 1.6); basementL.position.set(-7.0, 0.3, 2.6); scene.add(basementL);

// ================================================================ cast
const dad = makeChar('dad', { face: 'dad', top: 'cobalt', legs: 'khaki', vest: 'mustard', tie: 'red', watch: true, shoe: '#2a1a10', seed: 110 });
const girl = makeChar('girl', { face: 'girl', top: 'pink', legs: 'denim', hat: { type: 'headband', color: 'lime' }, necklace: '#e8e8e8', child: true, shoe: '#e84a8a', seed: 111 });
const mom = makeChar('mom', { face: 'mom', top: 'emerald', legs: 'black', earrings: '#d4af37', necklace: '#d4af37', glasses: 'square', glassesColor: '#b3202c', shoe: '#1a1a1a', seed: 112 });
// the cable from the detector to his finger
const clip = rbox(0.3, 0.2, 0.3, 0.05, std(0x111111), 0, -1.05, 0.1, dad.elbowL);
const cableM = new THREE.MeshStandardMaterial({ color: 0x111111, roughness: 0.6 });
let cable = null;
function drawCable() {
  const a = det.localToWorld(V(-0.45, 0.2, 0)), b = clip.getWorldPosition(new THREE.Vector3());
  const mid = a.clone().lerp(b, 0.5); mid.y = Math.min(a.y, b.y) - 0.05;
  const curve = new THREE.CatmullRomCurve3([a, mid, b]);
  if (cable) { scene.remove(cable); cable.geometry.dispose(); }
  cable = new THREE.Mesh(new THREE.TubeGeometry(curve, 16, 0.03, 6), cableM); scene.add(cable);
}
const DAD_AT = V(0, 0, -3.4), GIRL_AT = V(0, 0, 2.2), MOM0 = V(7.0, 0, 2.4), MOM_AT = V(1.3, 0, 3.6);

// ================================================================ blocking
function light(t) { return t >= RED && t < G2 ? 'red' : 'green'; }
function update(t) {
  for (const c of [dad, girl, mom]) stand(c);
  const red = light(t) === 'red';
  const flash = [G1, G2, G3].some(g => t > g && t < g + 0.5) ? 1.6 : 1;
  bulbM.color.set(red ? 0xff2030 : 0x30ff60); bulbL.color.set(red ? 0xff2030 : 0x30ff60); bulbL.intensity = (red ? 9 : 6) * flash;
  // ---- the father, seated at the head of the table, hands on it
  dad.root.position.copy(DAD_AT); dad.root.rotation.y = 0; sit(dad, 1.3);
  dad.armL.rotation.x = dad.armR.rotation.x = -1.15; dad.elbowL.rotation.x = dad.elbowR.rotation.x = -0.35;
  lookAt(dad, hp(girl), 0.8);
  if (t > RED && t < 12.6) lookAt(dad, bulb.getWorldPosition(new THREE.Vector3()), 0.9);
  if (t > MOM_IN && t < 24.4) lookAt(dad, hp(mom), 0.8);
  // panics after the red: leans back, hands off the table
  const pan = kf(t, [[RED + 0.4, 0], [RED + 1.2, 1], [40, 1]]);
  dad.torso.rotation.x = -0.12 * pan; dad.armR.rotation.x = lerp(-1.15, -0.6, pan * 0.6);
  setExpr(dad, kf(t, [[0, 0.05], [RED, 0.1], [RED + 0.6, 0.9], [15, 1], [21, 1]]), 0);
  // ---- the girl: calm, dead still
  girl.root.position.copy(GIRL_AT); girl.root.rotation.y = Math.PI; sit(girl, 1.9); girl.root.position.y += 0.75;
  girl.armL.rotation.x = girl.armR.rotation.x = -1.2; girl.elbowL.rotation.x = girl.elbowR.rotation.x = -0.25;
  lookAt(girl, hp(dad), 0.8);
  if (t > CUE.L9 - 0.3 && t < 29.6) lookAt(girl, hp(mom), 0.7);
  setExpr(girl, 0.15, 0);
  // ---- mom comes in from the kitchen and strokes her hair
  if (t < MOM_IN) { mom.root.visible = false; mom.root.position.copy(MOM0); }
  else {
    mom.root.visible = true;
    walkPath(mom, t, MOM_IN, MOM_IN + 2.0, [MOM0, V(4.6, 0, 3.8), MOM_AT], { speed: 6 });
    if (t >= MOM_IN + 2.0) mom.root.rotation.y = yawTo(MOM_AT, GIRL_AT) + 0.4;
    const stroke = kf(t, [[MOM_IN + 2.2, 0], [MOM_IN + 2.8, 1], [40, 1]]);
    if (stroke > 0) { mom.armR.rotation.x = -1.9 * stroke; mom.elbowR.rotation.x = -0.4 * stroke; mom.armR.rotation.z = (-0.2 + 0.06 * Math.sin(t * 3)) * stroke; }
    lookAt(mom, t > 29.6 ? hp(dad) : hp(girl), 0.7);
    setExpr(mom, 0, 0.1);
  }
  for (const [c, s] of [[dad, 3], [girl, 99], [mom, 8]]) { if (c !== girl || t % 7 > 6.8) blink(c, t, s); speakAll(c, t, CUE); }
  drawCable();
  // the basement door's light pulses with the voices
  const vv = t > CUE.L12 - 0.2 ? 1 + 0.6 * Math.sin(t * 9) : 0.5;
  basementL.intensity = 3 * vv; under.material.color.setRGB(1, 0.44 * vv, 0.25 * vv);
}

// ================================================================ trailer edit
const detCam = (d0, d1, fa, fb) => () => { const p = bulb.getWorldPosition(new THREE.Vector3()); return cam(p.clone().add(V(0.9, 0.5, d0 * 1.5)), p.clone().add(V(0.8, 0.45, d1 * 1.5)), p.clone().add(V(0, -0.35, 0)), null, fa + 4, fb + 4, 0.005); };
const EDIT = [
  { d: 2.6, s: 0.2, c: detCam(2.4, 1.8, 40, 34) },                                                                                                           // HOOK: the green light
  { d: 1.2, s: 1.6, c: () => cam(V(6.6, 7.4, 5.4), V(6.2, 7.2, 5.0), V(0, 2.8, -0.6), null, 56, 54, 0.01) },                                               // dinner, the three of them
  { d: 1.4, s: CUE.L1 - 0.1, c: () => faceCam(girl, 3.1, 2.8, { side: 1.04, up: 0.5, fov: 58, tgtUp: -0.3 }) },                                                     // L1
  { d: 1.9, s: CUE.L2 - 0.1, c: () => faceCam(dad, 5.0, 4.5, { side: -1.04, fov: 56, tgtUp: -0.3 }) },                                                     // L2
  { d: 0.9, s: G1, c: detCam(1.6, 1.4, 36, 34) },                                                                                                          // GREEN
  { d: 1.7, s: CUE.L3 - 0.1, c: () => faceCam(girl, 3.1, 2.8, { side: -0.78, up: 0.5, fov: 58, tgtUp: -0.3 }) },                                                    // L3
  { d: 1.0, s: CUE.L4 - 0.1, c: () => faceCam(dad, 4.2, 3.9, { side: 0.78, fov: 54, tgtUp: -0.3 }) },                                                      // L4
  { d: 1.2, s: RED, whoosh: 0, c: detCam(1.4, 1.0, 34, 30) },                                                                                              // RED
  { d: 1.0, s: 11.9, c: () => faceCam(girl, 3.1, 2.8, { side: 0.26, up: 0.5, fov: 58, tgtUp: -0.3 }) },                                                              // silence: she doesn't blink
  { d: 1.6, s: CUE.L5 - 0.2, c: () => faceCam(dad, 4.8, 3.6, { side: -0.52, fov: 54, tgtUp: -0.3 }) },                                                     // L5
  { d: 1.6, s: CUE.L6 - 0.1, c: () => faceCam(girl, 3.1, 2.8, { side: 0.52, up: 0.5, fov: 58, tgtUp: -0.3 }) },                                                     // L6
  { d: 0.8, s: G2, c: detCam(1.6, 1.4, 36, 34) },                                                                                                          // GREEN
  { d: 1.3, s: CUE.L7 - 0.1, c: () => faceCam(dad, 3.9, 3.5, { side: 0.65, fov: 52, tgtUp: -0.3 }) },                                                      // L7
  { d: 2.4, s: CUE.L8 - 0.1, c: () => faceCam(girl, 3.1, 2.8, { side: -0.39, up: 0.5, fov: 58, tgtUp: -0.3 }) },                                                    // L8
  { d: 0.9, s: G3, c: detCam(1.4, 1.2, 34, 32) },                                                                                                          // GREEN
  { d: 2.2, s: MOM_IN + 0.2, c: () => cam(V(-5.6, 5.4, 4.6), V(-5.2, 5.2, 4.2), V(2.4, 3.2, 2.6), null, 54, 52, 0.01) },                                  // mom comes in
  { d: 1.6, s: CUE.L9 - 0.1, c: () => faceCam(mom, 5.0, 4.5, { side: 1.04, fov: 56, tgtUp: -0.4 }) },                                                      // L9
  { d: 2.6, s: CUE.L10 - 0.1, c: () => cam(V(-1.2, 5.4, -1.4), V(-1.0, 5.3, -1.0), V(0.6, 4.3, 3.0), null, 56, 52, 0.01) },                                 // L10: her hand in the girl's hair
  { d: 2.2, s: 28.0, c: () => cam(V(-1.9, 6.1, -2.6), V(-1.6, 6.1, -3.2), V(-1.6, 6.1, -5.9), null, 46, 40, 0.005) },                                     // the family photos (clue)
  { d: 3.8, s: CUE.L11 - 0.1, c: () => faceCam(mom, 4.5, 3.6, { side: -0.78, fov: 56, tgtUp: -0.4 }) },                                                    // L11
  { d: 1.4, s: 34.3, c: () => faceCam(dad, 3.6, 3.1, { side: 0.39, fov: 52, tgtUp: -0.3 }) },                                                              // he hears it
  { d: 1.8, s: 35.0, c: () => cam(V(-0.6, 4.2, 3.2), V(-2.2, 3.6, 2.9), V(-7.2, 2.6, 2.6), null, 60, 52, 0.01) },                                         // the basement door: three voices
  { d: 1.6, s: 36.8, black: true, c: () => cam(V(-2.2, 3.6, 2.9), V(-2.25, 3.6, 2.9), V(-7.2, 2.6, 2.6), null, 52) },
];
const SFX = [
  { type: 'hum', t: 0, d: 38, f: 60, gain: -16 }, { type: 'ding', t: G1, gain: -10 }, { type: 'buzz', t: RED, d: 0.7, gain: -2 },
  { type: 'drone', t: RED, d: 26, f: 38, gain: -12 }, { type: 'ding', t: G2, gain: -10 }, { type: 'ding', t: G3, gain: -10 },
  { type: 'steps', t: MOM_IN, d: 2.0, every: 0.5, gain: -8 }, { type: 'knock', t: 34.2, gain: -12 }, { type: 'creak', t: 36.0, d: 1.2, gain: -8 },
];
const SPEAKER = { dad: 'DAD', girl: 'LILY', mom: 'MOM', b1: 'BASEMENT', b2: 'BASEMENT', b3: 'BASEMENT' };
run({ CUE, SPEAKER, EDIT, update, REVEAL, SFX, KEY: 40,
  HOOK: { text: 'A game at dinner.<br>A toy <b>lie detector.</b>', until: 2.6 }, TAG: 'DARK FICTION · EP 11' });
