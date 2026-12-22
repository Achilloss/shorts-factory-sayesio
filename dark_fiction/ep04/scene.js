// DARK FICTION — Episode 4: FIVE MINUTES
// A photo shop where you can see the dead for five minutes. Daniel asks for his mother. Twist: HE is
// the dead one (he walks back into his own photo), she is alive and pays with her life, 47 times.
// Rewind clue: his own full-length photo hangs on the wall in the first shot; she checks her watch.
import {
  THREE, scene, camera, renderer, V, UP, P, cam, faceCam, kf, smooth, clamp, lerp, noise, rng, yawTo,
  makeRoom, TEX, PROPS, HELD, std, box, rbox, cyl, plane, canvasTex, makeChar, hold, stand, kneel, walk,
  walkPath, blink, setExpr, speakAll, hp, fwd, lookAt, reach, dust, beam, run,
} from 'engine';

const CUE = { L1: 2.0, L2: 11.6, L3: 14.9, L4: 15.9, L5: 27.0, L6: 29.0, L7: 33.0, L8: 37.0, L9: 39.8 };
const INTO = 22.0, AGE = 24.7, REVEAL = 22.0;
renderer.toneMappingExposure = 1.5;

// ================================================================ the shop
makeRoom({ w: 7, d: 6, h: 9.5, openings: [{ wall: 'left', a: -1.7, b: 1.3, y0: 0, y1: 6.6 }], floor: TEX.wood(31, 55, [3, 3]), wall: TEX.wallpaper('#2e3a2c', 'rgba(150,140,90,.16)', 4), ceil: 0x15130f, skirting: 0x1a120c });
scene.add(new THREE.HemisphereLight(0x8a7a66, 0x1a120c, 0.55));
const warm = new THREE.PointLight(0xffc98a, 34, 22, 1.5); warm.position.set(1.5, 8.2, -1); warm.castShadow = true; warm.shadow.mapSize.set(1024, 1024); scene.add(warm);
const wallWash = new THREE.SpotLight(0xffe2b8, 160, 30, 0.7, 0.6, 1.3); wallWash.position.set(0, 9, 4); wallWash.target.position.set(0, 4.5, -6); scene.add(wallWash, wallWash.target);
const counterLamp = PROPS.lamp(4.8, 3.9, 2.6, { color: 0xffc070, intensity: 6, dist: 10 });
// pendant bulb
cyl(0.02, 0.02, 1.6, std(0x111111), 1.5, 8.7, -1); { const b = new THREE.Mesh(new THREE.SphereGeometry(0.22, 16, 12), new THREE.MeshBasicMaterial({ color: 0xffe2a8, toneMapped: false })); b.position.set(1.5, 7.85, -1); scene.add(b); }
const shopDust = dust(V(0, 4.5, -1), V(13, 8, 10), { color: 0xffe6c0, n: 600 });
beam(V(1.5, 8, -1), V(0, 0, -3), { color: 0xffd9a0, opacity: 0.04, width: 5 });

