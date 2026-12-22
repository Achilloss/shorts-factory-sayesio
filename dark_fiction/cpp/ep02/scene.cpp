// EP 2 — CUSTODY. A clone lab: a boy in a glass booth, two bright copies walk out to his parents, the sick original waits in the back.
#include "meta.hpp"
#include "lines.hpp"
#include "../episode.hpp"

// ---------------------------------------------------------------- places (lab at origin, courtroom far away at x=+80)
const V3 BOOTH(0, 0, -4.2f), COMP(5.2f, 0, -4.6f), TECH0(4.6f, 0, -0.9f), CONSOLE(7.4f, 0, 0.6f);
const V3 MOM0(-3.4f, 0, 2.4f), DAD0(3.4f, 0, 2.8f);
const V3 CT(80, 0, 0);   // courtroom centre
const float FB0 = 4.4f, FB1 = 11.4f, GLOW = 11.6f, OUT = 13.0f, OPEN = 18.6f;
Look eliL, copyL, techL, momL, dadL, judgeL;

void setup() {
  // ELI: 8, yellow hoodie, brown hair, freckles
  eliL.face.skin = hex(0xf2c49a); eliL.face.freckles = true; eliL.hairStyle = H_SHORT; eliL.hair = hex(0x6a3a1a);
  eliL.top = hex(0xf2b81c); eliL.top2 = hex(0xffffff); eliL.pattern = 2; eliL.legs = hex(0x3a5aa0); eliL.shoes = hex(0xe8e8e8);
  copyL = eliL; copyL.face.blush = 0.9f; copyL.face.skin = hex(0xf8c8a0); copyL.top = hex(0xffc828);
  // TECHNICIAN: lab coat, teal shirt, bun, glasses
  techL.face.skin = hex(0x8a5a3a); techL.face.female = true; techL.face.glasses = true; techL.face.glassCol = hex(0x1a8a8a); techL.face.lipCol = hex(0x8a3a4a);
  techL.hairStyle = H_BUN; techL.hair = hex(0x161014); techL.top = hex(0xf2f4f6); techL.top2 = hex(0x1a9a9a); techL.pattern = 5;
  techL.legs = hex(0x2a3440); techL.shoes = hex(0xf0f0f0); techL.gloves = false;
  // MOM: crimson dress, long blonde hair
  momL.face.skin = hex(0xf4cdb0); momL.face.female = true; momL.face.lipCol = hex(0xc8203a); momL.hairStyle = H_LONG; momL.hair = hex(0xe8b848);
  momL.top = hex(0xc0203e); momL.top2 = hex(0x7a1028); momL.pattern = 7; momL.legs = hex(0x7a1028); momL.shoes = hex(0x1a1a1a);
  // DAD: navy suit, red tie, side part, stubble
  dadL.face.skin = hex(0xd09a6a); dadL.face.stubble = true; dadL.hairStyle = H_SIDE; dadL.hair = hex(0x2a1a12);
  dadL.top = hex(0x1c2a4c); dadL.top2 = hex(0xf0f0f0); dadL.pattern = 4; dadL.legs = hex(0x1c2a4c); dadL.shoes = hex(0x101010);
  // JUDGE: black robe, white hair, glasses
  judgeL.face.skin = hex(0xc8946a); judgeL.face.wrinkles = true; judgeL.face.glasses = true; judgeL.hairStyle = H_OLD; judgeL.hair = hex(0xf0f0f0);
  judgeL.top = hex(0x16161c); judgeL.top2 = hex(0xf0f0f0); judgeL.pattern = 5; judgeL.legs = hex(0x16161c);

  auto B = [](const char* n) { return BUILT[n]; };
  // ---- HOOK: the hand pressed on the glass, pull back to the boy in the booth
  shot(0, 1.8f, [=](float t) { float p = std::pow(prog(t, 0, 1.8f), 0.7f);
    return lookCam(lerpV(V3(1.0f, 2.9f, -1.0f), V3(1.6f, 3.4f, 3.2f), p), lerpV(V3(0.7f, 2.9f, -2.6f), V3(0.2f, 2.5f, -3.4f), p), mixf(34, 52, p)); });
  // L1 through the glass
  shot(1.8f, 4.4f, [=](float t) { Built e = B("eli"); float p = prog(t, 1.8f, 4.4f);
    return lookCam(e.headPos + V3(-0.4f, 0.2f, mixf(4.6f, 3.8f, p)), e.headPos - V3(0, 0.5f, 0), 44); });
  // ---- FLASHBACK courtroom: wide
  shot(FB0, 7.0f, [=](float t) { float p = prog(t, FB0, 7.0f);
    return lookCam(CT + lerpV(V3(-9.0f, 8.0f, 8.2f), V3(-7.8f, 7.4f, 7.4f), p), CT + V3(0.5f, 2.6f, -1.0f), 60); });
  // the cough, the blood on the handkerchief (L2 over it)
  shot(7.0f, 8.4f, [=](float t) { Built e = B("eli"); return faceCam(e, 4.4f, 1.2f, 0.4f, 44, 0.8f); });
  shot(8.4f, 9.6f, [=](float t) { Built e = B("eli"); V3 h = BUILT["hanky"].headPos; V3 f = norm(V3(h.x - e.headPos.x, 0, h.z - e.headPos.z)); V3 sd = norm(cross(V3(0, 1, 0), f)); float p = prog(t, 8.4f, 9.6f);
    return lookCam(e.headPos - f * mixf(0.5f, 0.3f, p) + sd * 1.1f + V3(0, mixf(1.5f, 1.3f, p), 0), h, 46); });
  // the parents never look at him
  shot(9.6f, FB1, [=](float t) { float p = prog(t, 9.6f, FB1);
    return lookCam(CT + lerpV(V3(-7.6f, 4.7f, 6.4f), V3(-7.0f, 4.4f, 6.0f), p), CT + V3(1.4f, 2.5f, 1.0f), 50); });
  // ---- LAB: the booth glows
  shot(FB1, OUT, [=](float t) { float p = prog(t, FB1, OUT);
    return lookCam(lerpV(V3(-3.0f, 6.0f, 9.4f), V3(-2.4f, 5.4f, 8.4f), p), BOOTH + V3(0, 3.2f, 0), 58); });
  // two copies walk out and run to the parents (high wide)
  shot(OUT, 16.4f, [=](float t) { float p = prog(t, OUT, 16.4f);
    return lookCam(lerpV(V3(0, 10.2f, 9.6f), V3(0, 9.6f, 9.0f), p), V3(0, 1.4f, 0.4f), 66); });
  // mom with her new son (medium)
  shot(16.4f, 18.2f, [=](float t) { Built m = B("mom"); float p = prog(t, 16.4f, 18.2f);
    return faceCam(m, mixf(5.6f, 5.0f, p), 1.8f, 0.3f, 52, 1.4f); });
  // the technician opens the back compartment
  shot(18.2f, 20.4f, [=](float t) { float p = prog(t, 18.2f, 20.4f);
    return lookCam(lerpV(V3(6.0f, 5.4f, 5.2f), V3(5.6f, 3.9f, 1.6f), p), COMP + V3(mixf(-1.5f, -.1f, p), 2.5f, 0), 56); });
  // L3 the pale original
  shot(20.4f, 21.9f, [=](float t) { Built e = B("eli"); float p = prog(t, 20.4f, 21.9f); return lookCam(e.headPos + V3(1.1f, 0.35f, mixf(3.4f, 3.0f, p)), e.headPos - V3(0, 0.45f, 0), 42); });
  // L4 the technician
  shot(21.9f, 23.5f, [=](float t) { Built c = B("tech"); return faceCam(c, 3.6f, -1.5f, 0.2f, 54, 0.9f); });
  // the form: signed by mom
  shot(23.5f, 24.6f, [=](float t) { Built c = B("tech"); V3 f = c.handL * V3(0, -0.55f, 0.35f); float p = prog(t, 23.5f, 24.6f);
    V3 fw = fwdOf(c); V3 cb = c.headPos + fw * 1.0f - V3(0, 1.5f, 0); return lookCam(cb + fw * mixf(2.4f, 2.0f, p) + V3(0, 0.4f, 0), cb, 46); });
  // L5
  shot(24.6f, 26.0f, [=](float t) { Built e = B("eli"); float p = prog(t, 24.6f, 26.0f); return lookCam(e.headPos + V3(0.9f, 0.25f, mixf(2.9f, 2.5f, p)), e.headPos - V3(0, 0.3f, 0), 40); });
  // L6
  shot(26.0f, 27.4f, [=](float t) { Built c = B("tech"); float p = prog(t, 26.0f, 27.4f); return faceCam(c, mixf(3.3f, 2.8f, p), -1.2f, 0.15f, 52, 0.7f); });
  // the hand to DESTROY
  shot(27.4f, END, [=](float t) { float p = std::pow(prog(t, 27.4f, 29.6f), 0.8f); V3 btn = CONSOLE + V3(0.5f, 3.45f, -0.2f);
    return lookCam(btn + lerpV(V3(-0.5f, 2.6f, 5.0f), V3(-0.1f, 1.9f, 3.4f), p), btn + lerpV(V3(-0.6f, 0.5f, 0), V3(-0.08f, 0.25f, 0.2f), p), mixf(54, 52, p)); });
}

