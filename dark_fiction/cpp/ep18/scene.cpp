// EP 18 — UNDO ONE MINUTE. A purple hand leaves a one-button device on the pavement. Every undo leaves a hurt copy behind.
// They come for him; the one in front has the purple hand. He presses: the copies are gone, he has Ethan's place, Ethan has his.
#include "meta.hpp"
#include "lines.hpp"
#include "../episode.hpp"

// street at x=0 (pavement z -9.5..-2, road beyond), cafe x=80, casino x=160, highway x=240
const float PV = 0.3f;
const V3 D0(0.6f, PV, -4.2f), LEAD0(-0.80f, PV, -6.05f), E0(0, PV, -3.7f), LP(2.75f, PV, -3.9f);
const V3 CX(80, 0, 0), KX(160, 0, 0), HX(240, 0, 0);
const float PICK = 1.9f, CAFE = 3.2f, SPILL = 3.72f, U1 = 5.0f, CASINO = 8.3f, U2 = 9.2f, WIN = 9.9f, ROAD = 11.0f, U3 = 12.0f, SAFE = 12.8f, COPY1 = 14.7f, COPY2 = 16.0f,
            FB1 = 18.6f, FB2 = 19.7f, RING = 20.9f, FB3 = 24.0f, FB3E = 25.05f, TAKE = 27.6f, TAKEE = 29.0f, PRESS = 30.8f, ALONE = 31.3f, HWY = 32.3f;
Look ethanL, copyL;
enum Hurt { TYRE, COFFEE, BLOODY, SLING };

bool inR(float t, float a, float b) { return t >= a && t < b; }
float rewind(float t) { float m = 0; for (float u : {U1, U2, U3, PRESS}) if (t > u && t < u + .75f) m = std::max(m, std::sin((t - u) / .75f * PI)); return m; }

void setup() {
  // ETHAN: golden skin, black side part, moustache, red round glasses, mint jacket with a cream stripe, wine trousers
  ethanL.face.skin = hex(0xf0bd84); ethanL.face.glasses = true; ethanL.face.glassCol = hex(0xc8202a); ethanL.hairStyle = H_SIDE; ethanL.hair = hex(0x1c1824); ethanL.beard = B_MOUSTACHE; ethanL.beardCol = hex(0x1c1824); ethanL.face.brow = hex(0x140f18);
  ethanL.top = hex(0x22c49a); ethanL.top2 = hex(0xfff0d0); ethanL.pattern = 3; ethanL.legs = hex(0x7a2040); ethanL.shoes = hex(0xf0f0f0);
  // the copies: the same man with the colour gone out of him
  copyL = ethanL; copyL.face.skin = hex(0xb3a9ac); copyL.top = hex(0x3c7a6c); copyL.top2 = hex(0xa89c88); copyL.legs = hex(0x4a2a38); copyL.shoes = hex(0x8a8a88); copyL.hair = hex(0x2a2630); copyL.face.glassCol = hex(0x5a2a30); copyL.face.age = .3f;

  auto B = [](const std::string& n) { return BUILT[n]; };
  // ---- HOOK: a purple hand puts it down
  shot(0, PICK, [=](float t) { float p = prog(t, 0, PICK); return lookCam(lerpV(V3(2.6f, 2.3f, -.7f), V3(2.2f, 2.0f, -1.3f), p), D0 + V3(-.05f, .35f, 0), 46); });
  // he finds it
  shot(PICK, CAFE, [=](float t) { float p = prog(t, PICK, CAFE); return lookCam(lerpV(V3(4.2f, 4.9f, 2.9f), V3(3.6f, 4.6f, 2.2f), p), V3(-.5f, 2.6f, -4.2f), 60); });
  // the coffee
  shot(CAFE, 4.65f, [=](float t) { float p = prog(t, CAFE, 4.65f); return lookCam(CX + lerpV(V3(-1.8f, 6.4f, 5.9f), V3(-1.5f, 6.1f, 5.4f), p), CX + V3(.45f, 3.0f, 1.0f), 58); });
  shot(4.65f, 5.75f, [=](float t) { float p = prog(t, 4.65f, 5.75f); return lookCam(CX + lerpV(V3(2.2f, 6.2f, 5.9f), V3(1.9f, 5.9f, 5.4f), p), CX + V3(.35f, 3.2f, 1.3f), 56); });
  // L0
  shot(5.75f, CASINO, [=](float t) { float p = prog(t, 5.75f, CASINO); return lookCam(CX + lerpV(V3(-.3f, 5.3f, 5.9f), V3(.1f, 5.1f, 5.2f), p), CX + V3(.32f, 3.75f, .6f), 51); });
  // the machine: lose, undo, win
  shot(CASINO, WIN, [=](float t) { float p = prog(t, CASINO, WIN); return lookCam(KX + lerpV(V3(3.9f, 5.7f, 5.6f), V3(3.5f, 5.5f, 5.1f), p), KX + V3(-.35f, 3.9f, -.4f), 56); });
  shot(WIN, ROAD, [=](float t) { float p = prog(t, WIN, ROAD); return lookCam(KX + lerpV(V3(3.9f, 4.7f, 5.4f), V3(4.1f, 5.0f, 5.9f), p), KX + V3(.25f, 3.7f, -.4f), 60); });
  // the car
  shot(ROAD, SAFE, [=](float t) { float p = prog(t, ROAD, SAFE); float q = kf(t, {{ROAD, 0}, {11.6f, 1}, {12.3f, 1}, {SAFE, .3f}}); return lookCam(lerpV(V3(3.8f, 3.9f, 11.2f), V3(3.5f, 3.6f, 10.4f), p), mix3(V3(-.6f, 2.6f, 0), V3(-2.5f, 2.3f, 2.6f), q), 62); });
  shot(SAFE, 14.2f, [=](float t) { float p = prog(t, SAFE, 14.2f); return lookCam(lerpV(V3(-3.6f, 5.0f, 8.6f), V3(-3.2f, 4.8f, 8.0f), p), V3(0, 2.8f, -1.8f), 56); });
  // behind him
  shot(14.2f, 15.6f, [=](float t) { float p = prog(t, 14.2f, 15.6f); return lookCam(lerpV(V3(.8f, 5.0f, 1.9f), V3(.6f, 4.9f, 1.3f), p), V3(-.65f, 3.9f, -4.6f), 52); });
  shot(15.6f, 16.8f, [=](float t) { float p = prog(t, 15.6f, 16.8f); return lookCam(lerpV(V3(.2f, 8.2f, 2.4f), V3(.2f, 7.8f, 1.9f), p), V3(.1f, 3.0f, -6.0f), 54); });
  // L1
  shot(16.8f, FB1, [=](float t) { float p = prog(t, 16.8f, FB1); return faceCam(B("c1"), mixf(3.6f, 2.9f, p), .5f, .1f, 50, .55f); });
  // where he left them
  shot(FB1, FB2, [=](float t) { float p = prog(t, FB1, FB2); return lookCam(CX + lerpV(V3(-1.8f, 6.4f, 5.9f), V3(-1.4f, 6.0f, 5.3f), p), CX + V3(.15f, 3.0f, 1.0f), 56); });
  shot(FB2, RING, [=](float t) { float p = prog(t, FB2, RING); return lookCam(lerpV(V3(4.4f, 7.6f, 10.2f), V3(3.9f, 7.0f, 9.4f), p), V3(-.3f, .8f, 2.2f), 58); });
  // dozens
  shot(RING, 23.0f, [=](float t) { float p = prog(t, RING, 23.0f); return lookCam(lerpV(V3(2.4f, 15.5f, 9.6f), V3(2.0f, 13.8f, 7.6f), p), V3(1.0f, .6f, -3.6f), 58); });
  // L2: the purple hand
  shot(23.0f, FB3, [=](float t) { float p = prog(t, 23.0f, FB3); return lookCam(LP + lerpV(V3(-4.9f, 5.0f, .5f), V3(-4.4f, 4.95f, .5f), p), LP + V3(0, 4.1f, .8f), 56); });
  // it was him
  shot(FB3, FB3E, [=](float t) { float p = prog(t, FB3, FB3E); return lookCam(lerpV(V3(4.0f, 4.0f, .6f), V3(3.6f, 3.8f, .1f), p), V3(-.1f, 1.9f, -4.9f), 54); });
  // L3
  shot(FB3E, 26.0f, [=](float t) { float p = prog(t, FB3E, 26.0f); return lookCam(E0 + lerpV(V3(3.0f, 4.9f, 1.7f), V3(2.7f, 4.9f, 1.5f), p), E0 + V3(0, 4.25f, 0), 48); });
  // L4
  shot(26.0f, TAKE, [=](float t) { float p = prog(t, 26.0f, TAKE); return lookCam(LP + lerpV(V3(-4.1f, 5.0f, 2.0f), V3(-3.4f, 4.9f, 1.7f), p), LP + V3(0, 4.1f, .55f), 54); });
  shot(TAKE, TAKEE, [=](float t) { float p = prog(t, TAKE, TAKEE); return lookCam(lerpV(V3(1.4f, 6.9f, 4.2f), V3(1.4f, 6.5f, 3.6f), p), V3(1.4f, 3.3f, -3.8f), 50); });
  shot(TAKEE, 30.2f, [=](float t) { float p = prog(t, TAKEE, 30.2f); return lookCam(LP + lerpV(V3(-3.7f, 5.0f, 1.1f), V3(-3.0f, 4.9f, .9f), p), LP + V3(0, 4.1f, 0), 50); });
  // press: they are gone
  shot(30.2f, ALONE, [=](float t) { float p = prog(t, 30.2f, ALONE); return lookCam(lerpV(V3(1.8f, 12.6f, 6.4f), V3(1.7f, 11.6f, 5.4f), p), V3(1.4f, 1.2f, -3.8f), 56); });
  shot(ALONE, HWY, [=](float t) { float p = prog(t, ALONE, HWY); return lookCam(LP + lerpV(V3(-1.8f, 5.6f, 6.4f), V3(-1.5f, 5.4f, 5.7f), p), LP + V3(-.1f, 3.5f, 0), 52); });
  // the highway
  shot(HWY, 33.6f, [=](float t) { float p = prog(t, HWY, 33.6f); return lookCam(HX + lerpV(V3(2.2f, 4.7f, 8.8f), V3(1.9f, 4.5f, 7.8f), p), HX + V3(-.3f, 3.6f, -4), 56); });
  shot(33.6f, 34.4f, [=](float t) { float p = prog(t, 33.6f, 34.4f); return lookCam(HX + lerpV(V3(-1.1f, 4.9f, -3.6f), V3(-.8f, 4.8f, -2.9f), p), HX + V3(0, 4.35f, 0), 50); });
  shot(34.4f, END, [=](float t) { float p = prog(t, 34.4f, 35.2f); return lookCam(HX + lerpV(V3(3.4f, 2.2f, 7.2f), V3(3.1f, 1.9f, 6.4f), p), HX + V3(.35f, 3.9f, -4), 62); });
}