// photos of the dead: framed portraits built from face textures
const loader = new THREE.TextureLoader();
const FT = {};
for (const n of ['son', 'mom', 'p1', 'p2', 'p3', 'p4', 'p5', 'p6']) { FT[n] = await loader.loadAsync(`build/faces/${n}.png`); FT[n].colorSpace = THREE.SRGBColorSpace; }
const faceT = n => FT[n];
const frameWood = std(0x2a1a10, 0.45), gold = std(0xb8913a, 0.35, 0.8);
function portrait(face, w, h, x, y, z, { shirt = '#3a3a3a', bg = '#6b6150', sepia = true, full = false, legs = '#151515', parent = scene } = {}) {
  const g = new THREE.Group(); g.position.set(x, y, z); parent.add(g);
  rbox(w + 0.3, h + 0.3, 0.14, 0.03, frameWood, 0, 0, 0, g);
  rbox(w + 0.08, h + 0.08, 0.16, 0.02, gold, 0, 0, 0.01, g);
  const tint = sepia ? 0xe8d6b4 : 0xffffff;
  const bgTex = canvasTex(128, 160, (c, cw, ch) => { const gr = c.createRadialGradient(cw / 2, ch * 0.4, 5, cw / 2, ch * 0.45, cw); gr.addColorStop(0, bg); gr.addColorStop(1, '#14110c'); c.fillStyle = gr; c.fillRect(0, 0, cw, ch); }, [1, 1]);
  plane(w, h, new THREE.MeshStandardMaterial({ map: bgTex, roughness: 0.6, color: tint }), 0, 0, 0.1, 0, g);
  const s = full ? h / 5.6 : h / 2.2;              // head size in the picture
  const hy = full ? h / 2 - s * 0.75 : h * 0.12;
  if (full) {   // whole figure: hoodie, arms, legs
    const body = (bw, bh, bx, by, c) => plane(bw * s, bh * s, std(c, 0.8, 0, { color: new THREE.Color(c).multiply(new THREE.Color(tint)) }), bx * s, hy + by * s, 0.11, 0, g);
    body(1.5, 1.5, 0, -1.3, shirt); body(0.62, 1.35, -1.08, -1.32, shirt); body(0.62, 1.35, 1.08, -1.32, shirt);
    body(0.68, 1.4, -0.36, -2.75, legs); body(0.68, 1.4, 0.36, -2.75, legs);
  } else plane(w * 0.92, h * 0.4, std(shirt, 0.8, 0, { color: new THREE.Color(shirt).multiply(new THREE.Color(tint)) }), 0, -h * 0.3, 0.11, 0, g);
  const f = plane(s * 0.97, s, new THREE.MeshStandardMaterial({ map: faceT(face), alphaTest: 0.5, roughness: 0.7, color: tint }), 0, hy, 0.12, 0, g);
  f.renderOrder = 2;
  // glass
  plane(w, h, new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.05, metalness: 0.3, transparent: true, opacity: 0.08 }), 0, 0, 0.16, 0, g);
  return g;
}
const WALL = -5.88;
// his own full-length photo: big, low on the wall, you can walk into it (the clue in the very first shot)
const SON_FRAME = V(-3.2, 3.15, WALL);
const sonFrame = portrait('son', 2.5, 4.3, SON_FRAME.x, SON_FRAME.y, SON_FRAME.z, { shirt: '#0f9199', full: true, bg: '#7a6c55', sepia: true });
const MOM_PHOTO = V(1.6, 5.0, WALL);
portrait('mom', 1.1, 1.4, MOM_PHOTO.x, MOM_PHOTO.y, MOM_PHOTO.z, { shirt: '#bf2f7a', bg: '#7a6650' });
const others = [['p1', -5.6, 6.6, 1.1, 1.4, '#33343a'], ['p2', -4.3, 7.4, 0.9, 1.15, '#5c3a22'], ['p3', -1.2, 6.9, 1.0, 1.3, '#1b2a55'], ['p4', 0.2, 7.7, 0.8, 1.0, '#e88aa8'],
  ['p5', 3.2, 6.9, 1.0, 1.3, '#14905a'], ['p6', 4.9, 5.4, 1.1, 1.4, '#7d8087'], ['p1', 5.4, 7.6, 0.7, 0.9, '#33343a'], ['p3', 3.4, 4.7, 0.8, 1.0, '#a8905a'],
  ['p2', -0.6, 4.6, 0.8, 1.0, '#7434c2'], ['p5', -5.4, 4.5, 0.9, 1.2, '#1f56c4'], ['p6', 1.8, 7.9, 0.7, 0.9, '#5a0e14']];
for (const [f, x, y, w, h, c] of others) portrait(f, w, h, x, y, WALL, { shirt: c });
// an empty frame waits next to his (for her)
const emptyFrame = new THREE.Group(); emptyFrame.position.set(-0.95, 2.6, WALL); scene.add(emptyFrame);
rbox(1.3, 1.6, 0.14, 0.03, frameWood, 0, 0, 0, emptyFrame); rbox(1.08, 1.38, 0.16, 0.02, gold, 0, 0, 0.01, emptyFrame);
plane(1.0, 1.3, std(0x0c0a08, 0.9), 0, 0, 0.1, 0, emptyFrame);

