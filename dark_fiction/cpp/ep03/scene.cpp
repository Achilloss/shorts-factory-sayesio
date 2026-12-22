// EP 3 - LAST PENALTY. Night stadium under silent ships. The striker misses on purpose so the keeper's nation (where his own kids live) wins. The winners are harvested.
#include "meta.hpp"
#include "lines.hpp"
#include "../episode.hpp"

// ---------------------------------------------------------------- places: goal line at z = 0, the penalty spot at z = 13, blue stand on -x, red stand on +x, the city far away
const V3 SPOTB(0, 0.45f, 13), KLINE(0, 0, 0.9f), KTALK(0.5f, 0, 10.9f), SPOS(-0.1f, 0, 15.6f), HUGS(-0.2f, 0, 15.2f), HUGK(0.25f, 0, 13.75f), CITY(400, 0, 0);
const float KICK = 15.9f, BLUEWIN = 17.2f, BEAM = 22.6f, C0 = 24.4f, C1 = 26.2f, HARV = 27.8f, FALL = 30.1f;
const float GW = 5.6f, GH = 6.7f;                         // goal half width, height
const V3 SHIPA(-36, 33, 5), SHIPB(6, 40, -34);
inline V3 rowPos(int i, float z) { return V3(-(18.5f + i * 2.3f), 1.3f + i * 1.9f, z); }
Look strikerL, keeperL, refL, momL, sonL, girlL;
Face fanF[4];
enum { JERSEY = 100, SLEEVE, SHORTS, PITCH, BALL, TOWER, SHIPK };

bool mats(const Scene& S, const Part& pt, const GB& g, V3& out, V3& emis, float& spec, float& shin, V3& n) {
  V3 l = g.l, p = g.p;
  switch (pt.kind) {
    case JERSEY: {                                       // football shirt: number front and back, collar and side stripes
      V3 c = pt.col; float side = sstep(.8f, .84f, std::fabs(l.x)); c = mix3(c, pt.col2, side * .9f);
      c = mix3(c, pt.col2, sstep(.86f, .9f, l.y));
      if (std::fabs(l.z) > .8f) { float s = l.z > 0 ? 1.f : -1.f; float u = (s * l.x) / 1.1f + .5f, v = (l.y + .05f) / 1.5f + .5f; if (u > 0 && u < 1 && v > 0 && v < 1) c = mix3(c, pt.textCol, textMask(pt.text, u, v, .75f, .02f)); }
      out = c; return true; }
    case SLEEVE: out = l.y > 0.1f ? (l.y < 0.2f ? pt.textCol : pt.col) : pt.col2; return true;
    case SHORTS: out = l.y > 0.05f ? pt.col : l.y > -0.25f ? pt.col2 : l.y > -0.72f ? pt.textCol : hex(0x141414); return true;
    case PITCH: {
      V3 c = mix3(hex(0x2f8a3a), hex(0x25722f), ((int)std::floor((p.z + 100) / 3.4f) & 1) ? 1.f : 0.f) * (0.82f + 0.3f * vnoise(p.x * 5, p.z * 5));
      auto ln = [&](float d) { return 1 - sstep(.09f, .14f, std::fabs(d)); };
      float m = 0;
      if (p.z >= -0.1f) m = std::max(m, ln(p.z) * (std::fabs(p.x) < 17 ? 1.f : 0.f));
      if (std::fabs(p.x) < 8.6f && p.z > 0 && p.z < 6) m = std::max(m, std::max(ln(p.z - 5.9f), ln(std::fabs(p.x) - 8.5f)));
      if (std::fabs(p.x) < 14.1f && p.z > 0 && p.z < 18.1f) m = std::max(m, std::max(ln(p.z - 18), ln(std::fabs(p.x) - 14)));
      float r = std::hypot(p.x, p.z - 13); if (p.z > 18) m = std::max(m, ln(r - 9)); m = std::max(m, 1 - sstep(.3f, .36f, r));
      out = mix3(c, hex(0xf0f0ea), m * .9f); spec = .05f; return true; }
    case BALL: {
      V3 d = norm(l); static const float f = 1.618f; float m = 0;
      for (int a = -1; a <= 1; a += 2) for (int b = -1; b <= 1; b += 2) for (int k = 0; k < 3; k++) { V3 q = k == 0 ? V3(0, a, b * f) : k == 1 ? V3(a, b * f, 0) : V3(b * f, 0, a); m = std::max(m, dot(d, norm(q))); }
      out = mix3(hex(0xf6f6f2), hex(0x141414), sstep(.93f, .945f, m)); return true; }
    case TOWER: {
      float u = std::fabs(n.x) > .5f ? p.z : p.x; if (std::fabs(n.y) > .5f) { out = hex(0x1a2030); return true; }
      float a = u / 1.7f, b = p.y / 2.3f; float fa = a - std::floor(a), fb = b - std::floor(b); float lit = hash2(std::floor(a) + pt.pattern * 17, std::floor(b));
      bool w = fa > .2f && fa < .8f && fb > .2f && fb < .75f; out = pt.col;
      if (w && lit > .45f) emis = mix3(hex(0xffc860), hex(0x9ac8ff), lit > .8f ? 1.f : 0.f) * .75f; return true; }
    case SHIPK: { float a = std::atan2(l.x, l.z); float seam = std::fabs(std::sin(a * 12)); float r = std::hypot(l.x, l.z); float ring = std::min(std::fabs(r - .45f), std::fabs(r - .72f));
      out = pt.col * (seam < .06f || ring < .012f ? .35f : 0.85f + .15f * vnoise(a * 9, r * 14)); spec = .6f; shin = 30; return true; }
  }
  return false;
}
// football kit: re-dress the body parts that put() has just pushed (legs, torso, arms are parts n0..n0+4)
Built player(Scene& S, const char* name, const Look& L, const Pose& p, const char* num, V3 numCol, V3 sock) {
  size_t n0 = S.parts.size(); Built b = put(S, name, L, p); V3 skin = L.face.skin;
  for (int i = 0; i < 2; i++) { Part& q = S.parts[n0 + i]; q.kind = SHORTS; q.col = L.legs; q.col2 = skin; q.textCol = sock; }
  Part& tq = S.parts[n0 + 2]; tq.kind = JERSEY; tq.text = num; tq.textCol = numCol; tq.col = L.top; tq.col2 = L.top2;
  for (int i = 3; i < 5; i++) { Part& q = S.parts[n0 + i]; q.kind = SLEEVE; q.col = L.top; q.col2 = L.gloves ? L.top : skin; q.textCol = L.top2; }
  return b;
}

