// DARK FICTION — Episode 17: THE LUCKIEST MAN ALIVE
// Luke bends for a coin; a bullet passes where his head just was. "Ha! Lucky me." Montage: the jackpot, the flight he
// missed goes down, a crash he walks away from. He shouts at the sky: "Who loves me this much?!" That night, in his
// flat, a pale man with his face: "Me." "Who are you?" "At birth, only one of us could live. I gave you my luck."
// A baby photo: two babies, one incubator. "Why now?" "Because luck was a loan. And tonight, it's due."
// The twin fills with colour, Luke fades. A phone rings in the twin's hand — BABE ♥ — he answers in Luke's voice:
// "Hey, babe?" Luke stands at the mirror. It shows the room. Not him.
// Rewind clue: in every lucky moment, the same pale face is in the background.
import {
  THREE, scene, camera, renderer, V, UP, P, cam, faceCam, kf, smooth, clamp, lerp, noise, rng, yawTo,
  makeRoom, TEX, PROPS, HELD, std, box, rbox, cyl, plane, canvasTex, makeChar, hold, stand, sit, walk, lie,
  walkPath, blink, setExpr, speakAll, hp, fwd, lookAt, reach, dust, beam, run,
} from 'engine';

const CUE = { L1: 1.7, L2: 14.3, L3: 17.8, L4: 18.8, L5: 20.0, L6: 27.0, L7: 28.2, L8: 34.8 };
const BEND = 0.5, SHOT = 0.95, LOTTO = 4.1, JACK = 5.0, AIR = 6.7, TAKEOFF = 7.2, NEWS = 8.7, ROAD = 10.1, HIT = 10.7, OUT = 11.7,
  SHOUT = 13.6, HOME = 16.4, PHOTO = 25.0, SWAP0 = 30.0, SWAP1 = 33.4, RING = 33.4, MIRROR = 36.4, BLACK = 39.0, REVEAL = 17.8;
renderer.toneMappingExposure = 1.3;
const SX = 0, SH = 40, AX = 80, RX = 120, HX = 160, IX = 220;
const seg = t => t < LOTTO ? 'street' : t < AIR ? 'shop' : t < ROAD ? 'air' : t < SHOUT ? 'road' : t < HOME ? 'shout' : 'home';

// ================================================================ light: one sun for the day sets, local lights per set
const hemi = new THREE.HemisphereLight(0xfff4e4, 0x403830, 1.0); scene.add(hemi);
const sun = new THREE.DirectionalLight(0xfff0dc, 2.6); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -16, right: 16, top: 16, bottom: -16, near: 1, far: 60 }); scene.add(sun, sun.target);

// ================================================================ STREET: a brick wall, a coin, a bullet
const street = new THREE.Group(); street.position.x = SX; scene.add(street);
plane(60, 40, new THREE.MeshStandardMaterial({ map: TEX.concrete('#7a7672', 3, [8, 6]), roughness: 0.9 }), 0, 0, 0, 0, street).rotation.x = -Math.PI / 2;
box(40, 9, 1, new THREE.MeshStandardMaterial({ map: TEX.plaster('#8a4a36', 5, [6, 2]), roughness: 0.9 }), 0, 4.5, -4.5, street);
for (const x of [-13, 13]) box(5, 4, 0.2, std(0x1a2a3a, 0.1, 0.4), x, 3.6, -3.95, street);
const sign = plane(5, 1.2, new THREE.MeshStandardMaterial({ roughness: 0.6, map: canvasTex(512, 128, (c, w, h) => { c.fillStyle = '#1a3a2a'; c.fillRect(0, 0, w, h); c.fillStyle = '#f0e0a0'; c.font = 'bold 64px DejaVu Serif'; c.textAlign = 'center'; c.fillText('LUCKY STAR', w / 2, 88); }, [1, 1]) }), 3.5, 6.6, -3.95, 0, street);
plane(80, 30, new THREE.MeshBasicMaterial({ color: 0x9ac4e8, toneMapped: false }), 0, 15, -30, 0, street);
const coin = cyl(0.16, 0.16, 0.03, std(0xd8b040, 0.25, 1), 0.9, 0.02, 0.9, street, 20);
const bullet = cyl(0.025, 0.025, 1.6, new THREE.MeshBasicMaterial({ color: 0xfff0c0, toneMapped: false }), 0, 0, 0, scene, 6); bullet.rotation.z = Math.PI / 2;
const holeM = new THREE.Mesh(new THREE.CircleGeometry(0.12, 16), new THREE.MeshBasicMaterial({ color: 0x0a0806 })); holeM.position.set(SX + 7, 4.6, -3.98); scene.add(holeM);
const spark = dust(V(SX + 7, 4.6, -3.7), V(0.3, 0.3, 0.3), { color: 0xffc070, n: 40, opacity: 0.9, sz: 0.07, seed: 3 });
const B0 = V(SX - 16, 4.6, 0.6), B1 = V(SX + 7, 4.6, -3.95);

