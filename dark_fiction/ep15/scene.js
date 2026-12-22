// DARK FICTION — Episode 15: YOUR SENTENCE: 30 SECONDS
// The gavel: "Thirty seconds in prison." The victims' families erupt. The killer smirks: "Are you serious?"
// Into a white cell, a device on his head, a counter starts. At 3 his smirk is gone, at 10 he is crying, at 20 his
// hair is white. At 30 the door opens. He crawls out. "How long was it?" "Thirty seconds." "I lived her life.
// A thousand times. Every time... I killed me." The judge closes the file and opens a new one: "That was for the
// first victim. Forty-six to go." "Please... just kill me." "We are not like you." The door shuts. The counter restarts.
// Rewind clue: crawling out, he whispers what his first victim used to say ("Mommy... leave the hall light on");
// her mother, in the gallery, breaks down.
import {
  THREE, scene, camera, renderer, V, UP, P, cam, faceCam, kf, smooth, clamp, lerp, noise, rng, yawTo,
  makeRoom, TEX, PROPS, HELD, std, box, rbox, cyl, plane, canvasTex, makeChar, hold, stand, sit, walk, lie,
  walkPath, blink, setExpr, speakAll, hp, fwd, lookAt, reach, dust, beam, run,
} from 'engine';

const CUE = { L1: 0.6, L2: 6.0, L3: 25.6, L4: 29.2, L5: 30.8, L6: 32.4, L7: 42.2, L8: 46.2, L9: 48.4 };
const GAVEL = 0.3, ERUPT = 2.4, DRAG = 7.4, SHUT = 9.0, C0 = 9.4, C30 = 23.4, OPEN = 23.6, KNEEL = 28.2, FILE = 40.8, CLOSE = 49.8, BLACK = 51.8, REVEAL = 18.6;
const SEC = t => (t - C0) * 30 / (C30 - C0);           // the counter, compressed
renderer.toneMappingExposure = 1.35;

// ================================================================ the courtroom
makeRoom({ w: 14, d: 9, h: 11, floor: TEX.wood(3, 40, [7, 5]), wall: TEX.wallpaper('#2a3a5a', 'rgba(220,230,255,.12)', 6, [5, 3]), ceil: 0x15161a, skirting: 0x2a1a10 });
scene.add(new THREE.HemisphereLight(0xffeed8, 0x201810, 0.75));
for (const x of [-7, 0, 7]) { const l = new THREE.PointLight(0xffdcb0, 26, 20, 1.3); l.position.set(x, 9.6, 0); scene.add(l); }
const wood = std(0x4a2a16, 0.45), woodD = std(0x2e1a0e, 0.5);
box(9, 3.4, 1.6, wood, 0, 1.7, -6.6); box(9.4, 0.25, 1.9, woodD, 0, 3.45, -6.6);       // the bench
box(3.6, 6.5, 0.2, std(0x6a1a1a, 0.7), 0, 6.4, -8.85);                                  // red panel behind the judge
const seal = plane(2.2, 2.2, new THREE.MeshStandardMaterial({ transparent: true, roughness: 0.5, map: canvasTex(256, 256, (c, w, h) => { c.strokeStyle = '#d8b040'; c.lineWidth = 10; c.beginPath(); c.arc(128, 128, 110, 0, 7); c.stroke(); c.fillStyle = '#d8b040'; c.font = 'bold 40px DejaVu Serif'; c.textAlign = 'center'; c.fillText('LEX', 128, 120); c.font = '22px DejaVu Serif'; c.fillText('SINE · FINE', 128, 160); }, [1, 1]) }), 0, 8.4, -8.7);
box(3.0, 2.4, 1.6, wood, -2.4, 1.2, -2.6);                                               // defendant's table
for (const z of [3.4, 5.8]) { box(9, 1.2, 1.2, wood, -3.6, 0.6, z + 0.6); box(9, 2.2, 0.2, woodD, -3.6, 1.6, z + 1.2); }   // gallery benches
box(9, 2.6, 0.2, woodD, -3.6, 1.3, 2.2);                                                 // the bar
// folders on the bench (the first victim, then the next)
const folderTex = n => canvasTex(256, 192, (c, w, h) => { c.fillStyle = '#d8c89a'; c.fillRect(0, 0, w, h); c.fillStyle = '#6a1a1a'; c.font = 'bold 34px DejaVu Sans'; c.textAlign = 'center'; c.fillText(`VICTIM ${n} / 47`, w / 2, 90); c.font = '20px DejaVu Sans'; c.fillStyle = '#3a2a1a'; c.fillText('STATE v. VICTOR ROSS', w / 2, 140); }, [1, 1]);
const folders = [1, 2].map(n => { const g = new THREE.Group(); scene.add(g); box(1.5, 0.08, 1.1, std(0xc8b888, 0.7), 0, 0, 0, g); plane(1.4, 1.0, new THREE.MeshStandardMaterial({ map: folderTex(n), roughness: 0.7 }), 0, 0.05, 0, 0, g).rotation.x = -Math.PI / 2; return g; });
const gavel = new THREE.Group(); { cyl(0.16, 0.16, 0.7, woodD, 0, 0, 0, gavel, 14).rotation.z = Math.PI / 2; cyl(0.05, 0.05, 1.0, wood, 0, -0.5, 0, gavel, 8); }

