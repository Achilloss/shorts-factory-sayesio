// DARK FICTION — Episode 2: CUSTODY
// Two parents, one sick child, a cloning booth. Both parents "win custody". The original is kept
// behind glass. Hook: Eli's hand on the booth glass. Rewind clue: the mother never touches him in
// court, and the judge's folder reads "ORIGINAL — CARE COST: HIGH".
import {
  THREE, scene, camera, renderer, keyL, LINES, V, UP, P, cam, faceCam, kf, smooth, clamp, lerp, noise, yawTo,
  makeRoom, TEX, PROPS, HELD, std, box, rbox, cyl, plane, canvasTex, fabric, makeChar, hold, stand, sit, kneel, walk, runCycle as runPose,
  walkPath, blink, setExpr, speakAll, hp, fwd, lookAt, reach, dust, beam, run,
} from 'engine';

const CUE = { L1: 8.6, L2: 11.0, L3: 26.0, L4: 27.8, L5: 30.7, L6: 32.3 };
const REVEAL = 25.0, FLASH = 15.5;
renderer.toneMappingExposure = 1.55;

// ================================================================ LAB (origin)
const lab = new THREE.Group(); scene.add(lab);
makeRoom({ w: 11, d: 9, h: 10, floor: TEX.tiles('#c9ced2', '#b9bfc4', 64, [5, 5]), wall: TEX.plaster('#9aa4ad', 7, [4, 2]), ceil: 0xc8ccd0, skirting: 0x6a737c, parent: lab });
const labHemi = new THREE.HemisphereLight(0xdfe8ff, 0x40464c, 0.75); scene.add(labHemi);
const ceilMat = new THREE.MeshBasicMaterial({ color: 0xeaf4ff, toneMapped: false });
for (const [x, z] of [[-5, -4], [5, -4], [-5, 3], [5, 3], [0, 0]]) {
  plane(3.2, 1.0, ceilMat, x, 9.95, z, 0, lab).rotation.x = Math.PI / 2;
  const l = new THREE.PointLight(0xe4eeff, 17, 16, 1.6); l.position.set(x, 9, z); scene.add(l);
}
const labKey = new THREE.DirectionalLight(0xdbe6ff, 1.2); labKey.position.set(6, 14, 8); labKey.target.position.set(0, 0, -2);
labKey.castShadow = true; labKey.shadow.mapSize.set(2048, 2048); Object.assign(labKey.shadow.camera, { left: -12, right: 12, top: 12, bottom: -12 }); labKey.shadow.bias = -0.0004;
scene.add(labKey, labKey.target);

// booth: metal base + top ring, glass cylinder (front half slides up)
const BOOTH = V(0, 0, -3), BR = 1.95;
const metal = std(0x9aa3ab, 0.3, 0.85), dark = std(0x23272c, 0.4, 0.6);
cyl(BR + 0.35, BR + 0.45, 0.5, metal, BOOTH.x, 0.25, BOOTH.z, lab, 48);
cyl(BR + 0.35, BR + 0.35, 0.6, metal, BOOTH.x, 7.3, BOOTH.z, lab, 48);
const glowRing = new THREE.Mesh(new THREE.TorusGeometry(BR + 0.1, 0.07, 8, 64), new THREE.MeshBasicMaterial({ color: 0x5fe8ff, toneMapped: false }));
glowRing.rotation.x = Math.PI / 2; glowRing.position.set(BOOTH.x, 0.55, BOOTH.z); lab.add(glowRing);
const glowRing2 = glowRing.clone(); glowRing2.position.y = 7.0; lab.add(glowRing2);
const glassMat = new THREE.MeshStandardMaterial({ color: 0xbfefff, roughness: 0.05, metalness: 0.2, transparent: true, opacity: 0.16, side: THREE.DoubleSide, depthWrite: false });
const backGlass = new THREE.Mesh(new THREE.CylinderGeometry(BR, BR, 6.5, 48, 1, true, Math.PI / 2, Math.PI), glassMat); backGlass.position.set(BOOTH.x, 3.75, BOOTH.z); lab.add(backGlass);
const frontGlass = new THREE.Mesh(new THREE.CylinderGeometry(BR, BR, 6.5, 48, 1, true, -Math.PI / 2, Math.PI), glassMat); frontGlass.position.set(BOOTH.x, 3.75, BOOTH.z); lab.add(frontGlass);
for (const a of [0.5, 2.6, 3.7, 5.8]) box(0.14, 6.6, 0.14, metal, BOOTH.x + Math.sin(a) * (BR + 0.05), 3.75, BOOTH.z + Math.cos(a) * (BR + 0.05), lab);
const boothLight = new THREE.PointLight(0x6fe9ff, 0, 12, 1.5); boothLight.position.set(BOOTH.x, 4, BOOTH.z); scene.add(boothLight);

