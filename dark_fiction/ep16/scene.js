// DARK FICTION — Episode 16: THE IMAGINARY FRIEND
// Sam (6) talks to an empty chair: "Matt wants me to leave." Mom: "Tell him this is our house." Sam looks at the
// chair, then at her: "He says the same thing." Night: from his bed, a whisper — "Matt... please don't forget me."
// Then the picture jumps: the same room, other furniture. A doctor; on the sofa, a boy (Matt) and his mother.
// "Do you still see your imaginary friend, Matt?" "Sometimes. With his mom." In the corner, Sam and his mother,
// pale, fading. She holds him: "Don't be scared. I'm here." The doctor turns to Matt: "You'll forget his mom too."
// Before she is gone, Sam's mother looks straight at us.
// Rewind clue: nothing in Sam's house casts a shadow; the calendar on his wall has no year.
import {
  THREE, scene, camera, renderer, V, UP, P, cam, faceCam, kf, smooth, clamp, lerp, noise, rng, yawTo,
  makeRoom, TEX, PROPS, HELD, std, box, rbox, cyl, plane, canvasTex, makeChar, hold, stand, sit, walk, lie,
  walkPath, blink, setExpr, speakAll, hp, fwd, lookAt, reach, dust, beam, run,
} from 'engine';

const CUE = { L1: 0.6, L2: 4.6, L3: 7.8, L4: 13.4, L5: 20.6, L6: 24.0, L7: 29.0, L8: 32.4 };
const MOM_IN = 2.6, NIGHT = 10.6, SWITCH = 18.0, GHOSTS = 27.0, FADE0 = 31.0, STARE = 34.2, GONE = 37.2, BLACK = 37.6, REVEAL = 18.0;
renderer.toneMappingExposure = 1.3;
const BX = 60;   // the real room

// ================================================================ ROOM A — Sam's room: warm, perfect, and nothing casts a shadow
const A = new THREE.Group(); scene.add(A);
makeRoom({ w: 9, d: 8, h: 9, floor: TEX.wood(5, 30, [6, 4]), wall: TEX.wallpaper('#e6c77a', 'rgba(255,255,255,.35)', 11, [4, 2]), ceil: 0xf0e6d0, skirting: 0xf4efe4, openings: [{ wall: 'back', a: 3.2, b: 5.8, y0: 0, y1: 6.4 }], parent: A });
const hemiA = new THREE.HemisphereLight(0xfff4e0, 0x8a7a60, 1.6); A.add(hemiA);
const fillA = new THREE.PointLight(0xffe8c8, 40, 30, 1.2); fillA.position.set(0, 8, 2); A.add(fillA);
plane(3.4, 4.0, new THREE.MeshBasicMaterial({ color: 0xfff6dc, toneMapped: false }), 8.83, 4.6, -1.5, -Math.PI / 2, A);    // window: pure light
const kidT = PROPS.table(0, -1.6, { w: 2.4, d: 1.8, h: 1.5, mat: std(0xe8e0d0, 0.5), parent: A });
const chS = PROPS.chair(-1.7, -1.6, Math.PI / 2, { mat: std(0xd84a3a, 0.5), parent: A }); chS.scale.setScalar(0.72);
const chE = PROPS.chair(1.7, -1.6, -Math.PI / 2, { mat: std(0x3a7ad8, 0.5), parent: A }); chE.scale.setScalar(0.72);     // the "empty" chair
const cups = [-0.6, 0.6].map(x => { const c = HELD.cup(); c.position.set(x, 1.62, -1.6); A.add(c); return c; });
PROPS.bed(-5.8, -4.0, 0, '#4a7ad0', A);
box(1.6, 1.1, 1.1, std(0x3aa86a, 0.5), 6.4, 0.55, -6.6, A);                                   // toy box
const cal = (year) => (c, w, h) => { c.fillStyle = '#fbfaf6'; c.fillRect(0, 0, w, h); c.fillStyle = '#c83a3a'; c.fillRect(0, 0, w, 70); c.fillStyle = '#fff'; c.font = 'bold 40px DejaVu Sans'; c.textAlign = 'center'; c.fillText(`MARCH ${year}`, w / 2, 50); c.fillStyle = '#333'; c.font = '20px DejaVu Sans'; for (let i = 0; i < 31; i++) c.fillText(String(i + 1), 30 + (i % 7) * 33, 110 + Math.floor(i / 7) * 36); };
const calA = PROPS.frame(2.2, 2.6, -1.6, 5.4, -7.8, 0, cal(''), A);
PROPS.frame(2.4, 1.8, 1.6, 5.6, -7.8, 0, (c, w, h) => { c.fillStyle = '#9ad0f0'; c.fillRect(0, 0, w, h); c.fillStyle = '#f0c040'; c.beginPath(); c.arc(w * 0.78, h * 0.25, 26, 0, 7); c.fill(); c.fillStyle = '#5ab04a'; c.fillRect(0, h * 0.7, w, h * 0.3); c.fillStyle = '#222'; c.font = 'bold 26px DejaVu Sans'; c.fillText('SAM + MOM', 20, h * 0.62); }, A);
const doorA = PROPS.door(4.5, -8.0, 0, { color: '#f4efe4', parent: A });
const hall = new THREE.PointLight(0xffc888, 0, 14, 1.4); hall.position.set(4.5, 5.6, -10); A.add(hall);
const nightL = new THREE.PointLight(0x6a8ad8, 0, 30, 1.0); nightL.position.set(6, 8, 4); A.add(nightL);
const moonA = plane(3.4, 4.0, new THREE.MeshBasicMaterial({ color: 0x1a2a5a, toneMapped: false }), 8.82, 4.6, -1.5, -Math.PI / 2, A);

