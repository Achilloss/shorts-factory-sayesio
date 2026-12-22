// EP 9 - THE ELEVATOR. The lift counts one person. Two are standing in it, without a pulse. The one it counts has not been born yet.
#include "meta.hpp"
#include "lines.hpp"
#include "../episode.hpp"

// ---------------------------------------------------------------- places: the lift as they see it (origin) and the lift as it is (x = +60)
const float HX = 4.3f, HZ = 3.4f, HT = 8.8f, BACK = -HZ + .1f;
const V3 WR(60, 0, 0);
const float JOLT = .22f, DARK = 20.0f, DOORS = 21.2f, WRECK = 23.2f, GHOSTS = 29.0f, ZERO = 32.3f;
Look claireL, frankL, resL, res2L;
enum { PANEL = 100, WRECKP };

bool mats(const Scene& S, const Part& pt, const GB& g, V3& out, V3& emis, float& spec, float& shin, V3& n) {
  V3 p = g.p;
  if (pt.kind == PANEL || pt.kind == WRECKP) {
    float u = std::fabs(n.x) > .5f ? p.z : p.x; float a = (u + 20) / 1.45f; float f = a - std::floor(a); float seam = std::min(f, 1 - f) * 1.45f;
    V3 c = p.y < 2.5f ? pt.col2 : pt.col; if (std::fabs(p.y - 2.5f) < .1f) c = hex(0xd0a050);
    c = c * (.9f + .1f * vnoise(u * 1.5f, p.y * 14)); if (seam < .035f) c = c * .35f; spec = .55f; shin = 34;
    if (pt.kind == WRECKP) { c = c * (.5f + .55f * vnoise(u * 1.3f, p.y * 1.3f)); spec = .15f; float s = vnoise(u * 3 + 4, p.y * 3); if (s > .72f) c = c * .45f; }
    out = c; return true;
  }
  return false;
}
Xf torsoOf(const Pose& p) { M3 m = rotY(p.yaw) * rotX(p.pitch); m.c0 = m.c0 * p.scale; m.c1 = m.c1 * p.scale; m.c2 = m.c2 * p.scale; return TR(p.pos, m) * T(V3(0, 2 - p.kneel * 1.25f, 0)) * R(rotX(p.lean)) * T(V3(0, 1, 0)); }