// console with screens and the big button
const CONSOLE = V(6.6, 0, -0.4);
const con = new THREE.Group(); con.position.copy(CONSOLE); con.rotation.y = -Math.PI / 2; lab.add(con);
rbox(4.2, 2.4, 1.6, 0.08, dark, 0, 1.2, 0, con);
const conTop = rbox(4.2, 0.12, 1.9, 0.04, metal, 0, 2.45, 0.1, con); conTop.rotation.x = -0.25;
const scr = PROPS.screen(2.4, 1.4, 0, 3.8, -0.4, 0, con);
const drawScreen = (k, txt) => scr.draw((c, w, h) => {
  c.fillStyle = '#04131c'; c.fillRect(0, 0, w, h);
  c.strokeStyle = '#33d6ff'; c.lineWidth = 3; c.strokeRect(10, 10, w - 20, h - 20);
  c.fillStyle = '#5fe8ff'; c.font = 'bold 38px DejaVu Sans'; c.fillText('REPLICATION', 30, 60);
  c.font = '26px DejaVu Sans'; c.fillText('SUBJECT: ELI HALE  (8)', 30, 105); c.fillText('COPIES: 2', 30, 140);
  c.fillStyle = '#123'; c.fillRect(30, 180, w - 60, 34); c.fillStyle = '#5fe8ff'; c.fillRect(30, 180, (w - 60) * k, 34);
  c.font = 'bold 30px DejaVu Sans'; c.fillStyle = txt === 'COMPLETE' ? '#7dff9a' : '#ffd25f'; c.fillText(txt, 30, 260);
});
drawScreen(0, 'READY');
const startBtn = cyl(0.18, 0.2, 0.12, std(0x23c45a, 0.3, 0, { emissive: 0x23c45a, emissiveIntensity: 0.6 }), -0.9, 2.55, 0.3, con, 20);
// compartment (the original is kept here): a cell with a glass front behind a metal shutter
const CELL = V(5.6, 0, -7.4);
const cell = new THREE.Group(); cell.position.copy(CELL); lab.add(cell);
box(3.6, 7.6, 0.3, dark, 0, 3.8, -1.4, cell); box(0.3, 7.6, 3.0, dark, -1.8, 3.8, 0, cell); box(0.3, 7.6, 3.0, dark, 1.8, 3.8, 0, cell);
box(3.9, 0.4, 3.2, metal, 0, 7.8, 0, cell); box(3.9, 0.3, 3.2, metal, 0, 0.15, 0, cell);
const cellGlass = plane(3.3, 6.6, glassMat, 0, 3.8, 1.35, 0, cell);
const cellLight = new THREE.PointLight(0xbfd8ff, 7, 6, 1.6); cellLight.position.set(CELL.x, 6.8, CELL.z); scene.add(cellLight);
const shutter = box(3.5, 6.8, 0.12, std(0x5d666e, 0.45, 0.7), 0, 3.8, 1.55, cell);
for (let i = 0; i < 9; i++) box(3.5, 0.05, 0.03, std(0x3a4148, 0.5, 0.5), 0, 0.7 + i * 0.75, 0.08, shutter);
const panel = box(0.9, 1.3, 0.2, std(0x2a2f35, 0.4, 0.5), 2.45, 3.9, 1.0, cell);
const killBtn = cyl(0.2, 0.22, 0.14, std(0xd0261e, 0.35, 0, { emissive: 0xd0261e, emissiveIntensity: 0.8 }), 2.45, 3.9, 1.15, cell, 20);
killBtn.rotation.x = Math.PI / 2;
{ const lbl = PROPS.screen(0.8, 0.28, 2.45, 4.75, 1.11, 0, cell, 256); lbl.draw((c, w, h) => { c.fillStyle = '#111'; c.fillRect(0, 0, w, h); c.fillStyle = '#ff3a2e'; c.font = 'bold 52px DejaVu Sans'; c.textAlign = 'center'; c.fillText('DISPOSE', w / 2, h * 0.75); }); }
// lab dressing: cabinets, wall signage
for (let i = 0; i < 4; i++) box(1.9, 4.2, 1.2, std(0xd7dde2, 0.5, 0.3), -9.6, 2.1, -6 + i * 2.05, lab);
{ const s = PROPS.screen(4, 0.9, -3.5, 8.3, -8.83, 0, lab, 512); s.draw((c, w, h) => { c.fillStyle = '#e9eef2'; c.fillRect(0, 0, w, h); c.fillStyle = '#1b3a52'; c.font = 'bold 64px DejaVu Sans'; c.fillText('GENESIS FAMILY SERVICES', 18, 78); }); s.mesh.material.toneMapped = true; }