// ================================================================ ROOM B — the same room, real: grey, clinical, a hard sun with shadows
const B = new THREE.Group(); B.position.x = BX; scene.add(B);
makeRoom({ w: 9, d: 8, h: 9, floor: TEX.wood(9, 30, [6, 4]), wall: TEX.plaster('#8a949a', 12, [3, 2]), ceil: 0xd8dcdc, skirting: 0x5a6266, openings: [{ wall: 'back', a: 3.2, b: 5.8, y0: 0, y1: 6.4 }], parent: B });
const hemiB = new THREE.HemisphereLight(0xe8f0ff, 0x404448, 0.7); B.add(hemiB);
plane(3.4, 4.0, new THREE.MeshBasicMaterial({ color: 0xf4f8ff, toneMapped: false }), 8.83, 4.6, -1.5, -Math.PI / 2, B);
const sun = new THREE.DirectionalLight(0xfff2e0, 3.2); sun.position.set(BX + 16, 9, 1); sun.target.position.set(BX - 2, 0, -2); scene.add(sun, sun.target);
sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -12, right: 12, top: 12, bottom: -12, near: 1, far: 50 }); sun.shadow.bias = -0.0005;
const fillB = new THREE.PointLight(0xdde6ff, 18, 26, 1.3); fillB.position.set(0, 8, 4); B.add(fillB);
PROPS.sofa(-4.6, -1.2, Math.PI / 2, '#5a6a7a', B);
PROPS.armchair(4.2, -1.2, -Math.PI / 2, '#7a3a2a', B);
const lowT = PROPS.table(0, -1.2, { w: 2.2, d: 1.6, h: 1.2, mat: std(0x2a2a2a, 0.4), parent: B });
const pad = HELD.phone(); pad.scale.set(3, 3, 0.6); pad.rotation.x = -Math.PI / 2; pad.position.set(0.2, 1.32, -1.2); B.add(pad);
const calB = PROPS.frame(2.2, 2.6, -1.6, 5.4, -7.8, 0, cal('2026'), B);
PROPS.frame(2.4, 1.8, 1.6, 5.6, -7.8, 0, (c, w, h) => { c.fillStyle = '#e8e8e8'; c.fillRect(0, 0, w, h); c.fillStyle = '#2a4a6a'; c.font = 'bold 24px DejaVu Sans'; c.textAlign = 'center'; c.fillText('CHILD & FAMILY', w / 2, h * 0.42); c.fillText('THERAPY', w / 2, h * 0.62); }, B);
PROPS.door(4.5, -8.0, 0, { color: '#4a4a4a', parent: B });
box(3.2, 5.4, 1.0, std(0x4a3a2a, 0.6), -7.6, 2.7, -6.6, B);                                   // a shelf of files
for (let i = 0; i < 12; i++) box(0.3, 1.1, 0.8, std([0xc83a3a, 0x3a7ad8, 0xd8c84a, 0x3aa86a][i % 4], 0.6), -8.9 + (i % 6) * 0.42 + 0.3, 1.4 + Math.floor(i / 6) * 2.2, -6.4, B);