// ================================================================ the cell (in the courtroom's corner): white, too bright
const CX = 8.6, CZ = -3.0;
const cellOut = std(0x5a6068, 0.35, 0.7), cellIn = new THREE.MeshStandardMaterial({ color: 0xf4f6f8, roughness: 0.6, emissive: 0x9aa0a8, emissiveIntensity: 0.25 });
const cell = new THREE.Group(); cell.position.set(CX, 0, CZ); scene.add(cell);
const wallC = (w, h, d, x, y, z) => { box(w, h, d, cellOut, x, y, z, cell); box(w - (d < w ? 0.05 : -0.02), h, d - 0.02, cellIn, x + (d < w ? 0 : (x > 0 ? -0.04 : 0.04)), y, z + (d < w ? (z > 0 ? -0.04 : 0.04) : 0), cell); };
box(4.6, 8, 0.3, cellOut, 0, 4, -2.3, cell); box(4.6, 8, 0.05, cellIn, 0, 4, -2.13, cell);
box(4.6, 8, 0.3, cellOut, 0, 4, 2.3, cell); box(4.6, 8, 0.05, cellIn, 0, 4, 2.13, cell);
box(0.3, 8, 4.6, cellOut, 2.3, 4, 0, cell); box(0.05, 8, 4.6, cellIn, 2.13, 4, 0, cell);
box(0.3, 1.6, 4.6, cellOut, -2.3, 7.2, 0, cell); box(0.05, 1.6, 4.6, cellIn, -2.13, 7.2, 0, cell);                     // west wall above the door
box(0.3, 6.4, 1.0, cellOut, -2.3, 3.2, -1.8, cell); box(0.3, 6.4, 1.0, cellOut, -2.3, 3.2, 1.8, cell);
box(4.6, 0.3, 4.6, cellOut, 0, 8.1, 0, cell);
plane(4.2, 4.2, cellIn, 0, 0.02, 0, 0, cell).rotation.x = -Math.PI / 2;
const cellL = new THREE.PointLight(0xe8f0ff, 30, 9, 1.2); cellL.position.set(0, 7.4, 0); cell.add(cellL);
const door = PROPS.door(CX - 2.3, CZ, Math.PI / 2, { color: '#7a8088', w: 2.6, h: 6.4 });
box(0.6, 0.4, 0.1, std(0x111111), 1.3, 5.2, 0.12, door.pivot);
const chair = new THREE.Group(); chair.position.set(0.4, 0, 0); cell.add(chair);
box(1.8, 0.3, 1.8, std(0x8a9098, 0.3, 0.7), 0, 1.4, 0, chair); box(0.3, 2.8, 1.8, std(0x8a9098, 0.3, 0.7), 0.85, 2.8, 0, chair); box(1.4, 1.3, 1.4, std(0x6a7078, 0.4, 0.6), 0, 0.65, 0, chair);
const counter = PROPS.screen(1.9, 0.9, -2.1, 7.1, 0, Math.PI / 2, cell, 512);
function drawCounter(txt, col = '#ff3040') { counter.draw((c, w, h) => { c.fillStyle = '#05060a'; c.fillRect(0, 0, w, h); c.fillStyle = col; c.font = 'bold 150px DejaVu Sans Mono'; c.textAlign = 'center'; c.fillText(txt, w / 2, h * 0.72); }); }
let lastC = '';