// the door to the other side (left wall), warm white light behind it
const door = PROPS.door(-6.95, 0.2, Math.PI / 2, { color: '#3a2216', w: 2.6, h: 6.4 });
const doorGlow = plane(2.6, 6.4, new THREE.MeshBasicMaterial({ color: 0xfff1d6, toneMapped: false }), -7.4, 3.2, 0.2, Math.PI / 2);
const doorLight = new THREE.PointLight(0xffe7c4, 0, 14, 1.4); doorLight.position.set(-5.8, 3.6, 0.2); scene.add(doorLight);
// counter, ledger, clock
const counter = new THREE.Group(); counter.position.set(5.4, 0, 2.2); scene.add(counter);
rbox(2.2, 3.2, 5.0, 0.05, std(0x3a2414, 0.5), 0, 1.6, 0, counter); rbox(2.5, 0.16, 5.3, 0.04, std(0x24160c, 0.35), 0, 3.25, 0, counter);
const clock = new THREE.Group(); clock.position.set(6.72, 6.4, -2.5); clock.rotation.y = -Math.PI / 2; scene.add(clock);
cyl(0.85, 0.85, 0.16, std(0x2a1a10, 0.4), 0, 0, 0, clock, 32).rotation.x = Math.PI / 2;
{ const face = new THREE.Mesh(new THREE.CircleGeometry(0.74, 40), std(0xefe6cf, 0.6)); face.position.z = 0.09; clock.add(face);
  for (let i = 0; i < 12; i++) { const m = box(0.04, 0.12, 0.01, std(0x111111), Math.sin(i * Math.PI / 6) * 0.62, Math.cos(i * Math.PI / 6) * 0.62, 0.1, clock, false); m.rotation.z = -i * Math.PI / 6; } }
const handM = new THREE.Group(), handH = new THREE.Group(); handM.position.z = handH.position.z = 0.12; clock.add(handM, handH);
box(0.04, 0.6, 0.01, std(0x111111), 0, 0.28, 0, handM, false); box(0.06, 0.4, 0.01, std(0x111111), 0, 0.18, 0, handH, false);
// the ledger: 47 visits as tally marks
const ledger = new THREE.Group();
const page = (draw) => { const t = canvasTex(256, 330, draw, [1, 1]); return new THREE.MeshStandardMaterial({ map: t, roughness: 0.8, side: THREE.DoubleSide }); };
const pgL = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 1.15), page((c, w, h) => { c.fillStyle = '#efe4c8'; c.fillRect(0, 0, w, h); c.fillStyle = '#3a2a1a'; c.font = 'italic 22px DejaVu Serif'; c.fillText('Mrs. Okafor', 30, 44); c.fillText('— Daniel', 46, 74); c.fillStyle = 'rgba(80,60,30,.25)'; for (let y = 100; y < h; y += 22) c.fillRect(20, y, w - 40, 1); }));
const pgR = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 1.15), page((c, w, h) => {
  c.fillStyle = '#efe4c8'; c.fillRect(0, 0, w, h); c.strokeStyle = '#2a1a0e'; c.lineWidth = 4; c.lineCap = 'round';
  let n = 0; for (let row = 0; row < 5 && n < 47; row++) for (let gi = 0; gi < 2 && n < 47; gi++) {
    const bx = 30 + gi * 110, by = 40 + row * 58;
    for (let k = 0; k < 4 && n < 47; k++, n++) { c.beginPath(); c.moveTo(bx + k * 16, by); c.lineTo(bx + k * 16 + 2, by + 40); c.stroke(); }
    if (n < 47) { c.beginPath(); c.moveTo(bx - 8, by + 32); c.lineTo(bx + 62, by + 6); c.stroke(); n++; }
  }
  c.fillStyle = '#7a1a12'; c.font = 'bold 34px DejaVu Sans'; c.fillText('47', w - 80, h - 24);
}));
pgL.position.x = -0.46; pgR.position.x = 0.46; pgL.rotation.y = 0.18; pgR.rotation.y = -0.18; ledger.add(pgL, pgR);
rbox(1.95, 1.22, 0.05, 0.02, std(0x4a1a12, 0.6), 0, 0, -0.04, ledger);

// ================================================================ cast (vivid, distinct colours)
const son = makeChar('son', { face: 'son', top: 'teal', legs: 'black', shoe: '#e8e6e0', scarf: 'mustard', seed: 10 });
const momY = makeChar('mom', { face: 'mom', top: 'magenta', legs: 'magenta', shoe: '#1a1a1e', earrings: '#d4af37', watch: true, seed: 20 });
const momO = makeChar('momold', { face: 'momold', top: 'magenta', legs: 'magenta', shoe: '#1a1a1e', earrings: '#d4af37', watch: true, seed: 20 });
const owner = makeChar('owner', { face: 'owner', top: 'cream', legs: 'brown', vest: 'emerald', bowtie: 'crimson', shoe: '#2a1a10', seed: 30 });
hold(owner, 'L', ledger); const ledger2 = ledger.clone(); scene.add(ledger2); ledger.position.set(0.55, -0.15, 0.55); ledger.rotation.set(-1.2, 0, 0);

