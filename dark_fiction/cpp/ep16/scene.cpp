// EP 16 — THE IMAGINARY FRIEND. Sam talks to an empty chair. The same room, the same frame, the real one: Matt sits in that chair, and Sam is what a doctor is making him forget.
#include "meta.hpp"
#include "lines.hpp"
#include "../episode.hpp"

// ---------------------------------------------------------------- one room, two versions
const V3 RC(0, 0, 2.0f), TB(0, 0, -1.5f), SEAT_S(-1.95f, 0, -1.5f), SEAT_M(1.95f, 0, -1.5f), DOORP(3.3f, 0, -4.4f), DOCP(0.3f, 0, -3.9f), MM(3.7f, 0, -2.9f), GH(-3.55f, 0, -4.7f), BED(-4.6f, 0, -3.2f);
const float NIGHT = 9.1f, SW = 14.1f, PAPER0 = 26.75f, PAPER1 = 27.95f;
Look samL, momL, mattL, mmL, docL;
Look mk(uint32_t skin, int hair, uint32_t hc, uint32_t top, uint32_t top2, int pat, bool fem = false, int beard = B_NONE, uint32_t bc = 0x2a1a10) {
  Look L; L.face.skin = hex(skin); L.hairStyle = hair; L.hair = hex(hc); L.top = hex(top); L.top2 = hex(top2); L.pattern = pat; L.face.female = fem; L.beard = beard; L.beardCol = hex(bc); L.face.mouthCurve = -0.3f; L.face.brow = hex(hc); return L;
}
// a child's crayon drawing: Matt, his friend Sam, and Sam's mom
enum { DRAW = 100 };
float g_sam = 1, g_mom = 1;
bool drawMat(const Scene&, const Part& pt, const GB& g, V3& out, V3& emis, float& spec, float&, V3&) {
  if (pt.kind != DRAW) return false;
  float u = pt.pattern == 1 ? g.l.x : g.l.x, v = pt.pattern == 1 ? -g.l.z : g.l.y; float asp = pt.h.x / (pt.pattern == 1 ? pt.h.z : pt.h.y); u *= asp;
  V3 c = hex(0xfaf6ea); float wob = .012f * std::sin(v * 40) + .01f * std::sin(u * 33 + 1); float cr = .72f + .28f * vnoise(u * 46 + v * 30, v * 18 - u * 9);
  auto ink = [&](float d, V3 col, float a) { c = mix3(c, col, a * cr * (1 - sstep(-.008f, .012f, d))); };
  auto person = [&](float cx, float k, V3 skin, V3 hair, V3 top, V3 legs, float a, bool dress) {
    float x = (u - cx) / k + wob, y = (v + .52f) / k;
    ink(std::max(std::fabs(std::fabs(x) - .12f) - .07f, std::fabs(y - .2f) - .2f), legs, a);
    ink(std::max(std::fabs(x) - (dress ? .2f + .16f * (1 - (y - .3f) / .5f) : .22f), std::fabs(y - .6f) - .24f), top, a);
    for (int s = -1; s <= 1; s += 2) ink(sdSeg(x, y, s * .2f, .78f, s * .48f, .5f) - .05f, skin, a);
    ink(std::hypot(x, y - 1.05f) - .26f, hair, a); ink(std::hypot(x, y - 1.0f) - .22f, skin, a);
    for (int s = -1; s <= 1; s += 2) ink(std::hypot(x - s * .08f, y - 1.04f) - .03f, hex(0x141012), a); ink(sdSeg(x, y, -.08f, .9f, .08f, .9f) - .015f, hex(0x141012), a);
  };
  ink(std::fabs(v + .54f) - .02f, hex(0x4aa03a), 1);
  person(-.5f * asp, .62f, hex(0x7a4a2c), hex(0x18100c), hex(0x2aa04a), hex(0x2a3a7a), 1, false);
  person(.12f * asp, .62f, hex(0xf0b080), hex(0xf0c040), hex(0xe03028), hex(0x2a5ac0), g_sam, false);
  person(.62f * asp, .82f, hex(0xf0b080), hex(0xc0501a), hex(0xf0b820), hex(0xf0b080), g_mom, true);
  auto label = [&](float cx, const char* s, float w, float a) { float lu = (u - cx * asp) / w * .5f + .5f, lv = (v + .74f) / .13f * .5f + .5f; if (lu > 0 && lu < 1 && lv > 0 && lv < 1) c = mix3(c, hex(0x3a3a8a), a * cr * textMask(s, lu, lv, w / .13f, .05f)); };
  label(-.5f, "ME", .3f, 1); label(.12f, "SAM", .3f, g_sam); label(.62f, "HIS MOM", .3f, g_mom);
  spec = .05f; out = c; emis = c * .12f; return true;
}
// the frame that is used twice: Sam's world, then the real one
Cam twin(float p) { return lookCam(lerpV(V3(0.2f, 4.6f, 8.2f), V3(0.1f, 4.2f, 7.1f), p), V3(0.05f, 2.8f, -1.8f), 60); }