void setup() {
  g_epMat = mats;
  // CLAIRE: light brown skin, long copper hair, lilac maternity dress, magenta scarf, gold clip
  claireL.face.skin = hex(0xd89a6c); claireL.face.female = true; claireL.face.lipCol = hex(0xb83a56); claireL.face.brow = hex(0x5a2412); claireL.hairStyle = H_LONG; claireL.hair = hex(0xa8421c);
  claireL.top = hex(0xa98af0); claireL.top2 = hex(0x8a68dc); claireL.pattern = 7; claireL.legs = hex(0x3a2a6a); claireL.shoes = hex(0xf2f2f2); claireL.hat = HAT_BAND; claireL.hatCol = hex(0xffc83a);
  // FRANK: pale rosy skin, silver side part, silver moustache, round glasses, emerald suit, red tie
  frankL.face.skin = hex(0xf6c8b0); frankL.face.glasses = true; frankL.face.glassCol = hex(0x202020); frankL.face.wrinkles = true; frankL.face.brow = hex(0x6a6a70); frankL.hairStyle = H_SIDE; frankL.hair = hex(0x9a9ca4); frankL.beard = B_MOUSTACHE; frankL.beardCol = hex(0x8a8c94);
  frankL.top = hex(0x0f7a54); frankL.top2 = hex(0xf4f4f4); frankL.pattern = 4; frankL.legs = hex(0x0c5e42); frankL.shoes = hex(0x3a2214);
  // RESCUERS: orange suits. She: dark skin, black ponytail, red helmet. He: tan, full black beard, yellow helmet
  resL.face.skin = hex(0x7a4a2e); resL.face.female = true; resL.face.lipCol = hex(0x9a4048); resL.hairStyle = H_PONY; resL.hair = hex(0x120e0c); resL.hat = HAT_CAP; resL.hatCol = hex(0xe02020); resL.hatCol2 = hex(0xc01818);
  resL.top = hex(0xff7a1a); resL.top2 = hex(0xe8ff5a); resL.pattern = 3; resL.legs = hex(0x24304a); resL.gloves = true;
  res2L = resL; res2L.face = Face(); res2L.face.skin = hex(0xd8a070); res2L.hairStyle = H_BUZZ; res2L.hair = hex(0x1a120c); res2L.beard = B_FULL; res2L.beardCol = hex(0x1a120c); res2L.hatCol = hex(0xffd020); res2L.hatCol2 = hex(0xe0b010);

  auto B = [](const char* n) { return BUILT[n]; };
  auto shake = [](float t, float t0, float a, float d) { float k = t - t0; return k < 0 ? V3() : V3(std::sin(k * 61), std::cos(k * 53), std::sin(k * 47)) * (a * std::exp(-k / d)); };
  // HOOK: a jolt; two people, one on the counter
  shot(0, 1.75f, [=](float t) { float p = prog(t, 0, 1.75f); V3 s = shake(t, JOLT, .28f, .28f); return lookCam(lerpV(V3(0, 5.0f, 9.8f), V3(0, 5.0f, 8.8f), p) + s, V3(0, 4.9f, -2) + s * .6f, 58, .05f * s.x); });
  shot(1.75f, 2.95f, [=](float t) { float p = prog(t, 1.75f, 2.95f); return lookCam(lerpV(V3(0, 5.6f, 4.6f), V3(0, 5.8f, 3.6f), p), V3(0, 6.7f, BACK), 50); });
  shot(2.95f, 4.95f, [=](float t) { Built m = B("frank"); float p = prog(t, 2.95f, 4.95f); return lookCam(m.headPos + V3(-1.2f, .1f, mixf(5.4f, 4.8f, p)), m.headPos + V3(-.55f, -1.0f, 0), 52); });
  shot(4.95f, 6.95f, [=](float t) { float p = prog(t, 4.95f, 6.95f); return lookCam(lerpV(V3(-3.6f, 8.2f, 6.2f), V3(-3.0f, 8.1f, 5.8f), p), V3(.1f, 2.9f, -1.0f), 62); });
  shot(6.95f, 8.6f, [=](float t) { Built c = B("claire"); float p = prog(t, 6.95f, 8.6f); return lookCam(c.headPos + V3(.9f, .0f, mixf(4.9f, 4.2f, p)), c.headPos - V3(0, 1.0f, 0), 52); });
  // her pulse
  shot(8.6f, 10.2f, [=](float t) { float p = prog(t, 8.6f, 10.2f); return lookCam(lerpV(V3(0.6f, 4.8f, 8.4f), V3(0.4f, 4.6f, 7.4f), p), V3(0, 3.7f, 0), 56); });
  shot(10.2f, 11.5f, [=](float t) { Built w = B("watchC"); float p = prog(t, 10.2f, 11.5f); V3 nz = norm(w.head.m.c2), dn = norm(w.head.m.c1); return lookCam(w.headPos + nz * mixf(2.3f, 1.9f, p) - dn * .7f, w.headPos, 46); });
  // his own
  shot(11.5f, 13.0f, [=](float t) { Built w = B("watchF"); Built m = B("frank"); float p = prog(t, 11.5f, 13.0f); V3 f(-.25f, 0, 1); return lookCam(w.headPos + V3(-.35f, 1.35f, mixf(2.4f, 2.1f, p)), mix3(w.headPos, m.headPos, .42f), 58); });
  // they look at each other; the cracked mirror behind them is empty
  shot(13.0f, 14.4f, [=](float t) { float p = prog(t, 13.0f, 14.4f); return lookCam(lerpV(V3(0, 5.0f, 9.2f), V3(0, 5.0f, 8.2f), p), V3(0, 4.7f, BACK), 54); });
  shot(14.4f, 15.65f, [=](float t) { Built m = B("frank"); float p = prog(t, 14.4f, 15.65f); return faceCam(m, mixf(3.4f, 2.9f, p), .9f, .1f, 48, .4f); });
  // the belly moves
  shot(15.65f, 17.0f, [=](float t) { Built c = B("claire"); float p = prog(t, 15.65f, 17.0f); return lookCam(c.headPos + V3(1.5f, .5f, mixf(5.0f, 4.4f, p)), c.headPos - V3(0, 1.6f, 0), 54); });
  shot(17.0f, 18.3f, [=](float t) { V3 b = BUILT["belly"].headPos; float p = prog(t, 17.0f, 18.3f); return lookCam(b + V3(1.1f, 1.0f, mixf(4.3f, 3.7f, p)), b + V3(0, .3f, 0), 46); });
  shot(18.3f, 19.95f, [=](float t) { Built c = B("claire"); float p = prog(t, 18.3f, 19.95f); return faceCam(c, mixf(3.6f, 3.0f, p), .4f, 0, 46, .4f); });
  // the lights die, they take each other's hand
  shot(19.95f, DOORS, [=](float t) { float p = prog(t, 19.95f, DOORS); return lookCam(lerpV(V3(0, 4.8f, 8.6f), V3(0, 4.9f, 9.2f), p), V3(0, 4.7f, -2), 58); });
  // the doors are forced from outside
  shot(DOORS, WRECK, [=](float t) { float p = prog(t, DOORS, WRECK); V3 s = shake(t, 21.5f, .06f, .3f); return lookCam(WR + lerpV(V3(.3f, 3.2f, -2.4f), V3(.2f, 3.4f, -1.6f), p) + s, WR + V3(0, 3.6f, HZ), 66); });
  // what the torch finds
  shot(WRECK, 25.2f, [=](float t) { float p = prog(t, WRECK, 25.2f); return lookCam(WR + lerpV(V3(.4f, 8.0f, 7.6f), V3(.3f, 7.4f, 6.4f), p), WR + V3(0, 1.4f, -.6f), 60); });
  shot(25.2f, 26.95f, [=](float t) { Built r = B("res"); float p = prog(t, 25.2f, 26.95f); return lookCam(r.headPos + V3(mixf(2.7f, 2.4f, p), .35f, -mixf(3.0f, 2.6f, p)), r.headPos - V3(0, .8f, .3f), 54); });
  shot(26.95f, GHOSTS, [=](float t) { float p = prog(t, 26.95f, GHOSTS); V3 b = BUILT["wbelly"].headPos; return lookCam(b + lerpV(V3(1.0f, 5.6f, 3.4f), V3(.9f, 5.0f, 3.0f), p), b + V3(.7f, .0f, -.1f), 56); });
  // they are still there, watching him leave
  shot(GHOSTS, 31.6f, [=](float t) { float p = prog(t, GHOSTS, 31.6f); return lookCam(WR + lerpV(V3(0, 4.7f, 8.6f), V3(0, 4.6f, 7.4f), p), WR + V3(0, 4.1f, -2), 58); });
  shot(31.6f, END, [=](float t) { float p = prog(t, 31.6f, 33.6f); return lookCam(WR + lerpV(V3(-.2f, 5.6f, 3.4f), V3(-.1f, 5.9f, 2.4f), p), WR + V3(0, 6.7f, BACK), 50, mixf(.03f, .06f, p)); });
}

// ---------------------------------------------------------------- the counter above the mirror
void counter(std::vector<Part>& o, Xf at, const char* num, bool dead, float glow) {
  auto add = [&](Part p) { p.xf = at * p.xf; o.push_back(p); };
  add(box(V3(0, 0, 0), V3(1.7f, .92f, .1f), hex(0x15171c))); o.back().spec = .04f; V3 fg = dead ? hex(0xff3a20) : hex(0xffb020);
  add(sign(V3(0, .6f, .1f), V3(1.5f, .2f, .04f), 0, hex(0x0a0a0a), fg * glow, "PERSONS ON BOARD", true, hex(0x1a0c02)));
  add(sign(V3(0, -.24f, .1f), V3(1.0f, .58f, .04f), 0, hex(0x0a0a0a), fg * (1.35f * glow), num, true, hex(0x1a0c02)));
  o[o.size() - 1].spec = o[o.size() - 2].spec = .02f;
}
const float CR[14][4] = {{.3f, 4.6f, -.55f, 1.5f}, {.3f, 4.6f, .7f, 1.3f}, {.3f, 4.6f, 1.9f, 1.8f}, {.3f, 4.6f, 2.7f, 1.4f}, {.3f, 4.6f, 3.6f, 2.0f}, {.3f, 4.6f, 4.7f, 1.2f}, {.3f, 4.6f, 5.5f, 1.6f},
                         {-.7f, 5.3f, 2.2f, 1.1f}, {-.7f, 5.3f, 3.1f, 1.4f}, {1.2f, 5.6f, .3f, 1.2f}, {1.1f, 4.0f, -.9f, 1.0f}, {-.6f, 3.9f, 3.9f, 1.2f}, {.2f, 6.1f, 1.2f, .5f}, {-1.2f, 5.9f, 1.7f, .7f}};
