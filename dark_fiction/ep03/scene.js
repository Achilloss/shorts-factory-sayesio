// DARK FICTION — Episode 3: LAST PENALTY
// Ships over a stadium: "The winning nation will be chosen." The striker's own kids live in the other
// country, so he misses on purpose and the keeper's nation wins. The winners are harvested.
// Rewind clue: before the match the ships only scan the BLUE stand; his kids sit there in his red #9.
import {
  THREE, scene, camera, renderer, V, UP, P, cam, faceCam, kf, smooth, clamp, lerp, noise, rng, yawTo,
  TEX, PROPS, std, box, rbox, cyl, plane, canvasTex, makeChar, stand, kneel, walk, runCycle,
  walkPath, blink, setExpr, speakAll, hp, fwd, lookAt, reach, run,
} from 'engine';

const CUE = { A1: 1.2, L1: 7.0, L2: 10.6, L3: 21.0, A2: 29.0, L4: 33.8 };
const KICK = 17.45, BEAMS = 23.8, LIFT = 24.6, REVEAL = 24.0;
renderer.toneMappingExposure = 1.5;
scene.background = new THREE.Color(0x060a16);
scene.fog = new THREE.FogExp2(0x0a1020, 0.0028);

// ================================================================ pitch
const grassTex = TEX.grass(4, [24, 24]);
const pitch = plane(140, 160, std(0xffffff, 0.95), 0, 0, 30, 0); pitch.rotation.x = -Math.PI / 2; pitch.material.map = grassTex; pitch.receiveShadow = true;
{ // mowing stripes + lines on a second, transparent layer
  const lines = canvasTex(1024, 1170, (c, w, h) => {
    const sx = w / 140, sz = h / 160, X = x => (x + 70) * sx, Z = z => (z + 50) * sz;
    for (let i = 0; i < 16; i++) { c.fillStyle = i % 2 ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.08)'; c.fillRect(0, i * h / 16, w, h / 16); }
    c.strokeStyle = 'rgba(245,245,240,.9)'; c.lineWidth = 5;
    c.strokeRect(X(-30), Z(0), 60 * sx, 120 * sz);                       // touch/goal lines
    c.strokeRect(X(-20), Z(0), 40 * sx, 24 * sz);                        // penalty box
    c.strokeRect(X(-10), Z(0), 20 * sx, 8 * sz);                         // six-yard box
    c.beginPath(); c.arc(X(0), Z(18), 0.45 * sx, 0, 7); c.fillStyle = '#f4f4ee'; c.fill();   // spot
    c.beginPath(); c.arc(X(0), Z(18), 9 * sx, 0.64, Math.PI - 0.64); c.stroke();            // D
    c.beginPath(); c.moveTo(X(-30), Z(60)); c.lineTo(X(30), Z(60)); c.stroke();
    c.beginPath(); c.arc(X(0), Z(60), 9 * sx, 0, 7); c.stroke();
  }, [1, 1]);
  const lp = plane(140, 160, new THREE.MeshStandardMaterial({ map: lines, transparent: true, roughness: 0.9, depthWrite: false }), 0, 0.02, 30, 0);
  lp.rotation.x = -Math.PI / 2; lp.receiveShadow = true;
}
// goal: posts, bar, net
const SPOT = V(0, 0.45, 18), GOAL_W = 8, BAR = 6.6;
const white = std(0xf4f4f0, 0.35);
for (const s of [-1, 1]) cyl(0.2, 0.2, BAR, white, s * GOAL_W, BAR / 2, 0, scene, 16);
{ const b = cyl(0.2, 0.2, GOAL_W * 2 + 0.4, white, 0, BAR, 0, scene, 16); b.rotation.z = Math.PI / 2; }
const netTex = canvasTex(256, 256, (c, w, h) => { c.strokeStyle = 'rgba(240,240,240,.75)'; c.lineWidth = 3; for (let i = 0; i <= w; i += 16) { c.beginPath(); c.moveTo(i, 0); c.lineTo(i, h); c.stroke(); c.beginPath(); c.moveTo(0, i); c.lineTo(w, i); c.stroke(); } }, [8, 4], false);
const netMat = new THREE.MeshStandardMaterial({ map: netTex, transparent: true, side: THREE.DoubleSide, depthWrite: false, roughness: 0.9 });
plane(GOAL_W * 2, BAR, netMat, 0, BAR / 2, -4.5, 0);
{ const t = plane(GOAL_W * 2, 4.5, netMat, 0, BAR, -2.25, 0); t.rotation.x = -Math.PI / 2; }
for (const s of [-1, 1]) plane(4.5, BAR, netMat, s * GOAL_W, BAR / 2, -2.25, Math.PI / 2);
// ball
const ballTex = canvasTex(256, 128, (c, w, h) => { c.fillStyle = '#f6f6f2'; c.fillRect(0, 0, w, h); c.fillStyle = '#111'; const r = rng(5); for (let i = 0; i < 14; i++) { c.beginPath(); const x = r() * w, y = r() * h, s = 9 + r() * 5; for (let k = 0; k < 5; k++) c.lineTo(x + Math.cos(k * 1.2566) * s, y + Math.sin(k * 1.2566) * s); c.fill(); } }, [1, 1]);
const ball = new THREE.Mesh(new THREE.SphereGeometry(0.45, 24, 16), std(0xffffff, 0.45, 0, { map: ballTex })); ball.castShadow = true; scene.add(ball);