// ================================================================ blocking
const SON0 = V(3.2, 0, -2.8), AT_PHOTO = V(1.7, 0, -4.4), MOM_POS = V(-6.0, 0, 0.2), HUG = V(-4.75, 0, 0.2), OWN0 = V(5.6, 0, 5.3), OWN1 = V(-2.0, 0, 2.6);
function update(t) {
  for (const c of [son, momY, momO, owner]) stand(c);
  // ---- Daniel: the wall, the photo, the door, the hug, back into his picture
  const s = son;
  if (t < 4.6) {
    walkPath(s, t, 0, 1.3, [SON0, AT_PHOTO], { speed: 6 });
    if (t > 1.3) s.root.rotation.y = Math.PI;
    const touch = kf(t, [[0, 0], [1.3, 0], [1.8, 1], [3.4, 1], [3.9, 0]]);
    reach(s, 'R', touch, 0.55); s.armR.rotation.z = 0.15 * touch;
    if (t > 1.3) lookAt(s, MOM_PHOTO, 0.8);
  } else if (t < 6.0) { s.root.position.copy(AT_PHOTO); s.root.rotation.y = lerp(Math.PI, yawTo(AT_PHOTO, MOM_POS), smooth((t - 4.6) / 0.6)); lookAt(s, hp(momY), clamp((t - 4.8) / 0.4)); }
  else if (t < 18.8) {
    walkPath(s, t, 6.0, 7.4, [AT_PHOTO, HUG], { speed: 6.5 });
    if (t >= 7.4) { s.root.rotation.y = -Math.PI / 2; s.root.position.x = HUG.x + 1.1 * smooth(clamp((t - 11.0) / 0.6)); }
  } else if (t < INTO + 0.2) {
    const into = V(SON_FRAME.x, 0, WALL + 0.3);
    walkPath(s, t, 18.8, INTO, [HUG.clone().add(V(1.1, 0, 0)), V(-3.2, 0, -2.6), into], { speed: 5.5, amt: 0.8 });
  }
  s.root.visible = t < INTO + 0.1;
  const hug = kf(t, [[7.2, 0], [7.7, 1], [11.0, 1], [11.6, 0]]);
  if (hug > 0) { s.armL.rotation.x = s.armR.rotation.x = -1.3 * hug; s.armL.rotation.z = -0.5 * hug; s.armR.rotation.z = 0.5 * hug; s.elbowL.rotation.x = s.elbowR.rotation.x = -0.3 * hug; }
  if (t > 7.4 && t < 18.8) { s.neck.rotation.x = 0.12; s.neck.rotation.y = kf(t, [[7.4, 0.3], [11, 0.1], [14.8, -0.05], [15.1, 0.25]]); }
  if (t > 18.5 && t < INTO) lookAt(s, SON_FRAME, 0.5);
  setExpr(s, kf(t, [[0, 0.55], [5.0, 0.2], [8, 0], [14.9, 0], [15.3, 0.45], [17.6, 0.3]]), 0);
  blink(s, t, 3); speakAll(s, t, CUE);

  // ---- mother (young until she pays), then the old woman
  const old = t >= AGE;
  for (const m of [momY, momO]) {
    m.root.visible = m === momO ? old : !old;
    m.root.position.copy(MOM_POS); m.root.rotation.y = Math.PI / 2;
    if (t < 6.8) { const step = clamp((t - 5.0) / 0.8); m.root.position.x = lerp(-7.6, MOM_POS.x, smooth(step)); if (step > 0 && step < 1) walk(m, (t - 5) * 6, 0.6); }
    // hug: left arm round him, right hand on his face (reading it with her fingertips)
    if (hug > 0) {
      m.armL.rotation.x = -1.35 * hug; m.armL.rotation.z = 0.55 * hug; m.elbowL.rotation.x = -0.4 * hug;
      m.armR.rotation.x = -1.2 * hug; m.armR.rotation.z = -0.4 * hug; m.elbowR.rotation.x = -0.3 * hug;
      // she checks her watch over his shoulder
      const watch = kf(t, [[9.4, 0], [9.8, 1], [10.6, 1], [11.0, 0]]);
      if (watch > 0) { m.armL.rotation.x = lerp(m.armL.rotation.x, -0.9, watch); m.elbowL.rotation.x = lerp(m.elbowL.rotation.x, -1.6, watch); m.armL.rotation.z = lerp(m.armL.rotation.z, -0.3, watch); m.neck.rotation.x = 0.45 * watch; m.neck.rotation.y = 0.4 * watch; }
      if (watch < 0.5) { m.neck.rotation.y = -0.35 * hug; m.neck.rotation.x = 0.08; }
    }
    const cheek = kf(t, [[10.9, 0], [11.7, 1], [17.6, 1], [18.2, 0]]);
    if (cheek > 0) { m.armR.rotation.x = lerp(m.armR.rotation.x, -1.75 + Math.sin(t * 2.6) * 0.06, cheek); m.elbowR.rotation.x = lerp(m.elbowR.rotation.x, -0.15, cheek); m.armR.rotation.z = lerp(m.armR.rotation.z, 0.12 + Math.sin(t * 1.9) * 0.04, cheek); m.neck.rotation.y = 0; m.neck.rotation.x = -0.05; }
    if (t >= 18.5) {
      const turn = smooth(clamp((t - 18.6) / 0.8));
      m.root.rotation.y = lerp(Math.PI / 2, yawTo(MOM_POS, V(-3.2, 0, WALL)), turn);
      if (t > 19) lookAt(m, t < 26.5 ? (t < INTO ? hp(son) : SON_FRAME) : (t < 39.6 ? hp(owner) : SON_FRAME), 0.8);
    }
    if (t > 26.5) { m.root.rotation.y = yawTo(MOM_POS, t < 39.6 ? OWN1 : V(-3.2, 0, WALL)); }
    setExpr(m, kf(t, [[0, 0], [11, 0.1], [15.5, 0.35], [16.5, 0.15], [18.6, 0.6], [24, 0.7], [30, 0.5], [37.6, 0.7]]), 0);
    blink(m, t, m === momO ? 8 : 5); speakAll(m, t, CUE);
  }
  // shimmer while she ages
  for (const m of [momY, momO]) m.face.tint.setScalar(1 + 1.4 * Math.max(0, 1 - Math.abs(t - AGE) / 0.35));
  if (old) { momO.torso.rotation.x = 0.08; momO.neck.rotation.x += 0.06; }

  // ---- shopkeeper: steps out from behind the counter with the ledger
  const o = owner;
  if (t < 25.4) { o.root.position.copy(OWN0); o.root.rotation.y = -Math.PI / 2; }
  else { walkPath(o, t, 25.4, 27.0, [OWN0, V(1.8, 0, 4.6), OWN1], { speed: 5.5, amt: 0.8 }); if (t >= 27) o.root.rotation.y = yawTo(OWN1, MOM_POS); }
  o.root.visible = t > 24;
  const read = kf(t, [[26.6, 0], [27.0, 1], [35.6, 1], [36.2, 0.2]]);
  o.armL.rotation.x = -1.15 * read; o.elbowL.rotation.x = -0.7 * read; o.armL.rotation.z = -0.25 * read;
  o.armR.rotation.x = -0.9 * read; o.elbowR.rotation.x = -0.6 * read; o.armR.rotation.z = 0.3 * read;
  ledger.visible = t > 25 && !(t >= 28.1 && t < 29.0);
  // the insert: the open ledger, flat, under his hands
  ledger2.visible = t >= 28.1 && t < 29.0;
  if (ledger2.visible) { o.handL.getWorldPosition(ledger2.position); ledger2.position.y -= 0.2; ledger2.rotation.set(-Math.PI / 2, 0, -o.root.rotation.y + Math.PI); }
  if (t > 27) lookAt(o, read > 0.8 && t > 28.6 && t < 33 ? ledger.getWorldPosition(new THREE.Vector3()) : hp(momO), 0.7);
  setExpr(o, 0.1, 0); blink(o, t, 11); speakAll(o, t, CUE);

  // ---- door, light, clock
  const open = kf(t, [[0, 0], [4.6, 0], [5.4, 1], [18.6, 1], [23, 1], [24, 0]]);
  door.pivot.rotation.y = 1.6 * open;
  doorLight.intensity = 26 * open; doorGlow.material.color.setScalar(0.25 + 0.75 * open);
  const tm = 10 * 60 + 55 + clamp((t - 6) / 12) * 300;   // five minutes on the clock across the visit
  handM.rotation.z = -((tm % 3600) / 3600) * Math.PI * 2;
  handH.rotation.z = -((tm % 43200) / 43200) * Math.PI * 2;
  shopDust.userData.update(t);
}

