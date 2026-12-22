// EP 5 — THE STRANGER. A wedding hall: a pale man alone by the cake checks his watch. He was a groom here once. So were the other two.
#include "meta.hpp"
#include "lines.hpp"
#include "../episode.hpp"

// ---------------------------------------------------------------- places
const V3 CAKE(0, 0, -7.6f), T1(4.8f, 0, -3.4f), T2(-5.4f, 0, -3.8f), T3(7.6f, 0, 3.0f), T4(-1.7f, 0, 0.6f), T5(-6.6f, 0, 3.6f), T6(3.0f, 0, 5.4f);
const V3 SEAT_S(4.8f, 0, -5.5f), SEAT_G(2.7f, 0, -2.7f), SEAT_2(-6.3f, 0, -5.8f), SEAT_3(9.5f, 0, 2.0f);
const V3 BR(-1.2f, 0, -5.0f), GR(1.2f, 0, -5.0f);
const float FA = 11.9f, FB = 14.9f, FE = 17.4f;   // flashback: same table, then the same cake
const float SITS = 8.2f, BACK0 = 21.6f, BACK1 = 24.0f, FEED = 27.2f, COUGH = 32.2f, CHAIR = 36.4f;
Look groomL, strL, strAliveL, g2L, g3L, brideL, waiterL, a1L, a2L, a3L, a4L;

Xf torsoXf(const Pose& p) {   // same chain as buildChar
  M3 m = rotY(p.yaw) * rotX(p.pitch); m.c0 = m.c0 * p.scale; m.c1 = m.c1 * p.scale; m.c2 = m.c2 * p.scale;
  return TR(p.pos, m) * T(V3(0, 2.0f - p.kneel * 1.25f, 0)) * R(rotX(p.lean)) * T(V3(0, 1, 0));
}
Part cyl(V3 c, float r, float h, V3 col, int kind = PLAIN, float e = .04f) { Part p = P(V3(r, h, r), e, T(c), col, kind); p.shape = 1; return p; }
Part ball(V3 c, float r, V3 col) { Part p = P(V3(r, r, r), r * .98f, T(c), col, PLAIN, 6); return p; }