// ---------------------------------------------------------------- sets
void lab(Scene& S, float t) {
  RoomOpt R; R.floorKind = TILE; R.floor = hex(0xdfe6ea); R.wallKind = PLASTER; R.wallA = hex(0xc8d6dc); R.ceil = hex(0xdfe6ea);
  R.door = 1; R.doorOff = 4.0f; R.window = 0; R.winOff = -7.0f; R.winW = 5; R.winY0 = 4; R.winY1 = 8; R.sky0 = hex(0x0a1a2a); R.sky1 = hex(0x1a3a5a);
  addRoom(S.parts, V3(0, 0, 0), 12, 10, 11, R);
  auto& o = S.parts;
  for (auto& p : o) if (p.kind == TILE) p.col2 = hex(0xb8c6ce), p.pattern = 1;
  // ceiling light panels
  for (int i = -1; i <= 1; i++) { Part l = box(V3(i * 6.0f, 10.9f, 0), V3(1.6f, .08f, 3.0f), hex(0xffffff)); l.emis = V3(1.1f, 1.2f, 1.3f); l.noShadow = true; o.push_back(l); }
  // the booth: metal base and roof, four glass walls, glowing ring
  float glow = kf(t, {{GLOW, 0}, {GLOW + 0.9f, 1}, {OUT - 0.1f, 1.4f}, {OUT + 0.5f, 0.15f}, {OUT + 3, 0.1f}});
  o.push_back(box(BOOTH + V3(0, .15f, 0), V3(1.8f, .15f, 1.8f), hex(0x8a96a0), METAL));
  o.push_back(box(BOOTH + V3(0, 7.25f, 0), V3(1.9f, .25f, 1.9f), hex(0x8a96a0), METAL));
  Part ring = box(BOOTH + V3(0, 6.95f, 0), V3(1.7f, .06f, 1.7f), hex(0x40e0ff)); ring.emis = V3(0.2f, 1.2f, 1.6f) * (0.5f + 2.5f * glow); o.push_back(ring);
  float doorUp = kf(t, {{OUT - 0.2f, 0}, {OUT + 0.4f, 1}, {16.0f, 1}, {16.8f, 0}});
  for (int w = 0; w < 4; w++) {
    V3 c = BOOTH + V3(w == 1 ? 1.75f : w == 2 ? -1.75f : 0, 3.6f, w == 0 ? -1.75f : w == 3 ? 1.75f : 0);
    V3 h = (w == 0 || w == 3) ? V3(1.75f, 3.4f, .04f) : V3(.04f, 3.4f, 1.75f);
    if (w == 3) c.y += doorUp * 6.6f;
    Part g = box(c, h, mix3(hex(0x9adcf0), hex(0xffffff), glow * 0.5f), PLAIN, .01f, 2); g.alpha = 0.22f + 0.5f * clampf(glow - 0.2f); g.spec = 0.9f; g.shin = 90;
    g.emis = V3(0.3f, 0.9f, 1.1f) * glow; g.noShadow = true; o.push_back(g);
  }
  for (int sx = -1; sx <= 1; sx += 2) for (int sz = -1; sz <= 1; sz += 2) o.push_back(box(BOOTH + V3(sx * 1.8f, 3.6f, sz * 1.8f), V3(.1f, 3.5f, .1f), hex(0x6a7680), METAL));
  o.push_back(sign(BOOTH + V3(0, 7.25f, 1.92f), V3(1.4f, .2f, .02f), 0, hex(0x1a2228), hex(0x40e0ff), "DUPLICATION UNIT 2"));
  // back compartment (a steel locker beside the booth), door slides up
  V3 lc(0.42f, 0.48f, 0.52f);
  o.push_back(box(COMP + V3(0, 3.6f, -1.5f), V3(1.6f, 3.6f, .12f), hex(0x1a2026), METAL));                 // back
  for (int sx = -1; sx <= 1; sx += 2) o.push_back(box(COMP + V3(sx * 1.55f, 3.6f, -0.1f), V3(.1f, 3.6f, 1.4f), lc, METAL));
  o.push_back(box(COMP + V3(0, 7.1f, -0.1f), V3(1.6f, .12f, 1.4f), lc, METAL));
  o.push_back(box(COMP + V3(0, 0.1f, -0.1f), V3(1.6f, .1f, 1.4f), lc, METAL));
  float open = kf(t, {{OPEN, 0}, {OPEN + 1.2f, 1}});
  Part dr = box(COMP + V3(0, 3.6f + open * 6.4f, 1.35f), V3(1.5f, 3.45f, .06f), hex(0x7a8690), METAL); o.push_back(dr);
  o.push_back(sign(COMP + V3(0, 7.6f + open * 0.f, 1.25f), V3(1.3f, .24f, .03f), 0, hex(0x2a2a2a), hex(0xff5040), "HOLDING"));
  // console + DESTROY button + screen
  o.push_back(box(CONSOLE + V3(0, 1.6f, 0), V3(1.4f, 1.6f, .9f), hex(0x3a4650), t > 27.4f ? PLAIN : METAL)); if (t > 27.4f) o.back().spec = 0.05f;
  o.push_back(boxR(CONSOLE + V3(0, 3.3f, 0), V3(1.4f, .12f, .95f), 0, hex(0x2a323a), t > 27.4f ? PLAIN : METAL)); if (t > 27.4f) o.back().spec = 0.05f;
  Part scr = sign(CONSOLE + V3(-0.2f, 4.6f, -0.6f), V3(1.1f, .7f, .05f), 0, hex(0x0a1418), hex(0xff5060), t > OPEN ? "ORIGINAL|STATUS: SURPLUS" : "COPY 1: OK|COPY 2: OK", true, hex(0x06202a));
  if (t > 27.4f) scr.spec = 0.02f;
  o.push_back(scr);
  float press = kf(t, {{29.2f, 0}, {29.75f, 1}});
  Part btn = P(V3(.3f, .12f - press * .06f, .3f), .1f, T(CONSOLE + V3(0.5f, 3.48f - press * .05f, -0.2f)), hex(0xe01020)); btn.shape = 1; btn.emis = V3(0.8f, 0.02f, 0.02f) * (0.4f + 0.6f * (0.5f + 0.5f * std::sin(t * 7))); o.push_back(btn);
  o.push_back(sign(CONSOLE + V3(0.5f, 3.43f, 0.45f), V3(.7f, .02f, .2f), 0, hex(0x1a1a1a), hex(0xff3030), "DESTROY")); o.back().pattern = 1;
  // shelves of empty child-sized pods along the back wall
  for (int i = 0; i < 3; i++) { Part pod = box(V3(-9.5f + i * 2.6f, 3.2f, -8.9f), V3(1.0f, 3.0f, .7f), hex(0xa8d8e8), PLAIN, .3f); pod.alpha = .35f; pod.emis = V3(.05f, .2f, .25f); o.push_back(pod); }
  // a waiting bench on the left
  o.push_back(box(V3(-8.5f, 1.0f, 1.5f), V3(2.4f, .15f, .8f), hex(0x8a6a4a), WOOD));
  // lights
  S.hasSpot = true; S.spot.pos = V3(-2, 10.6f, 4); S.spot.dir = norm(BOOTH + V3(0, 2, 2) - S.spot.pos); S.spot.col = V3(1.0f, 1.08f, 1.15f) * 0.9f;
  S.spot.cosIn = std::cos(0.55f); S.spot.cosOut = std::cos(0.8f);
  S.points.push_back({BOOTH + V3(0, 4, 0.5f), V3(0.3f, 1.4f, 2.0f) * (0.15f + 2.4f * glow), 0.15f});
  S.points.push_back({V3(-1, 6, 6.5f), V3(1.0f, 0.92f, 0.82f) * 0.8f, 0.03f});
  S.points.push_back({V3(6, 9, 4), V3(0.9f, 0.95f, 1.0f) * 0.35f, 0.03f});
  S.points.push_back({CONSOLE + V3(0, 5, 1), V3(1.6f, 0.2f, 0.2f) * (t > 27 ? 0.9f : 0.25f), 0.2f});
  if (t > 17.6f) S.points.push_back({COMP + V3(-1.0f, 5.6f, 3.2f), V3(1.5f, 1.3f, 1.1f) * 0.9f, 0.12f});   // warm key on the technician
  if (t > OPEN) S.points.push_back({COMP + V3(0, 6.2f, 1.0f), V3(0.6f, 0.8f, 1.0f) * 1.0f * open, 0.3f});
  S.hemiSky = V3(.13f, .145f, .17f); S.hemiGround = V3(.06f, .06f, .065f); S.fogCol = V3(.015f, .02f, .025f); S.fogDen = 0.004f; S.beamDen = 0.0f;
  S.exposure = 0.95f;
}
void court(Scene& S, float t) {
  RoomOpt R; R.floorKind = FLOOR; R.floor = hex(0x7a4a24); R.wallKind = WOOD; R.wallA = hex(0x5a3218); R.ceil = hex(0x2a1a10);
  R.window = 0; R.winOff = 6; R.winW = 3; R.sky0 = hex(0xb08a5a); R.sky1 = hex(0xe0c080);
  addRoom(S.parts, CT, 12, 9, 12, R);
  auto& o = S.parts;
  o.push_back(box(CT + V3(0, 2.2f, -5.5f), V3(5.0f, 2.2f, 1.3f), hex(0x6a3a1a), WOOD));                 // bench
  o.push_back(box(CT + V3(0, 4.5f, -5.5f), V3(5.2f, .12f, 1.4f), hex(0x4a2810), WOOD));
  Part file = sign(CT + V3(1.8f, 4.66f, -4.7f), V3(.75f, .03f, .5f), 0.15f, hex(0xe8d8a8), hex(0xa01010), "ORIGINAL|CARE COST: HIGH"); file.pattern = 1; o.push_back(file);
  o.push_back(box(CT + V3(-2.6f, 4.75f, -5.0f), V3(.2f, .2f, .2f), hex(0x3a2010), WOOD));                // gavel block
  Part seal = P(V3(1.2f, 1.2f, .05f), .02f, T(CT + V3(0, 8.6f, -8.75f)), hex(0xc8a040)); seal.shape = 0; seal.spec = .6f; o.push_back(seal);
  o.push_back(box(CT + V3(-3.0f, .9f, 3.2f), V3(3.0f, .18f, .7f), hex(0x6a3a1a), WOOD));                // Eli's bench
  o.push_back(box(CT + V3(-3.0f, 2.0f, 3.95f), V3(3.0f, 1.1f, .1f), hex(0x6a3a1a), WOOD));
  S.hasSpot = true; S.spot.pos = CT + V3(9, 10, 6); S.spot.dir = norm(CT + V3(0, 1, 0) - S.spot.pos); S.spot.col = V3(1.6f, 1.2f, 0.7f) * 1.4f;
  S.spot.cosIn = std::cos(0.5f); S.spot.cosOut = std::cos(0.75f);
  S.points.push_back({CT + V3(-6, 8, 2), V3(1.4f, 0.9f, 0.5f) * 0.6f, 0.03f});
  S.points.push_back({CT + V3(0, 7, -3), V3(1.4f, 1.0f, 0.6f) * 0.6f, 0.05f});
  S.hemiSky = V3(.14f, .1f, .06f); S.hemiGround = V3(.05f, .03f, .02f); S.fogCol = V3(.08f, .05f, .03f); S.fogDen = 0.01f; S.beamDen = 0.12f;
  S.lift = V3(0.03f, 0.018f, 0.0f); S.grain = 0.045f; S.vignette = 0.85f;
}