// ================================================================ cast
const sam = makeChar('sam', { face: 'sam', top: 'lime', legs: 'navy', hat: { type: 'cap', color: 'red' }, child: true, shoe: '#e8e6e0', seed: 160 });
const mom = makeChar('mom', { face: 'mom', top: 'magenta', legs: 'denim', coat: 'cream', earrings: '#d4af37', necklace: '#f4f0e8', seed: 161 });
const doc = makeChar('doc', { face: 'doc', top: 'white', legs: 'charcoal', suit: 'charcoal', tie: 'cobalt', glasses: 'square', glassesColor: '#1a1a1a', watch: true, seed: 162 });
const matt = makeChar('matt', { face: 'matt', top: 'orange', legs: 'denim', hat: { type: 'beanie', color: 'teal' }, child: true, shoe: '#1a1a1a', seed: 163 });
const mmom = makeChar('mmom', { face: 'mmom', top: 'emerald', legs: 'black', scarf: 'mustard', glasses: true, glassesColor: '#c83a3a', seed: 164 });
const pen = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.7, 8), std(0x1a1a1a, 0.3)); hold(doc, 'R', pen);
// ghost materials: Sam and his mother can fade; nothing of theirs casts a shadow in their own room either
const ghostMats = [];
for (const c of [sam, mom]) c.root.traverse(o => { if (o.isMesh) { o.castShadow = false; for (const m of [].concat(o.material)) if (!ghostMats.includes(m)) { m.transparent = true; ghostMats.push(m); } } });
function ghost(a) { for (const m of ghostMats) { m.opacity = a; m.depthWrite = a > 0.5; } }
A.traverse(o => { if (o.isMesh) o.castShadow = false; });
const tears = [-0.27, 0.27].map(x => plane(0.035, 0.32, new THREE.MeshBasicMaterial({ color: 0xdff0ff, transparent: true, opacity: 0.45, toneMapped: false }), x, -0.3, 0.7, 0, mom.head));

const SAM_SEAT = V(-1.7, 0, -1.6), MOM_DOOR = V(4.5, 0, -8.8), MOM_STAND = V(0.2, 0, -4.4);
const CORNER = V(BX + 6.4, 0, -5.4);

function kneel(c) { c.hips.position.y = 1.0; c.kneeL.rotation.x = c.kneeR.rotation.x = 1.55; c.thighL.rotation.x = c.thighR.rotation.x = -0.05; c.torso.rotation.x = 0.12; }