void setup() {
  // GROOM: deep brown skin, goatee, powder-blue tuxedo, black tie, red rose
  groomL.face.skin = hex(0x8a5230); groomL.hairStyle = H_SHORT; groomL.hair = hex(0x120c0a); groomL.beard = B_GOATEE; groomL.beardCol = hex(0x120c0a);
  groomL.top = hex(0x6fb4e8); groomL.top2 = hex(0xffffff); groomL.pattern = 4; groomL.legs = hex(0x3a78b8); groomL.shoes = hex(0x101418);
  // STRANGER: ash skin, moustache, side part, faded mustard suit from another year
  strL.face.skin = hex(0xb4bcc4); strL.hairStyle = H_SIDE; strL.hair = hex(0x4a4038); strL.beard = B_MOUSTACHE; strL.beardCol = hex(0x4a4038);
  strL.top = hex(0x7a6a40); strL.top2 = hex(0xc8c8bc); strL.pattern = 4; strL.legs = hex(0x4c4430); strL.shoes = hex(0x201c18);
  strAliveL = strL; strAliveL.face.skin = hex(0xf0b888); strAliveL.face.blush = .5f; strAliveL.hair = strAliveL.beardCol = hex(0x7a4218); strAliveL.top = hex(0xe8a820); strAliveL.top2 = hex(0xffffff); strAliveL.legs = hex(0xa06a10);
  // GROOM 2020: greenish grey, black curls, full beard, faded wine suit
  g2L.face.skin = hex(0xa8b8ac); g2L.hairStyle = H_CURLY; g2L.hair = hex(0x1c1c20); g2L.beard = B_FULL; g2L.beardCol = hex(0x1c1c20);
  g2L.top = hex(0x5c3040); g2L.top2 = hex(0xc0c0c0); g2L.pattern = 4; g2L.legs = hex(0x3a2028);
  // GROOM 2017: chalk white, dull blond spikes, round glasses, faded green suit
  g3L.face.skin = hex(0xc6cad2); g3L.hairStyle = H_SPIKY; g3L.hair = hex(0xa89c6c); g3L.face.glasses = true; g3L.face.glassCol = hex(0x2a2a30);
  g3L.top = hex(0x3c5c50); g3L.top2 = hex(0xc0c8c4); g3L.pattern = 4; g3L.legs = hex(0x283c34);
  for (Look* l : {&strL, &g2L, &g3L}) { l->face.lidBot = .14f; l->face.lidTop = .3f; l->face.mouthCurve = -.45f; l->face.browAngle = .35f; }
  // BRIDE: fair skin, long copper hair, scarlet lips, white gown, veil, gold tiara
  brideL.face.skin = hex(0xf8d8c4); brideL.face.female = true; brideL.face.lipCol = hex(0xc01028); brideL.face.brow = hex(0x7a2a10); brideL.hairStyle = H_LONG; brideL.hair = hex(0xc8481a);
  brideL.top = hex(0xf8f4f0); brideL.top2 = hex(0xf8f4f0); brideL.legs = hex(0xf4f0ec); brideL.shoes = hex(0xf0f0f0);
  // WAITER: olive skin, buzz cut, white shirt, black waistcoat
  waiterL.face.skin = hex(0xc89058); waiterL.hairStyle = H_BUZZ; waiterL.hair = hex(0x18120e); waiterL.top = hex(0x1a1a20); waiterL.top2 = hex(0xf4f4f4); waiterL.pattern = 5; waiterL.legs = hex(0x1a1a20); waiterL.gloves = false;
  // living guests, bright
  a1L.face.skin = hex(0x5a3420); a1L.face.female = true; a1L.face.lipCol = hex(0xe03a8a); a1L.hairStyle = H_AFRO; a1L.hair = hex(0x1a100c); a1L.top = hex(0xf0c81c); a1L.top2 = hex(0xe08a10); a1L.pattern = 7; a1L.legs = hex(0xe08a10);
  a2L.face.skin = hex(0xf0b898); a2L.hairStyle = H_SHORT; a2L.hair = hex(0xb04818); a2L.beard = B_FULL; a2L.beardCol = hex(0xb04818); a2L.top = hex(0x2a9a50); a2L.top2 = hex(0xffffff); a2L.pattern = 4; a2L.legs = hex(0x1a4a2a);
  a3L.face.skin = hex(0xe0a878); a3L.face.female = true; a3L.hairStyle = H_BUN; a3L.hair = hex(0xdcdcdc); a3L.face.age = .6f; a3L.top = hex(0x9a5ad0); a3L.top2 = hex(0x6a34a0); a3L.pattern = 7; a3L.legs = hex(0x6a34a0);
  a4L.face.skin = hex(0xd8a060); a4L.hairStyle = H_BUZZ; a4L.hair = hex(0x201410); a4L.top = hex(0xe05a3a); a4L.top2 = hex(0xffffff); a4L.pattern = 4; a4L.legs = hex(0x602018);

  auto B = [](const char* n) { return BUILT[n]; };
  // ---- HOOK: the watch on a dead-pale wrist, then up to his face
  shot(0, 2.0f, [=](float t) { Built s = B("str"); float p = smooth(prog(t, 0.5f, 1.7f)); V3 w = s.handL * V3(0, .5f, .5f);
    return lookCam(lerpV(w + V3(0.7f, 2.5f, 1.5f), s.headPos + V3(-1.0f, 0.5f, 5.0f), p), lerpV(w, s.headPos - V3(0, .55f, 0), p), mixf(40, 46, p)); });
  // the hall: everybody eats, he does not; the groom comes over
  shot(2.0f, 4.3f, [=](float t) { float p = prog(t, 2.0f, 4.3f); return lookCam(lerpV(V3(-3.6f, 10.4f, 9.6f), V3(-2.4f, 9.2f, 7.4f), p), V3(1.4f, 1.6f, -3.4f), 62); });
  // L1 over the stranger's shoulder
  shot(4.3f, 5.8f, [=](float t) { Built g = B("groom"); float p = prog(t, 4.3f, 5.8f); return lookCam(lerpV(V3(5.1f, 5.9f, -9.4f), V3(5.0f, 5.7f, -8.9f), p), g.headPos - V3(0, .8f, 0), 48); });
  // L2: "The bride's."
  shot(5.8f, 7.5f, [=](float t) { Built s = B("str"); return lookCam(s.headPos + V3(-.2f, .5f, mixf(5.4f, 4.7f, prog(t, 5.8f, 7.5f))), s.headPos - V3(0, .8f, 0), 46); });
  // "I'm her first husband": the two of them, the bride and the cake behind
  shot(7.5f, 9.3f, [=](float t) { float p = prog(t, 7.5f, 9.3f); return lookCam(lerpV(V3(6.9f, 5.6f, 4.2f), V3(6.6f, 5.3f, 3.4f), p), V3(3.35f, 3.1f, -5.0f), 57); });
  // L3
  shot(9.3f, 10.6f, [=](float t) { Built g = B("groom"); float p = prog(t, 9.3f, 10.6f); return lookCam(g.headPos + V3(mixf(3.5f, 3.2f, p), .6f, -.9f), g.headPos - V3(0, .5f, 0), 46); });
  // L4 "No." the two-shot that the flashback will match
  auto two = [=](float t, float a, float b) { float p = prog(t, a, b); return lookCam(lerpV(V3(3.6f, 5.2f, 5.6f), V3(3.6f, 5.0f, 4.7f), p), V3(4.1f, 3.1f, -4.2f), 52); };
  shot(10.6f, FA, [=](float t) { return two(t, 10.6f, FB); });
  // FLASHBACK: same table, same chair, but he is the groom, and another pale man sits in his place
  shot(FA, FB, [=](float t) { return two(t, 10.6f, FB); });
  // the same bride feeds him the same cake; the pale man looks at his watch
  shot(FB, FE, [=](float t) { float p = prog(t, FB, FE); return lookCam(lerpV(V3(-3.9f, 6.3f, 1.2f), V3(-3.5f, 6.0f, .5f), p), V3(1.15f, 3.6f, -5.2f), 60); });
  // now: the groom looks around
  shot(FE, 18.7f, [=](float t) { Built g = B("groom"); float p = prog(t, FE, 18.7f); V3 f(std::sin(1.05f), 0, std::cos(1.05f)); return lookCam(g.headPos + f * mixf(3.9f, 3.4f, p) + V3(0, .2f, 0), g.headPos - V3(0, .4f, 0), 44); });
  // another one: the waiter walks past him
  shot(18.7f, 20.9f, [=](float t) { float p = prog(t, 18.7f, 20.9f); return lookCam(lerpV(V3(-3.4f, 5.6f, 2.0f), V3(-3.8f, 5.2f, 1.3f), p), V3(-5.9f, 2.9f, -4.6f), 52); });
  // and another
  shot(20.9f, 22.6f, [=](float t) { float p = prog(t, 20.9f, 22.6f); return lookCam(lerpV(V3(2.6f, 5.0f, 1.2f), V3(3.2f, 4.9f, 1.4f), p), V3(8.6f, 3.2f, 2.35f), 53); });
  // the whole hall: three cold pools of light; all three raise the wrist together
  shot(22.6f, 24.4f, [=](float t) { float p = prog(t, 22.6f, 24.4f); return lookCam(lerpV(V3(1.6f, 28.0f, 18.5f), V3(1.6f, 26.0f, 17.0f), p), V3(1.6f, .6f, -1.6f), 52); });
  // the knife goes in; the figures on and in the cake
  shot(24.4f, 26.0f, [=](float t) { float p = prog(t, 24.4f, 26.0f); return lookCam(lerpV(V3(.4f, 5.2f, -2.2f), V3(.3f, 6.2f, -3.0f), p), lerpV(V3(0, 3.9f, -7.3f), V3(0, 5.3f, -7.4f), p), 50); });
  // she feeds him
  shot(26.0f, 28.7f, [=](float t) { float p = prog(t, 26.0f, 28.7f); return lookCam(lerpV(V3(-.7f, 5.4f, 2.4f), V3(-.2f, 5.0f, .9f), p), V3(0.05f, 3.9f, -5.2f), 53); });
  // three
  shot(28.7f, 29.8f, [=](float t) { Built s = B("str"); return faceCam(s, mixf(4.6f, 4.2f, prog(t, 28.7f, 29.8f)), .8f, .6f, 48, .9f); });
  // two: the groom stops chewing
  shot(29.8f, 30.95f, [=](float t) { Built g = B("groom"); float p = prog(t, 29.8f, 30.95f); return lookCam(g.headPos + V3(-1.7f, .1f, mixf(3.6f, 3.1f, p)), g.headPos - V3(0, .4f, 0), 42); });
  // one
  shot(30.95f, 32.1f, [=](float t) { Built s = B("str"); return faceCam(s, mixf(2.9f, 2.5f, prog(t, 30.95f, 32.1f)), -.5f, .15f, 46, .3f); });
  // he chokes, turns grey; she watches
  shot(32.1f, 34.5f, [=](float t) { float p = prog(t, 32.1f, 34.5f); return lookCam(lerpV(V3(.9f, 5.2f, 2.2f), V3(.9f, 4.4f, 1.5f), p), lerpV(V3(.3f, 3.7f, -5.0f), V3(.3f, 2.9f, -5.0f), p), 48); });
  // the bride turns to us
  shot(34.5f, 36.1f, [=](float t) { Built b = B("bride"); float p = prog(t, 34.5f, 36.1f); return lookCam(b.headPos + V3(.5f, .1f, mixf(4.4f, 3.5f, p)), b.headPos - V3(0, .45f, 0), 42); });
  // an empty chair slides out: GROOM 2026
  shot(36.1f, END, [=](float t) { float p = prog(t, 36.1f, 38.5f); return lookCam(lerpV(V3(-2.4f, 7.2f, 9.8f), V3(-2.2f, 6.6f, 9.0f), p), V3(-.75f, 2.3f, .2f), 51); });
}