void setup() {
  g_epMat = mats;
  // STRIKER: deep brown skin, black curls, goatee, white headband, red kit number 9
  strikerL.face.skin = hex(0x9a5f3a); strikerL.face.brow = hex(0x120a06); strikerL.hairStyle = H_CURLY; strikerL.hair = hex(0x17100c); strikerL.beard = B_GOATEE; strikerL.beardCol = hex(0x17100c);
  strikerL.top = hex(0xd81e2a); strikerL.top2 = hex(0xffffff); strikerL.legs = hex(0xf4f4f4);
  // KEEPER: fair freckled skin, ginger hair and full ginger beard, lime kit number 1, orange gloves
  keeperL.face.skin = hex(0xf6cfae); keeperL.face.freckles = true; keeperL.face.brow = hex(0x8a3a10); keeperL.hairStyle = H_SIDE; keeperL.hair = hex(0xc8581c); keeperL.beard = B_FULL; keeperL.beardCol = hex(0xb84c16);
  keeperL.top = hex(0xb4e61e); keeperL.top2 = hex(0x161616); keeperL.legs = hex(0x18181c); keeperL.gloves = true;
  // REFEREE: black kit, silver buzz cut, moustache
  refL.face.skin = hex(0xc88a5a); refL.hairStyle = H_BUZZ; refL.hair = hex(0xb8b8b8); refL.beard = B_MOUSTACHE; refL.beardCol = hex(0x8a8a8a); refL.top = hex(0x202028); refL.top2 = hex(0xf2d21c); refL.legs = hex(0x141414);
  // his family, in the blue stand
  momL.face.skin = hex(0xc88a62); momL.face.female = true; momL.face.lipCol = hex(0xb0304a); momL.hairStyle = H_LONG; momL.hair = hex(0x2a160e); momL.top = hex(0x2460e0); momL.top2 = hex(0x9ad0ff); momL.pattern = 3; momL.legs = hex(0xc8b890);
  momL.hat = HAT_BAND; momL.hatCol = hex(0xffd040);
  sonL.face.skin = hex(0xa86a44); sonL.hairStyle = H_CURLY; sonL.hair = hex(0x17100c); sonL.top = hex(0xd81e2a); sonL.top2 = hex(0xffffff); sonL.legs = hex(0x3a5aa0);
  girlL.face.skin = hex(0xb87a50); girlL.face.female = true; girlL.face.lipCol = hex(0xc86a6a); girlL.hairStyle = H_PIGTAILS; girlL.hair = hex(0x2a160e); girlL.top = hex(0xd81e2a); girlL.top2 = hex(0xffffff); girlL.legs = hex(0x3a5aa0);
  const uint32_t fs[4] = {0xf0c49a, 0xb87a4a, 0x7a4a2c, 0xf8d8b8};
  for (int i = 0; i < 4; i++) { fanF[i].skin = hex(fs[i]); fanF[i].browAngle = .6f; fanF[i].mouthCurve = -.5f; fanF[i].lidTop = .1f; }

  auto B = [](const char* n) { return BUILT[n]; };
  // HOOK: number 9 alone with the ball, the goal, the screen, the ship
  shot(0, 2.7f, [=](float t) { float p = prog(t, 0, 2.7f); return lookCam(lerpV(V3(5.4f, 3.2f, 27.5f), V3(4.9f, 2.8f, 25.4f), p), lerpV(V3(-0.8f, 10.0f, 0), V3(-0.8f, 9.0f, 0), p), 64); });
  // the ship scans ONLY the blue stand; they pray
  shot(2.7f, 4.3f, [=](float t) { float p = prog(t, 2.7f, 4.3f); return lookCam(lerpV(V3(-1.5f, 4.0f, 17.0f), V3(-2.8f, 4.4f, 16.0f), p), V3(-24, 11.5f, 5.5f), 66); });
  // the keeper leaves his line and walks up to him
  shot(4.3f, 5.6f, [=](float t) { float p = prog(t, 4.3f, 5.6f); return lookCam(lerpV(V3(3.0f, 5.4f, 20.6f), V3(2.7f, 5.1f, 20.0f), p), V3(0.1f, 3.4f, 8), 56); });
  shot(5.6f, 7.4f, [=](float t) { float p = prog(t, 5.6f, 7.4f); return lookCam(lerpV(V3(12.6f, 4.0f, 14.0f), V3(11.6f, 3.9f, 13.7f), p), V3(0, 3.1f, 13.2f), 62); });
  shot(7.4f, 9.0f, [=](float t) { Built k = B("keeper"); float p = prog(t, 7.4f, 9.0f); return faceCam(k, mixf(3.7f, 3.2f, p), 1.0f, 0.1f, 48, .6f); });
  shot(9.0f, 10.75f, [=](float t) { Built s = B("striker"); float p = prog(t, 9.0f, 10.75f); return faceCam(s, mixf(4.0f, 3.5f, p), -1.2f, 0.f, 50, .7f); });
  // "They live in your country": two kids in dad's red 9 among the blue
  shot(10.75f, 12.5f, [=](float t) { float p = prog(t, 10.75f, 12.5f); V3 c = rowPos(0, 7.4f); return lookCam(lerpV(c + V3(10.0f, 3.0f, 0.6f), c + V3(8.6f, 2.8f, 0.3f), p), c + V3(0, 2.7f, 0), 54); });
  // ball, keeper, screen
  shot(12.5f, 14.0f, [=](float t) { float p = prog(t, 12.5f, 14.0f); return lookCam(lerpV(V3(1.0f, 1.2f, 16.9f), V3(0.8f, 1.1f, 16.1f), p), V3(-.1f, 5.4f, 0), 64); });
  shot(14.0f, 15.3f, [=](float t) { Built s = B("striker"); float p = prog(t, 14.0f, 15.3f); return lookCam(s.headPos + V3(-0.5f, -0.1f, -mixf(4.4f, 3.7f, p)), s.headPos - V3(0, .45f, 0), 46); });
  // the kick: wide on purpose
  shot(15.3f, 16.45f, [=](float t) { float p = prog(t, 15.3f, 16.45f); return lookCam(lerpV(V3(4.4f, 2.6f, 21.4f), V3(4.6f, 2.7f, 21.0f), p), lerpV(V3(-3.2f, 3.2f, 6), V3(1.8f, 3.8f, 6), prog(t, 15.75f, 16.35f)), 62); });
  shot(16.45f, 17.5f, [=](float t) { float p = prog(t, 16.45f, 17.5f); return lookCam(lerpV(V3(7.4f, 2.9f, -7.6f), V3(7.0f, 2.7f, -7.2f), p), V3(4.4f, 3.6f, 3), 68); });
  // BLUE WINS
  shot(17.5f, 18.9f, [=](float t) { float p = prog(t, 17.5f, 18.9f); return lookCam(lerpV(V3(2.8f, 4.4f, 24.5f), V3(2.4f, 4.0f, 23.4f), p), V3(0, 8.0f, 0), 62); });
  shot(18.9f, 20.9f, [=](float t) { float p = prog(t, 18.9f, 20.9f); return lookCam(lerpV(V3(8.2f, 4.2f, 17.4f), V3(7.2f, 4.1f, 16.9f), p), V3(0, 3.6f, 14.5f), 52); });
  shot(20.9f, 22.6f, [=](float t) { Built s = B("striker"), k = B("keeper"); float p = prog(t, 20.9f, 22.6f); return lookCam(s.headPos + V3(-mixf(3.2f, 2.8f, p), .5f, -mixf(2.8f, 2.5f, p)), s.headPos - V3(-.15f, .35f, 0), 48); });
  // the same stand again: the beam comes down and lifts them
  shot(BEAM, C0, [=](float t) { float p = prog(t, BEAM, C0); return lookCam(lerpV(V3(-1.5f, 4.0f, 17.0f), V3(-0.6f, 4.0f, 17.6f), p), lerpV(V3(-24, 11.5f, 5.5f), V3(-24, 14.0f, 5.5f), p), 66); });
  // the blue cities empty into the sky
  shot(C0, C1, [=](float t) { float p = prog(t, C0, C1); return lookCam(CITY + lerpV(V3(6, 30, 84), V3(4, 32, 78), p), CITY + lerpV(V3(0, 30, 0), V3(0, 36, 0), p), 58); });
  // his kids go up
  shot(C1, HARV, [=](float t) { float p = prog(t, C1, HARV); V3 k = BUILT["son"].headPos; return lookCam(rowPos(0, 8) + V3(7.6f, 2.0f, 0.6f), V3(k.x + .2f, k.y - .2f, 7.6f), mixf(58, 54, p)); });
  // HARVEST COMPLETE, two men very small
  shot(HARV, 29.9f, [=](float t) { float p = prog(t, HARV, 29.9f); return lookCam(lerpV(V3(1.4f, 2.6f, 26.4f), V3(1.1f, 2.4f, 25.0f), p), V3(0, 9.0f, 0), 62); });
  // the keeper goes down in front of the empty stand
  shot(29.9f, 31.95f, [=](float t) { float p = prog(t, 29.9f, 31.95f); return lookCam(lerpV(V3(9.4f, 3.4f, 13.6f), V3(8.4f, 3.0f, 13.2f), p), lerpV(V3(0, 4.0f, 12.6f), V3(0, 3.2f, 12.4f), p), 58); });
  shot(31.95f, 34.25f, [=](float t) { Built s = B("striker"); float p = prog(t, 31.95f, 34.25f); return lookCam(s.headPos + V3(-1.0f, mixf(.7f, .35f, p), -mixf(4.0f, 3.3f, p)), s.headPos - V3(0, .85f, 0), 52); });
  shot(34.25f, END, [=](float t) { float p = prog(t, 34.25f, 35.8f); return lookCam(lerpV(V3(13, 15, 24), V3(14, 17, 26), p), V3(-9.0f, 4.0f, 9.5f), 60); });
}