// ================================================================ blocking
function update(t, T) {
  for (const c of [sam, mom, doc, matt, mmom]) { stand(c); c.root.visible = true; c.root.rotation.x = 0; }
  const night = t > NIGHT && t < SWITCH, real = t >= SWITCH;
  // lights
  sun.intensity = real ? 3.2 : 0; hemiB.intensity = real ? 0.7 : 0;
  hemiA.intensity = night ? 0.12 : 1.6; fillA.intensity = night ? 0 : 40; nightL.intensity = night ? 9 : 0; moonA.visible = night;
  hall.intensity = night ? 26 * smooth(clamp((t - 12.0) / 0.8)) : 0;
  doorA.pivot.rotation.y = t < MOM_IN ? 0 : t < NIGHT ? -1.4 * smooth(clamp((t - MOM_IN) / 0.6)) : 1.3 * smooth(clamp((t - 12.0) / 0.8));
  ghost(real ? (t < STARE + 1.4 ? 0.78 : lerp(0.78, 0, smooth(clamp((t - STARE - 1.4) / (GONE - STARE - 1.4))))) : 1);
  tears.forEach(m => m.visible = real && t > CUE.L7 - 0.2);
  doc.root.visible = matt.root.visible = mmom.root.visible = real;
  if (!real) {
    // ---- Sam at the little table, talking to the blue chair
    if (!night) {
      sam.root.position.copy(SAM_SEAT); sam.root.rotation.y = Math.PI / 2; sit(sam, 1.62);
      reach(sam, 'R', 0.4, -0.3);
      const toMom = t > CUE.L3 + 0.4 || (t > CUE.L2 && t < CUE.L3 - 0.4);
      lookAt(sam, toMom ? hp(mom) : V(1.7, 2.2, -1.6), 0.9);
      if (t > CUE.L3 - 0.4 && t < CUE.L3 + 0.4) lookAt(sam, V(1.7, 2.2, -1.6), 1.0);           // glance at the chair, then back to her
      setExpr(sam, kf(t, [[0, 0.3], [CUE.L3, 0.5]]), 0);
      // mom comes in, stands over the table
      if (t < MOM_IN) mom.root.visible = false;
      else { walkPath(mom, t, MOM_IN, CUE.L2 - 0.2, [MOM_DOOR, V(3.6, 0, -6.0), MOM_STAND], { speed: 5 }); if (t > CUE.L2 - 0.2) { mom.root.position.copy(MOM_STAND); mom.root.rotation.y = yawTo(MOM_STAND, SAM_SEAT); } }
      lookAt(mom, t > CUE.L3 + 1.0 ? V(1.7, 2.2, -1.6) : hp(sam), 0.85);
      setExpr(mom, kf(t, [[0, 0.1], [CUE.L3 + 0.8, 0.7]]), 0);
    } else {
      // ---- night: Sam in bed, whispering to the ceiling; mom at the half-open door
      sam.root.position.set(-5.8, 2.0, -3.9); sam.root.rotation.y = 0; lie(sam, 2.0); sam.root.position.z = -3.9;
      sam.neck.rotation.x = -0.25; setExpr(sam, 0.7, 0);
      mom.root.position.set(4.7, 0, -8.6); mom.root.rotation.y = yawTo(V(4.7, 0, -8.6), V(-5.8, 0, -4)); lookAt(mom, V(-5.8, 2.4, -6), 0.8);
      mom.root.visible = t > 12.2; setExpr(mom, 0.8, 0);
    }
  } else {
    // ---- the real room: Dr. Hale in the armchair, Matt and his mother on the sofa
    doc.root.position.set(BX + 4.2, 0, -1.2); doc.root.rotation.y = -Math.PI / 2; sit(doc, 1.3); reach(doc, 'R', 0.35, -0.4);
    lookAt(doc, hp(matt), 0.8); if (t > CUE.L8 - 0.8 && t < CUE.L8) lookAt(doc, CORNER.clone().add(V(0, 3, 0)), 0.6);
    mmom.root.position.set(BX - 4.4, 0, -2.6); mmom.root.rotation.y = Math.PI / 2; sit(mmom, 1.3); lookAt(mmom, t > CUE.L6 ? hp(matt) : hp(doc), 0.8);
    mmom.armL.rotation.x = -0.5; mmom.armR.rotation.x = -0.4;
    matt.root.position.set(BX - 4.4, 0, -0.2); matt.root.rotation.y = Math.PI / 2; sit(matt, 2.1);
    const mattToCorner = t > CUE.L6 + 1.0 && t < CUE.L6 + 2.6 || t > CUE.L7 - 0.4 && t < CUE.L8 + 0.2;
    lookAt(matt, mattToCorner ? CORNER.clone().add(V(0, 2.5, 0)) : hp(doc), 0.85);
    setExpr(matt, 0.4, 0); setExpr(mmom, 0.3, 0); setExpr(doc, 0, 0.1);
    // ---- the corner: Sam and his mother, pale, fading; she kneels and holds him
    sam.root.position.copy(CORNER).add(V(-0.3, 0, 0.9)); sam.root.rotation.y = yawTo(sam.root.position, V(BX - 4.4, 0, -0.2));
    mom.root.position.copy(CORNER).add(V(0.1, 0, -0.6)); mom.root.rotation.y = yawTo(mom.root.position, sam.root.position) - 0.5;
    if (t > GHOSTS + 1.2) { kneel(mom); reach(mom, 'L', 0.7, -0.3); reach(mom, 'R', 0.7, -0.3); mom.armL.rotation.z = -0.3; mom.armR.rotation.z = -0.6; }
    lookAt(sam, hp(matt), 0.8); lookAt(mom, t < STARE ? hp(sam) : camera.position.clone(), t < STARE ? 0.5 : 1.0, 1.4);
    setExpr(sam, 1, 0); setExpr(mom, t < STARE ? 0.9 : 0.5, 0);
  }
  for (const [c, s] of [[sam, 1], [mom, 2], [doc, 3], [matt, 4], [mmom, 5]]) { blink(c, t, s); speakAll(c, t, CUE); }
  for (const [c, alt] of [[sam, 'samw'], [mom, 'momg']]) { const n = c.name; c.name = alt; const j = speakAll(c, t, CUE); c.name = n; if (j < 0.01) speakAll(c, t, CUE); }
}