// ---------------------------------------------------------------- props
void chair(std::vector<Part>& o, V3 p, float yaw, V3 col) {   // yaw = where the sitter looks
  Xf x = TR(p, rotY(yaw));
  o.push_back(P(V3(.95f, .12f, .75f), .05f, x * T(V3(0, 1.36f, .1f)), col, WOOD, 3));
  o.push_back(P(V3(.95f, 1.25f, .1f), .08f, x * T(V3(0, 2.7f, -.72f)), col, WOOD, 3));
  for (int a = -1; a <= 1; a += 2) for (int b = -1; b <= 1; b += 2) o.push_back(P(V3(.1f, .66f, .1f), .03f, x * T(V3(a * .8f, .66f, .1f + b * .6f)), col, WOOD, 2));
}
void table(std::vector<Part>& o, V3 p, V3 cloth, bool cold) {
  o.push_back(cyl(p + V3(0, 1.3f, 0), 1.5f, 1.3f, cloth, FABRIC, .12f));
  o.push_back(cyl(p + V3(0, 2.62f, 0), 1.6f, .04f, cloth * 1.05f, FABRIC, .03f));
  if (!cold) { o.push_back(cyl(p + V3(0, 2.95f, 0), .16f, .3f, hex(0xe8e0d0))); for (int k = 0; k < 5; k++) o.push_back(ball(p + V3(.24f * std::sin(k * 1.257f), 3.4f + .06f * (k & 1), .24f * std::cos(k * 1.257f)), .2f, k & 1 ? hex(0xf06a90) : hex(0xffe0e8))); }
  else { o.push_back(cyl(p + V3(.75f, 2.8f, -.3f), .1f, .14f, hex(0x9098a0))); o.push_back(ball(p + V3(.75f, 3.08f, -.3f), .15f, hex(0x4a3a34))); }
}
void plate(std::vector<Part>& o, V3 p, int food) {   // 0 = empty and clean
  o.push_back(cyl(p + V3(0, 2.7f, 0), .5f, .035f, hex(0xffffff))); o.push_back(cyl(p + V3(0, 2.74f, 0), .34f, .02f, hex(0xd8dce4)));
  if (food) { o.push_back(ball(p + V3(-.14f, 2.86f, .02f), .18f, hex(0xb0501c))); o.push_back(ball(p + V3(.14f, 2.84f, .1f), .13f, hex(0x3a9a2a))); o.push_back(ball(p + V3(.1f, 2.84f, -.14f), .14f, hex(0xf0c040))); }
}
void nameCard(std::vector<Part>& o, V3 c, float yaw, const char* s) {
  Part p = sign(V3(), V3(.62f, .4f, .03f), 0, hex(0xfff8e8), hex(0x8a1020), s); p.xf = TR(c + V3(0, 3.05f, 0), rotY(yaw) * rotX(-.2f)); o.push_back(p);
}
void rose(std::vector<Part>& o, const Pose& p, bool dead) {
  Xf x = torsoXf(p); o.push_back(P(V3(.15f, .15f, .1f), .09f, x * T(V3(.58f, .42f, .56f)), dead ? hex(0x2a2224) : hex(0xe01830), PLAIN, 5));
  o.push_back(P(V3(.05f, .16f, .04f), .03f, x * T(V3(.58f, .2f, .54f)), dead ? hex(0x3a3a2c) : hex(0x2a8a30), PLAIN, 2));
}
void watch(std::vector<Part>& o, const Built& b, float t) {
  Xf w = b.handL * T(V3(0, .52f, 0)); o.push_back(P(V3(.525f, .13f, .525f), .05f, w, hex(0x1a1614), PLAIN, 3));
  Xf d = w * TR(V3(0, 0, .56f), rotX(PI / 2));
  auto disc = [&](float r, float h, float y, V3 c, V3 em) { Part p = P(V3(r, h, r), .015f, d * T(V3(0, y, 0)), c); p.shape = 1; p.emis = em; o.push_back(p); };
  disc(.4f, .07f, 0, hex(0xd8a83a), V3()); disc(.34f, .02f, .075f, hex(0xf8f8f0), V3(.35f, .36f, .33f));
  for (int k = 0; k < 12; k++) o.push_back(P(V3(.015f, .01f, .04f), .004f, d * R(rotY(k * PI / 6)) * T(V3(0, .1f, .28f)), hex(0x101010), PLAIN, 1));
  float s = std::floor(t * 2) * PI / 30 * 2;
  o.push_back(P(V3(.028f, .012f, .1f), .005f, d * R(rotY(2.4f)) * T(V3(0, .105f, .08f)), hex(0x101010), PLAIN, 1));
  o.push_back(P(V3(.022f, .012f, .14f), .005f, d * R(rotY(.35f + t * .01f)) * T(V3(0, .115f, .12f)), hex(0x101010), PLAIN, 1));
  Part sec = P(V3(.013f, .012f, .16f), .005f, d * R(rotY(-s)) * T(V3(0, .125f, .12f)), hex(0xe01020), PLAIN, 1); sec.emis = V3(.5f, 0, 0); o.push_back(sec);
}
// little figure for the cake: a mini groom or bride
void figure(std::vector<Part>& o, V3 p, V3 suit, V3 skin, V3 hair, bool bride, float tilt = 0, float yaw = 0) {
  Xf x = TR(p, rotY(yaw) * rotZ(tilt));
  if (bride) { Part s = P(V3(.2f, .2f, .2f), .05f, x * T(V3(0, .2f, 0)), suit); s.shape = 1; o.push_back(s); }
  else o.push_back(P(V3(.13f, .2f, .08f), .02f, x * T(V3(0, .2f, 0)), suit * .7f, PLAIN, 2));
  o.push_back(P(V3(.15f, .16f, .09f), .03f, x * T(V3(0, .55f, 0)), suit, PLAIN, 3));
  for (int s = -1; s <= 1; s += 2) o.push_back(P(V3(.06f, .16f, .07f), .02f, x * T(V3(s * .21f, .54f, 0)), suit, PLAIN, 2));
  Part h = P(V3(.12f, .11f, .12f), .04f, x * T(V3(0, .83f, 0)), skin); h.shape = 1; o.push_back(h);
  Part hh = P(V3(.13f, .05f, .13f), .03f, x * T(V3(0, .94f, -.01f)), hair); hh.shape = 1; o.push_back(hh);
  for (int s = -1; s <= 1; s += 2) o.push_back(P(V3(.015f, .025f, .01f), .005f, x * T(V3(s * .045f, .84f, .12f)), hex(0x101010), PLAIN, 1));
}
void hall(Scene& S, float t, bool flash) {
  auto& o = S.parts;
  RoomOpt R; R.floorKind = FLOOR; R.floor = hex(0xb07a48); R.wallKind = PLASTER; R.wallA = hex(0x8a3558); R.ceil = hex(0x4a2438); bool crane = !flash && t >= 22.6f && t < 24.4f; R.frontWall = R.ceiling = !crane;
  addRoom(o, V3(0, 0, 0), 12, 11.5f, 12, R);
  // carpet to the cake
  Part rug = box(V3(0, .03f, -1.5f), V3(1.5f, .03f, 9.5f), hex(0xe8d0c0), CARPET, .02f, 2); o.push_back(rug);
  // drapes behind the cake, flower arch
  for (int k = -4; k <= 4; k++) o.push_back(box(V3(k * .95f, 5.2f, -11.0f), V3(.5f, 5.2f, .3f), k & 1 ? hex(0xfff0e4) : hex(0xf0d4cc), FABRIC, .25f));
  for (int k = 0; k <= 18; k++) { float a = PI * k / 18; V3 c(3.1f * std::cos(a), 5.4f + 3.0f * std::sin(a), -9.7f); o.push_back(ball(c, .42f + .1f * hash1(k), k % 3 == 0 ? hex(0xf05a80) : k % 3 == 1 ? hex(0xffd8e0) : hex(0x4a9a4a))); }
  for (int s = -1; s <= 1; s += 2) for (int k = 0; k < 6; k++) o.push_back(ball(V3(s * 3.1f, .5f + k * .95f, -9.7f), .4f + .1f * hash1(k + s), k % 3 == 0 ? hex(0xffd8e0) : k % 3 == 1 ? hex(0x4a9a4a) : hex(0xf05a80)));
  o.push_back(sign(V3(0, 9.2f, -9.4f), V3(2.7f, .42f, .06f), 0, hex(0xfff4e0), hex(0xb02040), flash ? "JUST MARRIED 2023" : "JUST MARRIED 2026"));
  // string lights
  for (int r = 0; r < 3; r++) for (int k = 0; k <= 12; k++) { float u = k / 12.f; V3 c(-11.5f + 23 * u, 10.6f - 2.2f * std::sin(PI * std::fmod(u * 2, 1.f)), -8.0f + r * 5.5f);
      Part b = ball(c, .17f, hex(0xfff0c0)); b.res = 3; b.emis = V3(1.6f, 1.15f, .55f) * (.85f + .15f * std::sin(t * 2 + k * 1.7f + r)); b.noShadow = true; o.push_back(b); }
  // balloons in the back corners
  const uint32_t bc[] = {0xf05a80, 0xffd040, 0x60c0f0, 0xfff0f0};
  for (int s = -1; s <= 1; s += 2) for (int k = 0; k < 6; k++) o.push_back(ball(V3(s * (8.6f + (k % 3) * .9f), 6.0f + k * .55f + .15f * std::sin(t + k), -10.0f + .5f * (k % 2)), .62f, hex(bc[k % 4])));
  // the cake: three tiers on a table
  o.push_back(cyl(CAKE + V3(0, 1.3f, 0), 1.75f, 1.3f, hex(0xfff4ee), FABRIC, .12f)); o.push_back(cyl(CAKE + V3(0, 2.62f, 0), 1.85f, .05f, hex(0xf4c8d0), FABRIC, .04f));
  const float ty[3] = {3.2f, 4.2f, 5.05f}, tr[3] = {1.35f, 1.0f, .68f}, th[3] = {.55f, .45f, .4f};
  for (int k = 0; k < 3; k++) { o.push_back(cyl(CAKE + V3(0, ty[k], 0), tr[k], th[k], k == 1 ? hex(0xffc8d4) : hex(0xfff6ea), PLAIN, .1f));
    for (int q = 0; q < 16; q++) { float a = q * PI / 8; o.push_back(ball(CAKE + V3(std::sin(a) * tr[k], ty[k] - th[k] + .08f, std::cos(a) * tr[k]), .12f, k == 1 ? hex(0xffffff) : hex(0xf06a88))); } }
  if (!flash) {   // the clue: the new groom on top, the old ones sunk in the icing
    figure(o, CAKE + V3(-.27f, 5.42f, .1f), hex(0xffffff), hex(0xf8d8c4), hex(0xc8481a), true);
    figure(o, CAKE + V3(.27f, 5.42f, .1f), groomL.top, groomL.face.skin, groomL.hair, false);
    figure(o, CAKE + V3(-.45f, 4.42f, .78f), strL.top, strL.face.skin, strL.hair, false, .28f, -.3f);
    figure(o, CAKE + V3(.52f, 3.52f, 1.06f), g2L.top, g2L.face.skin, g2L.hair, false, -.38f, .3f);
    figure(o, CAKE + V3(-.85f, 3.42f, .92f), g3L.top, g3L.face.skin, g3L.hair, false, .5f, -.5f);
  } else { figure(o, CAKE + V3(-.27f, 5.42f, .1f), hex(0xffffff), hex(0xf8d8c4), hex(0xc8481a), true); figure(o, CAKE + V3(.27f, 5.42f, .1f), strAliveL.top, strAliveL.face.skin, strAliveL.hair, false); }
  float cut = flash ? 1.f : prog(t, 25.0f, 25.4f);
  if (cut > 0) o.push_back(P(V3(.22f * cut, .56f, .35f), .02f, TR(CAKE + V3(.15f, 3.2f, 1.03f), M3()), hex(0x8a1c30)));   // red sponge where the slice came out
  // tables
  V3 white = hex(0xfff2ea), grey = hex(0xc4ccd4);
  table(o, T1, flash ? white : grey, !flash); table(o, T2, grey, true); table(o, T3, grey, true); table(o, T4, grey, true); table(o, T5, white, false); table(o, T6, white, false);
  V3 wood = hex(0xc8963c), dull = hex(0x6a5a48);
  chair(o, SEAT_S, 0, dull); chair(o, SEAT_G, yawTo(SEAT_G, T1), wood); chair(o, SEAT_2, yawTo(SEAT_2, T2), dull); chair(o, SEAT_3, yawTo(SEAT_3, T3), dull);
  plate(o, T1 + V3(0, 0, -1.0f), 0); if (flash) nameCard(o, T1 + V3(.75f, 0, .95f), .15f, "GROOM|2020");
  if (!flash) { nameCard(o, T1 + V3(.75f, 0, .8f), .15f, "GROOM|2023"); }
  { V3 d = norm(SEAT_2 - T2); plate(o, T2 + d * 1.0f, 0); nameCard(o, T2 + V3(.45f, 0, .9f), .35f, "GROOM|2020"); }
  { V3 d = norm(SEAT_3 - T3); plate(o, T3 + d * 1.0f, 0); nameCard(o, T3 + V3(-.95f, 0, -.35f), -1.65f, "GROOM|2017"); }
  // the table that waits
  float out = kf(t, {{CHAIR, 0}, {CHAIR + 1.3f, 1}});
  plate(o, T4 + V3(.45f, 0, .75f), 0); nameCard(o, T4 + V3(-.75f, 0, .6f), .05f, flash || t < 30 ? "RESERVED" : "GROOM|2026");
  chair(o, T4 + V3(.8f + .35f * out, 0, 1.75f + 1.15f * out), yawTo(V3(.8f, 0, 1.75f), V3()) + .95f * out, dull);
  // living tables
  plate(o, T5 + V3(-.9f, 0, -.3f), 1); plate(o, T5 + V3(.4f, 0, -.9f), 1); plate(o, T6 + V3(1.0f, 0, .1f), 1); plate(o, T6 + V3(-.9f, 0, .3f), 1);
  chair(o, T5 + V3(-2.1f, 0, -.6f), yawTo(V3(-2.1f, 0, -.6f), V3()), wood); chair(o, T5 + V3(.6f, 0, -2.1f), yawTo(V3(.6f, 0, -2.1f), V3()), wood);
  chair(o, T6 + V3(2.1f, 0, .2f), yawTo(V3(2.1f, 0, .2f), V3()), wood); chair(o, T6 + V3(-2.1f, 0, .5f), yawTo(V3(-2.1f, 0, .5f), V3()), wood);
  // ---- light
  float dim = flash ? 1.f : kf(t, {{FE, .95f}, {FE + .01f, .78f}, {COUGH, .78f}, {COUGH + 2.0f, .5f}}); if (crane) dim = .3f;
  S.hasSpot = true; S.spot.pos = V3(-3.5f, 11.6f, 5.0f); S.spot.dir = norm(V3(.5f, 1, -5.5f) - S.spot.pos); S.spot.cosIn = std::cos(.5f); S.spot.cosOut = std::cos(.85f);
  S.spot.col = V3(1.25f, .98f, .68f) * (flash ? 1.45f : .95f * dim);
  S.points.push_back({V3(0, 8.5f, -4.5f), V3(1.3f, .85f, .5f) * (.75f * dim), .05f});
  S.points.push_back({V3(-7, 8, 5), V3(1.3f, .75f, .5f) * (.65f * dim), .05f}); S.points.push_back({V3(4, 8, 7), V3(1.3f, .75f, .5f) * (.65f * dim), .05f});
  if (!flash) for (V3 c : {SEAT_S, SEAT_2, SEAT_3}) S.points.push_back({c + V3(0, 7.2f, 1.6f), V3(.28f, .8f, 1.35f) * (crane ? 9.0f : 1.25f), crane ? .3f : .10f});
  if (!flash) S.points.push_back({T4 + V3(1.2f, 6.5f, 1.8f), V3(.4f, .85f, 1.3f) * 1.5f * kf(t, {{36.1f, 0}, {CHAIR + .8f, 1}}), .1f});
  if (!flash) S.points.push_back({V3(4.2f, 6.8f, -7.4f), V3(1.1f, .8f, .55f) * .85f, .12f});
  S.hemiSky = flash ? V3(.15f, .11f, .07f) : V3(.10f, .08f, .10f); S.hemiGround = V3(.05f, .03f, .03f); S.fogCol = V3(.05f, .025f, .03f); S.fogDen = .004f; S.beamDen = flash ? .1f : .05f; S.exposure = flash ? .92f : .9f;
  if (flash) { S.lift = V3(.035f, .02f, 0); S.vignette = .9f; S.grain = .045f; }
}