// ================================================================ SHOP: the jackpot on TV
const shop = new THREE.Group(); shop.position.x = SH; scene.add(shop);
makeRoom({ w: 8, d: 7, h: 8, floor: TEX.wood(2, 30, [5, 4]), wall: TEX.wallpaper('#2a6a5a', 'rgba(255,255,255,.12)', 4, [4, 2]), ceil: 0x2a2a2a, parent: shop });
box(6, 2.6, 1.6, std(0xc83a3a, 0.5), 2.4, 1.3, -4.2, shop);
const tv = PROPS.screen(4.4, 2.6, -1.8, 5.6, -6.8, 0, shop, 512);
tv.draw((c, w, h) => { c.fillStyle = '#0a1a4a'; c.fillRect(0, 0, w, h); c.fillStyle = '#ffd040'; c.font = 'bold 44px DejaVu Sans'; c.textAlign = 'center'; c.fillText('MEGA JACKPOT', w / 2, 60);
  [7, 13, 21, 34, 42].forEach((n, i) => { c.fillStyle = '#fff'; c.beginPath(); c.arc(64 + i * 96, 150, 38, 0, 7); c.fill(); c.fillStyle = '#c82020'; c.font = 'bold 40px DejaVu Sans'; c.fillText(n, 64 + i * 96, 164); });
  c.fillStyle = '#40ff80'; c.font = 'bold 50px DejaVu Sans'; c.fillText('$48,000,000', w / 2, 260); });
const shopL = new THREE.PointLight(0xffe0b0, 40, 20, 1.3); shopL.position.set(SH, 7, 0); scene.add(shopL);
const confetti = dust(V(SH - 0.6, 4.5, -2.6), V(3, 2.5, 2), { color: 0xffd040, n: 260, opacity: 0.9, sz: 0.08, seed: 8 });
const ticket = PROPS.photo(0.7, 0.4, (c, w, h) => { c.fillStyle = '#fff4c8'; c.fillRect(0, 0, w, h); c.fillStyle = '#c82020'; c.font = 'bold 22px DejaVu Sans'; c.fillText('7 13 21 34 42', 20, 60); c.font = '14px DejaVu Sans'; c.fillText('MEGA JACKPOT', 20, 100); });

// ================================================================ AIRPORT: the gate closes, the plane goes
const air = new THREE.Group(); air.position.x = AX; scene.add(air);
plane(50, 40, new THREE.MeshStandardMaterial({ map: TEX.concrete('#c8c8c4', 6, [10, 8]), roughness: 0.3 }), 0, 0, 0, 0, air).rotation.x = -Math.PI / 2;
for (let i = -3; i <= 3; i++) box(0.3, 9, 0.3, std(0x3a3e44, 0.4, 0.6), i * 4, 4.5, -5, air);
plane(28, 9, new THREE.MeshBasicMaterial({ color: 0x9ac4e8, toneMapped: false }), 0, 4.5, -14, 0, air);                         // sky behind the glass
plane(40, 10, std(0x4a5048, 0.9), 0, 0.02, -9, 0, air).rotation.x = -Math.PI / 2;                                              // apron
const planeG = new THREE.Group(); air.add(planeG);
{ const w = std(0xf4f4f4, 0.4, 0.3); const f = cyl(0.8, 0.8, 12, w, 0, 0, 0, planeG, 16); f.rotation.z = Math.PI / 2; box(3, 0.2, 12, w, 0, 0, 0, planeG); box(1.6, 2.4, 0.2, std(0xc82020, 0.5), -5.6, 1.4, 0, planeG); }
const board = PROPS.screen(4.0, 1.6, 2.6, 6.4, -4.7, 0, air, 512);
board.draw((c, w, h) => { c.fillStyle = '#111'; c.fillRect(0, 0, w, h); c.font = 'bold 40px DejaVu Sans Mono'; c.fillStyle = '#ffd040'; c.fillText('909 LONDON', 24, 80); c.fillStyle = '#ff3040'; c.fillText('GATE CLOSED', 24, 160); });
const news = PROPS.screen(3.6, 2.1, -3.2, 6.0, -4.7, 0, air, 512);
let newsOn = null;
const drawNews = on => { if (on === newsOn) return; newsOn = on; news.draw((c, w, h) => { c.fillStyle = on ? '#4a0a0a' : '#0a1a3a'; c.fillRect(0, 0, w, h); c.fillStyle = '#fff'; c.textAlign = 'center';
  if (on) { c.font = 'bold 40px DejaVu Sans'; c.fillText('BREAKING NEWS', w / 2, 70); c.font = 'bold 36px DejaVu Sans'; c.fillText('FLIGHT 909 CRASHED', w / 2, 160); c.fillStyle = '#ffd040'; c.fillText('NO SURVIVORS', w / 2, 230); }
  else { c.font = '34px DejaVu Sans'; c.fillText('WEATHER: CLEAR', w / 2, 150); } }); };
drawNews(false);
box(6, 0.12, 0.12, std(0xc82020, 0.5), 1.4, 2.2, -2.6, air); for (const x of [-1.6, 4.4]) cyl(0.08, 0.1, 2.2, std(0xb0b0b0, 0.2, 0.9), x, 1.1, -2.6, air, 8);
const suitcase = new THREE.Group(); rbox(1.2, 1.6, 0.6, 0.1, std(0x2a6ad8, 0.4), 0, -0.9, 0, suitcase); cyl(0.04, 0.04, 0.8, std(0x222222), 0, -0.1, 0, suitcase, 6);
const airL = new THREE.PointLight(0xe8f0ff, 30, 24, 1.2); airL.position.set(AX, 8, 2); scene.add(airL);