void cracks(std::vector<Part>& o, V3 c) { for (auto& k : CR) { V3 d(std::cos(k[2]), std::sin(k[2]), 0); Part p = P(V3(k[3] / 2, .018f, .012f), .005f, TR(c + V3(k[0], k[1], BACK + .06f) + d * (k[3] / 2), rotZ(k[2])), hex(0xe8f4ff), PLAIN, 1); p.emis = V3(.22f, .26f, .3f); p.noReflect = true; p.noShadow = true; o.push_back(p); } }

void lift(Scene& S, float t) {
  auto& o = S.parts;
  // light: warm, stutters at the jolt, dies at DARK
  float L = 1; if (t > JOLT && t < 1.0f) L = std::sin(t * 90) > 0 ? .25f : 1.f; if (t > 13.0f && t < 13.2f) L = .4f; if (t > DARK - .1f) L = t < DARK + .35f ? (std::sin(t * 80) > 0 ? .7f : .08f) : .06f;
  V3 wall = hex(0xb4683a), low = hex(0x6a3418);
  auto pan = [&](V3 c, V3 h) { Part p = P(h, .02f, T(c), wall, PANEL, 2); p.col2 = low; o.push_back(p); };
  pan(V3(0, HT / 2, -HZ - .2f), V3(HX, HT / 2, .2f)); pan(V3(-HX - .2f, HT / 2, 0), V3(.2f, HT / 2, HZ)); pan(V3(HX + .2f, HT / 2, 0), V3(.2f, HT / 2, HZ));
  Part f = P(V3(HX, .2f, HZ), .02f, T(V3(0, -.2f, 0)), hex(0x2a5a6a), TILE, 2); f.col2 = hex(0x1c4250); f.pattern = 1; o.push_back(f);
  Part c = P(V3(HX, .2f, HZ), .02f, T(V3(0, HT + .2f, 0)), hex(0x9a8a78), PLAIN, 2); c.noShadow = true; o.push_back(c);
  for (int s = -1; s <= 1; s += 2) { Part l = box(V3(s * 2.0f, HT - .04f, .4f), V3(1.0f, .06f, 1.5f), hex(0xffffff)); l.emis = V3(1.5f, 1.2f, .85f) * L; l.noShadow = true; o.push_back(l); }
  // handrails
  for (int s = -1; s <= 1; s += 2) o.push_back(box(V3(s * (HX - .25f), 3.0f, 0), V3(.09f, .09f, HZ - .3f), hex(0xe0b050), METAL)); o.push_back(box(V3(0, 2.75f, BACK + .22f), V3(HX - .3f, .09f, .09f), hex(0xe0b050), METAL));
  // mirror, broken since the first frame
  Part m = P(V3(2.6f, 1.6f, .04f), .02f, T(V3(0, 4.55f, BACK + .02f)), hex(0x0a0c10), MIRROR, 2); o.push_back(m); S.mirror.on = true; S.mirror.z = BACK + .06f;
  for (int s = -1; s <= 1; s += 2) { o.push_back(box(V3(s * 2.68f, 4.55f, BACK + .06f), V3(.08f, 1.72f, .08f), hex(0xe0b050), METAL)); o.push_back(box(V3(0, 4.55f + s * 1.68f, BACK + .06f), V3(2.7f, .08f, .08f), hex(0xe0b050), METAL)); }
  cracks(o, V3());
  // the doors, seen only in the mirror
  for (int s = -1; s <= 1; s += 2) { Part d = P(V3(HX / 2, HT / 2, .1f), .02f, T(V3(s * HX / 2, HT / 2, HZ + .1f)), hex(0x9aa4ae), PLAIN, 2); d.emis = V3(.17f, .15f, .13f) * (.15f + .85f * L); d.reflectOnly = true; d.noShadow = true; o.push_back(d); }
  { Part d = P(V3(.04f, HT / 2, .02f), .01f, T(V3(0, HT / 2, HZ - .04f)), hex(0x050505), PLAIN, 1); d.reflectOnly = true; d.noShadow = true; o.push_back(d); }
  counter(o, T(V3(0, 7.5f, BACK + .12f)), "1", false, t < .4f ? .5f + .5f * (std::sin(t * 100) > 0) : 1.f);
  // oil, a drop at a time, from a dark seam in the ceiling
  V3 src(.35f, HT, 1.1f); o.push_back(box(src + V3(0, -.03f, 0), V3(.55f, .04f, .55f), hex(0x1a1612), PLAIN, .03f)); o.back().shape = 1; o.push_back(box(src + V3(.45f, -.03f, .2f), V3(.32f, .04f, .32f), hex(0x16120e), PLAIN, .03f)); o.back().shape = 1;
  float ph = std::fmod(t + 1.25f, 2.4f); float y = HT - .15f - (ph > .35f ? 13.f * (ph - .35f) * (ph - .35f) : 0); if (y > .05f) o.push_back(P(V3(.055f, .1f, .055f), .05f, T(V3(src.x, y, src.z)), hex(0x2a2218)));
  float pool = .3f + .02f * t; o.push_back(P(V3(pool, .015f, pool), .01f, T(V3(src.x, .01f, src.z)), hex(0x14100c))); o.back().shape = 1; o.push_back(P(V3(pool * .45f, .014f, pool * .45f), .01f, T(V3(src.x + pool, .01f, src.z + .15f)), hex(0x14100c))); o.back().shape = 1;
  S.hasSpot = true; S.spot.pos = V3(1.0f, 8.6f, 5.2f); S.spot.dir = norm(V3(0, 2.6f, -1.2f) - S.spot.pos); S.spot.col = V3(1.45f, 1.12f, .78f) * 1.15f * L; S.spot.cosIn = std::cos(.75f); S.spot.cosOut = std::cos(1.0f);
  S.points.push_back({V3(-2.5f, 7.6f, 2.5f), V3(1.2f, .85f, .6f) * .55f * L, .03f}); S.points.push_back({V3(4.0f, 7.8f, 4.6f), V3(.35f, .7f, 1.0f) * (.5f * L + .12f), .03f});
  S.points.push_back({V3(0, 6.6f, -1.4f), V3(1.6f, .8f, .15f) * (.35f + (t > DARK ? .35f : 0)), .25f});
  if (t > DARK) S.points.push_back({V3(-1.0f, 8.0f, 5.5f), V3(.35f, .5f, 1.0f) * .9f, .03f});
  S.hemiSky = V3(.1f, .085f, .07f) * (.45f + .55f * L); S.hemiGround = V3(.05f, .035f, .025f) * (.4f + .6f * L); S.fogCol = V3(.02f, .014f, .012f); S.fogDen = .004f; S.beamDen = 0; S.exposure = .84f;
}
void wreck(Scene& S, float t) {
  auto& o = S.parts; bool fromInside = t < WRECK; float open = kf(t, {{DOORS + .1f, 0}, {DOORS + .35f, .07f}, {DOORS + .9f, .1f}, {DOORS + 1.7f, 1}});
  V3 wall = hex(0xa86a44), low = hex(0x5a3018);
  auto pan = [&](V3 c, V3 h, float rz = 0, float rx = 0) { Part p = P(h, .02f, TR(WR + c, rotZ(rz) * rotX(rx)), wall, WRECKP, 2); p.col2 = low; o.push_back(p); };
  pan(V3(0, HT / 2, -HZ - .2f), V3(HX, HT / 2, .2f)); pan(V3(-HX + .15f, HT / 2, 0), V3(.2f, HT / 2 + .3f, HZ), -.13f); pan(V3(HX - .1f, HT / 2, 0), V3(.2f, HT / 2 + .3f, HZ), .16f);
  o.push_back(P(V3(HX + 1, .2f, HZ + 5), .02f, T(WR + V3(0, -.2f, 4)), hex(0x3a4448), CONCRETE, 2));
  if (!fromInside) {
    // ceiling punched in, one slab hanging, cables, beams
    o.push_back(P(V3(2.6f, .14f, 2.4f), .04f, TR(WR + V3(3.5f, 7.7f, -.6f), rotZ(.75f) * rotX(.1f)), hex(0x6a6058), WRECKP)); o.push_back(P(V3(1.9f, .14f, 2.2f), .04f, TR(WR + V3(-3.2f, 8.2f, -1.0f), rotZ(-.35f)), hex(0x6a6058), WRECKP));
    o.push_back(P(V3(.22f, 4.4f, .22f), .03f, TR(WR + V3(3.7f, 3.4f, -2.2f), rotZ(.42f)), hex(0x7a3a28), METAL)); o.push_back(P(V3(.2f, 3.4f, .2f), .03f, TR(WR + V3(-3.5f, 2.6f, -2.3f), rotZ(-.3f)), hex(0x5a5a60), METAL));
    for (int i = 0; i < 5; i++) { float a = std::sin(t * 1.1f + i) * .05f; Part w = P(V3(.05f, 1.2f + .4f * hash1(i), .05f), .03f, TR(WR + V3(i < 2 ? -3.5f + i * .9f : .5f + i * .85f, 8.1f, -2.5f + .5f * hash1(i * 3.f)), rotZ(a)), i & 1 ? hex(0xc02a20) : hex(0x181818)); o.push_back(w); }
    for (int i = 0; i < 26; i++) { float x = (hash1(i * 3.7f) - .5f) * 7.6f, z = -3.0f + 5.6f * hash1(i * 8.1f), s = .12f + .28f * hash1(i * 1.9f); if (std::fabs(x) < 3.4f && z > -2.6f && z < 2.6f && s > .2f) s = .14f; o.push_back(P(V3(s, s * .6f, s * .8f), .04f, TR(WR + V3(x, s * .5f, z), rotY(i) * rotZ(hash1(i) * .7f)), i % 3 ? hex(0x6a625a) : hex(0x8a5434))); }
    // the same mirror, the same cracks, half of it on the floor
    Part m = P(V3(2.6f, 1.6f, .04f), .02f, T(WR + V3(0, 4.55f, BACK + .02f)), hex(0x2c3640), PLAIN, 2); m.spec = .12f; o.push_back(m); cracks(o, WR);
    for (int s = -1; s <= 1; s += 2) o.push_back(box(WR + V3(s * 2.68f, 4.55f, BACK + .06f), V3(.08f, 1.72f, .08f), hex(0xb08a40), METAL));
    for (int i = 0; i < 9; i++) o.push_back(P(V3(.2f + .15f * hash1(i), .02f, .16f), .01f, TR(WR + V3(-2 + i * .5f, .06f, -2.8f + .4f * hash1(i * 5.f)), rotY(i * 1.3f)), hex(0x9ab4c4), METAL, 1));
    counter(o, TR(WR + V3(0, 7.0f, BACK + .16f), rotZ(-.11f)), t < ZERO ? "1" : "0", true, t > ZERO - .35f && t < ZERO ? (std::sin(t * 90) > 0 ? .2f : 1) : 1);
    // two cups, cold
    for (int i = 0; i < 2; i++) { Part c = P(V3(.17f, .26f, .17f), .04f, TR(WR + V3(i ? 2.9f : -2.7f, .2f, 2.2f), rotY(i * 2.f) * rotZ(1.5f)), hex(0xf0ece0)); c.shape = 1; o.push_back(c); }
  } else {
    // dark; two steel leaves pushed apart by a crowbar
    for (int s = -1; s <= 1; s += 2) o.push_back(P(V3(HX / 2, HT / 2, .12f), .02f, T(WR + V3(s * (HX / 2 + open * 2.6f), HT / 2, HZ)), hex(0x4a5058), METAL, 2));
    o.push_back(P(V3(HX, .14f, HZ), .02f, T(WR + V3(0, HT, 0)), hex(0x302a26), PLAIN, 2));
    Part glow = box(WR + V3(0, 4.4f, 12), V3(9, 6, .1f), hex(0x0)); glow.emis = V3(.42f, .6f, .85f) * .2f; glow.noShadow = true; o.push_back(glow);
    if (open < .5f) o.push_back(P(V3(.12f, 1.4f, .12f), .05f, TR(WR + V3(.15f, 3.7f, HZ - .5f), rotX(1.1f) * rotZ(.25f + .12f * std::sin(t * 12))), hex(0xd02a20), METAL));
  }
  S.hasSpot = true; float sw = .35f * std::sin((t - WRECK) * 1.5f);
  if (fromInside) { S.spot.pos = WR + V3(.6f, 5.0f, 9.0f); S.spot.dir = norm(V3(-.05f, -.12f, -1)); S.spot.col = V3(1.2f, 1.25f, 1.3f) * 2.2f; S.spot.cosIn = std::cos(.35f); S.spot.cosOut = std::cos(.6f); S.beamDen = .025f; S.points.push_back({WR + V3(0, 5, 5.5f), V3(.8f, .7f, .6f) * .9f * open, .05f}); S.points.push_back({WR + V3(-1.0f, 6.0f, .5f), V3(1.0f, .8f, .6f) * .9f * open, .03f}); }
  else { S.spot.pos = WR + V3(1.6f, 8.6f, 8.4f); S.spot.dir = norm(WR + V3(sw * (t < 25.2f ? 1 : .2f), 1.2f, -1.0f) - S.spot.pos); S.spot.col = V3(1.3f, 1.28f, 1.15f) * 1.7f; S.spot.cosIn = std::cos(.36f); S.spot.cosOut = std::cos(.62f); S.beamDen = .02f; }
  S.points.push_back({WR + V3(-3, 7, 4), V3(.35f, .55f, 1.0f) * .55f, .02f}); S.points.push_back({WR + V3(0, 6.6f, -1.6f), V3(1.6f, .25f, .1f) * .5f, .2f});
  if (!fromInside) { S.points.push_back({WR + V3(3.5f, 5, 4.5f), V3(1.1f, .5f, .25f) * .5f, .03f}); for (int i = 0; i < 7; i++) S.puffs.push_back({WR + V3(-3 + i * 1.0f + .4f * std::sin(t * .4f + i), 1.2f + 1.1f * hash1(i * 4.f) + .1f * t * hash1(i), -1.5f + 2 * hash1(i * 9.f)), 1.3f, .06f, V3(.16f, .15f, .15f)}); }
  S.hemiSky = V3(.065f, .08f, .11f); S.hemiGround = V3(.03f, .026f, .025f); S.fogCol = V3(.012f, .014f, .02f); S.fogDen = .006f; S.exposure = .88f;
}

