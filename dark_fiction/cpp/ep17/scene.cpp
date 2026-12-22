// EP 17 — LUCKIEST MAN. Every accident misses him. In every crowd stands the same grey man. Tonight the loan is due.
#include "meta.hpp"
#include "lines.hpp"
#include "../episode.hpp"

const V3 SX(0, 0, 0), SH(60, 0, 0), AX(120, 0, 0), RX(180, 0, 0), HX(240, 0, 0), HO(300, 0, 0);
const float T_SHOP = 4.7f, JACK = 5.7f, T_AIR = 7.0f, NEWS = 9.2f, T_ROAD = 10.1f, HIT = 11.0f, OUT = 11.4f, T_SHOUT = 13.0f, T_HOME = 15.5f, LAMP = 17.35f;
const float PHOTO = 21.0f, HOSP = 22.4f, HOSPE = 24.9f, FL0 = 27.2f, FL1 = 28.6f, SW0 = 28.9f, SW1 = 31.2f, RING = 31.6f, ANSW = 32.8f, FACE = 34.8f, MIR = 35.6f;
const V3 LK(238.7f, 0, .4f), TW(241.3f, 0, .4f), CHAIR(243.6f, 0, -3.2f);
Look lukeL, greyL, c1L, c2L, c3L, c4L;

Part cyl(V3 c, float r, float h, V3 col, int kind = PLAIN, float e = .04f) { Part p = P(V3(r, h, r), e, T(c), col, kind); p.shape = 1; return p; }
Part cylX(Xf x, float r, float h, V3 col, int kind = PLAIN, float e = .04f) { Part p = P(V3(r, h, r), e, x, col, kind); p.shape = 1; return p; }
Part ball(V3 c, float r, V3 col, int res = 5) { return P(V3(r, r, r), r * .98f, T(c), col, PLAIN, res); }
Look blend(float k) {   // 0 = Luke in colour, 1 = grey
  Look L = lukeL; auto m = [&](V3& a, V3 b) { a = mix3(a, b, k); }; m(L.face.skin, greyL.face.skin); m(L.hair, greyL.hair); m(L.top, greyL.top); m(L.top2, greyL.top2); m(L.legs, greyL.legs); m(L.shoes, greyL.shoes); m(L.face.brow, greyL.face.brow);
  L.face.blush = .35f * (1 - k); L.face.lidBot = .12f * k; return L;
}
float evTime(float t) { if (t < FL0 || t >= FL1) return t; const float e[4] = {3.4f, 6.4f, 8.7f, 12.4f}; int i = std::min(3, (int)((t - FL0) / .35f)); return e[i] + std::fmod(t - FL0, .35f); }

void setup() {
  // LUKE: honey skin, spiky ginger hair, clover-green jacket with a yellow stripe, white trainers
  lukeL.face.skin = hex(0xf0a468); lukeL.hairStyle = H_SPIKY; lukeL.hair = hex(0xe0561a); lukeL.face.brow = hex(0x9a3a10); lukeL.top = hex(0x18a84c); lukeL.top2 = hex(0xffd020); lukeL.pattern = 3; lukeL.legs = hex(0x2c4a8a); lukeL.shoes = hex(0xf4f4f4);
  // the grey man: the same face with everything drained out of it
  greyL = lukeL; greyL.face.skin = hex(0xb4b8bc); greyL.hair = hex(0x8c8e90); greyL.face.brow = hex(0x505254); greyL.top = hex(0x5c6064); greyL.top2 = hex(0x84888c); greyL.legs = hex(0x44484c); greyL.shoes = hex(0x707478);
  // bystanders
  c1L.face.skin = hex(0x7a4628); c1L.face.female = true; c1L.face.lipCol = hex(0xe04060); c1L.hairStyle = H_PONY; c1L.hair = hex(0x1a100c); c1L.hatCol2 = hex(0xff60a0); c1L.top = hex(0xff7a1c); c1L.top2 = hex(0xffffff); c1L.pattern = 2; c1L.legs = hex(0x6a2a8a); c1L.shoes = hex(0xf0f0f0);
  c2L.face.skin = hex(0xd8986a); c2L.hairStyle = H_BUZZ; c2L.hair = hex(0x181210); c2L.beard = B_FULL; c2L.beardCol = hex(0x181210); c2L.top = hex(0x20b4c8); c2L.top2 = hex(0xf8f0d0); c2L.pattern = 1; c2L.legs = hex(0x5a4028);
  c3L.face.skin = hex(0xf2cc90); c3L.hairStyle = H_BOBCUT; c3L.hair = hex(0x201820); c3L.face.female = true; c3L.face.lipCol = hex(0xc83048); c3L.face.glasses = true; c3L.face.glassCol = hex(0xd02040); c3L.top = hex(0xf0d030); c3L.top2 = hex(0xe05020); c3L.pattern = 7; c3L.legs = hex(0x303848);
  c4L.face.skin = hex(0xf6d2bc); c4L.hairStyle = H_BUN; c4L.hair = hex(0xf0cc60); c4L.face.female = true; c4L.face.lipCol = hex(0xd01838); c4L.top = hex(0x2038a0); c4L.top2 = hex(0xf0f0f0); c4L.pattern = 4; c4L.legs = hex(0x2038a0);

  auto B = [](const char* n) { return BUILT[n]; };
  // ---- HOOK: he bends for a coin, the bullet passes where his head was
  shot(0, 1.62f, [=](float t) { float p = prog(t, 0, 1.6f); return lookCam(lerpV(V3(1.5f, 3.8f, 9.6f), V3(1.7f, 3.9f, 8.4f), p), lerpV(V3(.5f, 3.0f, 0), V3(1.0f, 3.5f, 0), p), 50); });
  shot(1.62f, 2.4f, [=](float t) { float p = prog(t, 1.62f, 2.4f); return lookCam(lerpV(V3(3.6f, 5.0f, 3.9f), V3(3.9f, 5.0f, 3.5f), p), V3(6.5f, 4.55f, .5f), 46); });
  // L1: he holds up the coin; behind him somebody grey
  shot(2.4f, T_SHOP, [=](float t) { float p = prog(t, 2.4f, T_SHOP); return lookCam(lerpV(V3(-2.7f, 5.2f, 7.2f), V3(-2.6f, 5.1f, 6.5f), p), V3(-.4f, 4.0f, 0), 54); });
  // the numbers match
  shot(T_SHOP, JACK, [=](float t) { float p = prog(t, T_SHOP, JACK); return lookCam(SH + lerpV(V3(1.2f, 5.3f, 6.4f), V3(1.1f, 5.3f, 5.6f), p), SH + V3(.3f, 5.5f, -1.5f), 52); });
  // jackpot
  shot(JACK, T_AIR, [=](float t) { float p = prog(t, JACK, T_AIR); return lookCam(SH + lerpV(V3(-.2f, 4.9f, -5.6f), V3(.0f, 5.0f, -4.9f), p), SH + V3(.25f, 4.2f, 2.2f), 56); });
  // the gate is closed
  shot(T_AIR, 8.0f, [=](float t) { float p = prog(t, T_AIR, 8.0f); return lookCam(AX + lerpV(V3(1.4f, 5.8f, 9.4f), V3(1.2f, 5.6f, 8.6f), p), AX + V3(.3f, 4.2f, -3.0f), 56); });
  shot(8.0f, NEWS, [=](float t) { float p = prog(t, 8.0f, NEWS); return lookCam(AX + lerpV(V3(-2.0f, 5.6f, 5.4f), V3(-1.9f, 5.5f, 4.6f), p), AX + V3(.6f, 5.0f, -5.0f), 56); });
  shot(NEWS, T_ROAD, [=](float t) { float p = prog(t, NEWS, T_ROAD); return lookCam(AX + lerpV(V3(1.0f, 4.7f, 4.7f), V3(.9f, 4.7f, 4.1f), p), AX + V3(.68f, 5.35f, -2.0f), 62); });
  // the car
  shot(T_ROAD, OUT, [=](float t) { float sh = t > HIT ? .22f * std::exp(-6 * (t - HIT)) : 0; V3 j(sh * std::sin(t * 90), sh * std::cos(t * 77), 0);
    return lookCam(RX + V3(std::min(-17 + 17.6f * prog(t, T_ROAD - .15f, HIT) + 6.0f, 6.0f), 4.3f, 8.6f) + j, RX + V3(std::min(-17 + 17.6f * prog(t, T_ROAD - .15f, HIT) + 1.6f, 2.0f), 2.8f, 0) + j, 60); });
  // not a scratch
  shot(OUT, T_SHOUT, [=](float t) { float p = prog(t, OUT, T_SHOUT); return lookCam(RX + lerpV(V3(-.6f, 5.0f, 11.6f), V3(-.6f, 4.8f, 10.0f), p), RX + V3(-.4f, 3.4f, 0), 52); });
  // L2: who loves me this much?
  shot(T_SHOUT, T_HOME, [=](float t) { float p = prog(t, T_SHOUT, T_HOME); return lookCam(RX + lerpV(V3(1.9f, 8.6f, 9.0f), V3(2.4f, 10.4f, 9.6f), p), RX + V3(-.7f, 3.5f, 1.2f), 48); });
  // home, dark: someone sits in his chair
  shot(T_HOME, 17.3f, [=](float t) { float p = prog(t, T_HOME, 17.3f); return lookCam(HX + lerpV(V3(-4.0f, 6.4f, 6.9f), V3(-3.3f, 6.0f, 6.3f), p), HX + V3(1.3f, 3.0f, -1.9f), 56); });
  // L3 L4
  shot(17.3f, 18.45f, [=](float t) { Built w = B("twin"); return faceCam(w, mixf(5.4f, 4.7f, prog(t, 17.3f, 18.45f)), -.5f, .25f, 48, .9f); });
  shot(18.45f, 19.6f, [=](float t) { Built l = B("luke"); float p = prog(t, 18.45f, 19.6f); return lookCam(l.headPos + V3(mixf(3.2f, 2.8f, p), .1f, -1.7f), l.headPos - V3(0, .4f, 0), 46); });
  // L5: the two of them, the same face
  shot(19.6f, PHOTO, [=](float t) { float p = prog(t, 19.6f, PHOTO); return lookCam(lerpV(V3(240.2f, 5.2f, 8.0f), V3(240.1f, 5.0f, 7.0f), p), V3(240, 3.7f, 0), 56); });
  shot(PHOTO, HOSP, [=](float t) { V3 c = BUILT["photo"].headPos; float p = prog(t, PHOTO, HOSP); return lookCam(c + V3(.1f, .25f, mixf(4.1f, 3.5f, p)), c - V3(0, .05f, 0), 46); });
  // the hospital: two babies, one incubator
  shot(HOSP, HOSPE, [=](float t) { float p = prog(t, HOSP, HOSPE); return lookCam(HO + lerpV(V3(1.6f, 7.6f, 7.0f), V3(.6f, 6.9f, 5.2f), p), HO + V3(0, 3.3f, -.1f), 50); });
  // L6
  shot(HOSPE, 26.15f, [=](float t) { Built l = B("luke"); float p = prog(t, HOSPE, 26.15f); return lookCam(l.headPos + V3(mixf(3.0f, 2.7f, p), .15f, 1.5f), l.headPos - V3(0, .35f, 0), 44); });
  // L7
  shot(26.15f, FL0, [=](float t) { Built w = B("twin"); float p = prog(t, 26.15f, FL0); return lookCam(w.headPos + V3(-mixf(3.0f, 2.6f, p), .1f, 1.4f), w.headPos - V3(0, .35f, 0), 44); });
  // he was there every time
  shot(FL0, FL1, [=](float t) { Built w = B("twin"); float p = std::fmod(t - FL0, .35f) / .35f; V3 f = fwdOf(w); return lookCam(w.headPos + f * mixf(3.0f, 2.5f, p) + V3(.2f, .12f, 0), w.headPos - V3(0, .1f, 0), 64); });
  // the colour changes owner
  shot(FL1, RING, [=](float t) { float p = prog(t, FL1, RING); return lookCam(lerpV(V3(239.9f, 5.1f, 7.4f), V3(240.0f, 4.8f, 6.3f), p), V3(240, 3.75f, 0), 55); });
  // BABE is calling
  shot(RING, ANSW, [=](float t) { V3 c = BUILT["phone"].headPos; float p = prog(t, RING, ANSW); return lookCam(c + V3(-.2f, .35f, mixf(3.0f, 2.5f, p)), c + V3(0, -.1f, 0), 46); });
  // L8 in Luke's voice
  shot(ANSW, FACE, [=](float t) { Built w = B("twin"); float p = prog(t, ANSW, FACE); return lookCam(V3(mixf(240.5f, 240.6f, p), 5.0f, mixf(6.6f, 5.9f, p)), V3(240.5f, 4.0f, 0), 52); });
  // the mirror
  shot(FACE, MIR, [=](float t) { Built l = B("luke"); float p = prog(t, FACE, MIR); return lookCam(l.headPos + V3(-.35f, .1f, -mixf(2.5f, 2.25f, p)), l.headPos - V3(0, .25f, 0), 48); });
  shot(MIR, END, [=](float t) { float p = prog(t, MIR, 37.7f); return lookCam(HX + lerpV(V3(3.0f, 5.3f, 2.4f), V3(2.7f, 5.0f, 1.2f), p), HX + V3(.75f, 4.0f, -7.0f), 50); });
}