// ---------------------------------------------------------------- crowd
void fan(std::vector<Part>& o, V3 pos, float yaw, V3 shirt, int fk, V3 hair, float ap, float ar, float roll, bool legs, float up) {
  Xf r = TR(pos, rotY(yaw) * rotX(up * .25f) * rotZ(roll)); auto add = [&](V3 h, float rr, Xf x, V3 c, int kind = PLAIN, int res = 2) { Part p = P(h, rr, r * x, c, kind, res); p.noShadow = true; o.push_back(p); };
  if (legs) for (int s = -1; s <= 1; s += 2) add(V3(.46f, 1, .46f), .06f, T(V3(s * .5f, 1, 0)), hex(0x2a3040));
  add(V3(1, 1, .5f), .07f, T(V3(0, 3, 0)), shirt);
  for (int s = -1; s <= 1; s += 2) { Part p = P(V3(.45f, 1, .45f), .06f, r * T(V3(s * 1.48f, 3.8f, 0)) * R(rotX(ap) * rotZ(s * ar)) * T(V3(0, -.85f, 0)), shirt, LIMB, 2); p.col2 = fanF[fk].skin; p.skinFrac = .2f; p.noShadow = true; o.push_back(p); }
  Part h = P(V3(.62f, .58f, .62f), .38f, r * T(V3(0, 4.64f, 0)), fanF[fk].skin, HEAD, 5); h.face = &fanF[fk]; h.noShadow = true; o.push_back(h);
  add(V3(.66f, .16f, .66f), .15f, T(V3(0, 5.14f, -.03f)), hair, PLAIN, 3);
}
float liftOf(float t, float seed) { float a = std::max(0.f, t - BEAM - .35f - seed * 1.1f); return a * a * 1.5f + a * 1.1f; }
void crowd(std::vector<Part>& o, float t) {
  const uint32_t blues[5] = {0x1f56d8, 0x3b9af0, 0x1f56d8, 0xe8ecf4, 0x16307a}; const uint32_t hairs[5] = {0x1a120c, 0x6a3a1a, 0xc89040, 0x2a1a10, 0x8a8a8a};
  if (t > C0 && t < C1) return; if (t > HARV) return;                 // taken: the stand is empty
  for (int i = 0; i < 6; i++) for (int k = 0; k < 13; k++) {
    float z = -8.5f + k * 2.75f + (i & 1) * 1.3f; float s1 = hash1(i * 31.f + k * 7.f + 1), s2 = hash1(i * 5.f + k * 17.f + 3);
    if (i == 0 && z > 4.0f && z < 14.0f) continue;                    // the family's place
    V3 p = rowPos(i, z); float lift = liftOf(t, s2 * .8f); p.y += lift;
    float cheer = kf(t, {{BLUEWIN, 0}, {BLUEWIN + .4f, 1}, {BEAM - .6f, 1}, {BEAM - .1f, 0}});
    float ap = mixf(-1.35f, -2.8f + .25f * std::sin(t * 9 + k * 2 + i), cheer), ar = mixf(-.5f, .15f, cheer);
    if (lift > 0) { float q = clampf(lift / 1.5f); ap = mixf(ap, -2.2f + .3f * std::sin(t * 6 + k), q); ar = mixf(ar, .5f, q); }
    p.y += cheer * .35f * std::fabs(std::sin(t * 7 + s1 * 6)) * (lift > 0 ? 0 : 1);
    fan(o, p, PI / 2 + (s1 - .5f) * .3f, hex(blues[(int)(s1 * 977) % 5]), (int)(s2 * 777) % 4, hex(hairs[(int)(s1 * 555) % 5]), ap, ar, lift > 0 ? .3f * std::sin(t * 1.5f + k) : .03f * std::sin(t * 2 + k), lift > 0, clampf(lift / 2));
  }
}

