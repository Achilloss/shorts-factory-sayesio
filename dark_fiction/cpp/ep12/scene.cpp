// EP 12 — THE LAST HUMAN. Tally marks, a voice on the radio, a shave, flowers, a run, an embrace. Then the lights come on:
// the ruin is an arena, thousands are watching: MATING TRIAL #212, the previous 211 pairs killed each other. Both of them hold a weapon.
#include "meta.hpp"
#include "lines.hpp"
#include "../episode.hpp"

const V3 BK(-80, 0, 0);                         // the bunker; the arena is at the origin
const float SHAVE = 3.5f, PICK = 5.2f, RUN = 8.4f, HUG = 12.0f, LIGHTS = 16.8f, SIGN_ = 20.6f, SMALL = 23.2f, KNIFE = 25.4f, ROCK = 27.2f, TOP = 31.4f;
const V3 MAN_H(.42f, 0, .66f), WOM_H(-.42f, 0, -.66f), PATCH(-8, 0, 11);
Look adamL, eveL;

V3 mark(V3 c, V3 chalk, float d, float w, float rough) { return mix3(c, chalk, (1 - sstep(w * .6f, w, d)) * (0.55f + 0.45f * rough)); }
void setup() {
  // ADAM: sunburnt skin, long dark beard (then clean), orange parka, olive trousers
  adamL.face.skin = hex(0xe8a27c); adamL.hairStyle = H_SHORT; adamL.hair = hex(0x3a2414); adamL.face.brow = hex(0x2a180c); adamL.beard = B_FULL; adamL.beardCol = hex(0x4a2e18);
  adamL.top = hex(0xf0701a); adamL.top2 = hex(0x3a4a50); adamL.pattern = 3; adamL.legs = hex(0x5a6236); adamL.shoes = hex(0x3a2416);
  // EVE: deep brown skin, black ponytail with a gold tie, sky-blue dress over navy
  eveL.face.skin = hex(0x82502f); eveL.face.female = true; eveL.face.lipCol = hex(0xe0584a); eveL.hairStyle = H_PONY; eveL.hair = hex(0x1a1218); eveL.hatCol2 = hex(0xf2c030); eveL.face.brow = hex(0x140c0c);
  eveL.top = hex(0x35a8e0); eveL.top2 = hex(0x1c3a78); eveL.pattern = 7; eveL.legs = hex(0x1c3a78); eveL.shoes = hex(0xf2c030);

  g_epMat = [](const Scene& S, const Part& pt, const GB& g, V3& out, V3& emis, float& spec, float& shin, V3& n) {
    if (pt.tag == 12) {   // the tally wall: exactly 211 marks (42 fives and one)
      float x = g.p.x - BK.x, y = g.p.y; V3 c = hex(0x5a6a62) * (0.75f + .25f * vnoise(x * 1.6f, y * 1.6f) + .05f * vnoise(x * 14, y * 14)); if (y < 1.1f) c = c * .6f;
      const V3 ch = hex(0xf6f0dc); float rough = vnoise(x * 30, y * 30);
      for (int row = 0; row < 8; row++) for (int col = 0; col < 6; col++) {
        int k = row * 6 + col; if (k > 42) break; float x0 = -3.55f + col * 1.23f + .06f * hash1(k * 3.1f), y0 = 7.55f - row * .78f + .05f * hash1(k * 5.7f);
        if (x < x0 - .2f || x > x0 + 1.05f || y > y0 + .15f || y < y0 - .7f) continue;
        int nn = k == 42 ? 1 : 4; for (int j = 0; j < nn; j++) c = mark(c, ch, sdSeg(x, y, x0 + j * .22f + .04f * hash1(k + j * 9.f), y0, x0 + j * .22f + .05f * hash1(k * 2 + j), y0 - .54f), .045f, rough);
        if (nn == 4) c = mark(c, ch, sdSeg(x, y, x0 - .12f, y0 - .46f, x0 + .84f, y0 - .08f), .045f, rough);
      }
      out = c; spec = 0.05f; return true;
    }
    if (pt.tag == 13) {   // arena floor: cracked slabs, a painted ring that only makes sense under the lights
      float r = std::hypot(g.p.x, g.p.z); V3 c = pt.col * (.72f + .22f * vnoise(g.p.x * .7f, g.p.z * .7f) + .12f * vnoise(g.p.x * 6, g.p.z * 6));
      float a = g.p.x / 2.6f, b = g.p.z / 2.6f; float s = std::min(std::fabs(a - std::round(a)), std::fabs(b - std::round(b))); c = c * (.55f + .45f * sstep(.01f, .03f, s + .02f * vnoise(g.p.x * 3, g.p.z * 3)));
      float lit = sstep(LIGHTS, LIGHTS + .3f, S.t); float ring = 1 - sstep(.12f, .16f, std::fabs(r - 4.6f)); c = mix3(c, hex(0xf0c020), ring * (.12f + .8f * lit)); out = c; spec = .15f; return true;
    }
    return false;
  };
  auto B = [](const char* n) { return BUILT[n]; };
  // ---- HOOK: one man, hundreds of marks, a radio that answers
  shot(0, 2.3f, [=](float t) { float p = prog(t, 0, 2.3f); return lookCam(BK + lerpV(V3(.7f, 5.6f, 4.2f), V3(.3f, 5.2f, 3.4f), p), BK + V3(-.75f, 4.0f, -3.4f), 63); });
  // he turns to it
  shot(2.3f, SHAVE, [=](float t) { float p = prog(t, 2.3f, SHAVE); Built a = B("adam"); return lookCam(BK + lerpV(V3(-3.0f, 4.6f, -3.7f), V3(-2.7f, 4.6f, -3.5f), p), a.headPos - V3(.15f, .75f, 0), 52); });
  // the shave: the mirror's view
  shot(SHAVE, PICK, [=](float t) { float p = prog(t, SHAVE, PICK); Built a = B("adam"); return faceCam(a, mixf(3.3f, 2.9f, p), 0.f, .1f, 50, .28f); });
  // outside: ruins, flowers
  shot(PICK, 6.9f, [=](float t) { float p = prog(t, PICK, 6.9f); return lookCam(PATCH + lerpV(V3(-3.4f, 4.6f, 7.4f), V3(-2.6f, 4.2f, 6.6f), p), PATCH + V3(.8f, 2.4f, -1.0f), 60); });
  // the hand: a flower... and a sharp stone
  shot(6.9f, RUN, [=](float t) { float p = prog(t, 6.9f, RUN); return lookCam(PATCH + lerpV(V3(2.0f, 2.3f, 7.0f), V3(1.8f, 2.0f, 6.4f), p), PATCH + V3(.75f, 1.35f, 1.7f), 44); });
  // he runs, she waits
  shot(RUN, 10.5f, [=](float t) { Built a = B("adam"); float p = prog(t, RUN, 10.5f); V3 d = norm(V3(WOM_H.x - a.headPos.x, 0, WOM_H.z - a.headPos.z)), rt(-d.z, 0, d.x); return lookCam(V3(a.headPos.x, 6.6f - .4f * p, a.headPos.z) - d * 6.2f + rt * 3.0f, mix3(a.headPos, WOM_H + V3(0, 4, 0), .55f) - V3(0, 1.3f, 0) + rt * .3f, 58); });
  shot(10.5f, HUG, [=](float t) { float p = prog(t, 10.5f, HUG); return lookCam(lerpV(V3(6.0f, 4.9f, 3.9f), V3(5.4f, 4.8f, 3.5f), p), V3(-.5f, 3.3f, .1f), 54); });
  // the embrace
  shot(HUG, 13.8f, [=](float t) { float p = prog(t, HUG, 13.8f); float a = 1.75f - .3f * p; return lookCam(V3(std::sin(a) * 8.0f, 4.4f, std::cos(a) * 8.0f), V3(0, 3.0f, 0), 54); });
  // L2 at his ear
  shot(13.8f, 15.5f, [=](float t) { float p = prog(t, 13.8f, 15.5f); return lookCam(lerpV(V3(-2.5f, 5.1f, 2.9f), V3(-2.3f, 5.0f, 2.6f), p), WOM_H + V3(.25f, 4.5f, .2f), 48); });
  shot(15.5f, LIGHTS, [=](float t) { float p = prog(t, 15.5f, LIGHTS); return lookCam(lerpV(V3(3.0f, 4.9f, -2.3f), V3(2.7f, 4.9f, -2.1f), p), MAN_H + V3(-.25f, 4.5f, -.2f), 48); });
  // LIGHTS
  shot(LIGHTS, 18.6f, [=](float t) { float p = prog(t, LIGHTS, 18.6f); return lookCam(lerpV(V3(2.4f, 2.2f, 9.6f), V3(2.0f, 2.0f, 8.6f), p), V3(-.4f, 6.6f, 0), 68); });
  // from the seats
  shot(18.6f, SIGN_, [=](float t) { float p = prog(t, 18.6f, SIGN_); return lookCam(V3(-.813f, 0, -.582f) * mixf(46.f, 44.8f, p) + V3(0, mixf(18.4f, 17.6f, p), 0), V3(0, 5.5f, 0), mixf(42, 34, p)); });
  // the sign
  shot(SIGN_, SMALL, [=](float t) { float p = prog(t, SIGN_, SMALL); return lookCam(lerpV(V3(0, 4.6f, 9.4f), V3(0, 5.2f, 6.4f), p), V3(0, 12.4f, -26), 60); });
  shot(SMALL, KNIFE, [=](float t) { float p = prog(t, SMALL, KNIFE); return lookCam(lerpV(V3(0, 12.5f, 3.f), V3(0, 11.9f, -2.5f), p), V3(0, mixf(13.8f, 12.0f, p), -27), 52); });
  // her hand behind his back
  shot(KNIFE, ROCK, [=](float t) { float p = prog(t, KNIFE, ROCK); return lookCam(lerpV(V3(-2.9f, 6.2f, 5.6f), V3(-2.2f, 5.6f, 4.7f), p), V3(-.05f, 3.75f, 1.3f), 46); });
  // his hand behind hers
  shot(ROCK, 29.0f, [=](float t) { float p = prog(t, ROCK, 29.0f); return lookCam(lerpV(V3(2.9f, 6.2f, -5.6f), V3(2.2f, 5.6f, -4.7f), p), V3(.05f, 3.8f, -1.3f), 46); });
  // L3, L4
  shot(29.0f, 30.35f, [=](float t) { float p = prog(t, 29.0f, 30.35f); return lookCam(lerpV(V3(2.4f, 4.9f, -2.2f), V3(2.2f, 4.9f, -2.0f), p), MAN_H + V3(-.2f, 4.5f, -.2f), 48); });
  shot(30.35f, TOP, [=](float t) { float p = prog(t, 30.35f, TOP); return lookCam(lerpV(V3(-2.4f, 4.9f, 2.2f), V3(-2.2f, 4.9f, 2.0f), p), WOM_H + V3(.2f, 4.5f, .2f), 48); });
  // both hands rise
  shot(TOP, END, [=](float t) { float p = prog(t, TOP, 33.2f); return lookCam(lerpV(V3(-9.6f, 5.6f, .3f), V3(-8.7f, 5.2f, .1f), p), V3(0, 3.7f, 0), 60); });
}