// ================================================================ COURT (flashback, x = 80)
const CX = 80;
const court = new THREE.Group(); court.position.x = CX; scene.add(court);
makeRoom({ w: 11, d: 9, h: 10, floor: TEX.wood(21, 60), wall: TEX.wallpaper('#4a3424', 'rgba(150,110,60,.2)', 9), ceil: 0x221a14, parent: court });
const courtWarm = new THREE.PointLight(0xffd2a0, 30, 26, 1.4); courtWarm.position.set(CX, 8.5, -1); scene.add(courtWarm);
const courtSun = new THREE.SpotLight(0xffe2b0, 220, 40, 0.5, 0.7, 1.2); courtSun.position.set(CX + 10, 9, 6); courtSun.target.position.set(CX - 1, 0, -2);
courtSun.castShadow = true; courtSun.shadow.mapSize.set(1024, 1024); scene.add(courtSun, courtSun.target);
beam(V(CX + 10.5, 8.6, 6), V(CX - 1, 0, -2), { color: 0xffd9a0, opacity: 0.045 });
const courtDust = dust(V(CX + 4, 4.5, 2), V(10, 8, 8), { color: 0xffe6c0, n: 500 });
const wood = std(0x4a2c18, 0.45);
// judge's bench + folder
const bench = new THREE.Group(); bench.position.set(CX, 0, -6.0); scene.add(bench);
rbox(8, 3.6, 1.6, 0.06, wood, 0, 1.8, 0, bench); rbox(8.4, 0.2, 2.0, 0.05, wood, 0, 3.65, -0.1, bench);
box(7.2, 2.6, 0.05, std(0x3a2210, 0.5), 0, 1.8, 0.82, bench);
const folder = PROPS.photo(1.5, 1.05, (c, w, h) => {
  c.fillStyle = '#d9c79a'; c.fillRect(0, 0, w, h); c.fillStyle = '#7a1a12'; c.font = 'bold 30px DejaVu Sans'; c.textAlign = 'center';
  c.fillText('ORIGINAL', w / 2, 70); c.font = 'bold 19px DejaVu Sans'; c.fillText('CARE COST: HIGH', w / 2, 112);
  c.strokeStyle = '#7a1a12'; c.lineWidth = 4; c.strokeRect(20, 30, w - 40, 100);
});
folder.position.set(CX + 1.6, 3.79, -5.4); folder.rotation.x = -Math.PI / 2 + 0.5; scene.add(folder);
PROPS.frame(2.2, 2.8, CX, 7.0, -8.8, 0, (c, w, h) => { c.fillStyle = '#1e2a3a'; c.fillRect(0, 0, w, h); c.fillStyle = '#d4af37'; c.beginPath(); c.arc(w / 2, h * 0.45, w * 0.3, 0, 7); c.fill(); c.fillStyle = '#1e2a3a'; c.fillRect(w * 0.47, h * 0.2, w * 0.06, h * 0.5); });
// tables for each parent, the boy's little chair between them
PROPS.table(CX - 4.5, -1.2, { w: 3.6, d: 1.8, h: 2.5, mat: wood });
PROPS.table(CX + 4.5, -1.2, { w: 3.6, d: 1.8, h: 2.5, mat: wood });
const kidChair = PROPS.chair(CX, 3.0, Math.PI, { mat: std(0x5a3a22, 0.5) }); kidChair.scale.setScalar(0.62);