// ================================================================ ROAD: a car into a pole; he walks out
const road = new THREE.Group(); road.position.x = RX; scene.add(road);
plane(60, 40, new THREE.MeshStandardMaterial({ map: TEX.concrete('#3a3a3c', 11, [8, 6]), roughness: 0.85 }), 0, 0, 0, 0, road).rotation.x = -Math.PI / 2;
for (let i = -6; i <= 6; i++) plane(1.6, 0.2, std(0xe8e0c0, 0.6), i * 4, 0.02, 0, 0, road).rotation.x = -Math.PI / 2;
const roadSky = plane(80, 30, new THREE.MeshBasicMaterial({ color: 0x9ac4e8, toneMapped: false }), 0, 15, -30, 0, road);
const pole = cyl(0.2, 0.24, 9, std(0x6a6e72, 0.4, 0.7), 3.6, 4.5, -1.2, road, 12);
const car = new THREE.Group(); road.add(car);
{ const paint = std(0xe8c020, 0.3, 0.4); rbox(5, 1.2, 2.4, 0.3, paint, 0, 1.0, 0, car); rbox(2.8, 1.0, 2.2, 0.3, std(0x1a2430, 0.1, 0.5), -0.3, 2.0, 0, car);
  for (const [x, z] of [[-1.6, -1.2], [1.6, -1.2], [-1.6, 1.2], [1.6, 1.2]]) { const w = cyl(0.5, 0.5, 0.4, std(0x111111, 0.8), x, 0.5, z, car, 16); w.rotation.x = Math.PI / 2; } }
const smoke = dust(V(RX + 2.4, 2.4, -0.4), V(1.4, 1.8, 1.2), { color: 0xb8b8b8, n: 200, opacity: 0.5, sz: 0.35, seed: 13 });

// ================================================================ HOME: his flat at night, a mirror
const home = new THREE.Group(); home.position.x = HX; scene.add(home);
makeRoom({ w: 9, d: 8, h: 9, floor: TEX.wood(4, 30, [6, 4]), wall: TEX.wallpaper('#3a3048', 'rgba(255,255,255,.08)', 9, [4, 2]), ceil: 0x15141a, parent: home });
plane(3.4, 4.4, new THREE.MeshBasicMaterial({ color: 0x2a3a6a, toneMapped: false }), 8.83, 4.8, 0.6, -Math.PI / 2, home);       // window
const moon = new THREE.SpotLight(0x8aa4e8, 160, 30, 0.6, 0.6, 1.2); moon.position.set(HX + 8.5, 7, 0.6); moon.target.position.set(HX + 2, 0, 0); scene.add(moon, moon.target);
const lamp = PROPS.lamp(-5.6, 2.2, -5.6, { intensity: 14, dist: 16, parent: home }); box(1.6, 2.2, 1.4, std(0x3a2616, 0.5), -5.6, 1.1, -5.6, home);
PROPS.armchair(-3.6, 0.8, Math.PI / 2 - 0.3, '#7a2a2a', home); PROPS.sofa(0.6, -6.2, 0, '#2a3a5a', home);
const MIR = V(HX - 2.4, 4.0, -7.8);
const mirrorRT = new THREE.WebGLRenderTarget(512, 896);
const mirFrame = box(2.8, 5.0, 0.2, std(0xc8a040, 0.3, 0.8), MIR.x, MIR.y, -7.9);
const mirMat = new THREE.MeshBasicMaterial({ map: mirrorRT.texture, toneMapped: false, color: 0xd8e0e8 }); mirrorRT.texture.repeat.x = -1; mirrorRT.texture.offset.x = 1; mirrorRT.texture.wrapS = THREE.RepeatWrapping;
const mirror = plane(2.4, 4.6, mirMat, MIR.x, MIR.y, -7.78, 0);
const mirCam = new THREE.PerspectiveCamera(56, 2.4 / 4.6, 0.1, 80); mirCam.position.copy(MIR).setZ(-7.7); mirCam.lookAt(MIR.x, MIR.y - 0.6, 10);
const homeL = new THREE.PointLight(0x8a90c8, 10, 22, 1.2); homeL.position.set(HX, 8, 2); scene.add(homeL);

