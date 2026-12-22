// DARK FICTION — Episode 8: THE CRACK IN THE SKY
// A boy at a telescope: "Dad! The sky is broken!" A crack runs across the stars, they slide like glass, and
// behind it an enormous eye. The boy waves. Pull back: the whole world is a snow globe in a giant girl's
// hands. "Mom, the little boy inside waved at me!" "They all do that. Throw away the cracked one." The globe
// falls into a bin full of globes, each with a boy at a telescope. Up to the giant room's ceiling: a crack.
// Rewind clue: a little snow globe on the table by the telescope is cracked too.
import {
  THREE, scene, camera, renderer, V, UP, P, cam, faceCam, kf, smooth, clamp, lerp, noise, rng, yawTo, HEAD,
  makeRoom, TEX, PROPS, HELD, std, box, rbox, cyl, plane, canvasTex, makeChar, hold, stand, sit, walk,
  walkPath, blink, setExpr, speakAll, hp, fwd, lookAt, reach, dust, beam, run,
} from 'engine';

const CUE = { L1: 0.8, L2: 4.4, L3: 27.4, L4: 31.0 };
const CRACK0 = 8.6, EYE = 13.6, WAVE = 17.2, PULL = 20.0, DROP = 35.2, BIN = 37.6, CEIL = 41.0, REVEAL = 13.6;
renderer.toneMappingExposure = 1.45;
camera.far = 5000; camera.near = 0.05; camera.updateProjectionMatrix();

// ================================================================ the little world (inside the globe)
const R = 30;
const world = new THREE.Group(); scene.add(world);
world.add(new THREE.HemisphereLight(0x7a8ac8, 0x1a1c14, 0.55));
const moon = new THREE.DirectionalLight(0xbcd0ff, 1.3); moon.position.set(-12, 30, 10); moon.castShadow = true; moon.shadow.mapSize.set(2048, 2048); Object.assign(moon.shadow.camera, { left: -16, right: 16, top: 16, bottom: -16, near: 1, far: 80 }); world.add(moon, moon.target);
const porch = new THREE.PointLight(0xffc880, 16, 14, 1.4); porch.position.set(-1.5, 5.5, -6.0); world.add(porch);
// ground, deck, house, fence, trees
const ground = new THREE.Mesh(new THREE.CircleGeometry(R, 64), new THREE.MeshStandardMaterial({ map: TEX.grass(4, [10, 10]), roughness: 0.95 })); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; world.add(ground);
rbox(12, 0.4, 10, 0.05, std(0x6a4a2a, 0.7), 0, 0.2, -1, world);
const house = new THREE.Group(); house.position.set(13, 0, -12); house.rotation.y = -0.3; world.add(house);
rbox(16, 9, 8, 0.1, std(0x2f6a8a, 0.8), 0, 4.5, 0, house);
{ const roof = new THREE.Mesh(new THREE.ConeGeometry(12.5, 5, 4), std(0x8a2a22, 0.7)); roof.position.y = 11.5; roof.rotation.y = Math.PI / 4; roof.scale.set(1, 1, 0.62); roof.castShadow = true; house.add(roof); }
for (const x of [-4.5, 4.5]) plane(2.4, 2.4, new THREE.MeshBasicMaterial({ color: 0xffd890, toneMapped: false }), x, 5.5, 4.02, 0, house);
plane(2.4, 4.8, std(0x3a2214, 0.6), 0, 2.4, 4.02, 0, house);
for (let i = 0; i < 28; i++) { const a = i / 28 * Math.PI * 2; if (Math.abs(Math.sin(a)) < 0.5 && Math.cos(a) > 0) continue; box(0.3, 2.2, 0.3, std(0xd8d0c0, 0.7), Math.cos(a) * 22, 1.1, Math.sin(a) * 22, world); }
for (const [x, z, s] of [[-14, -6, 1.2], [-13, -15, 1.5], [-9, 12, 1], [16, 8, 1.1], [-18, 4, 1.3]]) { cyl(0.4 * s, 0.5 * s, 3 * s, std(0x4a3020, 0.9), x, 1.5 * s, z, world, 8); const c = new THREE.Mesh(new THREE.ConeGeometry(2.2 * s, 6 * s, 10), std(0x1f4a2a, 0.9)); c.position.set(x, 6 * s, z); c.castShadow = true; world.add(c); }
// the table, the little cracked snow globe (the clue), the telescope
PROPS.table(-3.6, 1.4, { w: 2.2, d: 1.6, h: 2.3, mat: std(0xe0d8c8, 0.6), parent: world });
const mini = new THREE.Group(); mini.position.set(-3.6, 2.4, 1.4); world.add(mini);
cyl(0.4, 0.46, 0.3, std(0x5a3a20, 0.5), 0, 0.15, 0, mini, 20);
const miniGlass = new THREE.Mesh(new THREE.SphereGeometry(0.42, 24, 16, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.05, transparent: true, opacity: 0.25 })); miniGlass.position.y = 0.3; mini.add(miniGlass);
{ const m = new THREE.Mesh(new THREE.ConeGeometry(0.12, 0.3, 4), std(0x2f6a8a, 0.7)); m.position.y = 0.45; mini.add(m);
  const crk = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.006, 4, 40, 1.2), new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false })); crk.position.y = 0.3; crk.rotation.set(0.6, 0.4, 0.9); mini.add(crk); }