// ---------------------------------------------------------------- the build per frame
void bride(Scene& S, const Look& L, const Pose& p, float sliceA) {
  auto& o = S.parts; Built b = put(S, "bride", L, p);
  M3 y = rotY(p.yaw); for (int k = 0; k < 7; k++) { float r = 1.02f + k * .1f; Part s = P(V3(r, .2f, r * .86f), .08f, TR(p.pos + V3(0, 2.05f - k * .3f, 0), y), k & 1 ? hex(0xf0e8ec) : hex(0xffffff), FABRIC); s.shape = 1; o.push_back(s); }
  Xf tx = torsoXf(p); o.push_back(P(V3(1.02f, .1f, .53f), .05f, tx * T(V3(0, -.85f, 0)), hex(0xe0a830), METAL, 2));
  o.push_back(P(V3(.5f, .06f, .05f), .03f, tx * T(V3(0, .92f, .5f)), hex(0xffffff), PLAIN, 3)); for (int k = -2; k <= 2; k++) o.push_back(P(V3(.07f, .07f, .05f), .05f, tx * T(V3(k * .17f, .82f - .05f * (2 - std::abs(k)), .54f)), hex(0xf8f0e0), PLAIN, 3));
  Part veil = P(V3(.95f, 1.5f, .05f), .04f, b.head * TR(V3(0, -.85f, -.85f), rotX(.1f)), hex(0xffffff), FABRIC, 3); veil.alpha = .5f; veil.noShadow = true; o.push_back(veil);
  { Part tq = P(V3(.72f, .05f, .72f), .02f, b.head * T(V3(0, .72f, -.02f)), hex(0xf0b830), METAL); tq.shape = 1; o.push_back(tq); }
  for (int k = -2; k <= 2; k++) o.push_back(P(V3(.06f, .12f + .05f * (2 - std::abs(k)), .04f), .02f, b.head * TR(V3(.62f * std::sin(k * .35f), .84f, .62f * std::cos(k * .35f) - .02f), rotY(k * .35f)), hex(0xf0b830), METAL, 2));
  if (sliceA > .01f) {   // fork with a slice
    Xf h = b.handR * T(V3(0, -.1f, .1f)); o.push_back(P(V3(.05f, .4f, .05f), .02f, h * T(V3(0, -.2f, .2f)), hex(0xd8dce0), METAL, 2));
    Xf s = h * T(V3(0, -.55f, .2f)); o.push_back(P(V3(.24f, .22f, .2f), .04f, s, hex(0x9a1c34), PLAIN, 3)); o.push_back(P(V3(.25f, .22f, .06f), .03f, s * T(V3(0, 0, .22f)), hex(0xfff6ea), PLAIN, 3));
  }
}
void feed(Pose& bp, Pose& gp, Face& bf, Face& gf, float k, float chew) {   // k: slice at the mouth
  bp.armRp = mixf(-1.2f, -1.72f, k); bp.armRr = -.38f * k; bp.armLp = -.08f; bp.headPitch = -.03f; bf.gazeY = .1f;
  gp.headPitch = -.06f * k; gf.mouthOpen = std::max(.75f * k * (1 - chew), chew * .22f * (.5f + .5f * std::sin(g_time * 15)));
}
Scene build(float t) {
  Scene S; g_time = t; auto& o = S.parts;
  bool flash = t >= FA && t < FE; hall(S, t, flash);
  auto check = [&](Pose& p, Face& f, float k) { p.armLp = mixf(-1.15f, -1.45f, k); p.armLr = mixf(-.1f, -.72f, k); p.headPitch = .36f * k; f.gazeY = -.9f * k; f.gazeX = -.1f * k; p.armRp = -1.15f; p.armRr = -.12f; };
  float br = .03f * std::sin(t * 1.7f);
  // living guests, always
  {
    struct G { const char* n; Look* l; V3 p; V3 c; float s; } gs[] = {{"a1", &a1L, T5 + V3(-2.1f, 0, -.6f), T5, 1}, {"a2", &a2L, T5 + V3(.6f, 0, -2.1f), T5, 2.3f}, {"a3", &a3L, T6 + V3(2.1f, 0, .2f), T6, 3.7f}, {"a4", &a4L, T6 + V3(-2.1f, 0, .5f), T6, 5.1f}};
    for (auto& g : gs) { Look L = *g.l; Pose p; p.pos = g.p; p.sit = 1; p.yaw = yawTo(g.p, g.c); float e = .5f + .5f * std::sin(t * 1.6f + g.s); p.armRp = -1.1f - .9f * e; p.armRr = -.35f * e; p.armLp = -1.15f; p.headPitch = .12f * (1 - e); p.headYaw = .4f * std::sin(t * .7f + g.s);
      L.face.mouthOpen = .25f * e * (std::sin(t * 9 + g.s) > 0); blinkFace(L.face, t, g.s); put(S, g.n, L, p); }
  }
  if (flash) {
    // 2023: he sits in the groom's chair, warm and alive; the pale groom of 2020 sits in his
    bool atCake = t >= FB; float k = kf(t, {{FB, .3f}, {FB + .9f, 1}}), chew = prog(t, FB + 1.3f, FB + 1.6f);
    Look A = strAliveL, G = g2L, Bl = brideL; Pose ap, gp, bp;
    gp.pos = SEAT_S; gp.sit = 1; check(gp, G.face, atCake ? kf(t, {{FB + .5f, 0}, {FB + 1.1f, 1}}) : kf(t, {{12.4f, 1}, {13.0f, 0}})); if (!atCake) { gp.headYaw = kf(t, {{12.4f, 0}, {13.0f, -.5f}}); G.face.mouthOpen = t > 13.2f ? .28f * std::max(0.f, std::sin(t * 12)) : 0; }
    G.face.lidBot = .14f; blinkFace(G.face, t, 4); Built bg = put(S, "g2", G, gp); watch(o, bg, t); rose(o, gp, true);
    A.face.browRaise = .5f; A.face.browAngle = -.15f; A.face.mouthCurve = -.1f;
    bp.pos = BR; bp.yaw = PI / 2;
    if (!atCake) { ap.pos = SEAT_G; ap.sit = 1; ap.yaw = yawTo(SEAT_G, T1); ap.headYaw = kf(t, {{FA, .55f}, {14.0f, .55f}, {14.4f, .9f}}); ap.armLp = -1.15f; ap.armRp = -1.2f - .25f * std::sin(t * 3); ap.headRoll = .06f * std::sin(t * 2.2f); ap.lean = -.08f; bp.yaw = .5f; bp.headYaw = .3f; }
    else { ap.pos = GR; ap.yaw = -PI / 2; feed(bp, ap, Bl.face, A.face, k, chew); }
    blinkFace(A.face, t, 2); blinkFace(Bl.face, t, 8); Bl.face.lidTop = .25f; put(S, "groomOld", A, ap); rose(o, ap, false); bride(S, Bl, bp, atCake && chew < .5f ? 1 : 0);
    return S;
  }
  // ---------------- the three who wait
  float all = kf(t, {{22.7f, 0}, {23.2f, 1}, {24.6f, 1}});
  {
    Look L = strL; Pose p; p.pos = SEAT_S; p.sit = 1; p.lean = br;
    float w = kf(t, {{0, 1}, {4.1f, 1}, {4.6f, 0}, {17.6f, 0}, {18.2f, 1}, {28.5f, 1}, {29.3f, 1}, {30.8f, 1}, {31.0f, .35f}, {31.8f, 0}}); check(p, L.face, w);
    if (t < 1.7f) p.headPitch = kf(t, {{0, .36f}, {1.1f, .36f}, {1.7f, .1f}});
    if (t > 1.2f && t < 2.0f) L.face.gazeY = 0;
    p.headYaw = kf(t, {{4.3f, 0}, {4.8f, -.62f}, {7.4f, -.5f}, {7.6f, -.9f}, {8.8f, -.9f}, {9.3f, -.62f}, {17.5f, -.62f}, {18.0f, 0}, {31.0f, 0}, {31.7f, -.15f}});
    L.face.gazeX = t > 4.3f && t < 17 ? -.4f : L.face.gazeX; L.face.browRaise = kf(t, {{10.7f, 0}, {10.9f, -.3f}, {28.8f, 0}, {31.0f, .4f}});
    L.face.browAngle = .35f + .4f * prog(t, 14, 15); L.face.mouthOpen = talk("L2 L4 L5 L6 L7 L8", t) * .75f;
    if (t > 28.5f && t < 30.9f) { L.face.gazeY = -.3f; p.headPitch = .1f; } if (t > 30.9f) { L.face.eyeScale = 1.04f; L.face.gazeX = 0; }
    p.headPitch += speaking("L2 L4", t) ? .04f * std::sin(t * 5) : 0; blinkFace(L.face, t, 3);
    Built b = put(S, "str", L, p); watch(o, b, t); rose(o, p, true);
  }
  for (int i = 0; i < 2; i++) {
    Look L = i ? g3L : g2L; Pose p; p.pos = i ? SEAT_3 : SEAT_2; p.sit = 1; p.yaw = yawTo(p.pos, i ? T3 : T2); p.lean = br;
    float a = i ? 21.2f : 19.8f; float w = std::max(all, kf(t, {{a, i ? 0.f : 0.f}, {a + .4f, 1}, {22.6f, 1}, {22.7f, 0}})); check(p, L.face, w);
    if (!i) p.headYaw = kf(t, {{18.7f, .3f}, {19.7f, -.35f}, {20.0f, 0}});   // follows the tray that never stops
    if (i) p.headYaw = kf(t, {{20.9f, .35f}, {21.3f, 0}});
    if (t > 33) { p.headPitch = 0; p.headYaw = i ? .3f : -.3f; } blinkFace(L.face, t, 12 + i); Built b = put(S, i ? "g3" : "g2", L, p); watch(o, b, t); rose(o, p, true);
  }
  // ---------------- the waiter carries food past the pale men
  {
    Look L = waiterL; Pose p; V3 a(-10.2f, 0, -8.0f), b(-2.6f, 0, -8.0f); float k = prog(t, 18.5f, 21.3f); if (t < 17) { a = V3(-9, 0, .6f); b = V3(-4.2f, 0, .4f); k = prog(t, 1.6f, 4.6f); } if (t > 20.9f) { a = V3(11.0f, 0, -1.6f); b = V3(11.0f, 0, 7.0f); k = prog(t, 20.7f, 24.0f); }
    p.pos = mix3(a, b, k); p.yaw = yawTo(a, b); float st = (k > 0 && k < 1) ? std::sin(t * 8.3f) * .55f : 0; p.legLp = st; p.legRp = -st; p.armRp = -1.5f; p.armRr = -.35f; p.armLp = -1.5f; p.armLr = -.35f; L.face.browRaise = .2f; L.face.mouthCurve = -.1f; blinkFace(L.face, t, 6);
    put(S, "waiter", L, p); Xf tr = torsoXf(p) * T(V3(0, .75f, 1.9f)); Part ty = P(V3(1.0f, .05f, 1.0f), .03f, tr * T(V3(0, .55f, 0)), hex(0xd0d4d8), METAL); ty.shape = 1; o.push_back(ty);
    for (int q = 0; q < 3; q++) { V3 c(.5f * std::sin(q * 2.1f), .72f, .5f * std::cos(q * 2.1f)); Part pl = P(V3(.38f, .04f, .38f), .02f, tr * T(c), hex(0xffffff)); pl.shape = 1; o.push_back(pl); o.push_back(P(V3(.22f, .16f, .22f), .14f, tr * T(c + V3(0, .16f, 0)), q ? hex(0xc05a20) : hex(0xf0c040), PLAIN, 5)); }
  }
  // ---------------- the groom
  Pose gp, bp; Look G = groomL, Bl = brideL; float pale = kf(t, {{COUGH - .6f, 0}, {COUGH + 1.9f, 1}});
  float fk = kf(t, {{26.0f, 0}, {FEED, 1}, {28.7f, 1}}), chew = prog(t, 28.0f, 28.3f);
  {
    V3 stand0(1.5f, 0, -4.7f), stop(2.5f, 0, -4.6f); float w = prog(t, 2.5f, 4.2f), sit = kf(t, {{SITS, 0}, {SITS + .7f, 1}, {BACK0, 1}, {BACK0 + .4f, 0}}), back = prog(t, BACK0 + .4f, BACK1);
    gp.pos = mix3(stand0, stop, smooth(w)); gp.pos = mix3(gp.pos, SEAT_G, sit); if (t > BACK0 + .3f) gp.pos = mix3(SEAT_G, GR, smooth(back)); gp.sit = sit;
    gp.yaw = w <= 0 ? .75f : w < 1 ? yawTo(stand0, stop) : yawTo(SEAT_G, T1) + (1 - sit) * .75f; if (t > BACK0 + .3f) gp.yaw = back < 1 ? yawTo(SEAT_G, GR) : -PI / 2; if (t > 24.3f && t < 25.95f) gp.pos.x = 2.9f;
    float st = (w > 0 && w < 1) || (back > 0 && back < 1) ? std::sin(t * 9) * .55f : 0; gp.legLp = st; gp.legRp = -st; gp.armLp = -st * .8f; gp.armRp = st * .8f;
    float talkG = speaking("L1", t) ? 1.f : 0.f;
    if (t < 2.5f) gp.headYaw = .5f;
    if (t > 4.2f && t < SITS + .3f) { gp.armRp = -.5f - .5f * talkG; gp.armRr = .1f; gp.headYaw = .25f; gp.headPitch = .22f; }
    if (t > SITS + .3f && t < BACK0) { gp.armLp = -1.15f; gp.armRp = -1.15f - (speaking("L3", t, .1f) ? .3f : 0); gp.headYaw = .3f; }
    if (t > 17.5f && t < BACK0) gp.headYaw = kf(t, {{17.4f, .5f}, {17.9f, -1.1f}, {18.4f, -.6f}});
    G.face.browRaise = kf(t, {{4.2f, .1f}, {4.6f, .6f}, {9.2f, .7f}, {17.4f, .2f}}); G.face.browAngle = t < 9 ? -.15f : t < 17.4f ? .1f : .8f; G.face.mouthCurve = t > 17 ? -.6f : -.25f;
    if (t > 7.6f && t < 9.4f) { G.face.eyeScale = 1.06f; }
    if (t > 17.5f && t < BACK0) { G.face.eyeScale = 1.16f; G.face.gazeX = kf(t, {{17.5f, -.8f}, {18.1f, .8f}}); G.face.tremble = .4f; }
    G.face.mouthOpen = talk("L1 L3", t) * .8f;
    if (t > BACK1) { feed(bp, gp, Bl.face, G.face, fk, chew); G.face.browAngle = .5f; }
    if (t > 29.8f && t < COUGH) { G.face.eyeScale = kf(t, {{29.9f, 1.0f}, {30.4f, 1.18f}}); G.face.mouthOpen = t < 30.3f ? G.face.mouthOpen : .08f; G.face.tremble = .8f; gp.headYaw = .35f * prog(t, 30, 30.4f); gp.armRp = -.9f * prog(t, 30.2f, 30.9f); gp.armRr = -.4f; }
    if (t >= COUGH) {
      float c = .5f + .5f * std::sin(t * 13), kn = kf(t, {{33.2f, 0}, {34.1f, 1}}), dn = kf(t, {{35.6f, 0}, {36.2f, 1}}); gp.kneel = kn; gp.lean = .18f + .16f * c + .25f * kn + .4f * dn; gp.armRp = -1.6f - .1f * c; gp.armRr = -.95f; gp.armLp = -.7f - .4f * c; gp.armLr = .15f;
      gp.headPitch = .12f * c - gp.lean * .85f + .5f * dn; gp.yaw = mixf(-PI / 2, -.45f, prog(t, 32.2f, 32.7f)); gp.pos = GR + V3(.1f, 0, .4f * kn); G.face.eyeScale = 1.185f; G.face.mouthOpen = .35f + .5f * c; G.face.browAngle = 1; G.face.browRaise = .5f; G.face.tremble = 1; }
    G.face.skin = mix3(G.face.skin, hex(0xb0b8bc), pale * .92f); G.top = mix3(G.top, hex(0x6c7c88), pale * .7f); if (pale > .8f) G.face.lidBot = .12f;
    if (t < 29) blinkFace(G.face, t, 2); put(S, "groom", G, gp); rose(o, gp, pale > .7f);
  }
  // ---------------- the bride: by the cake, the knife, the fork, the look
  {
    bp.pos = BR; bool feedT = t > 25.9f; bp.yaw = feedT ? PI / 2 : t < 4.3f ? .6f : .35f;
    if (t > 7.2f && t < 9.6f) { bp.yaw = .75f; bp.headYaw = .25f; }   // she already looks over
    float cutK = kf(t, {{24.3f, 0}, {24.9f, 1}, {25.6f, 1}, {25.9f, 0}});
    if (!feedT) { bp.armLp = -.25f; bp.armRp = -.35f + .1f * std::sin(t * 1.3f); }
    if (t > 24.2f && !feedT) { bp.pos = V3(-2.35f, 0, -5.75f); bp.yaw = 2.35f; bp.armLp = -1.45f + .4f * cutK; bp.armLr = 0; bp.armRp = -.3f; bp.headPitch = .15f; }
    if (t >= 28.6f) { bp.armRp = mixf(-1.72f, -.4f, prog(t, 28.6f, 29.4f)); bp.armRr = 0; bp.headPitch = .1f * prog(t, 33, 34); }
    Bl.face.lidTop = .28f; Bl.face.browRaise = .25f; Bl.face.browAngle = -.25f; Bl.face.mouthCurve = -.15f;
    if (t > 34.4f) { float k = kf(t, {{34.6f, 0}, {35.2f, 1}}); bp.headYaw = -1.25f * k; bp.yaw = mixf(PI / 2, .35f + .9f, k); bp.headYaw = -1.1f * k; bp.headPitch = 0; Bl.face.gazeX = .1f; Bl.face.lidTop = .22f; Bl.face.browAngle = -.55f * k; Bl.face.mouthCurve = -.05f; bp.armRp = -.3f; }
    if (t < 34.6f) blinkFace(Bl.face, t, 8);
    bride(S, Bl, bp, feedT && chew < .5f ? 1 : 0);
    if (t > 24.2f && !feedT) { Built b = BUILT["bride"]; Xf h = b.handL; o.push_back(P(V3(.07f, .22f, .07f), .03f, h * T(V3(0, -.12f, .1f)), hex(0xe0a830), METAL, 2)); o.push_back(P(V3(.03f, .55f, .13f), .02f, h * T(V3(0, -.85f, .1f)), hex(0xe8ecf0), METAL, 2)); }
  }
  return S;
}
