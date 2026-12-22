// DARK FICTION — Episode 19: WOULD YOU DIE FOR ME?
// A contract: "Transfer your illness to a volunteer." The clinic: the volunteer dies, their family gets ten million
// dollars. Richard hesitates, then signs; he wakes up cured. At home his wife Claire is crying with joy: "I found the
// money for our son's treatment!" "How?" "I took on a billionaire's disease." His face freezes. Her nose bleeds.
// He wants to shout "We were rich!" — and says nothing: on the table, a bank letter: ACCOUNTS FROZEN. He never told her.
// His phone: "Transfer your wife's disease? Only compatible volunteer: YOUR SON (8)." His finger over ACCEPT.
// From the hallway: "Dad? Why is Mom crying?" Black. A click.
// Rewind clue: the volunteer's name on the contract is blacked out — but the signature is the handwriting on the fridge note.
import {
  THREE, scene, camera, renderer, V, UP, P, cam, faceCam, kf, smooth, clamp, lerp, noise, rng, yawTo,
  makeRoom, TEX, PROPS, HELD, std, box, rbox, cyl, plane, canvasTex, makeChar, hold, stand, sit, walk, lie,
  walkPath, blink, setExpr, speakAll, hp, fwd, lookAt, reach, dust, beam, run,
} from 'engine';

const CUE = { L1: 3.4, L0: 10.4, L2: 16.4, L3: 19.0, L4: 19.8, L6: 31.2 };
const CLINIC = 3.0, SIGN = 11.4, WARD = 12.8, SITUP = 13.8, HOME = 15.0, RUN = 15.4, FREEZE = 21.8, NOSE = 22.3, MUTE = 23.8,
  LETTER = 25.4, BUZZ = 27.6, MSG = 28.4, HALL = 31.2, BLACK = 35.0, REVEAL = 19.8;
const KX = 0, WX = 40, HX = 80, IX = 140;
renderer.toneMappingExposure = 1.3;
const seg = t => t < CLINIC ? 'ins' : t < WARD ? 'clinic' : t < HOME ? 'ward' : 'home';
const CURSIVE = 'italic 34px DejaVu Serif';

// ================================================================ CLINIC: a glass desk, a contract, a pen
const clinic = new THREE.Group(); clinic.position.x = KX; scene.add(clinic);
makeRoom({ w: 9, d: 8, h: 9, floor: TEX.concrete('#d8dcdc', 4, [6, 5]), wall: TEX.plaster('#e8ecec', 3, [3, 2]), ceil: 0xf0f0f0, parent: clinic });
const kl = new THREE.HemisphereLight(0xf4f8ff, 0x8a9090, 1.2); scene.add(kl);
const clinicL = new THREE.PointLight(0xf0f6ff, 30, 22, 1.2); clinicL.position.set(KX, 8, 2); scene.add(clinicL);
rbox(5, 0.16, 2.6, 0.05, std(0xbfe4f0, 0.05, 0.2, { transparent: true, opacity: 0.6 }), 0, 2.4, -0.6, clinic); for (const x of [-2.2, 2.2]) box(0.12, 2.4, 2.2, std(0x9aa0a6, 0.3, 0.8), x, 1.2, -0.6, clinic);
PROPS.frame(3.2, 2.0, 0, 5.4, -7.8, 0, (c, w, h) => { c.fillStyle = '#0a3a5a'; c.fillRect(0, 0, w, h); c.fillStyle = '#fff'; c.font = 'bold 34px DejaVu Sans'; c.textAlign = 'center'; c.fillText('VANCE CLINIC', w / 2, h * 0.45); c.font = '18px DejaVu Sans'; c.fillText('a second chance at life', w / 2, h * 0.7); }, clinic);
const contract = (c, w, h) => {
  c.fillStyle = '#f6f4ee'; c.fillRect(0, 0, w, h); c.fillStyle = '#1a2a3a'; c.textAlign = 'center'; c.font = 'bold 20px DejaVu Sans'; c.fillText('VOLUNTARY ILLNESS', w / 2, 40); c.fillText('TRANSFER AGREEMENT', w / 2, 64);
  c.textAlign = 'left'; c.font = '15px DejaVu Sans'; c.fillStyle = '#333';
  c.fillText('Transfer your illness to a volunteer.', 20, 104); c.fillText('The volunteer\'s family receives', 20, 128); c.fillText('$10,000,000.', 20, 150);
  c.fillText('Volunteer:', 20, 190); c.fillStyle = '#000'; c.fillRect(110, 176, 120, 18);
  c.fillStyle = '#333'; c.fillText('Patient: R. Vance', 20, 226);
  c.fillStyle = '#c8c4b8'; for (let y = 246; y < h - 70; y += 14) c.fillRect(20, y, w - 40 - (y % 3) * 14, 3);
  c.strokeStyle = '#888'; c.beginPath(); c.moveTo(20, h - 40); c.lineTo(120, h - 40); c.moveTo(140, h - 40); c.lineTo(w - 20, h - 40); c.stroke();
  c.fillStyle = '#1a3a8a'; c.font = CURSIVE; c.fillText('Claire', 150, h - 46); c.font = '11px DejaVu Sans'; c.fillStyle = '#666'; c.fillText('patient', 20, h - 26); c.fillText('volunteer', 140, h - 26);
};
const paper = PROPS.photo(1.4, 1.9, contract); paper.rotation.x = -Math.PI / 2; paper.position.set(KX, 2.5, -0.3); scene.add(paper);
const pen = cyl(0.04, 0.04, 0.8, std(0x101010, 0.2, 0.6), 0, 0, 0, scene, 8);