// ---------------------------------------------------------------- props on the characters
void belly(std::vector<Part>& o, const char* name, const Look& L, const Pose& p, float kick, float glow, float alpha = 1) {
  Xf b = torsoOf(p) * T(V3(0, -.3f, .42f)); Part q = P(V3(.8f, .68f, .6f) * (1 + .03f * kick), .58f, b, L.top2, PLAIN, 8); q.emis = V3(1.0f, .5f, .2f) * glow; q.alpha = alpha; q.noReflect = L.ghost; o.push_back(q);
  if (kick > .02f) { Part k = P(V3(.2f, .2f, .2f), .19f, b * T(V3(.3f, .16f, .38f + .14f * kick)), L.top2, PLAIN, 6); k.emis = V3(1.0f, .5f, .2f) * glow; k.noReflect = L.ghost; o.push_back(k); }
  BUILT[name].head = b; BUILT[name].headPos = b * V3(0, 0, .4f);
}
void scarf(std::vector<Part>& o, const Pose& p, V3 col, float alpha = 1, bool ghost = true) {
  Xf tx = torsoOf(p); Part a = P(V3(.72f, .15f, .68f), .12f, tx * T(V3(0, .98f, .02f)), col); a.shape = 1; a.alpha = alpha; a.noReflect = ghost; o.push_back(a);
  Part b = P(V3(.2f, .42f, .07f), .05f, tx * TR(V3(.42f, .55f, .54f), rotZ(.12f)), col); b.alpha = alpha; b.noReflect = ghost; o.push_back(b);
}
void watch(std::vector<Part>& o, const char* name, Xf hand, V3 col, const char* txt, bool on, bool ghost, float alpha = 1) {
  Part b = P(V3(.52f, .13f, .52f), .03f, hand * T(V3(0, .5f, 0)), col); b.noReflect = ghost; b.alpha = alpha; o.push_back(b);
  Part c = P(V3(.36f, .33f, .05f), .04f, hand * T(V3(0, .5f, .54f)), hex(0x101216), METAL); c.noReflect = ghost; c.alpha = alpha; o.push_back(c);
  Part s = sign(V3(), V3(.3f, .27f, .03f), 0, hex(0x0a0a0a), hex(0xff3030) * 1.3f, on ? txt : " ", true, hex(0x100404)); s.xf = hand * T(V3(0, .5f, .59f)); s.noReflect = ghost; s.alpha = alpha; o.push_back(s);
  BUILT[name].head = hand; BUILT[name].headPos = hand * V3(0, .5f, .58f);
}
void cup(std::vector<Part>& o, Xf hand, V3 band) { Xf c = hand * R(rotX(PI / 2)) * T(V3(0, .1f, .12f)); Part a = P(V3(.24f, .34f, .24f), .04f, hand * T(V3(0, -.12f, .1f)) * R(rotX(PI / 2)) * T(V3(0, .3f, 0)), hex(0xf6f2e6)); a.shape = 1; a.noReflect = true; o.push_back(a);
  Part b = P(V3(.25f, .13f, .25f), .02f, hand * T(V3(0, -.12f, .1f)) * R(rotX(PI / 2)) * T(V3(0, .28f, 0)), band); b.shape = 1; b.noReflect = true; o.push_back(b); (void)c; }
