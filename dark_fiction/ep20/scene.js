// DARK FICTION — Episode 20: YOU'VE SEEN THIS VIDEO BEFORE
// A video opens on a phone. The girl in it is the girl watching it: "Don't look behind you!" Jade looks. Nobody.
// "You always look! Now someone will knock." A knock. "Your mom will call. Don't answer. That's not your mom."
// The phone buzzes: MOM. She throws it down. The door creaks open on its own; a hand from the dark pulls her in.
// The phone lies on the floor, screen up. The girl in the video lowers her head: "Didn't work again." Then she looks
// up — straight at you: "Oh well. Your turn... Don't look behind you!" — and the video joins its own first frame.
// Rewind clue: the phone in the first shot isn't in Jade's room. It's in the hands of whoever is watching.
import {
  THREE, scene, camera, renderer, V, UP, P, cam, faceCam, kf, smooth, clamp, lerp, noise, rng, yawTo,
  makeRoom, TEX, PROPS, HELD, std, box, rbox, cyl, plane, canvasTex, makeChar, hold, stand, sit, walk, lie,
  walkPath, blink, setExpr, speakAll, hp, fwd, lookAt, reach, dust, beam, run,
} from 'engine';

const CUE = { L1: 0.3, L0: 2.5, L2: 5.4, L3: 10.4, L4: 23.4, L5: 25.6 };
const LOOK = 3.8, BACK = 5.0, KNOCK = 8.9, BUZZ = 15.6, DROP = 17.4, DOOR = 18.6, HAND = 20.2, PULL = 20.8, SHUT = 22.2, FLOOR = 22.6, LOOKUP = 25.0, END = 30.6, REVEAL = 15.6;
const VX = 60, IX = 140;
renderer.toneMappingExposure = 1.35;

// ================================================================ the video set: Jade, filming herself (rendered into the phone)
const vset = new THREE.Group(); vset.position.x = VX; scene.add(vset);
makeRoom({ w: 6, d: 6, h: 8, floor: TEX.wood(6, 30, [4, 4]), wall: TEX.wallpaper('#3a3a5a', 'rgba(200,200,255,.1)', 14, [3, 2]), ceil: 0x15151a, parent: vset });
const vLamp = new THREE.PointLight(0xc8d8ff, 18, 12, 1.3); vLamp.position.set(VX, 4.8, 2.2); scene.add(vLamp);
PROPS.frame(1.8, 2.4, 2.2, 5.2, -5.8, 0, (c, w, h) => { c.fillStyle = '#1a1a1a'; c.fillRect(0, 0, w, h); c.fillStyle = '#e83a5a'; c.font = 'bold 40px DejaVu Sans'; c.textAlign = 'center'; c.fillText('LOOP', w / 2, h / 2); }, vset);
const vCam = new THREE.PerspectiveCamera(52, 9 / 16, 0.1, 60);
const rt = new THREE.WebGLRenderTarget(540, 960);

// ================================================================ Jade's room: dark, a door behind her
const room = new THREE.Group(); scene.add(room);
makeRoom({ w: 8, d: 8, h: 8, floor: TEX.wood(6, 30, [5, 5]), wall: TEX.wallpaper('#3a3a5a', 'rgba(200,200,255,.1)', 14, [4, 2]), ceil: 0x15151a, openings: [{ wall: 'back', a: 0.2, b: 2.8, y0: 0, y1: 6.4 }], parent: room });
const amb = new THREE.HemisphereLight(0x5a6aa8, 0x101018, 0.35); scene.add(amb);
const moon = new THREE.SpotLight(0x8aa4e8, 120, 24, 0.7, 0.6, 1.2); moon.position.set(6, 7.5, 4); moon.target.position.set(0, 0, -2); scene.add(moon, moon.target);
PROPS.bed(-5.0, -3.6, 0, '#5a3a6a', room);
const door = PROPS.door(1.5, -8.0, 0, { color: '#4a3a30', parent: room });
box(4, 7, 0.3, std(0x000000, 1), 1.5, 3.5, -10.2);                                                                              // the dark behind the door
PROPS.frame(1.8, 2.4, 5.2, 5.2, -7.8, 0, (c, w, h) => { c.fillStyle = '#1a1a1a'; c.fillRect(0, 0, w, h); c.fillStyle = '#e83a5a'; c.font = 'bold 40px DejaVu Sans'; c.textAlign = 'center'; c.fillText('LOOP', w / 2, h / 2); }, room);
const glow = new THREE.PointLight(0xbcd0ff, 10, 6, 1.6); scene.add(glow);
// the phone: a screen that shows the render target, or the incoming call
const callTex = canvasTex(270, 480, (c, w, h) => { c.fillStyle = '#0a0a12'; c.fillRect(0, 0, w, h); c.fillStyle = '#9aa0b0'; c.font = '18px DejaVu Sans'; c.textAlign = 'center'; c.fillText('incoming call', w / 2, 120);
  c.fillStyle = '#fff'; c.font = 'bold 58px DejaVu Sans'; c.fillText('MOM', w / 2, 200); c.fillStyle = '#30c050'; c.beginPath(); c.arc(w * 0.72, 400, 34, 0, 7); c.fill(); c.fillStyle = '#e03030'; c.beginPath(); c.arc(w * 0.28, 400, 34, 0, 7); c.fill(); }, [1, 1]);