// ================================================================ stands + crowd (instanced)
const ROWS = 10, rowTop = i => 1.4 + i * 2.2, rowX = i => 37.3 + i * 2.6;
const concrete = std(0x3a3e46, 0.9);
for (const side of [-1, 1]) for (let i = 0; i < ROWS; i++) box(2.6, rowTop(i), 92, concrete, side * rowX(i), rowTop(i) / 2, 18);
for (const side of [-1, 1]) box(1.5, 40, 92, std(0x14171d, 0.9), side * (rowX(ROWS) + 1.2), 20, 18);   // back wall
// behind the goal: dark wall with the big screen
box(110, 44, 3, std(0x0e1015, 0.9), 0, 22, -26);
// ad boards around the pitch
const adTex = (txt, bg, fg) => canvasTex(1024, 64, (c, w, h) => { c.fillStyle = bg; c.fillRect(0, 0, w, h); c.fillStyle = fg; c.font = 'bold 44px DejaVu Sans'; for (let x = 10; x < w; x += 512) c.fillText(txt, x, 48); }, [3, 1]);
const adMat = (t, b, f) => new THREE.MeshBasicMaterial({ map: adTex(t, b, f), toneMapped: false, color: 0x9a9a9a });
for (const side of [-1, 1]) { const ab = plane(90, 1.6, adMat(side < 0 ? 'BLUE NATION  ·  FINAL' : 'RED NATION  ·  FINAL', side < 0 ? '#0b2a7a' : '#7a0b12', '#ffffff'), side * 34, 0.8, 18, side < 0 ? Math.PI / 2 : -Math.PI / 2); }
plane(60, 1.6, adMat('THE CHOSEN MATCH  ·  ONE NATION', '#101010', '#e8c37a'), 0, 0.8, -9, 0);

function crowd(side, colors, seed) {
  const r = rng(seed), people = [];
  for (let i = 0; i < ROWS; i++) for (let z = -24; z < 60; z += 1.9 + r() * 0.5) {
    if (side < 0 && i >= 1 && i <= 3 && z > 9 && z < 21) continue;   // space for the hero family
    people.push({ x: side * (rowX(i) - 0.2 + (r() - .5) * 0.4), y: rowTop(i), z, c: colors[Math.floor(r() * colors.length)], s: r(), row: i, stand: r() < 0.7 });
  }
  const n = people.length;
  const bodyM = new THREE.InstancedMesh(new RoundedBoxGeometry2(1.7, 2.1, 1.0), std(0xffffff, 0.9), n);
  const headM = new THREE.InstancedMesh(new RoundedBoxGeometry2(1.15, 1.15, 1.05), std(0xffffff, 0.6), n);
  const armM = new THREE.InstancedMesh(new RoundedBoxGeometry2(0.5, 1.5, 0.5), std(0xffffff, 0.9), n * 2);
  const skins = ['#e8b996', '#c98e66', '#8d5a3b', '#f1c9a8', '#5e3a26', '#d7a37c'].map(s => new THREE.Color(s));
  people.forEach((p, k) => {
    const cc = new THREE.Color(p.c); bodyM.setColorAt(k, cc); armM.setColorAt(k * 2, cc); armM.setColorAt(k * 2 + 1, cc);
    headM.setColorAt(k, skins[Math.floor(p.s * 977) % skins.length]);
  });
  for (const m of [bodyM, headM, armM]) { m.castShadow = false; m.receiveShadow = true; scene.add(m); m.frustumCulled = false; }
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), S = new THREE.Vector3(1, 1, 1), Pv = new THREE.Vector3();
  const yaw = side < 0 ? Math.PI / 2 : -Math.PI / 2;
  // pose(t, k) -> { arms: 'down'|'up'|'pray', bob, lift, spin }
  return {
    people,
    update(t, pose) {
      people.forEach((p, k) => {
        const q = pose(t, p, k);
        const base = new THREE.Vector3(p.x, p.y + (p.stand ? 2.0 : 1.2) + q.bob + q.lift, p.z);
        const rot = new THREE.Euler(q.tilt || 0, yaw + q.spin, (q.roll || 0), 'YXZ');
        const R = new THREE.Matrix4().makeRotationFromEuler(rot);
        const T = new THREE.Matrix4().makeTranslation(base.x, base.y, base.z).multiply(R);
        bodyM.setMatrixAt(k, T.clone().multiply(new THREE.Matrix4().makeTranslation(0, 0, 0)));
        headM.setMatrixAt(k, T.clone().multiply(new THREE.Matrix4().makeTranslation(0, 1.75, 0)));
        for (const s of [-1, 1]) {
          const a = q.arms === 'up' ? -2.9 + Math.sin(t * 9 + k) * 0.25 : q.arms === 'pray' ? -1.35 : q.arms === 'reach' ? -2.4 : -0.1;
          const z = q.arms === 'pray' ? -s * 0.35 : q.arms === 'up' ? s * 0.25 : q.arms === 'reach' ? s * 0.5 : s * 0.05;
          const A = T.clone().multiply(new THREE.Matrix4().makeTranslation(s * 1.1, 0.85, 0))
            .multiply(new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(a, 0, z))).multiply(new THREE.Matrix4().makeTranslation(0, -0.65, 0));
          armM.setMatrixAt(k * 2 + (s > 0 ? 1 : 0), A);
        }
      });
      bodyM.instanceMatrix.needsUpdate = headM.instanceMatrix.needsUpdate = armM.instanceMatrix.needsUpdate = true;
    },
  };
}
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
function RoundedBoxGeometry2(w, h, d) { return new RoundedBoxGeometry(w, h, d, 2, Math.min(w, h, d) * 0.15); }
const blueCrowd = crowd(-1, ['#1f56c4', '#3b9ae0', '#1f56c4', '#e8e6e0', '#1b2a55', '#1f56c4'], 11);
const redCrowd = crowd(1, ['#b3202c', '#d02a1c', '#b3202c', '#e8e6e0', '#5a0e14', '#d02a1c'], 23);

