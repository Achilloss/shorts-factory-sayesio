// DARK FICTION — Episode 12: THE LAST HUMAN
// Hundreds of tally marks on a bunker wall. The radio crackles: "I can hear you." He shaves, picks flowers in the
// ruins and runs. In the empty square a woman is waiting. They hold each other. "Don't cry. They're watching."
// The sky lights up like a stadium: behind a giant glass wall thousands of creatures are watching. A sign:
// "HOMO SAPIENS — MATING TRIAL #212". Small print: "Previous 211 pairs: killed each other." Down to their hands:
// a knife behind his back; a sharp stone among the flowers. "I love you." "Me too." Black. One sound.
// Rewind clues: the tally marks are not days, there are exactly 211; he picks the stone up "while picking flowers".
import {
  THREE, scene, camera, renderer, V, UP, P, cam, faceCam, kf, smooth, clamp, lerp, noise, rng, yawTo,
  makeRoom, TEX, PROPS, HELD, std, box, rbox, cyl, plane, canvasTex, makeChar, hold, stand, sit, walk, lie,
  walkPath, blink, setExpr, speakAll, hp, fwd, lookAt, reach, dust, beam, run,
} from 'engine';

const CUE = { L1: 0.8, L2: 14.6, L3: 31.2, L4: 32.6 };
const SHAVE = 2.6, PICK = 5.6, STONE = 8.6, RUN = 9.6, HUG = 12.6, LIGHTS = 18.2, SIGN = 22.2, SMALL = 24.8, KNIFE = 27.4, ROCK = 29.2, BLACK = 33.8, REVEAL = 18.2;
renderer.toneMappingExposure = 1.4;

// ================================================================ 1. the bunker, at x=-40
const BU = new THREE.Group(); BU.position.x = -40; scene.add(BU);
makeRoom({ w: 5, d: 4, h: 8, floor: TEX.concrete('#4a4844', 3), wall: TEX.concrete('#6a6660', 4, [2, 2]), ceil: 0x1a1a1a, parent: BU });
BU.add(new THREE.HemisphereLight(0xb8c0c8, 0x1a1a1a, 0.45));
const bulb = new THREE.PointLight(0xffd8a0, 22, 12, 1.4); bulb.position.set(0, 7, 0); bulb.castShadow = true; BU.add(bulb);
// the tally marks: 211 of them, in fives
const tally = plane(9.4, 5.6, new THREE.MeshStandardMaterial({ transparent: true, roughness: 0.9, map: canvasTex(1024, 612, (c, w, h) => {
  c.strokeStyle = 'rgba(30,26,22,.9)'; c.lineCap = 'round'; const r = rng(3); let n = 0;
  for (let row = 0; row < 7 && n < 211; row++) for (let g = 0; g < 7 && n < 211; g++) {
    const x0 = 40 + g * 140, y0 = 30 + row * 82;
    for (let k = 0; k < 4 && n < 211; k++, n++) { c.lineWidth = 4 + r() * 2; c.beginPath(); c.moveTo(x0 + k * 22 + r() * 3, y0); c.lineTo(x0 + k * 22 + r() * 4, y0 + 62); c.stroke(); }
    if (n < 211) { c.beginPath(); c.moveTo(x0 - 8, y0 + 50); c.lineTo(x0 + 86, y0 + 8); c.stroke(); n++; }
  }
}, [1, 1]) }), 0, 4.3, -3.82, 0, BU);
// the table and the radio
PROPS.table(-2.6, -2.6, { w: 3.0, d: 1.6, h: 2.6, mat: std(0x4a3a2a, 0.6), parent: BU });
const radio = new THREE.Group(); radio.position.set(-2.6, 2.6, -2.8); BU.add(radio);
rbox(1.2, 0.7, 0.5, 0.06, std(0x3a4a2a, 0.6), 0, 0.35, 0, radio); cyl(0.02, 0.02, 1.4, std(0x222222, 0.3, 0.8), 0.45, 1.3, 0, radio, 4);
for (let i = 0; i < 2; i++) cyl(0.08, 0.08, 0.06, std(0x111111), -0.3 + i * 0.25, 0.4, 0.27, radio, 10).rotation.x = Math.PI / 2;
const led = new THREE.Mesh(new THREE.SphereGeometry(0.05, 8, 6), new THREE.MeshBasicMaterial({ color: 0xff3030, toneMapped: false })); led.position.set(0.35, 0.55, 0.26); radio.add(led);
// the mirror (right wall)
const mirror = plane(2.0, 2.6, new THREE.MeshStandardMaterial({ color: 0xc8d0d8, roughness: 0.1, metalness: 0.8 }), 4.82, 4.6, 0.6, -Math.PI / 2, BU);
box(0.1, 2.8, 2.2, std(0x6a5a40, 0.5), 4.86, 4.6, 0.6, BU);