// ---------------------------------------------------------------- props
Xf scl(V3 s) { M3 m; m.c0 = V3(s.x, 0, 0); m.c1 = V3(0, s.y, 0); m.c2 = V3(0, 0, s.z); return R(m); }
void flower(std::vector<Part>& o, Xf at, int k, float h = .9f) {
  const uint32_t pal[] = {0xe8302a, 0xf6c21a, 0xf04a9a, 0xf6f2f0, 0xb050e0}; V3 c = hex(pal[k % 5]);
  o.push_back(P(V3(.035f, h / 2, .035f), .01f, at * T(V3(0, h / 2, 0)), hex(0x2f8a34), PLAIN, 2));
  Part f = P(V3(.17f, .06f, .17f), .05f, at * TR(V3(0, h, 0), rotX(.25f)), c); f.shape = 1; f.res = 10; o.push_back(f); Part m = P(V3(.07f, .08f, .07f), .03f, at * TR(V3(0, h, 0), rotX(.25f)), k % 5 == 1 ? hex(0x8a4a10) : hex(0xf6d040)); m.shape = 1; m.res = 8; o.push_back(m);
  o.push_back(P(V3(.12f, .02f, .05f), .01f, at * TR(V3(.1f, h * .45f, 0), rotZ(.5f)), hex(0x3aa040), PLAIN, 2));
}
void stone(std::vector<Part>& o, Xf at) {   // a long, sharp shard
  Part a = P(V3(.2f, .2f, .13f), .015f, at * T(V3(0, .42f, 0)) * scl(V3(.9f, 2.5f, 1)) * R(rotZ(PI / 4)), hex(0xaab4bc), STONE); a.spec = .6f; o.push_back(a);
  o.push_back(P(V3(.17f, .17f, .16f), .02f, at * T(V3(.05f, .1f, 0)) * scl(V3(1, 1.6f, 1)) * R(rotZ(PI / 4 + .2f)), hex(0x7a848c), STONE));
}
void bouquet(std::vector<Part>& o, Xf at, bool st) {
  for (int k = 0; k < 6; k++) { float a = k * 1.05f; flower(o, at * R(rotY(a) * rotX(.36f)), k, .8f + .12f * hash1(k * 3.f)); }
  if (st) stone(o, at * TR(V3(0, .28f, 0), rotY(.4f)));
}
void knife(std::vector<Part>& o, Xf at) {
  o.push_back(P(V3(.07f, .26f, .09f), .03f, at * T(V3(0, .0f, 0)), hex(0x5a2a14), PLAIN)); o.push_back(P(V3(.06f, .04f, .17f), .02f, at * T(V3(0, .28f, 0)), hex(0x9a9a9a), METAL));
  Part b = P(V3(.03f, .5f, .13f), .01f, at * T(V3(0, .8f, 0)), hex(0xe8f0f6), METAL); b.emis = V3(.12f, .14f, .16f); o.push_back(b);
  Part tp = P(V3(.092f, .092f, .03f), .005f, at * T(V3(0, 1.3f, 0)) * scl(V3(1, 1.7f, 1)) * R(rotY(PI / 2) * rotZ(PI / 4)), hex(0xe8f0f6), METAL); tp.emis = V3(.12f, .14f, .16f); o.push_back(tp);
}