const screenMat = new THREE.MeshBasicMaterial({ map: rt.texture, toneMapped: false });
function mkPhone(s) { const g = new THREE.Group(); rbox(0.5 * s, 0.95 * s, 0.08 * s, 0.06 * s, std(0x111111, 0.3, 0.5), 0, 0, 0, g); plane(0.46 * s, 0.9 * s, screenMat, 0, 0, 0.045 * s, 0, g); return g; }
const floorPhone = mkPhone(1); floorPhone.rotation.x = -Math.PI / 2; floorPhone.position.set(0.8, 0.06, 1.6); scene.add(floorPhone);
const INS = new THREE.Group(); INS.position.set(IX, 3, 0); scene.add(INS);
plane(12, 14, std(0x0a0a0e, 0.8), 0, 0, -0.3, 0, INS);
const bigPhone = mkPhone(6.4); INS.add(bigPhone);
// the hand from the dark: a long, pale arm
const arm = new THREE.Group(); scene.add(arm);
{ const sk = std(0x9aa0a8, 0.7); box(0.4, 0.4, 3.0, sk, 0, 0, -1.5, arm); box(0.5, 0.3, 0.6, sk, 0, 0, 0.2, arm); for (let i = 0; i < 4; i++) box(0.08, 0.08, 0.5, sk, -0.18 + i * 0.12, -0.05, 0.6, arm); }

// ================================================================ cast
const jade = makeChar('jade', { face: 'jade', top: 'magenta', legs: 'charcoal', hat: { type: 'hood', color: 'lime' }, earrings: '#e8e8e8', shoe: '#e8e6e0', seed: 200 });
const vjade = makeChar('vjade', { face: 'vjade', top: 'magenta', legs: 'charcoal', hat: { type: 'hood', color: 'lime' }, earrings: '#e8e8e8', shoe: '#e8e6e0', seed: 200 });
const handPhone = hold(jade, 'R', mkPhone(1)); handPhone.position.set(0, -0.1, 0.22); handPhone.rotation.set(-Math.PI / 2 + 0.3, Math.PI, Math.PI);
const J0 = V(0, 0, -1.4), DOORP = V(1.5, 0, -8.8);