// ================================================================ cast
const killer = makeChar('killer', { face: 'killer', top: 'orange', legs: 'orange', shoe: '#e8e6e0', seed: 150 });
const old = makeChar('old', { face: 'old', top: 'orange', legs: 'orange', shoe: '#e8e6e0', seed: 150 });
const judge = makeChar('judge', { face: 'judge', top: 'black', legs: 'black', coat: 'black', necklace: '#e8e8e8', glasses: true, glassesColor: '#c8a040', earrings: '#d4af37', seed: 151 });
const mom = makeChar('mom', { face: 'mom', top: 'teal', legs: 'navy', scarf: 'mustard', earrings: '#d4af37', seed: 152 });
const dad = makeChar('dad', { face: 'dad', top: 'crimson', legs: 'khaki', coat: 'brown', seed: 153 });
const g1 = makeChar('g1', { face: 'g1', top: 'emerald', legs: 'navy', vest: 'cream', glasses: true, seed: 154 });
const g2 = makeChar('g2', { face: 'g2', top: 'sky', legs: 'denim', hat: { type: 'cap', color: 'red' }, child: true, seed: 155 });
const guard = makeChar('guard', { face: 'guard', top: 'navy', legs: 'navy', hat: { type: 'cap', color: 'black' }, badge: true, gloves: true, seed: 156 });
hold(judge, 'R', gavel); gavel.position.set(0, -0.1, 0.2);
// the device: a ring on the head, blinking lights, cables to the ceiling; and tears
function device(c) {
  const g = new THREE.Group(); c.head.add(g); g.position.y = 0.55;
  rbox(1.6, 0.3, 1.6, 0.1, std(0xd8dde4, 0.3, 0.6), 0, 0, 0, g);
  const leds = []; for (let i = 0; i < 6; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.06, 8, 6), new THREE.MeshBasicMaterial({ color: 0xff2030, toneMapped: false })); const a = i / 6 * Math.PI * 2; m.position.set(Math.cos(a) * 0.82, 0.05, Math.sin(a) * 0.82); g.add(m); leds.push(m); }
  for (const x of [-0.4, 0.4]) cyl(0.04, 0.04, 3.2, std(0x111111), x, 1.7, -0.3, g, 6);
  const tears = [-0.27, 0.27].map(x => plane(0.035, 0.32, new THREE.MeshBasicMaterial({ color: 0xdff0ff, transparent: true, opacity: 0.45, toneMapped: false }), x, -0.3, 0.7, 0, c.head));
  return { g, leds, tears };
}
const devK = device(killer), devO = device(old);
const momTears = [-0.27, 0.27].map(x => plane(0.035, 0.32, new THREE.MeshBasicMaterial({ color: 0xdff0ff, transparent: true, opacity: 0.45, toneMapped: false }), x, -0.3, 0.7, 0, mom.head));
const GALLERY = [[mom, V(-3.6, 0, 3.9)], [dad, V(-5.8, 0, 3.9)], [g1, V(-1.4, 0, 3.9)], [g2, V(-4.6, 0, 6.3)]];
const K0 = V(-2.4, 0, -0.6), DOOR_OUT = V(CX - 3.6, 0, CZ), KNEEL_AT = V(2.6, 0, -2.6), SEAT = V(CX + 0.4, 0, CZ);