// ================================================================ WARD: a bed, he wakes up cured
const ward = new THREE.Group(); ward.position.x = WX; scene.add(ward);
makeRoom({ w: 8, d: 7, h: 8, floor: TEX.concrete('#c8d0d0', 6, [5, 4]), wall: TEX.plaster('#d8e4e0', 8, [3, 2]), ceil: 0xf0f0f0, parent: ward });
const wardL = new THREE.PointLight(0xf4fff8, 26, 18, 1.2); wardL.position.set(WX, 7, 2); scene.add(wardL);
PROPS.bed(0, -2.0, 0, '#e8eef4', ward);
plane(2.4, 3.0, new THREE.MeshBasicMaterial({ color: 0xf8f4e8, toneMapped: false }), 7.83, 4.4, -1.0, -Math.PI / 2, ward);

// ================================================================ HOME: living room, a bank letter, the fridge note, a hallway
const home = new THREE.Group(); home.position.x = HX; scene.add(home);
makeRoom({ w: 9, d: 8, h: 9, floor: TEX.wood(8, 30, [6, 4]), wall: TEX.wallpaper('#c8b090', 'rgba(255,255,255,.2)', 12, [4, 2]), ceil: 0xe8e0d0, openings: [{ wall: 'back', a: 1.8, b: 4.4, y0: 0, y1: 6.6 }], parent: home });
const homeL = new THREE.PointLight(0xffe4c0, 32, 24, 1.2); homeL.position.set(HX, 8, 1); scene.add(homeL);
const hallL = new THREE.PointLight(0xffb060, 30, 10, 1.4); hallL.position.set(HX + 3.1, 5.6, -10.5); scene.add(hallL);
makeRoom({ w: 1.6, d: 2.4, h: 7, floor: TEX.wood(8, 30, [1, 1]), wall: TEX.plaster('#6a5a4a', 2, [1, 1]), ceil: 0x2a2018, openings: [{ wall: 'front', a: -1.3, b: 1.3, y0: 0, y1: 6.6 }], parent: (() => { const g = new THREE.Group(); g.position.set(3.1, 0, -10.4); home.add(g); return g; })() });
PROPS.table(-0.4, -2.2, { w: 3.6, d: 2.2, h: 2.4, mat: std(0x5a3a22, 0.45), parent: home });
PROPS.sofa(-4.6, -4.4, 0.3, '#3a5a4a', home);
rbox(2.4, 6.6, 2.2, 0.15, std(0xf0f0ee, 0.3, 0.2), 7.2, 3.3, -6.4, home);                                                         // the fridge
const noteDraw = (c, w, h) => { c.fillStyle = '#fff8a8'; c.fillRect(0, 0, w, h); c.fillStyle = '#1a3a8a'; c.font = CURSIVE; c.fillText('Leo —', 20, 60); c.fillText('dentist at 4!', 20, 110); c.fillText('Love, Claire', 20, 170); c.fillStyle = '#d82040'; c.font = '40px DejaVu Sans'; c.fillText('♥', 200, 220); };
const note = PROPS.photo(1.0, 1.0, noteDraw); note.position.set(HX + 6.8, 4.4, -5.28); scene.add(note);
const letterDraw = (c, w, h) => {
  c.fillStyle = '#f8f8f4'; c.fillRect(0, 0, w, h); c.fillStyle = '#0a2a5a'; c.font = 'bold 18px DejaVu Sans'; c.fillText('FIRST NATIONAL BANK', 18, 34);
  c.fillStyle = '#333'; c.font = '14px DejaVu Sans'; c.fillText('To: Richard Vance', 18, 70); c.fillText('Re: Vance Holdings', 18, 90);
  c.fillStyle = '#c8c4b8'; for (let y = 110; y < 170; y += 12) c.fillRect(18, y, w - 50, 3);
  c.save(); c.translate(w / 2, h * 0.68); c.rotate(-0.18); c.strokeStyle = '#c81818'; c.lineWidth = 6; c.strokeRect(-110, -40, 220, 80); c.fillStyle = '#c81818'; c.font = 'bold 26px DejaVu Sans'; c.textAlign = 'center'; c.fillText('ACCOUNTS', 0, -6); c.fillText('FROZEN', 0, 26); c.restore();
  c.fillStyle = '#666'; c.font = '12px DejaVu Sans'; c.fillText('Final notice. Unopened by recipient.', 18, h - 20); };