// ---------------------------------------------------------------- the device
void device(std::vector<Part>& o, V3 p, float yaw, float press, float pitch = 0) {
  Xf x = TR(p, rotY(yaw) * rotX(pitch)); o.push_back(P(V3(.44f, .15f, .6f), .06f, x, hex(0xd8dce0), METAL)); o.push_back(P(V3(.46f, .06f, .62f), .03f, x * T(V3(0, -.1f, 0)), hex(0x30363c)));
  Part b = P(V3(.23f, .1f, .23f), .05f, x * T(V3(0, .2f - .09f * press, .22f)), hex(0xff1a20)); b.shape = 1; b.res = 18; b.emis = V3(1.5f, .06f, .06f) * (.5f + press); o.push_back(b);
  Part s = P(V3(.34f, .03f, .17f), .01f, x * T(V3(0, .15f, -.33f)), hex(0x061008), SCREEN, 2); s.pattern = 1; s.text = "-1:00"; s.textCol = V3(.4f, 2.2f, .6f); s.emis = hex(0x04200a); s.spec = 0; o.push_back(s);
}
V3 yawV(float y, V3 v) { return rotY(y) * v; }

// ---------------------------------------------------------------- a man and his injuries
Built person(Scene& S, const std::string& name, const Look& L, const Pose& p, int hurt = -1) {
  Built b = put(S, name.c_str(), L, p); auto& o = S.parts; if (hurt < 0) return b;
  Xf root = TR(p.pos, rotY(p.yaw) * rotX(p.pitch)); Xf ch = root * T(V3(0, 2.0f - p.kneel * 1.25f, 0)) * R(rotX(p.lean)) * T(V3(0, 1.0f, .5f));   // chest
  auto patch = [&](Xf at, float x, float y, float hx, float hy, float rz, V3 c) { Part q = P(V3(hx, hy, .02f), .012f, at * TR(V3(x, y, 0.005f), rotZ(rz)), c, PLAIN, 2); q.spec = .1f; o.push_back(q); };
  V3 blood = hex(0x7a0c12), cof = hex(0x4a2410), blk = hex(0x101014);
  if (hurt == TYRE) { for (int k = 0; k < 7; k++) { patch(ch, -.62f + k * .2f, -.72f + k * .22f, .15f, .05f, .3f, blk); if (k < 6) patch(ch, -.3f + k * .2f, -.86f + k * .22f, .15f, .05f, .3f, blk); } }
  if (hurt == COFFEE) { patch(ch, -.1f, .2f, .5f, .42f, .2f, cof); patch(ch, .1f, -.42f, .3f, .4f, 0, cof); patch(ch, -.35f, -.5f, .08f, .4f, 0, cof); patch(ch, .45f, -.1f, .16f, .2f, 0, cof); }
  if (hurt == BLOODY) { patch(ch, .3f, .5f, .3f, .2f, .4f, blood); patch(ch, .32f, .1f, .07f, .4f, 0, blood); }
  if (hurt == SLING) { patch(ch, 0, .15f, 1.05f, .12f, .75f, hex(0xe8e0d0)); patch(ch, -.35f, -.3f, .5f, .3f, .1f, hex(0xe8e0d0)); }
  // a plaster / a cut on the face
  Xf hd = b.head * T(V3(0, 0, .0f)); float a = hurt == COFFEE ? -.75f : .72f;
  o.push_back(P(V3(.17f, .05f, .02f), .012f, hd * R(rotY(a)) * TR(V3(0, -.12f, .645f), rotZ(.5f)), hurt == TYRE || hurt == BLOODY ? blood : hex(0xe8c8a0), PLAIN, 2));
  if (hurt != COFFEE) { Part bd = P(V3(.665f, .09f, .665f), .03f, hd * TR(V3(0, .36f, 0), rotZ(.08f)), hex(0xeae4d8)); bd.shape = 1; o.push_back(bd); if (hurt != SLING) o.push_back(P(V3(.12f, .07f, .02f), .01f, hd * TR(V3(-.25f, .36f, .63f), rotY(-.38f)), blood, PLAIN, 2)); }
  return b;
}
void purple(std::vector<Part>& o, const Built& b) { Part h = P(V3(.51f, .3f, .51f), .07f, b.handR * T(V3(0, .28f, 0)), hex(0x6a2a9a)); h.spec = .2f; o.push_back(h);
  o.push_back(P(V3(.3f, .13f, .02f), .012f, b.handR * T(V3(.08f, .2f, .5f)), hex(0x3c1060), PLAIN, 2)); o.push_back(P(V3(.02f, .12f, .28f), .012f, b.handR * T(V3(.5f, .18f, .05f)), hex(0x3c1060), PLAIN, 2)); o.push_back(P(V3(.02f, .12f, .28f), .012f, b.handR * T(V3(-.5f, .18f, .05f)), hex(0x3c1060), PLAIN, 2)); }