// ---------------------------------------------------------------- shared props
bool g_flash = false;
void motes(Scene& S, V3 a, V3 b, float t, int n, float amt, float arc = 1.0f) {
  if (g_flash) return;   // luck: gold sparks that travel from a to b
  for (int i = 0; i < n; i++) { float u = std::fmod(hash1(i * 3.7f) + t * (.35f + .25f * hash1(i * 5.1f)), 1.f); V3 c = mix3(a, b, u); float s = std::sin(PI * u); c += V3(.35f * std::sin(i * 2.4f + t * 2) * s, arc * s * (.5f + hash1(i * 1.9f)), .35f * std::cos(i * 1.7f + t * 1.6f) * s);
    Part p = ball(c, (.04f + .045f * hash1(i * 9.f)) * (.3f + .7f * s) * amt + .005f, hex(0xffd040), 2); p.emis = V3(2.4f, 1.6f, .35f) * amt; p.noShadow = true; p.noReflect = true; S.parts.push_back(p); }
}
void sun(Scene& S, V3 c, V3 col, V3 from) { S.hasSpot = true; S.spot.pos = c + from; S.spot.dir = norm(c + V3(0, 1, 0) - S.spot.pos); S.spot.cosIn = std::cos(.5f); S.spot.cosOut = std::cos(.72f); S.spot.col = col; S.beamDen = 0; }
void sky(std::vector<Part>& o, V3 c, float z, V3 lo, V3 hi) { Part p = box(c + V3(0, 0, z), V3(60, 30, .1f), lo, SKY, .01f, 1); p.col2 = hi; p.noShadow = true; o.push_back(p); }
Built person(Scene& S, const char* n, Look L, V3 pos, float yaw, float t, float seed, bool shock) {
  Pose p; p.pos = pos; p.yaw = yaw; p.lean = .03f * std::sin(t * 1.7f + seed); p.headYaw = .15f * std::sin(t * .9f + seed); L.face.mouthCurve = -.15f; blinkFace(L.face, t, seed);
  if (shock) { L.face.lidTop = 0; L.face.eyeScale = 1.17f; L.face.browAngle = .6f; L.face.mouthOpen = .5f; p.armRp = -1.5f; p.armRr = -.75f; } else { p.armLp = .1f * std::sin(t * 1.5f + seed); p.armRp = -p.armLp; }
  return put(S, n, L, p);
}
void grey(Scene& S, V3 pos, V3 look, float t, bool sit = false) {   // always still, always watching
  Look L = greyL; Pose p; p.pos = pos; p.yaw = yawTo(pos, look); p.sit = sit; if (sit) p.armLp = p.armRp = -.75f; L.face.lidTop = .3f; L.face.lidBot = .12f; L.face.browAngle = .4f; L.face.mouthCurve = -.45f; put(S, "twin", L, p);
  V3 f(std::sin(p.yaw), 0, std::cos(p.yaw)); S.points.push_back({pos + V3(0, 6.0f, 0) + f * 2.2f, V3(.55f, .8f, 1.1f) * .7f, .2f});
}
void cafeSign(std::vector<Part>& o, float t) {
  Part s = sign(V3(6.6f, 4.55f, .5f), V3(1.35f, 1.15f, .08f), -.75f, hex(0xd82838), hex(0xffe860), "LUCKY|BURGER"); o.push_back(box(V3(6.6f, 1.7f, .45f), V3(.12f, 1.75f, .12f), hex(0x404850), METAL)); o.push_back(s);
  if (t > 1.42f) { Xf x = s.xf * TR(V3(-.35f, -.27f, .09f), rotX(PI / 2)); o.push_back(cylX(x, .17f, .02f, hex(0x0a0a0a))); for (int k = 0; k < 7; k++) o.push_back(P(V3(.02f, .16f + .1f * hash1(k), .01f), .004f, s.xf * TR(V3(-.35f, -.27f, .09f), rotZ(k * .9f)) * T(V3(0, .26f, 0)), hex(0x201010), PLAIN, 1));
    float a = t - 1.42f; if (a < .5f) for (int k = 0; k < 10; k++) { V3 v(-(1 + 2 * hash1(k)), 2.5f * hash1(k * 2.f) - .6f, 2.4f * (hash1(k * 3.f) - .2f)); Part q = ball(s.xf * V3(-.35f, -.27f, .1f) + v * a + V3(0, -3 * a * a, 0), .06f, hex(0xffc040), 2); q.emis = V3(3, 1.8f, .5f) * (1 - a * 2); q.noShadow = true; o.push_back(q); } }
}