// ================================================================ big screen
const scr = PROPS.screen(30, 20, 0, 27, -24.4, 0, scene, 1024);
let scrKey = '';
function drawScreen(t) {
  const st = t < 0.7 ? 'off' : t < 12.5 ? 'chosen' : t < 17.9 ? 'score' : t < 22.6 ? 'blue' : t < 28.8 ? 'select' : 'harvest';
  const glitch = (st === 'select' || st === 'harvest') ? Math.floor(t * 8) % 3 : 0;
  const key = st + glitch; if (key === scrKey) return; scrKey = key;
  scr.draw((c, w, h) => {
    c.fillStyle = '#020306'; c.fillRect(0, 0, w, h);
    if (st === 'off') return;
    c.textAlign = 'center';
    const glyph = () => { c.strokeStyle = '#6fe9ff'; c.lineWidth = 6; c.beginPath(); c.arc(w / 2, 130, 55, 0, 7); c.stroke(); c.beginPath(); c.moveTo(w / 2 - 80, 130); c.lineTo(w / 2 + 80, 130); c.stroke(); c.beginPath(); c.arc(w / 2, 130, 15, 0, 7); c.fillStyle = '#6fe9ff'; c.fill(); };
    if (st === 'chosen') { glyph(); c.fillStyle = '#e9f6ff'; c.font = 'bold 66px DejaVu Sans'; c.font = 'bold 92px DejaVu Sans'; c.fillText('THE WINNING', w / 2, 300); c.fillText('NATION', w / 2, 405); c.fillText('WILL BE CHOSEN', w / 2, 510); }
    if (st === 'score') {
      c.font = 'bold 130px DejaVu Sans'; c.fillStyle = '#ff4a4a'; c.fillText('RED 4', w / 2, 220); c.fillStyle = '#5a9bff'; c.fillText('BLUE 4', w / 2, 380);
      c.fillStyle = '#e8c37a'; c.font = 'bold 80px DejaVu Sans'; c.fillText('LAST PENALTY', w / 2, 540);
    }
    if (st === 'blue') { c.fillStyle = '#0b2a7a'; c.fillRect(0, 0, w, h); c.fillStyle = '#fff'; c.font = 'bold 170px DejaVu Sans'; c.fillText('BLUE', w / 2, 300); c.fillText('WINS', w / 2, 480); }
    if (st === 'select') { glyph(); c.fillStyle = '#6fe9ff'; c.font = 'bold 88px DejaVu Sans'; c.fillText('NATION SELECTED', w / 2 + (glitch - 1) * 6, 330); c.font = 'bold 150px DejaVu Sans'; c.fillText('BLUE', w / 2 - (glitch - 1) * 6, 500); }
    if (st === 'harvest') { glyph(); c.fillStyle = '#ff5a4a'; c.font = 'bold 110px DejaVu Sans'; c.fillText('HARVEST', w / 2 + (glitch - 1) * 5, 300); c.fillText('COMPLETE', w / 2 - (glitch - 1) * 5, 410); c.fillStyle = '#e9f6ff'; c.font = 'bold 68px DejaVu Sans'; c.fillText('THANK YOU, WINNERS.', w / 2, 540); }
    if (glitch) for (let i = 0; i < 6; i++) { c.fillStyle = `rgba(111,233,255,${0.08 + 0.05 * i})`; c.fillRect(0, (i * 71 + glitch * 37) % h, w, 6 + i * 2); }
    c.fillStyle = 'rgba(0,0,0,.18)'; for (let y = 0; y < h; y += 4) c.fillRect(0, y, w, 1);
  });
}
box(31.4, 21.4, 0.6, std(0x18191d, 0.4, 0.6), 0, 27, -24.9);
const screenGlow = new THREE.PointLight(0x9fdcff, 60, 60, 1.6); screenGlow.position.set(0, 24, -18); scene.add(screenGlow);

// ================================================================ lights: floodlights + moon
scene.add(new THREE.HemisphereLight(0x5a6c9a, 0x15201a, 0.55));
const flood = new THREE.DirectionalLight(0xf2f4ff, 2.2); flood.position.set(30, 60, 40); flood.target.position.set(0, 0, 12);
flood.castShadow = true; flood.shadow.mapSize.set(2048, 2048); Object.assign(flood.shadow.camera, { left: -32, right: 32, top: 32, bottom: -32, near: 10, far: 160 }); flood.shadow.bias = -0.0005;
scene.add(flood, flood.target);
const flood2 = new THREE.DirectionalLight(0xdfe6ff, 0.9); flood2.position.set(-40, 50, 70); scene.add(flood2);
const panelMat = new THREE.MeshBasicMaterial({ color: 0xf6f8ff, toneMapped: false });
for (const [x, z] of [[-58, -20], [58, -20], [-58, 64], [58, 64]]) {
  cyl(0.9, 1.3, 58, std(0x2a2d33, 0.6, 0.5), x, 29, z, scene, 10);
  const head = box(12, 6, 1, std(0x1a1c20, 0.5), x, 60, z); head.lookAt(0, 0, 18);
  for (let i = 0; i < 3; i++) for (let j = 0; j < 2; j++) { const p = plane(3.2, 2.4, panelMat, 0, 0, 0, 0); head.add(p); p.position.set(-4 + i * 4, -1.4 + j * 2.8, 0.55); }
}
// stars
{ const g = new THREE.BufferGeometry(), r = rng(9), a = []; for (let i = 0; i < 1500; i++) { const th = r() * Math.PI * 2, ph = r() * 1.2, R = 600; a.push(Math.cos(th) * Math.sin(ph) * R, Math.cos(ph) * R * 0.8 + 40, Math.sin(th) * Math.sin(ph) * R); }
  g.setAttribute('position', new THREE.Float32BufferAttribute(a, 3)); scene.add(new THREE.Points(g, new THREE.PointsMaterial({ color: 0xcfd8ff, size: 1.6, sizeAttenuation: false, fog: false }))); }

// ================================================================ city beyond the blue stand
const winTex = canvasTex(256, 512, (c, w, h) => { c.fillStyle = '#0a0d14'; c.fillRect(0, 0, w, h); const r = rng(3); for (let y = 8; y < h; y += 22) for (let x = 8; x < w; x += 20) if (r() < 0.45) { c.fillStyle = r() < 0.8 ? '#f2c779' : '#9fd4ff'; c.globalAlpha = 0.5 + r() * 0.5; c.fillRect(x, y, 10, 12); } c.globalAlpha = 1; }, [1, 1]);
const city = [];
{ const r = rng(41); for (let i = 0; i < 90; i++) {
  const x = -90 - r() * 260, z = -140 + r() * 320, hgt = 20 + r() * 80, wd = 12 + r() * 14;
  const m = new THREE.MeshStandardMaterial({ color: 0x1a1e28, emissive: 0xffffff, emissiveMap: winTex, emissiveIntensity: 0.8, roughness: 0.8 });
  m.emissiveMap = winTex.clone(); m.emissiveMap.repeat.set(wd / 20, hgt / 30); m.emissiveMap.needsUpdate = true;
  const b = box(wd, hgt, wd, m, x, hgt / 2, z, scene, false); city.push(b);
} }