void setup() {
  g_epMat = drawMat;
  // SAM: 6, peach skin, blond bowl hair, red and white stripes. HIS MOM: same skin, auburn ponytail, sunflower dress
  samL = mk(0xf6bd90, H_BOBCUT, 0xf0c84a, 0xe0322a, 0xffffff, 6); samL.legs = hex(0x2f62c8); samL.shoes = hex(0xffffff); samL.face.blush = .4f; samL.face.brow = hex(0xa07020);
  momL = mk(0xf4bc94, H_PONY, 0xb8481c, 0xf6b81e, 0xffffff, 7, true); momL.legs = hex(0xf4bc94); momL.shoes = hex(0xd04a2a); momL.hatCol2 = hex(0x2aa0d0); momL.face.lipCol = hex(0xc83a3a);
  // MATT: 7, deep brown skin, black curls, green hoodie. HIS MOM: braided bun, violet blouse. DR. HALE: olive skin, black hair and full beard, teal cardigan, glasses
  mattL = mk(0x7a482a, H_CURLY, 0x18100c, 0x1f9a4a, 0xf0f0f0, 2); mattL.legs = hex(0x2a3468); mattL.shoes = hex(0xf0a020);
  mmL = mk(0x84502f, H_BUN, 0x1a100c, 0x7a3ac0, 0xf0c0ff, 1, true); mmL.legs = hex(0x2a2436); mmL.face.lipCol = hex(0x9a2a50);
  docL = mk(0xd0a27a, H_SIDE, 0x1c1a20, 0x127a80, 0xf4f0e6, 1, false, B_FULL, 0x1c1a20); docL.face.glasses = true; docL.face.glassCol = hex(0xd8d8e0); docL.legs = hex(0x4a4038); docL.shoes = hex(0x5a2a14);

  auto B = [](const char* n) { return BUILT[n]; };
  // ---- HOOK: a boy, a table, a cup hanging in the air over an empty chair
  shot(0, 1.7f, [=](float t) { return twin(prog(t, 0, 2.2f)); });
  shot(1.7f, 3.0f, [=](float t) { Built s = B("sam"); float p = prog(t, 1.7f, 3.0f); return lookCam(s.headPos + V3(mixf(3.0f, 2.6f, p), 0.4f, 1.7f), s.headPos - V3(-0.15f, 0.35f, 0), 46); });
  // L2: his mother in the doorway
  shot(3.0f, 5.0f, [=](float t) { float p = prog(t, 3.0f, 5.0f); return lookCam(lerpV(V3(0.4f, 4.7f, 2.2f), V3(0.9f, 4.6f, 1.6f), p), V3(2.6f, 3.4f, -4.4f), 52); });
  // the chair answers
  shot(5.0f, 6.1f, [=](float t) { float p = prog(t, 5.0f, 6.1f); return lookCam(lerpV(V3(-1.9f, 3.7f, 0.9f), V3(-1.5f, 3.6f, 0.7f), p), V3(1.7f, 2.0f, -1.7f), 48); });
  // L3, to her
  shot(6.1f, 8.0f, [=](float t) { Built s = B("sam"); float p = prog(t, 6.1f, 8.0f); return faceCam(s, mixf(3.5f, 2.9f, p), 0.5f, 0.25f, 46, 0.4f); });
  // wide: mother, son, chair
  shot(8.0f, NIGHT, [=](float t) { float p = prog(t, 8.0f, NIGHT); return lookCam(lerpV(V3(-3.6f, 5.6f, 5.2f), V3(-3.2f, 5.3f, 4.7f), p), V3(0.7f, 2.6f, -2.6f), 60); });
  // ---- NIGHT
  shot(NIGHT, 10.3f, [=](float t) { float p = prog(t, NIGHT, 10.3f); return lookCam(lerpV(V3(0.6f, 6.0f, 3.2f), V3(0.0f, 5.6f, 2.5f), p), V3(-3.5f, 2.0f, -3.8f), 58); });
  shot(10.3f, 12.3f, [=](float t) { Built s = B("sam"); float p = prog(t, 10.3f, 12.3f); return lookCam(s.headPos + lerpV(V3(1.5f, 2.6f, 2.7f), V3(1.2f, 2.2f, 2.3f), p), s.headPos + V3(0.1f, 0, 0.35f), 46); });
  shot(12.3f, SW, [=](float t) { Built s = B("sam"); float p = prog(t, 12.3f, SW); V3 h = B("hand").headPos; return lookCam(h + lerpV(V3(0.6f, 3.4f, 3.6f), V3(0.4f, 3.0f, 3.1f), p), h * .6f + s.headPos * .4f + V3(0.1f, .1f, 0), 52); });
  // ---- THE SAME FRAME, the real room
  shot(SW, 15.8f, [=](float t) { return twin(prog(t, SW, 16.3f)); });
  shot(15.8f, 18.5f, [=](float t) { Built d = B("doc"); float p = prog(t, 15.8f, 18.5f); return lookCam(d.headPos + lerpV(V3(0.9f, 0.3f, 4.9f), V3(0.8f, 0.25f, 4.2f), p), d.headPos - V3(-0.1f, 0.85f, 0), 48); });
  shot(18.5f, 20.3f, [=](float t) { Built m = B("matt"); float p = prog(t, 18.5f, 20.3f); return lookCam(m.headPos + V3(-mixf(3.0f, 2.6f, p), 0.35f, 1.7f), m.headPos - V3(0.15f, 0.35f, 0), 46); });
  // "With his mom." the corner
  shot(20.3f, 22.0f, [=](float t) { float p = prog(t, 20.3f, 22.0f); return lookCam(lerpV(V3(0.0f, 4.7f, 2.6f), V3(-0.6f, 4.5f, 1.8f), p), GH + V3(0.45f, 2.9f, 0), 52); });
  // L7
  shot(22.0f, 25.0f, [=](float t) { float p = prog(t, 22.0f, 25.0f); return lookCam(GH + lerpV(V3(1.9f, 4.8f, 5.6f), V3(1.6f, 4.6f, 4.9f), p), GH + V3(0.1f, 3.5f, 0.3f), 50); });
  // L8
  shot(25.0f, 26.7f, [=](float t) { Built d = B("doc"); float p = prog(t, 25.0f, 26.7f); return lookCam(d.headPos + lerpV(V3(0.5f, 0.2f, 4.6f), V3(0.6f, 0.15f, 4.1f), p), d.headPos - V3(-0.2f, 0.95f, 0), 48); });
  // the drawing forgets them
  shot(26.7f, 28.1f, [=](float t) { float p = prog(t, 26.7f, 28.1f); V3 c = TB + V3(0, 2.16f, 0.1f); return lookCam(c + lerpV(V3(0, 3.5f, 1.4f), V3(0, 3.1f, 1.15f), p), c + V3(0, 0, .22f), 52); });
  // the corner again: her arms close on nothing; she looks at us
  shot(28.1f, END, [=](float t) { float p = prog(t, 28.1f, 30.9f); return lookCam(GH + lerpV(V3(0.9f, 4.6f, 4.7f), V3(0.5f, 4.5f, 2.9f), p), GH + lerpV(V3(0.1f, 3.4f, 0), V3(0, 4.2f, 0), p), 48); });
}