// ================================================================ cast (vivid, distinct colours)
const eli = makeChar('eli', { face: 'eli', child: true, top: 'sky', legs: 'denim', shoe: '#e8e6e0', seed: 10, hair: { color: '#7a5230', style: 'short' } });
const cloneA = makeChar('cloneA', { face: 'eli', child: true, top: 'sky', legs: 'denim', shoe: '#e8e6e0', seed: 10, hair: { color: '#7a5230', style: 'short' } });
const cloneB = makeChar('cloneB', { face: 'eli', child: true, top: 'sky', legs: 'denim', shoe: '#e8e6e0', seed: 10, hair: { color: '#7a5230', style: 'short' } });
const eliCourt = makeChar('eliCourt', { face: 'eli', child: true, top: 'sky', legs: 'denim', shoe: '#e8e6e0', seed: 10, hair: { color: '#7a5230', style: 'short' } });
const tech = makeChar('tech', { face: 'tech', top: 'white', legs: 'charcoal', coat: 'white', gloves: 'teal', glasses: 'clear', shoe: '#e8e6e0', seed: 20 });
const mom = makeChar('mom', { face: 'mom', top: 'crimson', legs: 'crimson', shoe: '#1a1a1e', seed: 30, necklace: '#d4af37', earrings: '#d4af37', hair: { color: '#5a3a22', style: 'long' } });
const dad = makeChar('dad', { face: 'dad', top: 'navy', legs: 'navy', suit: '#141c38', tie: 'mustard', seed: 40, watch: true, hair: { color: '#4a3020', style: 'short' } });
const judge = makeChar('judge', { face: 'judge', top: 'black', legs: 'black', seed: 50, hair: { color: '#c9c6c0', style: 'buzz' } });
// court copies of the parents (same people, earlier)
const momC = makeChar('momC', { face: 'mom', top: 'crimson', legs: 'crimson', shoe: '#1a1a1e', seed: 30, necklace: '#d4af37', earrings: '#d4af37', hair: { color: '#5a3a22', style: 'long' } });
const dadC = makeChar('dadC', { face: 'dad', top: 'navy', legs: 'navy', suit: '#141c38', tie: 'mustard', seed: 40, watch: true, hair: { color: '#4a3020', style: 'short' } });
eli.face.tint.setRGB(0.8, 0.84, 0.92);                 // the original: pale
for (const c of [cloneA, cloneB]) c.face.tint.setRGB(1.08, 1.0, 0.97);   // copies: rosy
const hanky = PROPS.photo(0.42, 0.42, (c, w, h) => { c.fillStyle = '#f4f2ec'; c.fillRect(0, 0, w, h); const r = (x, y, rr, a) => { const g = c.createRadialGradient(x, y, 1, x, y, rr); g.addColorStop(0, `rgba(120,6,6,${a})`); g.addColorStop(0.6, `rgba(150,10,10,${a * 0.8})`); g.addColorStop(1, 'rgba(150,10,10,0)'); c.fillStyle = g; c.fillRect(0, 0, w, h); }; r(w * .55, h * .5, w * .3, 1); r(w * .4, h * .6, w * .14, 0.9); r(w * .68, h * .38, w * .1, 0.9); });
hold(eliCourt, 'R', hanky); hanky.position.set(0, -0.1, 0.3);
const form = HELD.paper((c, w, h) => {
  c.fillStyle = '#f4f2ea'; c.fillRect(0, 0, w, h); c.fillStyle = '#111'; c.textAlign = 'center';
  c.font = 'bold 22px DejaVu Sans'; c.fillText('AUTHORIZATION', w / 2, 40); c.font = 'bold 15px DejaVu Sans'; c.fillText('DISPOSAL OF ORIGINAL', w / 2, 66);
  c.textAlign = 'left'; c.font = '12px DejaVu Sans'; for (let y = 95; y < 230; y += 18) c.fillRect(22, y, w - 44 - (y % 36), 3);
  c.font = '14px DejaVu Sans'; c.fillText('Guardian signature:', 22, 268);
  c.strokeStyle = '#1a2a8a'; c.lineWidth = 3; c.beginPath(); c.moveTo(40, 310); c.bezierCurveTo(70, 270, 90, 330, 120, 295); c.bezierCurveTo(140, 280, 160, 320, 200, 300); c.stroke();
  c.fillStyle = '#1a2a8a'; c.font = 'italic 16px DejaVu Sans'; c.fillText('Laura Hale', 70, 335);
});
const clip = new THREE.Group(); hold(tech, 'L', clip); rbox(1.0, 1.35, 0.05, 0.03, std(0x6a4a2a, 0.6), 0, 0, -0.03, clip); clip.add(form); form.position.z = 0.01;
clip.position.set(0, -0.2, 0.25);