function seatIn(c) { c.root.position.copy(SEAT); c.root.rotation.y = -Math.PI / 2; sit(c, 1.55); c.armL.rotation.x = c.armR.rotation.x = -0.9; c.elbowL.rotation.x = c.elbowR.rotation.x = -0.4; }
function crawl(c, k) {     // on hands and knees
  c.root.rotation.order = 'YXZ'; c.root.rotation.x = 1.15; c.root.position.y = 1.15;
  c.thighL.rotation.x = c.thighR.rotation.x = -1.35; c.kneeL.rotation.x = c.kneeR.rotation.x = 1.4;
  const s = Math.sin(k * 9); c.armL.rotation.x = -1.2 + 0.35 * s; c.armR.rotation.x = -1.2 - 0.35 * s; c.thighL.rotation.x += 0.2 * s; c.thighR.rotation.x -= 0.2 * s;
  c.neck.rotation.x = -0.7;
}
function kneel(c) { c.hips.position.y = 1.0; c.kneeL.rotation.x = c.kneeR.rotation.x = 1.55; c.thighL.rotation.x = c.thighR.rotation.x = -0.05; c.torso.rotation.x = 0.18; }

// ================================================================ blocking
function update(t) {
  for (const c of [killer, old, judge, mom, dad, g1, g2, guard]) { stand(c); c.root.visible = true; c.root.rotation.x = 0; }
  // ---- the judge, high behind the bench
  judge.root.position.set(0, 1.9, -7.7); judge.root.rotation.y = 0; sit(judge, 1.3);
  const gv = kf(t, [[0, 0.7], [GAVEL - 0.15, 1], [GAVEL, 0], [GAVEL + 0.4, 0.2], [2, 0]]);
  judge.armR.rotation.x = -0.9 - 1.0 * gv; judge.elbowR.rotation.x = -0.6; gavel.visible = t < 4;
  if (t > 4) { judge.armR.rotation.x = judge.armL.rotation.x = -1.0; judge.elbowR.rotation.x = judge.elbowL.rotation.x = -0.6; }
  lookAt(judge, t < SHUT ? hp(killer) : t < OPEN ? V(CX, 5, CZ) : hp(old), 0.75);
  if (t > FILE - 0.4 && t < FILE + 1.4) { lookAt(judge, V(0.6, 3.5, -6.2), 0.9); reach(judge, 'R', 0.7, -0.6); reach(judge, 'L', 0.7, -0.6); }
  setExpr(judge, 0, kf(t, [[0, 0.2], [CUE.L9, 0.35]]));
  // folders
  const f = smooth(clamp((t - FILE) / 0.9));
  folders[0].position.set(0.8 + 3.2 * f, 3.62 + 0.4 * Math.sin(f * Math.PI), -6.2); folders[0].visible = f < 1;
  folders[1].position.set(0.8 - 3.2 * (1 - f), 3.62 + 0.4 * Math.sin(f * Math.PI), -6.2); folders[1].visible = f > 0;
  // ---- the gallery: seated, then up in fury
  const up = kf(t, [[ERUPT - 0.2, 0], [ERUPT + 0.3, 1], [7.0, 1], [7.8, 0]]);
  GALLERY.forEach(([c, p], i) => {
    c.root.position.copy(p); c.root.rotation.y = Math.PI;
    if (up < 0.5) sit(c, c === g2 ? 1.25 : 1.3);
    else { const s = Math.sin(t * 7 + i * 2); c.armR.rotation.x = -2.3 + 0.3 * s; c.armL.rotation.x = -0.8 - 0.6 * Math.max(0, s); c.elbowR.rotation.x = -0.5; }
    lookAt(c, t < SHUT ? hp(killer) : t < OPEN ? V(CX, 4, CZ) : hp(old), 0.8);
    setExpr(c, c === mom ? kf(t, [[0, 0.5], [ERUPT, 0.2], [CUE.L3, 0.4], [CUE.L3 + 1.0, 1], [60, 1]]) : 0.4, kf(t, [[ERUPT - 0.2, 0], [ERUPT + 0.3, 1], [8, 0.5], [CUE.L3, 0.2]]));
    blink(c, t, 10 + i);
  });
  momTears.forEach(m => m.visible = t > CUE.L3 + 1.2);
  // ---- the guard: beside him, then drags him to the cell
  guard.root.position.set(-4.4, 0, -0.4); guard.root.rotation.y = Math.PI;
  // ---- the killer, before the cell
  const inCell = t > SHUT - 0.1 && t < OPEN;
  if (t < DRAG) {
    killer.root.position.copy(K0); killer.root.rotation.y = Math.PI; old.root.visible = false;
    lookAt(killer, t < ERUPT + 1.2 ? hp(judge) : t < CUE.L2 - 0.3 ? hp(mom) : hp(judge), 0.8);
    killer.armL.rotation.x = killer.armR.rotation.x = -0.5; killer.armL.rotation.z = 0.35; killer.armR.rotation.z = -0.35;     // cuffed in front
  } else if (t < SHUT) {
    walkPath(killer, t, DRAG, SHUT - 0.2, [K0, V(1.0, 0, -0.6), DOOR_OUT, V(CX, 0, CZ)], { speed: 7 }); old.root.visible = false;
    walkPath(guard, t, DRAG, SHUT - 0.2, [V(-4.4, 0, -0.4), V(-0.6, 0, 0.6), V(CX - 4.6, 0, CZ + 1.4)], { speed: 7 });
    reach(guard, 'R', 0.7, 0.1);
  }
  if (inCell) {
    const s = SEC(t), aged = s >= 20;
    const c = aged ? old : killer; (aged ? killer : old).root.visible = false;
    seatIn(c); lookAt(c, V(CX - 2.1, 7.1, CZ), 0.6 + 0.2 * Math.sin(t * 3));
    c.root.position.x += 0.04 * Math.sin(t * 31) * clamp((s - 3) / 6);
    setExpr(c, clamp((s - 2.5) / 3), 0); c.neck.rotation.x += s > 10 ? 0.25 : 0;
  }
  if (t >= OPEN) {
    killer.root.visible = false;
    if (t < CLOSE - 0.4) {
      if (t < KNEEL) { const k = smooth(clamp((t - OPEN - 0.3) / (KNEEL - OPEN - 0.3))); old.root.position.copy(V(CX - 0.6, 0, CZ).lerp(KNEEL_AT, k)); old.root.rotation.y = -Math.PI / 2 - 0.15; crawl(old, t); old.neck.rotation.x = -0.4; }
      else { old.root.position.copy(KNEEL_AT); old.root.rotation.y = yawTo(KNEEL_AT, V(0, 0, -7.7)); kneel(old); lookAt(old, hp(judge), 0.8); if (t > CUE.L8 - 0.3 && t < CUE.L9) { reach(old, 'L', 0.8, 0.5); reach(old, 'R', 0.8, 0.5); } }
    } else seatIn(old);
    setExpr(old, 1, 0);
  }
  [devK, devO].forEach(d => { d.g.visible = inCell || t > CLOSE - 0.4; d.leds.forEach((m, i) => m.visible = Math.sin(t * 12 + i) > 0); d.tears.forEach(m => m.visible = (inCell && SEC(t) > 10) || t >= OPEN); });
  devO.g.visible = devO.g.visible && t > CLOSE - 0.4 || (inCell && SEC(t) >= 20);
  // ---- the door and the counter
  door.pivot.rotation.y = t < SHUT - 0.6 ? 0 : t < SHUT ? -1.6 * (1 - smooth(clamp((t - SHUT + 0.6) / 0.6))) : t < OPEN ? 0 : t < CLOSE ? -1.6 * smooth(clamp((t - OPEN) / 0.7)) : -1.6 * (1 - smooth(clamp((t - CLOSE) / 0.6)));
  if (t > DRAG && t < SHUT - 0.6) door.pivot.rotation.y = -1.6;
  let txt = '00:00';
  if (t > C0 && t < OPEN) txt = `00:${String(Math.min(30, Math.floor(SEC(t)))).padStart(2, '0')}`;
  else if (t >= OPEN && t < CLOSE + 0.6) txt = '00:30';
  else if (t >= CLOSE + 0.6) txt = `00:0${Math.min(9, Math.floor(t - CLOSE - 0.6))}`;
  if (txt !== lastC) { drawCounter(txt); lastC = txt; }
  cellL.intensity = inCell ? 30 + 12 * Math.sin(t * 40) * clamp((SEC(t) - 12) / 8) : 30;
  for (const [c, s] of [[judge, 4], [killer, 3], [old, 99]]) { blink(c, t, s); speakAll(c, t, CUE); }
}