// ---------------------------------------------------------------- furniture
void chair(std::vector<Part>& o, V3 c, float yaw, V3 col) {
  Xf x = TR(c, rotY(yaw)); auto b = [&](V3 p, V3 h) { o.push_back(P(h, .05f, x * T(p), col)); };
  b(V3(0, .98f, 0), V3(.62f, .09f, .6f)); b(V3(0, 1.95f, -.55f), V3(.62f, .2f, .07f)); b(V3(0, 2.45f, -.55f), V3(.62f, .16f, .07f));
  for (int s = -1; s <= 1; s += 2) { b(V3(s * .54f, .45f, .5f), V3(.07f, .45f, .07f)); b(V3(s * .54f, 1.3f, -.55f), V3(.07f, 1.3f, .07f)); }
}
void cup(std::vector<Part>& o, V3 c, V3 col, float tilt = 0) { Xf x = TR(c, rotZ(tilt)); Part p = P(V3(.2f, .22f, .2f), .05f, x, col); p.shape = 1; p.spec = .6f; o.push_back(p); Part q = P(V3(.16f, .02f, .16f), .01f, x * T(V3(0, .215f, 0)), hex(0x6a3018)); q.shape = 1; o.push_back(q); o.push_back(P(V3(.05f, .12f, .03f), .03f, x * T(V3(0, 0, .25f)), col)); }
void room(Scene& S, float t, bool real) {
  auto& o = S.parts; RoomOpt R; bool night = !real && t >= NIGHT;
  R.door = 0; R.doorOff = DOORP.x; R.doorW = 2.8f; R.doorH = 6.4f; R.window = 2; R.winOff = -1.1f; R.winW = 4.6f; R.winY0 = 3.4f; R.winY1 = 7.8f;
  if (!real) { R.floorKind = FLOOR; R.floor = hex(0xe0a860); R.wallKind = WALL; R.wallA = hex(0x86dcd0); R.wallB = hex(0xb4f0e2); R.wallPattern = 1; R.ceil = hex(0xfff0d0); R.sky0 = night ? hex(0x1a2a6a) : V3(1.5f, 1.4f, 1.1f); R.sky1 = night ? hex(0x4a5ac0) : V3(1.6f, 1.5f, 1.3f); }
  else { R.floorKind = CARPET; R.floor = hex(0x6a7a86); R.wallKind = PLASTER; R.wallA = hex(0x9a94a8); R.ceil = hex(0xb0b8ba); R.sky0 = V3(1.0f, 1.0f, 1.0f); R.sky1 = V3(1.3f, 1.25f, 1.1f); }
  addRoom(o, RC, 6.6f, 8.0f, 8.6f, R);
  // hall behind the door, frame
  V3 fr = real ? hex(0x5a6468) : hex(0xffffff);
  { Part h = box(V3(DOORP.x, 4, -9.2f), V3(3.5f, 5, .1f), real ? hex(0x6a7074) : hex(0xffd890)); if (night) h.emis = V3(1.1f, .65f, .25f); else if (!real) h.emis = V3(.5f, .4f, .2f); o.push_back(h); o.push_back(box(V3(DOORP.x, -.1f, -7.6f), V3(3.5f, .1f, 1.5f), real ? hex(0x5a6068) : hex(0xe0a860))); }
  for (int s = -1; s <= 1; s += 2) o.push_back(box(V3(DOORP.x + s * 1.5f, 3.2f, -5.95f), V3(.14f, 3.2f, .12f), fr)); o.push_back(box(V3(DOORP.x, 6.5f, -5.95f), V3(1.64f, .14f, .12f), fr));
  // the table and the two chairs stand in the same place in both rooms
  V3 wood = real ? hex(0xc8a070) : hex(0xffffff);
  { Part tp = P(V3(.98f, .09f, .98f), .05f, T(TB + V3(0, 2.0f, 0)), wood); tp.shape = 1; o.push_back(tp); Part lg = P(V3(.16f, 1.0f, .16f), .03f, T(TB + V3(0, 1.0f, 0)), wood * .9f); lg.shape = 1; o.push_back(lg); Part ft = P(V3(.5f, .06f, .5f), .03f, T(TB + V3(0, .06f, 0)), wood * .8f); ft.shape = 1; o.push_back(ft); }
  float slide = real ? 0 : kf(t, {{0, 0}, {5.4f, 0}, {5.85f, .55f}});
  chair(o, SEAT_S, PI / 2, real ? hex(0x8a6a4a) : hex(0xe83a2a)); if (!night) chair(o, SEAT_M + V3(slide, 0, 0), -PI / 2 - slide * .35f, real ? hex(0x8a6a4a) : hex(0x2a78e0));
  // the calendar on the wall
  V3 cw(-0.05f, 5.2f, -5.9f);
  o.push_back(box(cw, V3(.95f, 1.1f, .05f), hex(0xfaf8f0))); o.push_back(sign(cw + V3(0, .78f, .05f), V3(.95f, .32f, .03f), 0, real ? hex(0x2a4a7a) : hex(0xe04030), hex(0xffffff), real ? "MARCH 2026" : "MARCH")); 
  for (int i = 0; i < 28; i++) o.push_back(box(cw + V3(-.72f + (i % 7) * .24f, .25f - (i / 7) * .32f, .06f), V3(.08f, .1f, .02f), real && i < 17 ? hex(0xb04040) : hex(0xb8b8c0)));
  if (!real) {
    { Part r = P(V3(2.6f, .03f, 2.2f), .02f, T(V3(0, .03f, -1.4f)), hex(0x58b8e8), PLAIN); r.shape = 1; r.h = V3(2.7f, .03f, 2.7f); o.push_back(r); r.h = V3(2.0f, .035f, 2.0f); r.col = hex(0xfff2c0); o.push_back(r); }
    // bed
    o.push_back(box(BED + V3(0, .5f, 0), V3(1.5f, .4f, 2.6f), hex(0xffffff))); o.push_back(box(BED + V3(0, 1.0f, 0), V3(1.42f, .2f, 2.5f), hex(0xf0f0ff))); o.push_back(box(BED + V3(0, 1.5f, -2.6f), V3(1.5f, 1.5f, .12f), hex(0xf08a3a)));
    o.push_back(P(V3(.95f, .16f, .5f), .14f, T(BED + V3(0, 1.3f, -1.95f)), hex(0xffd24a)));
    if (!night) o.push_back(P(V3(1.46f, .16f, 1.6f), .12f, T(BED + V3(0, 1.2f, .85f)), hex(0x3a6ae0), FABRIC));
    // toys, a kite, a shelf
    const uint32_t tc[5] = {0xe83a2a, 0x2a9a4a, 0x2a78e0, 0xf0a020, 0xa04ae0}; for (int i = 0; i < 5; i++) o.push_back(boxR(V3(5.4f + .4f * (i % 2), .4f + .78f * (i / 2), -3.6f + .8f * (i % 3)), V3(.38f, .38f, .38f), i * .4f, hex(tc[i]), PLAIN, .06f));
    o.push_back(box(V3(-2.5f, 5.5f, -5.8f), V3(1.1f, .07f, .3f), hex(0xffffff))); for (int i = 0; i < 4; i++) { Part b = P(V3(.17f, .3f + .1f * (i % 2), .17f), .1f, T(V3(-3.2f + i * .45f, 5.9f + .1f * (i % 2), -5.75f)), hex(tc[(i + 1) % 5])); b.shape = i % 2; o.push_back(b); }
  } else {
    o.push_back(sign(V3(-2.55f, 5.9f, -5.85f), V3(1.25f, .55f, .06f), 0, hex(0x1a4a50), hex(0xf4f0e0), "DR. HALE|CHILD THERAPY"));
    o.push_back(box(V3(-5.4f, 2.0f, 4.0f), V3(.8f, 2.0f, 2.0f), hex(0x6a4a30), BOOKS));
    o.push_back(box(V3(5.3f, .9f, 1.6f), V3(1.1f, .5f, 2.4f), hex(0xc85a30), FABRIC, .2f)); o.push_back(box(V3(6.2f, 1.9f, 1.6f), V3(.35f, 1.1f, 2.4f), hex(0xb84e28), FABRIC, .2f));
    { Part pt = P(V3(.45f, .5f, .45f), .1f, T(V3(1.55f, .5f, -5.2f)), hex(0xe8e0d0)); pt.shape = 1; o.push_back(pt); for (int k = 0; k < 6; k++) o.push_back(P(V3(.1f, .9f, .28f), .09f, TR(V3(1.55f, 1.6f, -5.2f), rotY(k * 1.05f) * rotX(.45f)) * T(V3(0, .3f, 0)), hex(0x2a8a4a))); }
    // doctor's chair
    o.push_back(box(DOCP + V3(0, .75f, -.1f), V3(1.1f, .72f, .9f), hex(0xe0b040), FABRIC, .15f)); o.push_back(box(DOCP + V3(0, 2.2f, -1.0f), V3(1.1f, 1.7f, .28f), hex(0xd0a030), FABRIC, .15f));
    // the drawing and crayons
    { Part d = P(V3(.92f, .012f, .66f), .005f, T(TB + V3(0, 2.11f, .12f)), hex(0xffffff), DRAW, 2); d.pattern = 1; o.push_back(d); }
    const uint32_t cc[4] = {0xe03028, 0xf0b820, 0x2aa04a, 0x2a5ac0}; for (int i = 0; i < 4; i++) { Part k = P(V3(.035f, .17f, .035f), .015f, TR(TB + V3(-.55f + .33f * i, 2.14f, -.72f + .06f * (i % 2)), rotY(i * 1.3f) * rotX(PI / 2)), hex(cc[i])); k.shape = 1; o.push_back(k); }
    // blinds: hard sun in stripes
    for (int i = 0; i < 9; i++) o.push_back(box(V3(-6.75f, 3.7f + i * .5f, .9f), V3(.05f, .1f, 2.3f), hex(0xe8e8e0)));
  }
  // light: Sam's world has none that casts a shadow
  if (!real && !night) { S.hemiSky = V3(.62f, .58f, .5f); S.hemiGround = V3(.44f, .38f, .28f); S.points.push_back({V3(-1, 7.0f, 6), V3(1.0f, .9f, .7f) * .5f, .012f}); S.points.push_back({V3(4, 6, 2), V3(1.0f, .8f, .5f) * .3f, .02f}); S.exposure = .95f; S.fogCol = V3(1.0f, .9f, .75f); S.fogDen = .008f; S.vignette = .35f; }
  if (night) { S.hemiSky = V3(.035f, .05f, .13f); S.hemiGround = V3(.03f, .035f, .08f); S.points.push_back({V3(-5.6f, 6.4f, 1.0f), V3(.5f, .75f, 1.8f) * .8f, .04f}); S.points.push_back({V3(DOORP.x, 4.6f, -6.6f), V3(1.8f, 1.0f, .4f) * 1.2f, .06f}); S.points.push_back({V3(-1.0f, 5, 2), V3(.3f, .4f, .9f) * .6f, .03f}); S.exposure = 1.0f; S.fogCol = V3(.01f, .015f, .05f); S.fogDen = .012f; S.vignette = .7f; }
  if (real) { S.hasSpot = true; S.spot.pos = V3(-13, 10.8f, 4.0f); S.spot.dir = norm(V3(.6f, 1.2f, -2.6f) - S.spot.pos); S.spot.col = V3(1.9f, 1.6f, 1.15f) * 1.5f; S.spot.cosIn = std::cos(.34f); S.spot.cosOut = std::cos(.4f);
    S.hemiSky = V3(.15f, .17f, .19f); S.hemiGround = V3(.06f, .06f, .065f); S.points.push_back({V3(1, 7.4f, 5), V3(.75f, .85f, .95f) * .7f, .02f}); S.points.push_back({V3(4.5f, 6.5f, 0), V3(1.0f, .8f, .6f) * .5f, .03f}); S.points.push_back({V3(-1.4f, 5.6f, .4f), V3(.8f, .85f, .9f) * .35f, .04f}); S.exposure = .95f; S.fogCol = V3(.08f, .1f, .11f); S.fogDen = .006f; S.beamDen = .05f; S.vignette = .6f; }
}
V3 cupAt(const Built& b) { return b.handL * V3(0.12f, -0.12f, -0.1f); }
Pose mattPose(float t, float drink) { Pose p; p.scale = .72f; p.pos = SEAT_M; p.yaw = -PI / 2; p.sit = 1; p.armRp = -1.9f * drink - .55f * (1 - drink); p.armRr = -.42f * drink; p.armLp = -.75f; p.lean = .02f * std::sin(t * 2); return p; }