// ---------------------------------------------------------------- sets
void ship(std::vector<Part>& o, V3 c, float R, float t, float core) {
  auto disc = [&](V3 p, float r, float h, V3 col, int kind) { Part q = P(V3(r, h, r), std::min(h * .95f, 1.2f), T(p), col, kind); q.shape = 1; q.noShadow = true; o.push_back(q); return &o.back(); };
  disc(c, R, R * .05f, hex(0x4a5468), SHIPK); disc(c + V3(0, R * .07f, 0), R * .7f, R * .06f, hex(0x3a4456), SHIPK); disc(c + V3(0, R * .14f, 0), R * .34f, R * .08f, hex(0x2c3444), SHIPK);
  disc(c - V3(0, R * .055f, 0), R * .8f, R * .02f, hex(0x2c3444), SHIPK);
  Part* k = disc(c - V3(0, R * .075f, 0), R * .3f, R * .02f, hex(0x0a2030), PLAIN); k->emis = V3(.25f, 1.1f, 1.5f) * core;
  for (int i = 0; i < 28; i++) { float a = i * 2 * PI / 28; Part l = P(V3(R * .02f, R * .012f, R * .02f), .1f, T(c + V3(std::sin(a) * R * .93f, -R * .05f, std::cos(a) * R * .93f)), hex(0x202020), PLAIN, 1); bool on = ((i + (int)(t * 7)) % 4) == 0;
    l.emis = V3(.3f, 1.1f, 1.4f) * (on ? 1.5f : .5f); l.noShadow = true; o.push_back(l); }
}
void stadium(Scene& S, float t) {
  auto& o = S.parts;
  o.push_back(P(V3(60, .2f, 60), .02f, T(V3(0, -.2f, 10)), hex(0x2f8a3a), PITCH, 2));
  V3 wh = hex(0xf6f6f2);
  for (int s = -1; s <= 1; s += 2) { Part p = P(V3(.17f, GH / 2, .17f), .05f, T(V3(s * GW, GH / 2, 0)), wh); p.shape = 1; o.push_back(p); }
  o.push_back(box(V3(0, GH, 0), V3(GW + .17f, .16f, .16f), wh));
  // net
  auto net = [&](V3 c, V3 h) { Part p = P(h, .01f, T(c), hex(0xd8dce0), PLAIN, 1); p.noShadow = true; o.push_back(p); };
  for (int i = 0; i <= 14; i++) { float x = -GW + i * GW / 7; net(V3(x, GH / 2, -3.4f), V3(.022f, GH / 2, .022f)); net(V3(x, GH, -1.7f), V3(.022f, .022f, 1.7f)); }
  for (int j = 0; j <= 7; j++) { float y = j * GH / 8; net(V3(0, y, -3.4f), V3(GW, .022f, .022f)); for (int s = -1; s <= 1; s += 2) net(V3(s * GW, y, -1.7f), V3(.022f, .022f, 1.7f)); }
  for (int j = 0; j <= 4; j++) for (int s = -1; s <= 1; s += 2) net(V3(s * GW, GH / 2, -j * .85f), V3(.022f, GH / 2, .022f));
  // end wall, ad board and the giant screen
  o.push_back(box(V3(0, 12, -15), V3(40, 12, 1), hex(0x2a3040), CONCRETE));
  o.push_back(sign(V3(0, 1.0f, -8), V3(14, .9f, .1f), 0, hex(0x101820), hex(0xffd040), "THE LAST MATCH   ONE NATION   THE LAST MATCH"));
  o.push_back(box(V3(0, 15.2f, -13.8f), V3(9.4f, 6.2f, .3f), hex(0x101216), METAL));
  std::string tx = "THE WINNING|NATION|WILL BE|CHOSEN"; V3 fg = hex(0xaaf0ff), bg = hex(0x06202e);
  if (t > 12) { tx = "RED 4|BLUE 4|LAST KICK"; fg = hex(0xffe060); bg = hex(0x101828); }
  if (t > BLUEWIN) { tx = "BLUE|WINS"; fg = hex(0xffffff); bg = hex(0x0a3ad0); }
  if (t > BEAM - .3f) { tx = "NATION|SELECTED:|BLUE"; fg = hex(0xaaf0ff); bg = hex(0x06303e); }
  if (t > HARV) { tx = t < 29.6f ? "HARVEST|COMPLETE" : "THANK YOU|WINNERS"; fg = hex(0xff5a40); bg = hex(0x2a0606); }
  o.push_back(sign(V3(0, 15.2f, -13.4f), V3(9.0f, 5.8f, .1f), 0, hex(0x0a0a0a), fg, tx, true, bg));
  // stands
  for (int side = -1; side <= 1; side += 2) {
    for (int i = 0; i < 6; i++) { V3 r = rowPos(i, 8); o.push_back(box(V3(side * -r.x, r.y / 2, 8), V3(1.15f, r.y / 2, 20), side < 0 ? hex(0x2a4a8a) : hex(0x8a2a30), CONCRETE)); }
    o.push_back(box(V3(side * 33.5f, 9, 8), V3(.8f, 9, 20), hex(0x1c2230), CONCRETE));
    o.push_back(sign(V3(side * 17.0f, .75f, 8), V3(20, .7f, .1f), side < 0 ? PI / 2 : -PI / 2, side < 0 ? hex(0x1040c0) : hex(0xb01420), hex(0xffffff), side < 0 ? "BLUE NATION    BLUE NATION    BLUE NATION" : "RED NATION    RED NATION    RED NATION"));
  }
  // floodlight masts
  for (int s = -1; s <= 1; s += 2) { V3 m(s * 15.5f, 0, -12.5f); o.push_back(box(m + V3(0, 13, 0), V3(.3f, 13, .3f), hex(0x4a5260), METAL)); Part f = box(m + V3(0, 26.5f, .4f), V3(2.6f, 1.5f, .3f), hex(0xffffff)); f.emis = V3(1.3f, 1.35f, 1.4f) * (t > BEAM ? .35f : 1.f); f.noShadow = true; o.push_back(f); }
  // night sky
  Part sky = P(V3(160, 70, 1), .1f, T(V3(0, 55, -130)), hex(0x1a2c50), SKY, 1); sky.col2 = hex(0x050a1c); sky.noShadow = true; o.push_back(sky);
  sky.xf = TR(V3(-140, 55, 0), rotY(PI / 2)); o.push_back(sky);
  float beam = kf(t, {{BEAM - .5f, 0}, {BEAM + .25f, 1}, {29.5f, 1}, {31.5f, .25f}});
  ship(o, SHIPB, 27, t, .9f); ship(o, SHIPA, 21, t, .7f + 1.4f * beam);
  // before the match: a thin scanning fan that only ever sweeps the blue stand
  if (t < 5.6f) { float z = 6 + 10 * std::sin((t - 3.3f) * 1.9f);
    V3 a = SHIPA - V3(0, 2, 0), b(-23, 3, z); V3 d = b - a; float L = len(d); V3 y = norm(d), x = norm(cross(y, V3(0, 0, 1))), zz = cross(x, y);
    Part f = P(V3(7.5f, L / 2, .1f), .05f, Xf{M3{x, y, zz}, (a + b) / 2.f}, hex(0x104050), PLAIN, 1); f.alpha = .34f; f.emis = V3(.15f, 1.0f, 1.3f) * .8f; f.noShadow = true; o.push_back(f);
    S.points.push_back({V3(-20, 12, z), V3(.2f, 1.4f, 1.8f) * 1.6f, .02f}); }
  // the harvest beam on the blue stand
  if (beam > .01f && t < 30.5f) { float w = t > HARV ? .6f : 1.f; for (int k = 0; k < 2; k++) { Part c = P(V3(12.5f - k * 4.5f, 15.2f, 12.5f - k * 4.5f), .05f, T(V3(-26, 15.4f, 6)), hex(0x104050), PLAIN); c.shape = 1; c.alpha = (.16f + .1f * k) * beam * w; c.emis = V3(.35f, 1.1f, 1.35f) * .8f; c.noShadow = true; o.push_back(c); }
    S.points.push_back({V3(-21, 16, 8), V3(.35f, 1.5f, 1.9f) * 1.9f * beam * w, .006f}); S.points.push_back({V3(-9, 9, 11), V3(.25f, 1.1f, 1.4f) * .9f * beam, .02f}); }
  // lights
  float dim = kf(t, {{BEAM - .3f, 1}, {BEAM + .4f, .42f}, {31.0f, .42f}, {32.0f, .62f}});
  S.hasSpot = true; S.spot.pos = V3(15, 32, 34); S.spot.dir = norm(V3(-1, 0, 8) - S.spot.pos); S.spot.col = V3(1.25f, 1.25f, 1.2f) * 1.25f * dim; S.spot.cosIn = std::cos(.5f); S.spot.cosOut = std::cos(.62f);
  S.points.push_back({V3(-4, 14, 2), V3(.55f, .75f, 1.1f) * .7f * dim, .003f});
  S.points.push_back({V3(-10, 16, 10), V3(.8f, .9f, 1.2f) * .85f * dim, .002f});
  S.points.push_back({V3(0, 13, -9), (t > HARV ? V3(1.6f, .25f, .15f) : t > BLUEWIN && t < BEAM ? V3(.2f, .5f, 1.8f) : V3(.3f, 1.0f, 1.3f)) * 1.1f, .01f});
  S.points.push_back({V3(-2.5f, 6.5f, 6.5f), V3(1.0f, .95f, .9f) * .95f * dim, .012f});
  if (t > 31) S.points.push_back({V3(-1.5f, 6.0f, 11.6f), V3(1.0f, .8f, .65f) * .6f, .04f});
  S.hemiSky = V3(.11f, .14f, .21f); S.hemiGround = V3(.03f, .045f, .03f); S.fogCol = V3(.012f, .02f, .042f); S.fogDen = .0035f; S.beamDen = 0; S.exposure = .82f;
}
void city(Scene& S, float t) {
  auto& o = S.parts; o.push_back(box(CITY + V3(0, -.2f, 0), V3(220, .2f, 220), hex(0x141a28), ASPHALT, .02f, 2));
  Part sky = P(V3(260, 110, 1), .1f, T(CITY + V3(0, 90, -190)), hex(0x1c4a78), SKY, 1); sky.col2 = hex(0x050a1c); o.push_back(sky);
  const float bx[4] = {-17, 13, -2, 30}, bz[4] = {8, -14, -60, 18}; const float br[4] = {7.5f, 7.0f, 9.0f, 6.0f};
  for (int i = 0; i < 95; i++) { float x = (hash1(i * 3.1f) - .5f) * 150, z = -110 + hash1(i * 7.7f) * 140; bool in = false; for (int b = 0; b < 4; b++) if (std::hypot(x - bx[b], z - bz[b]) < br[b] + 4) in = true; if (in) continue; if (z > 24 && std::fabs(x) < 14) continue;
    float h = 6 + 24 * hash1(i * 1.3f) * (z < -20 ? 1.35f : .7f), w = 3 + 2.6f * hash1(i * 9.1f); Part p = box(CITY + V3(x, h / 2, z), V3(w, h / 2, w), mix3(hex(0x28406a), hex(0x3a2f5a), hash1(i * 2.f)), TOWER, .1f, 1); p.pattern = i; p.noShadow = true; o.push_back(p); }
  o.push_back(sign(CITY + V3(-1.5f, 13, 27), V3(8.5f, 3.6f, .3f), 0.05f, hex(0x0a3ad0), hex(0xffffff), "BLUE NATION|WE WON", true, hex(0x0a3ad0)));
  o.push_back(box(CITY + V3(-1.5f, 4.5f, 26.8f), V3(1.0f, 5.0f, .3f), hex(0x202838), METAL));
  ship(o, CITY + V3(-6, 74, -8), 46, t, 2.f);
  float g = prog(t, C0, C0 + .35f);
  for (int b = 0; b < 4; b++) {
    for (int k = 0; k < 2; k++) { Part c = P(V3(br[b] * (1 - .4f * k), 34.5f, br[b] * (1 - .4f * k)), .05f, T(CITY + V3(bx[b], 34.6f, bz[b])), hex(0x104050)); c.shape = 1; c.alpha = (.2f + .12f * k) * g; c.emis = V3(.4f, 1.15f, 1.35f) * .8f; c.noShadow = true; o.push_back(c); }
    S.points.push_back({CITY + V3(bx[b], 10, bz[b]), V3(.4f, 1.6f, 2.0f) * 1.6f * g, .006f});
    if (b == 2) continue;
    for (int k = 0; k < 26; k++) { float s = hash1(k * 3.3f + b * 41), an = hash1(k * 9.7f + b) * 6.28f, r = br[b] * .95f * std::sqrt(hash1(k * 5.1f + b * 3)); float y = std::fmod(s * 62 + (t - C0) * (7 + 4 * s), 66.f); V3 q = CITY + V3(bx[b] + std::cos(an) * r, y, bz[b] + std::sin(an) * r);
      fan(o, q, an, hex(k % 3 ? 0x2460e0 : 0xe8ecf4), k % 4, hex(0x1a120c), -2.4f + .3f * std::sin(t * 5 + k), .6f, .5f * std::sin(t * 1.3f + k), true, 1); }
  }
  S.hemiSky = V3(.12f, .17f, .28f); S.hemiGround = V3(.03f, .04f, .06f); S.fogCol = V3(.02f, .06f, .1f); S.fogDen = .0025f; S.exposure = .85f; S.points.push_back({CITY + V3(10, 40, 70), V3(.6f, .7f, 1.f) * .6f, .0004f});
}