// white flash as he steps into the photo; shimmer as she ages
const ui = document.getElementById('ui'); ui.style.background = '#fff6e6';
function overlay(t) { const a = Math.max(0, 1 - Math.abs(t - INTO) / 0.35), b = 0.55 * Math.max(0, 1 - Math.abs(t - AGE) / 0.3); ui.style.opacity = Math.max(a, b); }

// ================================================================ trailer edit
const EDIT = [
  { d: 1.3, s: 22.2, c: () => cam(V(-3.2, 4.3, -2.4), V(-3.2, 4.3, -2.9), V(-3.2, 4.1, WALL), null, 42, 36, 0.01) },                                     // HOOK: his photo, just after he went in
  { d: 1.6, s: 0.4, whoosh: 0, c: () => cam(V(4.5, 4.6, 5.5), V(3.6, 4.5, 4.6), V(-0.5, 4.6, WALL), null, 54, 50, 0.02) },                                  // the wall of the dead (his photo is there)
  { d: 2.6, s: 2.0, c: () => cam(V(4.0, 5.6, -1.6), V(3.8, 5.5, -2.0), V(1.6, 5.0, WALL), null, 40, 38, 0.02) },                                            // L1 over his shoulder, hand on her photo
  { d: 1.2, s: 4.6, c: () => cam(V(-1.5, 3.8, 4.5), V(-2.0, 3.8, 4.0), V(-6.6, 3.4, 0.2), null, 46, 42, 0.03) },                                             // the door opens
  { d: 1.4, s: 5.7, c: () => faceCam(momY, 5.6, 4.8, { side: 0.5, fov: 40, tgtUp: -0.5 }) },
  { d: 1.2, s: 6.4, c: () => cam(V(-3.4, 4.4, 5.6), V(-3.6, 4.2, 5.0), V(-5.3, 3.6, 0.2), null, 44, 42, 0.03) },                                             // he goes to her
  { d: 2.9, s: 7.8, c: () => { const c = hp(momY).lerp(hp(son), 0.5).add(V(0, -1.0, 0)); return cam(c.clone().add(V(1.6, 0.9, 6.4)), c.clone().add(V(1.3, 0.7, 5.6)), c, null, 44, 40, 0.02); } },   // the embrace
  { d: 3.0, s: 11.5, c: () => { const h = hp(momY); return cam(h.clone().add(V(4.0, 0.45, 3.3)), h.clone().add(V(3.7, 0.4, 3.0)), h.clone().add(V(0, -0.3, 0)), null, 38, 36, 0.02); } },   // L2
  { d: 1.0, s: 14.8, c: () => { const h = hp(son); return cam(h.clone().add(V(-2.6, 0.45, 3.4)), h.clone().add(V(-2.45, 0.4, 3.2)), h.clone().add(V(0, -0.3, 0)), null, 38, 36, 0.02); } },   // L3
  { d: 1.5, s: 15.8, c: () => { const h = hp(momY); return cam(h.clone().add(V(3.8, 0.45, 3.1)), h.clone().add(V(3.5, 0.4, 2.9)), h.clone().add(V(0, -0.3, 0)), null, 36, 34, 0.02); } },   // L4
  { d: 1.0, s: 17.4, c: () => cam(V(3.0, 5.6, 0.2), V(3.3, 5.7, -0.2), V(6.72, 6.2, -2.5), null, 40, 36, 0.01) },                                          // the clock: time is up
  { d: 1.6, s: 18.6, c: () => cam(V(1.5, 4.0, 5.5), V(1.0, 4.0, 5.0), V(-3.6, 3.2, -2.5), null, 50, 48, 0.03) },                                             // he walks to the wall
  { d: 1.6, s: 20.6, c: () => cam(V(0.2, 3.8, -1.6), V(-0.1, 3.7, -2.0), V(-3.2, 3.4, WALL), null, 48, 46, 0.03) },                                         // into his photo
  { d: 1.4, s: INTO + 0.4, c: () => cam(V(-3.2, 4.4, -2.6), V(-3.2, 4.4, -3.4), V(-3.2, 4.3, WALL), null, 40, 34, 0.01) },                                  // the photo is his
  { d: 1.4, s: 23.8, whoosh: 0, c: () => faceCam(momY, 5.2, 4.6, { side: -0.5, fov: 40, tgtUp: -0.45 }) },                                                    // she ages
  { d: 1.3, s: 25.2, c: () => faceCam(momO, 4.4, 4.0, { side: -0.5, fov: 38, tgtUp: -0.4 }) },
  { d: 1.5, s: 27.0, c: () => (() => { const h = hp(owner); return cam(h.clone().add(V(-3.56, 0.4, -0.36)), h.clone().add(V(-3.2, 0.35, -0.3)), h.clone().add(V(0, -0.4, 0)), null, 40, 38, 0.02); })() },                                               // the shopkeeper, L5
  { d: 0.9, s: 28.1, c: () => { const p = ledger.getWorldPosition(new THREE.Vector3()); const p2 = ledger2.position; return cam(p2.clone().add(V(0.02, 2.4, 0.02)), p2.clone().add(V(0.02, 2.1, 0.02)), p2, null, 40, 36, 0.01); } },  // 47
  { d: 3.7, s: 29.0, c: () => faceCam(momO, 5.0, 4.3, { side: 0.5, fov: 40, tgtUp: -0.45 }) },                                                               // L6
  { d: 3.5, s: 33.0, c: () => faceCam(owner, 5.2, 4.5, { side: -0.5, fov: 40, tgtUp: -0.45 }) },                                                              // L7
  { d: 2.4, s: 37.0, c: () => faceCam(owner, 4.6, 4.2, { side: 0.6, fov: 38, tgtUp: -0.4 }) },                                                                // L8
  { d: 2.5, s: 39.7, c: () => faceCam(momO, 4.4, 3.8, { side: -0.4, fov: 38, tgtUp: -0.4 }) },                                                                // L9
  { d: 1.8, s: 42.3, c: () => cam(V(-2.4, 3.6, 2.6), V(-2.4, 3.6, 1.8), V(-2.4, 3.4, WALL), null, 40, 38, 0.01) },                                          // his photo, the empty frame
  { d: 1.8, s: 44.1, black: true, c: () => cam(V(-2.4, 3.6, 1.8), V(-2.4, 3.6, 1.7), V(-2.4, 3.4, WALL), null, 38) },
];
const SFX = [
  { type: 'ring', t: 0.2, d: 1.2, f: 2400, gain: -14 }, { type: 'steps', t: 0.0, d: 1.3, every: 0.45, gain: -6 }, { type: 'tick', t: 0.4, d: 22, every: 1, gain: -12 },
  { type: 'creak', t: 4.6, d: 0.9, gain: -4 }, { type: 'hum', t: 4.8, d: 13, f: 110, gain: -12 }, { type: 'steps', t: 6.0, d: 1.4, every: 0.45, gain: -6 },
  { type: 'ding', t: 17.6, f: 880, gain: -4 }, { type: 'ding', t: 17.95, f: 660, gain: -6 }, { type: 'steps', t: 18.8, d: 3.2, every: 0.5, gain: -6 },
  { type: 'whoosh', t: INTO - 0.2, gain: 2 }, { type: 'glitch', t: AGE - 0.1, d: 0.5, gain: -12 }, { type: 'creak', t: 23.0, d: 0.8, gain: -6 },
  { type: 'steps', t: 25.4, d: 1.6, every: 0.5, gain: -6 }, { type: 'tick', t: 26, d: 18, every: 1, gain: -12 },
];
const SPEAKER = { son: 'DANIEL', mom: 'MOTHER', momold: 'MOTHER', owner: 'SHOPKEEPER' };
run({ CUE, SPEAKER, EDIT, update, overlay, REVEAL, SFX, KEY: 40,
  HOOK: { text: 'Five minutes<br>with the <b>dead.</b>', until: 2.6 }, TAG: 'DARK FICTION · EP 4' });