// ================================================================ ships
const shipMat = std(0x1b1f27, 0.35, 0.8), shipGlow = new THREE.MeshBasicMaterial({ color: 0x6fe9ff, toneMapped: false });
function ship(x, y, z, R) {
  const g = new THREE.Group(); g.position.set(x, y, z); scene.add(g);
  const hull = new THREE.Mesh(new THREE.SphereGeometry(R, 48, 16), shipMat); hull.scale.y = 0.16; g.add(hull);
  const dome = new THREE.Mesh(new THREE.SphereGeometry(R * 0.32, 32, 12), shipMat); dome.scale.y = 0.4; dome.position.y = R * 0.1; g.add(dome);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(R * 0.82, R * 0.012, 6, 96), shipGlow); ring.rotation.x = Math.PI / 2; ring.position.y = -R * 0.11; g.add(ring);
  const core = new THREE.Mesh(new THREE.CircleGeometry(R * 0.22, 48), new THREE.MeshBasicMaterial({ color: 0x9ff3ff, toneMapped: false, transparent: true, opacity: 0.3 }));
  core.rotation.x = Math.PI / 2; core.position.y = -R * 0.155; g.add(core);
  for (let i = 0; i < 24; i++) { const a = i / 24 * Math.PI * 2; const l = new THREE.Mesh(new THREE.SphereGeometry(R * 0.018, 8, 6), shipGlow); l.position.set(Math.cos(a) * R * 0.95, -R * 0.03, Math.sin(a) * R * 0.95); g.add(l); }
  g.userData = { core, ring, R };
  return g;
}
const shipA = ship(-70, 105, 18, 46);       // over the blue stand
const shipB = ship(60, 140, -80, 60);
const shipC = ship(-210, 120, 60, 55);      // over the city
// harvest beams (open cylinders, soft vertical gradient)
const beamTex = canvasTex(8, 256, (c, w, h) => { const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, 'rgba(255,255,255,0.9)'); g.addColorStop(0.7, 'rgba(255,255,255,0.45)'); g.addColorStop(1, 'rgba(255,255,255,0.15)'); c.fillStyle = g; c.fillRect(0, 0, w, h); }, [1, 1], false);
function lightBeam(x, z, top, r) {
  const m = new THREE.MeshBasicMaterial({ color: 0x9ff3ff, map: beamTex, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false, fog: false });
  const b = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.75, r, top, 48, 1, true), m); b.position.set(x, top / 2, z); scene.add(b);
  const inner = b.clone(); inner.material = m.clone(); inner.scale.set(0.55, 1, 0.55); scene.add(inner);
  return { b, inner, m, m2: inner.material, top };
}
const beamBlue = lightBeam(-49, 18, 92, 20);
const cityBeams = [[-170, 40], [-230, 90], [-150, -40], [-260, -10], [-120, 120]].map(([x, z]) => lightBeam(x, z, 115, 13));
// people drifting up inside the city beams
const riseDots = cityBeams.map((b, i) => {
  const r = rng(70 + i), n = 70, a = [];
  for (let k = 0; k < n; k++) { const an = r() * 6.283, rr = Math.sqrt(r()) * 8; a.push(b.b.position.x + Math.cos(an) * rr, r(), b.b.position.z + Math.sin(an) * rr); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(a, 3));
  const pts = new THREE.Points(g, new THREE.PointsMaterial({ color: 0xffffff, size: 2.4, sizeAttenuation: true, transparent: true, opacity: 0, fog: false, depthWrite: false }));
  scene.add(pts); pts.userData.seed = a.filter((_, j) => j % 3 === 1); return pts;
});
const beamLight = new THREE.PointLight(0x9ff3ff, 0, 90, 1.2); beamLight.position.set(-46, 30, 18); scene.add(beamLight);
// the scan before the match: a thin fan sweeping only the blue stand (rewind clue)
const scan = new THREE.Mesh(new THREE.ConeGeometry(14, 100, 4, 1, true), new THREE.MeshBasicMaterial({ color: 0x6fe9ff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false, fog: false }));
scan.scale.set(1, 1, 0.08); scene.add(scan);

// ================================================================ cast (vivid, distinct colours)
const numTex = (n, fg, bg) => canvasTex(256, 256, (c, w, h) => { c.clearRect(0, 0, w, h); c.fillStyle = fg; c.font = 'bold 200px DejaVu Sans'; c.textAlign = 'center'; c.strokeStyle = bg; c.lineWidth = 10; c.strokeText(n, w / 2, 205); c.fillText(n, w / 2, 205); }, [1, 1]);
function jersey(ch, n, fg = '#ffffff', bg = '#111') {
  const tx = numTex(n, fg, bg);
  const back = plane(1.3, 1.3, new THREE.MeshStandardMaterial({ map: tx, transparent: true, roughness: 0.8, depthWrite: false }), 0, 1.05, -0.505, Math.PI, ch.torso); back.renderOrder = 2;
  const front = plane(0.42, 0.42, back.material, 0.5, 1.5, 0.505, 0, ch.torso); front.renderOrder = 2;
}
const striker = makeChar('striker', { face: 'striker', top: 'crimson', legs: 'white', shoe: '#c01822', seed: 10, hair: { color: '#2a1c12', style: 'short' }, hat: { type: 'headband', color: '#f2f2ee' } });
const keeper = makeChar('keeper', { face: 'keeper', top: 'lime', legs: 'black', shoe: '#e0621a', gloves: 'orange', seed: 20, hair: { color: '#b8904a', style: 'bob' } });
const ref = makeChar('ref', { face: 'ref', top: 'mustard', legs: 'black', seed: 30, necklace: '#c9ced2', pendant: '#c9ced2', hair: { color: '#b9b4aa', style: 'buzz' } });
const exwife = makeChar('exwife', { face: 'exwife', top: 'cobalt', legs: 'khaki', seed: 40, scarf: 'sky', earrings: '#e8e6e0', hair: { color: '#2b1a10', style: 'curly' } });
const son = makeChar('son', { face: 'son', child: true, top: 'red', legs: 'denim', seed: 50, hat: { type: 'cap', color: '#b3202c' } });
const daughter = makeChar('daughter', { face: 'daughter', child: true, top: 'red', legs: 'denim', seed: 60, hair: { color: '#3a2416', style: 'long' } });
jersey(striker, '9'); jersey(son, '9'); jersey(daughter, '9'); jersey(keeper, '1', '#111', '#e8ffcc');
// the family stands in the blue stand, row 2
const FAM_Y = rowTop(2), FAM_X = -(rowX(2) - 0.3), FAM_Z = 15;

