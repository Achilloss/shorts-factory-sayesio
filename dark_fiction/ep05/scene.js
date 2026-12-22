// DARK FICTION — Episode 5: THE STRANGER AT THE WEDDING
// A pale man in a suit sits alone by the cake, checking his watch. "Whose side are you on?" "The bride's.
// I'm her first husband." He is not divorced: he is dead, like the other pale men sitting alone at the
// other tables. The bride feeds the groom the cake. Three, two, one. A chair slides out for him.
// Rewind clues: the stranger's plate stays empty, waiters never serve the pale men, the groom figure on
// the cake is the fourth one: three old figures are sunk in the icing under it.
import {
  THREE, scene, camera, renderer, V, UP, P, cam, faceCam, kf, smooth, clamp, lerp, noise, rng, yawTo,
  makeRoom, TEX, PROPS, HELD, std, box, rbox, cyl, plane, canvasTex, makeChar, hold, stand, sit, walk,
  walkPath, blink, setExpr, speakAll, hp, fwd, lookAt, reach, dust, beam, run,
} from 'engine';

const CUE = { L1: 4.5, L2: 6.0, L3: 9.9, L4: 11.2, L5: 15.6, L6: 30.4, L7: 31.6, L8: 32.8 };
const COUGH = 33.3, CHAIR = 36.4, REVEAL = 30.4;
renderer.toneMappingExposure = 1.45;

// ================================================================ the hall
makeRoom({ w: 9, d: 7, h: 10, floor: TEX.wood(17, 48, [4, 4]), wall: TEX.wallpaper('#4a1622', 'rgba(220,170,90,.20)', 9), ceil: 0x140c0c, skirting: 0x1a0d0a });
scene.add(new THREE.HemisphereLight(0xb08a78, 0x1a0c0a, 0.6));
const key = new THREE.PointLight(0xffc890, 40, 26, 1.4); key.position.set(0, 8.5, 0); key.castShadow = true; key.shadow.mapSize.set(1024, 1024); scene.add(key);
const cakeSpot = new THREE.SpotLight(0xfff0d8, 170, 22, 0.42, 0.5, 1.3); cakeSpot.position.set(0, 9.5, -1.5); cakeSpot.target.position.set(0, 2.6, -5.2); scene.add(cakeSpot, cakeSpot.target);
const cool = new THREE.SpotLight(0xa8c0ff, 70, 20, 0.55, 0.7, 1.4); cool.position.set(-4.5, 9.5, -0.5); cool.target.position.set(-5.2, 2.5, -3.0); scene.add(cool, cool.target);
// string lights in swags across the ceiling
const bulbM = new THREE.MeshBasicMaterial({ color: 0xffd9a0, toneMapped: false }), bulbG = new THREE.SphereGeometry(0.07, 8, 6);
for (const z of [-5, -2, 1, 4]) for (let i = 0; i <= 36; i++) { const x = -9 + i * 0.5; const b = new THREE.Mesh(bulbG, bulbM); b.position.set(x, 9.3 - 1.1 * Math.sin(((x + 9) % 6) / 6 * Math.PI), z); scene.add(b); }
const hallDust = dust(V(0, 5, -1), V(17, 9, 12), { color: 0xffe2c0, n: 700 });
beam(V(0, 9.5, -1.5), V(0, 2.6, -5.2), { color: 0xfff0d0, opacity: 0.035, width: 4.5 });
// banner on the back wall
PROPS.frame(7.5, 1.2, 0, 8.2, -6.83, 0, (c, w, h) => { c.fillStyle = '#e8dcc0'; c.fillRect(0, 0, w, h); c.fillStyle = '#7a1424'; c.font = 'italic bold 64px DejaVu Serif'; c.textAlign = 'center'; c.fillText('Forever Yours', w / 2, h * 0.7); });