void hold(Pose& p, float k) { p.armLp = mixf(p.armLp, -1.22f, k); p.armLr = mixf(p.armLr, -.42f, k); }
void push(Pose& p, float k) { p.armRp = mixf(p.armRp, -1.42f, k); p.armRr = mixf(p.armRr, -.5f, k); }
V3 onHand(const Built& b) { return b.handL * V3(0, .05f, 0) + V3(0, .58f, 0); }
float pressK(float t, float u) { return kf(t, {{u - .28f, 0}, {u - .06f, 1}, {u + .12f, 1}, {u + .4f, 0}}); }

// ---------------------------------------------------------------- sets
void street(Scene& S, float t, float carX, float carZ) {
  auto& o = S.parts;
  Part r = box(V3(0, -.1f, 6), V3(34, .1f, 8.2f), hex(0x343844), ASPHALT); o.push_back(r); o.push_back(box(V3(0, PV - .35f, -5.8f), V3(34, .35f, 3.8f), hex(0x8a8a94), TILE)); o.back().col2 = hex(0x8a8a94); o.push_back(box(V3(0, PV - .33f, -2.05f), V3(34, .34f, .18f), hex(0xc8c0b0)));
  for (int i = -8; i <= 8; i++) o.push_back(box(V3(i * 3.6f, .01f, 5.6f), V3(.9f, .02f, .1f), hex(0xf0e0a0), PLAIN, .01f, 2));
  for (int i = 0; i < 6; i++) o.push_back(box(V3(-2.1f + i * .85f, .012f, 5.4f), V3(.24f, .02f, 6.6f), hex(0xd8d8d8), PLAIN, .01f, 2));   // the crossing
  for (int s = 0; s < 2; s++) { float z = s ? 14.4f : -9.8f; for (int i = 0; i < 6; i++) { const uint32_t pal[] = {0x7a4a5a, 0x3a5a7a, 0x6a5a8a, 0x8a5a3a, 0x3a6a6a, 0x5a4a6a}; float x = -20 + i * 8.f, h = 9 + 4 * hash1(i * 3.f + s); o.push_back(box(V3(x, h / 2, z), V3(4, h / 2, .4f), hex(pal[(i + s * 2) % 6]), BRICK, .04f, 2)); o.back().col2 = hex(pal[(i + s * 2) % 6]) * .5f;
      float f = s ? -.45f : .45f; for (int k = 0; k < 4; k++) { bool on = hash1(i * 7.f + k + s * 3.f) > .45f; Part w = box(V3(x - 2 + (k & 1) * 4.f, 6.2f + (k / 2) * 3.f, z + f), V3(.75f, .95f, .05f), on ? hex(0xffd890) : hex(0x182038), PLAIN, .02f, 2); if (on) w.emis = V3(1.f, .7f, .32f); if (6.2f + (k / 2) * 3.f < h - 1) o.push_back(w); }
      Part sh = box(V3(x, 2.4f, z + f), V3(2.7f, 1.6f, .06f), hex(0x203048), PLAIN, .02f, 2); sh.emis = (i % 3 == 1 ? V3(.1f, .5f, .6f) : i % 3 ? V3(.55f, .2f, .45f) : V3(.6f, .4f, .15f)) * .7f; o.push_back(sh); } }
  o.push_back(sign(V3(-4.2f, 4.9f, -9.2f), V3(1.9f, .5f, .08f), 0, hex(0x100818), V3(2.4f, .5f, 1.4f), "OPEN 24H", true, hex(0x200818))); o.push_back(sign(V3(4.0f, 4.9f, -9.2f), V3(1.7f, .5f, .08f), 0, hex(0x081018), V3(.4f, 2.f, 2.2f), "COFFEE", true, hex(0x041820)));
  for (float x : {-9.5f, 7.6f}) { Part p = P(V3(.13f, 4.6f, .13f), .03f, T(V3(x, 4.6f + PV, -2.7f)), hex(0x2a3038), METAL); p.shape = 1; o.push_back(p); o.push_back(box(V3(x, 9.3f, -2.0f), V3(.12f, .1f, .9f), hex(0x2a3038), METAL)); Part l = box(V3(x, 9.15f, -1.4f), V3(.4f, .08f, .35f), hex(0xffe0a0)); l.emis = V3(2.6f, 1.9f, 1.f); l.noShadow = true; o.push_back(l); S.points.push_back({V3(x, 8.7f, -1.4f), V3(1.7f, 1.15f, .6f) * 1.3f, .035f}); }
  o.push_back(box(V3(-6.4f, PV + .7f, -8.3f), V3(.7f, .7f, .5f), hex(0x2a6a4a), METAL)); o.push_back(box(V3(-6.4f, PV + 1.45f, -8.3f), V3(.78f, .08f, .58f), hex(0x1c4a34), METAL));
  // the car
  if (carX > -60) {
    Xf c = T(V3(carX, 0, carZ)); V3 pc = hex(0xe03a1c); o.push_back(P(V3(2.7f, .62f, 1.35f), .22f, c * T(V3(0, 1.05f, 0)), pc)); o.back().spec = .8f; o.push_back(P(V3(1.45f, .55f, 1.2f), .25f, c * T(V3(-.3f, 2.05f, 0)), hex(0x141c28))); o.back().spec = 1; o.push_back(P(V3(1.2f, .06f, 1.15f), .05f, c * T(V3(-.3f, 2.6f, 0)), pc));
    for (int i = 0; i < 4; i++) { Part w = P(V3(.52f, .2f, .52f), .08f, c * TR(V3(i < 2 ? -1.65f : 1.65f, .52f, i & 1 ? 1.25f : -1.25f), rotX(PI / 2)), hex(0x101014)); w.shape = 1; o.push_back(w); w.h = V3(.26f, .22f, .26f); w.col = hex(0xc0c4c8); o.push_back(w); }
    for (int s = -1; s <= 1; s += 2) { Part h = P(V3(.26f, .06f, .26f), .03f, c * TR(V3(2.7f, 1.12f, s * .85f), rotZ(PI / 2)), hex(0xffffff)); h.shape = 1; h.emis = V3(3.4f, 3.1f, 2.4f); h.noShadow = true; o.push_back(h); }
    o.push_back(P(V3(.05f, .2f, .5f), .02f, c * T(V3(2.72f, .85f, 0)), hex(0x20242a), METAL)); S.points.push_back({V3(carX + 3.6f, 1.6f, carZ), V3(2.f, 1.8f, 1.35f) * 1.5f, .035f});
  }
  S.hasSpot = true; S.spot.pos = V3(5, 21, 8); S.spot.dir = norm(V3(.6f, 0, -2.6f) - S.spot.pos); S.spot.col = V3(.6f, .72f, 1.2f) * 1.25f; S.spot.cosIn = std::cos(.5f); S.spot.cosOut = std::cos(.85f);
  S.points.push_back({V3(1.5f, 7.2f, 1.2f), V3(1.25f, .92f, .68f) * .8f, .03f}); S.points.push_back({V3(-4, 4.6f, -8), V3(1.5f, .3f, 1.f) * .8f, .06f}); S.points.push_back({V3(4.4f, 4.6f, -8), V3(.2f, 1.1f, 1.3f) * .8f, .06f});
  S.hemiSky = V3(.11f, .13f, .24f); S.hemiGround = V3(.05f, .05f, .07f); S.fogCol = V3(.025f, .03f, .075f); S.fogDen = .008f; S.beamDen = 0; S.exposure = .95f;
}
void cafe(Scene& S, float t, float spill, bool cold) {
  auto& o = S.parts; RoomOpt Q; Q.floorKind = TILE; Q.floor = hex(0xe0c8a0); Q.wallKind = PLASTER; Q.wallA = hex(0xb85a3a); Q.ceil = hex(0x6a3a2a); Q.window = 0; Q.winOff = 3.2f; Q.winW = 4.4f; Q.winY0 = 3; Q.winY1 = 7.4f; Q.sky0 = hex(0x2a4a7a); Q.sky1 = hex(0x7a9ac0);
  addRoom(o, CX, 8, 7, 8.6f, Q); for (auto& p : o) if (p.kind == TILE) p.col2 = hex(0x4a7a72), p.pattern = 1;
  o.push_back(sign(CX + V3(-3.6f, 5.6f, -6.9f), V3(1.7f, 1.1f, .05f), 0, hex(0x1c2a26), hex(0xf0e8d0), "COFFEE|3.50"));
  for (int i = 0; i < 2; i++) { V3 c = CX + V3(i ? 5.0f : -5.2f, 0, -3.6f); Part tb = P(V3(1.1f, .1f, 1.1f), .05f, T(c + V3(0, 2.6f, 0)), hex(0xf0e8dc)); tb.shape = 1; o.push_back(tb); Part lg = P(V3(.12f, 1.3f, .12f), .03f, T(c + V3(0, 1.3f, 0)), hex(0x404048), METAL); lg.shape = 1; o.push_back(lg); }
  Part tt = P(V3(2.3f, .1f, 1.15f), .08f, T(CX + V3(0, 2.7f, 2.05f)), hex(0xf4ead8)); tt.spec = .6f; o.push_back(tt); Part lg = P(V3(.2f, 1.3f, .2f), .03f, T(CX + V3(0, 1.3f, 2.3f)), hex(0x404048), METAL); lg.shape = 1; o.push_back(lg);
  o.push_back(box(CX + V3(0, 1.35f, .1f), V3(1.0f, .13f, .9f), hex(0x2a8a7a))); o.push_back(box(CX + V3(0, 2.6f, -.75f), V3(1.0f, .9f, .1f), hex(0x2a8a7a)));
  // the cup and the spill
  float tip = clampf(spill * 3.f) * 1.45f; Xf cu = TR(CX + V3(1.35f, 2.8f, 1.75f), rotZ(-tip * 0)); cu = TR(CX + V3(1.35f, 2.8f, 1.6f), M3()) * TR(V3(-.28f * 0, 0, .28f), rotX(tip)) * T(V3(0, 0, -.28f)); if (tip > .1f) cu.t += V3(0, .06f, 0);
  Part b = P(V3(.3f, .3f, .3f), .06f, cu * T(V3(0, .3f, 0)), hex(0xffffff)); b.shape = 1; o.push_back(b); Part st = P(V3(.305f, .07f, .305f), .02f, cu * T(V3(0, .3f, 0)), hex(0xe03a2a)); st.shape = 1; o.push_back(st); Part cf = P(V3(.24f, .02f, .24f), .01f, cu * T(V3(0, .6f, 0)), hex(0x3a1808)); cf.shape = 1; cf.spec = .9f; o.push_back(cf); o.push_back(P(V3(.05f, .15f, .1f), .04f, cu * T(V3(.38f, .3f, 0)), hex(0xffffff)));
  if (spill > .08f) { V3 co = hex(0x4a2008); const float bl[6][3] = {{1.35f, 2.55f, .5f}, {.95f, 2.4f, .5f}, {.45f, 2.65f, .42f}, {1.75f, 2.8f, .34f}, {.1f, 2.3f, .3f}, {1.2f, 2.95f, .3f}};
    for (int k = 0; k < 6; k++) { float g = smooth(prog(spill, .08f + k * .08f, .45f + k * .1f)); if (g < .05f) continue; Part q = P(V3(bl[k][2] * g, .025f, bl[k][2] * g * .85f), .01f, T(CX + V3(bl[k][0], 2.812f + k * .002f, bl[k][1])), co); q.shape = 1; q.res = 16; q.spec = 1; q.shin = 80; o.push_back(q); }
    float dr = smooth(prog(spill, .5f, 1)); if (dr > .05f) for (int k = 0; k < 3; k++) o.push_back(P(V3(.06f, .4f * dr * (1 - .2f * k), .02f), .015f, T(CX + V3(.5f + k * .45f, 2.75f - .4f * dr * (1 - .2f * k), 3.21f)), co, PLAIN, 2)); }
  S.hasSpot = true; S.spot.pos = CX + V3(-3, 8.2f, 5); S.spot.dir = norm(CX + V3(.3f, 2.6f, 1) - S.spot.pos); S.spot.col = (cold ? V3(.5f, .7f, 1.1f) : V3(1.5f, 1.2f, .85f)) * 1.1f; S.spot.cosIn = std::cos(.55f); S.spot.cosOut = std::cos(.95f);
  S.points.push_back({CX + V3(3, 6.5f, 4.5f), (cold ? V3(.4f, .6f, 1.f) : V3(1.2f, .9f, .6f)) * .55f, .03f}); S.points.push_back({CX + V3(3.5f, 5, -5), V3(.4f, .7f, 1.2f) * .7f, .04f});
  S.hemiSky = V3(.12f, .11f, .11f); S.hemiGround = V3(.06f, .05f, .04f); S.fogCol = V3(.04f, .03f, .03f); S.fogDen = .004f; S.beamDen = 0; S.exposure = .82f;
}
void casino(Scene& S, float t, bool win, bool lose) {
  auto& o = S.parts; RoomOpt Q; Q.floorKind = CARPET; Q.floor = hex(0x8a1c3a); Q.wallKind = WALL; Q.wallA = hex(0x3a1a5a); Q.wallB = hex(0x54207a); Q.ceil = hex(0x1c1028); addRoom(o, KX, 9, 7, 9, Q);
  for (int i = -3; i <= 3; i++) { V3 c = KX + V3(i * 2.7f, 0, -3.6f); bool me = i == 0; if (me) c.z = -1.5f; V3 body = hex(me ? 0xd8a020 : i & 1 ? 0x2060b0 : 0xb02050);
    o.push_back(box(c + V3(0, 1.4f, 0), V3(1.15f, 1.4f, .8f), body, PLAIN, .1f)); o.push_back(box(c + V3(0, 4.3f, -.2f), V3(1.15f, 1.5f, .6f), body, PLAIN, .12f)); o.push_back(box(c + V3(0, 2.9f, .35f), V3(1.15f, .16f, .65f), hex(0x2a2430), PLAIN, .06f));
    float bl = .5f + .5f * std::sin(t * 9 + i * 2); Part cr = P(V3(1.2f, .45f, .3f), .1f, T(c + V3(0, 6.2f, 0)), hex(0xff4060)); cr.emis = (i & 1 ? V3(.2f, 1.2f, 1.6f) : V3(1.6f, .5f, .2f)) * (.3f + .5f * bl); o.push_back(cr);
    if (!me) { Part sc = box(c + V3(0, 4.5f, .42f), V3(.9f, .65f, .04f), hex(0x101020)); sc.emis = V3(.3f, .25f, .7f) * (.4f + .4f * bl); o.push_back(sc); continue; }
    bool spin = !win && !lose; const char* W_[3] = {"7", "7", "7"}; const char* L_[3] = {"7", "#", "$"}; const char* R_[6] = {"7", "$", "#", "A", "*", "$"};
    for (int k = 0; k < 3; k++) { Part re = sign(c + V3(-.62f + k * .62f, 4.1f, .43f), V3(.28f, .5f, .05f), 0, hex(0x202020), win ? V3(.8f, .02f, .02f) : V3(.7f, .1f, .1f), spin ? R_[((int)(t * 18) + k * 2) % 6] : win ? W_[k] : L_[k], true, win ? V3(.85f, .8f, .6f) : V3(.75f, .72f, .66f)); re.spec = 0; o.push_back(re); }
    Part bn = sign(c + V3(0, 5.15f, .43f), V3(1.0f, .36f, .05f), 0, hex(0x101010), win ? V3(2.6f, 1.7f, .2f) : V3(2.4f, .2f, .2f), win ? "JACKPOT" : lose ? "YOU LOSE" : "- - -", true, win ? V3(.10f, .03f, .0f) : V3(.06f, .01f, .01f)); bn.spec = 0; o.push_back(bn);
    Part lv = P(V3(.06f, .6f, .06f), .03f, T(c + V3(1.35f, 4.0f, 0)), hex(0xd0d0d8), METAL); o.push_back(lv); Part kb = P(V3(.17f, .17f, .17f), .16f, T(c + V3(1.35f, 4.7f, 0)), hex(0xff2030)); o.push_back(kb);
    if (win) for (int k = 0; k < 46; k++) { float a = t - WIN - hash1(k * 3.f) * .7f; if (a < 0) continue; float vx = (hash1(k * 5.f) - .2f) * 3.4f, vz = 1.0f + 1.8f * hash1(k * 7.f), y = 2.9f + 3.4f * a - 7.5f * a * a, x = vx * a, z = .9f + vz * a; if (y < .05f) { y = .05f; } Part cn = P(V3(.16f, .035f, .16f), .015f, TR(c + V3(x, y, z), rotX(k + a * 9 * (y > .06f)) * rotZ(y > .06f ? k * 2.f : 0.f)), hex(0xffc830), METAL); cn.shape = 1; cn.res = 12; cn.emis = V3(.5f, .33f, .05f); o.push_back(cn); } }
  S.hasSpot = true; S.spot.pos = KX + V3(1, 8.6f, 5); S.spot.dir = norm(KX + V3(-.2f, 2.6f, 0) - S.spot.pos); S.spot.col = V3(1.3f, 1.f, .9f) * .95f; S.spot.cosIn = std::cos(.55f); S.spot.cosOut = std::cos(.95f);
  S.points.push_back({KX + V3(0, 4.9f, .4f), (win ? V3(1.5f, 1.0f, .3f) : lose ? V3(1.4f, .2f, .2f) : V3(.6f, .5f, .9f)) * 1.0f, .08f}); S.points.push_back({KX + V3(-5, 6, 4), V3(.9f, .3f, 1.3f) * .8f, .04f}); S.points.push_back({KX + V3(5, 6, 4), V3(.3f, .8f, 1.3f) * .8f, .04f});
  S.hemiSky = V3(.1f, .08f, .13f); S.hemiGround = V3(.06f, .03f, .05f); S.fogCol = V3(.03f, .015f, .04f); S.fogDen = .004f; S.beamDen = 0; S.exposure = .9f;
}
void highway(Scene& S, float t) {
  auto& o = S.parts; o.push_back(box(HX + V3(0, -.1f, -45), V3(13, .1f, 75), hex(0x2c3038), ASPHALT)); o.push_back(box(HX + V3(0, -.3f, -45), V3(60, .15f, 75), hex(0x1c2a20), GRASS));
  for (int i = 0; i < 22; i++) for (int s = -1; s <= 1; s += 2) o.push_back(box(HX + V3(s * 3.6f, .01f, 16 - i * 5.f), V3(.13f, .02f, 1.3f), hex(0xf0f0e0), PLAIN, .01f, 2));
  for (int s = -1; s <= 1; s += 2) { o.push_back(box(HX + V3(s * 11.2f, .01f, -45), V3(.12f, .02f, 75), hex(0xf0c040), PLAIN, .01f, 2)); o.push_back(box(HX + V3(s * 12.4f, 1.2f, -45), V3(.08f, .28f, 75), hex(0xa8b0b8), METAL, .02f, 2)); for (int i = 0; i < 14; i++) o.push_back(box(HX + V3(s * 12.5f, .6f, 20 - i * 6.f), V3(.1f, .6f, .12f), hex(0x707880), METAL, .02f, 2)); }
  for (int s = -1; s <= 1; s += 2) o.push_back(box(HX + V3(s * 12.8f, 6, -30), V3(.25f, 6, .25f), hex(0x606870), METAL)); o.push_back(box(HX + V3(0, 11.6f, -30), V3(13, .25f, .25f), hex(0x606870), METAL)); { Part g = sign(HX + V3(0, 10.2f, -29.6f), V3(5.2f, 1.7f, .1f), 0, hex(0x0c6a3a), hex(0xffffff), "HIGHWAY 9|NO STOPPING"); g.emis = hex(0x0c6a3a) * .5f; o.push_back(g); }
  float k = prog(t, HWY, 35.25f), z = -88 + 84.f * std::pow(k, 1.2f); Xf T0 = T(HX + V3(0, 0, z)); V3 red = hex(0xb81c24);
  auto A = [&](V3 c, V3 h, V3 col, int kd = PLAIN, float r = .08f) { o.push_back(P(h, r, T0 * T(c), col, kd, 3)); o.back().noShadow = true; };
  A(V3(0, 3.4f, -2), V3(2.7f, 2.4f, 2), red, PLAIN, .3f); A(V3(0, 5.0f, .06f), V3(2.3f, .8f, .06f), hex(0x101820), METAL); A(V3(0, 2.5f, .5f), V3(2.4f, 1.1f, .6f), red, PLAIN, .2f); A(V3(0, 2.4f, 1.12f), V3(1.2f, .85f, .06f), hex(0xc8ccd0), METAL); for (int i = 0; i < 5; i++) A(V3(0, 1.75f + i * .32f, 1.2f), V3(1.15f, .06f, .04f), hex(0x20242a)); A(V3(0, 1.0f, 1.0f), V3(2.8f, .35f, .35f), hex(0xd8dce0), METAL); A(V3(0, 5.4f, -10), V3(2.9f, 4.4f, 6), hex(0xc8ccd0), METAL);
  for (int s = -1; s <= 1; s += 2) { Part h = P(V3(.48f, .08f, .48f), .04f, T0 * TR(V3(s * 1.85f, 2.2f, 1.2f), rotX(PI / 2)), hex(0xffffff)); h.shape = 1; h.res = 20; h.emis = V3(4.2f, 4.0f, 3.5f); h.noShadow = true; o.push_back(h); for (int j = 0; j < 2; j++) { Part w = P(V3(.95f, .3f, .95f), .1f, T0 * TR(V3(s * 2.3f, .95f, -.2f - j * 9), rotZ(PI / 2)), hex(0x101014)); w.shape = 1; w.noShadow = true; o.push_back(w); } }
  for (int i = -2; i <= 2; i++) { Part l = P(V3(.16f, .08f, .06f), .03f, T0 * T(V3(i * .9f, 5.95f, .0f)), hex(0xffa030)); l.emis = V3(3.f, 1.5f, .3f); l.noShadow = true; o.push_back(l); }
  S.points.push_back({HX + V3(0, 2.8f, z + 3.0f), V3(2.2f, 2.1f, 1.8f) * (t > 33.6f && t < 34.4f ? .55f : .8f + 1.6f * k), .006f + .004f * k});
  S.hasSpot = true; S.spot.pos = HX + V3(0, 3.2f, std::min(z, -9.f)); S.spot.dir = V3(0, -.02f, 1); S.spot.col = V3(1.6f, 1.5f, 1.3f) * (t > 33.6f && t < 34.4f ? .55f + .8f * prog(t, 33.6f, 34.4f) : .8f + 1.2f * k); S.spot.cosIn = std::cos(.3f); S.spot.cosOut = std::cos(.6f);
  S.points.push_back({HX + V3(3.5f, 6.5f, 6.5f), V3(.65f, .75f, 1.25f) * .9f, .03f}); S.points.push_back({HX + V3(-6, 7, 2), V3(1.2f, .6f, .3f) * .6f, .03f});
  S.hemiSky = V3(.07f, .09f, .17f); S.hemiGround = V3(.03f, .035f, .05f); S.fogCol = V3(.02f, .03f, .07f); S.fogDen = .007f; S.beamDen = 0; S.exposure = .95f;
}