// ---------------------------------------------------------------- the sky dome: stars + the crack
const SKY_W = 2048, SKY_H = 1024;
const skyCanvas = document.createElement('canvas'); skyCanvas.width = SKY_W; skyCanvas.height = SKY_H;
const sctx = skyCanvas.getContext('2d');
const stars = []; { const r = rng(21); for (let i = 0; i < 2600; i++) stars.push([r() * SKY_W, r() * SKY_H * 0.95, 0.6 + r() * 2.2, 0.4 + r() * 0.6]); }
const skyTex = new THREE.CanvasTexture(skyCanvas); skyTex.colorSpace = THREE.SRGBColorSpace;
const sky = new THREE.Mesh(new THREE.SphereGeometry(R, 96, 48, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshBasicMaterial({ map: skyTex, side: THREE.BackSide, transparent: true, alphaTest: 0.5, toneMapped: false }));
world.add(sky);
// the crack points at the giant's eye (placed below); its uv is worked out from that direction
let crackUV = [0.25, 0.3];
const BOY_POS = V(1.0, 0.4, 1.8);
let crackPaths = [];
function buildCrack() {
  const r = rng(77); crackPaths = [];
  const [cu, cv] = crackUV; const cx = cu * SKY_W, cy = cv * SKY_H;
  const branch = (x, y, ang, len, depth) => {
    const pts = [[x, y]]; let a = ang;
    for (let i = 0; i < len; i++) { a += (r() - 0.5) * 0.9; x += Math.cos(a) * 22; y += Math.sin(a) * 11; pts.push([x, y]); if (depth < 2 && r() < 0.12) branch(x, y, a + (r() < 0.5 ? 1 : -1) * (0.6 + r()), Math.floor(len * 0.45), depth + 1); }
    crackPaths.push(pts);
  };
  for (let k = 0; k < 5; k++) branch(cx, cy, k / 5 * Math.PI * 2 + 0.3, 22, 0);
}
let skyKey = -1;
function drawSky(t) {
  const grow = 0.3 + 0.7 * clamp((t - CRACK0) / 5.0), open = smooth(clamp((t - EYE + 1.2) / 1.6));
  const key = Math.round(grow * 60) * 100 + Math.round(open * 30) + (t > CRACK0 ? Math.floor(t * 6) % 2 : 0) * 10000;
  if (key === skyKey) return; skyKey = key;
  const c = sctx;
  const g = c.createLinearGradient(0, 0, 0, SKY_H); g.addColorStop(0, '#04061a'); g.addColorStop(0.7, '#0c1440'); g.addColorStop(1, '#2a2a5a');
  c.globalCompositeOperation = 'source-over'; c.fillStyle = g; c.fillRect(0, 0, SKY_W, SKY_H);
  // stars: near the crack they slide down like glass shards
  const [cu, cv] = crackUV; const cx = cu * SKY_W, cy = cv * SKY_H;
  for (const [x, y, s, a] of stars) {
    const d = Math.hypot((x - cx) / 2, y - cy); const slide = grow * Math.max(0, 1 - d / 260) * 70 * clamp((t - CRACK0 - 1) / 4);
    c.fillStyle = `rgba(255,250,235,${a})`; c.fillRect(x, y + slide, s, s + slide * 0.08);
  }
  c.fillStyle = 'rgba(160,140,255,.06)'; for (let i = 0; i < 6; i++) { c.beginPath(); c.ellipse(SKY_W * (0.1 + i * 0.17), SKY_H * 0.18, 260, 50, 0.3, 0, 7); c.fill(); }
  if (grow > 0) {
    c.lineCap = 'round'; c.lineJoin = 'round';
    for (const pts of crackPaths) {
      const n = Math.max(2, Math.floor(pts.length * grow));
      c.strokeStyle = 'rgba(230,240,255,.95)'; c.lineWidth = 5; c.beginPath(); c.moveTo(...pts[0]); for (let i = 1; i < n; i++) c.lineTo(...pts[i]); c.stroke();
      c.strokeStyle = 'rgba(150,190,255,.35)'; c.lineWidth = 16; c.stroke();
    }
    // the hole opens: transparent pane so the eye behind shows
    if (open > 0) {
      c.globalCompositeOperation = 'destination-out'; c.fillStyle = '#000';
      c.beginPath(); const rr = 40 + 150 * open; for (let i = 0; i <= 14; i++) { const a = i / 14 * Math.PI * 2, j = 0.7 + 0.3 * Math.sin(i * 7.3); c.lineTo(cx + Math.cos(a) * rr * 2 * j, cy + Math.sin(a) * rr * j); } c.closePath(); c.fill();
      c.globalCompositeOperation = 'source-over';
    }
  }
  skyTex.needsUpdate = true;
}

// ================================================================ the giant room
const S = 25;
const giant = makeChar('giant', { face: 'giant', top: 'pink', legs: 'sky', hat: { type: 'headband', color: 'mustard' }, earrings: '#d4af37', seed: 80 });
giant.root.scale.setScalar(S);
giant.root.traverse(o => { if (o.isMesh) o.castShadow = false; });
const GROOT = V(0, 0, 0);   // set below from the eye
const GIANT_EYE_LOCAL = new THREE.Vector3();
// place the giant: head facing +z, its eye exactly behind the crack, the globe at the hands
giant.root.position.set(0, 0, 0); giant.root.rotation.y = 0; stand(giant);
giant.root.updateMatrixWorld(true);
const headW = hp(giant);
const eyeOff = V(-0.42 * S * 0.85, 0.18 * S, HEAD.d / 2 * S);   // her right eye, in world units, relative to the head centre
const EYE_W = V(-6.0, 20.0, -34.0);
const H0 = EYE_W.clone().sub(eyeOff);
giant.root.position.copy(H0.clone().sub(headW));
GROOT.copy(giant.root.position);
{ const d = EYE_W.clone().sub(BOY_POS).normalize();
  // ray from the boy to the eye: where does it cross the dome?
  const b = BOY_POS.dot(d), cc = BOY_POS.lengthSq() - R * R, tt = -b + Math.sqrt(b * b - cc); const p = BOY_POS.clone().addScaledVector(d, tt).normalize();
  const theta = Math.acos(p.y); let phi = Math.atan2(p.z, -p.x); if (phi < 0) phi += Math.PI * 2;
  crackUV = [phi / (Math.PI * 2), theta / (Math.PI / 2) * 1.0];
}
buildCrack();
const FLOOR = GROOT.y;
const giantLight = new THREE.PointLight(0xffe0c0, 2600, 400, 1.2); giantLight.position.set(40, FLOOR + 160, 70); scene.add(giantLight);
const giantFill = new THREE.HemisphereLight(0xffe8d0, 0x402a20, 0.0); scene.add(giantFill);
const groom = new THREE.Group(); scene.add(groom);
makeRoom({ w: 300, d: 260, h: 300, floor: TEX.wood(12, 70, [12, 12]), wall: TEX.wallpaper('#e8b8c8', 'rgba(255,255,255,.4)', 7, [10, 6]), ceil: 0xf2e6e8, skirting: 0xd8c8c0, parent: groom });
groom.position.set(0, FLOOR, -40);
// the crack in the giant ceiling
const ceilCrack = plane(240, 240, new THREE.MeshBasicMaterial({ transparent: true, map: canvasTex(1024, 1024, (c, w, h) => { const r = rng(5); c.lineCap = 'round'; c.strokeStyle = 'rgba(40,30,30,.9)'; c.lineWidth = 6; for (let k = 0; k < 6; k++) { let x = w / 2, y = h / 2, a = k / 6 * Math.PI * 2; c.beginPath(); c.moveTo(x, y); for (let i = 0; i < 24; i++) { a += (r() - 0.5) * 0.8; x += Math.cos(a) * 18; y += Math.sin(a) * 18; c.lineTo(x, y); } c.stroke(); } c.fillStyle = 'rgba(255,255,255,.9)'; c.beginPath(); c.arc(w / 2, h / 2, 6, 0, 7); c.fill(); }, [1, 1]) }), 0, FLOOR + 299, -40, 0, scene);
ceilCrack.rotation.x = Math.PI / 2; ceilCrack.visible = false;
// the globe: glass + wooden base (the little world sits in it)
const globe = new THREE.Group(); scene.add(globe); globe.add(world);
const glassM = new THREE.MeshPhysicalMaterial({ color: 0xeef4ff, roughness: 0.02, metalness: 0, transparent: true, opacity: 0.12, clearcoat: 1, side: THREE.FrontSide });
const glassDome = new THREE.Mesh(new THREE.SphereGeometry(R + 0.3, 64, 32, 0, Math.PI * 2, 0, Math.PI / 2), glassM); globe.add(glassDome); glassDome.visible = false;
const baseM = std(0x6a3a1a, 0.4, 0.1);
cyl(R + 1.5, R + 4, 9, baseM, 0, -4.5, 0, globe, 64); cyl(R + 4.5, R + 4.5, 1.2, std(0xd4af37, 0.3, 0.8), 0, -8.4, 0, globe, 64);
// the bin of thrown-away globes
const bin = new THREE.Group(); bin.position.set(150, FLOOR, 60); scene.add(bin);
cyl(70, 60, 120, new THREE.MeshStandardMaterial({ color: 0x4a7a9a, roughness: 0.5, side: THREE.DoubleSide }), 0, 60, 0, bin, 48).material.side = THREE.DoubleSide;
function smallGlobe(x, y, z, s, seed) {
  const g = new THREE.Group(); g.position.set(x, y, z); g.scale.setScalar(s); g.rotation.set((seed % 5) * 0.2 - 0.4, seed, (seed % 3) * 0.3 - 0.3); bin.add(g);
  cyl(R + 1.5, R + 4, 9, baseM, 0, -4.5, 0, g, 24);
  const d = new THREE.Mesh(new THREE.SphereGeometry(R, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshStandardMaterial({ color: [0x0c1440, 0x14104a, 0x0a1838][seed % 3], roughness: 0.2, side: THREE.BackSide })); g.add(d);
  const gl = new THREE.Mesh(new THREE.SphereGeometry(R + 0.3, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), glassM); g.add(gl);
  const gr = new THREE.Mesh(new THREE.CircleGeometry(R, 24), std(0x2a4a20, 0.9)); gr.rotation.x = -Math.PI / 2; g.add(gr);
  // a little boy at a telescope, looking up
  box(2.0, 4.0, 1.0, std(0x14905a, 0.8), 0, 4.2, 0, g); box(1.4, 1.4, 1.2, std(0xe0b090, 0.7), 0, 7.0, 0, g);
  const tel = cyl(0.3, 0.45, 5, std(0xb3202c, 0.4), 1.6, 6.8, 0.6, g, 10); tel.rotation.z = -0.8;
  const lt = new THREE.PointLight(0xa8c0ff, 30, 70, 1.5); lt.position.set(0, 18, 0); g.add(lt);
  return g;
}
{ const r = rng(31); for (let i = 0; i < 26; i++) { const a = r() * Math.PI * 2, rr = r() * 42; smallGlobe(Math.cos(a) * rr, 95 + r() * 28 - (rr / 42) * 10, Math.sin(a) * rr, 0.42 + r() * 0.1, i); } }

// ================================================================ the cast inside
const boy = makeChar('boy', { face: 'boy', top: 'emerald', legs: 'denim', hat: { type: 'cap', color: 'red' }, scarf: 'mustard', shoe: '#e8e6e0', child: true, seed: 81 });
const dad = makeChar('dad', { face: 'dad', top: 'cobalt', legs: 'khaki', glasses: 'square', vest: 'orange', shoe: '#2a1a10', seed: 82 });
world.add(boy.root, dad.root);
// telescope on its tripod, aimed at the crack
const tele = new THREE.Group(); tele.position.set(BOY_POS.x + 0.9, 2.6, BOY_POS.z - 0.6); world.add(tele);
for (let i = 0; i < 3; i++) { const l = cyl(0.04, 0.04, 2.4, std(0x222222, 0.4, 0.6), Math.cos(i * 2.1) * 0.5, -1.15, Math.sin(i * 2.1) * 0.5, tele, 6); l.rotation.set(Math.sin(i * 2.1) * 0.4, 0, -Math.cos(i * 2.1) * 0.4); }
const tube = new THREE.Group(); tele.add(tube);
{ const t1 = cyl(0.22, 0.3, 2.6, std(0xb3202c, 0.35, 0.3), 0, 0, 0, tube, 20); t1.rotation.x = Math.PI / 2; const t2 = cyl(0.33, 0.33, 0.25, std(0xd4af37, 0.3, 0.8), 0, 0, 1.3, tube, 20); t2.rotation.x = Math.PI / 2; }
const aim = EYE_W.clone(); tube.lookAt(aim);
const EYEPIECE = new THREE.Vector3(); tube.localToWorld(EYEPIECE.set(0, 0, -1.35));

// ================================================================ blocking
const DAD0 = V(-5.5, 0.4, -4.0), DAD_AT = V(BOY_POS.x - 1.3, 0.4, BOY_POS.z + 1.4);
function update(t) {
  for (const c of [boy, dad, giant]) stand(c);
  drawSky(t);
  // ---- the boy: at the eyepiece, then up at the sky, then waves
  const b = boy;
  b.root.position.copy(t < 4.6 || t > 8.4 ? BOY_POS : BOY_POS.clone().add(V(-1.4, 0, 0.6)));
  b.root.rotation.y = yawTo(b.root.position, aim);
  if (t < 3.6) { b.torso.rotation.x = 0.35; b.neck.rotation.x = 0.1; reach(b, 'R', 0.6); reach(b, 'L', 0.6); }
  else { lookAt(b, t < 4.6 ? hp(dad) : aim, 0.9); lookAt(b, aim, t > 8.4 ? 0.6 : 0); if (t > 3.6 && t < 8.4) lookAt(b, hp(dad), 0.6); }
  const wave = kf(t, [[WAVE, 0], [WAVE + 0.4, 1], [PULL + 1.8, 1], [PULL + 2.2, 0]]);
  if (wave > 0) { b.armR.rotation.x = -2.7 * wave; b.armR.rotation.z = (0.35 + 0.35 * Math.sin(t * 9)) * wave; b.elbowR.rotation.x = -0.2 * wave; }
  setExpr(b, kf(t, [[0, 0.7], [3, 0.6], [9, 0.8], [EYE, 0.6], [WAVE, 0.1]]), 0);
  blink(b, t, 3); speakAll(b, t, CUE);
  // ---- dad: comes over, bends to the eyepiece, freezes
  const d = dad;
  if (t < 2.8) { d.root.position.copy(DAD0); d.root.rotation.y = yawTo(DAD0, BOY_POS); }
  else if (t < 4.8) { walkPath(d, t, 2.8, 4.6, [DAD0, DAD_AT], { speed: 6 }); if (t >= 4.6) d.root.rotation.y = yawTo(DAD_AT, BOY_POS); }
  else { const k = smooth(clamp((t - 4.8) / 0.7)); d.root.position.lerpVectors(DAD_AT, V(BOY_POS.x, 0.4, BOY_POS.z), k); d.root.rotation.y = yawTo(BOY_POS, aim); }
  if (t > 5.4 && t < 8.6) { d.torso.rotation.x = 0.42; reach(d, 'R', 0.6); reach(d, 'L', 0.5); }
  if (t >= 8.6) { const k = smooth(clamp((t - 8.6) / 0.6)); d.root.position.lerpVectors(V(BOY_POS.x, 0.4, BOY_POS.z), V(BOY_POS.x + 0.2, 0.4, BOY_POS.z + 1.8), k); lookAt(d, aim, 0.9); }
  if (t < 4.8) lookAt(d, hp(b), 0.7);
  setExpr(d, kf(t, [[0, 0], [7.4, 0], [8.0, 1], [EYE, 1]]), kf(t, [[EYE, 0], [EYE + 1, 0.0]]));
  blink(d, t, 6); speakAll(d, t, CUE);
  // ---- the giant girl: holds the globe, looks in, then lets it fall
  const g = giant;
  g.root.position.copy(GROOT);
  g.armL.rotation.x = g.armR.rotation.x = -1.35; g.elbowL.rotation.x = g.elbowR.rotation.x = -0.35; g.armL.rotation.z = -0.45; g.armR.rotation.z = 0.45;
  const let_ = smooth(clamp((t - DROP) / 0.5)), lw2 = smooth(clamp((t - 24.6) / 2.2)); g.armL.rotation.x = g.armR.rotation.x = -1.35 + 0.4 * lw2;
  g.armL.rotation.z = lerp(-0.45, -0.75, let_); g.armR.rotation.z = lerp(0.45, 0.75, let_);
  // turns to look at her mother (off screen, left) after L3, then at the bin
  if (t > 30.6 && t < DROP) g.neck.rotation.y = 0.5 * smooth(clamp((t - 30.6) / 0.6));
  if (t > DROP) g.neck.rotation.y = lerp(0.5, -0.8, smooth(clamp((t - DROP) / 1.0)));
  setExpr(g, 0, 0); blink(g, t, 9); speakAll(g, t, CUE);
  // ---- the globe falls into the bin
  if (t > DROP) {
    const k = clamp((t - DROP) / 1.8), e = k * k;
    globe.position.set(lerp(0, 150, smooth(k)), lerp(-24, FLOOR + 118, e) + 60 * Math.sin(k * Math.PI) * (1 - k), lerp(0, 60, smooth(k)));
    globe.rotation.set(1.2 * e, 0, -0.9 * e);
  } else { const lw = smooth(clamp((t - 24.6) / 2.2)); globe.position.set(0, -24 * lw, 6 * lw); globe.rotation.set(0, 0, 0); }
  // what is visible where
  const outside = t > PULL + 0.5;
  glassDome.visible = outside; g.root.visible = t > EYE - 1.6;
  giantFill.intensity = outside ? 1.4 : 0.0;
  ceilCrack.visible = t > BIN;
}

// eyepiece mask (circular) in the hook and when Dad looks
const ui = document.getElementById('ui');
function overlay(t, T, cur) {
  const on = !!(cur && cur.scope);
  ui.style.background = 'radial-gradient(circle at 50% 46%, rgba(0,0,0,0) 0 38%, rgba(0,0,0,.92) 41%, #000 60%)';
  ui.style.opacity = on ? 1 : 0;
}

// ================================================================ trailer edit
const scopeCam = (fa, fb) => () => { const dir = aim.clone().sub(EYEPIECE).normalize(); const p0 = EYEPIECE.clone().addScaledVector(dir, 3.2); return cam(p0, p0.clone().addScaledVector(dir, 0.2), p0.clone().addScaledVector(dir, 50), null, fa, fb, 0.004); };
const EDIT = [
  { d: 2.6, s: CRACK0 + 2.4, scope: true, c: scopeCam(42, 34) },                                                                                                         // HOOK: through the telescope, a crack in the sky
  { d: 1.0, s: 0.8, c: () => faceCam(boy, 3.4, 3.0, { side: 0.8, fov: 50, tgtUp: -0.2 }) },                                                               // L1
  { d: 1.2, s: 1.9, c: () => cam(V(9, 6, 9), V(8.2, 5.6, 8.4), V(0, 2.4, 0), null, 50, 48, 0.02) },                                                      // the yard at night
  { d: 1.8, s: 3.4, c: () => faceCam(dad, 4.2, 3.6, { side: -0.8, fov: 50, tgtUp: -0.3 }) },                                                               // L2
  { d: 1.2, s: 5.2, c: () => cam(V(BOY_POS.x + 7.5, 5.2, BOY_POS.z + 1.5), V(BOY_POS.x + 7.0, 5.0, BOY_POS.z + 1.2), tele.position.clone(), null, 50, 48, 0.02) },   // he bends to look
  { d: 2.0, s: 6.4, scope: true, c: scopeCam(46, 40) },                                                                                                                // through the scope: the crack
  { d: 1.6, s: 8.4, c: () => faceCam(dad, 3.0, 2.6, { side: 0.5, fov: 48, tgtUp: -0.25 }) },                                                               // his face freezes
  { d: 2.6, s: 10.0, c: () => cam(V(BOY_POS.x + 3, 1.6, BOY_POS.z + 9), V(BOY_POS.x + 3.3, 1.5, BOY_POS.z + 9.6), aim.clone(), null, 72, 68, 0.02) },   // the sky splits, stars slide
  { d: 2.4, s: EYE - 0.2, whoosh: 0, c: () => cam(BOY_POS.clone().add(V(-2.2, 1.4, 3.5)), BOY_POS.clone().add(V(-2.0, 1.5, 3.2)), EYE_W.clone().add(V(4, 3, 0)), null, 42, 36, 0.01) },   // the eye behind the crack
  { d: 1.6, s: EYE + 2.2, c: () => faceCam(boy, 3.0, 2.7, { side: -0.6, fov: 48, tgtUp: -0.2 }) },
  { d: 2.4, s: WAVE, c: () => cam(BOY_POS.clone().add(V(1.8, 2.2, -5.5)), BOY_POS.clone().add(V(2.0, 2.1, -5.9)), BOY_POS.clone().add(V(0, 3.6, 0)), null, 50, 50, 0.02) },   // he waves
  { d: 4.2, s: PULL, c: null },                                                                                                       // pull back: the world is a snow globe
  { d: 3.4, s: 27.2, c: () => { const h = hp(giant), m = h.clone().lerp(V(0, 12, 0), 0.45); return cam(h.clone().add(V(-45, 50, 125)), h.clone().add(V(-40, 45, 115)), h.clone().add(V(0, -6, 0)), null, 50, 48, 0.01); } },                                                               // L3
  { d: 3.8, s: 30.8, c: () => cam(V(110, FLOOR + 140, 160), V(100, FLOOR + 135, 150), V(0, FLOOR + 90, -20), null, 50, 48, 0.02) },                       // L4: her mother's voice
  { d: 2.2, s: DROP, c: () => cam(V(-60, FLOOR + 120, 220), V(-40, FLOOR + 110, 210), globe.position.clone(), null, 54, 54, 0.02) },                         // it falls
  { d: 2.6, s: BIN, c: () => cam(V(150, FLOOR + 290, 150), V(150, FLOOR + 270, 135), V(150, FLOOR + 100, 60), null, 52, 46, 0.01) },                         // a bin full of globes, each with a boy
  { d: 2.6, s: CEIL - 0.6, c: () => cam(V(20, FLOOR + 150, 40), V(20, FLOOR + 170, 30), V(0, FLOOR + 299, -40), null, 60, 50, 0.01) },                     // the ceiling: a crack
  { d: 1.6, s: CEIL + 2.0, black: true, c: () => cam(V(20, FLOOR + 170, 30), V(20, FLOOR + 171, 30), V(0, FLOOR + 299, -40), null, 50) },
];
// the pull-back: from just above the boy, out through the dome, out past the giant's hands

const pullA = BOY_POS.clone().add(V(0.5, 4, 3)), pullB = V(0, 60, 150), pullC = V(30, FLOOR + 150, 230);
EDIT[11].c = () => cam(pullA, pullC, V(0, 8, 0), V(-6, 10, -30), 50, 54, 0.01);
const SFX = [
  { type: 'wind', t: 0, d: 8, gain: -18 }, { type: 'steps', t: 2.8, d: 1.8, every: 0.5, gain: -9 },
  { type: 'glitch', t: CRACK0, d: 0.3, gain: -10 }, { type: 'shatter', t: CRACK0 + 0.5, gain: -14 }, { type: 'shatter', t: CRACK0 + 2.6, gain: -16 }, { type: 'drone', t: CRACK0, d: 12, f: 36, gain: -8 },
  { type: 'whoosh', t: PULL + 0.2, gain: 0 }, { type: 'whoosh', t: PULL + 1.6, gain: -4 }, { type: 'thud', t: DROP + 1.8, gain: -2 }, { type: 'shatter', t: DROP + 1.85, gain: -10 },
];
const SPEAKER = { boy: 'SAM', dad: 'DAD', giant: '???', gmom: '???' };
run({ CUE, SPEAKER, EDIT, update, overlay, REVEAL, SFX, KEY: 40,
  HOOK: { text: 'The sky<br>is <b>cracking.</b>', until: 2.6 }, TAG: 'DARK FICTION · EP 8' });