// ================================================================ 2. the ruined square, at x=40
const SQ = new THREE.Group(); SQ.position.x = 40; scene.add(SQ);
const amb = new THREE.HemisphereLight(0x8a9ac8, 0x2a2820, 0.9); SQ.add(amb);
const moon = new THREE.DirectionalLight(0xa8b8e0, 1.6); moon.position.set(-12, 22, 14); moon.castShadow = true; moon.shadow.mapSize.set(2048, 2048);
Object.assign(moon.shadow.camera, { left: -20, right: 20, top: 20, bottom: -20, near: 1, far: 70 }); SQ.add(moon, moon.target);
const ground = new THREE.Mesh(new THREE.CircleGeometry(70, 48), new THREE.MeshStandardMaterial({ map: TEX.concrete('#5a5650', 8, [8, 8]), roughness: 0.95 })); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; SQ.add(ground);
{ const r = rng(12);
  for (let i = 0; i < 9; i++) { const a = i / 9 * Math.PI * 2 + 0.2, d = 18 + r() * 4; const h = 6 + r() * 10; const b = box(5 + r() * 3, h, 4 + r() * 2, std(0x4a4846 + Math.floor(r() * 4) * 0x060606, 0.9), Math.cos(a) * d, h / 2, Math.sin(a) * d, SQ); b.rotation.y = -a + (r() - 0.5) * 0.5; b.rotation.z = (r() - 0.5) * 0.12; }
  for (let i = 0; i < 60; i++) { const s = 0.3 + r() * 1.2; const b = box(s, s * 0.6, s, std(0x5a5650, 0.9), (r() - 0.5) * 30, s * 0.3, (r() - 0.5) * 30, SQ); b.rotation.set(r(), r() * 3, r()); }
  // flowers growing through the rubble (where he picks)
  for (let i = 0; i < 24; i++) { const g = new THREE.Group(); g.position.set(-9 + (r() - 0.5) * 4, 0, 8 + (r() - 0.5) * 4); SQ.add(g); cyl(0.03, 0.03, 0.9, std(0x2a6a2a), 0, 0.45, 0, g, 4); const f = new THREE.Mesh(new THREE.SphereGeometry(0.16, 8, 6), std([0xe8302a, 0xf2c21a, 0xe84a8a, 0xf2f2f2][i % 4], 0.6)); f.position.y = 0.95; g.add(f); } }