// ================================================================ blocking
function update(t) {
  stand(jade); stand(vjade); jade.root.visible = vjade.root.visible = true; jade.root.rotation.x = 0;
  // ---- the girl in the video: talks to the lens; at the end lowers her head, then looks up at you
  vjade.root.position.set(VX, 0, -0.6); vjade.root.rotation.y = 0; sit(vjade, 1.4); setExpr(vjade, t < CUE.L4 ? 0.6 : 0.3, 0);
  const vh = hp(vjade); vCam.position.set(VX + 0.15, vh.y - 0.1, 2.4); vCam.lookAt(VX, vh.y - 0.35, -0.6);
  if (t > CUE.L4 - 0.6 && t < LOOKUP) vjade.neck.rotation.x = 0.45 * smooth(clamp((t - CUE.L4 + 0.6) / 0.6)); else vjade.neck.rotation.x = 0;
  if (t > LOOKUP) vjade.neck.rotation.x = 0.45 * (1 - smooth(clamp((t - LOOKUP) / 0.6)));
  reach(vjade, 'R', 0.7, 0.6);   // her arm up to the phone she films with
  blink(vjade, t, 9);
  { const n = vjade.name; vjade.name = 'vjadeN'; const j = speakAll(vjade, t, CUE); vjade.name = n; if (j < 0.01) speakAll(vjade, t, CUE); }
  screenMat.map = t > BUZZ && t < DROP + 0.4 ? callTex : rt.texture;
  const vis = [jade.root.visible, arm.visible]; jade.root.visible = false; arm.visible = false;
  renderer.setRenderTarget(rt); renderer.render(scene, vCam); renderer.setRenderTarget(null);
  jade.root.visible = vis[0]; arm.visible = vis[1];
  // ---- Jade: in her chair, phone in hand; she looks behind her; the knock; the call; the door; the hand
  handPhone.visible = t < DROP; floorPhone.visible = t > DROP + 0.3;
  jade.root.position.copy(J0); jade.root.rotation.y = 0; sit(jade, 1.4);
  reach(jade, 'R', 0.6, 0.5); reach(jade, 'L', 0.5, 0.5);
  const look = kf(t, [[LOOK, 0], [LOOK + 0.5, 1], [BACK, 1], [BACK + 0.4, 0], [KNOCK + 0.2, 0], [KNOCK + 0.6, 0.8], [KNOCK + 1.6, 0.8], [KNOCK + 2.0, 0]]);
  jade.torso.rotation.y = 1.2 * look; lookAt(jade, look > 0.3 ? V(1.5, 4.4, -8) : handPhone.getWorldPosition(new THREE.Vector3()), 0.9, 1.6);
  if (t > DROP - 0.3) { const k = smooth(clamp((t - DROP + 0.3) / 0.3)); jade.armR.rotation.x = -1.2 + 1.6 * k; }
  if (t > DROP + 0.4) { stand(jade); jade.root.position.copy(J0).add(V(0, 0, 0.4)); jade.root.rotation.y = Math.PI * 0.85; lookAt(jade, V(1.5, 4, -8), 0.9); }
  if (t > PULL) { const k = smooth(clamp((t - PULL) / 0.8)); jade.root.position.copy(J0).lerp(DOORP, k); jade.root.rotation.y = Math.PI; jade.root.rotation.x = -0.25 * k; jade.armL.rotation.x = jade.armR.rotation.x = -2.0; }
  jade.root.visible = t < PULL + 0.9;
  setExpr(jade, kf(t, [[0, 0.3], [CUE.L0, 0.6], [KNOCK, 1], [60, 1]]), 0); blink(jade, t, 3);
  speakAll(jade, t, CUE);
  glow.position.copy(handPhone.getWorldPosition(new THREE.Vector3())).add(V(0, 0.4, 0.4)); glow.intensity = t < DROP ? 10 : 0;
  handPhone.position.y = -0.1 + (t > BUZZ && t < DROP ? 0.02 * Math.sin(t * 90) : 0);
  // ---- the door opens on its own; the arm
  door.pivot.rotation.y = t < DOOR ? 0 : t < SHUT ? 1.5 * smooth(clamp((t - DOOR) / 1.4)) : 1.5 * (1 - smooth(clamp((t - SHUT) / 0.3)));
  const ak = smooth(clamp((t - HAND) / 0.6)), pk = smooth(clamp((t - PULL) / 0.8));
  arm.visible = t > HAND && t < SHUT; arm.position.copy(DOORP).add(V(0, 4.0, -1.0 + 6.0 * ak - 6.6 * pk));
  amb.intensity = t < DOOR ? 0.35 : 0.5;
}

