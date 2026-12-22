// Toy-block characters (R6-like proportions): legs, torso, arms, rounded head with a procedural face, hats, props.
#pragma once
#include "engine.hpp"

enum Hat { HAT_NONE, HAT_BEANIE, HAT_CAP, HAT_OLD, HAT_SHORT, HAT_BOB, HAT_HOOD, HAT_FEDORA, HAT_HEADBAND, HAT_BAND };
enum HairStyle { H_NONE, H_SHORT, H_SPIKY, H_SIDE, H_OLD, H_BUZZ, H_LONG, H_BOBCUT, H_PONY, H_BUN, H_CURLY, H_AFRO, H_PIGTAILS };
enum Beard { B_NONE, B_FULL, B_GOATEE, B_MOUSTACHE, B_STUBBLE };
struct Look {
  Face face; V3 top = hex(0x3060c0), top2 = hex(0xf0f0f0); int pattern = 0;
  V3 legs = hex(0x30303a), shoes = hex(0x1a1a1a), hands; bool gloves = false;
  int hat = HAT_NONE; V3 hatCol = hex(0xd04020), hatCol2 = hex(0xf0f0f0), hair = hex(0x2a1a10);
  bool ghost = false;   // not seen in mirrors
  int hairStyle = H_NONE, beard = B_NONE; V3 beardCol = hex(0x2a1a10); bool stud = true;
};
struct Pose {
  V3 pos; float yaw = 0, pitch = 0;   // pitch: whole body (lying = -pi/2)
  float sit = 0, kneel = 0, lean = 0;
  float headYaw = 0, headPitch = 0, headRoll = 0;
  float armLp = 0, armRp = 0, armLr = 0, armRr = 0;   // pitch (negative = forward/up), roll (outward)
  float legLp = 0, legRp = 0;
  bool gun = false, flashlight = false, money = false;
  float scale = 1.f;   // uniform size (children ~0.72)
};
struct Built { Xf head, handR, handL, mouth; V3 headPos; };

inline Part P(V3 h, float r, Xf xf, V3 col, int kind = PLAIN, int res = 4) { Part p; p.h = h; p.r = r; p.xf = xf; p.col = col; p.kind = kind; p.res = res; return p; }