const letter = PROPS.photo(1.2, 1.6, letterDraw); letter.rotation.x = -Math.PI / 2; letter.rotation.z = 0.3; letter.position.set(HX - 0.6, 2.5, -2.0); scene.add(letter);

// ================================================================ the inserts
const INS = new THREE.Group(); INS.position.set(IX, 3, 0); scene.add(INS);
plane(8, 10, std(0x3a2a1a, 0.8), 0, 0, -0.2, 0, INS);
const insL = new THREE.PointLight(0xffeedd, 14, 9, 1.2); insL.position.set(0, 1, 3); INS.add(insL);
const insContract = PROPS.photo(3.6, 4.9, contract); INS.add(insContract);
const insLetter = PROPS.photo(3.6, 4.8, letterDraw); INS.add(insLetter);
const phoneBig = new THREE.Group(); INS.add(phoneBig);
rbox(2.8, 5.4, 0.3, 0.3, std(0x111111, 0.3, 0.5), 0, 0, -0.1, phoneBig);
plane(2.6, 5.1, new THREE.MeshBasicMaterial({ toneMapped: false, map: canvasTex(260, 510, (c, w, h) => {
  c.fillStyle = '#0c0e14'; c.fillRect(0, 0, w, h); c.fillStyle = '#9aa0b0'; c.font = '14px DejaVu Sans'; c.fillText('VANCE CLINIC · now', 20, 40);
  c.fillStyle = '#1e2430'; c.fillRect(14, 56, w - 28, 260); c.fillStyle = '#fff'; c.font = 'bold 19px DejaVu Sans';
  ['Transfer your wife\'s', 'disease?', '', 'Only compatible', 'volunteer:'].forEach((s, i) => c.fillText(s, 28, 96 + i * 28));
  c.fillStyle = '#ff4040'; c.font = 'bold 30px DejaVu Sans'; c.fillText('YOUR SON (8)', 28, 260);
  c.fillStyle = '#2ab04a'; c.fillRect(20, 360, w - 40, 56); c.fillStyle = '#fff'; c.font = 'bold 26px DejaVu Sans'; c.textAlign = 'center'; c.fillText('ACCEPT', w / 2, 398);
  c.fillStyle = '#3a3e48'; c.fillRect(20, 430, w - 40, 50); c.fillStyle = '#ccc'; c.fillText('DECLINE', w / 2, 464); }, [1, 1]) }), 0, 0, 0.06, 0, phoneBig);
const finger = new THREE.Group(); INS.add(finger); { const sk = std(0xd8a888, 0.6); rbox(0.7, 3.2, 0.7, 0.25, sk, 0, -1.6, 0, finger); rbox(1.6, 1.6, 0.9, 0.3, sk, 0.2, -3.8, -0.1, finger); }