// ---------------------------------------------------------------- tables, chairs, cloths, plates
const cloth = std(0xf2ece0, 0.85), plateM = std(0xcfc6b4, 0.25, 0.2), foodM = [std(0xb0502a, 0.6), std(0x6a9a3a, 0.7), std(0xe0c070, 0.6)];
function tableC(x, z, w = 2.6, d = 2.2) { const g = PROPS.table(x, z, { w, d, h: 2.3, mat: std(0x2a1610, 0.5) }); rbox(w + 0.25, 0.9, d + 0.25, 0.04, cloth, 0, 1.95, 0, g); return g; }
function plate(x, z, food, y = 2.42) { cyl(0.42, 0.36, 0.06, plateM, x, y, z, scene, 24); if (food) { const f = new THREE.Mesh(new THREE.SphereGeometry(0.2, 10, 8), foodM[food % 3]); f.scale.y = 0.5; f.position.set(x, y + 0.1, z); scene.add(f); } }
function glassAt(x, z) { cyl(0.1, 0.08, 0.45, std(0xffffff, 0.05, 0.2, { transparent: true, opacity: 0.35 }), x, 2.62, z, scene, 12); }
const chairM = std(0xd8c49a, 0.45, 0.3);
const T1 = V(-4.5, 0, -3.0);           // the stranger's table, next to the cake
tableC(T1.x, T1.z);
const STR_SEAT = V(-5.85, 0, -3.0), EMPTY_SEAT = V(-3.15, 0, -3.0);
PROPS.chair(STR_SEAT.x, STR_SEAT.z, Math.PI / 2, { mat: chairM });
const emptyChair = PROPS.chair(EMPTY_SEAT.x, EMPTY_SEAT.z, -Math.PI / 2, { mat: chairM });
plate(-4.85, -3.0, 0); plate(-3.85, -3.0, 0); glassAt(-5.2, -3.6);
const G2T = V(4.6, 0, -2.6), G2_SEAT = V(5.95, 0, -2.6); tableC(G2T.x, G2T.z); PROPS.chair(G2_SEAT.x, G2_SEAT.z, -Math.PI / 2, { mat: chairM }); plate(5.25, -2.6, 0); glassAt(5.2, -2.0);
const G3T = V(5.0, 0, 3.6), G3_SEAT = V(6.35, 0, 3.6); tableC(G3T.x, G3T.z); PROPS.chair(G3_SEAT.x, G3_SEAT.z, -Math.PI / 2, { mat: chairM }); plate(5.65, 3.6, 0); glassAt(5.6, 4.2);
const GT = V(-0.6, 0, 2.8); tableC(GT.x, GT.z, 4.2, 2.2);
const GSEATS = [[-1.8, 4.15, Math.PI], [0.6, 4.15, Math.PI], [-3.0, 2.8, Math.PI / 2]];
for (const [x, z, r] of GSEATS) PROPS.chair(x, z, r, { mat: chairM });
plate(-1.8, 3.4, 1); plate(0.6, 3.4, 2); plate(-2.3, 2.8, 1); glassAt(-1.2, 3.3); glassAt(1.2, 3.3);
// flowers on tables
for (const [x, z] of [[-4.0, -3.75], [4.6, -2.6], [5.0, 3.6], [-0.6, 2.4]]) { const f = HELD.flowers(); f.position.set(x, 2.4, z); f.scale.setScalar(0.8); scene.add(f); }