inline Built buildChar(std::vector<Part>& out, const Look& L, const Pose& ps) {
  Built b;
  const float PI = 3.14159265f;
  float hipY = 2.0f - ps.sit * 0.0f;
  M3 rm = rotY(ps.yaw) * rotX(ps.pitch); rm.c0 = rm.c0 * ps.scale; rm.c1 = rm.c1 * ps.scale; rm.c2 = rm.c2 * ps.scale;
  Xf root = TR(ps.pos, rm);
  float kneelDrop = ps.kneel * 1.25f;
  Xf hips = root * T(V3(0, hipY - kneelDrop, 0));
  auto tag = [&](Part p) { p.noReflect = L.ghost; return p; };
  V3 handCol = L.gloves ? hex(0x141416) : L.face.skin;
  // legs
  for (int s = -1; s <= 1; s += 2) {
    float lp = (s < 0 ? ps.legLp : ps.legRp) - ps.sit * PI / 2 + ps.kneel * 1.35f;
    Xf leg = hips * T(V3(s * 0.5f, 0, 0)) * R(rotX(lp)) * T(V3(0, -1.0f, 0));
    Part p = P(V3(.49f, 1.f, .5f), .06f, leg, L.legs, LIMB); p.col2 = L.shoes; p.skinFrac = 0.16f; out.push_back(tag(p));
  }
  // torso
  Xf torso = hips * R(rotX(ps.lean)) * T(V3(0, 1.0f, 0));
  { Part p = P(V3(1.f, 1.f, .5f), .07f, torso, L.top, TORSO, 5); p.col2 = L.top2; p.pattern = L.pattern; out.push_back(tag(p)); }
  // arms
  for (int s = -1; s <= 1; s += 2) {
    float ap = s < 0 ? ps.armLp : ps.armRp, ar = s < 0 ? ps.armLr : ps.armRr;
    Xf arm = torso * T(V3(s * 1.5f, 0.8f, 0)) * R(rotX(ap) * rotZ(s * ar)) * T(V3(0, -0.85f, 0));
    Part p = P(V3(.49f, 1.f, .49f), .06f, arm, L.top, LIMB); p.col2 = handCol; p.skinFrac = 0.17f; out.push_back(tag(p));
    Xf hand = arm * T(V3(0, -1.0f, 0));
    if (s > 0) b.handR = hand; else b.handL = hand;
  }
  // head
  Xf head = torso * T(V3(0, 1.0f, 0)) * R(rotY(ps.headYaw) * rotX(ps.headPitch) * rotZ(ps.headRoll)) * T(V3(0, 0.66f, 0));
  b.head = head; b.headPos = head * V3(0, 0, 0); b.mouth = head * T(V3(0, -0.28f, 0.64f));
  {
    Part p = P(V3(.64f, .6f, .64f), .2f, head, L.face.mask ? L.face.maskCol : L.face.skin, HEAD, 10); p.shape = 1;
    p.face = &L.face; p.spec = 0.18f; p.shin = 20; out.push_back(tag(p));
  }
  auto cylP = [&](float Rr, float Hh, float e, Xf xf, V3 col) { Part p = P(V3(Rr, Hh, Rr), e, xf, col); p.shape = 1; p.spec = 0.2f; return tag(p); };
  auto bx = [&](V3 h, float r, Xf xf, V3 col) { return tag(P(h, r, xf, col)); };
  V3 hc = L.hair; bool hatOn = L.hat != HAT_NONE && L.hat != HAT_OLD && L.hat != HAT_SHORT && L.hat != HAT_BOB && L.hat != HAT_HEADBAND && L.hat != HAT_BAND;
  int hs = L.hairStyle; if (L.hat == HAT_OLD) hs = H_OLD; if (L.hat == HAT_SHORT) hs = H_SHORT; if (L.hat == HAT_BOB) hs = H_BOBCUT;
  bool capHair = hs != H_NONE && hs != H_OLD;
  // ---- hair
  if (capHair && !hatOn) {
    float capH = hs == H_BUZZ ? .08f : .15f;
    out.push_back(cylP(.69f, capH, .12f, head * T(V3(0, .6f - capH * .4f, -.03f)), hc));
  }
  switch (hs) {
    case H_SHORT: if (!hatOn) out.push_back(bx(V3(.5f, .08f, .1f), .05f, head * TR(V3(.08f, .5f, .6f), rotZ(-.12f)), hc)); out.push_back(bx(V3(.6f, .3f, .14f), .1f, head * T(V3(0, .3f, -.56f)), hc)); break;
    case H_SIDE: if (!hatOn) out.push_back(bx(V3(.56f, .1f, .14f), .06f, head * TR(V3(.12f, .55f, .55f), rotZ(-.25f)), hc)); out.push_back(bx(V3(.62f, .32f, .14f), .1f, head * T(V3(0, .28f, -.56f)), hc));
      for (int s2 = -1; s2 <= 1; s2 += 2) out.push_back(bx(V3(.08f, .2f, .3f), .05f, head * T(V3(s2 * .64f, .32f, -.12f)), hc)); break;
    case H_SPIKY: if (!hatOn) for (int k = 0; k < 6; k++) { float a = k * 1.05f; out.push_back(bx(V3(.12f, .2f, .12f), .05f, head * TR(V3(std::sin(a) * .38f, .76f, std::cos(a) * .3f - .05f), rotZ(std::sin(a) * .5f) * rotX(std::cos(a) * .5f)), hc)); }
      out.push_back(bx(V3(.6f, .3f, .14f), .1f, head * T(V3(0, .3f, -.56f)), hc)); break;
    case H_BUZZ: break;
    case H_OLD: for (int s2 = -1; s2 <= 1; s2 += 2) out.push_back(bx(V3(.12f, .24f, .42f), .1f, head * T(V3(s2 * .66f, .14f, -.12f)), hc));
      out.push_back(bx(V3(.56f, .22f, .1f), .09f, head * T(V3(0, .12f, -.64f)), hc)); break;
    case H_LONG: out.push_back(bx(V3(.72f, .95f, .2f), .14f, head * T(V3(0, -.3f, -.52f)), hc));
      for (int s2 = -1; s2 <= 1; s2 += 2) out.push_back(bx(V3(.14f, .85f, .38f), .1f, head * T(V3(s2 * .68f, -.15f, -.1f)), hc));
      if (!hatOn) out.push_back(bx(V3(.5f, .1f, .1f), .06f, head * TR(V3(-.1f, .5f, .6f), rotZ(.18f)), hc)); break;
    case H_BOBCUT: out.push_back(bx(V3(.74f, .42f, .22f), .14f, head * T(V3(0, .14f, -.5f)), hc));
      for (int s2 = -1; s2 <= 1; s2 += 2) out.push_back(bx(V3(.12f, .44f, .44f), .1f, head * T(V3(s2 * .7f, .12f, -.04f)), hc));
      if (!hatOn) out.push_back(bx(V3(.6f, .1f, .1f), .05f, head * T(V3(0, .5f, .6f)), hc)); break;
    case H_PONY: out.push_back(bx(V3(.62f, .32f, .14f), .1f, head * T(V3(0, .3f, -.56f)), hc));
      out.push_back(bx(V3(.16f, .5f, .16f), .12f, head * TR(V3(0, .1f, -.85f), rotX(-.35f)), hc));
      out.push_back(bx(V3(.12f, .06f, .12f), .04f, head * T(V3(0, .5f, -.72f)), L.hatCol2)); break;
    case H_BUN: out.push_back(bx(V3(.62f, .32f, .14f), .1f, head * T(V3(0, .3f, -.56f)), hc));
      out.push_back(cylP(.3f, .2f, .14f, head * T(V3(0, .82f, -.25f)), hc)); break;
    case H_CURLY: for (int k = 0; k < 9; k++) { float a = k * 0.8f; out.push_back(cylP(.2f, .16f, .12f, head * T(V3(std::sin(a) * .55f, .55f + .1f * std::cos(a * 2), std::cos(a) * .45f - .15f)), hc)); }
      out.push_back(bx(V3(.62f, .36f, .14f), .1f, head * T(V3(0, .26f, -.56f)), hc)); break;
    case H_AFRO: out.push_back(cylP(.88f, .5f, .4f, head * T(V3(0, .45f, -.14f)), hc)); break;
    case H_PIGTAILS: out.push_back(bx(V3(.62f, .32f, .14f), .1f, head * T(V3(0, .3f, -.56f)), hc));
      for (int s2 = -1; s2 <= 1; s2 += 2) out.push_back(bx(V3(.14f, .42f, .14f), .1f, head * TR(V3(s2 * .82f, -.05f, -.2f), rotZ(s2 * .3f)), hc)); break;
  }
  if (!capHair && !hatOn && hs == H_NONE && L.stud) out.push_back(cylP(.3f, .1f, .04f, head * T(V3(0, .66f, 0)), L.face.mask ? L.face.maskCol : L.face.skin));
  // ---- beard (3D)
  V3 bc = L.beardCol;
  if (L.beard == B_FULL) { out.push_back(bx(V3(.56f, .2f, .26f), .12f, head * T(V3(0, -.6f, .44f)), bc));
    for (int s2 = -1; s2 <= 1; s2 += 2) out.push_back(bx(V3(.1f, .34f, .24f), .06f, head * T(V3(s2 * .6f, -.24f, .26f)), bc));
    out.push_back(bx(V3(.24f, .05f, .06f), .03f, head * T(V3(0, -.13f, .66f)), bc));
    if (L.face.age > 0) for (int k = 0; k < 7; k++) { float x = (k - 3) * .15f; out.push_back(bx(V3(.1f, .08f + .04f * hash1(k * 3.3f), .1f), .05f, head * TR(V3(x, -.8f - .04f * hash1(k), .5f + .05f * hash1(k * 7.f)), rotZ((hash1(k * 1.7f) - .5f) * .6f)), bc * (0.9f + 0.1f * hash1(k)))); } }
  if (L.beard == B_GOATEE) out.push_back(bx(V3(.17f, .13f, .12f), .06f, head * T(V3(0, -.56f, .55f)), bc));
  if (L.beard == B_MOUSTACHE) out.push_back(bx(V3(.26f, .055f, .06f), .03f, head * T(V3(0, -.13f, .66f)), bc));
  // ---- hats
  switch (L.hat) {
    case HAT_BEANIE: out.push_back(cylP(.74f, .3f, .2f, head * T(V3(0, .5f, -.02f)), L.hatCol));
      out.push_back(cylP(.75f, .09f, .05f, head * T(V3(0, .27f, -.02f)), L.hatCol2)); out.push_back(cylP(.16f, .12f, .1f, head * T(V3(0, .86f, 0)), L.hatCol2)); break;
    case HAT_CAP: out.push_back(cylP(.71f, .2f, .14f, head * T(V3(0, .58f, 0)), L.hatCol)); out.push_back(bx(V3(.58f, .04f, .32f), .03f, head * T(V3(0, .44f, .86f)), L.hatCol2)); break;
    case HAT_HOOD: out.push_back(cylP(.82f, .26f, .2f, head * T(V3(0, .6f, -.06f)), L.hatCol)); out.push_back(bx(V3(.8f, .7f, .2f), .14f, head * T(V3(0, .0f, -.72f)), L.hatCol));
      for (int s2 = -1; s2 <= 1; s2 += 2) out.push_back(bx(V3(.1f, .72f, .6f), .08f, head * T(V3(s2 * .8f, .0f, -.06f)), L.hatCol)); break;
    case HAT_FEDORA: out.push_back(cylP(1.05f, .04f, .03f, head * T(V3(0, .6f, 0)), L.hatCol)); out.push_back(cylP(.66f, .3f, .14f, head * T(V3(0, .86f, 0)), L.hatCol));
      out.push_back(cylP(.67f, .07f, .03f, head * T(V3(0, .66f, 0)), L.hatCol2)); break;
    case HAT_HEADBAND: out.push_back(cylP(.7f, .06f, .03f, head * T(V3(0, .5f, 0)), L.hatCol)); break;
    case HAT_BAND: out.push_back(cylP(.18f, .08f, .05f, head * T(V3(.5f, .55f, .3f)), L.hatCol)); break;   // a flower / clip
  }
  if (ps.gun) {
    Xf g = b.handR * R(rotX(PI / 2)) * T(V3(0, 0.05f, 0.0f));
    out.push_back(tag(P(V3(.12f, .42f, .2f), .04f, g * T(V3(0, .25f, .1f)), hex(0x18181c))));
    out.push_back(tag(P(V3(.1f, .22f, .12f), .03f, g * T(V3(0, -.05f, -.12f)), hex(0x2a2018))));
  }
  if (ps.flashlight) {
    Xf g = b.handL * R(rotX(PI / 2));
    out.push_back(tag(P(V3(.12f, .36f, .12f), .05f, g * T(V3(0, .25f, 0)), hex(0x30343c))));
    Part lens = P(V3(.13f, .03f, .13f), .02f, g * T(V3(0, .62f, 0)), hex(0xffffff)); lens.emis = V3(1.2f, 1.1f, .9f); out.push_back(tag(lens));
  }
  if (ps.money) {
    Xf g = b.handR * R(rotX(PI / 2) * rotZ(0.3f));
    Part m = P(V3(.3f, .14f, .03f), .01f, g * T(V3(0, .25f, .1f)), hex(0x4aa060), MONEY); out.push_back(tag(m));
  }
  return b;
}

// ============================================================ breath: puffs born along the timeline from a mouth
struct BreathEvent { float t0; };
inline void addPuff(std::vector<Puff>& puffs, V3 mouth, V3 fwd, float age, float life = 1.7f, float strength = 1.f) {
  if (age < 0 || age > life) return;
  float k = age / life;
  V3 c = mouth + fwd * (0.25f + age * 1.1f) + V3(0, age * 0.35f, 0);
  float r = 0.1f + 0.45f * std::sqrt(k);
  float d = strength * 0.6f * (1 - k) * (1 - k) * smooth(age / 0.12f);
  puffs.push_back({c, r, d, V3(0.85f, 0.9f, 1.0f)});
}