void tears(std::vector<Part>& o, const Built& b, float t, float a) {
  if (a <= 0) return; for (int s = -1; s <= 1; s += 2) { float k = std::fmod(t * .55f + (s > 0 ? .4f : 0), 1.f); float an = s * .42f; Part p = P(V3(.035f, .07f, .03f), .028f, b.head * TR(V3(std::sin(an) * .655f, -.02f - k * .42f, std::cos(an) * .655f), rotY(an)), hex(0xa8d8ff)); p.emis = V3(.15f, .25f, .35f); p.spec = 1; p.noReflect = true; o.push_back(p);
    Part q = P(V3(.018f, .02f + k * .2f, .012f), .01f, b.head * TR(V3(std::sin(an) * .65f, .02f - k * .2f, std::cos(an) * .65f), rotY(an)), hex(0xc8e8ff)); q.emis = V3(.08f, .14f, .2f); q.noReflect = true; o.push_back(q); }
}
void fade(std::vector<Part>& o, size_t n0, float a, V3 tint) { for (size_t i = n0; i < o.size(); i++) { o[i].alpha = a; o[i].noShadow = true; o[i].emis = o[i].emis + tint; } }

Built putF(Scene& S, const char* n, const Look& L, const Pose& p) { size_t n0 = S.parts.size(); Built b = put(S, n, L, p); S.parts[n0 + 2].textCol = hex(0xd01828); return b; }   // red tie