// ---------------------------------------------------------------- the cake (and what is under the topper)
const CAKE = V(0, 0, -5.2);
const cakeT = tableC(CAKE.x, CAKE.z, 3.0, 1.8);
const icing = std(0xf6eee2, 0.6), rose = std(0xd65a7a, 0.6);
const cake = new THREE.Group(); cake.position.set(CAKE.x, 2.42, CAKE.z); scene.add(cake);
[[0.95, 0.75], [0.72, 0.65], [0.5, 0.6]].reduce((y, [r, h]) => { cyl(r, r, h, icing, 0, y + h / 2, 0, cake, 40); for (let i = 0; i < 14; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.06, 8, 6), rose); b.position.set(Math.cos(i / 14 * Math.PI * 2) * r, y + h - 0.02, Math.sin(i / 14 * Math.PI * 2) * r); cake.add(b); } return y + h; }, 0);
const TOP = 2.0;
function figure(c, x, y, z, s = 1, rx = 0) { const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.x = rx; cake.add(g); const m = std(c, 0.5); box(0.12 * s, 0.22 * s, 0.08 * s, m, 0, 0.2 * s, 0, g); box(0.12 * s, 0.16 * s, 0.08 * s, m, 0, 0.42 * s, 0, g); box(0.1 * s, 0.1 * s, 0.1 * s, std(0xe8c8a0, 0.6), 0, 0.56 * s, 0, g); return g; }
figure('#1f56c4', -0.1, TOP, 0.05, 0.75); figure('#f4f0ea', 0.12, TOP, 0.05, 0.75);          // groom (cobalt, like him) and bride
figure('#4e4e58', -0.32, TOP - 0.02, 0.2, 0.7, 1.35); figure('#4e4e58', 0.32, TOP - 0.02, 0.18, 0.7, 1.4); figure('#4e4e58', 0.0, TOP - 0.02, 0.36, 0.7, 1.45);  // three old grooms, sunk in the icing
const knife = HELD.knife(); knife.scale.setScalar(0.8);
const bite = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.18, 0.22), icing); bite.visible = false; scene.add(bite);

// ================================================================ cast (vivid, distinct colours)
const groom = makeChar('groom', { face: 'groom', top: 'cobalt', legs: 'navy', suit: 'cobalt', tie: 'crimson', shoe: '#111111', badge: true, seed: 50 });
const stranger = makeChar('stranger', { face: 'stranger', top: 'charcoal', legs: 'charcoal', suit: 'black', tie: 'black', shoe: '#0c0c0c', watch: true, seed: 51 });
const bride = makeChar('bride', { face: 'bride', top: 'white', legs: 'white', hat: { type: 'veil' }, necklace: '#d4af37', pendant: '#c8102e', shoe: '#f0ece4', earrings: '#d4af37', seed: 52 });
const ghost2 = makeChar('ghost2', { face: 'ghost2', top: 'grey', legs: 'charcoal', suit: 'charcoal', tie: 'black', watch: true, seed: 53 });
const ghost3 = makeChar('ghost3', { face: 'ghost3', top: 'navy', legs: 'charcoal', suit: 'navy', bowtie: 'black', watch: true, seed: 54 });
const g1 = makeChar('g1', { face: 'g1', top: 'violet', legs: 'violet', necklace: '#d4af37', earrings: '#d4af37', seed: 55 });
const g2 = makeChar('g2', { face: 'g2', top: 'mustard', legs: 'brown', suit: 'brown', bowtie: 'emerald', glasses: true, seed: 56 });
const g3 = makeChar('g3', { face: 'g3', top: 'emerald', legs: 'emerald', hat: { type: 'fedora', color: 'emerald' }, seed: 57 });
const waiter = makeChar('waiter', { face: 'waiter', top: 'white', legs: 'black', vest: 'black', bowtie: 'crimson', seed: 58 });
const tray = new THREE.Group(); cyl(0.6, 0.6, 0.05, std(0xc0c0c8, 0.2, 0.9), 0, 0, 0, tray, 28); for (const [x, z, f] of [[-0.25, 0, 0], [0.25, 0.1, 1], [0, -0.3, 2]]) { const pl = cyl(0.2, 0.18, 0.03, plateM, x, 0.04, z, tray, 16); const fd = new THREE.Mesh(new THREE.SphereGeometry(0.1, 8, 6), foodM[f]); fd.scale.y = 0.5; fd.position.set(x, 0.09, z); tray.add(fd); }
hold(waiter, 'R', tray); tray.position.set(0, -0.7, 0.4); tray.rotation.x = Math.PI / 2;
// the dead are a little pale and cold
const PALE = [stranger, ghost2, ghost3];