void bunker(Scene& S, float t) {
  auto& o = S.parts; RoomOpt R0; R0.floorKind = CONCRETE; R0.floor = hex(0x6a6258); R0.wallKind = CONCRETE; R0.wallA = hex(0x4a5a58); R0.ceil = hex(0x2a3030); addRoom(o, BK, 5, 4.6f, 8.4f, R0);
  { Part w = box(BK + V3(0, 4.2f, -4.58f), V3(5, 4.2f, .05f), hex(0x5a6a62)); w.tag = 12; w.r = .01f; o.push_back(w); }
  // table and radio (left), bunk (right), pipe, tins
  o.push_back(box(BK + V3(-2.9f, 2.3f, -3.1f), V3(1.7f, .1f, 1.0f), hex(0x9a6a3a), WOOD)); for (int s = -1; s <= 1; s += 2) o.push_back(box(BK + V3(-2.9f + s * 1.5f, 1.1f, -3.1f), V3(.1f, 1.1f, .9f), hex(0x6a4624), WOOD));
  V3 rd = BK + V3(-2.7f, 2.4f, -2.9f); o.push_back(box(rd + V3(0, .55f, 0), V3(.95f, .55f, .4f), hex(0xb8402a), PLAIN, .1f)); o.push_back(box(rd + V3(-.35f, .55f, .4f), V3(.42f, .38f, .03f), hex(0x2a2420)));
  for (int k = 0; k < 4; k++) o.push_back(box(rd + V3(-.35f, .32f + k * .16f, .43f), V3(.36f, .03f, .02f), hex(0xc8b890))); o.push_back(box(rd + V3(.8f, 1.9f, 0), V3(.03f, .9f, .03f), hex(0xd0d0d0), METAL));
  bool on = speaking("L1", t, .15f); Part led = box(rd + V3(.45f, .82f, .41f), V3(.28f, .12f, .03f), hex(0xffa020)); led.emis = V3(2.6f, 1.2f, .2f) * (on ? .5f + .8f * talk("L1", t) : .15f); o.push_back(led);
  for (int k = 0; k < 2; k++) { Part kn = P(V3(.12f, .05f, .12f), .02f, TR(rd + V3(.3f + k * .32f, .38f, .42f), rotX(PI / 2)), hex(0xe8d8b0)); kn.shape = 1; o.push_back(kn); }
  for (int k = 0; k < 3; k++) { Part tin = P(V3(.2f, .28f, .2f), .03f, T(BK + V3(-4.1f + k * .45f, 2.68f, -3.6f + (k & 1) * .4f)), hex(k == 1 ? 0x3a8a5a : 0xc8a040)); tin.shape = 1; o.push_back(tin); }
  o.push_back(box(BK + V3(3.6f, 1.2f, -2.0f), V3(1.2f, .15f, 2.4f), hex(0x3a4a50), METAL)); o.push_back(box(BK + V3(3.6f, 1.5f, -2.0f), V3(1.1f, .2f, 2.3f), hex(0x4a6a8a), FABRIC, .12f)); o.push_back(box(BK + V3(3.6f, 1.8f, -3.9f), V3(.8f, .2f, .4f), hex(0xe0d8c8), FABRIC, .12f));
  { Part pi = P(V3(.12f, 4.2f, .12f), .02f, T(BK + V3(4.6f, 4.2f, -4.2f)), hex(0x8a5a3a), METAL); pi.shape = 1; o.push_back(pi); }
  float sw = .25f * std::sin(t * 1.6f); V3 bl = BK + V3(sw, 7.0f, .2f); o.push_back(box(BK + V3(sw * .5f, 7.8f, .2f), V3(.02f, .7f, .02f), hex(0x101010))); Part bu = P(V3(.16f, .2f, .16f), .1f, T(bl), hex(0xfff0c0)); bu.shape = 1; bu.emis = V3(2.4f, 1.8f, 1.f); bu.noShadow = true; o.push_back(bu);
  S.hasSpot = true; S.spot.pos = bl + V3(0, 1.f, .6f); S.spot.dir = norm(BK + V3(0, 1.5f, -2.6f) - S.spot.pos); S.spot.col = V3(1.5f, 1.15f, .72f) * .95f; S.spot.cosIn = std::cos(.8f); S.spot.cosOut = std::cos(1.25f);
  S.points.push_back({bl, V3(1.4f, 1.0f, .6f) * .55f, .06f}); S.points.push_back({rd + V3(.3f, 1.2f, 1.2f), V3(1.8f, .8f, .15f) * (on ? 1.1f : .25f), .35f}); S.points.push_back({BK + V3(-2.2f, 6.2f, -2.6f), V3(1.3f, 1.05f, .8f) * (t > 2.3f && t < SHAVE ? 1.1f : .2f), .06f}); S.points.push_back({BK + V3(3.6f, 5, 3.4f), V3(.3f, .6f, .8f) * .6f, .05f});
  S.hemiSky = V3(.08f, .09f, .1f); S.hemiGround = V3(.04f, .035f, .03f); S.fogCol = V3(.02f, .025f, .025f); S.fogDen = .004f; S.beamDen = .02f; S.exposure = .95f;
}
void arena(Scene& S, float t) {
  auto& o = S.parts; float L = sstep(LIGHTS, LIGHTS + .15f, t); auto lamp = [&](int i) { return t > LIGHTS + i * .3f ? 1.f : 0.f; };
  { Part f = P(V3(40, .2f, 40), .05f, T(V3(0, -.2f, 0)), hex(0x8a8478)); f.shape = 1; f.res = 48; f.tag = 13; o.push_back(f); }
  // painted-looking ruins: slabs of wall with empty windows, on wooden struts at the back
  for (int i = 0; i < 9; i++) {
    float a = i / 9.f * 2 * PI + .35f, d = 17.f + 4 * hash1(i * 3.f), h = 4.2f + 4.2f * hash1(i * 7.f), w = 2.4f + 1.2f * hash1(i * 11.f); V3 c(std::sin(a) * d, 0, std::cos(a) * d); if (std::fabs(c.x + 8) < 3.5f && c.z > 8) continue;
    const uint32_t pal[] = {0x7a5a4a, 0x5a6a72, 0x8a7a5a}; M3 rm = rotY(a + PI) * rotZ((hash1(i * 5.f) - .5f) * .1f); Xf x = TR(c, rm); V3 col = hex(pal[i % 3]);
    for (int k = 0; k < 3; k++) { float hh = h * (.65f + .35f * hash1(i * 3 + k)); o.push_back(P(V3(w / 3.1f, hh / 2, .3f), .04f, x * T(V3((k - 1) * w * .66f, hh / 2, 0)), col, BRICK, 2)); o.back().col2 = col * .55f; if (hh > 3.8f) o.push_back(P(V3(w / 7, .7f, .32f), .02f, x * T(V3((k - 1) * w * .66f, 2.9f, 0)), hex(0x0a0c14), PLAIN, 2)); }
    o.push_back(P(V3(.1f, h * .55f, .1f), .02f, x * TR(V3(0, h * .4f, -1.4f), rotX(.55f)), hex(0xc09a5a), WOOD, 2));
  }
  for (int i = 0; i < 46; i++) { float a = hash1(i * 2.3f) * 2 * PI, d = 6.5f + 12 * hash1(i * 4.7f), s = .2f + .5f * hash1(i * 6.1f); V3 c(std::sin(a) * d, s * .3f, std::cos(a) * d); if (len(c - PATCH) < 4.5f || (std::fabs(c.x + 4) < 4 && c.z > 2)) continue;
    o.push_back(P(V3(s, s * .5f, s * .8f), .05f, TR(c, rotY(i) * rotX(.3f * hash1(i))), hex(i % 3 ? 0x8a8074 : 0x9a5a44), STONE, 2)); }
  // the dead fountain
  { Part b = P(V3(3.2f, .5f, 3.2f), .1f, T(V3(1.4f, .5f, -7.4f)), hex(0x9a948a), STONE); b.shape = 1; b.res = 24; o.push_back(b); b.h = V3(2.8f, .1f, 2.8f); b.xf = T(V3(1.4f, .98f, -7.4f)); b.col = hex(0x2a2a30); o.push_back(b); b.h = V3(.5f, 1.4f, .5f); b.xf = T(V3(1.4f, 1.8f, -7.4f)); b.col = hex(0x9a948a); b.res = 14; o.push_back(b); b.h = V3(1.4f, .15f, 1.4f); b.xf = TR(V3(1.4f, 3.2f, -7.4f), rotZ(.12f)); o.push_back(b); }
  { Part gp = P(V3(3.7f, .04f, 3.4f), .02f, T(PATCH + V3(0, .02f, 1.3f)), hex(0x4a7a34), GRASS); gp.shape = 1; gp.res = 20; o.push_back(gp); }
  // wild flowers among the rubble
  int np = t > 7.35f ? 6 : t > 6.3f ? 3 : 0;
  if (t < HUG) for (int i = 0; i < 26; i++) { V3 c = PATCH + V3((hash1(i * 3.3f) - .5f) * 5.0f, 0, .4f + (hash1(i * 5.9f) - .3f) * 4.0f); if (std::hypot(c.x - PATCH.x, c.z - PATCH.z) < 1.0f || (std::fabs(c.x - PATCH.x - .9f) < 1.1f && c.z > PATCH.z + .9f)) continue; flower(o, TR(c, rotZ((hash1(i) - .5f) * .3f)), i, .6f + .4f * hash1(i * 8.f)); }
  if (t < 7.35f && t > PICK) flower(o, T(PATCH + V3(.35f, 0, 1.75f)), 0, .95f);
  if (t < 7.8f && t > PICK) stone(o, TR(PATCH + V3(.95f, .02f, 2.0f), rotZ(-.7f)));
  (void)np;
  if (t < LIGHTS) {   // the false night: a painted moon and a few stars
    Part m = P(V3(2.2f, .1f, 2.2f), .05f, TR(V3(-13, 21, -34), rotX(PI / 2 + .3f)), hex(0xf0f0ff)); m.shape = 1; m.res = 28; m.emis = V3(1.0f, 1.05f, 1.25f); m.noShadow = true; o.push_back(m);
    for (int i = 0; i < 50; i++) { float a = hash1(i * 1.9f) * 2 * PI; Part s = box(V3(std::sin(a) * 38, 9 + 24 * hash1(i * 7.3f), std::cos(a) * 38), V3(.09f, .09f, .09f), hex(0xffffff), PLAIN, .02f, 2); s.emis = V3(1.f, 1.1f, 1.4f); s.noShadow = true; o.push_back(s); }
  } else {
    // the glass, the tiers, the watchers
    for (int i = 0; i < 24; i++) { float a = (i + .5f) / 24 * 2 * PI; Part g = P(V3(3.9f, 13, .06f), .02f, TR(V3(std::sin(a) * 29.5f, 13, std::cos(a) * 29.5f), rotY(a)), hex(0xa8d8f8), PLAIN, 2); g.alpha = .13f; g.emis = V3(.1f, .2f, .28f); g.noShadow = true; o.push_back(g);
      float b = i / 24.f * 2 * PI; Part f = P(V3(.12f, 13, .15f), .02f, TR(V3(std::sin(b) * 29.5f, 13, std::cos(b) * 29.5f), rotY(b)), hex(0x8ab0c8), METAL, 2); f.noShadow = true; o.push_back(f); }
    for (int tier = 0; tier < 6; tier++) {
      float d = 32.5f + tier * 2.7f, y = 1.4f + tier * 3.3f;
      for (int i = 0; i < 24; i++) { float a = (i + .5f) / 24 * 2 * PI; if (t > 18.55f && t < SIGN_ && tier > 3 && std::sin(a) * -.813f + std::cos(a) * -.582f > .7f) continue; Part st = P(V3(d * .137f, .5f, 1.4f), .05f, TR(V3(std::sin(a) * d, y - .5f, std::cos(a) * d), rotY(a)), hex(0x3a3a5a), PLAIN, 2); st.noShadow = true; if (tier % 2) st.col = hex(0x4a3a62); o.push_back(st); }
      int N = 54 + tier * 4;
      for (int i = 0; i < N; i++) {
        float id = tier * 100.f + i, a = (i + .5f * (tier & 1) + .3f * hash1(id)) / N * 2 * PI; if (std::cos(a) > .62f && tier > 2) continue; if (t > 18.55f && t < SIGN_ && tier > 3 && std::sin(a) * -.813f + std::cos(a) * -.582f > .8f) continue;
        const uint32_t pal[] = {0x5ac07a, 0x8a6ae0, 0x40b0b8, 0xd07ab0, 0xa8c050}; V3 c = hex(pal[(int)(hash1(id * 1.7f) * 5) % 5]); float s = .95f + .3f * hash1(id * 2.9f);
        float bob = .12f * std::sin(t * (2.2f + hash1(id)) + id), look = .25f * std::sin(t * .7f + id); Xf x = TR(V3(std::sin(a) * d, y + bob, std::cos(a) * d), rotY(a + PI + look));
        auto add = [&](V3 h, float r, V3 p, V3 col, V3 em = V3()) { Part q = P(h * s, r, x * T(p * s), col, PLAIN, 2); q.emis = em; q.noShadow = true; q.spec = .1f; o.push_back(q); };
        add(V3(.7f, .9f, .5f), .1f, V3(0, .9f, 0), c * .55f); add(V3(.92f, .75f, .7f), .25f, V3(0, 2.5f, 0), c);
        for (int e = -1; e <= 1; e += 2) add(V3(.26f, .34f, .06f), .05f, V3(e * .42f, 2.55f, .7f), hex(0x08080c), V3(1.5f, 1.45f, .9f)), add(V3(.1f, .2f, .05f), .03f, V3(e * .42f, 2.5f, .76f), hex(0x050508));
        if (hash1(id * 4.1f) > .5f) for (int e = -1; e <= 1; e += 2) add(V3(.07f, .4f, .07f), .03f, V3(e * .4f, 3.5f, 0), c * .8f);
        if (hash1(id * 6.3f) > .75f) { add(V3(.2f, .75f, .2f), .06f, V3(.95f, 2.1f + .3f * std::sin(t * 5 + id), .2f), c * .7f); }
      }
    }
    // floodlights
    for (int i = 0; i < 6; i++) { float a = (i - 2.5f) * .42f + PI; V3 p(std::sin(a) * 27, 27.5f, std::cos(a) * 27); Part f = P(V3(2.6f, 1.3f, .3f), .1f, TR(p, rotY(a + PI) * rotX(.6f)), hex(0x202428), PLAIN, 2); f.emis = V3(3.4f, 3.5f, 3.6f) * lamp(std::abs(i * 2 - 5) / 2); f.noShadow = true; o.push_back(f); }
    // the signs
    if (t > LIGHTS + 1.6f) {
      o.push_back(box(V3(0, 15.0f, -27.6f), V3(7.1f, 6.5f, .3f), hex(0x20242e))); o.back().noShadow = true; o.back().spec = 0;
      Part a = sign(V3(0, 18.2f, -27.1f), V3(6.7f, 2.9f, .1f), 0, hex(0x081018), hex(0xbfeaff), "HOMO SAPIENS|MATING TRIAL|#212", true, hex(0x04121e)); a.noShadow = true; a.spec = 0; o.push_back(a);
      Part b = sign(V3(0, 11.9f, -27.1f), V3(6.7f, 2.9f, .1f), 0, hex(0x180808), hex(0xff5a4a), "PREVIOUS 211|PAIRS KILLED|EACH OTHER", true, hex(0x200606)); b.noShadow = true; b.spec = 0; o.push_back(b);
    }
  }
  S.hasSpot = true;
  if (t < LIGHTS) { S.spot.pos = V3(-14, 26, -6 + 14); S.spot.dir = norm(V3(-3, 0, 4) - S.spot.pos); S.spot.col = V3(.62f, .78f, 1.25f) * 1.5f; S.spot.cosIn = std::cos(.5f); S.spot.cosOut = std::cos(.8f);
    S.points.push_back({PATCH + V3(2, 6, 5), V3(1.3f, .75f, .5f) * .8f, .03f}); S.points.push_back({PATCH + V3(1.5f, 3.f, 6.5f), V3(1.1f, .9f, .75f) * (t < RUN ? .8f : 0.f), .05f}); S.points.push_back({V3(-4, 7, 6), V3(1.2f, .7f, .5f) * .55f, .03f}); S.points.push_back({V3(4, 6.5f, -4), V3(1.1f, .8f, .65f) * .75f, .03f});
    S.hemiSky = V3(.1f, .13f, .26f); S.hemiGround = V3(.06f, .05f, .06f); S.fogCol = V3(.018f, .028f, .075f); S.fogDen = .012f; S.beamDen = 0; S.exposure = 1.f;
  } else { S.spot.pos = V3(5, 30, 9); S.spot.dir = norm(V3(0, 0, 0) - S.spot.pos); S.spot.col = V3(1.25f, 1.28f, 1.3f) * (.5f + .7f * L); S.spot.cosIn = std::cos(.3f); S.spot.cosOut = std::cos(.62f);
    S.points.push_back({V3(0, 16, -26), V3(.8f, 1.f, 1.5f) * 1.8f * L, .006f}); S.points.push_back({V3(-8, 5, 4), V3(.5f, .7f, 1.2f) * .5f, .03f}); S.points.push_back({V3(8, 5, -4), V3(1.2f, .7f, .5f) * .45f, .03f});
    S.points.push_back({V3(0, 18, 26), V3(.9f, .8f, 1.3f) * 1.2f * L, .008f});
    S.hemiSky = V3(.15f, .16f, .2f); S.hemiGround = V3(.08f, .08f, .09f); S.fogCol = V3(.03f, .03f, .06f); S.fogDen = .004f; S.beamDen = 0; S.exposure = .85f; }
}
// the bent forearm of an embrace: lies across the partner's back; returns the hand frame (y up, z away from the back)
Xf forearm(std::vector<Part>& o, const Look& L, V3 who, float yaw, float lift, float t) {
  Xf root = TR(who, rotY(yaw)); V3 c(-.62f, 3.62f + lift * .85f, 2.02f + lift * (t > TOP ? .38f : .12f));
  Part p = P(V3(.36f, .98f, .36f), .06f, root * TR(c, rotZ(PI / 2 + .1f)), L.top, LIMB); p.col2 = L.face.skin; p.skinFrac = .2f; o.push_back(p);
  return root * T(c + V3(.72f, -.05f, .36f));
}