// ================================================================ the insert table: the baby photo, the phone screen
const INS = new THREE.Group(); INS.position.set(IX, 3, 0); scene.add(INS);
plane(6, 8, std(0x2a1a12, 0.8), 0, 0, -0.2, 0, INS);
const insL = new THREE.PointLight(0xffe8cc, 14, 8, 1.2); insL.position.set(0, 1, 2.5); INS.add(insL);
const babyPhoto = (c, w, h) => {
  c.fillStyle = '#e8dcc0'; c.fillRect(0, 0, w, h); c.fillStyle = '#c8bca0'; c.fillRect(12, 12, w - 24, h - 60);
  c.fillStyle = 'rgba(200,230,255,.55)'; c.strokeStyle = '#7a8a9a'; c.lineWidth = 6; c.fillRect(24, 50, 140, 100); c.strokeRect(24, 50, 140, 100);   // ONE incubator
  const baby = (x, y) => { c.fillStyle = '#9ac0e0'; c.beginPath(); c.ellipse(x + 26, y + 6, 30, 17, 0, 0, 7); c.fill(); c.fillStyle = '#e8a888'; c.beginPath(); c.arc(x, y, 18, 0, 7); c.fill(); c.fillStyle = '#3a2a2a'; c.fillRect(x - 8, y - 3, 4, 3); c.fillRect(x + 4, y - 3, 4, 3); };
  baby(70, 100); baby(170, 200);                                                                                            // one inside, one outside
  c.fillStyle = '#5a4a3a'; c.font = 'italic 20px DejaVu Serif'; c.fillText('Twins — 1996', 64, h - 22); };
const photoIns = PROPS.photo(3.4, 3.4 * 1.2, babyPhoto); INS.add(photoIns);
const phoneIns = HELD.phone(); phoneIns.scale.setScalar(5.2); INS.add(phoneIns);
const callScr = plane(0.44 * 5.2, 0.86 * 5.2, new THREE.MeshBasicMaterial({ toneMapped: false, map: canvasTex(256, 500, (c, w, h) => {
  c.fillStyle = '#0a0a12'; c.fillRect(0, 0, w, h); c.fillStyle = '#9aa0b0'; c.font = '20px DejaVu Sans'; c.textAlign = 'center'; c.fillText('incoming call', w / 2, 120);
  c.fillStyle = '#fff'; c.font = 'bold 54px DejaVu Sans'; c.fillText('BABE', w / 2, 200); c.fillStyle = '#ff3050'; c.beginPath(); c.moveTo(w / 2, 280); c.bezierCurveTo(w / 2 - 50, 230, w / 2 - 20, 205, w / 2, 235); c.bezierCurveTo(w / 2 + 20, 205, w / 2 + 50, 230, w / 2, 280); c.fill();
  c.fillStyle = '#30c050'; c.beginPath(); c.arc(w / 2, 420, 34, 0, 7); c.fill(); }, [1, 1]) }), 0, 0, 0.25, 0, INS);

// ================================================================ cast
const luke = makeChar('luke', { face: 'luke', top: 'white', legs: 'black', coat: 'crimson', hat: { type: 'fedora', color: 'mustard' }, watch: true, shoe: '#3a2010', seed: 170 });
const twin = makeChar('twin', { face: 'twin', top: 'charcoal', legs: 'charcoal', coat: 'black', shoe: '#1a1a1a', seed: 171 });
const twin2 = makeChar('twin2', { face: 'twin2', top: 'white', legs: 'black', coat: 'crimson', hat: { type: 'fedora', color: 'mustard' }, watch: true, shoe: '#3a2010', seed: 170 });
const b1 = makeChar('b1', { face: 'b1', top: 'cobalt', legs: 'khaki', hat: { type: 'cap', color: 'orange' }, seed: 172 });
const b2 = makeChar('b2', { face: 'b2', top: 'teal', legs: 'denim', coat: 'pink', earrings: '#d4af37', seed: 173 });
const b3 = makeChar('b3', { face: 'b3', top: 'emerald', legs: 'black', vest: 'mustard', glasses: 'square', glassesColor: '#1a1a1a', seed: 174 });
const b4 = makeChar('b4', { face: 'b4', top: 'violet', legs: 'navy', scarf: 'lime', glasses: true, seed: 175 });
const fades = {};
for (const [k, c] of [['luke', luke], ['twin', twin], ['twin2', twin2]]) { fades[k] = []; c.root.traverse(o => { if (o.isMesh) for (const m of [].concat(o.material)) if (!fades[k].includes(m)) { m.transparent = true; fades[k].push(m); } }); }
const fade = (k, a) => fades[k].forEach(m => { m.opacity = a; m.depthWrite = a > 0.5; });
hold(luke, 'R', ticket); ticket.position.set(0, -0.1, 0.3); ticket.rotation.set(-0.3, Math.PI, 0);
hold(luke, 'L', suitcase); suitcase.position.set(0, -0.1, 0);
const tPhoto = hold(twin, 'R', PROPS.photo(0.8, 0.96, babyPhoto)); tPhoto.position.set(0, -0.2, 0.3); tPhoto.rotation.set(-0.4, Math.PI, 0);
const tPhone = hold(twin2, 'R', HELD.phone()); tPhone.position.set(0, -0.1, 0.2); tPhone.rotation.set(-Math.PI / 2 + 0.3, Math.PI, Math.PI);

// ================================================================ blocking
function bend(c, k) { c.torso.rotation.x = 0.85 * k; c.hips.position.y -= 0.25 * k; c.kneeL.rotation.x = c.kneeR.rotation.x = 0.5 * k; c.thighL.rotation.x = c.thighR.rotation.x = -0.45 * k; c.armR.rotation.x = -1.0 * k; }
function place(c, x, z, yaw) { c.root.position.set(x, 0, z); c.root.rotation.y = yaw; }
const LK = V(HX + 1.2, 0, -1.4), TW = V(HX + 5.6, 0, -2.2);