// ================================================================ blocking
const KEEP_LINE = V(0, 0, 0.9), KEEP_OUT = V(0, 0, 16.4), STRIKE = V(0, 0, 20.6), HUG_S = V(0, 0, 18.9);
const BALL_END = V(17, 1.2, -10);
function ballPos(t) {
  if (t < KICK) return SPOT.clone();
  const k = clamp((t - KICK) / 0.95);
  const p = SPOT.clone().lerp(BALL_END, k); p.y = 0.45 + Math.sin(k * Math.PI) * 4.2 + k * 0.8;
  return p;
}
const liftOf = (t, seed) => { const a = Math.max(0, t - LIFT - seed * 2.2); return a * a * 1.6 + a * 0.8; };

function update(t) {
  for (const c of [striker, keeper, ref, exwife, son, daughter]) stand(c);
  const bp = ballPos(t); ball.position.copy(bp); ball.rotation.x = t > KICK ? -(t - KICK) * 18 : 0; ball.visible = t < KICK + 1.3;

  // ---------------- keeper
  const kp = keeper;
  if (t < 3.6) { kp.root.position.copy(KEEP_LINE); kp.root.rotation.y = 0; }
  else if (t < 14.4) {
    walkPath(kp, t, 3.6, 6.4, [KEEP_LINE, KEEP_OUT], { speed: 6, amt: 0.8 });
    if (t > 6.4) kp.root.rotation.y = 0;
  } else if (t < 16.2) {                                  // turns and jogs back to his line
    const k = clamp((t - 14.4) / 1.6), p = KEEP_OUT.clone().lerp(KEEP_LINE, smooth(k));
    kp.root.position.copy(p); kp.root.rotation.y = k < 0.92 ? Math.PI : lerp(Math.PI, 2 * Math.PI, (k - 0.92) / 0.08);
    if (k < 0.95) runCycle(kp, (t - 14.4) * 10, 0.7);
  } else if (t < 19.0) { kp.root.position.copy(KEEP_LINE); kp.root.rotation.y = 0; }
  else if (t < 20.6) {
    const k = clamp((t - 19.0) / 1.6), dest = HUG_S.clone().add(V(1.0, 0, -1.2));
    kp.root.position.copy(KEEP_LINE.clone().lerp(dest, smooth(k))); kp.root.rotation.y = 0;
    if (k < 0.95) runCycle(kp, (t - 19) * 11, 1.1 * Math.sin(Math.min(1, k * 1.2) * Math.PI) + 0.25);
  } else { kp.root.position.copy(HUG_S.clone().add(V(1.0, 0, -1.2))); kp.root.rotation.y = 0; }
  // ready stance on the line: knees bent, hands out, trembling
  if ((t >= 0 && t < 3.6) || (t >= 16.2 && t < 19.0)) {
    kp.hips.position.y = 1.75; kp.thighL.rotation.x = kp.thighR.rotation.x = -0.25; kp.kneeL.rotation.x = kp.kneeR.rotation.x = 0.45; kp.torso.rotation.x = 0.2;
    kp.armL.rotation.z = 0.75; kp.armR.rotation.z = -0.75; kp.armL.rotation.x = kp.armR.rotation.x = -0.4;
    kp.torso.rotation.z = Math.sin(t * 31) * 0.012;
  }
  // talking to the striker: hands together, begging
  if (t >= 6.4 && t < 14.4) {
    const beg = kf(t, [[6.4, 0], [6.9, 1], [13.8, 1], [14.3, 0]]);
    for (const s of ['L', 'R']) { kp['arm' + s].rotation.x = lerp(0, -1.3, beg); kp['elbow' + s].rotation.x = lerp(0, -1.0, beg); kp['arm' + s].rotation.z = (s === 'L' ? -0.35 : 0.35) * beg; }
    kp.torso.rotation.x = 0.1 * beg; kp.torso.rotation.z = Math.sin(t * 29) * 0.01;
  }
  // ball goes wide: he follows it, freezes, then runs and holds the striker
  if (t >= KICK && t < 19.0) {
    lookAt(kp, bp.clone().add(V(0, 0, 0)), 0.9);
    const stun = kf(t, [[KICK, 0], [18.3, 0], [18.6, 1]]);
    kp.armL.rotation.z = lerp(0.75, 0.15, stun); kp.armR.rotation.z = lerp(-0.75, -0.15, stun); kp.hips.position.y = lerp(1.75, 1.95, stun); kp.thighL.rotation.x = kp.thighR.rotation.x = lerp(-0.25, 0, stun); kp.kneeL.rotation.x = kp.kneeR.rotation.x = lerp(0.45, 0, stun); kp.torso.rotation.x = lerp(0.2, 0, stun);
  }
  const hug = kf(t, [[20.4, 0], [20.8, 1], [29.6, 1], [30.0, 0]]);
  if (hug > 0) for (const [c, s] of [[kp, 1], [striker, -1]]) {
    c.armL.rotation.x = c.armR.rotation.x = lerp(c.armL.rotation.x, -1.45, hug); c.armL.rotation.z = lerp(0, -0.55, hug); c.armR.rotation.z = lerp(0, 0.55, hug);
    c.elbowL.rotation.x = c.elbowR.rotation.x = -0.25 * hug;
  }
  if (t >= 20.4 && t < 31.0) { kp.neck.rotation.y = 0.75 * hug; kp.neck.rotation.x = 0.15 - (t > 25.5 ? kf(t, [[25.5, 0], [26.3, 0.55]]) : 0); kp.torso.rotation.x = 0.12 * hug + Math.sin(t * 9) * 0.02 * hug; }
  // collapse when the screen says harvest
  const fall = kf(t, [[31.2, 0], [32.0, 1]]);
  if (fall > 0) {
    kp.root.position.copy(HUG_S.clone().add(V(1.6, 0, -1.6))); kp.root.rotation.y = 0.5;
    kneel(kp, 0.55 * fall); for (const s of ['L', 'R']) { kp['arm' + s].rotation.x = -2.6 * fall; kp['elbow' + s].rotation.x = -1.9 * fall; kp['arm' + s].rotation.z = (s === 'L' ? 0.4 : -0.4) * fall; }
    kp.neck.rotation.x = 0.5 * fall;
  }
  if (t >= 31.0 && t < 31.2) { kp.root.position.copy(HUG_S.clone().add(V(1.6, 0, -1.6))); kp.root.rotation.y = 0.5; }
  setExpr(kp, kf(t, [[0, 0.75], [16.5, 0.85], [18.4, 0.3], [20.4, 0.15], [24.4, 0.15], [25.6, 0.9], [40, 1]]), 0);
  blink(kp, t, 3); speakAll(kp, t, CUE);

  // ---------------- striker
  const st = striker;
  if (t < 16.8) { st.root.position.copy(STRIKE); st.root.rotation.y = Math.PI; }
  else if (t < KICK) {                                    // three steps, kick with the right foot
    const k = clamp((t - 16.8) / (KICK - 16.8)); st.root.position.copy(STRIKE.clone().lerp(V(-0.7, 0, 19.3), smooth(k))); st.root.rotation.y = Math.PI - 0.25;
    runCycle(st, (t - 16.8) * 13, 0.9);
  } else {
    const k = clamp((t - KICK) / 0.25);
    st.root.position.copy(V(-0.7, 0, 19.3).lerp(HUG_S, clamp((t - KICK - 0.4) / 1.2))); st.root.rotation.y = Math.PI - 0.25 * (1 - clamp((t - KICK) / 1.6));
    st.thighR.rotation.x = lerp(-1.4, 0, clamp((t - KICK - 0.15) / 0.5)) * (t < KICK + 0.65 ? 1 : 0);
    st.armL.rotation.z = -0.5 * (1 - k * 0.4) * (t < KICK + 0.8 ? 1 : 0);
  }
  if (t < KICK) { st.neck.rotation.x = kf(t, [[0, 0.35], [6.6, 0.35], [7.0, 0], [12.5, 0], [13.2, 0.5], [16.4, 0.5], [16.8, 0.2]]); }
  else if (t < 20.4) { lookAt(st, bp, 0.5); }
  // looks up into the beam, then at the stand where his kids are
  if (t >= 25.6 && t < 33.0 && hug < 0.6) lookAt(st, hp(son), 0.9);
  else if (t >= 25.6 && t < 31.0) { st.neck.rotation.x = -kf(t, [[25.6, 0], [26.4, 0.45]]); st.neck.rotation.y = 0; }
  const hands = kf(t, [[32.6, 0], [33.2, 1]]);    // looks at his hands
  if (hands > 0) {
    st.root.position.copy(HUG_S); st.root.rotation.y = Math.PI - 0.3;
    for (const s of ['L', 'R']) { st['arm' + s].rotation.x = -1.0 * hands; st['elbow' + s].rotation.x = -1.2 * hands; st['arm' + s].rotation.z = (s === 'L' ? -0.25 : 0.25) * hands; st['arm' + s].rotation.y = (s === 'L' ? -0.3 : 0.3) * hands; }
    st.neck.rotation.x = 0.55 * hands - kf(t, [[33.6, 0], [34.0, 0.4]]);
  }
  setExpr(st, kf(t, [[0, 0.2], [12, 0.25], [13, 0.5], [17.6, 0.3], [25.6, 0.5], [26.4, 1], [40, 1]]), kf(t, [[0, 0.3], [12, 0.15], [13, 0]]));
  blink(st, t, 7); speakAll(st, t, CUE);

  // ---------------- referee
  ref.root.position.set(9.5, 0, 15.5); ref.root.rotation.y = yawTo(ref.root.position, SPOT) + 0.3;
  const wh = kf(t, [[0, 0], [16.0, 0], [16.25, 1], [16.6, 1], [16.9, 0]]);
  reach(ref, 'R', wh, 0.55); ref.elbowR.rotation.x = -1.6 * wh; ref.armR.rotation.z = 0.35 * wh;
  if (t > 25) lookAt(ref, V(-45, 30, 18), clamp((t - 25) / 1));
  setExpr(ref, t > 25 ? 0.8 : 0, 0.15); blink(ref, t, 9);

  // ---------------- the family in the blue stand (they rise in the beam)
  const fam = [[exwife, 0, 0, 0], [son, -1.9, 0.4, 1], [daughter, 1.9, 0.8, 2]];
  for (const [c, dz, lag, i] of fam) {
    const lift = liftOf(t, lag * 0.18);
    c.root.position.set(FAM_X, FAM_Y + lift, FAM_Z + dz); c.root.rotation.y = Math.PI / 2 + Math.sin(lift * 0.12 + i) * Math.min(1, lift * 0.05);
    const pray = t < 17.9 ? 1 : 0;
    if (c === exwife) { if (pray) for (const s of ['L', 'R']) { c['arm' + s].rotation.x = -1.5; c['elbow' + s].rotation.x = -1.1; c['arm' + s].rotation.z = s === 'L' ? -0.45 : 0.45; } c.neck.rotation.x = pray ? 0.25 : 0; }
    else if (pray) { c.armL.rotation.x = -0.4; c.armL.rotation.z = c === son ? -0.6 : 0.6; }   // holding mum's arm
    if (t >= 17.9 && t < LIFT) { const up = kf(t, [[17.9, 0], [18.2, 1], [22.8, 1], [23.4, 0]]); c.armL.rotation.x = c.armR.rotation.x = -2.8 * up + Math.sin(t * 10 + i) * 0.15 * up; }
    if (lift > 0) { const k = clamp(lift / 2); for (const s of ['L', 'R']) { c['arm' + s].rotation.x = lerp(0, -0.7, k); c['arm' + s].rotation.z = (s === 'L' ? 0.9 : -0.9) * k; } c.thighL.rotation.x = 0.3 * k; c.kneeL.rotation.x = 0.5 * k; c.neck.rotation.x = 0.35 * k; }
    setExpr(c, t < 17.9 ? 0.55 : t < 23.8 ? 0 : kf(t, [[23.8, 0.2], [24.8, 1]]), 0); blink(c, t, 11 + i * 3);
  }

  // ---------------- crowds
  const blueArms = (t, p) => t < 17.9 ? (p.s < 0.75 ? 'pray' : 'down') : t < 23.6 ? 'up' : t < LIFT ? 'down' : 'reach';
  blueCrowd.update(t, (t, p, k) => {
    const lift = liftOf(t, p.s * 1.1 + (9 - p.row) * 0.04);
    const cheer = t > 17.9 && t < 23.6 ? Math.abs(Math.sin(t * 7 + k)) * 0.45 : 0;
    return { arms: blueArms(t, p), bob: cheer + (t < 17.9 ? Math.sin(t * 2 + k) * 0.03 : 0), lift, spin: lift * 0.05 * (p.s - 0.5), tilt: Math.min(0.5, lift * 0.02) * (p.s - 0.5), roll: Math.min(0.4, lift * 0.015) * (p.s - 0.3) };
  });
  redCrowd.update(t, (t, p, k) => {
    const arms = t < 17.9 ? (p.s < 0.55 ? 'pray' : 'down') : 'down';
    return { arms, bob: t > 17.9 ? -0.25 * clamp((t - 17.9) / 0.6) : Math.sin(t * 2 + k) * 0.03, lift: 0, spin: 0, tilt: t > 17.9 ? 0.25 * clamp((t - 17.9)) * p.s : 0, roll: 0 };
  });

  // ---------------- sky: scan, beams, ships
  for (const [s, ph] of [[shipA, 0], [shipB, 1], [shipC, 2]]) { s.rotation.y = t * 0.03 + ph; s.position.y += Math.sin(t * 0.4 + ph) * 0.02; s.userData.core.material.opacity = 0.3 + 0.6 * kf(t, [[0, 0], [BEAMS - 0.6, 0], [BEAMS, 1]]); }
  const scanOn = kf(t, [[0, 0], [1.8, 0], [2.3, 1], [4.6, 1], [5.2, 0]]);
  scan.material.opacity = 0.4 * scanOn; scan.visible = scanOn > 0;
  scan.position.set(-50, 55, -15 + (t - 1.8) * 20); scan.rotation.set(0, 0, -0.1);
  const bOn = kf(t, [[0, 0], [BEAMS, 0], [BEAMS + 0.8, 1], [36, 1], [37.4, 0.4]]);
  for (const b of [beamBlue, ...cityBeams]) {
    const grow = kf(t, [[0, 0], [BEAMS, 0], [BEAMS + 0.7, 1]]);
    b.b.scale.y = b.inner.scale.y = Math.max(0.001, grow); b.b.position.y = b.inner.position.y = b.top - b.top * grow / 2;
    b.m.opacity = 0.16 * bOn; b.m2.opacity = 0.22 * bOn * (0.85 + 0.15 * Math.sin(t * 13));
  }
  beamLight.intensity = 240 * bOn;
  for (const pts of riseDots) {
    const pa = pts.geometry.attributes.position; pts.material.opacity = 0.9 * kf(t, [[0, 0], [BEAMS + 0.6, 0], [BEAMS + 1.2, 1]]);
    for (let k = 0; k < pa.count; k++) pa.setY(k, ((pts.userData.seed[k] * 100 + Math.max(0, t - BEAMS) * (6 + pts.userData.seed[k] * 6)) % 110));
    pa.needsUpdate = true;
  }
  drawScreen(t);
}