// ---------------------------------------------------------------- 1: the street
void street(Scene& S, float t) {
  auto& o = S.parts; sky(o, V3(0, 6, 0), -30, hex(0xbfe4ff), hex(0x4a9ae8));
  o.push_back(box(V3(0, -.2f, -1.5f), V3(26, .2f, 5.5f), hex(0xc8c0b4), CONCRETE, .02f, 1)); Part r = box(V3(0, -.35f, 14), V3(26, .2f, 10), hex(0x4a4e56), ASPHALT, .02f, 1); o.push_back(r);
  o.push_back(box(V3(0, 6, -7.2f), V3(26, 6.2f, .3f), hex(0xc8683c), BRICK, .02f, 1)); o.back().col2 = hex(0xe8d8c0);
  for (int k = -3; k <= 3; k++) { V3 c(k * 5.2f + .8f, 3.6f, -6.8f); o.push_back(box(c, V3(1.7f, 2.1f, .12f), hex(0xfff4e0))); Part g = box(c + V3(0, 0, .1f), V3(1.5f, 1.9f, .05f), hex(0x4a7a90)); g.spec = .9f; g.shin = 90; o.push_back(g);
    for (int q = 0; q < 4; q++) o.push_back(P(V3(.45f, .08f, .8f), .04f, TR(c + V3(-1.35f + q * .9f, 2.5f, .9f), rotX(.45f)), q & 1 ? hex(0xffffff) : k & 1 ? hex(0xe83a50) : hex(0x2080d0), FABRIC, 2)); }
  for (int k = -1; k <= 1; k += 2) { V3 c(k * 6.4f - 1.0f, 0, -5.2f); o.push_back(box(c + V3(0, .5f, 0), V3(.7f, .5f, .7f), hex(0x8a5230), WOOD)); o.push_back(ball(c + V3(0, 1.9f, 0), 1.0f, hex(0x3aa040))); }
  cafeSign(o, t);
  // Luke
  float bk = kf(t, {{.0f, .55f}, {.4f, 1}, {1.5f, 1}, {2.1f, 0}}); Look L = lukeL; Pose p; p.pos = V3(-.6f, 0, .3f); p.yaw = kf(t, {{1.5f, PI / 2}, {2.2f, -.15f}}); p.lean = 1.14f * bk; p.legLp = -.25f * bk; p.legRp = .2f * bk; p.armRp = -1.35f * bk; p.armLp = .5f * bk; p.headPitch = .1f * bk;
  L.face.gazeY = -.4f * bk; L.face.mouthCurve = 0; L.face.browRaise = .3f;
  if (t > 2.2f) { float u = kf(t, {{2.3f, 0}, {2.8f, 1}}); p.armRp = -2.35f * u; p.armRr = -.12f; p.headPitch = -.08f - .06f * std::sin(t * 12) * speaking("L1", t); L.face.browRaise = .7f; L.face.browAngle = .1f; L.face.mouthOpen = std::max(talk("L1", t), t < 3.2f ? .35f + .3f * std::sin(t * 20) : 0.f); p.headYaw = .12f * std::sin(t * 2); }
  blinkFace(L.face, t, 1); Built b = put(S, "luke", L, p);
  { V3 c = t < .3f ? V3(2.0f, .1f, .8f) : t < 1.6f ? b.handR * V3(0, -.12f, .1f) : b.handR * V3(0, -.3f, 0); Xf x = TR(c, rotY(t > 2 ? p.yaw + .3f * std::sin(t * 4) : .2f) * rotX(PI / 2)); Part q = cylX(x, .3f, .05f, hex(0xffcc30), METAL, .03f); q.emis = V3(.5f, .35f, .05f); o.push_back(q); }
  // the bullet, slowed down
  float bt = prog(t, .62f, 1.42f); if (t > .62f && t < 1.42f) { V3 c(-6.0f + 12.0f * bt, 4.28f, .5f); Part q = cylX(TR(c, rotZ(PI / 2)), .17f, .36f, hex(0xe8a83c), METAL, .08f); q.emis = V3(.5f, .3f, .08f); o.push_back(q); o.push_back(P(V3(.26f, .15f, .15f), .14f, T(c + V3(.4f, 0, 0)), hex(0xb87830), METAL, 4));
    for (int k = 0; k < 5; k++) { Part r2 = cylX(TR(c - V3(.7f + k * .55f, 0, 0), rotZ(PI / 2)), .16f + k * .05f, .02f, hex(0xffffff)); r2.alpha = .5f - k * .09f; r2.emis = V3(.4f, .4f, .4f); r2.noShadow = true; o.push_back(r2); } Part tr = P(V3(1.8f, .03f, .03f), .02f, T(c - V3(2.1f, 0, 0)), hex(0xffffff)); tr.alpha = .5f; tr.emis = V3(.7f, .7f, .7f); tr.noShadow = true; o.push_back(tr); }
  person(S, "c1", c1L, V3(3.0f - .15f * t, 0, -3.3f), t > 1.2f ? -.6f : -1.4f, t, 3, t > 1.4f); person(S, "c2", c2L, V3(-3.5f + .1f * t, 0, -3.8f), t > 1.2f ? .7f : 1.4f, t, 4, t > 1.4f);
  V3 g(-1.35f, 0, -4.0f); grey(S, g, p.pos + V3(.4f, 0, 0), t); motes(S, g + V3(.3f, 3.2f, .6f), b.headPos, t, 12, t < 2.0f ? .8f : .45f, .4f);
  sun(S, V3(1, 0, -1), V3(1.65f, 1.42f, 1.08f), V3(-8, 17, 15)); S.points.push_back({V3(2, 5, 9), V3(.5f, .5f, .55f), .02f}); S.hemiSky = V3(.42f, .48f, .6f); S.hemiGround = V3(.22f, .18f, .15f); S.fogDen = 0; S.exposure = .78f;
}
// ---------------------------------------------------------------- 2: the lottery shop
void shop(Scene& S, float t) {
  auto& o = S.parts; RoomOpt R; R.floorKind = TILE; R.floor = hex(0xf4e8d0); R.wallKind = PLASTER; R.wallA = hex(0xf0a030); R.ceil = hex(0xf0e8e0); addRoom(o, SH, 7, 8, 11, R); for (auto& p : o) if (p.kind == TILE) p.col2 = hex(0xe05a48), p.pattern = 1;
  for (int s = -1; s <= 1; s += 2) { o.push_back(box(SH + V3(s * 6.4f, 3, 1), V3(.5f, 3, 5), hex(0x3a6ab0))); for (int q = 0; q < 3; q++) for (int k = 0; k < 9; k++) o.push_back(box(SH + V3(s * 5.75f, 1.2f + q * 1.9f, -3.4f + k * 1.0f), V3(.2f, .55f, .36f), k % 3 == 0 ? hex(0xe83048) : k % 3 == 1 ? hex(0xffe050) : hex(0x40c070), PLAIN, .06f, 2)); }
  o.push_back(box(SH + V3(0, 1.5f, -5.6f), V3(4.6f, 1.5f, .7f), hex(0x2050a0))); bool win = t > JACK;
  o.push_back(box(SH + V3(.35f, 7.2f, -7.7f), V3(2.7f, 1.6f, .12f), hex(0x101014))); o.push_back(sign(SH + V3(.35f, 7.2f, -7.55f), V3(2.55f, 1.45f, .04f), 0, hex(0x081028), hex(0xffe040), "LOTTO DRAW|07 14 21|33 40 49", true, hex(0x2a1070)));
  Look L = lukeL; Pose p; float up = kf(t, {{JACK - .05f, 0}, {JACK + .3f, 1}}); p.pos = SH + V3(-.75f, 0, 2.2f + (win ? .0f : 0)); if (win) { p.pos = SH + V3(-.55f, .35f * std::fabs(std::sin((t - JACK) * 7)), 2.0f); }
  p.yaw = PI; p.armLp = win ? -.25f - .2f * std::sin(t * 14) : -1.7f; p.armLr = win ? .1f : -.1f; p.armRp = win ? -2.8f : -.2f; p.armRr = win ? .25f : 0; p.headPitch = win ? -.12f : -.25f; L.face.mouthOpen = win ? .7f + .2f * std::sin(t * 13) : 0; L.face.browRaise = .8f * up; L.face.mouthCurve = 0; blinkFace(L.face, t, 1); Built b = put(S, "luke", L, p);
  V3 tk = win ? b.handR * V3(0, -.4f, 0) : SH + V3(.95f, 5.15f, .1f); Part k = sign(tk, V3(win ? .55f : .85f, win ? .36f : .52f, .02f), 0, hex(0xfffbe8), hex(0xc01030), "07 14 21|33 40 49"); if (win) k.xf = TR(tk, rotY(PI)); o.push_back(k);
  if (win) for (int i = 0; i < 90; i++) { float a = (t - JACK) * (1.6f + hash1(i)) ; float y = 9.5f * hash1(i * 2.1f) + 3 - a * 2.0f; if (y < .1f) continue; const uint32_t pal[] = {0xffd020, 0xff4060, 0x30c0ff, 0x40e070, 0xffffff};
      Part c = P(V3(.09f, .13f, .01f), .004f, TR(SH + V3((hash1(i * 3.3f) - .5f) * 7, y, -3.5f + 8 * hash1(i * 4.7f)), rotY(i + t * 5) * rotX(i * 2 + t * 7)), hex(pal[i % 5]), PLAIN, 1); c.noShadow = true; o.push_back(c); }
  person(S, "c3", c3L, SH + V3(-3.0f, 0, -6.6f), .4f, t, 2, win); person(S, "c1", c1L, SH + V3(-2.6f, 0, 5.6f), PI - .3f, t, 5, win);
  V3 g = SH + V3(2.55f, 0, 5.4f); grey(S, g, p.pos, t); g_time = t; motes(S, g + V3(-.4f, 3.4f, -.6f), b.headPos, t, 12, .6f, .6f);
  S.hasSpot = true; S.spot.pos = SH + V3(1, 10.6f, -4.0f); S.spot.dir = norm(SH + V3(0, 1.5f, 3) - S.spot.pos); S.spot.cosIn = std::cos(.6f); S.spot.cosOut = std::cos(1.0f); S.spot.col = V3(1.4f, 1.25f, 1.05f) * .9f; S.beamDen = .02f;
  S.points.push_back({SH + V3(0, 9, 0), V3(1.2f, 1.1f, .95f) * .8f, .03f}); S.points.push_back({SH + V3(.4f, 6.5f, -5.5f), (win ? V3(1.2f, .9f, .2f) : V3(.7f, .4f, 1.2f)) * (win ? .8f + .4f * std::sin(t * 25) : .6f), .06f}); S.points.push_back({SH + V3(0, 6, 5.5f), V3(1.0f, .95f, .9f) * .6f, .06f});
  S.hemiSky = V3(.2f, .19f, .18f); S.hemiGround = V3(.1f, .08f, .07f); S.fogDen = 0; S.exposure = .85f;
}
// ---------------------------------------------------------------- 3: the airport
void plane(std::vector<Part>& o, Xf x) {
  V3 w = hex(0xf6f8fa); o.push_back(P(V3(4.6f, .85f, .85f), .8f, x, w, PLAIN, 8)); o.push_back(P(V3(1.0f, .1f, 4.4f), .06f, x * TR(V3(-.2f, -.25f, 0), rotY(.0f)), hex(0xc8d0d8), PLAIN, 2)); o.push_back(P(V3(.8f, 1.1f, .1f), .06f, x * TR(V3(-4.0f, 1.3f, 0), rotZ(.35f)), hex(0xe02840), PLAIN, 2)); o.push_back(P(V3(.5f, .07f, 1.6f), .05f, x * T(V3(-4.1f, .4f, 0)), hex(0xc8d0d8), PLAIN, 2));
  o.push_back(P(V3(4.3f, .12f, .02f), .01f, x * T(V3(0, -.12f, .85f)), hex(0xe02840), PLAIN, 1)); for (int k = 0; k < 11; k++) o.push_back(P(V3(.13f, .15f, .02f), .02f, x * T(V3(-3.0f + k * .6f, .2f, .84f)), hex(0x284058), PLAIN, 1));
  for (int s = -1; s <= 1; s += 2) o.push_back(cylX(x * TR(V3(.4f, -.65f, s * 2.0f), rotZ(PI / 2)), .34f, .6f, hex(0x98a4b0), METAL));
}
void airport(Scene& S, float t) {
  auto& o = S.parts; sky(o, AX + V3(0, 8, 0), -34, hex(0xffe0c0), hex(0x6ab0f0));
  o.push_back(box(AX + V3(0, -.6f, -22), V3(50, .2f, 14), hex(0x8a929a), CONCRETE, .02f, 1)); o.push_back(box(AX + V3(0, .3f, -33), V3(50, 1.4f, .3f), hex(0x5a8a5a)));
  Part f = box(AX + V3(0, -.2f, 1), V3(13, .2f, 9), hex(0xd8dce4), TILE, .02f, 1); f.col2 = hex(0xc4ccd8); f.pattern = 1; o.push_back(f); Part c = box(AX + V3(0, 11.2f, 1), V3(13, .2f, 9), hex(0xe8ecf0)); c.noShadow = true; o.push_back(c);
  o.push_back(box(AX + V3(-13, 5.5f, 1), V3(.2f, 5.6f, 9), hex(0x50789a), PLASTER)); o.push_back(box(AX + V3(13, 5.5f, 1), V3(.2f, 5.6f, 9), hex(0x50789a), PLASTER));
  o.push_back(box(AX + V3(0, .6f, -7.6f), V3(13, .6f, .25f), hex(0xe8ecf0))); o.push_back(box(AX + V3(0, 10.4f, -7.6f), V3(13, .7f, .25f), hex(0xe8ecf0))); for (int k = -3; k <= 3; k++) o.push_back(box(AX + V3(k * 4.2f + 1.6f, 5.5f, -7.6f), V3(.14f, 5, .2f), hex(0xf4f6f8)));
  bool news = t >= NEWS;
  // the desk, the rope, the boards
  V3 d = AX + V3(3.4f, 0, -4.6f); o.push_back(box(d + V3(0, 1.5f, 0), V3(1.5f, 1.5f, .6f), hex(0x2a4aa0))); o.push_back(box(d + V3(0, 3.05f, 0), V3(1.6f, .08f, .7f), hex(0xf0f0f0)));
  V3 bd = AX + V3(.3f, 8.0f, -5.0f); o.push_back(box(bd, V3(2.9f, 1.25f, .15f), hex(0x101418))); o.push_back(sign(bd + V3(0, 0, .16f), V3(2.75f, 1.1f, .03f), 0, hex(0x081018), news ? hex(0xffffff) : hex(0xffb020), news ? "BREAKING NEWS|FLIGHT 909|CRASHED" : "FLIGHT 909|GATE CLOSED", true, news ? hex(0xb00818) : hex(0x081828)));
  for (int s = -1; s <= 1; s += 2) o.push_back(box(bd + V3(s * 2.0f, 2.0f, 0), V3(.05f, 1.0f, .05f), hex(0x606870), METAL));
  for (int k = 0; k < 3; k++) { V3 q = AX + V3(-5.6f + k * 2.3f, 0, -5.2f); o.push_back(box(q + V3(0, 1.3f, .1f), V3(1.0f, .14f, .8f), hex(0xe05030))); o.push_back(box(q + V3(0, 2.4f, -.7f), V3(1.0f, 1.0f, .12f), hex(0xe05030))); o.push_back(box(q + V3(0, .6f, 0), V3(.12f, .6f, .5f), hex(0x808890), METAL)); }
  float pk = prog(t, 7.6f, 10.0f); plane(o, TR(AX + V3(-13 + 26 * pk, 1.6f + 9.5f * pk * pk, -19), rotZ(.32f * clampf(pk * 2.2f))));
  Look L = lukeL; Pose p; float w = prog(t, T_AIR - .3f, 7.75f); V3 a = AX + V3(-4.6f, 0, 4.6f), e = AX + V3(.7f, 0, -1.2f); p.pos = mix3(a, e, w); p.yaw = w < 1 ? yawTo(a, e) : PI + .2f; float st = w < 1 ? std::sin(t * 15) * .85f : 0; p.legLp = st; p.legRp = -st; p.armRp = w < 1 ? st : -1.0f; p.armLp = -.1f; p.lean = w < 1 ? .18f : 0;
  if (w >= 1 && !news) { p.armRp = -1.9f; p.headPitch = -.15f; } if (news) { p.pos = AX + V3(.9f, 0, -1.6f); p.yaw = -.05f; p.armRp = -1.22f; p.armRr = -.25f; p.armLp = -.1f; L.face.lidTop = 0; L.face.eyeScale = 1.18f; L.face.browAngle = .7f; L.face.mouthOpen = .35f; L.face.mouthCurve = -.4f; L.face.gazeX = -.5f; L.face.gazeY = .5f; p.headYaw = -.15f; }
  else L.face.browAngle = .5f; blinkFace(L.face, t, 1); Built b = put(S, "luke", L, p);
  { Xf h = b.handL * T(V3(0, -.2f, 0)); o.push_back(P(V3(.05f, .25f, .25f), .03f, h, hex(0x303840), PLAIN, 1)); o.push_back(P(V3(.32f, .7f, .85f), .1f, h * T(V3(0, -.85f, 0)), hex(0xffa020), PLAIN, 3)); }
  if (news) { Part bp = sign(V3(), V3(.6f, .34f, .02f), 0, hex(0xffffff), hex(0x1040a0), "FLIGHT|909"); bp.xf = TR(b.handR * V3(0, -.05f, .45f) + V3(-.1f, .25f, .1f), rotY(-.05f)); o.push_back(bp); }
  person(S, "c4", c4L, d + V3(.1f, 0, -1.3f), -.2f, t, 2, news); { Look q = c2L; Pose s; s.pos = AX + V3(-5.6f, 0, -5.2f); s.sit = 1; s.armLp = s.armRp = -.9f; s.headPitch = .3f; blinkFace(q.face, t, 7); put(S, "c2", q, s); }
  V3 g = AX + V3(-1.0f, 0, -5.2f); grey(S, g, p.pos, t, true); motes(S, g + V3(.3f, 3.0f, .6f), b.headPos, t, 12, .6f, .8f);
  sun(S, AX + V3(0, 0, -2), V3(1.7f, 1.45f, 1.1f), V3(6, 10.4f, 9)); S.spot.cosOut = std::cos(.95f); S.points.push_back({AX + V3(0, 9, 2), V3(.9f, .95f, 1.05f) * .7f, .03f}); if (news) S.points.push_back({bd + V3(0, -1.5f, 2.0f), V3(1.8f, .15f, .15f) * (.7f + .3f * std::sin(t * 10)), .08f});
  S.hemiSky = V3(.28f, .32f, .4f); S.hemiGround = V3(.14f, .13f, .13f); S.fogDen = 0; S.exposure = .8f;
}
// ---------------------------------------------------------------- 4: the road, the crash, and dusk
void road(Scene& S, float t) {
  auto& o = S.parts; bool dusk = t >= T_SHOUT; sky(o, RX + V3(0, 8, 0), -36, dusk ? hex(0xff9a50) : hex(0xcfeaff), dusk ? hex(0x5a3a8a) : hex(0x50a0ec));
  o.push_back(box(RX + V3(0, -.3f, -16), V3(50, .2f, 20), hex(0x5aa83c), GRASS, .02f, 1)); o.push_back(box(RX + V3(0, -.3f, 30), V3(50, .2f, 20), hex(0x5aa83c), GRASS, .02f, 1)); o.push_back(box(RX + V3(0, -.2f, 3), V3(50, .2f, 7), hex(0x50545c), ASPHALT, .02f, 1));
  for (int k = -8; k <= 8; k++) o.push_back(box(RX + V3(k * 4.0f, .01f, 4.6f), V3(1.1f, .012f, .13f), hex(0xf0e080)));
  for (int k = 0; k < 8; k++) { V3 c = RX + V3(-18 + k * 5.4f, 0, -11 - 4 * hash1(k * 3.f)); float h = 1.4f + hash1(k * 7.f); o.push_back(cyl(c + V3(0, h, 0), .35f, h, hex(0x6a4424), WOOD)); o.push_back(P(V3(1.8f, 1.7f, 1.8f), 1.3f, T(c + V3(0, 2 * h + 1.2f, 0)), k & 1 ? hex(0x3c9a3c) : hex(0x68b83a), LEAVES, 6)); }
  float after = t - HIT; float ti = after > 0 ? .3f * smooth(after / .25f) : 0; Xf pl = TR(RX + V3(4.6f, 0, 0), rotZ(-ti)); o.push_back(cylX(pl * T(V3(0, 5, 0)), .26f, 5, hex(0x7a5030), WOOD)); o.push_back(P(V3(1.3f, .12f, .12f), .04f, pl * T(V3(0, 9, 0)), hex(0x7a5030), WOOD, 1));
  // convertible
  float ck = prog(t, T_ROAD - .15f, HIT); float cx = -17 + 17.6f * ck; Xf car = TR(RX + V3(cx, 0, 0), rotY(after > 0 ? .28f * smooth(after / .3f) : 0) * rotZ(after > 0 && after < .5f ? .14f * std::sin(after * 2 * PI) : 0)); V3 rd = hex(0xe8202c); float cr = after > 0 ? 1.f : 0.f;
  o.push_back(P(V3(3.4f - .45f * cr, .7f, 1.65f), .22f, car * T(V3(-.4f * cr, 1.35f, 0)), rd, METAL, 5)); o.push_back(P(V3(1.2f, .22f, 1.5f), .12f, car * TR(V3(2.0f - .6f * cr, 2.15f + .5f * cr, 0), rotZ(cr * .75f)), rd, METAL, 3)); o.push_back(P(V3(1.0f, .25f, 1.5f), .12f, car * T(V3(-2.5f, 2.15f, 0)), rd, METAL, 3));
  { Part ws = P(V3(.05f, .7f, 1.4f), .02f, car * TR(V3(.75f, 2.8f, 0), rotZ(.35f)), hex(0xbfe4f4), PLAIN, 1); ws.alpha = .35f; ws.noShadow = true; o.push_back(ws); }
  o.push_back(P(V3(.18f, .9f, 1.3f), .12f, car * T(V3(-1.55f, 2.6f, 0)), hex(0xf0e0c0), FABRIC, 3)); for (int a = -1; a <= 1; a += 2) for (int c = -1; c <= 1; c += 2) { Xf w = car * TR(V3(a * 2.1f - .3f * cr * (a > 0), .75f, c * 1.55f), rotX(PI / 2)); o.push_back(cylX(w, .75f, .25f, hex(0x18181c), PLAIN, .08f)); o.push_back(cylX(w, .38f, .28f, hex(0xd0d4d8), METAL)); }
  if (cr > 0) for (int k = 0; k < 14; k++) { float a = std::min(after, .7f); V3 v((hash1(k) - .6f) * 7, 3.5f * hash1(k * 2.f) + 1, 5 * (hash1(k * 3.f) - .2f)); V3 c = RX + V3(3.6f, 2, .3f) + v * a + V3(0, -7 * a * a, 0); c.y = std::max(c.y, .06f); o.push_back(P(V3(.16f, .04f, .22f) * (.5f + hash1(k * 5.f)), .02f, TR(c, rotY(k + a * 9) * rotX(a < .7f ? a * 9 : 0)), k % 3 ? rd : hex(0xc8ccd0), PLAIN, 1)); }
  if (cr > 0) for (int k = 0; k < 7; k++) { float a = std::fmod(after * .55f + k / 7.f, 1.f); if (after < k * .12f) continue; S.puffs.push_back({RX + V3(3.3f + .5f * std::sin(k * 2.f), 2.4f + 4.2f * a, -.2f), .5f + 1.2f * a, .55f * (1 - a), dusk ? V3(.3f, .22f, .24f) : V3(.55f, .56f, .6f)}); }
  // Luke
  Look L = lukeL; Pose p; L.face.mouthCurve = 0; 
  if (t < OUT) { p.pos = car * V3(-.6f, .35f, 0); p.yaw = PI / 2; p.sit = 1; p.armLp = p.armRp = -1.35f; L.face.browAngle = .7f; float s = kf(t, {{T_ROAD + .35f, 0}, {T_ROAD + .6f, 1}}); L.face.eyeScale = 1 + .18f * s; L.face.lidTop = 0; L.face.mouthOpen = .7f * s; p.headYaw = -.5f; if (after > 0) p.lean = .3f; }
  else if (!dusk) { float w = prog(t, OUT, 12.2f); V3 a = RX + V3(-.2f, 0, 2.2f), e = RX + V3(-.5f, 0, 3.4f); p.pos = mix3(a, e, w); p.yaw = .1f; float st = w < 1 ? std::sin(t * 9) * .5f : 0; p.legLp = st; p.legRp = -st; p.armRp = -1.35f + .25f * std::sin(t * 14); p.armRr = -.95f; p.armLp = -.1f; p.headPitch = .12f; p.headYaw = kf(t, {{12.2f, 0}, {12.6f, .35f}}); L.face.browRaise = .6f; L.face.gazeY = -.3f; }
  else { p.pos = RX + V3(-.6f, 0, 2.8f); p.yaw = .35f; float u = kf(t, {{T_SHOUT, .5f}, {T_SHOUT + .5f, 1}}); p.armLp = p.armRp = -2.75f * u + .08f * std::sin(t * 6); p.armLr = p.armRr = .42f; p.headPitch = -.62f * u; p.lean = -.12f * u; L.face.mouthOpen = std::max(talk("L2", t), .15f); L.face.browRaise = .5f; L.face.browAngle = .4f; }
  blinkFace(L.face, t, 1); Built b = put(S, "luke", L, p);
  V3 g;
  if (!dusk) { person(S, "c1", c1L, RX + V3(-6.2f, 0, -2.6f), .9f, t, 3, after > 0); person(S, "c3", c3L, RX + V3(2.2f, 0, -3.4f), .2f, t, 4, after > 0); g = RX + V3(-3.5f, 0, -3.4f); } else g = RX + V3(-3.2f, 0, -3.4f);
  grey(S, g, p.pos, t); motes(S, g + V3(.4f, 3.2f, .7f), b.headPos, t, 14, .6f, .8f);
  sun(S, RX + V3(0, 0, 0), dusk ? V3(2.2f, 1.0f, .5f) : V3(2.1f, 1.85f, 1.45f), dusk ? V3(-13, 9, 12) : V3(-7, 17, 14)); if (dusk) S.points.push_back({RX + V3(3, 9, 8), V3(.7f, .5f, .9f) * .6f, .02f});
  S.hemiSky = dusk ? V3(.22f, .15f, .3f) : V3(.42f, .5f, .62f); S.hemiGround = dusk ? V3(.14f, .08f, .07f) : V3(.2f, .2f, .14f); S.fogCol = dusk ? V3(.5f, .2f, .12f) : V3(.5f, .6f, .7f); S.fogDen = dusk ? .006f : .002f; S.exposure = dusk ? .9f : .78f;
  if (after > 0 && after < .12f) S.exposure = 2.4f;
}
// ---------------------------------------------------------------- the ward, long ago
void baby(std::vector<Part>& o, V3 p, bool pale, float t) {
  V3 sk = pale ? greyL.face.skin : lukeL.face.skin; o.push_back(P(V3(.62f, .36f, .42f), .34f, T(p + V3(.72f, .05f, 0)), pale ? hex(0x7c8084) : hex(0x30b058), FABRIC, 6)); LOOKPOOL.push_back(pale ? greyL : lukeL); Face& f = LOOKPOOL.back().face; f.lidTop = .95f; f.mouthCurve = pale ? -.5f : -.1f; f.mouthW = .16f; f.browAngle = pale ? .7f : 0; f.browThick = .025f; if (!pale) f.blush = .8f;
  Part h = P(V3(.42f, .4f, .42f), .16f, TR(p + V3(-.15f, .12f, 0), rotZ(PI / 2 - .15f) * rotY(PI / 2) * rotX(0)), sk, HEAD, 8); h.xf.m = rotX(-PI / 2 + .35f) * rotZ(.0f); h.shape = 1; h.face = &f; o.push_back(h); o.push_back(P(V3(.1f, .1f, .08f), .06f, T(p + V3(-.15f, .5f, -.46f)), pale ? greyL.hair : lukeL.hair, PLAIN, 3)); (void)t;
}
void ward(Scene& S, float t) {
  auto& o = S.parts; RoomOpt R; R.floorKind = TILE; R.floor = hex(0xb8d8d0); R.wallKind = PLASTER; R.wallA = hex(0x88b8b0); R.ceil = hex(0xd8e0e0); addRoom(o, HO, 8, 7, 11, R); V3 w = hex(0xf0f0ec);
  o.push_back(box(HO + V3(0, 1.2f, 0), V3(1.5f, 1.2f, 1.0f), w, METAL, .1f)); o.push_back(box(HO + V3(0, 2.5f, 0), V3(1.9f, .14f, 1.3f), hex(0x50b0c8), METAL, .06f)); o.push_back(box(HO + V3(0, 2.72f, 0), V3(1.7f, .1f, 1.1f), hex(0xffffff), FABRIC, .08f));
  float k = kf(t, {{HOSP + .4f, 0}, {HOSPE - .4f, 1}}); baby(o, HO + V3(-.35f, 3.15f, .55f), false, t); baby(o, HO + V3(-.35f, 3.15f, -.55f), true, t);
  Part dm = box(HO + V3(0, 3.75f, 0), V3(1.85f, 1.05f, 1.25f), hex(0xd8f4ff), PLAIN, .2f, 3); dm.alpha = .12f; dm.spec = 1; dm.noShadow = true; o.push_back(dm); for (int a = -1; a <= 1; a += 2) { for (int b = -1; b <= 1; b += 2) o.push_back(box(HO + V3(a * 1.82f, 3.75f, b * 1.22f), V3(.05f, 1.05f, .05f), hex(0xd0e8f0), METAL)); o.push_back(box(HO + V3(0, 4.8f, a * 1.22f), V3(1.85f, .05f, .05f), hex(0xd0e8f0), METAL)); o.push_back(box(HO + V3(a * 1.82f, 4.8f, 0), V3(.05f, .05f, 1.22f), hex(0xd0e8f0), METAL)); }
  o.push_back(sign(HO + V3(0, 2.05f, 1.04f), V3(1.25f, .24f, .03f), 0, hex(0xffffff), hex(0x204060), "INCUBATOR 1 OF 1")); V3 m = HO + V3(-.1f, 7.0f, -6.6f); o.push_back(box(m, V3(2.6f, 1.25f, .15f), hex(0x20262c)));
  o.push_back(sign(m + V3(0, 0, .16f), V3(2.45f, 1.1f, .03f), 0, hex(0x061014), t > HOSP + 1.2f ? hex(0xffd040) : hex(0x40ff90), t > HOSP + 1.2f ? "BOY A: STABLE|BOY B: ------" : "BOY A: WEAK|BOY B: WEAK", true, hex(0x042018)));
  motes(S, HO + V3(-.4f, 3.6f, -.6f), HO + V3(-.4f, 3.6f, .6f), t, 34, .4f + .6f * k, 1.1f);
  S.hasSpot = true; S.spot.pos = HO + V3(-1.5f, 10.4f, 3); S.spot.dir = norm(HO + V3(0, 3, 0) - S.spot.pos); S.spot.cosIn = std::cos(.3f); S.spot.cosOut = std::cos(.55f); S.spot.col = V3(1.3f, 1.15f, .85f) * 1.2f; S.beamDen = .12f; S.points.push_back({HO + V3(0, 4.5f, 6), V3(.6f, .8f, .85f) * .9f, .05f}); S.points.push_back({HO + V3(-.4f, 4.6f, .8f), V3(1.6f, 1.1f, .3f) * k, .5f});
  S.hemiSky = V3(.09f, .11f, .11f); S.hemiGround = V3(.05f, .05f, .05f); S.fogDen = .004f; S.exposure = .9f; S.lift = V3(.03f, .025f, .01f); S.grain = .04f; S.vignette = .9f;
}
// ---------------------------------------------------------------- home
void home(Scene& S, float t) {
  auto& o = S.parts; RoomOpt R; R.floorKind = FLOOR; R.floor = hex(0x5a3a2c); R.wallKind = PLASTER; R.wallA = hex(0x3c4468); R.ceil = hex(0x20222c); R.window = 1; R.winOff = -1.5f; R.winW = 4.5f; R.winY0 = 2.5f; R.winY1 = 8; R.sky0 = hex(0x101c48); R.sky1 = hex(0x4a68b8); R.door = 2; R.doorOff = 2.4f; R.doorW = 3.4f; R.doorH = 7.4f; addRoom(o, HX, 8, 8, 10, R);
  Part rg = box(HX + V3(0, .03f, -.6f), V3(3.8f, .03f, 3.6f), hex(0x8a2c50), RUG, .02f, 2); rg.col2 = hex(0x2a2c5a); o.push_back(rg);
  { Part k = box(HX + V3(-10.6f, 4, 2.4f), V3(.1f, 5, 3), hex(0xffd090)); k.emis = V3(.5f, .36f, .18f); o.push_back(k); }
  // the mirror on the back wall
  V3 mc = HX + V3(.7f, 4.1f, -7.62f); o.push_back(box(mc + V3(0, 0, -.12f), V3(2.25f, 3.45f, .14f), hex(0xd8a030), METAL, .1f)); o.back().noReflect = true; Part gl = box(mc, V3(2.0f, 3.2f, .05f), hex(0x101418), MIRROR, .01f, 1); gl.noReflect = true; o.push_back(gl); S.mirror.on = true; S.mirror.z = mc.z + .05f;
  // armchair, lamp, table, plant, lucky cups
  Xf ac = TR(CHAIR + V3(t >= MIR ? 2.4f : 0, 0, 0), rotY(yawTo(CHAIR, LK))); V3 ch = hex(0xb84a28); o.push_back(P(V3(1.5f, .55f, 1.2f), .2f, ac * T(V3(0, .85f, .1f)), ch, FABRIC, 4)); o.push_back(P(V3(1.5f, 1.7f, .35f), .25f, ac * T(V3(0, 2.4f, -1.05f)), ch, FABRIC, 4)); for (int s = -1; s <= 1; s += 2) o.push_back(P(V3(.3f, 1.0f, 1.2f), .2f, ac * T(V3(s * 1.95f, 1.35f, .1f)), ch, FABRIC, 4));
  V3 lp = HX + V3(6.6f, 0, -5.6f); float on = t > LAMP ? 1.f : 0.f; o.push_back(cyl(lp + V3(0, 2.6f, 0), .07f, 2.6f, hex(0xc8a050), METAL)); o.push_back(cyl(lp + V3(0, .1f, 0), .6f, .1f, hex(0xc8a050), METAL)); Part sh = cyl(lp + V3(0, 5.6f, 0), .85f, .6f, hex(0xffe0a0), PLAIN, .1f); sh.emis = V3(1.3f, .85f, .4f) * on; sh.noShadow = true; o.push_back(sh);
  V3 sb = HX + V3(-4.6f, 0, -6.9f); o.push_back(box(sb + V3(0, 1.4f, 0), V3(1.9f, 1.4f, .8f), hex(0x7a4a2a), WOOD)); for (int k = 0; k < 3; k++) { V3 c = sb + V3(-1.1f + k * 1.1f, 2.8f, 0); o.push_back(cyl(c + V3(0, .12f, 0), .24f, .12f, hex(0x201818))); o.push_back(cyl(c + V3(0, .45f, 0), .08f, .22f, hex(0xf0b830), METAL)); o.push_back(cyl(c + V3(0, .9f, 0), .3f, .28f, hex(0xf0b830), METAL, .1f)); }
  o.push_back(sign(HX + V3(-4.6f, 6.3f, -7.9f), V3(1.7f, .85f, .06f), 0, hex(0xffe060), hex(0x186030), "LUCKIEST|MAN ALIVE"));
  // ---- who has the colour: k 0 Luke, 1 the twin
  float k = kf(t, {{SW0, 0}, {SW1, 1}}); bool swapped = t >= (SW0 + SW1) / 2;
  Look L = blend(k), W = blend(1 - k); L.ghost = swapped; W.ghost = !swapped; Pose lp1, tp; V3 door = HX + V3(-7.6f, 0, 2.4f);
  Face &lf = L.face, &wf = W.face; lf.mouthCurve = -.3f; wf.mouthCurve = -.35f * (1 - k) - .05f; wf.lidTop = .3f * (1 - k) + .12f; wf.browAngle = .4f * (1 - k);
  { // Luke
    float w = prog(t, 15.6f, 17.0f); lp1.pos = mix3(door, LK, smooth(w)); lp1.yaw = w < 1 ? yawTo(door, LK) : t < 21 ? yawTo(LK, mix3(CHAIR, TW, prog(t, 19.0f, 21.0f))) : PI / 2 - .25f; float st = w > 0 && w < 1 ? std::sin(t * 8) * .5f : 0; lp1.legLp = st; lp1.legRp = -st; lp1.armLp = -st * .7f; lp1.armRp = st * .7f; lp1.lean = .03f * std::sin(t * 1.9f);
    lf.mouthOpen = talk("L4 L6", t) * .85f; if (t > LAMP) { lf.lidTop = 0; lf.browAngle = .8f; lf.eyeScale = t < 21 ? 1.18f : 1.12f; lp1.lean = -.1f * kf(t, {{LAMP, 0}, {LAMP + .25f, 1}, {19.5f, .3f}}); }
    if (t > 18.4f && t < 19.6f) lp1.armRp = -1.35f; if (t > 24.8f && t < 26.2f) { lp1.armRp = -.5f; lp1.headYaw = .12f; }
    if (t > FL1) { lp1.yaw = PI / 2 - .55f; float u = kf(t, {{SW0, 0}, {SW0 + .6f, 1}}); lp1.armLp = -1.35f * u; lp1.armRp = -1.2f * u; lp1.armLr = lp1.armRr = -.15f * u; lp1.headPitch = .3f * u; lf.gazeY = -.8f * u; lf.eyeScale = 1.18f; lf.mouthOpen = .3f * u; lf.tremble = u; }   // his own hands go grey
    if (t > ANSW) { lp1.pos = V3(238.6f, 0, -2.0f); lp1.yaw = .75f; lp1.headPitch = 0; lp1.armRp = -1.45f; lp1.armLp = -.6f; lf.gazeY = 0; lf.mouthOpen = .5f + .2f * std::sin(t * 10); lf.browAngle = 1; }
    if (t > FACE) { lp1.pos = HX + V3(.35f, 0, -4.7f); lp1.yaw = PI; lp1.headPitch = 0; lp1.armRp = t > MIR ? kf(t, {{36.0f, -.3f}, {36.7f, -1.6f}}) : -.4f; lp1.armLp = -.1f; lf.mouthOpen = .25f; lf.gazeX = .3f * std::sin(t * 9); lf.eyeScale = 1.185f; lf.lidTop = 0; }
    if (lf.eyeScale < 1.1f) blinkFace(lf, t, 1); size_t n0 = o.size(); Built b = put(S, "luke", L, lp1); if (t > ANSW) for (size_t i = n0; i < o.size(); i++) if (o[i].kind != HEAD) { o[i].alpha = .8f; }
    (void)b;
  }
  { // the twin
    bool sit = t < 19.5f; float w = prog(t, 19.5f, 20.6f); tp.pos = sit ? CHAIR + V3(0, .05f, 0) + V3(std::sin(yawTo(CHAIR, LK)), 0, std::cos(yawTo(CHAIR, LK))) * .3f : TW; tp.yaw = yawTo(CHAIR, LK); if (sit) { tp.sit = 1; tp.armLp = tp.armRp = -.95f; } else { tp.yaw = -PI / 2 + .3f; tp.lean = .04f * (1 - w); }
    tp.lean += .02f * std::sin(t * 1.3f); wf.mouthOpen = talk("L3 L5 L7", t) * .75f; if (speaking("L5 L7", t)) tp.headPitch = .05f * std::sin(t * 4); blinkFace(wf, t, 5);
    if (t > PHOTO - .1f && t < HOSP) { tp.armRp = -1.5f; }
    if (t > FL1) { tp.yaw = -PI / 2 + .55f; float u = kf(t, {{SW0 + .3f, 0}, {SW1, 1}}); tp.headPitch = -.18f * u * (1 - prog(t, SW1, RING)); tp.lean = -.06f * u; wf.lidTop = std::max(wf.lidTop, .6f * std::sin(PI * u)); tp.armLp = tp.armRp = .15f * u; }
    if (t >= RING) { tp.yaw = -.12f; tp.armRp = -1.45f; tp.armRr = -.25f; tp.headPitch = .22f; wf.gazeY = -.6f; }
    if (t >= ANSW) { float u = kf(t, {{ANSW, .5f}, {ANSW + .35f, 1}}); tp.pos = V3(240.65f, 0, .8f); tp.yaw = -.15f; tp.armRp = -2.55f * u; tp.armRr = -.12f; tp.headPitch = 0; tp.headRoll = -.1f; wf.gazeY = 0; wf.gazeX = -.2f; wf.browRaise = .35f; wf.mouthOpen = talk("L8", t) * .8f; if (t > 34.3f) { wf.gazeX = -.9f; wf.lidTop = .3f; } }
    if (t >= FACE) { tp.pos = HX + V3(-.4f, 0, -.6f); tp.yaw = PI - .1f; wf.mouthOpen = .2f + .2f * std::sin(t * 9) * (std::sin(t * 2.3f) > -.3f); wf.gazeX = 0; }
    Built b = put(S, "twin", W, tp);
    if (t > PHOTO - .1f && t < HOSP) {   // the photograph: one incubator, two boys
      Xf x = TR(b.handR * V3(0, 0, 0) + V3(-.1f, 1.0f, .62f), rotZ(.05f)); o.push_back(P(V3(1.0f, 1.15f, .03f), .02f, x, hex(0xfff8e8), PLAIN, 1)); o.push_back(P(V3(.88f, .82f, .02f), .01f, x * T(V3(0, .2f, .03f)), hex(0x9cc4bc), PLAIN, 1)); o.push_back(P(V3(.74f, .1f, .02f), .02f, x * T(V3(0, -.42f, .05f)), hex(0x50b0c8), PLAIN, 1)); { Part g = P(V3(.72f, .5f, .015f), .03f, x * T(V3(0, .15f, .16f)), hex(0xffffff), PLAIN, 1); g.alpha = .16f; g.noShadow = true; o.push_back(g); }
      for (int i = 0; i < 2; i++) { V3 c(i ? .34f : -.34f, .02f, .07f); o.push_back(P(V3(.27f, .2f, .03f), .1f, x * T(c + V3(0, -.22f, 0)), i ? hex(0x7c8084) : hex(0x30b058), PLAIN, 3)); LOOKPOOL.push_back(i ? greyL : lukeL); Face& f = LOOKPOOL.back().face; f.lidTop = .95f; f.mouthW = .16f; f.browThick = .02f; f.mouthCurve = -.3f; f.browAngle = i ? .8f : 0; M3 m; m.c0 = V3(.38f, 0, 0); m.c1 = V3(0, .38f, 0); m.c2 = V3(0, 0, .08f);
        Part h = P(V3(.64f, .6f, .64f), .2f, x * TR(c + V3(0, .15f, 0), m), i ? greyL.face.skin : lukeL.face.skin, HEAD, 8); h.shape = 1; h.face = &f; h.noShadow = true; o.push_back(h); o.push_back(P(V3(.07f, .07f, .03f), .02f, x * TR(c + V3(0, .42f, 0), rotZ(.7f)), i ? greyL.hair : lukeL.hair, PLAIN, 1)); }
      Part cap = sign(V3(), V3(.85f, .15f, .01f), 0, hex(0xfff8e8), hex(0x403020), "TWINS. ONE BED."); cap.xf = x * T(V3(0, -.88f, .035f)); o.push_back(cap); for (int s = 0; s < 2; s++) o.push_back(P(V3(.1f, .25f, .06f), .05f, x * T(V3(.85f, -.9f + s * .22f, .08f)), greyL.face.skin, PLAIN, 2));
      Built q; q.headPos = x * V3(0, 0, 0); BUILT["photo"] = q; S.points.push_back({q.headPos + V3(.3f, .8f, 2.4f), V3(1.1f, .95f, .75f) * .8f, .15f});
    }
    if (t >= RING) { bool ear = t >= ANSW; Xf x = ear ? b.head * TR(V3(.78f, -.12f, .12f), rotY(PI / 2) * rotX(.1f)) : TR(b.handR * V3(0, 0, 0) + V3(0, .62f, .2f), rotZ(.05f * std::sin(t * 60) * (t < 32.7f))); o.push_back(P(V3(.42f, .82f, .06f), .06f, x, hex(0x14161a), PLAIN, 3));
      if (!ear) { Part s = sign(V3(), V3(.37f, .75f, .02f), 0, hex(0x081020), hex(0xffffff), "BABE|*||CALLING", true, hex(0x701040)); s.xf = x * T(V3(0, 0, .055f)); o.push_back(s); for (int i = 0; i < 2; i++) { Part c = cylX(x * TR(V3(i ? .17f : -.17f, -.55f, .08f), rotX(PI / 2)), .09f, .02f, i ? hex(0x30d060) : hex(0xe02030)); c.emis = i ? V3(.1f, .7f, .2f) : V3(.7f, .05f, .08f); o.push_back(c); }
        Built q; q.headPos = x * V3(0, 0, 0); BUILT["phone"] = q; S.points.push_back({q.headPos + V3(0, .2f, 1.4f), V3(1.2f, .35f, .7f) * .6f, .3f}); }
      else S.points.push_back({x * V3(0, 0, .5f), V3(1.0f, .4f, .6f) * .3f, .6f}); }
  }
  if (t > SW0 - .2f && t < RING) motes(S, LK + V3(.4f, 3.7f, .4f), TW + V3(-.3f, 3.9f, .4f), t * 1.4f, 60, std::sin(PI * prog(t, SW0 - .2f, RING)) , 1.0f);
  // ---- light: moon, door, then the lamp
  S.hasSpot = true; S.spot.pos = HX + V3(5.0f, 9.4f, 5.5f); S.spot.dir = norm(HX + V3(-.5f, 1.5f, -1.8f) - S.spot.pos); S.spot.cosIn = std::cos(.6f); S.spot.cosOut = std::cos(1.0f); S.spot.col = V3(.45f, .6f, 1.1f) * (on > 0 ? .75f : .5f);
  S.points.push_back({lp + V3(-.6f, 5.4f, 1.0f), V3(1.7f, 1.05f, .5f) * (t >= MIR ? 0.f : 1.15f * on), .045f}); S.points.push_back({HX + V3(-6.6f, 5, 2.6f), V3(1.3f, .85f, .45f) * (t < LAMP ? .9f : t >= MIR ? 0.f : .45f), .08f}); if (on > 0 && t < MIR) S.points.push_back({HX + V3(0, 9.4f, 6.4f), V3(.8f, .7f, .62f) * 1.25f, .05f});
  if (t > HOSPE && t < FL1) S.points.push_back({V3(239.4f, 5.6f, 3.6f), V3(.75f, .85f, 1.0f) * .9f, .08f});
  if (t > SW0 - .2f && t < RING) S.points.push_back({HX + V3(0, 5.2f, 1.2f), V3(1.6f, 1.1f, .35f) * (.8f * std::sin(PI * prog(t, SW0 - .2f, RING))), .1f}); if (t >= FACE && t < MIR) S.points.push_back({HX + V3(.2f, 5.5f, -7.0f), V3(.6f, .75f, 1.0f) * .6f, .15f});
  if (t >= MIR) { S.spot.pos = HX + V3(1.0f, 9.8f, -3.0f); S.spot.dir = norm(V3(-.1f, -1, -.05f)); S.spot.cosIn = std::cos(.35f); S.spot.cosOut = std::cos(.58f); S.spot.col = V3(.6f, .8f, 1.3f); S.points.push_back({HX + V3(.3f, 6.0f, -9.5f), V3(1.1f, .95f, .8f) * 1.5f, .035f}); S.points.push_back({HX + V3(7.4f, 3.5f, .5f), V3(.6f, .7f, 1.0f) * .8f, .05f}); }
  S.hemiSky = V3(.06f, .07f, .12f) * (t >= MIR ? 1.7f : 1.f); S.hemiGround = V3(.03f, .025f, .03f); S.fogCol = V3(.012f, .015f, .03f); S.fogDen = .006f; S.beamDen = .05f; S.exposure = t >= MIR ? 1.3f : .95f;
}
Scene build(float t) {
  Scene S; g_time = t; float e = evTime(t); g_flash = t >= FL0 && t < FL1;
  if (e < T_SHOP) street(S, e); else if (e < T_AIR) shop(S, e); else if (e < T_ROAD) airport(S, e); else if (e < T_HOME) road(S, e); else if (e >= HOSP && e < HOSPE) ward(S, e); else home(S, e);
  if (t >= FL0 && t < FL1) { S.vignette = 1.1f; S.grain = .05f; S.exposure *= 1.05f; }
  return S;
}