// ================================================================ blocking
const GROOM0 = V(2.6, 0, 0.6), GROOM_AT = V(-1.7, 0, -1.9), AT_CAKE_G = V(-1.55, 0, -3.85), AT_CAKE_B = V(1.55, 0, -3.85), BRIDE0 = V(1.6, 0, 1.0);
function checkWatch(c, k) {   // left forearm up across the chest, head down to it
  if (k <= 0) return;
  c.armL.rotation.x = lerp(c.armL.rotation.x, -1.0, k); c.elbowL.rotation.x = lerp(c.elbowL.rotation.x, -1.55, k); c.armL.rotation.z = lerp(c.armL.rotation.z, -0.55, k);
  c.neck.rotation.x = lerp(c.neck.rotation.x, 0.42, k); c.neck.rotation.y = lerp(c.neck.rotation.y, 0.3, k);
}
function seat(c, pos, ry) { c.root.position.copy(pos); c.root.rotation.y = ry; sit(c, 1.3); c.armL.rotation.x = c.armR.rotation.x = -0.9; c.elbowL.rotation.x = c.elbowR.rotation.x = -0.5; }
function update(t) {
  for (const c of [groom, stranger, bride, ghost2, ghost3, g1, g2, g3, waiter]) stand(c);

  // ---- the stranger: sits, watches his watch, watches the groom
  const s = stranger;
  seat(s, STR_SEAT, Math.PI / 2);
  checkWatch(s, kf(t, [[0, 0], [0.5, 1], [2.4, 1], [2.9, 0], [28.8, 0], [29.4, 1], [34.2, 1], [34.8, 0]]));
  if (t > 3 && t < 28.8) lookAt(s, hp(groom), 0.75);
  if (t > 34.8) lookAt(s, hp(groom), 0.6);
  setExpr(s, 0.05, 0); blink(s, t, 4); speakAll(s, t, CUE);

  // ---- the other dead men: alone, untouched plates, watches
  seat(ghost2, G2_SEAT, -Math.PI / 2); checkWatch(ghost2, kf(t, [[18.6, 0], [19.2, 1], [22, 1], [22.6, 0], [29.2, 0], [29.8, 1]]));
  seat(ghost3, G3_SEAT, -Math.PI / 2); checkWatch(ghost3, kf(t, [[21.6, 0], [22.2, 1], [24.6, 1], [25.2, 0], [29.6, 0], [30.2, 1]]));
  if (t > 25.5 && t < 29.2) lookAt(ghost2, hp(groom), 0.7);
  if (t > 25.5 && t < 29.6) lookAt(ghost3, hp(groom), 0.7);
  for (const [c, sd] of [[ghost2, 6], [ghost3, 7]]) { setExpr(c, 0.05, 0); blink(c, t, sd); }
  for (const c of PALE) c.face.tint.setRGB(0.82, 0.88, 0.98);

  // ---- living guests: eat, chat
  [g1, g2, g3].forEach((c, i) => { const [x, z, r] = GSEATS[i]; seat(c, V(x, 0, z), r); c.armR.rotation.x = -1.0 + 0.25 * Math.max(0, Math.sin(t * 1.7 + i * 2)); c.neck.rotation.y = 0.25 * Math.sin(t * 0.6 + i); setExpr(c, 0, 0); blink(c, t, 20 + i); });

  // ---- the waiter: walks right past ghost2's table and serves the living
  const w = waiter;
  walkPath(w, t, 19.6, 22.6, [V(8.0, 0, -4.4), V(6.6, 0, -1.2), V(3.4, 0, 1.0), V(0.6, 0, 1.4)], { speed: 5.5, amt: 0.8 });
  if (t < 19.6) { w.root.position.set(8.0, 0, -4.4); w.root.rotation.y = 0; }
  w.armR.rotation.x = -1.35; w.elbowR.rotation.x = -0.25;
  if (t > 22.6) { w.root.rotation.y = Math.PI; reach(w, 'R', kf(t, [[22.6, 0], [23.2, 0.4]])); }
  if (t > 20.2 && t < 21.4) lookAt(w, hp(g1), 0.6);
  w.root.visible = t < 25.5;
  setExpr(w, 0, 0); blink(w, t, 30);

  // ---- the groom: notices, walks over, listens; then the cake
  const g = groom;
  if (t < 3.4) { g.root.position.copy(GROOM0); g.root.rotation.y = yawTo(GROOM0, STR_SEAT) - 0.8 * (1 - smooth(clamp((t - 2.6) / 0.6))); }
  else if (t < 24.0) { walkPath(g, t, 3.4, 4.5, [GROOM0, GROOM_AT], { speed: 6.5 }); if (t >= 4.5) g.root.rotation.y = yawTo(GROOM_AT, STR_SEAT); }
  else { walkPath(g, t, 24.0, 26.0, [GROOM_AT, V(-2.2, 0, -2.6), AT_CAKE_G], { speed: 5.5, amt: 0.85 }); if (t >= 26.0) g.root.rotation.y = Math.PI / 2 - 0.35; }
  if (t > 2.8 && t < 24) lookAt(g, hp(s), 0.8);
  if (t > 26 && t < 33.3) lookAt(g, hp(bride), 0.7);
  // he coughs: bends, hand to his mouth, then folds
  if (t > COUGH) {
    const c = t - COUGH, sp = Math.max(0, Math.sin(c * 11)) * Math.max(0, 1 - c / 4);
    g.torso.rotation.x = 0.25 + 0.2 * sp + 0.25 * smooth(clamp((c - 1.6) / 1.2));
    reach(g, 'R', 0.85, 0.35); g.elbowR.rotation.x = -1.35; g.armR.rotation.z = 0.45;
    g.armL.rotation.x = -0.6; g.armL.rotation.z = -0.3;
    g.neck.rotation.x = 0.2 + 0.15 * sp;
    if (c > 2.4) { const k = smooth(clamp((c - 2.4) / 0.8)); g.hips.position.y = lerp(1.95, 1.5, k); g.kneeL.rotation.x = g.kneeR.rotation.x = 0.7 * k; g.thighL.rotation.x = g.thighR.rotation.x = -0.6 * k; }
  }
  setExpr(g, kf(t, [[0, 0], [7.0, 0.15], [9.0, 0.35], [12, 0.45], [17.5, 0.7], [24, 0.5], [27, 0.05], [33.2, 0.1], [33.6, 1]]), 0);
  blink(g, t, 2); speakAll(g, t, CUE);

  // ---- the bride: with the guests, then the cake, then she looks into the lens
  const b = bride;
  if (t < 23.4) { b.root.position.copy(BRIDE0); b.root.rotation.y = Math.PI * 0.85; lookAt(b, hp(g1), 0.6); }
  else { walkPath(b, t, 23.4, 25.0, [BRIDE0, V(1.6, 0, -2.4), AT_CAKE_B], { speed: 5.5, amt: 0.8 }); if (t >= 25.0) b.root.rotation.y = -Math.PI / 2 + 0.35; }
  // cut (25.2-27.2), lift a piece, feed him (28.0-29.6)
  const cut = kf(t, [[25.0, 0], [25.4, 1], [27.0, 1], [27.4, 0]]);
  if (cut > 0) { reach(b, 'R', cut, -0.35 + 0.12 * Math.sin(t * 7) * cut); b.armR.rotation.z = -0.25 * cut; b.neck.rotation.x = 0.35 * cut; }
  knife.visible = cut > 0.05;
  if (knife.visible && knife.parent !== b.handR) hold(b, 'R', knife);
  if (knife.visible) knife.position.set(0, -0.6, 0.15);
  const feed = kf(t, [[27.4, 0], [28.2, 1], [29.6, 1], [30.2, 0]]);
  if (feed > 0) { reach(b, 'R', feed, 0.28); b.armR.rotation.y = 0.25 * feed; }
  bite.visible = t > 27.4 && t < 29.4;
  if (bite.visible) { b.handR.getWorldPosition(bite.position); bite.position.add(V(0, -0.15, 0)); }
  if (t > 25 && t < 34.6 && cut < 0.5) lookAt(b, hp(g), 0.7);
  if (t >= 34.6) lookAt(b, camera.position, smooth(clamp((t - 34.6) / 0.5)), 1.5);
  setExpr(b, 0, 0); blink(b, t, 9); speakAll(b, t, CUE);

  // ---- an empty chair at the stranger's table slides out by itself
  const pull = smooth(clamp((t - CHAIR) / 0.9));
  emptyChair.position.x = EMPTY_SEAT.x + 0.9 * pull; emptyChair.rotation.y = -Math.PI / 2 + 0.25 * pull;
  // the hall dims to the pale men's cold light at the end
  const dim = smooth(clamp((t - 33.0) / 2.5));
  key.intensity = 40 * (1 - 0.55 * dim); cool.intensity = 70 + 90 * dim;
  hallDust.userData.update(t);
}