// ================================================================ cast
const rich = makeChar('rich', { face: 'rich', top: 'white', legs: 'navy', suit: 'navy', tie: 'crimson', watch: true, shoe: '#1a1a1a', seed: 190 });
const wife = makeChar('wife', { face: 'wife', top: 'sky', legs: 'cream', hat: { type: 'headband', color: 'red' }, earrings: '#d4af37', necklace: '#f4f0e8', shoe: '#c83a3a', seed: 191 });
const doc = makeChar('doc', { face: 'doc', top: 'teal', legs: 'charcoal', coat: 'white', glasses: true, glassesColor: '#c8a040', badge: true, seed: 192 });
const son = makeChar('son', { face: 'son', top: 'mustard', legs: 'denim', hat: { type: 'cap', color: 'teal' }, child: true, shoe: '#e8e6e0', seed: 193 });
const tears = [-0.27, 0.27].map(x => plane(0.035, 0.32, new THREE.MeshBasicMaterial({ color: 0xdff0ff, transparent: true, opacity: 0.5, toneMapped: false }), x, -0.3, 0.7, 0, wife.head));
const blood = plane(0.07, 0.4, new THREE.MeshBasicMaterial({ color: 0x9a0808 }), 0.06, -0.3, 0.705, 0, wife.head);
const phone = hold(rich, 'R', HELD.phone()); phone.position.set(0, -0.1, 0.22); phone.rotation.set(-Math.PI / 2 + 0.3, Math.PI, Math.PI);

// ================================================================ blocking
function place(c, x, z, yaw) { c.root.position.set(x, 0, z); c.root.rotation.y = yaw; }
const RD = V(HX - 2.8, 0, 0.8), WF = V(HX - 0.2, 0, 0.4);

function update(t) {
  const sg = seg(t);
  for (const c of [rich, wife, doc, son]) { stand(c); c.root.visible = false; c.root.rotation.x = 0; }
  phone.visible = t > BUZZ - 0.2; pen.visible = sg === 'clinic';
  // ---- the inserts
  insContract.visible = t < CLINIC; insLetter.visible = t > LETTER && t < BUZZ; phoneBig.visible = finger.visible = t > MSG && t < HALL || t > HALL + 2.0;
  const fk = t < HALL ? smooth(clamp((t - MSG) / 1.6)) : 1;
  finger.position.set(0.4 - 0.3 * fk, -1.2 + 0.4 * fk - (t > HALL + 2.0 ? 0.0 : 0), 2.2 - (t > HALL + 2.0 ? 1.4 * smooth(clamp((t - HALL - 2.0) / 1.6)) : 0) + 0.04 * Math.sin(t * 9));
  // ---- CLINIC: the doctor explains; Richard hesitates, signs
  if (sg === 'clinic') {
    doc.root.visible = rich.root.visible = true;
    place(doc, KX, -3.0, 0); sit(doc, 1.3); lookAt(doc, hp(rich), 0.8); reach(doc, 'R', 0.4, -0.3);
    place(rich, KX, 2.0, Math.PI); sit(rich, 1.3); lookAt(rich, t < 9.0 ? hp(doc) : V(KX, 2.5, -0.3), 0.85);
    setExpr(rich, 0.8, 0); setExpr(doc, 0, 0.05);
    const hov = smooth(clamp((t - 9.2) / 0.8)), sign = clamp((t - SIGN) / 0.8);
    reach(rich, 'R', 0.75 * hov, -0.35);
    const pp = new THREE.Vector3(); rich.handR.getWorldPosition(pp); pen.position.copy(pp).add(V(0, -0.1, 0)); pen.rotation.set(0.5, 0, 0.3);
    if (t > SIGN) pen.position.x += 0.4 * Math.sin(sign * 14) * (1 - sign) + 0.6 * sign;
    if (t < 10.2) rich.root.position.x += 0.02 * Math.sin(t * 2);
  }
  // ---- WARD: eyes open; he sits up, cured
  if (sg === 'ward') {
    rich.root.visible = true;
    if (t < SITUP) { place(rich, WX, -4.4, 0); rich.root.position.set(WX, 1.95, -4.4); lie(rich, 1.95); rich.root.position.z = -4.4; setExpr(rich, 0.3, 0); }
    else { place(rich, WX + 1.6, -1.8, Math.PI / 2 - 0.2); sit(rich, 1.9); rich.root.rotation.y = 0.4; lookAt(rich, V(WX + 3, 4.6, 2), 0.6); reach(rich, 'L', 0.4, 0.4); reach(rich, 'R', 0.4, 0.4); setExpr(rich, 0, 0); }
  }
  // ---- HOME
  tears.forEach(m => m.visible = sg === 'home' && t > RUN && t < 33);
  blood.visible = sg === 'home' && t > NOSE; blood.scale.y = clamp((t - NOSE) / 1.2); blood.position.y = -0.22 - 0.2 * blood.scale.y;
  if (sg === 'home') {
    rich.root.visible = wife.root.visible = true;
    walkPath(rich, t, HOME, RUN + 0.6, [V(HX - 7.6, 0, 2.6), RD], { speed: 5 }); if (t > RUN + 0.6) place(rich, RD.x, RD.z, yawTo(RD, WF));
    walkPath(wife, t, RUN, RUN + 0.8, [V(HX + 2.4, 0, -4.2), WF], { speed: 7 }); if (t > RUN + 0.8) place(wife, WF.x, WF.z, yawTo(WF, RD));
    if (t < RUN) place(wife, HX + 2.4, -4.2, -0.8);
    const hug = kf(t, [[RUN + 0.8, 0], [RUN + 1.1, 1], [CUE.L3 - 0.3, 1], [CUE.L3, 0.4], [FREEZE, 0.3], [FREEZE + 0.3, 0]]);
    reach(wife, 'L', 0.8 * hug, 0.5); reach(wife, 'R', 0.8 * hug, 0.5);
    if (t > NOSE + 0.8 && t < LETTER) { reach(wife, 'R', 0.9, 1.2); wife.elbowR.rotation.x = -2.2; }      // her hand to her nose
    lookAt(wife, hp(rich), 0.85); lookAt(rich, t > MUTE + 1.4 && t < BUZZ ? V(HX - 0.6, 2.5, -2.0) : t > BUZZ ? phone.getWorldPosition(new THREE.Vector3()) : hp(wife), 0.85);
    if (t > BUZZ) reach(rich, 'R', 0.7, 0.4);
    setExpr(wife, t < FREEZE ? 0.5 : 0.8, 0); setExpr(rich, t < FREEZE ? 0.2 : 1, t > MUTE && t < MUTE + 1.2 ? 0.5 : 0);
    // he opens his mouth to shout — nothing comes out
    if (t > MUTE && t < MUTE + 1.2) { const f = rich.face, d = 0.6 * Math.sin((t - MUTE) / 1.2 * Math.PI) * f.fh * 0.04; f.jaw.position.y = f.jawY - d; f.mouth.scale.y = Math.max(0.0001, d * 1.25); f.mouth.position.y = f.mouthY - d / 2; f.mouth.visible = d > 0.002; }
    // the boy in the hallway
    son.root.visible = t > HALL - 0.2; place(son, HX + 3.1, -9.2, 0); lookAt(son, hp(rich), 0.7); setExpr(son, 0.6, 0);
  }
  for (const [c, s] of [[rich, 1], [wife, 2], [doc, 3], [son, 4]]) { blink(c, t, s); if (!(c === rich && t > MUTE && t < MUTE + 1.2)) speakAll(c, t, CUE); }
}