// ================================================================ trailer edit
const inCellCam = (fn) => () => fn(V(CX, 0, CZ));
const EDIT = [
  { d: 2.4, s: 0.0, c: () => { const h = hp(judge); return cam(h.clone().add(V(1.4, -1.0, 3.6)), h.clone().add(V(1.1, -0.9, 3.0)), h.clone().add(V(0, -0.6, 0)), null, 50, 44, 0.03); } },   // HOOK: the gavel
  { d: 1.8, s: ERUPT, whoosh: 0, c: () => cam(V(1.5, 6.0, -3.2), V(1.0, 5.8, -2.8), V(-3.8, 3.6, 4.6), null, 56, 54, 0.02) },                         // the families erupt
  { d: 1.6, s: 4.2, c: () => faceCam(mom, 3.0, 2.6, { side: 0.4, fov: 50, tgtUp: -0.3 }) },
  { d: 1.5, s: CUE.L2 - 0.1, c: () => faceCam(killer, 3.2, 2.8, { side: -0.5, fov: 50, tgtUp: -0.3 }) },                                            // L2
  { d: 2.0, s: DRAG, c: () => cam(V(1.6, 5.2, 3.6), V(2.2, 5.0, 3.0), killer.root.position.clone().add(V(0, 3.0, 0)), null, 56, 54, 0.01) },                                      // into the cell
  { d: 1.6, s: C0, c: () => cam(V(CX + 1.9, 6.4, CZ + 1.6), V(CX + 1.8, 6.3, CZ + 1.4), V(CX - 2.1, 6.4, CZ), null, 56, 52, 0.004) },               // the device, the counter starts
  { d: 1.8, s: 10.9, c: () => faceCam(killer, 2.0, 1.7, { side: 0.3, fov: 58, tgtUp: -0.3 }) },                                                       // 3 s: the smirk is gone
  { d: 1.0, s: 13.1, c: () => cam(V(CX + 1.2, 6.9, CZ + 0.4), V(CX + 0.9, 7.0, CZ + 0.3), V(CX - 2.1, 7.1, CZ), null, 54, 50, 0.004) },               // 00:09 → 00:10
  { d: 2.2, s: 14.2, c: () => faceCam(killer, 1.8, 1.5, { side: -0.2, fov: 58, tgtUp: -0.3 }) },                                                      // crying
  { d: 1.6, s: 16.6, c: () => cam(V(CX - 1.6, 7.6, CZ + 1.6), V(CX - 1.5, 7.7, CZ + 1.5), V(CX + 0.4, 2.4, CZ), null, 62, 60, 0.02) },                // above him, the light flickers
  { d: 2.2, s: 18.7, c: () => faceCam(old, 2.0, 1.6, { side: 0.2, fov: 58, tgtUp: -0.2 }) },                                                          // 20 s: white hair
  { d: 2.2, s: 20.9, c: () => cam(V(CX + 1.2, 6.9, CZ + 0.4), V(CX + 0.8, 7.0, CZ + 0.3), V(CX - 2.1, 7.1, CZ), null, 54, 48, 0.004) },               // 30
  { d: 1.9, s: OPEN - 0.1, whoosh: 0, c: () => cam(V(-0.4, 4.0, 3.0), V(0.2, 3.6, 2.4), V(CX - 2.6, 2.2, CZ), null, 54, 50, 0.01) },                  // the door opens; he crawls out
  { d: 2.6, s: CUE.L3 - 0.1, c: () => { const h = hp(old); return cam(h.clone().add(V(-2.6, -1.4, -0.6)), h.clone().add(V(-2.2, -1.3, -0.5)), h, null, 52, 48, 0.006); } },   // L3 whisper
  { d: 1.4, s: CUE.L3 + 2.3, c: () => faceCam(mom, 2.8, 2.4, { side: -0.3, fov: 50, tgtUp: -0.3 }) },                                                // her mother breaks down
  { d: 1.6, s: CUE.L4 - 0.1, c: () => faceCam(old, 2.6, 2.3, { side: 0.4, fov: 52, tgtUp: -0.2 }) },                                                 // L4
  { d: 1.5, s: CUE.L5 - 0.1, c: () => faceCam(judge, 3.4, 3.0, { side: -0.3, fov: 50, tgtUp: -0.3 }) },                                              // L5
  { d: 4.3, s: CUE.L6 - 0.1, c: () => faceCam(old, 3.0, 2.0, { side: -0.3, fov: 52, tgtUp: -0.2 }) },                                                // L6
  { d: 4.2, s: CUE.L6 + 4.2, c: () => cam(V(-3.4, 4.4, 1.6), V(-3.0, 4.3, 1.2), V(2.6, 3.4, -2.6), null, 50, 46, 0.004) },                            // ...the gallery listens
  { d: 1.4, s: FILE, c: () => cam(V(0.6, 6.0, -3.8), V(0.6, 5.8, -4.2), V(0.6, 3.6, -6.2), null, 50, 46, 0.004) },                                     // the file: VICTIM 1 → 2 / 47
  { d: 3.6, s: CUE.L7 - 0.1, c: () => faceCam(judge, 3.6, 3.0, { side: 0.4, fov: 50, tgtUp: -0.3 }) },                                              // L7
  { d: 2.0, s: CUE.L8 - 0.2, c: () => faceCam(old, 2.4, 2.0, { side: 0.3, fov: 52, tgtUp: -0.2 }) },                                                // L8
  { d: 1.5, s: CUE.L9 - 0.1, c: () => faceCam(judge, 2.8, 2.6, { side: 0.0, fov: 48, tgtUp: -0.3 }) },                                              // L9
  { d: 2.0, s: CLOSE - 0.2, c: () => cam(V(CX + 1.9, 6.0, CZ + 1.6), V(CX + 1.8, 6.0, CZ + 1.4), V(CX - 2.1, 5.6, CZ), null, 58, 54, 0.004) },         // the door closes; 00:00
  { d: 1.6, s: BLACK, black: true, c: () => cam(V(CX + 1.8, 6.0, CZ + 1.4), V(CX + 1.8, 6.0, CZ + 1.4), V(CX - 2.1, 5.6, CZ), null, 54) },
];
const SFX = [
  { type: 'knock', t: GAVEL, gain: 8 }, { type: 'crowd', t: ERUPT, d: 4.6, gain: 2 }, { type: 'steps', t: DRAG, d: 1.6, every: 0.4, gain: -6 },
  { type: 'thud', t: SHUT, gain: 4 }, { type: 'hum', t: C0, d: OPEN - C0, f: 60, gain: -6 }, { type: 'tick', t: C0, d: OPEN - C0, every: 14 / 30, gain: -4 },
  { type: 'glitch', t: 18.6, d: 0.5, gain: -4 }, { type: 'creak', t: OPEN, d: 1.0, gain: -4 }, { type: 'drone', t: OPEN, d: 28, f: 36, gain: -10 },
  { type: 'click', t: FILE + 0.2, gain: -4 }, { type: 'thud', t: CLOSE + 0.5, gain: 4 }, { type: 'tick', t: CLOSE + 0.6, d: 1.6, every: 1, gain: -4 },
];
const SPEAKER = { judge: 'JUDGE', killer: 'VICTOR', old: 'VICTOR' };
run({ CUE, SPEAKER, EDIT, update, REVEAL, SFX, KEY: 40,
  HOOK: { text: 'He killed 47 people.<br>His sentence: <b>30 seconds.</b>', until: 2.4 }, TAG: 'DARK FICTION · EP 15' });