Scene build(float t) {
  Scene S; g_time = t; auto& o = S.parts;
  if (t < DOORS) {
    lift(S, t);
    float j = t > JOLT ? std::exp(-(t - JOLT) / .35f) * std::sin((t - JOLT) * 14) : 0;
    float reach = kf(t, {{8.7f, 0}, {9.3f, 1}, {11.3f, 1}, {11.6f, 0}}), own = kf(t, {{11.3f, 0}, {11.7f, 1}, {12.9f, 1}, {13.2f, 0}}), face = kf(t, {{12.9f, 0}, {13.3f, 1}, {15.5f, 1}, {15.9f, .55f}, {19.9f, .55f}, {20.3f, 0}}), hold = kf(t, {{20.1f, 0}, {20.6f, 1}});
    // ---------------- Claire
    {
      Look K = claireL; K.ghost = true; Pose p; p.pos = V3(-2.05f, 0, -.7f); p.pos.y = .12f * std::max(0.f, j); p.lean = .12f * j; p.headRoll = .15f * j;
      p.yaw = .12f + .55f * reach + .75f * face; if (t > 15.6f && t < 19.9f) p.yaw = .25f;
      float look = kf(t, {{15.6f, 0}, {16.1f, 1}, {17.9f, 1}, {18.5f, 0}});
      float hb = kf(t, {{6.6f, 0}, {7.1f, 1}, {8.6f, 1}, {9.0f, 0}, {15.4f, 0}, {16.0f, 1}, {19.8f, 1}, {20.2f, 0}});       // hands on the belly
      p.armLp = mixf(-.75f, -.72f, hb); p.armLr = mixf(-.12f, -.62f, hb); p.armRp = mixf(-.12f, -.72f, hb); p.armRr = mixf(.05f, -.62f, hb);
      if (t > 15.6f) { p.armLr = mixf(p.armLr, -.36f, look); p.armRr = mixf(p.armRr, -.36f, look); p.armLp = mixf(p.armLp, -.62f, look); p.armRp = mixf(p.armRp, -.62f, look); }
      p.armRp = mixf(p.armRp, -1.25f, reach); p.armRr = mixf(p.armRr, .05f, reach); p.armRr = mixf(p.armRr, .19f, hold); p.armRp = mixf(p.armRp, -.12f, hold); if (t > 20) p.armLp = -.5f, p.armLr = -.4f;
      p.headPitch = .02f * std::sin(t * 1.7f) + .42f * look + .22f * reach; p.headYaw = -.12f + .1f * std::sin(t * .9f) + .25f * face * (t < 15.6f); p.lean += .012f * std::sin(t * 2);
      K.face.browAngle = .55f; K.face.mouthCurve = -.45f; K.face.gazeX = .2f; if (t > 1 && t < 2.9f) { p.headPitch = -.18f; }
      if (t > 2.9f && t < 6.9f) { p.headYaw = .5f; K.face.gazeX = .5f; }
      if (t > 10.2f && t < 15.6f) { K.face.eyeScale = 1.2f; K.face.browAngle = .9f; K.face.mouthOpen = .18f; }
      if (look > .3f) K.face.gazeY = -.8f, K.face.lidTop = .35f;
      if (t > 16.3f && t < 18.2f) { K.face.browRaise = .8f; K.face.mouthOpen = .25f; }
      if (t > 18.2f) { K.face.browAngle = 1; K.face.browRaise = .5f; K.face.mouthCurve = 0; K.face.lidTop = .3f; K.face.tremble = .8f; K.face.blush = .7f; }
      K.face.mouthOpen = std::max(speaking("L2 L4", t) ? 0.f : K.face.mouthOpen, talk("L2 L4", t) * .75f); blinkFace(K.face, t, 5);
      Built b = put(S, "claire", K, p);
      float k1 = t > 16.3f ? std::exp(-(t - 16.3f) / .22f) * std::sin(std::min(1.f, (t - 16.3f) / .12f) * PI / 2) : 0, k2 = t > 17.45f ? std::exp(-(t - 17.45f) / .3f) * std::sin(std::min(1.f, (t - 17.45f) / .12f) * PI / 2) : 0; float kk = std::max(k1, k2);
      belly(o, "belly", K, p, kk * 1.6f, kk * .5f + (t > 16.3f ? .05f : 0)); scarf(o, p, hex(0xe0308a));
      watch(o, "watchC", b.handR, hex(0xf4f4f4), "0|BPM", t > 10.0f && t < 15.6f, true); if (t < 8.6f && hb < .5f) cup(o, b.handL, hex(0xe0308a)); if (hb < .5f && t >= 8.6f && t < 15.4f) cup(o, b.handL, hex(0xe0308a));
      tears(o, b, t, t > 18.0f ? 1.f : 0);
      if (kk > .05f) S.points.push_back({BUILT["belly"].headPos + V3(.3f, .2f, .9f), V3(1.8f, .9f, .4f) * kk, .3f});
    }
    // ---------------- Frank
    {
      Look K = frankL; K.ghost = true; Pose p; p.pos = V3(2.05f, 0, -.7f); p.pos.y = .12f * std::max(0.f, -j); p.lean = -.1f * j; p.headRoll = .15f * j;
      p.yaw = -.12f - .8f * reach - .75f * face; if (t > 11.4f && t < 12.95f) p.yaw = -.1f;
      float pt = kf(t, {{2.9f, 0}, {3.2f, 1}, {4.7f, 1}, {5.0f, 0}}), shrug = kf(t, {{4.9f, 0}, {5.2f, 1}, {6.6f, 1}, {6.9f, 0}});
      p.armRp = -.7f; p.armRr = -.1f; p.armLp = -.12f - .95f * pt * (.8f + .2f * std::sin(t * 8)); p.armLr = .05f + .35f * pt; p.armLp -= 2.0f * shrug * (.95f + .05f * std::sin(t * 9)); p.armLr += .1f * shrug;
      p.headYaw = .1f * std::sin(t * 1.1f) - .45f * pt * (std::sin(t * 2.4f) > -.4f) + .2f * shrug; p.headPitch = .02f * std::sin(t * 1.9f) - .2f * shrug;
      if (t > 1 && t < 2.9f) p.headPitch = -.18f;
      p.armLp = mixf(p.armLp, -1.12f, reach); p.armLr = mixf(p.armLr, -.1f, reach); p.headPitch += .3f * reach;
      p.armLp = mixf(p.armLp, -1.28f, own); p.armLr = mixf(p.armLr, -.42f, own); p.headPitch += .4f * own; p.headYaw += -.25f * own;
      p.armLr = mixf(p.armLr, .19f, hold); p.armLp = mixf(p.armLp, -.12f, hold);
      K.face.browAngle = -.25f; K.face.mouthCurve = -.35f; if (t > 7) K.face.browAngle = .3f; if (reach > .3f) K.face.gazeY = -.6f;
      if (t > 11.9f) { K.face.browAngle = .85f; K.face.browRaise = .7f; K.face.eyeScale = 1.22f; K.face.mouthOpen = .15f; } if (own > .4f) K.face.gazeY = -.8f;
      if (t > 15.7f) { K.face.eyeScale = 1.0f; K.face.mouthOpen = 0; p.headYaw = -.1f; p.headPitch = .15f; } if (t > 20) { p.headPitch = 0; K.face.lidTop = .3f; }
      K.face.mouthOpen = std::max(speaking("L1 L3", t) ? 0.f : K.face.mouthOpen, talk("L1 L3", t) * .8f); blinkFace(K.face, t, 9);
      Built b = putF(S, "frank", K, p); watch(o, "watchF", b.handL, hex(0x5a3018), "0|BPM", t > 11.7f && t < 15.7f, true); if (t < 20) cup(o, b.handR, hex(0x0f7a54));
    }
    return S;
  }
  wreck(S, t);
  if (t < WRECK) {   // from inside the dark car: two torches coming in
    for (int i = 0; i < 2; i++) { Look K = i ? res2L : resL; Pose p; float k = prog(t, DOORS + .9f, WRECK); p.pos = WR + V3(i ? -1.9f : 1.7f, 0, mixf(7.6f, 6.0f, k) + i * .8f); p.yaw = PI + (i ? -.1f : .1f); p.flashlight = true; p.armLp = -1.35f + .08f * std::sin(t * 3 + i); p.armRp = i ? -1.2f : -.9f; p.armRr = -.2f; p.legLp = .3f * std::sin(t * 8 + i); p.legRp = -p.legLp;
      K.face.browAngle = .4f; K.face.mouthCurve = -.4f; K.face.eyeScale = 1.12f; Built b = put(S, i ? "res2" : "res", K, p); Part l = P(V3(.12f, .1f, .06f), .04f, b.head * T(V3(0, .62f, .72f)), hex(0xffffff)); l.emis = V3(2.2f, 2.1f, 1.8f); l.noShadow = true; o.push_back(l);
      V3 lp = b.handL * V3(0, -.7f, 0); S.puffs.push_back({lp + V3(0, 0, -.3f), .55f, .75f, V3(1.2f, 1.15f, 1.0f)}); }
    return S;
  }
  // ---------------- the two bodies, hand near hand, eyes closed under the dust
  {
    Look K = claireL; K.face.skin = hex(0xb09a8a); K.top = hex(0x8a78b8); K.top2 = hex(0x7664a8); K.hair = hex(0x7a4430); K.face.lipCol = hex(0x8a6068); K.face.lidTop = 1; K.face.browAngle = .5f; K.face.mouthCurve = -.2f;
    Pose p; p.pos = WR + V3(-1.45f, .52f, 2.3f); p.pitch = -PI / 2; p.yaw = -.12f; p.armRr = .5f; p.armLr = .3f; p.headYaw = .25f; p.legLp = -.1f;
    Built b = put(S, "wclaire", K, p); bool baby = t < GHOSTS; float pu = .5f + .5f * std::sin(t * 12); belly(o, "wbelly", K, p, 0, baby ? .10f + .12f * pu : 0); scarf(o, p, hex(0xa83a70), 1, false); watch(o, "wwc", b.handR, hex(0xd0d0d0), "0|BPM", true, false);
    if (baby) S.points.push_back({BUILT["wbelly"].headPos + V3(0, .9f, 0), V3(1.4f, .7f, .3f) * (.4f + .5f * pu), .25f});
    Look F = frankL; F.face.skin = hex(0xb8a8a0); F.top = hex(0x2f6a54); F.legs = hex(0x2a5444); F.hair = hex(0x8a8884); F.face.lidTop = 1; F.face.browAngle = .4f; F.face.mouthCurve = -.3f;
    Pose q; q.pos = WR + V3(2.0f, .52f, 2.0f); q.pitch = -PI / 2; q.yaw = .2f; q.armLr = .45f; q.armRr = .2f; q.headYaw = -.3f; Built c = putF(S, "wfrank", F, q); watch(o, "wwf", c.handL, hex(0x5a3018), "0|BPM", true, false);
    o.push_back(P(V3(1.7f, .14f, .5f), .04f, TR(WR + V3(2.5f, 1.25f, 1.1f), rotY(.3f) * rotZ(.16f)), hex(0x6a6058), CONCRETE));                 // a slab over his legs
  }
  // ---------------- rescuers
  {
    Look K = resL; Pose p; K.face.browAngle = .7f; K.face.browRaise = .6f; K.face.eyeScale = 1.1f; K.face.mouthCurve = -.2f; K.face.mouthOpen = talk("L5", t) * .95f; blinkFace(K.face, t, 3);
    bool carry = t >= GHOSTS;
    if (!carry) { p.pos = WR + V3(-3.35f, 0, 1.1f); p.kneel = 1; p.yaw = PI / 2 - .1f; p.lean = .3f; p.armRp = t < 25.2f || t > 26.95f ? -1.05f : -.45f; p.armLp = t < 25.2f || t > 26.95f ? -1.1f : -.55f; p.armRr = -.15f; p.headPitch = t < 25.2f ? .25f : 0; p.headYaw = kf(t, {{25.0f, 0}, {25.3f, .9f}, {26.6f, .9f}, {26.95f, .1f}}); }
    else { float k = prog(t, GHOSTS + .3f, 30.7f); p.pos = WR + mix3(V3(.0f, 0, 1.4f), V3(4.1f, 0, 7.0f), k * k); p.yaw = .1f + .5f * clampf(k * 3); p.armLp = p.armRp = -1.15f; p.armLr = p.armRr = -.5f; p.headPitch = .35f; p.legLp = .4f * std::sin(t * 6); p.legRp = -p.legLp; K.face.gazeY = -.7f; K.face.browAngle = .8f; }
    if (t < 31.6f && !(carry && t > 31.5f)) {
      Built b = put(S, "res", K, p); Part l = P(V3(.12f, .1f, .06f), .04f, b.head * T(V3(0, .62f, .72f)), hex(0xffffff)); l.emis = V3(1.8f, 1.7f, 1.5f); l.noShadow = true; o.push_back(l);
      if (carry) {   // a small bundle, alive
        Xf bx = torsoOf(p) * T(V3(0, .05f, 1.35f)); o.push_back(P(V3(.95f, .38f, .42f), .3f, bx * R(rotZ(.12f)), hex(0xfff2d8), PLAIN, 6)); Face bf; bf.skin = hex(0xeab088); bf.lidTop = 1; bf.mouthOpen = .5f * std::max(0.f, std::sin(t * 7)); static Look BL; BL.face = bf;
        LOOKPOOL.push_back(BL); Part h = P(V3(.34f, .3f, .34f), .12f, bx * TR(V3(.72f, .25f, .12f), rotX(-.7f) * rotZ(-.5f)), bf.skin, HEAD, 8); h.shape = 1; h.face = &LOOKPOOL.back().face; o.push_back(h);
        S.points.push_back({bx * V3(0, .8f, .8f), V3(1.7f, 1.1f, .6f) * .8f, .25f});
      } else {       // the monitor on the belly
        V3 bl = BUILT["wbelly"].headPos; Part m = P(V3(.72f, .5f, .1f), .05f, TR(bl + V3(1.5f, .55f, .55f), rotY(.12f) * rotX(-.95f)), hex(0xf0f0f0)); o.push_back(m); bool bl2 = std::fmod(t, .45f) < .25f;
        Part s = sign(V3(), V3(.62f, .4f, .03f), 0, hex(0x0a0a0a), hex(0x50ff80) * 1.3f, bl2 ? "BABY *|142 BPM" : "BABY|142 BPM", true, hex(0x021a08)); s.xf = m.xf * T(V3(0, 0, .11f)); o.push_back(s);
        Part w = P(V3(.6f, .03f, .03f), .02f, TR(bl + V3(.7f, .3f, .3f), rotY(-.5f) * rotZ(.2f)), hex(0x303030)); o.push_back(w); Part pad = P(V3(.22f, .06f, .22f), .04f, T(bl + V3(.1f, .18f, 0)), hex(0xf0f0f0)); pad.shape = 1; o.push_back(pad);
      }
    }
  }
  if (t < GHOSTS) { Look K = res2L; Pose p; p.pos = WR + V3(3.3f, 0, 4.9f); p.yaw = yawTo(p.pos, WR + V3(-.5f, 0, .3f)); p.flashlight = true; p.armLp = -1.0f; p.armRp = -.3f; p.headPitch = .35f; K.face.browAngle = .8f; K.face.mouthCurve = -.5f; blinkFace(K.face, t, 13); if (t > 25.1f && t < 26.95f) put(S, "res2", K, p); }
  // ---------------- and the two of them, still standing where they stood
  if (t >= GHOSTS - .1f && t < 33.6f) {
    float a = kf(t, {{GHOSTS, .62f}, {31.6f, .62f}, {32.4f, .5f}, {33.3f, 0}}); 
    for (int i = 0; i < 2; i++) {
      Look K = i ? frankL : claireL; Pose p; p.pos = WR + V3(i ? 1.95f : -1.95f, .15f + .06f * std::sin(t * 1.3f + i), -1.7f); (i ? p.armLr : p.armRr) = .27f; (i ? p.armLp : p.armRp) = -.08f; p.armLr += .02f; p.headPitch = .14f; p.headYaw = (i ? -.1f : .12f) + kf(t, {{GHOSTS, 0}, {31.2f, i ? -.12f : .1f}});
      K.face.browAngle = .8f; K.face.browRaise = .4f; K.face.mouthCurve = -.1f; K.face.lidTop = .25f; K.face.gazeY = -.3f; blinkFace(K.face, t, 21 + i * 4);
      size_t n0 = o.size(); Built b = i ? putF(S, "gfrank", K, p) : put(S, "gclaire", K, p); if (!i) scarf(o, p, hex(0xe0308a)); (void)b; fade(o, n0, a, V3(.05f, .11f, .19f));
    }
    if (t > 31.6f) S.points.push_back({WR + V3(0, 5.5f, 1.5f), V3(.3f, .5f, .9f) * .5f, .05f});
  }
  return S;
}