// ---------------------------------------------------------------- the build per frame
Scene build(float t) {
  Scene S; g_time = t;
  if (t >= C0 && t < C1) { city(S, t); return S; }
  stadium(S, t); crowd(S.parts, t);
  auto& o = S.parts;
  // ---------------- the ball
  V3 bp = SPOTB; float roll = 0;
  if (t > KICK) { float k = (t - KICK) / 1.15f; bp = V3(k * 10.6f, .45f + std::sin(std::min(1.f, k * .62f) * PI) * 4.0f, 13 - k * 18.5f); roll = -(t - KICK) * 16; }
  if (t < KICK + 1.5f) o.push_back(P(V3(.45f, .45f, .45f), .449f, TR(bp, rotX(roll) * rotZ(.4f)), hex(0xffffff), BALL, 10));
  // ---------------- the goalkeeper
  {
    Look K = keeperL; Pose p; float shiver = .02f * std::sin(t * 34);
    float w1 = prog(t, 3.9f, 5.5f), w2 = prog(t, 12.0f, 12.9f), w3 = prog(t, 17.6f, 18.95f);
    p.pos = lerpV(KLINE, KTALK, w1); p.yaw = 0; float run = 0;
    if (w1 > 0 && w1 < 1) run = std::sin(t * 9) * .5f;
    if (t > 12.0f) { p.pos = lerpV(KTALK, KLINE, w2); if (w2 < 1) { run = std::sin(t * 15) * .7f; p.yaw = PI; } }
    if (t > 17.6f) { p.pos = lerpV(KLINE + V3(2.3f, 0, 0), HUGK, w3); if (w3 < 1) run = std::sin(t * 15) * .9f; }
    if (t > HARV) p.pos = V3(0.7f, 0, 11.8f);
    p.legLp = run; p.legRp = -run; p.armLp = -run; p.armRp = run;
    bool line = (t < 3.9f) || (t >= 12.9f && t < 17.6f);
    if (line) { float stun = kf(t, {{KICK + .5f, 0}, {17.0f, 1}}); p.armLr = p.armRr = mixf(1.0f, .2f, stun) + shiver * 2; p.armLp = p.armRp = mixf(-.5f, -.1f, stun); p.lean = mixf(.18f, 0, stun); p.pos.x += .12f * std::sin(t * 5) * (1 - stun); p.legLp = -.1f; p.legRp = .1f; float dv = prog(t, KICK + .05f, KICK + .75f); if (dv > 0) { p.pos.x = 2.3f * smooth(dv); if (dv < 1) { p.legLp = .6f * std::sin(t * 18); p.legRp = -p.legLp; } p.armRp = mixf(p.armRp, -2.4f, dv * (1 - stun)); } }
    float beg = kf(t, {{5.4f, 0}, {5.9f, 1}, {11.7f, 1}, {12.0f, 0}});
    if (beg > 0) { p.armLp = p.armRp = -1.35f * beg + .05f * std::sin(t * 6); p.armLr = p.armRr = -.5f * beg; p.lean = .1f * beg + .02f * std::sin(t * 3); p.headRoll = .06f * std::sin(t * 1.7f); p.headPitch = -.05f; }
    float hug = kf(t, {{18.75f, 0}, {19.15f, 1}, {27.0f, 1}, {HARV, 0}});
    if (hug > 0) { p.armLp = p.armRp = -1.62f * hug; p.armLr = p.armRr = -.35f * hug; p.lean = .1f + .03f * std::sin(t * 9); p.headYaw = .75f * hug; p.headPitch = .12f; }
    K.face.browAngle = .8f; K.face.browRaise = .3f; K.face.mouthCurve = -.7f; K.face.eyeScale = 1.06f; if (line && t > 12) K.face.mouthOpen = .22f; K.face.tremble = .7f;
    if (line && t > KICK) { p.headYaw = kf(t, {{KICK, 0}, {KICK + .9f, .75f}, {17.3f, .75f}, {17.5f, 0}}); p.headPitch = -.15f; }
    if (hug > .1f) { K.face.lidTop = .75f; K.face.browAngle = .9f; }
    K.face.gazeX = t > 7.4f && t < 9 ? -.2f : 0;
    float fall = kf(t, {{FALL, 0}, {FALL + .6f, 1}});
    if (t > HARV) { p.yaw = t < 29.9f ? PI + .1f : PI / 2 - .25f; p.headPitch = -.35f * (1 - fall) + .3f * fall; p.kneel = fall * .9f; p.armLp = p.armRp = -.15f - 2.0f * fall; p.armLr = p.armRr = -.3f * fall; p.lean = .18f * fall + .03f * std::sin(t * 8) * fall; K.face.eyeScale = 1.22f; K.face.mouthOpen = .5f * fall; K.face.browAngle = 1; }
    if (t > 32) p.lean = .35f;
    K.face.mouthOpen = std::max(K.face.mouthOpen, talk("L1 L3", t) * .85f); blinkFace(K.face, t, 3);
    Built b = player(S, "keeper", K, p, "1", hex(0x141414), hex(0xb4e61e));
    for (Xf h : {b.handL, b.handR}) { o.push_back(P(V3(.56f, .3f, .56f), .1f, h * T(V3(0, .16f, 0)), hex(0xff7a18))); o.push_back(P(V3(.575f, .06f, .575f), .02f, h * T(V3(0, .42f, 0)), hex(0xffffff))); }
  }
  // ---------------- the striker
  {
    Look K = strikerL; Pose p; p.pos = SPOS; p.yaw = PI; float br = .02f * std::sin(t * 2.2f);
    p.armLr = p.armRr = .08f + br; p.headPitch = kf(t, {{0, .1f}, {5.4f, .1f}, {5.8f, 0}, {12, 0}, {12.4f, .1f}});
    p.headYaw = .04f * std::sin(t * 1.1f); if (t > 12.5f && t < 14.0f) p.pos.z = 18.2f;
    float look = kf(t, {{10.1f, 0}, {10.6f, 1}, {13.9f, 1}, {14.55f, 1}, {14.85f, 0}});    // toward the blue stand (his left when he faces the goal = -x)
    p.headYaw += .55f * look * (t < 13 ? .8f : 1.f); K.face.gazeX = .7f * look;
    if (t > 14.8f && t < 15.4f) { p.headPitch = .3f; K.face.lidTop = .55f; }
    float run = prog(t, 15.35f, KICK); if (run > 0) {
      p.pos = lerpV(SPOS + V3(-.5f, 0, .9f), V3(-.75f, 0, 13.7f), run); if (t < 15.35f + .01f) p.pos = SPOS;
      if (run < 1) { p.legLp = std::sin(t * 18) * .8f; p.legRp = -p.legLp; p.armLp = -p.legLp; p.armRp = p.legLp; }
      else { float k = t - KICK; p.legRp = -1.3f * std::max(0.f, 1 - k / .55f); p.armLr = .9f * std::max(0.f, 1 - k / .7f) + .1f; p.lean = -.12f * std::max(0.f, 1 - k / .6f); p.pos = lerpV(V3(-.75f, 0, 13.7f), HUGS, prog(t, KICK + .6f, KICK + 1.7f)); }
      p.yaw = PI - .25f * (t < 17.5f ? 1 : 0);
    }
    K.face.browAngle = .25f; K.face.lidTop = .22f; K.face.mouthCurve = -.35f;
    if (t > 9 && t < 12.2f) { K.face.browAngle = .7f; K.face.browRaise = .3f; }
    if (t > 13.9f && t < 15.4f) { K.face.browAngle = .85f; K.face.mouthCurve = -.6f; K.face.tremble = .4f; }
    float hug = kf(t, {{18.95f, 0}, {19.4f, 1}, {27.0f, 1}, {HARV, 0}});
    if (hug > 0) { p.armLp = p.armRp = -1.05f * hug; p.armLr = p.armRr = -.3f * hug; p.headYaw = kf(t, {{18.9f, 0}, {19.4f, .3f}, {20.7f, .3f}, {20.9f, .55f}}) * hug; p.lean = .04f; K.face.lidTop = .35f; K.face.gazeX = .8f; }
    float dread = kf(t, {{21.9f, 0}, {22.3f, 1}});
    if (dread > 0) { K.face.lidTop = mixf(.35f, 0, dread); K.face.eyeScale = 1 + .24f * dread; K.face.browAngle = .5f + .5f * dread; K.face.browRaise = .9f * dread; K.face.mouthOpen = .3f * dread; p.headYaw = mixf(.55f, .7f, dread); p.headPitch = -.15f * dread; K.face.gazeX = mixf(.8f, .35f, dread); }
    if (t > HARV) { p.pos = V3(-1.5f, 0, 14.6f); p.yaw = PI; p.headYaw = 0; p.headPitch = -.3f; K.face.mouthOpen = .15f; }
    float hands = kf(t, {{31.6f, 0}, {32.2f, 1}});
    if (hands > 0) { p.pos = V3(-2.4f, 0, 14.4f); p.armLp = p.armRp = -1.2f * hands + .02f * std::sin(t * 23); p.armLr = p.armRr = -.38f * hands; p.headPitch = kf(t, {{31.6f, .2f}, {32.2f, .42f}, {33.6f, .42f}, {34.2f, .05f}}); K.face.gazeY = -.6f; K.face.eyeScale = 1.2f; K.face.tremble = 1; K.face.browAngle = 1; K.face.browRaise = .5f; K.face.gazeX = 0; }
    if (t > 34.2f) { p.armLp = p.armRp = -.3f; p.headYaw = .5f; }
    K.face.mouthOpen = std::max(K.face.mouthOpen * (speaking("L4", t) ? 0 : 1), talk("L2 L4", t) * .8f); blinkFace(K.face, t, 7);
    Built b = player(S, "striker", K, p, "9", hex(0xffffff), hex(0xd81e2a));
    Part hb = P(V3(.72f, .08f, .72f), .03f, b.head * T(V3(0, .4f, 0)), hex(0xf4f4f4)); hb.shape = 1; o.push_back(hb);
  }
  // ---------------- the referee
  {
    Look K = refL; Pose p; p.pos = V3(-7.4f, 0, 10.2f); p.yaw = yawTo(p.pos, SPOTB); float wh = kf(t, {{13.3f, 0}, {13.6f, 1}, {14.3f, 1}, {14.7f, 0}});
    p.armRp = -2.6f * wh; p.armLp = -.1f; K.face.browAngle = -.2f; K.face.mouthCurve = -.3f; if (t > BEAM) { p.headPitch = -.3f; p.headYaw = .5f; K.face.eyeScale = 1.2f; } blinkFace(K.face, t, 9);
    if (t < 2.7f || (t > 9.0f && t < 22.6f)) player(S, "ref", K, p, "", hex(0xffffff), hex(0x202028));
  }
  // ---------------- his family in the front row of the blue stand
  if (t < HARV) {
    struct F { const char* n; const Look* L; float z, sc, lag; } fs[3] = {{"mum", &momL, 11.6f, 1, .35f}, {"son", &sonL, 8.7f, .74f, 0}, {"girl", &girlL, 6.1f, .7f, .12f}};
    for (int i = 0; i < 3; i++) {
      Look K = *fs[i].L; Pose p; p.scale = fs[i].sc; p.pos = rowPos(0, fs[i].z) + V3(.3f, 0, 0); p.yaw = PI / 2; float lift = std::max(0.f, liftOf(t, fs[i].lag) * .75f - (t > C1 ? 5.2f : 0)); float raw = liftOf(t, fs[i].lag);
      if (t > C1) lift = (t - C1) * 1.9f + .7f - i * .35f;
      p.pos.y += lift; float cheer = kf(t, {{BLUEWIN, 0}, {BLUEWIN + .3f, 1}, {BEAM - .6f, 1}, {BEAM - .2f, 0}});
      p.armLp = p.armRp = mixf(-1.35f, -2.8f + .2f * std::sin(t * 10 + i), cheer); p.armLr = p.armRr = mixf(-.5f, .1f, cheer); p.headPitch = .12f * (1 - cheer);
      if (i == 1 && t > 10 && t < 12.6f) { p.armRp = -2.5f; p.armRr = .2f + .25f * std::sin(t * 9); }                    // the son waves at his dad
      K.face.browAngle = .7f; K.face.mouthCurve = -.4f; K.face.browRaise = .3f; if (t > 10 && t < 12.6f) K.face.gazeX = -.1f;
      if (raw > 0 || t > C1) { p.headPitch = 0; p.armLp = -1.3f + .3f * std::sin(t * 4 + i); p.armRp = -1.5f + .3f * std::sin(t * 4.7f + i); p.armLr = p.armRr = .35f; p.legLp = .3f * std::sin(t * 4 + i); p.legRp = -p.legLp; p.yaw += .25f * std::sin(t * 1.2f + i * 2); K.face.eyeScale = 1.24f; K.face.mouthOpen = .5f; K.face.browAngle = 1; }
      blinkFace(K.face, t, 11 + i * 3);
      if (i == 0) put(S, fs[i].n, K, p); else player(S, fs[i].n, K, p, "9", hex(0xffffff), hex(0xffffff));
    }
  }
  return S;
}