// a dead fountain at the centre
cyl(3.4, 3.6, 0.9, std(0x6a6660, 0.9), 0, 0.45, -3.6, SQ, 32);
// ---- the arena: a glass wall, tiers of watchers, floodlights, the sign
const R = 30;
const glass = new THREE.Mesh(new THREE.CylinderGeometry(R, R, 34, 64, 1, true), new THREE.MeshPhysicalMaterial({ color: 0xc8e0ff, roughness: 0.05, transparent: true, opacity: 0.0, side: THREE.DoubleSide, depthWrite: false })); glass.position.y = 17; SQ.add(glass);
const crowd = new THREE.Group(); SQ.add(crowd); crowd.visible = false;
{
  const N = 420, r = rng(77);
  const bodyG = new THREE.CapsuleGeometry(0.9, 2.0, 4, 8), headG = new THREE.SphereGeometry(1.1, 12, 10), eyeG = new THREE.SphereGeometry(0.34, 10, 8);
  const bodies = new THREE.InstancedMesh(bodyG, std(0x6a7a6a, 0.6), N), heads = new THREE.InstancedMesh(headG, std(0x8a9a80, 0.5), N), eyes = new THREE.InstancedMesh(eyeG, new THREE.MeshStandardMaterial({ color: 0x050505, roughness: 0.05, metalness: 0.3 }), N * 2);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3(), p = new THREE.Vector3();
  for (let i = 0; i < N; i++) {
    const tier = i % 6, a = r() * Math.PI * 2, d = R + 3 + tier * 3.2, y = 2 + tier * 3.6;
    const col = new THREE.Color().setHSL(0.25 + r() * 0.2, 0.25, 0.35 + r() * 0.15);
    const ry = Math.atan2(-Math.cos(a), -Math.sin(a)) ; q.setFromAxisAngle(UP, Math.atan2(-Math.cos(a) * d, -Math.sin(a) * d));
    const s = 0.9 + r() * 0.3; sc.set(s, s, s);
    p.set(Math.cos(a) * d, y + 1.9 * s, Math.sin(a) * d); m.compose(p, q, sc); bodies.setMatrixAt(i, m); bodies.setColorAt(i, col);
    sc.set(s, s * 1.35, s); p.set(Math.cos(a) * d, y + 4.4 * s, Math.sin(a) * d); m.compose(p, q, sc); heads.setMatrixAt(i, m); heads.setColorAt(i, col.clone().offsetHSL(0, 0, 0.08));
    const fx = -Math.cos(a), fz = -Math.sin(a), rx = -fz, rz = fx;
    for (const k of [-1, 1]) { sc.set(s, s * 1.4, s * 0.6); p.set(Math.cos(a) * d + fx * 0.9 * s + rx * 0.42 * k * s, y + 4.6 * s, Math.sin(a) * d + fz * 0.9 * s + rz * 0.42 * k * s); m.compose(p, q, sc); eyes.setMatrixAt(i * 2 + (k > 0 ? 1 : 0), m); }
  }
  crowd.add(bodies, heads, eyes);
  for (let tier = 0; tier < 6; tier++) { const st = new THREE.Mesh(new THREE.CylinderGeometry(R + 4.8 + tier * 3.2, R + 4.8 + tier * 3.2, 0.6, 64, 1, true), std(0x2a2a30, 0.7, 0.2, { side: THREE.DoubleSide })); st.position.y = 2 + tier * 3.6; crowd.add(st); const fl = new THREE.Mesh(new THREE.RingGeometry(R + 1.6 + tier * 3.2, R + 4.8 + tier * 3.2, 64), std(0x2a2a30, 0.8, 0.1, { side: THREE.DoubleSide })); fl.rotation.x = -Math.PI / 2; fl.position.y = 2 + tier * 3.6; crowd.add(fl); }
}
const crowdLight = new THREE.HemisphereLight(0xffffff, 0x404040, 0); SQ.add(crowdLight);
const floods = [];
for (let i = 0; i < 6; i++) {
  const a = i / 6 * Math.PI * 2 + 0.3, p = V(Math.cos(a) * (R - 1), 32, Math.sin(a) * (R - 1));
  const panel = box(3.6, 1.6, 0.4, new THREE.MeshBasicMaterial({ color: 0x222222, toneMapped: false }), p.x, p.y, p.z, SQ); panel.lookAt(SQ.position.clone().add(V(0, 0, 0)));
  const s = new THREE.SpotLight(0xf2f6ff, 0, 90, 0.32, 0.5, 1.0); s.position.copy(p); s.target.position.set(0, 0, 0); SQ.add(s, s.target); floods.push([s, panel]);
}
const sign = new THREE.Group(); SQ.add(sign); sign.visible = false;
{ const a = -Math.PI / 2; sign.position.set(0, 27, -R + 0.5);
  const sc = PROPS.screen(26, 6.2, 0, 0, 0, 0, sign, 1024);
  sc.draw((c, w, h) => { c.fillStyle = '#05070c'; c.fillRect(0, 0, w, h); c.strokeStyle = '#7ad0ff'; c.lineWidth = 6; c.strokeRect(8, 8, w - 16, h - 16); c.fillStyle = '#e8f4ff'; c.textAlign = 'center'; c.font = 'bold 70px DejaVu Sans'; c.fillText('HOMO SAPIENS', w / 2, h * 0.34); c.fillStyle = '#7ad0ff'; c.font = 'bold 50px DejaVu Sans'; c.fillText('MATING TRIAL #212', w / 2, h * 0.58); c.fillStyle = '#ff6060'; c.font = '28px DejaVu Sans'; c.fillText('Previous 211 pairs: killed each other.', w / 2, h * 0.86); }); }