// ================================================================ trailer edit
const sh = (x, y, z) => V(x, y, z);
const famC = () => hp(exwife);
const EDIT = [
  // HOOK: the family rising in the beam
  { d: 1.6, s: 26.0, c: () => { const h = famC(); return cam(V(h.x + 13, h.y - 3.0, h.z + 2.5), V(h.x + 11.5, h.y - 2.6, h.z + 2.0), h.clone().add(V(0, -0.8, 0)), null, 50, 46, 0.04); } },
  { d: 1.6, s: 0.4, whoosh: 0, c: () => cam(V(18, 3.2, 44), V(16, 3.6, 41), V(-20, 70, -20), V(-24, 80, -18), 62, 58, 0.03) },                    // ships over the stadium
  { d: 2.3, s: 1.2, c: () => cam(V(0, 9, 52), V(0, 11, 44), V(0, 25, -24.4), null, 44, 40, 0.02) },                                                // A1: the screen
  { d: 1.4, s: 2.6, c: () => cam(V(30, 9, 34), V(28, 10, 30), V(-46, 18, 4), V(-46, 20, 20), 50, 48, 0.03) },                                    // the scan only sweeps BLUE
  { d: 1.3, s: 4.0, c: () => { const h = famC(); return cam(P(h, V(1, 0, 0), 9, UP, -0.4, V(0, 0, 1), -1.5), P(h, V(1, 0, 0), 8, UP, -0.4, V(0, 0, 1), -1.2), h.clone().add(V(0, -1.2, 0)), null, 44, 42, 0.03); } },  // family praying
  { d: 1.3, s: 4.6, c: () => { const h = hp(keeper); return cam(P(h, V(0, 0, 1), 9, UP, -2.8, V(1, 0, 0), 1.5), P(h, V(0, 0, 1), 7.5, UP, -2.5, V(1, 0, 0), 1.3), h.clone().add(V(0, -1.2, 0)), null, 42, 40, 0.04); } }, // keeper walks out
  { d: 1.1, s: 5.9, c: () => cam(V(-2.6, 5.6, 14.6), V(-2.4, 5.5, 15.1), V(0, 4.9, 20.6), null, 38, 36, 0.03) },
  { d: 3.3, s: 7.0, whoosh: 0, c: () => cam(V(2.4, 5.7, 22.6), V(2.25, 5.6, 22.0), V(0, 4.9, 16.4), null, 37, 35, 0.025) },                                        // L1
  { d: 1.9, s: 10.4, c: () => cam(V(-2.4, 5.7, 14.4), V(-2.25, 5.6, 15.0), V(0, 4.9, 20.6), null, 37, 35, 0.025) },                                                   // L2
  { d: 1.6, s: 12.3, c: () => { const h = famC(); return cam(P(h, V(1, 0, 0), 13, UP, -0.5), P(h, V(1, 0, 0), 11.5, UP, -0.6), h.clone().add(V(0, -1.8, 0)), null, 40, 38, 0.03); } },  // his kids, in his shirt, in the BLUE stand
  { d: 0.9, s: 13.9, c: () => cam(V(-2.3, 5.5, 22.4), V(-2.2, 5.5, 22.0), V(0, 4.9, 16.4), null, 34, 32, 0.02) },
  { d: 1.4, s: 14.6, whoosh: 0, c: () => cam(V(4, 7.5, 30), V(3.5, 7.0, 28), V(0, 2.5, 6), null, 44, 42, 0.03) },                                    // keeper jogs back
  { d: 0.8, s: 16.0, c: () => faceCam(ref, 5.4, 4.6, { side: 0.8, fov: 42, tgtUp: -0.6 }) },                                                       // whistle
  { d: 0.75, s: 16.75, c: () => cam(V(-7, 1.6, 22), V(-6, 1.4, 21), V(0, 1.0, 19), null, 40, 38, 0.05) },                                            // run-up
  { d: 1.2, s: KICK - 0.05, c: () => cam(V(-5, 4.2, -4), V(-3.5, 4.0, -4.6), SPOT, null, 52, 52, 0.03), track: (pos, tgt, t) => tgt.copy(ballPos(t)) },   // the ball goes wide
  { d: 1.1, s: 18.5, c: () => cam(V(-14, 6, 30), V(-15.5, 6.5, 28), V(-46, 12, 12), null, 48, 46, 0.06) },                                         // BLUE erupts
  { d: 1.0, s: 18.4, c: () => faceCam(keeper, 4.8, 4.0, { side: 0.4, fov: 38, tgtUp: -0.4 }) },
  { d: 1.0, s: 19.6, c: () => cam(V(14, 5.0, 12.5), V(13, 4.8, 13), V(0, 3.2, 15.5), null, 54, 50, 0.05) },                                            // runs into his arms
  { d: 3.6, s: 21.0, c: () => { const h = hp(keeper); return cam(P(h, V(0, 0, 1), 3.6, V(1, 0, 0), 3.2, UP, 0.2), P(h, V(0, 0, 1), 3.2, V(1, 0, 0), 2.8, UP, 0.1), h.clone().add(V(0, -0.3, 0)), null, 40, 37, 0.025); } },  // L3 over the striker's shoulder
  { d: 1.5, s: 23.8, whoosh: 0, c: () => cam(V(10, 4, 34), V(9, 3.4, 33), V(-40, 60, 16), V(-46, 30, 18), 64, 60, 0.04) },                          // beams fall
  { d: 1.5, s: 25.2, c: () => cam(V(-14, 12, 40), V(-16, 13, 37), V(-46, 14, 14), V(-46, 20, 14), 46, 42, 0.03) },                                  // the blue stand rises
  { d: 1.3, s: 26.3, c: () => { const h = hp(striker); return cam(h.clone().add(V(-3.4, -0.2, -4.0)), h.clone().add(V(-3.0, -0.25, -3.5)), h.clone().add(V(0, 0.2, 0)), null, 40, 37, 0.03); } },                                                     // he looks up
  { d: 1.5, s: 27.6, c: () => { const h = famC(); return cam(V(-8, 4, 24), V(-9, 4.5, 23), h.clone().add(V(0, 1, 0)), null, 36, 30, 0.04); } },       // his kids, reaching down
  { d: 1.2, s: 28.9, c: () => cam(V(-60, 130, 160), V(-66, 128, 152), V(-185, 40, 30), null, 58, 55, 0.03) },                                             // the city empties
  { d: 2.3, s: 30.1, c: () => cam(V(-3, 6, 34), V(-2, 8, 27), V(0, 25, -24.4), null, 48, 44, 0.03) },                                               // A2 screen
  { d: 1.2, s: 31.2, c: () => cam(V(9, 4.2, 26), V(8, 3.8, 25), V(1, 2.2, 17.6), null, 44, 42, 0.03) },                                             // keeper collapses
  { d: 1.2, s: 32.7, c: () => { const h = hp(striker), f = fwd(striker); const r = V(f.z, 0, -f.x); return cam(P(h, f, 4.2, r, -2.6, UP, -1.2), P(h, f, 3.8, r, -2.3, UP, -1.2), P(h, f, 0.8, UP, -1.3), null, 44, 42, 0.02); } },  // his hands
  { d: 2.0, s: 33.7, c: () => faceCam(striker, 4.4, 3.7, { side: -0.6, fov: 38, tgtUp: -0.35 }) },                                                 // L4
  { d: 1.6, s: 35.7, c: () => cam(V(26, 16, 46), V(28, 19, 50), V(-36, 10, 16), null, 56, 58, 0.02) },                                                 // empty blue stand
  { d: 1.8, s: 37.3, black: true, c: () => cam(V(28, 19, 50), V(28, 19, 50.2), V(-36, 10, 16), null, 58) },
];
const SFX = [
  { type: 'drone', t: 0.4, d: 4.5, gain: -2 }, { type: 'crowd', t: 3.8, d: 3.5, gain: -6 }, { type: 'wind', t: 0.4, d: 16, gain: -10 },
  { type: 'zap', t: 2.3, d: 1.6, gain: -10 },
  { type: 'crowd', t: 14.6, d: 1.6, gain: -6 }, { type: 'beep', t: 16.25, f: 2900, d: 0.4, gain: -8 },
  { type: 'steps', t: 16.8, d: 0.7, every: 0.2, gain: -4 }, { type: 'thud', t: KICK, f0: 120, d: 0.15, gain: -2 },
  { type: 'crowd', t: 18.5, d: 2.0, gain: 0 }, { type: 'steps', t: 19.6, d: 1.0, every: 0.18, gain: -6 },
  { type: 'drone', t: 23.8, d: 4.5, gain: 0 }, { type: 'hum', t: 25.2, d: 3, f: 55, gain: -4 },
  { type: 'wind', t: 28.9, d: 1.2, gain: -6 }, { type: 'glitch', t: 30.1, d: 0.6, gain: -10 },
  { type: 'thud', t: 31.6, f0: 70, d: 0.25, gain: -8 },
];
const SPEAKER = { striker: 'STRIKER', keeper: 'GOALKEEPER', pa: 'STADIUM SIGNAL' };
run({ CUE, SPEAKER, EDIT, update, REVEAL, SFX, KEY: 45,
  HOOK: { text: 'Win the penalty.<br><b>Save your nation.</b>', until: 2.8 }, TAG: 'DARK FICTION · EP 3' });