// ================================================================ trailer edit
const EDIT = [
  { d: 3.0, s: 0.0, c: () => cam(V(IX, 3.4, 7.6), V(IX, 3.0, 6.4), V(IX, 2.8, 0), null, 50, 46, 0.004) },                                     // HOOK: the contract
  { d: 2.4, s: CUE.L1 - 0.1, c: () => faceCam(doc, 2.6, 2.3, { side: 1.2, fov: 50, tgtUp: -0.3 }) },                                       // L1
  { d: 3.2, s: CUE.L1 + 2.4, c: () => faceCam(rich, 2.6, 2.2, { side: -1.2, fov: 50, tgtUp: -0.3 }) },                                     // ...he listens
  { d: 1.2, s: 9.2, c: () => cam(V(KX + 1.6, 4.8, 0.6), V(KX + 1.4, 4.6, 0.4), V(KX, 2.5, -0.3), null, 48, 44, 0.004) },                     // the pen hovers
  { d: 1.0, s: CUE.L0 - 0.1, c: () => faceCam(rich, 2.4, 2.2, { side: -1.0, fov: 50, tgtUp: -0.3 }) },                                     // "Where do I sign?"
  { d: 1.0, s: SIGN + 0.1, c: () => cam(V(KX + 0.8, 4.0, 0.4), V(KX + 0.7, 3.9, 0.3), V(KX, 2.5, -0.4), null, 44, 40, 0.004) },            // signs
  { d: 1.0, s: WARD + 0.2, whoosh: 0, c: () => { const h = hp(rich); return cam(h.clone().add(V(0.2, 2.6, 0.6)), h.clone().add(V(0.2, 2.2, 0.5)), h, null, 50, 46, 0.004); } },   // eyes open
  { d: 1.2, s: SITUP + 0.2, c: () => faceCam(rich, 3.4, 3.0, { side: 0.3, fov: 50, tgtUp: -0.4 }) },                                       // cured
  { d: 1.4, s: HOME + 0.1, whoosh: 0, c: () => cam(V(HX + 2.0, 4.6, 7.4), V(HX + 1.6, 4.4, 6.8), V(HX - 1.4, 2.8, -0.6), null, 56, 52, 0.006) },   // home (the note on the fridge)
  { d: 2.4, s: CUE.L2 - 0.1, c: () => faceCam(wife, 2.6, 2.3, { side: 1.4, fov: 50, tgtUp: -0.3 }) },                                       // L2
  { d: 0.8, s: CUE.L3 - 0.1, c: () => faceCam(rich, 2.2, 2.0, { side: -1.4, fov: 50, tgtUp: -0.3 }) },                                     // "How?"
  { d: 2.0, s: CUE.L4 - 0.1, c: () => faceCam(wife, 2.2, 1.9, { side: 1.4, fov: 50, tgtUp: -0.3 }) },                                       // L4
  { d: 1.2, s: FREEZE + 0.1, c: () => faceCam(rich, 2.0, 1.8, { side: -1.4, fov: 50, tgtUp: -0.3 }) },                                     // his face freezes
  { d: 1.6, s: NOSE + 0.4, c: () => faceCam(wife, 1.8, 1.6, { side: 1.3, fov: 50, tgtUp: -0.4 }) },                                         // her nose bleeds
  { d: 1.4, s: MUTE, c: () => faceCam(rich, 1.9, 1.7, { side: -1.3, fov: 50, tgtUp: -0.3 }) },                                             // he wants to shout
  { d: 2.2, s: LETTER - 0.2, c: () => cam(V(IX, 3.0, 8.2), V(IX, 3.0, 6.8), V(IX, 2.8, 0), null, 50, 46, 0.004) },                           // ACCOUNTS FROZEN
  { d: 0.8, s: BUZZ, c: () => faceCam(rich, 2.2, 2.0, { side: -1.5, fov: 54, tgtUp: -0.8 }) },                                             // the phone buzzes
  { d: 2.8, s: MSG + 0.1, c: () => cam(V(IX, 2.6, 9.0), V(IX, 2.6, 8.2), V(IX, 1.8, 0), null, 46, 42, 0.004) },                              // YOUR SON (8). ACCEPT.
  { d: 2.0, s: HALL, c: () => cam(V(HX + 2.4, 3.2, -2.6), V(HX + 2.6, 3.0, -3.6), V(HX + 3.1, 2.4, -9.2), null, 46, 40, 0.004) },            // "Dad? Why is Mom crying?"
  { d: 1.8, s: HALL + 2.1, c: () => cam(V(IX, 2.6, 8.4), V(IX, 2.6, 7.8), V(IX, 1.4, 0), null, 44, 40, 0.004) },                            // the finger comes down
  { d: 1.6, s: BLACK, black: true, c: () => cam(V(IX, 2.6, 8), V(IX, 2.6, 8), V(IX, 1.4, 0), null, 44) },
];
const SFX = [
  { type: 'click', t: SIGN + 0.6, gain: -6 }, { type: 'beep', t: WARD, d: 2, every: 0.8, gain: -14 }, { type: 'steps', t: HOME, d: 1.4, every: 0.4, gain: -12 },
  { type: 'drone', t: FREEZE, d: 13, f: 38, gain: -10 }, { type: 'buzz', t: BUZZ, d: 0.8, gain: -4 }, { type: 'ding', t: MSG, gain: -8 },
  { type: 'click', t: BLACK, gain: 6 },
];
const SPEAKER = { rich: 'RICHARD', wife: 'CLAIRE', doc: 'DOCTOR', son: 'LEO' };
run({ CUE, SPEAKER, EDIT, update, REVEAL, SFX, KEY: 30,
  HOOK: { text: 'A rich man can pay<br>someone to <b>die for him.</b>', until: 2.8 }, TAG: 'DARK FICTION · EP 19' });