function update(t) {
  const sg = seg(t), all = [luke, twin, twin2, b1, b2, b3, b4];
  for (const c of all) { stand(c); c.root.visible = true; c.root.rotation.x = 0; }
  twin2.root.visible = false; ticket.visible = sg === 'shop'; suitcase.visible = sg === 'air'; tPhoto.visible = t > PHOTO - 0.6 && t < 29; tPhone.visible = t > RING - 0.2;
  const day = sg !== 'home' && sg !== 'shout';
  sun.intensity = day ? 2.6 : 0; hemi.intensity = sg === 'home' ? 0.25 : sg === 'shout' ? 0.5 : 1.0; hemi.color.set(sg === 'shout' ? 0xff9060 : 0xfff4e4);
  fade('luke', 1); fade('twin', 1); fade('twin2', 1);
  // ---- STREET: walk, bend for the coin, the bullet
  if (sg === 'street') {
    sun.position.set(SX + 10, 18, 12); sun.target.position.set(SX, 0, 0);
    place(luke, SX - 0.4 + 0.9 * smooth(clamp(t / BEND)), 0.9, Math.PI / 2); walk(luke, t, 0.6 * (1 - clamp(t / BEND)));
    const bk = kf(t, [[BEND, 0], [BEND + 0.35, 1], [2.0, 1], [2.5, 0]]); bend(luke, bk);
    coin.visible = t < LOTTO; if (t > 1.3) hold(luke, 'R', coin), coin.position.set(0, -0.1, 0.1);
    lookAt(luke, t < 1.4 ? V(SX + 0.9, 0, 0.9) : V(SX + 7, 4.6, -3.9), 0.8);
    setExpr(luke, kf(t, [[1.0, 0], [1.2, 0.8], [1.9, 0.2]]), 0);
    place(b1, SX - 6, -2.4, Math.PI / 2); place(b2, SX + 6, -2.8, -Math.PI / 2); walk(b1, t, 0.5); walk(b2, t, 0.5);
    b1.root.position.x += t * 0.8; b2.root.position.x -= t * 0.7;
    place(twin, SX - 8, -3.4, 0.4); lookAt(twin, hp(luke), 0.8);
    b3.root.visible = b4.root.visible = false;
  }
  const bt = clamp((t - SHOT) / 0.18); bullet.visible = t > SHOT && t < SHOT + 0.18; bullet.position.copy(B0).lerp(B1, bt); bullet.lookAt(B1); bullet.rotateX(Math.PI / 2);
  holeM.visible = t > SHOT + 0.18 && t < LOTTO; spark.visible = t > SHOT + 0.17 && t < SHOT + 0.5; spark.material.opacity = 0.9 * (1 - clamp((t - SHOT - 0.17) / 0.33));
  // ---- SHOP: the numbers match
  if (sg === 'shop') {
    place(luke, SH - 0.6, -1.6, lerp(Math.PI - 0.25, Math.PI * 2 + 0.3, smooth(clamp((t - JACK - 0.3) / 0.5)))); lookAt(luke, t < JACK + 0.3 ? V(SH - 1.8, 5.6, -6.8) : V(SH - 0.6, 9, 4), 0.8);
    const up = smooth(clamp((t - JACK) / 0.4)); luke.armR.rotation.x = -1.0 - 1.7 * up; luke.armL.rotation.x = -2.7 * up; luke.armL.rotation.z = 0.3 * up;
    setExpr(luke, 0.6 * up, 0);
    place(b3, SH + 2.6, -5.6, 0); lookAt(b3, hp(luke), 0.8); setExpr(b3, 0.6 * up, 0);
    place(twin, SH + 6.2, -5.4, -0.8); lookAt(twin, hp(luke), 0.8);
    b1.root.visible = b2.root.visible = b4.root.visible = false;
    sun.position.set(SH + 10, 18, 12); sun.target.position.set(SH, 0, 0);
  }
  confetti.visible = sg === 'shop' && t > JACK; confetti.position.y = -1.2 * (t - JACK);
  // ---- AIRPORT: he runs, the gate is closed, the plane leaves; the news
  if (sg === 'air') {
    walkPath(luke, t, AIR, AIR + 0.9, [V(AX - 7, 0, 2), V(AX + 1.2, 0, -1.4)], { speed: 9 });
    if (t > AIR + 0.9) { place(luke, AX + 1.2, -1.4, Math.PI); lookAt(luke, t < NEWS ? V(AX + 2.6, 6.4, -4.7) : V(AX - 3.2, 6.0, -4.7), 0.9); }
    if (t > NEWS + 0.3) { lookAt(luke, V(AX - 3.2, 6.0, -4.7), 0.9); setExpr(luke, 1, 0); } else setExpr(luke, 0.2, 0.5);
    place(b4, AX + 3.4, -3.2, 0); lookAt(b4, hp(luke), 0.7);
    place(twin, AX - 8, -3.6, 0.6); sit(twin, 1.3); lookAt(twin, hp(luke), 0.8);
    b1.root.visible = b2.root.visible = b3.root.visible = false;
    sun.position.set(AX + 10, 18, 12); sun.target.position.set(AX, 0, 0);
  }
  const pk = clamp((t - TAKEOFF) / 3.0); planeG.position.set(-14 + 30 * pk, 0.8 + 5 * pk * pk, -20); planeG.rotation.z = 0.12 * clamp(pk * 3);
  drawNews(t > NEWS);
  // ---- ROAD: the crash; he steps out without a scratch
  const ck = clamp((t - (HIT - 0.9)) / 0.9);
  car.position.set(-12 + 14.4 * ck, 0, -0.6); car.rotation.y = t > HIT ? 0.5 * smooth(clamp((t - HIT) / 0.4)) : 0; car.rotation.z = t > HIT ? -0.12 * Math.sin(clamp((t - HIT) / 0.5) * Math.PI) : 0;
  pole.rotation.z = t > HIT ? 0.18 * smooth(clamp((t - HIT) / 0.3)) : 0;
  smoke.visible = t > HIT && t < SHOUT; smoke.position.y = 0.4 * (t - HIT);
  if (sg === 'road') {
    if (t < OUT) luke.root.visible = false;
    else { walkPath(luke, t, OUT, OUT + 1.0, [V(RX + 2.0, 0, 1.4), V(RX + 0.4, 0, 3.2)], { speed: 4 }); if (t > OUT + 1.0) place(luke, RX + 0.4, 3.2, yawTo(V(RX + 0.4, 0, 3.2), V(RX - 3, 0, 11))); reach(luke, 'R', 0.4 * Math.max(0, Math.sin(t * 6)), -0.4); lookAt(luke, V(RX + 2.4, 1.8, -0.6), 0.6); }
    setExpr(luke, 0.3, 0);
    for (const [c, p] of [[b1, V(RX - 5, 0, 4)], [b2, V(RX + 6, 0, 4.6)]]) { place(c, p.x, p.z, yawTo(p, V(RX + 2, 0, -0.6))); lookAt(c, V(RX + 2, 1.8, -0.6), 0.8); setExpr(c, 1, 0); }
    place(twin, RX - 7.5, -4.6, 0.6); lookAt(twin, luke.root.visible ? hp(luke) : V(RX + 2, 2, 0), 0.8);
    b3.root.visible = b4.root.visible = false;
    sun.position.set(RX + 10, 18, 12); sun.target.position.set(RX, 0, 0);
  }
  // ---- SHOUT: dusk on the road, arms to the sky
  roadSky.material.color.set(sg === 'shout' ? 0xd86a3a : 0x9ac4e8);
  if (sg === 'shout') {
    place(luke, RX + 0.4, 3.2, 0.2); luke.armL.rotation.x = luke.armR.rotation.x = -2.8; luke.armL.rotation.z = 0.4; luke.armR.rotation.z = -0.4;
    lookAt(luke, hp(luke).add(V(0, 10, 3)), 1.0, 1.4); luke.neck.rotation.x = -0.7; setExpr(luke, 0.3, 0.7);
    place(twin, RX - 6, -4.6, 0.6); lookAt(twin, hp(luke), 0.8);
    b1.root.visible = b2.root.visible = b3.root.visible = b4.root.visible = false;
  }
  // ---- HOME
  moon.intensity = sg === 'home' ? 160 : 0; lamp.userData.light.intensity = sg === 'home' ? 14 : 0; homeL.intensity = sg === 'home' ? 10 : 0;
  if (sg === 'home') {
    b1.root.visible = b2.root.visible = b3.root.visible = b4.root.visible = false;
    // Luke comes in; at the end he stands at the mirror
    if (t < MIRROR - 1.4) { walkPath(luke, t, HOME, HOME + 1.2, [V(HX - 6, 0, 2.6), LK], { speed: 5 }); if (t > HOME + 1.2) { place(luke, LK.x, LK.z, yawTo(LK, TW)); } lookAt(luke, hp(twin), 0.85); }
    else { walkPath(luke, t, MIRROR - 1.4, MIRROR - 0.2, [LK, V(MIR.x, 0, -4.8)], { speed: 4 }); if (t > MIRROR - 0.2) place(luke, MIR.x, -4.8, Math.PI); lookAt(luke, MIR.clone().setY(4.6), 0.8); }
    setExpr(luke, kf(t, [[HOME, 0.2], [CUE.L3, 0.9], [CUE.L5 + 2, 0.6], [SWAP0, 1]]), 0);
    // the twin by the window, then crossing to him with the photo
    const TW2 = V(HX + 4.6, 0, -1.6);
    if (t < PHOTO - 1) { place(twin, TW.x, TW.z, yawTo(TW, LK)); }
    else { walkPath(twin, t, PHOTO - 1, PHOTO, [TW, TW2], { speed: 4 }); if (t > PHOTO) place(twin, TW2.x, TW2.z, yawTo(TW2, LK)); }
    if (t > PHOTO - 0.6 && t < 29) reach(twin, 'R', 0.8, 0.0);
    lookAt(twin, hp(luke), 0.85); setExpr(twin, 0.15, 0);
    if (t > PHOTO + 0.4 && t < 29) lookAt(luke, hp(twin).add(V(0, -1.6, 0)), 0.7);
    // the swap: the twin fills with colour, Luke fades
    const sw = smooth(clamp((t - SWAP0) / (SWAP1 - SWAP0)));
    if (t > SWAP0) { twin2.root.visible = true; twin2.root.position.copy(twin.root.position); twin2.root.rotation.y = twin.root.rotation.y; fade('twin', 1 - sw); fade('twin2', sw); fade('luke', 1 - 0.45 * sw); }
    if (t > RING - 0.2) { const p = V(HX + 4.6, 0, -2.6); place(twin2, p.x, p.z, -0.6); twin.root.visible = false; reach(twin2, 'R', 0.9, 0.9); lookAt(twin2, t < CUE.L8 + 1.4 ? hp(twin2).add(V(-0.6, -1, 1.2)) : hp(luke), 0.7); }
    else lookAt(twin2, hp(luke), 0.85);
    setExpr(twin2, 0, 0.2);
    if (t > SWAP0 - 0.4 && t < RING - 0.2) { const cp = V(HX + 2.9, 0, 7.4); luke.root.rotation.y = yawTo(luke.root.position, cp) + 0.2 * Math.sign(yawTo(LK, TW) - yawTo(luke.root.position, cp)); luke.neck.rotation.set(0, 0, 0); luke.torso.rotation.y = 0; twin2.root.rotation.y += 0.7; twin.root.rotation.y += 0.7; }
    // the mirror: Luke has no reflection after the swap
    const keep = [luke.root.visible, mirror.visible];
    luke.root.visible = t < SWAP0 && keep[0]; mirror.visible = false;
    renderer.setRenderTarget(mirrorRT); renderer.render(scene, mirCam); renderer.setRenderTarget(null);
    luke.root.visible = keep[0]; mirror.visible = keep[1];
  }
  // ---- the inserts
  photoIns.visible = t > PHOTO && t < PHOTO + 2; phoneIns.visible = callScr.visible = t > RING && t < RING + 1.4;
  for (const [c, s] of [[luke, 1], [twin, 2], [twin2, 3], [b1, 4], [b2, 5], [b3, 6], [b4, 7]]) blink(c, t, s);
  for (const c of [luke, twin]) speakAll(c, t, CUE);
  { const n = twin2.name; twin2.name = 'twinL'; speakAll(twin2, t, CUE); twin2.name = n; }
}