// ================================================================ blocking
const MOM_POS = V(-3.8, 0, 3.0), DAD_POS = V(3.6, 0, 3.4);
const TECH_CON = V(5.0, 0, -0.4), TECH_CELL = V(5.6, 0, -4.7), TECH_SIDE = V(8.0, 0, -4.7);
function update(t, T, cur) {
  const inCourt = cur.court;
  labHemi.intensity = inCourt ? 0.25 : 0.75;

  // ---------------- court (t < 8)
  for (const c of [momC, dadC, eliCourt, judge]) stand(c);
  momC.root.position.set(CX - 3.4, 0, -0.2); momC.root.rotation.y = yawTo(momC.root.position, V(CX + 3.4, 0, -0.2)) + 0.35;
  dadC.root.position.set(CX + 3.4, 0, -0.2); dadC.root.rotation.y = yawTo(dadC.root.position, V(CX - 3.4, 0, -0.2)) - 0.35;
  // they argue: sharp gestures, leaning in, never looking at the boy
  momC.armR.rotation.x = kf(t, [[0, -0.4], [0.8, -1.4], [1.3, -0.6], [2.3, -1.6], [2.9, -0.5], [4.4, -1.2], [5.2, -0.4]]); momC.elbowR.rotation.x = -0.7;
  momC.armL.rotation.x = -0.3 + Math.sin(t * 3) * 0.1; momC.torso.rotation.x = 0.08 + Math.sin(t * 2.3) * 0.04;
  momC.neck.rotation.y = kf(t, [[0, 0.1], [6.6, 0.1], [7.0, 0.2]]);
  dadC.armL.rotation.x = kf(t, [[0, -0.5], [1.1, -0.3], [1.9, -1.5], [2.6, -0.7], [3.4, -1.7], [4.0, -0.5], [5.6, -1.3]]); dadC.elbowL.rotation.x = -0.6;
  dadC.armR.rotation.z = 0.25; dadC.torso.rotation.x = 0.1 + Math.sin(t * 2.7) * 0.05;
  setExpr(momC, 0, 0.9); setExpr(dadC, 0, 1);
  momC.head.rotation.x = 0; dadC.neck.rotation.x = Math.sin(t * 6) * 0.03;
  blink(momC, t, 3); blink(dadC, t, 5);
  judge.root.position.set(CX, 0, -7.6); judge.root.rotation.y = 0; sit(judge, 2.1); judge.neck.rotation.x = 0.25;
  setExpr(judge, 0, 0.2); blink(judge, t, 9);
  // Eli on the small chair: coughs, sees blood, hides it
  const ec = eliCourt; ec.root.position.set(CX, 0, 2.9); ec.root.rotation.y = Math.PI; sit(ec, 1.35);
  const cough = kf(t, [[0, 0], [4.4, 0], [4.6, 1], [5.4, 1], [5.6, 0]]);
  const look = kf(t, [[0, 0], [5.4, 0], [5.7, 1], [6.6, 1], [6.9, 0]]);
  const hide = kf(t, [[0, 0], [6.6, 0], [7.1, 1]]);
  ec.armR.rotation.x = lerp(-0.55, -2.0, cough); ec.elbowR.rotation.x = lerp(-0.6, -1.55, cough); ec.armR.rotation.z = lerp(0, -0.55, cough);
  if (look > 0) { for (const sd of ['L', 'R']) { ec['arm' + sd].rotation.x = lerp(ec['arm' + sd].rotation.x, -1.25, look); ec['elbow' + sd].rotation.x = lerp(ec['elbow' + sd].rotation.x, -0.9, look); ec['arm' + sd].rotation.z = (sd === 'L' ? 0.32 : -0.32) * look; } }
  // while he looks at it the handkerchief sits in both hands in front of his chest
  if (look > 0.5 && hanky.parent !== ec.torso) { ec.torso.add(hanky); hanky.position.set(0, 1.0, 1.55); hanky.rotation.set(-1.1, 0, 0); }
  if (look <= 0.5 && hanky.parent !== ec.handR) { ec.handR.add(hanky); hanky.position.set(0, -0.1, 0.3); hanky.rotation.set(0, 0, 0); }
  if (hide > 0) { ec.armR.rotation.x = lerp(ec.armR.rotation.x, 0.25, hide); ec.elbowR.rotation.x = lerp(ec.elbowR.rotation.x, -0.2, hide); }
  ec.torso.rotation.x = cough * (0.25 + 0.15 * Math.abs(Math.sin(t * 14))) + look * 0.12;
  ec.neck.rotation.x = cough * 0.25 + look * 0.5 - hide * 0.1;
  ec.neck.rotation.y = kf(t, [[0, -0.5], [2, 0.5], [4, -0.4], [6.9, -0.4], [7.3, -0.75]]) * (1 - look);   // looks at his mother
  setExpr(ec, 0.35 + look * 0.5, 0); blink(ec, t, 2);
  hanky.visible = cough > 0.05 || look > 0.05;

  // ---------------- lab
  for (const c of [eli, cloneA, cloneB, tech, mom, dad]) stand(c);
  const flash = t >= FLASH;
  // Eli in the booth until the flash, then in the cell (the original is moved out of sight)
  if (!flash) {
    eli.root.position.set(BOOTH.x, 0.5, BOOTH.z + 0.75); eli.root.rotation.y = 0;
    reach(eli, 'R', kf(t, [[0, 1], [10.7, 1], [11.4, 0.2]]), 0.15); eli.armR.rotation.y = 0.15;
    eli.neck.rotation.x = kf(t, [[0, 0], [13.6, 0], [14.6, -0.35]]);
    setExpr(eli, kf(t, [[0, 0.6], [10.5, 0.3], [13.6, 0.4], [15, 0.9]]), 0);
  } else {
    eli.root.position.set(CELL.x, 0.3, CELL.z + 0.55); eli.root.rotation.y = 0;
    reach(eli, 'R', kf(t, [[0, 0], [24.6, 0], [25.6, 1], [26, 1]]), 0.25); eli.armR.rotation.z = -0.42;
    reach(eli, 'L', kf(t, [[0, 0], [35.2, 0], [35.6, 1]]), 0.3); eli.armL.rotation.z = 0.42;
    eli.neck.rotation.x = kf(t, [[0, 0.3], [25, 0.3], [25.8, -0.12]]);
    setExpr(eli, kf(t, [[0, 0.5], [25, 0.6], [30, 0.6], [32.5, 1]]), 0);
  }
  blink(eli, t, 1); speakAll(eli, t, CUE);
  // copies appear in the flash, step out, run to a parent each, are hugged
  for (const [c, side, par] of [[cloneA, -1, MOM_POS], [cloneB, 1, DAD_POS]]) {
    c.root.visible = flash;
    c.root.position.set(BOOTH.x + side * 0.7, 0.5, BOOTH.z + 0.3); c.root.rotation.y = 0;
    if (t > 16.3) {
      c.root.position.y = 0;
      const out = V(BOOTH.x + side * 0.9, 0, BOOTH.z + 2.6), dest = par.clone().add(V(0, 0, -1.7));
      walkPath(c, t, 16.3, 17.5, [V(BOOTH.x + side * 0.7, 0, BOOTH.z + 0.3), out], { speed: 7 });
      if (t > 17.5) {
        const k = clamp((t - 17.5) / 1.9);
        const p = out.clone().lerp(dest, smooth(k)); c.root.position.set(p.x, 0, p.z); c.root.rotation.y = yawTo(out, dest);
        if (k < 1) runPose(c, (t - 17.5) * 11, Math.sin(k * Math.PI) * 1.2 + 0.2);
        else { c.root.rotation.y = yawTo(dest, par); c.armL.rotation.x = c.armR.rotation.x = -1.4; c.armL.rotation.z = 0.5; c.armR.rotation.z = -0.5; }
      }
    }
    setExpr(c, 0, 0); blink(c, t, side > 0 ? 6 : 8);
  }
  // parents: waiting, then kneel and hug their copy
  for (const [c, pos] of [[mom, MOM_POS], [dad, DAD_POS]]) {
    c.root.position.copy(pos); c.root.rotation.y = yawTo(pos, BOOTH) + (c === mom ? 0.2 : -0.2);
    const hug = clamp((t - 19.2) / 0.5);
    if (hug > 0) { kneel(c, 0.25 * hug); c.armL.rotation.x = c.armR.rotation.x = lerp(0, -1.3, hug); c.armL.rotation.z = lerp(0, 0.7, hug); c.armR.rotation.z = lerp(0, -0.7, hug); }
    c.root.visible = !inCourt;
    setExpr(c, 0, 0); blink(c, t, c === mom ? 4 : 7);
  }
  // technician: at the console, starts it, walks to the cell, lifts the shutter, shows the form, reaches for the button
  const tc = tech;
  if (t < 22.0) { tc.root.position.copy(TECH_CON); tc.root.rotation.y = yawTo(TECH_CON, BOOTH); }
  else walkPath(tc, t, 22.0, 24.3, [TECH_CON, V(6.8, 0, -2.4), TECH_SIDE], { speed: 6.5 });
  if (t > 24.3) tc.root.rotation.y = lerp(yawTo(V(6.8, 0, -2.4), TECH_SIDE), -Math.PI / 2, smooth((t - 24.3) / 0.4));
  const press = kf(t, [[0, 0], [13.4, 0], [13.9, 1], [14.6, 1], [15.0, 0]]);
  reach(tc, 'R', press * 0.8, -0.5);
  const lift = kf(t, [[0, 0], [24.3, 0], [24.7, 1], [25.3, 1], [25.7, 0]]);   // presses the panel: the shutter rises by itself
  if (lift > 0) { reach(tc, 'R', lift, -0.1); tc.root.rotation.y += 0.9 * lift; }
  shutter.position.y = 3.8 + 6.6 * kf(t, [[0, 0], [24.8, 0], [25.7, 1]]);
  const showForm = kf(t, [[0, 0], [29.6, 0], [30.0, 1], [31.6, 1], [32.0, 0.5]]);
  clip.visible = t > 26.5;
  tc.armL.rotation.x = lerp(tc.armL.rotation.x, -1.25, kf(t, [[0, 0], [26.6, 0], [27.0, 0.7], [29.6, 0.7], [30, 1], [36, 1]]));
  tc.elbowL.rotation.x = -0.4 * showForm;
  clip.rotation.y = Math.PI * (1 - kf(t, [[0, 0], [29.9, 0], [30.3, 1]]));  // flips the form toward the boy
  clip.rotation.x = -(tc.armL.rotation.x + tc.elbowL.rotation.x);
  tc.root.rotation.y += -0.5 * showForm;
  const btn = kf(t, [[0, 0], [34.2, 0], [35.2, 1]]);
  if (btn > 0) { reach(tc, 'R', btn, -0.15); tc.root.rotation.y = lerp(tc.root.rotation.y, Math.PI, btn); }
  if (t > 24.3 && t < 34) lookAt(tc, hp(eli), 0.6);
  speakAll(tc, t, CUE); blink(tc, t, 11); setExpr(tc, 0, kf(t, [[0, 0], [27, 0], [28, 0.25]]));

  // booth: hum, glow, flash, front glass rises
  const charge = kf(t, [[0, 0.15], [13.8, 0.15], [15.4, 1], [15.6, 1.6], [16.4, 0.35], [40, 0.25]]);
  boothLight.intensity = 8 + 60 * charge; glowRing.material.color.setHSL(0.52, 1, 0.45 + 0.25 * charge); glowRing2.material.color.copy(glowRing.material.color);
  frontGlass.position.y = 3.75 + 6.3 * kf(t, [[0, 0], [15.9, 0], [16.5, 1]]);
  drawScreen(kf(t, [[0, 0], [13.9, 0], [15.4, 1]]), t < 13.9 ? 'READY' : t < 15.4 ? 'REPLICATING...' : 'COMPLETE');
  killBtn.material.emissiveIntensity = 0.6 + 0.4 * Math.sin(t * 8);
  cellLight.intensity = 7 * kf(t, [[0, 0.3], [24.8, 0.3], [25.6, 1]]);
  courtDust.userData.update(t);
}