// ================================================================ trailer edit
const EDIT = [
  { d: 2.5, s: 0.2, c: () => { const h = hp(stranger); return cam(h.clone().add(V(4.4, 1.2, -1.2)), h.clone().add(V(3.6, 1.0, -1.0)), h.clone().add(V(0, -0.9, 0)), null, 46, 42, 0.01); } },            // HOOK: alone by the cake, the watch
  { d: 1.5, s: 2.7, whoosh: 0, c: () => cam(V(7.8, 7.6, 6.4), V(7.1, 7.3, 5.9), V(-2.0, 2.6, -2.0), null, 56, 52, 0.02) },                                                                         // the hall; the groom notices
  { d: 1.2, s: 3.4, c: () => { const h = hp(groom); return cam(h.clone().add(V(1.2, 0.8, 5.4)), h.clone().add(V(0.6, 0.7, 4.8)), h.clone().add(V(0, -1.0, 0)), null, 48, 46, 0.03); } },       // he goes over
  { d: 1.5, s: 4.5, c: () => { const h = hp(stranger); return cam(h.clone().add(V(-1.3, 0.9, 1.3)), h.clone().add(V(-1.2, 0.85, 1.2)), hp(groom).add(V(0, -0.5, 0)), null, 42, 40, 0.02); } },  // L1 over the stranger's shoulder
  { d: 3.4, s: 6.0, c: () => faceCam(stranger, 3.2, 2.8, { side: 1.3, fov: 52, tgtUp: -0.4 }) },                                                                                                 // L2
  { d: 1.3, s: 9.6, c: () => faceCam(groom, 3.2, 2.9, { side: -1.3, fov: 52, tgtUp: -0.4 }) },                                                                                                  // L3
  { d: 4.2, s: 11.1, c: () => faceCam(stranger, 3.3, 2.6, { side: -1.2, fov: 52, tgtUp: -0.4 }) },                                                                                               // L4
  { d: 2.6, s: 15.5, c: () => faceCam(stranger, 2.9, 2.6, { side: 1.1, fov: 50, tgtUp: -0.35 }) },                                                                                                 // L5
  { d: 1.0, s: 18.1, c: () => faceCam(groom, 3.0, 2.8, { side: 1.2, fov: 52, tgtUp: -0.4 }) },                                                                                                  // the groom
  { d: 1.8, s: 19.0, whoosh: 0, c: () => { const h = hp(ghost2); return cam(h.clone().add(V(-4.2, 0.6, 2.4)), h.clone().add(V(-3.7, 0.5, 2.0)), h.clone().add(V(0, -0.9, 0)), null, 42, 40, 0.02); } },   // another one
  { d: 1.6, s: 20.4, c: () => cam(V(0.5, 5.2, 4.6), V(0.9, 5.0, 4.2), V(5.4, 3.0, -1.6), null, 50, 48, 0.03) },                                                                                 // the waiter walks past him
  { d: 1.6, s: 22.2, c: () => { const h = hp(ghost3); return cam(h.clone().add(V(-4.6, 0.8, -1.2)), h.clone().add(V(-4.1, 0.7, -1.0)), h.clone().add(V(0, -0.9, 0)), null, 46, 44, 0.02); } },  // and another
  { d: 1.0, s: 23.8, c: () => cam(V(-3.3, 4.3, -2.7), V(-3.5, 4.1, -2.8), V(-4.9, 2.7, -3.0), null, 50, 46, 0.01) },                                                                            // his empty plate
  { d: 1.6, s: 25.0, c: () => cam(V(0.1, 6.6, 0.6), V(0.1, 6.4, 0.1), V(0.5, 3.0, -4.6), null, 46, 44, 0.02) },                                                                                   // she cuts the cake
  { d: 1.3, s: 26.6, c: () => cam(V(0.0, 5.7, -0.9), V(0.0, 5.6, -1.4), V(0, 4.3, -5.15), null, 26, 22, 0.01) },                                                                                   // the topper: the fourth groom
  { d: 2.2, s: 27.9, c: () => { const c = hp(bride).lerp(hp(groom), 0.5).add(V(0, -0.5, 0)); return cam(V(-0.6, 5.6, 0.4), V(-0.4, 5.4, -0.1), c, null, 46, 44, 0.02); } },   // she feeds him
  { d: 1.2, s: 30.2, c: () => faceCam(stranger, 3.0, 2.7, { side: 1.0, fov: 52, tgtUp: -0.6 }) },                                                                                                 // L6 three
  { d: 1.2, s: 31.4, c: () => faceCam(stranger, 3.0, 2.7, { side: -1.0, fov: 50, tgtUp: -0.6 }) },   // L7 two
  { d: 1.0, s: 32.6, c: () => faceCam(stranger, 2.8, 2.5, { side: 0.6, fov: 50, tgtUp: -0.3 }) },                                                                                                 // L8 one
  { d: 1.6, s: 33.4, c: () => faceCam(groom, 2.8, 2.4, { side: -1.4, up: -1.0, fov: 54, tgtUp: -0.8 }) },   // he coughs
  { d: 1.8, s: 35.0, c: () => { const h = hp(bride); return cam(h.clone().add(V(1.4, 0.1, 4.2)), h.clone().add(V(1.1, 0.05, 3.4)), h.clone().add(V(0, -0.3, 0)), null, 40, 36, 0.01); } },   // she looks at us
  { d: 1.8, s: 36.3, c: () => cam(V(-1.0, 4.2, 2.4), V(-1.3, 4.0, 1.8), V(-3.4, 1.9, -3.0), null, 46, 42, 0.02) },                                                                              // the chair slides out
  { d: 1.6, s: 38.2, black: true, c: () => cam(V(-1.5, 3.7, 1.2), V(-1.5, 3.7, 1.1), V(-3.6, 1.8, -3.0), null, 40) },
];
const SFX = [
  { type: 'crowd', t: 0.0, d: 18, gain: -22 }, { type: 'tick', t: 0.3, d: 2.4, every: 0.5, gain: -10 }, { type: 'steps', t: 3.4, d: 1.1, every: 0.42, gain: -8 },
  { type: 'crowd', t: 18.0, d: 15, gain: -22 }, { type: 'steps', t: 19.6, d: 3.0, every: 0.45, gain: -9 }, { type: 'tick', t: 19.0, d: 6, every: 1, gain: -14 },
  { type: 'steps', t: 24.0, d: 2.0, every: 0.45, gain: -9 }, { type: 'tick', t: 29.4, d: 4, every: 1.2, gain: -8 },
  { type: 'thud', t: COUGH, gain: -10 }, { type: 'thud', t: COUGH + 0.55, gain: -12 }, { type: 'thud', t: COUGH + 1.1, gain: -12 }, { type: 'drone', t: 33.0, d: 5, f: 40, gain: -10 },
  { type: 'creak', t: CHAIR, d: 0.9, gain: -3 },
];
const SPEAKER = { groom: 'GROOM', stranger: 'STRANGER' };
run({ CUE, SPEAKER, EDIT, update, REVEAL, SFX, KEY: 40,
  HOOK: { text: 'He keeps checking<br>his <b>watch.</b>', until: 2.6 }, TAG: 'DARK FICTION · EP 5' });