// ================================================================ cast
const man = makeChar('man', { face: 'man', top: 'denim', legs: 'khaki', coat: 'orange', scarf: 'teal', hat: { type: 'beanie', color: 'charcoal' }, watch: true, shoe: '#3a2a1a', seed: 120 });
const woman = makeChar('woman', { face: 'woman', top: 'crimson', legs: 'black', coat: 'cream', earrings: '#d4af37', hat: { type: 'hood', color: 'navy' }, shoe: '#1a1a1a', seed: 121 });
const razor = hold(man, 'R', (() => { const g = new THREE.Group(); box(0.08, 0.5, 0.08, std(0x2a6ab0, 0.4), 0, 0, 0, g); box(0.3, 0.1, 0.1, std(0xc8c8c8, 0.2, 0.9), 0, 0.28, 0, g); return g; })()); razor.position.set(0, -0.1, 0.2);
const bouquet = hold(man, 'R', HELD.flowers()); bouquet.position.set(0, -0.05, 0.25);
const rock = hold(man, 'R', HELD.stone()); rock.position.set(0.1, 0.05, 0.3); rock.scale.set(1.4, 2.4, 1.2);
const knife = hold(woman, 'R', HELD.knife()); knife.position.set(0, -0.1, 0.15); knife.rotation.x = Math.PI;
const HUG_C = V(40, 0, 0.0), MAN_H = V(40.45, 0, 0.72), WOM_H = V(39.55, 0, -0.72);

// ================================================================ blocking
function update(t) {
  for (const c of [man, woman]) { stand(c); c.root.visible = true; }
  const inBunker = t < PICK - 0.1;
  BU.visible = inBunker; SQ.visible = !inBunker;
  led.material.color.set(t < 2.2 && Math.sin(t * 20) > 0 ? 0xff3030 : 0x401010);
  razor.visible = inBunker; bouquet.visible = !inBunker && t > PICK + 1.0; rock.visible = !inBunker && t > STONE;
  if (inBunker) {
    woman.root.visible = false;
    man.root.position.set(-40 + 2.6, 0, 0.6); man.root.rotation.y = -Math.PI / 2;
    const sh = kf(t, [[SHAVE, 0], [SHAVE + 0.5, 1], [PICK, 1]]);
    man.armR.rotation.x = -2.3 * sh; man.elbowR.rotation.x = -1.6 * sh; man.armR.rotation.z = (-0.35 + 0.08 * Math.sin(t * 7)) * sh;
    if (t < SHAVE) { man.root.rotation.y = Math.PI * 0.85; lookAt(man, V(-42.6, 3.2, -2.8), 0.7); }
    setExpr(man, 0.4, 0);
  } else {
    // he picks flowers in the rubble (and a stone), then runs into the square
    const P0 = V(40 - 9, 0, 8), P1 = V(40 - 6, 0, 6);
    if (t < RUN) {
      man.root.position.copy(t < 7.4 ? P0 : P0.clone().lerp(P1, smooth(clamp((t - 7.4) / 1.0)))); man.root.rotation.y = 1.2;
      const bend = Math.max(kf(t, [[PICK, 0], [PICK + 0.5, 1], [PICK + 1.3, 1], [PICK + 1.7, 0]]), kf(t, [[STONE - 0.5, 0], [STONE - 0.1, 1], [STONE + 0.4, 1], [STONE + 0.8, 0]]));
      man.torso.rotation.x = 0.7 * bend; reach(man, 'R', 0.6 + 0.4 * bend, -0.6 * bend);
      man.root.position.y = -0.25 * bend;
      lookAt(man, man.handR.getWorldPosition(new THREE.Vector3()), 0.8 * bend);
    } else if (t < HUG) {
      walkPath(man, t, RUN, HUG, [P1, V(40 - 3, 0, 4), MAN_H], { speed: 9, amt: 1.3 });
      man.armR.rotation.x = -0.6;
    }
    // she waits by the fountain, the knife hidden behind her back
    woman.root.position.copy(WOM_H); woman.root.rotation.y = t < RUN ? 0.6 : 0;
    if (t < HUG) { woman.armR.rotation.x = 0.55; woman.armR.rotation.z = 0.15; woman.elbowR.rotation.x = -0.6; lookAt(woman, hp(man), 0.7); }
    if (t >= HUG) {
      const sep = kf(t, [[CUE.L3 - 0.9, 0], [CUE.L3 - 0.2, 1], [40, 1]]);
      man.root.position.copy(MAN_H).add(V(0, 0, 0.55 * sep)); man.root.rotation.y = Math.PI; woman.root.position.copy(WOM_H).add(V(0, 0, -0.55 * sep));
      // the embrace: arms around each other, cheek to cheek
      for (const c of [man, woman]) { c.armL.rotation.x = c.armR.rotation.x = -1.45; c.elbowL.rotation.x = c.elbowR.rotation.x = -0.25; c.armL.rotation.z = 0.62; c.armR.rotation.z = -0.62; c.torso.rotation.x = 0.06; }
      man.elbowR.rotation.x = -0.1; man.armR.rotation.z = -0.5;
      man.neck.rotation.y = 0.35 * (1 - sep); woman.neck.rotation.y = 0.35 * (1 - sep);
      // after the lights they look up, then back
      const up = kf(t, [[LIGHTS + 0.6, 0], [LIGHTS + 1.4, 1], [SMALL + 1.0, 1], [KNIFE, 0]]);
      for (const c of [man, woman]) c.neck.rotation.x -= 0.5 * up;
    }
    setExpr(man, kf(t, [[PICK, 0.2], [HUG, 0.5], [LIGHTS, 0.6], [LIGHTS + 0.8, 1], [BLACK, 0.9]]), 0);
    setExpr(woman, kf(t, [[PICK, 0.4], [HUG, 0.6], [LIGHTS, 0.6], [LIGHTS + 0.8, 0.95]]), 0);
  }
  // the lights come on
  const L = smooth(clamp((t - LIGHTS) / 0.5));
  floods.forEach(([s, p], i) => { const on = clamp((t - LIGHTS - i * 0.12) / 0.08); s.intensity = 140 * on; p.material.color.setScalar(on ? 1 : 0.13); });
  crowd.visible = t > LIGHTS; crowdLight.intensity = 0.6 * L; glass.material.opacity = 0.08 * L; amb.intensity = 0.9 - 0.3 * L;
  sign.visible = t > LIGHTS + 0.2;
  for (const [c, s] of [[man, 3], [woman, 6]]) { blink(c, t, s); speakAll(c, t, CUE); }
}