// white flash overlay + flashback grade
const ui = document.getElementById('ui');
ui.style.background = '#fff';
function overlay(t, T, cur) {
  ui.style.opacity = t > FLASH - 0.12 && t < FLASH + 0.5 && !cur.court ? (t < FLASH ? (t - FLASH + 0.12) / 0.12 : 1 - (t - FLASH) / 0.5) : 0;
  renderer.domElement.style.filter = cur.court ? 'sepia(0.45) saturate(0.8) contrast(1.06) brightness(0.95)' : 'none';
}

// ================================================================ trailer edit
const ctr = (x, y, z) => V(x, y, z);
const EDIT = [
  { d: 1.3, s: 8.0, c: () => cam(V(1.3, 3.0, 2.2), V(1.1, 3.0, 1.6), V(0.35, 3.0, -1.6), null, 36, 32, 0.015) },                               // hook: hand on the glass
  { d: 1.3, s: 9.3, c: () => cam(V(0.3, 3.0, 2.4), V(0.25, 3.0, 1.6), V(0, 3.1, -2.2), null, 34, 30, 0.02) },                                    // L1 through the glass
  { d: 0.9, s: 13.0, whoosh: 0, c: () => cam(V(-9.4, 8.8, 2.4), V(-8.6, 8.2, 1.6), V(2.0, 2.6, -3.2), null, 54, 50, 0.02) },                       // the lab
  { d: 1.5, s: 0.4, court: true, whoosh: 1, c: () => cam(V(CX + 9.6, 6.6, 8.4), V(CX + 8.8, 6.2, 7.6), V(CX - 0.6, 3.0, -1.6), null, 56, 54, 0.02) },    // court
  { d: 1.2, s: 2.2, court: true, c: () => faceCam(momC, 5.4, 4.5, { side: 0.6, fov: 40, tgtUp: -0.5 }) },
  { d: 1.0, s: 3.4, court: true, c: () => faceCam(dadC, 5.3, 4.4, { side: -0.6, fov: 40, tgtUp: -0.5 }) },
  { d: 1.6, s: 4.4, court: true, c: () => { const h = hp(eliCourt); return cam(P(h, V(0, 0, -1), 3.6, V(1, 0, 0), 0.6, UP, 0.1), P(h, V(0, 0, -1), 3.0, V(1, 0, 0), 0.5), h.clone().add(V(0, -0.4, 0)), null, 40, 38, 0.03); } },
  { d: 1.1, s: 5.6, court: true, c: () => { const h = hp(eliCourt); return cam(P(h, V(0, 0, -1), 2.4, UP, 0.1, V(1, 0, 0), 0.3), P(h, V(0, 0, -1), 2.1, UP, 0.05, V(1, 0, 0), 0.25), h.clone().add(V(0, -0.9, -0.6)), null, 36, 33, 0.02); } },
  { d: 1.0, s: 6.7, court: true, c: () => cam(V(CX - 1.2, 3.2, 6.5), V(CX - 1.0, 3.2, 6.0), V(CX - 0.8, 2.8, 1.0), null, 46, 44, 0.02) },
  { d: 1.0, s: 7.2, court: true, c: () => cam(V(CX + 1.6, 5.4, -3.3), V(CX + 1.6, 5.0, -3.7), V(CX + 1.6, 3.8, -5.4), null, 40, 36, 0.01) },      // folder
  { d: 3.3, s: 10.8, whoosh: 1, c: () => faceCam(tech, 5.6, 4.6, { side: 0.5, fov: 40, tgtUp: -0.5 }) },                                                         // L2
  { d: 1.2, s: 14.1, c: () => cam(V(7.8, 5.0, 2.4), V(7.4, 4.6, 1.8), V(5.9, 2.8, -0.5), null, 44, 40, 0.03) },                                    // presses start
  { d: 1.6, s: 14.3, c: () => cam(V(0.0, 3.2, 3.4), V(0.0, 3.0, 2.7), V(0, 3.4, -2.6), null, 46, 40, 0.05) },                                      // glow -> flash
  { d: 1.4, s: 15.7, c: () => cam(V(2.0, 1.2, 4.0), V(1.6, 1.1, 3.4), V(0, 2.2, -2.2), null, 52, 50, 0.04) },                                      // two come out
  { d: 1.4, s: 17.3, c: () => cam(V(0.0, 3.0, 7.0), V(0.0, 2.8, 6.3), V(0, 1.5, 0.5), null, 56, 54, 0.05) },                                       // running
  { d: 1.6, s: 19.4, c: () => cam(V(-0.6, 3.6, -0.4), V(-1.0, 3.4, 0.1), V(-3.7, 2.7, 2.6), null, 46, 42, 0.03) },                                   // hug (mom)
  { d: 1.3, s: 22.0, whoosh: 0, c: () => cam(V(-1.5, 6.5, 4.5), V(-0.6, 6.0, 3.6), V(5.0, 3.2, -4.0), null, 46, 44, 0.03) },                           // tech walks
  { d: 1.4, s: 24.6, c: () => cam(V(5.2, 3.9, 0.6), V(5.3, 3.7, -0.4), V(5.8, 3.3, -6.4), null, 46, 42, 0.04) },                                   // shutter up
  { d: 1.8, s: 25.9, c: () => { const h = hp(eli); return cam(P(h, V(0, 0, 1), 3.0, V(1, 0, 0), -0.4), P(h, V(0, 0, 1), 2.5, V(1, 0, 0), -0.35), h.clone().add(V(0, -0.15, 0)), null, 38, 34, 0.02); } },   // L3
  { d: 2.0, s: 27.6, c: () => faceCam(tech, 5.0, 4.2, { side: -0.7, fov: 40, tgtUp: -0.45 }) },                                                                 // L4
  { d: 0.7, s: 29.9, c: () => { const p = new THREE.Vector3(); form.getWorldPosition(p); const f = fwd(tech); return cam(P(p, f, 2.2, UP, 0.1), P(p, f, 1.9), p, null, 38, 34, 0.01); }, track: (pos, tgt) => { form.getWorldPosition(tgt); } },
  { d: 1.9, s: 30.6, c: () => { const h = hp(eli); return cam(P(h, V(0, 0, 1), 2.6, V(1, 0, 0), 0.4), P(h, V(0, 0, 1), 2.2, V(1, 0, 0), 0.35), h.clone().add(V(0, -0.15, 0)), null, 38, 34, 0.02); } },    // L5
  { d: 2.0, s: 32.2, c: () => faceCam(tech, 4.6, 3.8, { side: 0.6, fov: 38, tgtUp: -0.4 }) },                                                                  // L6
  { d: 1.2, s: 34.3, c: () => cam(V(6.6, 4.2, -3.6), V(6.7, 4.1, -4.1), V(8.05, 3.9, -6.2), null, 42, 36, 0.02) },                                 // reaches for DISPOSE
  { d: 1.1, s: 35.5, c: () => cam(V(5.6, 3.3, -2.0), V(5.6, 3.25, -2.5), V(5.6, 3.0, -6.2), null, 36, 33, 0.015) },                                // his hands on the glass
  { d: 1.8, s: 36.6, black: true, c: () => cam(V(5.6, 3.25, -2.5), V(5.6, 3.25, -2.6), V(5.6, 3.0, -6.2), null, 33) },
];
const SFX = [
  { type: 'hum', t: 8.0, d: 3, gain: -2 }, { type: 'hum', t: 10.8, d: 4.5, gain: -4, f: 60 },
  { type: 'beep', t: 13.85, f: 880 }, { type: 'beep', t: 14.05, f: 1320 }, { type: 'zap', t: 14.4, d: 1.1, gain: -2 },
  { type: 'whoosh', t: 15.45, gain: 6 }, { type: 'ding', t: 15.6, f: 1568, gain: -4 },
  { type: 'steps', t: 17.5, d: 1.8, every: 0.22, gain: -2 }, { type: 'steps', t: 22.0, d: 2.3, every: 0.42 },
  { type: 'creak', t: 24.8, d: 0.9, gain: -3 }, { type: 'thud', t: 25.65, gain: -2 },
  { type: 'click', t: 30.0, gain: -6 }, { type: 'beep', t: 35.1, f: 440, d: 0.3, gain: -2 },
  { type: 'crowd', t: 0.4, d: 7.3, gain: -4 }, { type: 'thud', t: 4.5, f0: 90, d: 0.2, gain: -8 },
];
const SPEAKER = { eli: 'ELI', tech: 'TECHNICIAN' };
run({ CUE, SPEAKER, EDIT, update, overlay, REVEAL, SFX, KEY: 40,
  HOOK: { text: 'Both parents won<br><b>custody.</b>', until: 2.4 }, TAG: 'DARK FICTION · EP 2' });