// ---------------------------------------------------------------- the build per frame
Scene build(float t) {
  Scene S; g_time = t;
  bool flash = t >= FB0 && t < FB1;
  if (flash) {
    court(S, t);
    // judge
    Look J = judgeL; Pose jp; jp.pos = CT + V3(0, 1.0f, -7.0f); jp.sit = 1; jp.armLp = jp.armRp = -1.1f;
    jp.headPitch = 0.15f + 0.05f * std::sin(t); J.face.lidTop = 0.45f; J.face.browAngle = -0.3f; J.face.mouthCurve = -0.5f; J.face.gazeY = -0.5f; blinkFace(J.face, t, 3);
    put(S, "judge", J, jp);
    // parents arguing, mouths moving, no sound
    Look M = momL, D = dadL; Pose mp, dp; mp.pos = CT + V3(2.6f, 0, 0.4f); dp.pos = CT + V3(5.8f, 0, 0.8f);
    mp.yaw = yawTo(mp.pos, dp.pos); dp.yaw = yawTo(dp.pos, mp.pos);
    float a1 = std::sin(t * 2.3f), a2 = std::sin(t * 2.9f + 1);
    mp.armRp = -0.6f - 0.4f * std::max(0.f, a1); mp.armRr = -0.2f; dp.armLp = -0.5f - 0.5f * std::max(0.f, a2); dp.armRp = -0.2f;
    mp.headYaw = 0.1f * std::sin(t * 1.7f); dp.headPitch = 0.05f;
    M.face.browAngle = -0.7f; M.face.mouthCurve = -0.6f; M.face.mouthOpen = 0.25f + 0.25f * std::max(0.f, std::sin(t * 11)) * (std::sin(t * 1.3f) > 0);
    D.face.browAngle = -0.8f; D.face.mouthCurve = -0.5f; D.face.mouthOpen = 0.25f + 0.3f * std::max(0.f, std::sin(t * 9 + 2)) * (std::sin(t * 1.3f) <= 0);
    blinkFace(M.face, t, 5); blinkFace(D.face, t, 7);
    put(S, "mom", M, mp); put(S, "dad", D, dp);
    // Eli on the bench: cough, looks into the handkerchief, hides it
    Look E = eliL; Pose ep; ep.scale = 0.72f; ep.pos = CT + V3(-3.0f, 0.95f, 3.3f); ep.sit = 1; ep.yaw = PI;
    float cough = kf(t, {{6.9f, 0}, {7.1f, 1}, {7.4f, 0.4f}, {7.6f, 1}, {7.9f, 0.3f}});
    float look = kf(t, {{8.1f, 0}, {8.5f, 1}, {9.5f, 1}, {9.9f, 0}});
    ep.armRp = mixf(-0.4f, -1.5f, std::max(cough, look)); ep.armRr = -0.35f * std::max(cough, look); ep.armLp = mixf(-0.7f, -1.4f, look); ep.armLr = -0.35f * look;
    ep.headPitch = cough * 0.25f + look * 0.45f; ep.lean = cough * 0.25f + look * 0.15f; ep.headYaw = look * -0.2f + (t > 9.6f ? -0.8f : 0);
    E.face.lidTop = mixf(0.1f, 0.8f, cough); E.face.browAngle = 0.6f; E.face.browRaise = look * 0.7f; E.face.eyeScale = 1 + look * 0.15f;
    E.face.mouthOpen = cough * 0.5f; E.face.mouthCurve = -0.6f; E.face.gazeY = -look * 0.8f; blinkFace(E.face, t, 1);
    Built be = put(S, "eli", E, ep);
    V3 hf(0, 0, -1); V3 hc = be.headPos + hf * 1.15f + V3(0.05f, -0.85f, 0); BUILT["hanky"].headPos = hc;
    Xf hx = TR(hc, rotX(-0.9f));   // lies open, facing up at him
    if (cough + look > 0.05f) {
      S.parts.push_back(P(V3(.42f, .36f, .03f), .02f, hx, hex(0xf0f0ea)));
      if (t > 7.5f) for (int k = 0; k < 4; k++) S.parts.push_back(P(V3(.13f - k * .025f, .1f - k * .018f, .012f), .01f, hx * TR(V3((k % 2 ? .17f : -.05f) * (k ? 1.f : .4f), (k - 1.5f) * .09f, .03f), rotZ(k * .7f)), hex(0xa00812)));
    }
    return S;
  }
  lab(S, t);
  // ---------------- ELI (the original): in the booth, then in the holding locker, pale
  {
    Look E = eliL; Pose ep; ep.scale = 0.72f;
    bool held = t >= OUT;
    if (!held) {
      ep.pos = BOOTH + V3(0, 0.3f, 0.3f); ep.yaw = 0.15f;
      float hand = kf(t, {{0, 1}, {3.6f, 1}, {4.2f, 0.3f}});
      ep.armRp = mixf(-0.2f, -1.65f, hand); ep.armRr = -0.15f * hand; ep.headPitch = -0.05f;
      E.face.eyeScale = 1.08f; E.face.browAngle = 0.7f; E.face.browRaise = 0.5f; E.face.mouthCurve = -0.5f;
      E.face.mouthOpen = talk("L1", t) * 0.8f; E.face.gazeX = 0.3f; blinkFace(E.face, t, 1);
      if (t > GLOW) { E.face.lidTop = 0.7f; E.face.browAngle = 0.9f; }
    } else {
      ep.pos = COMP + V3(0, 0.2f, -0.55f); ep.sit = 0.75f; ep.yaw = 0; ep.armLp = ep.armRp = -0.4f; ep.armLr = ep.armRr = 0.1f;
      E.face.skin = hex(0xd8cec4); E.top = hex(0x9a9070); E.face.freckles = false;
      E.face.lidTop = 0.35f; E.face.lidBot = 0.12f; E.face.browAngle = 0.8f; E.face.browRaise = 0.3f; E.face.mouthCurve = -0.6f;
      E.face.mouthOpen = talk("L3 L5", t) * 0.7f; E.face.tremble = t > 24 ? 0.6f : 0;
      ep.headPitch = kf(t, {{OPEN, 0.4f}, {OPEN + 1.4f, 0.05f}, {24.4f, 0.05f}, {24.6f, -0.1f}});
      ep.headYaw = kf(t, {{OPEN, 0}, {20.2f, -0.5f}, {23.4f, -0.5f}, {23.8f, -0.35f}, {27.4f, -0.35f}, {27.9f, -0.15f}});
      E.face.eyeScale = kf(t, {{26.0f, 1.0f}, {26.8f, 1.22f}}); E.face.gazeX = 0.3f; E.face.gazeY = -0.2f; blinkFace(E.face, t, 2);
      if (t < OPEN - 0.1f) E.face.lidTop = 1.f;
    }
    put(S, "eli", E, ep);
  }
  // ---------------- two copies walk out and run to the parents
  for (int i = 0; i < 2; i++) {
    if (t < OUT - 0.4f) break;
    Look C = copyL; Pose cp; cp.scale = 0.72f;
    V3 a = BOOTH + V3(i ? 0.7f : -0.7f, 0.3f, 0.2f), b = (i ? DAD0 : MOM0) + V3(i ? -1.3f : 1.3f, 0, 0.2f);
    float k = prog(t, OUT + 0.5f + i * 0.2f, 16.0f + i * 0.2f);
    cp.pos = mix3(a, b, smooth(k)); cp.pos.y = mixf(0.3f, 0.f, clampf(k * 4));
    cp.yaw = k < 0.02f ? 0 : yawTo(a, b); if (k >= 1) cp.yaw = yawTo(cp.pos, i ? DAD0 : MOM0);
    float st = (k > 0 && k < 1) ? std::sin(t * 13 + i) * 0.7f : 0; cp.legLp = st; cp.legRp = -st; cp.armLp = -st * 0.8f; cp.armRp = st * 0.8f;
    if (k >= 1) { cp.headPitch = -0.35f; cp.armLp = -0.5f; }
    C.face.eyeScale = 1.05f; C.face.browRaise = 0.4f; C.face.gazeY = 0.2f; blinkFace(C.face, t, 9 + i);
    if (t < OUT + 0.6f) C.face.lidTop = 0.6f;
    if (t < 18.2f) put(S, i ? "copy2" : "copy1", C, cp);
  }
  // ---------------- parents in the lab
  {
    Look M = momL, D = dadL; Pose mp, dp; mp.pos = MOM0; dp.pos = DAD0;
    mp.yaw = yawTo(MOM0, BOOTH); dp.yaw = yawTo(DAD0, BOOTH);
    float hug = kf(t, {{15.9f, 0}, {16.6f, 1}});
    mp.armRp = mixf(-0.1f, -0.9f, hug); mp.armRr = -0.3f * hug; dp.armLp = mixf(-0.1f, -0.9f, hug); dp.armLr = 0.3f * hug;
    mp.headPitch = 0.4f * hug; dp.headPitch = 0.4f * hug;
    for (Face* f : {&M.face, &D.face}) { f->browAngle = mixf(-0.3f, 0.15f, hug); f->browRaise = 0.2f * hug; f->mouthCurve = mixf(-0.5f, 0.f, hug); f->gazeY = -0.6f * hug; }
    blinkFace(M.face, t, 5); blinkFace(D.face, t, 7);
    if (t < 18.2f) { put(S, "mom", M, mp); put(S, "dad", D, dp); }   // then the room is empty: they left with the copies
  }
  // ---------------- the technician: watches the booth, walks to the locker, shows the form, goes to the button
  {
    Look C = techL; Pose tp;
    V3 p0 = TECH0, p1 = COMP + V3(-3.3f, 0, 2.7f), p2 = CONSOLE + V3(-2.3f, 0, 0.1f);
    float w1 = prog(t, 17.6f, OPEN), w2 = prog(t, 26.9f, 28.0f);
    tp.pos = mix3(mix3(p0, p1, smooth(w1)), p2, smooth(w2));
    float yb = yawTo(p0, BOOTH), yc = yawTo(p1, COMP + V3(0, 0, 1)), yk = yawTo(p2, CONSOLE);
    tp.yaw = t < 17.6f ? yb : t < OPEN ? yawTo(p0, p1) : t < 26.9f ? yc : t < 28.0f ? yawTo(p1, p2) : yk;
    float wk = (w1 > 0 && w1 < 1) || (w2 > 0 && w2 < 1) ? std::sin(t * 10) * 0.5f : 0; tp.legLp = wk; tp.legRp = -wk;
    float form = kf(t, {{20.5f, 0}, {21.0f, 0.5f}, {23.2f, 0.5f}, {23.6f, 1}, {26.6f, 1}, {27.0f, 0}});
    tp.armLp = mixf(-0.3f, -1.35f, form); tp.armLr = 0.15f * form;
    float reach = kf(t, {{28.0f, 0}, {29.2f, 0.85f}, {29.75f, 1}});
    tp.armRp = mixf(kf(t, {{OPEN - 0.5f, -.15f}, {OPEN - 0.1f, -1.4f}, {OPEN + .4f, -1.4f}, {OPEN + .9f, -.15f}}), -1.3f, reach); tp.headPitch = reach * 0.5f;
    C.face.browAngle = -0.1f; C.face.lidTop = 0.35f; C.face.mouthCurve = -0.15f; C.face.mouthOpen = talk("L2 L4 L6", t) * 0.7f;
    blinkFace(C.face, t, 11);
    if (t > 27) { C.face.lidTop = 0.45f; C.face.gazeY = -0.6f; }
    Built bc = put(S, "tech", C, tp);
    // clipboard with the consent form
    V3 fw = fwdOf(bc); Xf cb = TR(bc.headPos + fw * 1.0f - V3(0, 1.5f, 0), rotY(std::atan2(fw.x, fw.z)) * rotX(-0.25f));
    if (form > 0.3f) S.parts.push_back(P(V3(.62f, .82f, .05f), .03f, cb, hex(0x7a5a3a), WOOD));
    Part form1 = sign(V3(), V3(.55f, .72f, .03f), 0, hex(0xf4f2ea), hex(0x202020), t < 23.6f ? "CONSENT|DUPLICATION|OF MINOR" : "SIGNED:|MOM|X ______");
    form1.xf = cb * T(V3(0, 0, 0.05f)); if (t >= 23.6f) form1.textCol = hex(0x1a2aa0); if (form > 0.3f) S.parts.push_back(form1);
  }
  return S;
}