// ================================================================ trailer edit
const EDIT = [
  { d: 1.6, s: 0.1, c: () => cam(V(SX + 3.4, 3.6, 9.4), V(SX + 3.0, 3.4, 8.4), V(SX + 0.6, 2.6, 0.4), null, 50, 46, 0.004) },               // HOOK: a coin
  { d: 0.9, s: 0.85, c: () => cam(V(SX - 2.4, 4.2, 8.0), V(SX - 2.3, 4.2, 7.8), V(SX + 2.6, 3.6, -1.2), null, 54, 54, 0.04) },             // the bullet, where his head was
  { d: 0.7, s: 1.15, c: () => cam(V(SX + 7.4, 4.7, -2.2), V(SX + 7.3, 4.7, -2.6), V(SX + 7, 4.6, -3.98), null, 40, 34, 0.02) },             // the hole in the wall
  { d: 2.4, s: CUE.L1 - 0.1, c: () => faceCam(luke, 3.0, 2.6, { side: 0.4, fov: 50, tgtUp: -0.3 }) },                                     // "Ha! Lucky me."
  { d: 0.9, s: LOTTO + 0.4, whoosh: 0, c: () => cam(V(SH - 1.4, 5.4, -3.4), V(SH - 1.5, 5.5, -3.9), V(SH - 1.8, 5.6, -6.8), null, 50, 44, 0.004) },   // the numbers
  { d: 1.6, s: JACK - 0.1, c: () => cam(V(SH - 0.4, 4.4, 4.0), V(SH - 0.4, 4.2, 3.2), V(SH - 0.6, 3.8, -1.6), null, 54, 50, 0.01) },          // JACKPOT
  { d: 1.0, s: AIR + 0.2, whoosh: 0, c: () => cam(V(AX + 4.4, 3.6, 3.4), V(AX + 4.0, 3.6, 3.0), V(AX - 2.4, 3.0, 0.4), null, 56, 52, 0.02) },   // running for the gate
  { d: 1.4, s: TAKEOFF + 0.6, c: () => cam(V(AX - 1.4, 3.6, 4.2), V(AX - 1.2, 3.6, 3.6), V(AX + 2.0, 4.6, -8), null, 56, 52, 0.004) },        // GATE CLOSED, the plane goes
  { d: 1.0, s: NEWS + 0.2, c: () => cam(V(AX - 2.6, 5.8, -1.6), V(AX - 2.8, 5.9, -2.2), V(AX - 3.2, 6.0, -4.7), null, 46, 42, 0.004) },     // FLIGHT 909 CRASHED
  { d: 1.6, s: ROAD + 0.2, whoosh: 0, c: () => cam(V(RX - 2, 2.6, 7.4), V(RX - 1.6, 2.6, 7.0), V(RX + 2.0, 1.6, -0.6), null, 54, 52, 0.01) },   // the car...
  { d: 0.5, s: HIT - 0.05, c: () => cam(V(RX + 0.4, 2.2, 3.6), V(RX + 0.4, 2.2, 3.4), V(RX + 3.4, 1.6, -1.0), null, 54, 54, 0.12) },       // CRASH
  { d: 2.1, s: OUT + 0.2, c: () => cam(V(RX - 3.0, 4.2, 11.0), V(RX - 2.6, 4.0, 10.2), V(RX - 0.6, 2.6, 0.0), null, 56, 52, 0.006) },        // not a scratch (the pale face, back left)
  { d: 2.4, s: SHOUT + 0.4, whoosh: 0, c: () => { const h = hp(luke); return cam(h.clone().add(V(0.4, 5.0, 2.2)), h.clone().add(V(0.3, 3.8, 1.6)), h, null, 56, 50, 0.004); } },   // L2 to the sky
  { d: 1.6, s: HOME + 0.2, black: false, whoosh: 0, c: () => cam(V(HX - 4, 4.2, 6.6), V(HX - 3.4, 4.0, 6.0), V(HX + 2.4, 2.6, -1.6), null, 54, 50, 0.004) },   // home, dark
  { d: 1.0, s: CUE.L3 - 0.1, c: () => faceCam(twin, 3.6, 3.2, { side: 0.3, fov: 46, tgtUp: -0.3 }) },                                      // "Me."
  { d: 1.0, s: CUE.L4 - 0.1, c: () => faceCam(luke, 3.0, 2.7, { side: -0.4, fov: 48, tgtUp: -0.3 }) },                                    // "Who are you?"
  { d: 5.0, s: CUE.L5 - 0.1, c: () => faceCam(twin, 3.4, 2.4, { side: -0.3, fov: 46, tgtUp: -0.3 }) },                                    // L5
  { d: 1.8, s: PHOTO + 0.1, c: () => cam(V(IX, 3, 8.6), V(IX, 3, 7.8), V(IX, 3, 0), null, 52, 50, 0.004) },                                // two babies, ONE incubator
  { d: 1.2, s: CUE.L6 - 0.2, c: () => faceCam(luke, 2.2, 2.0, { side: 0.9, fov: 52, tgtUp: -0.3 }) },                                     // "Why now?"
  { d: 2.6, s: CUE.L7 - 0.1, c: () => faceCam(twin, 2.2, 1.9, { side: -0.9, fov: 52, tgtUp: -0.3 }) },                                     // L7...
  { d: 2.4, s: SWAP0 + 0.6, c: () => cam(V(HX + 2.9, 4.6, 7.4), V(HX + 2.9, 4.5, 6.6), V(HX + 2.9, 3.4, -1.5), null, 58, 54, 0.004) },     // ...colour flows across
  { d: 1.2, s: RING + 0.1, c: () => cam(V(IX, 3, 7.0), V(IX, 3, 6.0), V(IX, 3, 0), null, 40, 36, 0.01) },                                  // BABE ♥
  { d: 1.6, s: CUE.L8 - 0.2, c: () => faceCam(twin2, 3.0, 2.6, { side: 0.4, fov: 46, tgtUp: -0.3 }) },                                    // "Hey, babe?" — in Luke's voice
  { d: 2.6, s: MIRROR - 0.3, c: () => cam(V(MIR.x + 2.8, 5.2, -0.4), V(MIR.x + 2.4, 5.0, -1.2), V(MIR.x, 3.8, -7.8), null, 50, 44, 0.004) },   // the mirror: the room. not him.
  { d: 1.6, s: BLACK, black: true, c: () => cam(V(MIR.x, 4, 0), V(MIR.x, 4, 0), MIR, null, 50) },
];
const SFX = [
  { type: 'shatter', t: SHOT + 0.18, gain: -4 }, { type: 'whoosh', t: SHOT, gain: 0 }, { type: 'crowd', t: JACK, d: 1.4, gain: -6 }, { type: 'ding', t: JACK - 0.1, gain: -4 },
  { type: 'steps', t: AIR, d: 0.9, every: 0.22, gain: -8 }, { type: 'engine', t: TAKEOFF, d: 3, gain: -8 }, { type: 'beep', t: NEWS, gain: -6 },
  { type: 'engine', t: ROAD, d: 0.7, gain: -4 }, { type: 'thud', t: HIT, gain: 6 }, { type: 'shatter', t: HIT + 0.05, gain: 0 }, { type: 'wind', t: SHOUT, d: 2.6, gain: -10 },
  { type: 'drone', t: HOME, d: 22, f: 38, gain: -12 }, { type: 'ring', t: RING, d: 1.6, gain: -6 }, { type: 'hum', t: SWAP0, d: 3.4, f: 90, gain: -14 },
];
const SPEAKER = { luke: 'LUKE', twin: 'TWIN', twinL: 'TWIN' };
run({ CUE, SPEAKER, EDIT, update, REVEAL, SFX, KEY: 33,
  HOOK: { text: 'The luckiest man alive<br>is about to find out <b>why.</b>', until: 2.4 }, TAG: 'DARK FICTION · EP 17' });