// ================================================================ trailer edit (the last frame is the first frame)
const PHONE_SHOT = (s0, s1) => cam(V(IX, 3, s0), V(IX, 3, s1), V(IX, 3, 0), null, 40, 40, 0.002);
const EDIT = [
  { d: 2.0, s: 0.0, c: () => PHONE_SHOT(8.4, 8.0) },                                                                                            // HOOK: a video of... her
  { d: 1.6, s: CUE.L0 - 0.1, c: () => faceCam(jade, 3.0, 2.6, { side: 0.4, fov: 50, tgtUp: -0.4 }) },                                        // "That's... me?"
  { d: 1.6, s: LOOK, c: () => cam(V(-3.6, 4.8, 1.6), V(-3.4, 4.8, 1.2), V(1.0, 3.4, -7.6), null, 56, 52, 0.004) },                            // she looks behind: nobody
  { d: 3.4, s: CUE.L2 - 0.1, c: () => PHONE_SHOT(9.6, 8.8) },                                                                                   // L2
  { d: 1.6, s: KNOCK - 0.1, c: () => cam(V(-3.8, 4.2, 1.0), V(-3.6, 4.2, 0.6), V(1.5, 3.4, -8.0), null, 50, 44, 0.004) },                     // the knock
  { d: 2.6, s: CUE.L3 - 0.1, c: () => PHONE_SHOT(9.2, 8.6) },                                                                                   // L3
  { d: 2.4, s: CUE.L3 + 2.6, c: () => faceCam(jade, 2.6, 2.2, { side: -0.4, fov: 50, tgtUp: -0.4 }) },                                       // ...not your mom
  { d: 1.6, s: BUZZ, c: () => PHONE_SHOT(9.0, 8.2) },                                                                                           // MOM
  { d: 1.2, s: DROP - 0.2, whoosh: 0, c: () => cam(V(1.6, 4.2, 4.4), V(1.6, 4.0, 4.0), V(0.4, 1.6, 0.0), null, 54, 52, 0.02) },             // she throws it down
  { d: 2.0, s: DOOR + 0.1, c: () => cam(V(-3.6, 4.6, 1.6), V(-3.4, 4.5, 1.0), V(1.5, 3.4, -8.4), null, 50, 44, 0.004) },                        // the door opens by itself
  { d: 1.8, s: HAND + 0.2, c: () => cam(V(-4.2, 4.6, 1.4), V(-4.0, 4.5, 1.0), V(1.0, 3.4, -5.0), null, 56, 52, 0.01) },                       // the hand; pulled in
  { d: 0.8, s: SHUT - 0.1, c: () => cam(V(-0.4, 3.6, 3.0), V(-0.4, 3.6, 2.8), V(1.5, 3.2, -8.0), null, 50, 50, 0.04) },                        // slam
  { d: 2.6, s: FLOOR, c: () => cam(V(0.9, 4.8, 1.9), V(0.85, 3.2, 1.75), V(0.8, 0.0, 1.6), null, 44, 40, 0.002) },                           // the phone on the floor; "Didn't work again."
  { d: 5.4, s: LOOKUP - 0.2, c: () => PHONE_SHOT(10.4, 8.4) },                                                                                  // she looks at you. Your turn...
];
const SFX = [
  { type: 'drone', t: 0, d: END, f: 42, gain: -12 }, { type: 'whoosh', t: LOOK, gain: -6 },
  { type: 'knock', t: KNOCK, gain: 0 }, { type: 'knock', t: KNOCK + 0.35, gain: 0 }, { type: 'knock', t: KNOCK + 0.7, gain: 2 },
  { type: 'buzz', t: BUZZ, d: 1.6, gain: -4 }, { type: 'thud', t: DROP + 0.3, gain: -2 }, { type: 'creak', t: DOOR, d: 1.4, gain: -2 },
  { type: 'whoosh', t: PULL, gain: 4 }, { type: 'thud', t: SHUT + 0.3, gain: 6 }, { type: 'static', t: FLOOR, d: 0.5, gain: -12 },
];
const SPEAKER = { jade: 'JADE', vjade: 'JADE (VIDEO)', vjadeN: 'JADE (VIDEO)' };
run({ CUE, SPEAKER, EDIT, update, REVEAL, SFX, KEY: 29,
  HOOK: { text: 'You have seen<br>this video <b>before.</b>', until: 1.8 }, TAG: 'DARK FICTION · EP 20' });
