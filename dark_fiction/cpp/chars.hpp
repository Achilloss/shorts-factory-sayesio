// Toy-block characters (R6-like proportions): legs, torso, arms, rounded head with a procedural face, hats, props.
#pragma once
#include "engine.hpp"

enum Hat { HAT_NONE, HAT_BEANIE, HAT_CAP, HAT_OLD, HAT_SHORT, HAT_BOB, HAT_HOOD };
struct Look {
  Face face; V3 top = hex(0x3060c0), top2 = hex(0xf0f0f0); int pattern = 0;
  V3 legs = hex(0x30303a), shoes = hex(0x1a1a1a), hands; bool gloves = false;
  int hat = HAT_NONE; V3 hatCol = hex(0xd04020), hatCol2 = hex(0xf0f0f0), hair = hex(0x2a1a10);
  bool ghost = false;   // not seen in mirrors
};
struct Pose {
  V3 pos; float yaw = 0, pitch = 0;   // pitch: whole body (lying = -pi/2)
  float sit = 0, kneel = 0, lean = 0;
  float headYaw = 0, headPitch = 0, headRoll = 0;
  float armLp = 0, armRp = 0, armLr = 0, armRr = 0;   // pitch (negative = forward/up), roll (outward)
  float legLp = 0, legRp = 0;
  bool gun = false, flashlight = false, money = false;
};
struct Built { Xf head, handR, handL, mouth; V3 headPos; };

inline Part P(V3 h, float r, Xf xf, V3 col, int kind = PLAIN, int res = 4) { Part p; p.h = h; p.r = r; p.xf = xf; p.col = col; p.kind = kind; p.res = res; return p; }

inline Built buildChar(std::vector<Part>& out, const Look& L, const Pose& ps) {
  Built b;
  const float PI = 3.14159265f;
  float hipY = 2.0f - ps.sit * 0.0f;
  Xf root = TR(ps.pos, rotY(ps.yaw) * rotX(ps.pitch));
  float kneelDrop = ps.kneel * 1.25f;
  Xf hips = root * T(V3(0, hipY - kneelDrop, 0));
  auto tag = [&](Part p) { p.noReflect = L.ghost; return p; };
  V3 handCol = L.gloves ? hex(0x141416) : L.face.skin;
  // legs
  for (int s = -1; s <= 1; s += 2) {
    float lp = (s < 0 ? ps.legLp : ps.legRp) - ps.sit * PI / 2 + ps.kneel * 1.35f;
    Xf leg = hips * T(V3(s * 0.5f, 0, 0)) * R(rotX(lp)) * T(V3(0, -1.0f, 0));
    Part p = P(V3(.49f, 1.f, .5f), .12f, leg, L.legs, LIMB); p.col2 = L.shoes; p.skinFrac = 0.16f; out.push_back(tag(p));
  }
  // torso
  Xf torso = hips * R(rotX(ps.lean)) * T(V3(0, 1.0f, 0));
  { Part p = P(V3(1.f, 1.f, .52f), .14f, torso, L.top, TORSO, 5); p.col2 = L.top2; p.pattern = L.pattern; out.push_back(tag(p)); }
  // arms
  for (int s = -1; s <= 1; s += 2) {
    float ap = s < 0 ? ps.armLp : ps.armRp, ar = s < 0 ? ps.armLr : ps.armRr;
    Xf arm = torso * T(V3(s * 1.5f, 0.8f, 0)) * R(rotX(ap) * rotZ(s * ar)) * T(V3(0, -0.85f, 0));
    Part p = P(V3(.48f, 1.f, .48f), .12f, arm, L.top, LIMB); p.col2 = handCol; p.skinFrac = 0.17f; out.push_back(tag(p));
    Xf hand = arm * T(V3(0, -1.0f, 0));
    if (s > 0) b.handR = hand; else b.handL = hand;
  }
  // head
  Xf head = torso * T(V3(0, 1.0f, 0)) * R(rotY(ps.headYaw) * rotX(ps.headPitch) * rotZ(ps.headRoll)) * T(V3(0, 0.66f, 0));
  b.head = head; b.headPos = head * V3(0, 0, 0); b.mouth = head * T(V3(0, -0.28f, 0.64f));
  {
    Part p = P(V3(.68f, .64f, .62f), .2f, head, L.face.mask ? L.face.maskCol : L.face.skin, HEAD, 10);
    p.face = &L.face; p.spec = 0.18f; p.shin = 20; out.push_back(tag(p));
  }
  switch (L.hat) {
    case HAT_BEANIE: {
      out.push_back(tag(P(V3(.72f, .26f, .66f), .16f, head * T(V3(0, .5f, -.01f)), L.hatCol)));
      out.push_back(tag(P(V3(.74f, .1f, .68f), .06f, head * T(V3(0, .3f, -.01f)), L.hatCol2)));
      out.push_back(tag(P(V3(.16f, .14f, .16f), .12f, head * T(V3(0, .82f, 0)), L.hatCol2)));
    } break;
    case HAT_CAP: {
      out.push_back(tag(P(V3(.71f, .2f, .65f), .12f, head * T(V3(0, .55f, 0)), L.hatCol)));
      out.push_back(tag(P(V3(.6f, .04f, .32f), .03f, head * T(V3(0, .4f, .82f)), L.hatCol2)));
    } break;
    case HAT_OLD: {   // bald crown, white tufts at the sides and back
      for (int s = -1; s <= 1; s += 2) out.push_back(tag(P(V3(.12f, .26f, .46f), .1f, head * T(V3(s * .7f, .12f, -.08f)), L.hair)));
      out.push_back(tag(P(V3(.6f, .22f, .1f), .09f, head * T(V3(0, .1f, -.66f)), L.hair)));
    } break;
    case HAT_SHORT: out.push_back(tag(P(V3(.71f, .14f, .66f), .1f, head * T(V3(0, .58f, -.02f)), L.hair))); break;
    case HAT_BOB: {
      out.push_back(tag(P(V3(.74f, .16f, .68f), .12f, head * T(V3(0, .58f, -.02f)), L.hair)));
      out.push_back(tag(P(V3(.76f, .5f, .3f), .14f, head * T(V3(0, .1f, -.42f)), L.hair)));
      for (int s = -1; s <= 1; s += 2) out.push_back(tag(P(V3(.1f, .5f, .5f), .08f, head * T(V3(s * .74f, .12f, -.1f)), L.hair)));
    } break;
    case HAT_HOOD: {
      out.push_back(tag(P(V3(.8f, .2f, .74f), .16f, head * T(V3(0, .62f, -.04f)), L.hatCol)));
      out.push_back(tag(P(V3(.8f, .7f, .2f), .14f, head * T(V3(0, .0f, -.7f)), L.hatCol)));
      for (int s = -1; s <= 1; s += 2) out.push_back(tag(P(V3(.1f, .72f, .62f), .08f, head * T(V3(s * .8f, .0f, -.06f)), L.hatCol)));
    } break;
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