// ================================================================ trailer edit
const EDIT = [
  { d: 2.4, s: 0.1, c: () => cam(V(-41.6, 4.6, -0.6), V(-39.0, 4.2, -1.0), V(-40.4, 4.4, -3.82), null, 48, 44, 0.004) },                                   // HOOK: hundreds of marks; the radio
  { d: 1.0, s: 1.6, c: () => cam(V(-40.8, 4.2, -0.6), V(-41.0, 4.0, -1.0), V(-42.6, 3.0, -2.8), null, 44, 40, 0.004) },                                   // the radio
  { d: 2.6, s: SHAVE, c: () => faceCam(man, 3.6, 3.2, { side: 0.9, fov: 52, tgtUp: -0.4 }) },                                                              // he shaves
  { d: 1.6, s: PICK, whoosh: 0, c: () => cam(V(40 - 14, 5.8, 15), V(40 - 13.4, 5.4, 14.2), V(40 - 9, 1.6, 8), null, 52, 48, 0.01) },                       // outside: ruins, flowers
  { d: 1.6, s: STONE - 0.5, c: () => { const p = man.handR.getWorldPosition(new THREE.Vector3()); return cam(p.clone().add(V(1.2, 2.2, 4.2)), p.clone().add(V(1.0, 2.0, 3.8)), p, null, 48, 44, 0.01); } },   // ...and a stone
  { d: 2.8, s: RUN, c: () => cam(V(40 + 8, 4.6, 10), V(40 + 6, 4.2, 8.4), man.root.position.clone().add(V(0, 3.2, 0)), null, 56, 52, 0.02) },              // he runs; she waits
  { d: 2.0, s: HUG, c: () => cam(V(40 - 4.2, 4.8, 4.6), V(40 - 3.8, 4.7, 4.0), V(40, 4.2, 0), null, 52, 50, 0.01) },                                       // they hold each other
  { d: 3.2, s: CUE.L2 - 0.1, c: () => { const h = hp(woman); return cam(V(38.7, h.y + 0.5, 4.2), V(38.9, h.y + 0.4, 3.6), h.clone().add(V(0, -0.3, 0)), null, 40, 36, 0.005); } },   // L2 in his ear
  { d: 1.6, s: LIGHTS - 0.2, c: () => cam(V(40 + 4, 3.0, 9), V(40 + 4, 3.0, 9), V(40, 8, 0), null, 60, 60, 0.04) },                                        // LIGHTS
  { d: 2.6, s: LIGHTS + 1.4, whoosh: 0, c: () => cam(V(40 + 3, 2.4, 6), V(40 + 2, 3.0, 4), V(40 - 4, 16, -30), null, 70, 74, 0.01) },                      // behind the glass: thousands of them
  { d: 2.4, s: SIGN, c: () => cam(V(40, 14, 0), V(40, 16, -4), V(40, 27, -R), null, 60, 50, 0.005) },                                                     // HOMO SAPIENS — MATING TRIAL #212
  { d: 2.2, s: SMALL, c: () => cam(V(40, 22, -18), V(40, 23.2, -21), V(40, 24.6, -R), null, 40, 34, 0.004) },                                             // previous 211 pairs...
  { d: 1.8, s: KNIFE, c: () => { const p = woman.handR.getWorldPosition(new THREE.Vector3()); return cam(p.clone().add(V(-2.6, 1.0, 3.4)), p.clone().add(V(-2.3, 0.9, 3.0)), p.clone().add(V(0, 0.6, 0)), null, 46, 42, 0.005); } },   // her knife behind his back
  { d: 1.8, s: ROCK, c: () => { const p = man.handR.getWorldPosition(new THREE.Vector3()); return cam(p.clone().add(V(2.6, 1.0, -3.4)), p.clone().add(V(2.3, 0.9, -3.0)), p.clone().add(V(0, 0.6, 0)), null, 46, 42, 0.005); } },     // his stone in the flowers
  { d: 1.4, s: CUE.L3 - 0.1, c: () => { const h = hp(man); return cam(h.clone().add(V(1.5, -0.1, -3.0)), h.clone().add(V(1.3, -0.1, -2.6)), h.clone().add(V(0, -0.35, 0)), null, 56, 52, 0.005); } },                                                      // L3
  { d: 1.2, s: CUE.L4 - 0.1, c: () => { const h = hp(woman); return cam(h.clone().add(V(-1.5, -0.1, 3.0)), h.clone().add(V(-1.3, -0.1, 2.6)), h.clone().add(V(0, -0.35, 0)), null, 56, 52, 0.005); } },                                                    // L4
  { d: 2.6, s: BLACK, black: true, c: () => cam(V(40, 4, 6), V(40, 4, 6.1), V(40, 3, 0), null, 50) },
];
const SFX = [
  { type: 'static', t: 0, d: 2.4, gain: -12 }, { type: 'wind', t: PICK, d: 13, gain: -14 }, { type: 'steps', t: RUN, d: 2.8, every: 0.32, gain: -8 },
  { type: 'thud', t: LIGHTS, gain: 2 }, { type: 'thud', t: LIGHTS + 0.12, gain: 0 }, { type: 'thud', t: LIGHTS + 0.24, gain: -2 }, { type: 'hum', t: LIGHTS, d: 15, f: 50, gain: -10 },
  { type: 'crowd', t: LIGHTS + 0.8, d: 9, gain: -14 }, { type: 'drone', t: LIGHTS, d: 15, f: 36, gain: -10 },
  { type: 'thud', t: BLACK + 1.0, gain: 0 },
];
const SPEAKER = { man: 'ADAM', woman: 'EVE', radio: 'RADIO' };
run({ CUE, SPEAKER, EDIT, update, REVEAL, SFX, KEY: 40,
  HOOK: { text: 'The last man on Earth<br>just heard a <b>voice.</b>', until: 2.4 }, TAG: 'DARK FICTION · EP 12' });