Scene build(float t) {
  Scene S; auto& o = S.parts; bool in = t < PICK;
  if (in) bunker(S, t); else arena(S, t);
  Look A = adamL, E = eveL; Pose a, e; bool hug = t >= HUG - .05f; Face &fa = A.face, &fe = E.face;
  float lift = kf(t, {{KNIFE, 0}, {ROCK + 1.5f, .15f}, {TOP, .2f}, {TOP + .5f, .3f}, {32.6f, 1.0f}});
  if (in) {
    fa.lidTop = .15f; fa.mouthCurve = -.4f;
    if (t < SHAVE) {   // sitting at the table, back to us; the radio speaks and he turns
      float tu = kf(t, {{1.0f, 0}, {1.5f, 1}}); a.pos = BK + V3(.95f, 0, -1.7f); a.yaw = mixf(PI, PI + .85f, tu); a.headYaw = .45f * tu; a.armRp = -.12f + .05f * std::sin(t * 2) - .5f * tu; a.armLp = mixf(-2.0f - .1f * std::sin(t * 14) * (t < .8f), -.5f, tu); a.lean = .05f;   // he was about to scratch a mark
      if (t < 1.4f) { } fa.eyeScale = 1.22f; fa.browRaise = .9f; fa.browAngle = .6f; fa.mouthOpen = t > 2.3f ? .35f + .1f * std::sin(t * 6) : .2f; fa.tremble = .3f; blinkFace(fa, t, 2);
    } else {
      a.pos = BK + V3(2.4f, 0, 1.4f); a.yaw = -PI / 2; float s = t - SHAVE; bool foam = s < 1.15f; A.beard = foam ? B_FULL : B_NONE; if (s > .1f) A.beardCol = hex(0xf8f8fc);
      if (s < .1f) A.beardCol = adamL.beardCol; fa.stubble = !foam;
      a.armRp = -2.35f + .16f * std::sin(t * 9); a.armRr = -.42f; a.headPitch = -.1f; a.headYaw = kf(s, {{0, .1f}, {.5f, -.3f}, {1.0f, .1f}, {1.3f, 0}}); if (!foam) { a.armRp = mixf(-2.2f, -.4f, prog(s, 1.15f, 1.5f)); a.armRr = -.1f; }
      fa.gazeX = foam ? -.3f : 0; fa.lidTop = foam ? .3f : .1f; fa.browRaise = foam ? .1f : .5f; fa.browAngle = .5f; fa.mouthCurve = -.15f; if (!foam) fa.gazeY = .2f; blinkFace(fa, t, 3);
    }
  } else {
    A.beard = B_NONE; fa.stubble = true;
    const V3 P1 = PATCH + V3(1.8f, 0, 1.0f); fa.lidTop = .14f; fa.browAngle = .6f; fa.browRaise = .3f; fa.mouthCurve = -.25f; blinkFace(fa, t, 3);
    if (t < RUN) {
      a.pos = PATCH; a.yaw = .25f; float dn = kf(t, {{PICK, .4f}, {5.8f, 1}, {8.05f, 1}, {8.4f, .3f}}); a.kneel = dn; a.lean = .75f * dn; a.headPitch = .25f * dn; fa.gazeY = -.7f;
      float g = kf(t, {{5.6f, 0}, {6.2f, 1}, {6.5f, .3f}, {7.0f, .3f}, {7.3f, 1}, {7.42f, .7f}, {7.62f, .7f}, {7.78f, 1}, {8.1f, .3f}}); float side = kf(t, {{7.42f, 0}, {7.62f, 1}});
      a.armRp = -.55f - .55f * (1 - g); a.armRr = mixf(-.7f, -.32f, side); a.armLp = -1.1f; a.armLr = .1f;
    } else if (t < HUG) {
      float k = prog(t, RUN, HUG - .1f); V3 q = mix3(P1, MAN_H, k); a.pos = q; a.yaw = mixf(yawTo(P1, MAN_H), PI + 2 * PI * 0, 0); if (k > .85f) a.yaw = mixf(yawTo(P1, MAN_H), PI, prog(k, .85f, 1)); float w = std::sin(t * 13) * (1 - prog(k, .94f, 1));
      a.legLp = w * .85f; a.legRp = -w * .85f; a.armRp = -w * .9f; a.armLp = -1.0f + .15f * w; a.lean = .14f; a.pos.y = .16f * std::fabs(std::cos(t * 13)) * (1 - prog(k, .94f, 1)); fa.browAngle = .9f; fa.browRaise = .8f; fa.mouthOpen = .35f + .15f * std::sin(t * 9);
    } else {
      a.pos = MAN_H; a.yaw = PI; a.armLp = -1.5f; a.armRp = -.25f; a.lean = .02f + .01f * std::sin(t * 1.9f); a.headYaw = -.3f; a.headPitch = .06f;
      fa.browAngle = 1.f; fa.lidTop = t < LIGHTS ? .4f : .12f; fa.tremble = .4f;
    }
    // Eve
    e.pos = WOM_H; e.yaw = t < HUG ? mixf(yawTo(WOM_H, V3(-5, 0, 9)), 0.f, prog(t, 11.2f, 11.9f)) : 0; fe.lidTop = .16f; fe.browAngle = .7f; fe.browRaise = .35f; fe.mouthCurve = -.35f; blinkFace(fe, t, 6);
    if (t < HUG) { e.armLp = .75f; e.armLr = -.25f; e.armRp = mixf(-.1f, -.7f, prog(t, 11.0f, 11.8f)); e.headYaw = .05f * std::sin(t * 1.4f); e.lean = .02f * std::sin(t * 2); fe.gazeX = -.3f; }
    else { e.armLp = -1.5f; e.armRp = -.25f; e.headYaw = -.3f; e.headPitch = .02f; e.lean = .02f + .01f * std::sin(t * 1.9f + 1); fe.mouthOpen = talk("L2 L4", t) * .6f; fe.gazeY = t > 14 && t < LIGHTS ? .8f : 0; fe.gazeX = .3f; }
    if (t > LIGHTS) {
      float up = kf(t, {{LIGHTS + .3f, 0}, {LIGHTS + .8f, 1}, {KNIFE - .3f, 1}, {KNIFE + .3f, 0}}); a.headPitch -= .55f * up; e.headPitch -= .45f * up; a.headYaw = mixf(a.headYaw, -.9f, up * .4f);
      fa.eyeScale = fe.eyeScale = 1 + .24f * (t < KNIFE ? 1 : 0); fa.browRaise = fe.browRaise = .9f;
      if (t > KNIFE) { fa.lidTop = .3f; fe.lidTop = .32f; fa.browAngle = .8f; fe.browAngle = t > 30.2f ? .1f : .5f; fa.gazeX = .8f; fe.gazeX = .8f; fa.browRaise = .1f; fe.browRaise = 0; fa.mouthOpen = talk("L3", t) * .6f; fa.tremble = .5f; fa.mouthCurve = -.5f; }
    } else if (hug) fa.mouthOpen = std::max(0.f, .12f * std::sin(t * 5));
  }
  if (hug && !in) { a.armLp -= .46f * lift; e.armLp -= .46f * lift; }
  Built ba = put(S, "adam", A, a);
  if (in && t >= SHAVE) {   // razor, mirror frame, basin
    Xf h = ba.handR; o.push_back(P(V3(.06f, .3f, .06f), .02f, h * TR(V3(0, -.2f, .1f), rotX(.4f)), hex(0xd03a2a))); o.push_back(P(V3(.26f, .07f, .07f), .02f, h * TR(V3(0, -.5f, .0f), rotX(.4f)), hex(0xe0e8f0), METAL));
    float p = prog(t, SHAVE, PICK); V3 f = fwdOf(ba); V3 c = ba.headPos + f * (mixf(3.3f, 2.9f, p) - 1.1f) + V3(0, .0f, 0);
    M3 rm = rotY(std::atan2(f.x, f.z)); for (int s = -1; s <= 1; s += 2) { Part v = P(V3(.05f, .62f, .03f), .02f, TR(c + rm * V3(s * .305f, 0, 0), rm), hex(0x9a6a34), WOOD); v.noShadow = true; o.push_back(v); v.h = V3(.36f, .05f, .03f); v.xf.t = c + V3(0, s * .52f, 0); o.push_back(v); }
  }
  if (in && t < SHAVE) { Xf h = ba.handL; o.push_back(P(V3(.05f, .22f, .05f), .01f, h * T(V3(0, -.15f, .1f)), hex(0xf6f0dc))); }   // the chalk
  if (!in) {
    if (t < RUN) e.pos = V3(0, -20, 0);
    Built be = put(S, "eve", E, e);
    for (int s = -1; s <= 1; s += 2) o.push_back(P(V3(.05f, .12f, .05f), .03f, be.head * T(V3(s * .66f, -.3f, .05f)), hex(0xf2c030), METAL));
    // his flowers (and the stone inside)
    if (t < RUN) { if (t > 6.2f) { Xf h = ba.handL * TR(V3(0, -.1f, 0), rotX(-PI / 2 - .2f)); int n = t > 7.3f ? 5 : 3; for (int k = 1; k <= n; k++) flower(o, h * R(rotY(k * 1.25f) * rotX(.35f)), k, .8f); }
      if (t > 7.35f && t < 7.6f) flower(o, ba.handR * T(V3(0, -.55f, 0)), 0, .8f); if (t >= 7.8f) stone(o, ba.handR * TR(V3(0, -.05f, .1f), rotX(PI) * rotZ(-.5f))); }
    else if (!hug) { Xf h = ba.handL; bouquet(o, h * TR(V3(0, .0f, 0), rotX(PI / 2 - .35f)), true); }
    else {
      Xf hm = forearm(o, adamL, MAN_H + V3(0, 0, 0), PI, lift, t), hw = forearm(o, eveL, WOM_H, 0, lift, t);
      float tilt = (t > TOP ? .3f : .55f) * lift; Xf bq = hm * TR(V3(0, -.1f, .1f), rotX(-.1f - tilt)); if (t < TOP) bouquet(o, bq, t > KNIFE); else { stone(o, bq * TR(V3(0, .1f, 0), rotY(PI / 2)) * scl(V3(1.15f, 1.15f, 1.15f))); for (int k = 0; k < 6; k++) flower(o, TR(V3(.2f - 1.4f * hash1(k * 2.f), .08f, -2.0f - 1.3f * hash1(k * 5.f)), rotY(k * 2.f) * rotX(1.5f)), k, .8f); } if (t > KNIFE) knife(o, hw * TR(V3(0, .0f, .06f), rotX(-.05f - tilt * 1.1f) * rotY(t > TOP ? 0.f : 1.2f)));
      // his tear
      if (t > 13.2f && t < LIGHTS + .4f) { float k = prog(t, 15.2f, 16.6f); Part tr = P(V3(.045f, .07f, .03f), .03f, ba.head * T(V3(.23f, -.05f - .3f * k, .6f)), hex(0x9adcff)); tr.emis = V3(.1f, .25f, .4f); tr.spec = 1; o.push_back(tr); }
    }
    if (false) { knife(o, be.handL * TR(V3(0, .05f, 0), rotX(PI + .2f))); }
  }
  return S;
}