Scene build(float t) {
  Scene S; bool real = t >= SW; float br = .02f * std::sin(t * 2.0f); g_time = t;
  room(S, t, real);
  const float drinkA = kf(t, {{0, .9f}, {.9f, 1}, {5.0f, 1}, {5.5f, 0}});
  if (!real) {
    bool night = t >= NIGHT;
    // ---- the cup of someone we cannot see: it hangs exactly where Matt's hand will be
    if (!night) { Scene tmp; Look g = mattL; Pose gp = mattPose(t, drinkA); Built gb = put(tmp, "nobody", g, gp); V3 h = gb.handR * V3(0, -.1f, 0); V3 rest = TB + V3(.62f, 2.32f, .1f); float k = kf(t, {{5.0f, 0}, {5.4f, 1}}); cup(S.parts, mix3(h + V3(-.12f, .22f, 0), rest, k) + V3(0, .03f * std::sin(t * 3) * (1 - k), 0), hex(0x2a78e0), .25f * (1 - k)); cup(S.parts, TB + V3(-.62f, 2.32f, .1f), hex(0xe83a2a)); }
    // ---- Sam
    Look L = samL; Pose p; Face& f = L.face; p.scale = .72f;
    if (!night) {
      p.pos = SEAT_S; p.yaw = PI / 2; p.sit = 1; p.lean = .05f + br; p.armLp = -.8f; p.armRp = -.75f;
      float toMom = kf(t, {{0, 0}, {1.5f, 0}, {2.0f, .45f}, {3.0f, .3f}, {5.0f, 0}, {5.9f, 0}, {6.5f, 1}, {7.7f, 1}, {8.4f, .1f}});
      p.headYaw = -.0f + .75f * toMom * (t > 5 ? 1.f : -.9f); p.headPitch = -.04f + .03f * std::sin(t * 1.7f); f.browAngle = .75f; f.browRaise = .35f; f.lidTop = .1f; f.mouthCurve = -.5f; f.gazeX = .3f * std::sin(t * 1.3f); f.eyeScale = 1.06f;
      if (t > 5) { f.browAngle = .9f; f.eyeScale = 1.1f; } f.mouthOpen = talk("L1 L3", t) * .75f; if (t > 5.9f) p.armRp = -.75f - .5f * kf(t, {{6.1f, 0}, {6.5f, 1}, {7.6f, 1}, {8.0f, 0}});
    } else {
      p.pos = BED + V3(0, 1.55f, 1.65f); p.pitch = -PI / 2; p.yaw = 0; p.headYaw = .5f + .05f * std::sin(t * .9f); p.headPitch = .05f; p.armLp = -.15f; p.armRp = -.35f; p.armRr = kf(t, {{10.0f, .2f}, {11.0f, 1.25f}}) + .03f * std::sin(t * 2.2f);
      f.browAngle = 1.0f; f.browRaise = .4f; f.lidTop = .2f; f.mouthCurve = -.7f; f.gazeX = .7f; f.tremble = .5f; f.mouthOpen = talk("L4", t) * .5f; f.eyeScale = 1.05f;
    }
    blinkFace(f, t, 2); size_t n0 = S.parts.size(); Built b = put(S, "sam", L, p); BUILT["hand"].headPos = b.handR * V3(0, 0, 0);
    if (night) {   // forgetting has already begun: he is going thin
      float a = kf(t, {{11.9f, 1}, {13.6f, .32f}}); for (size_t i = n0; i < S.parts.size(); i++) { bool arm = i == n0 + 4; S.parts[i].alpha = arm ? a : mixf(1, a, .35f); S.parts[i].emis = V3(.1f, .14f, .3f) * (1 - a) * (arm ? 1.f : .4f); }
      S.parts.push_back(P(V3(1.46f, .3f, 1.25f), .2f, T(BED + V3(0, 1.62f, 1.3f)), hex(0x3a6ae0), FABRIC));
      chair(S.parts, V3(-1.75f, 0, -4.3f), -PI / 2, hex(0x2a78e0));   // the blue chair now watches the bed
    }
    // ---- his mother in the doorway
    Look M = momL; Pose m; Face& mf = M.face; m.pos = mix3(DOORP + V3(0, 0, -1.6f), DOORP, smooth(prog(t, 2.7f, 3.5f))); if (night) m.pos = DOORP + V3(0, 0, -1.4f); m.yaw = yawTo(DOORP, V3(-1, 0, 1)); m.lean = br;
    float w = prog(t, 2.7f, 3.5f); if (w > 0 && w < 1) { m.legLp = .4f * std::sin(t * 9); m.legRp = -m.legLp; }
    float pt = kf(t, {{3.3f, 0}, {3.7f, 1}, {4.5f, 1}, {5.0f, 0}}), fear = kf(t, {{7.6f, 0}, {8.2f, 1}}); m.armLp = -.12f - 1.1f * pt - .9f * fear; m.armRp = -.1f - .8f * fear; m.armLr = m.armRr = -.25f * fear; if (t > 8.0f && !night) m.yaw = yawTo(DOORP, SEAT_M);
    m.headYaw = -.1f + .06f * std::sin(t * 1.1f); m.headPitch = .12f; mf.browAngle = mixf(.25f, 1.0f, fear); mf.browRaise = .5f * fear; mf.eyeScale = 1 + .2f * fear; mf.mouthCurve = -.4f; mf.lidTop = .15f; mf.mouthOpen = std::max(talk("L2", t) * .75f, .15f * fear); mf.gazeY = -.4f; blinkFace(mf, t, 5);
    if (night) { m.armLp = m.armRp = -1.0f; m.armLr = m.armRr = -.35f; mf.eyeScale = 1.05f; mf.mouthOpen = 0; }
    if (t > 2.7f) put(S, "mom", M, m);
    if (t < .15f) S.fade = t / .15f;
    return S;
  }
  // ================================================================ the real room
  g_sam = 1 - smooth(prog(t, PAPER0 + .1f, PAPER0 + .8f)); g_mom = 1 - .85f * smooth(prog(t, PAPER0 + .65f, PAPER1));
  { // Matt, in the chair that was never empty
    float drink = kf(t, {{SW, 1}, {14.9f, 1}, {15.4f, 0}}); Look L = mattL; Pose p = mattPose(t, drink); Face& f = L.face;
    float corner = kf(t, {{18.5f, 0}, {19.6f, .15f}, {20.1f, 1}, {21.6f, 1}, {25.0f, .8f}, {25.5f, 0}}); p.headYaw = .62f * corner + (t > 15.6f && t < 18.4f ? -.45f * 0 + .35f : 0.f); p.headPitch = .08f + .03f * std::sin(t * 1.4f) + (t > 25.4f ? .22f : 0.f);
    f.browAngle = .6f; f.browRaise = .25f; f.lidTop = .2f; f.mouthCurve = -.45f; f.mouthOpen = talk("L6", t) * .75f; f.gazeX = .5f * corner; if (t > 18.4f && t < 20) f.gazeY = -.5f * (1 - corner); blinkFace(f, t, 3);
    Built b = put(S, "matt", L, p); float k = kf(t, {{14.9f, 0}, {15.4f, 1}}); cup(S.parts, mix3(b.handR * V3(0, -.1f, 0) + V3(-.12f, .22f, 0), TB + V3(.72f, 2.32f, -.6f), k), hex(0x2a78e0), .25f * (1 - k));
  }
  { // Matt's mother, a hand on his shoulder
    Look L = mmL; Pose p; Face& f = L.face; p.pos = MM; p.yaw = yawTo(MM, V3(-.5f, 0, -1.6f)); p.lean = br; p.armRp = -.9f; p.armRr = .05f; p.armLp = -.85f; p.armLr = -.4f; p.headPitch = .18f; p.headYaw = .15f * std::sin(t * .8f);
    f.browAngle = .8f; f.lidTop = .25f; f.mouthCurve = -.4f; blinkFace(f, t, 6); if (!(t >= 18.5f && t < 20.3f) && !(t >= 20.3f && t < 25.0f)) put(S, "mm", L, p);
  }
  { // the doctor writes them away
    Look L = docL; Pose p; Face& f = L.face; p.pos = DOCP; p.sit = 1; p.yaw = .25f; p.lean = .04f + br; p.pos.y = -.1f;
    float toM = kf(t, {{15.6f, .2f}, {16.0f, 1}, {17.9f, 1}, {18.4f, .2f}, {24.8f, .2f}, {25.1f, 1}}); p.headYaw = .3f * toM; p.headPitch = .12f; p.armLp = -1.1f; p.armLr = -.35f; p.armRp = -1.05f + .05f * std::sin(t * 7) * (t > 17.7f && t < 18.6f ? 1.f : 0.f); p.armRr = -.3f;
    f.lidTop = .22f; f.browAngle = .05f; f.browRaise = .3f; f.mouthCurve = -.1f; f.gazeX = .35f * toM; f.gazeY = -.15f; f.mouthOpen = talk("L5 L8", t) * .7f; if (t > 25) { f.lidTop = .34f; f.browAngle = -.05f; f.browRaise = .1f; } blinkFace(f, t, 11);
    Scene tmp; bool page = t >= 26.7f && t < 28.1f; Scene& SD = page ? tmp : S; Built b = put(SD, "doc", L, p); V3 h = (b.handL * V3(0, 0, 0) + b.handR * V3(0, 0, 0)) * .5f; V3 fw(std::sin(p.yaw), 0, std::cos(p.yaw)); Xf x = TR(h + V3(0, .55f, 0) + fw * .05f, rotY(p.yaw) * rotX(-.35f));
    SD.parts.push_back(P(V3(.72f, .56f, .05f), .03f, x, hex(0x5a3018), WOOD)); Part s = sign(V3(), V3(.64f, .48f, .02f), 0, hex(0xf6f2e4), hex(0x9a1a1a), t < 24 ? "PATIENT: MATT|IMAGINARY|FRIEND: SAM" : "FORGET LIST|SAM: DONE|HIS MOM: NEXT"); s.xf = x * T(V3(0, 0, .06f)); s.spec = .03f; SD.parts.push_back(s);
  }
  { // Sam and his mother in the corner: thin, and thinner
    float aS = kf(t, {{SW, .4f}, {20.3f, .5f}, {24.5f, .55f}, {28.0f, .5f}, {29.3f, 0}}), aM = kf(t, {{SW, .4f}, {20.3f, .55f}, {24.5f, .62f}, {29.0f, .62f}, {29.9f, .5f}, {30.9f, 0}});
    Look L = momL; Pose m; Face& f = L.face; Look C = samL; Pose p; Face& g = C.face; V3 cam = GH + V3(.5f, 0, 2.9f);
    float hug = kf(t, {{21.7f, .55f}, {22.6f, 1}}), look = kf(t, {{29.3f, 0}, {29.7f, 1}});
    m.pos = GH; m.yaw = mixf(yawTo(GH, V3(1.2f, 0, -.8f)), yawTo(GH, V3(1.2f, 0, 1.5f)), prog(t, 21.9f, 22.0f)); if (t > 28.1f) m.yaw = yawTo(GH, cam); m.lean = .1f * hug * (1 - look) + br; m.armLp = m.armRp = -.85f * hug + .02f * std::sin(t * 11); m.armLr = m.armRr = -.5f * hug;
    m.headPitch = mixf(.42f, -.02f, look); if (t < 22) m.headPitch = .1f; m.headRoll = .08f * std::sin(t * .8f) * (1 - look); if (t > 23.6f && t < 25) m.headPitch = .3f;
    f.browAngle = 1.0f; f.browRaise = .3f; f.lidTop = mixf(.35f, .1f, look); f.mouthCurve = -.7f; f.mouthOpen = talk("L7", t) * .75f; f.gazeY = -.5f * (1 - look); f.eyeScale = 1 + .12f * look; f.tremble = .3f; f.skin = mix3(f.skin, hex(0xc8d0e0), .45f); if (look < .5f) blinkFace(f, t, 5);
    p.scale = .72f; V3 fw(std::sin(m.yaw), 0, std::cos(m.yaw)); p.pos = m.pos + fw * .92f; p.yaw = m.yaw; p.armLp = p.armRp = -.25f; p.headYaw = .12f * std::sin(t * 1.6f); p.headPitch = -.05f; g.browAngle = 1.0f; g.browRaise = .5f; g.eyeScale = 1.18f; g.mouthCurve = -.8f; g.mouthOpen = .12f; g.tremble = .8f; g.skin = mix3(g.skin, hex(0xc8d0e0), .45f); blinkFace(g, t, 2);
    auto ghost = [&](size_t n0, float a) { for (size_t i = n0; i < S.parts.size(); i++) { Part& q = S.parts[i]; q.alpha = a; q.noShadow = true; q.col = mix3(q.col, hex(0xb0c4e0), .25f); q.col2 = mix3(q.col2, hex(0xb0c4e0), .25f); q.emis = V3(.09f, .12f, .17f); } };
    size_t a = S.parts.size(); put(S, "momg", L, m); ghost(a, aM); a = S.parts.size(); put(S, "samg", C, p); ghost(a, aS);
    S.points.push_back({GH + V3(1.2f, 5.0f, 3.2f), V3(.7f, .85f, 1.1f) * .5f, .06f});
  }
  if (t >= 26.7f && t < 28.1f) S.spot.col = S.spot.col * .3f;
  if (t < SW + .1f) { float k = 1 - (t - SW) / .1f; S.exposure *= 1 + 1.6f * k; }
  return S;
}