struct Slot { V3 p; int hurt; };
std::vector<Slot> ringSlots() {
  std::vector<Slot> v; V3 c(1.35f, 0, -3.8f);
  for (int r = 0; r < 3; r++) { int n = 13 + r * 5; for (int i = 0; i < n; i++) { float a = (i + .5f * r) / n * 2 * PI, d = 4.9f + r * 2.5f; V3 p = c + V3(std::sin(a) * d, 0, std::cos(a) * d * .95f); if (p.z < -8.9f) continue; p.y = p.z < -2.4f ? PV : 0; v.push_back({p, (i * 7 + r * 3) % 4}); } }
  return v;
}

Scene build(float t) {
  Scene S; auto& o = S.parts; float rw = rewind(t);
  Look E = ethanL; Pose p; Face& f = E.face; f.lidTop = .14f; f.mouthCurve = -.25f; f.mouthOpen = talk("L0 L3", t) * .75f; blinkFace(f, t, 1);
  p.lean = .02f * std::sin(t * 1.8f); p.armRp = -.08f; p.armLp = -.08f;
  auto lead = [&](Look& L) { L = copyL; L.face.lidTop = .3f; L.face.browAngle = -.45f; L.face.browRaise = -.2f; L.face.mouthCurve = -.4f; };
  if (inR(t, CAFE, CASINO) || inR(t, FB1, FB2)) {
    bool left = t >= FB1; float sp = left ? 1 : t < U1 ? prog(t, SPILL, SPILL + .85f) : 1 - prog(t, U1, U1 + .7f); cafe(S, t, sp, left);
    p.pos = CX; p.sit = 1; float kn = kf(t, {{SPILL - .3f, 0}, {SPILL, 1}, {SPILL + .4f, .1f}});
    if (!left) {
      p.armRp = -1.2f - .12f * kn; p.armRr = -.1f + .18f * kn; hold(p, 1); float pk = pressK(t, U1); push(p, pk);
      f.browAngle = kf(t, {{SPILL, -.1f}, {SPILL + .2f, .8f}, {5.6f, .7f}, {7.0f, .1f}}); f.browRaise = kf(t, {{SPILL, 0}, {SPILL + .2f, .9f}, {7.0f, .8f}}); f.eyeScale = t < SPILL ? 1 : t < 6.9f ? 1.22f : 1.05f; f.gazeX = t < 6.6f ? .7f : 0; f.gazeY = -.6f; p.headPitch = t < 6.6f ? .28f : .1f; p.headYaw = t < 5.7f ? .35f : kf(t, {{5.7f, .35f}, {6.6f, -.15f}, {7.4f, .2f}}); if (t > U1 - .4f && t < U1 + .1f) p.headYaw = -.1f;
      f.mouthCurve = t > 6.8f ? 0.f : -.4f; Built b = person(S, "ethan", E, p); device(o, onHand(b), 0, pk, 0);
    } else { Look L = copyL; L.face.lidTop = .5f; L.face.browAngle = .9f; L.face.mouthCurve = -.8f; L.face.gazeX = .2f; p.armLp = -1.25f; p.armRp = -1.25f; p.headPitch = .05f; p.headRoll = .12f; blinkFace(L.face, t, 3); person(S, "ethan", L, p, COFFEE); }
  } else if (inR(t, CASINO, ROAD)) {
    bool lose = inR(t, 8.5f, U2 + .1f), win = t >= WIN; casino(S, t, win, lose);
    p.pos = KX + V3(-.1f, 0, 1.9f); p.yaw = PI; float pk = pressK(t, U2); hold(p, 1); push(p, pk); p.headYaw = t < WIN ? -.75f : -.95f; p.yaw -= .35f;
    f.browAngle = lose ? .9f : -.1f; f.browRaise = lose ? .3f : .9f; f.mouthCurve = lose ? -.8f : -.1f; f.eyeScale = win ? 1.22f : 1; if (win) { p.armRp = -2.7f + .15f * std::sin(t * 12); p.armRr = .15f; f.mouthOpen = .45f; }
    Built b = person(S, "ethan", E, p); device(o, onHand(b), p.yaw, pk, 0);
  } else if (t >= HWY) {
    highway(S, t); p.pos = HX; float tn = kf(t, {{33.1f, 0}, {33.55f, 1}}); p.yaw = mixf(.25f, PI, tn); p.armLp = -.5f + .1f * std::sin(t * 4); p.armRp = -.5f; p.armLr = p.armRr = .2f; p.headPitch = t < 33.0f ? .25f : -.05f; p.headYaw = t < 33.1f ? .3f * std::sin((t - HWY) * 5) : 0;
    f.eyeScale = 1.28f; f.browRaise = 1; f.browAngle = .9f; f.mouthOpen = t > 33.5f ? .6f : .15f; f.tremble = 1; f.lidTop = .02f; f.mouthCurve = -.7f; if (t > 34.3f) { p.armLp = p.armRp = -1.75f; p.lean = -.12f; p.legLp = -.3f; }
    person(S, "ethan", E, p);
  } else {
    bool fb2 = inR(t, FB2, RING), fb3 = inR(t, FB3, FB3E);
    float cx = -100, cz = 3.0f; if (inR(t, ROAD, U3)) cx = mixf(-27, -3.5f, prog(t, ROAD, U3)); else if (inR(t, U3, SAFE)) cx = mixf(-3.5f, -27, smooth(prog(t, U3, SAFE - .05f))); else if (inR(t, SAFE, 15)) cx = mixf(-27, 34, prog(t, SAFE + .1f, 14.3f)); if (fb2) cx = -5.0f;
    street(S, t, cx, cz);
    // ---- the lead copy
    if (t < PICK || fb3) {
      Look L; lead(L); Pose q; float tt = fb3 ? (t - FB3) * 1.0f + .35f : t; q.pos = LEAD0; float up = kf(tt, {{1.1f, 0}, {1.5f, 1}}); float dn = kf(tt, {{0, .55f}, {.7f, 1}}); q.kneel = 1; q.lean = .75f - .25f * up; q.armRp = mixf(-1.1f, -.70f, dn) - .9f * up; q.armRr = -.32f; q.armLp = -.5f; q.headPitch = .1f; if (fb3) { q.headYaw = .35f; q.headPitch = -.35f; L.face.gazeX = .4f; }
      Built b = person(S, "lead", L, q, BLOODY); purple(o, b);
      V3 d = D0 + V3(0, .16f, 0); if (tt < .7f) d = d + V3(0, .55f * (1 - smooth(tt / .7f)), 0); device(o, d, .35f, 0);
    } else if (t < CAFE) {
      float k = prog(t, PICK, 2.45f); p.pos = lerpV(V3(-3.6f, PV, -5.2f), V3(-.35f, PV, -5.9f), k); p.yaw = k < 1 ? PI / 2 - .2f : .25f; float bn = kf(t, {{2.4f, 0}, {2.65f, 1}, {2.75f, 1}, {3.1f, .1f}}); p.kneel = bn; p.lean = .7f * bn; p.armRp = -.7f * bn - .1f; p.armRr = -.3f * bn; if (k < 1) { p.legLp = std::sin(t * 13) * .6f; p.legRp = -p.legLp; p.armRp = p.legLp * .6f; p.armLp = -p.legLp * .6f; } p.headPitch = .25f; f.gazeY = -.5f; f.browRaise = .6f; f.browAngle = .2f;
      Built b = person(S, "ethan", E, p); V3 g = D0 + V3(0, .16f, 0); if (t > 2.72f) g = b.handR * V3(0, -.25f, .1f); device(o, g, .35f, 0);
    } else if (t < SAFE) {
      // on the road
      float k = t < U3 ? smooth(prog(t, ROAD, 11.55f)) : 1 - smooth(prog(t, U3, SAFE - .1f)); p.pos = mix3(E0, V3(0, 0, 3.0f), k); p.pos.y = mixf(PV, 0, clampf(k * 3)); float hit = prog(t, 11.45f, 11.65f); p.yaw = t < U3 ? mixf(0, -PI / 2 + .55f, hit) : mixf(0, -PI / 2 + .55f, k); hold(p, 1); float pk = pressK(t, U3); push(p, pk);
      if ((t < 11.55f) || (t > U3 + .05f && t < SAFE - .15f)) { p.legLp = std::sin(t * 14) * .6f; p.legRp = -p.legLp; } if (hit > .5f) { f.eyeScale = 1.28f; f.browRaise = 1; f.browAngle = .9f; f.mouthOpen = .6f; f.lidTop = .02f; p.lean = -.1f; }
      Built b = person(S, "ethan", E, p); device(o, onHand(b), p.yaw, pk, 0);
    } else if (fb2) {   // the one the car did hit
      Look L = copyL; Pose q; q.pos = V3(.4f, .55f, 1.6f); q.yaw = .35f; q.pitch = -PI / 2; q.armLr = 1.1f; q.armRr = .7f; q.armLp = -.1f; q.legLp = -.25f; q.headYaw = .55f; q.pos = V3(-.8f, .55f, .9f); q.yaw = -2.29f; L.face.lidTop = .45f; L.face.browAngle = .9f; L.face.mouthCurve = -.8f; L.face.mouthOpen = .12f; person(S, "ethan", L, q, TYRE);
    } else {
      // ---- SAFE .. PRESS .. ALONE
      bool gone = t > PRESS + .12f; float turn = kf(t, {{15.3f, 0}, {15.7f, 1}}), face2 = kf(t, {{22.2f, 0}, {22.7f, 1}});
      p.pos = E0; p.yaw = mixf(mixf(0, PI, turn), yawTo(E0, LP) , face2); bool taken = t > 28.35f; hold(p, taken ? kf(t, {{28.35f, 1}, {28.7f, .35f}}) : 1); p.headYaw = t < 14.2f ? kf(t, {{SAFE, -.8f}, {13.4f, 0}, {13.9f, .8f}}) : t < 15.3f ? kf(t, {{14.7f, .3f}, {15.1f, -.6f}}) : t > RING && t < 22.2f ? .8f * std::sin(t * 4) : 0; p.headPitch = .02f * std::sin(t * 2);
      if (t < COPY1 + .1f) { f.browRaise = .5f; f.browAngle = .5f; f.mouthOpen = std::max(f.mouthOpen, inR(t, 13.6f, 14.2f) ? .25f : .0f); f.lidTop = t > 13.7f ? .35f : .1f; } else { f.eyeScale = 1.25f; f.browRaise = .95f; f.browAngle = .85f; f.tremble = .6f; f.lidTop = .02f; f.mouthCurve = -.6f; f.gazeX = inR(t, COPY1, 15.3f) ? -.9f : 0; if (t < 23) f.mouthOpen = .18f; }
      bool pov = inR(t, 23.0f, FB3) || inR(t, 26.0f, TAKE) || inR(t, TAKEE, 30.2f);   // reverse angles are seen from where he stands
      if (!gone && !pov) { Built b = person(S, "ethan", E, p); if (!taken) device(o, onHand(b), p.yaw, 0, 0); }
      // the first two
      if (!gone && t > COPY1) { Look L = copyL; Pose q; q.pos = V3(-2.3f, PV, -7.6f); if (t > RING) q.pos = V3(-2.6f, PV, -6.6f); q.yaw = yawTo(q.pos, E0); q.headRoll = .14f; q.armLp = -.12f + .05f * std::sin(t * 1.5f); q.armRp = -.05f; L.face.lidTop = .34f; L.face.browAngle = .55f; L.face.mouthCurve = -.7f; L.face.mouthOpen = talk("L1", t) * .7f; blinkFace(L.face, t, 4); if (t > 16.8f && t < FB1) { q.headRoll = .05f; q.armLp = -.9f * kf(t, {{17.4f, 0}, {17.8f, 1}}); } if (!inR(t, 30.2f, 40) || true) person(S, "c1", L, q, TYRE); }
      if (!gone && t > COPY2) { Look L = copyL; Pose q; q.pos = V3(2.6f, PV, -7.7f); q.yaw = yawTo(q.pos, E0); q.headRoll = -.1f; q.headPitch = .12f; L.face.lidTop = .4f; L.face.browAngle = .7f; L.face.mouthCurve = -.7f; blinkFace(L.face, t, 6); if (t < RING || !inR(t, 23, 30.2f)) person(S, "c2", L, q, COFFEE); }
      // dozens
      static const std::vector<Slot> slots = ringSlots();
      if (!gone && t > RING) for (size_t i = 0; i < slots.size(); i++) {
        float ti = RING - .9f + 1.7f * hash1(i * 3.7f), k = smooth(prog(t, ti, ti + .8f)); if (t < ti) continue; V3 c = slots[i].p; V3 mid(1.35f, 0, -3.8f); V3 dir = norm(V3(c.x - mid.x, 0, c.z - mid.z));
        if (inR(t, 23, 30.2f) && (c.z > -2.0f)) continue; if (len(V3(c.x + 2.6f, 0, c.z + 6.6f)) < 1.7f || len(V3(c.x - 2.6f, 0, c.z + 7.7f)) < 1.6f) continue;   // keep the camera side clear
        Look L = copyL; float h = hash1(i * 9.1f); L.top = mix3(copyL.top, hex(0x5a5a60), .5f * h); L.face.skin = mix3(copyL.face.skin, hex(0x9a8a90), h); if (i % 4 == 1) L.face.glasses = false; if (i % 5 == 2) L.hairStyle = H_BUZZ;
        Pose q; q.pos = c + dir * (2.2f * (1 - k)); q.yaw = yawTo(c, mid); float w = k < 1 ? std::sin(t * 9 + i) * .4f : 0; q.legLp = w; q.legRp = -w; q.armLp = -w - .05f; q.armRp = w - .05f; q.headRoll = (h - .5f) * .35f; q.headPitch = .06f + .03f * std::sin(t * 1.5f + i); q.lean = .04f + .02f * std::sin(t + i); if (slots[i].hurt == SLING) q.armLp = -.9f, q.armLr = -.5f;
        L.face.lidTop = .3f + .15f * h; L.face.browAngle = i % 2 ? .6f : -.5f; L.face.mouthCurve = -.6f; blinkFace(L.face, t, i + 10); person(S, "x" + std::to_string(i), L, q, slots[i].hurt);
      }
      // the lead steps out of the crowd
      if (t > 21.3f && !inR(t, FB3E, 26.0f)) {
        Look L; lead(L); Pose q; float k = smooth(prog(t, 21.4f, 22.9f)); q.pos = mix3(LP + V3(3.2f, 0, .1f), LP, k); q.yaw = yawTo(LP, E0); float w = k < 1 && k > 0 ? std::sin(t * 8) * .45f : 0; q.legLp = w; q.legRp = -w; q.armRp = -.1f; q.armLp = -.1f;
        q.armRp = kf(t, {{22.9f, -.1f}, {23.4f, -2.5f}, {25.1f, -2.5f}, {25.8f, .12f}, {27.65f, .12f}, {28.3f, -1.35f}, {28.45f, -1.35f}, {28.9f, -1.3f}}); q.armRr = kf(t, {{23.4f, -.2f}, {27.2f, 0}, {28.3f, -.55f}, {28.9f, -.2f}});
        L.face.mouthOpen = talk("L2 L4", t) * .7f; blinkFace(L.face, t, 8); q.headPitch = .05f; if (t > TAKEE) { L.face.lidTop = .2f; L.face.browAngle = -.7f; }
        bool has = t > 28.35f; float pk = pressK(t, PRESS); if (has) { q.armLp = mixf(-.1f, -1.22f, smooth(prog(t, 28.6f, 29.0f))); q.armLr = -.42f * smooth(prog(t, 28.6f, 29.0f)); if (t > 29.0f) { q.armRp = mixf(-.5f, -1.42f, std::max(pk, kf(t, {{29.6f, 0}, {30.2f, .75f}, {31.0f, .75f}, {31.3f, .2f}}))); q.armRr = mixf(-.1f, -.5f, std::max(pk, .6f)); } }
        if (gone) { L.face.skin = ethanL.face.skin; L.face.age = 0; L.top = ethanL.top; L.top2 = ethanL.top2; L.legs = ethanL.legs; L.shoes = ethanL.shoes; L.hair = ethanL.hair; L.face.glassCol = ethanL.face.glassCol; L.face.mouthCurve = -.05f; L.face.browAngle = 0; L.face.lidTop = .3f; q.yaw = mixf(q.yaw, -.25f, smooth(prog(t, 31.0f, 31.5f))); q.headPitch = kf(t, {{31.5f, .3f}, {31.9f, 0}}); if (t > 31.1f) { q.armRp = -1.38f; q.armRr = -.46f; } }
        Built b = person(S, "lead", L, q, gone ? -1 : BLOODY); purple(o, b); if (has) device(o, t < 28.95f ? b.handR * V3(0, -.12f, 0) + V3(0, .42f, 0) : onHand(b), q.yaw, pk, 0);
      }
    }
  }
  // ---- the undo: cold flash, scan bars, "<< -1:00" across the frame
  if (rw > .02f) {
    Cam c; for (const Shot& s : SHOTS) if (t >= s.t0 && t < s.t1) { c = s.cam(t); break; }
    V3 fw = norm(c.tgt - c.pos), rt = norm(cross(fw, V3(0, 1, 0))), up = cross(rt, fw); float hh = std::tan(c.fov * PI / 360) * .5f, hw = hh * .5625f; M3 m; m.c0 = rt; m.c1 = up; m.c2 = -fw; V3 base = c.pos + fw * .5f;
    for (int k = 0; k < 9; k++) { float y = std::fmod(k / 9.f + t * 1.7f, 1.f) * 2 - 1; Part b = P(V3(hw * 1.1f, hh * (.006f + .012f * hash1(k)), .001f), .0005f, TR(base + up * (y * hh), m), hex(0x000000), PLAIN, 2); b.emis = V3(.25f, .6f, 1.3f); b.alpha = .35f * rw + .1f; b.noShadow = true; o.push_back(b); }
    Part s = P(V3(hw * .72f, hh * .085f, .001f), .0005f, TR(base + up * (hh * .72f), m), hex(0x000000), SCREEN, 2); s.text = "<< -1:00"; s.textCol = V3(1.6f, 1.8f, 2.2f); s.emis = V3(.02f, .08f, .3f); s.spec = 0; s.noShadow = true; o.push_back(s);
    S.lift = S.lift + V3(.0f, .02f, .07f) * rw; S.hemiSky += V3(.02f, .06f, .2f) * rw;
  }
  if (inR(t, PRESS, PRESS + .35f)) S.exposure *= 1 + 5 * (1 - prog(t, PRESS + .05f, PRESS + .35f));
  return S;
}