// ================================================================ trailer edit
const EDIT = [
  { d: 2.6, s: 0.2, c: () => cam(V(0, 4.4, 6.6), V(0, 4.1, 5.8), V(0, 1.7, -1.6), null, 58, 54, 0.01) },                                // HOOK: Sam and the empty chair
  { d: 1.6, s: 2.5, c: () => cam(V(0.2, 2.8, 2.2), V(0.5, 2.6, 1.8), V(1.7, 1.6, -1.6), null, 46, 40, 0.004) },                             // the empty chair, his POV
  { d: 1.8, s: CUE.L2 - 0.2, c: () => faceCam(mom, 3.6, 3.2, { side: 0.4, fov: 50, tgtUp: -0.4 }) },                                           // L2
  { d: 1.4, s: CUE.L3 - 0.5, c: () => cam(V(-1.0, 3.0, 2.6), V(-0.8, 2.9, 2.2), V(0.6, 1.9, -1.6), null, 50, 46, 0.004) },                    // he looks at the chair
  { d: 2.2, s: CUE.L3 + 0.1, c: () => faceCam(sam, 2.4, 2.0, { side: -0.3, fov: 50, tgtUp: -0.2 }) },                                          // L3 — to her
  { d: 1.6, s: CUE.L3 + 1.8, c: () => faceCam(mom, 2.8, 2.4, { side: -0.3, fov: 50, tgtUp: -0.4 }) },                                         // she looks at the chair
  { d: 1.8, s: NIGHT + 0.6, whoosh: 0, c: () => cam(V(2.0, 6.4, 4.8), V(1.4, 6.0, 4.2), V(-4.8, 2.2, -4.4), null, 56, 52, 0.01) },          // night
  { d: 3.6, s: CUE.L4 - 0.2, c: () => { const h = hp(sam); return cam(h.clone().add(V(0.3, 2.6, 2.4)), h.clone().add(V(0.2, 2.2, 2.0)), h, null, 48, 44, 0.004); } },   // L4 whisper
  { d: 1.6, s: 16.4, c: () => cam(V(1.8, 4.6, -3.4), V(2.2, 4.6, -4.0), V(4.7, 4.4, -8.6), null, 46, 42, 0.004) },                                                   // mom at the door
  { d: 2.4, s: SWITCH, whoosh: 0, c: () => cam(V(BX + 0.2, 6.0, 8.6), V(BX + 0.2, 5.6, 7.8), V(BX + 0.2, 2.6, -2.4), null, 64, 60, 0.01) },   // SAME ROOM. other furniture.
  { d: 2.7, s: CUE.L5 - 0.2, c: () => faceCam(doc, 3.6, 3.2, { side: 0.4, fov: 50, tgtUp: -0.4 }) },                                          // L5
  { d: 3.2, s: CUE.L6 - 0.2, c: () => faceCam(matt, 2.8, 2.4, { side: -0.3, fov: 50, tgtUp: -0.2 }) },                                        // L6 — "With his mom."
  { d: 1.6, s: GHOSTS - 0.2, c: () => cam(V(BX - 2.0, 4.0, -2.6), V(BX - 1.2, 3.8, -3.0), CORNER.clone().add(V(0, 2.0, 0)), null, 50, 42, 0.004) },   // the corner: there they are
  { d: 3.0, s: CUE.L7 - 0.2, c: () => { const h = hp(mom); return cam(V(BX + 0.6, 3.8, -3.6), V(BX + 1.4, 3.7, -3.7), CORNER.clone().add(V(-0.2, 2.6, 0.3)), null, 40, 36, 0.004); } },   // L7
  { d: 1.6, s: CUE.L8 - 0.2, c: () => faceCam(doc, 3.0, 2.6, { side: -0.2, fov: 50, tgtUp: -0.4 }) },                                         // L8
  { d: 1.6, s: CUE.L8 + 1.6, c: () => cam(V(BX - 2.4, 4.2, -2.0), V(BX - 2.0, 4.0, -2.4), CORNER.clone().add(V(0, 1.8, 0)), null, 52, 48, 0.004) },
  { d: 3.0, s: STARE - 0.2, c: () => { const h = hp(mom); return cam(h.clone().add(V(-3.0, 0.6, -0.4)), h.clone().add(V(-2.1, 0.4, -0.3)), h, null, 46, 40, 0.004); } },    // she looks at US
  { d: 1.6, s: BLACK, black: true, c: () => cam(V(BX, 4, 3), V(BX, 4, 3), CORNER, null, 50) },
];
const SFX = [
  { type: 'creak', t: MOM_IN, d: 1.0, gain: -6 }, { type: 'steps', t: MOM_IN + 0.3, d: 1.6, every: 0.45, gain: -10 },
  { type: 'creak', t: 12.0, d: 1.2, gain: -8 }, { type: 'wind', t: NIGHT, d: SWITCH - NIGHT, gain: -14 },
  { type: 'glitch', t: SWITCH - 0.15, d: 0.5, gain: -2 }, { type: 'tick', t: SWITCH + 0.6, d: 18, every: 1, gain: -14 },
  { type: 'drone', t: GHOSTS - 0.4, d: 11, f: 40, gain: -10 },
];
const SPEAKER = { sam: 'SAM', samw: 'SAM', mom: 'MOM', momg: 'MOM', doc: 'DR. HALE', matt: 'MATT' };
run({ CUE, SPEAKER, EDIT, update, REVEAL, SFX, KEY: 32,
  HOOK: { text: 'My son talks to<br>an <b>empty chair.</b>', until: 2.4 }, TAG: 'DARK FICTION · EP 16' });
