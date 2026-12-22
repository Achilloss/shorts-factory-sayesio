// EP 15 - 30 SECONDS. A killer laughs at a thirty second sentence. The machine makes him live his victim's life a thousand times in those thirty seconds. He has 46 victims left.
#include "meta.hpp"
#include "lines.hpp"
#include "../episode.hpp"

// ---------------------------------------------------------------- places: the court (origin), a night bus stop (x = 100), the thousand street lamps (x = 200)
const V3 CELL(4.7f, 0, -5.0f), BENCH(-2.6f, 0, -7.0f), DOCK(-.4f, 0, 1.6f), STOP(100, 0, 0), MANY(200, 0, 0);
const float C0 = 7.5f, C1 = 15.3f, MA = 8.9f, MAe = 9.9f, MB = 11.2f, MBe = 12.3f, MC = 25.0f, MCe = 26.8f, MD = 28.6f, MDe = 29.55f, SHUT = 37.85f;
Look youngL, judgeL, guardL, lilyL; struct Fam { Look L; V3 pos; float seed; }; std::vector<Fam> fam;
enum { SUIT = 100, LAMPS };
float secs(float t) { return t < SHUT ? clampf((t - C0) / (C1 - C0)) * 30.f : std::max(0.f, (t - SHUT - .6f) * 1.6f); }
float ageAt(float t) { return clampf((secs(std::min(t, 20.f)) - 6) / 15.f); }

bool mats(const Scene& S, const Part& pt, const GB& g, V3& out, V3& emis, float& spec, float& shin, V3& n) {
  V3 l = g.l;
  if (pt.kind == SUIT) {      // prison overall: zip, number on the chest and the back
    V3 c = pt.col; float s = l.z > 0 ? 1.f : -1.f; if (std::fabs(l.z) > .8f) {
      if (s > 0) c = mix3(c, c * .6f, 1 - sstep(.02f, .04f, std::fabs(l.x)));
      float w = s > 0 ? .5f : .75f, cx = s > 0 ? .45f : 0, u = (s * l.x - cx) / (2 * w) * (s > 0 ? 1.25f : 1.f) + .5f, v = (l.y - .42f) / (s > 0 ? .34f : .6f) + .5f;
      if (u > 0 && u < 1 && v > 0 && v < 1) { c = s > 0 ? hex(0xf4f4f4) : c; c = mix3(c, hex(0x141414), textMask("4471", u, v, 2.4f, .08f)); } }
    out = c; return true; }
  if (pt.kind == LAMPS) {   // wet road with a pool of light under every lamp of the grid
    V3 p = g.p - MANY; float c = std::round(p.x / 9), k = std::round(-p.z / 9); float dx = p.x - c * 9, dz = p.z + k * 9 - .1f, d = std::hypot(c * 9, k * 9), on = clampf((S.t - (MC + .15f + d * .006f)) / .07f);
    if (k < -5 || k > 33 || std::fabs(c) > 12 || std::fabs(c * 9) > 26 + k * 3.2f || (k < 0 && S.t < MC + .8f)) on = 0; emis = V3(1.2f, .78f, .33f) * on * std::pow(clampf(1 - std::hypot(dx, dz) / 4.2f), 1.5f); spec = .1f; out = pt.col * (.8f + .3f * hash2(std::floor(p.x * 30), std::floor(p.z * 30))); return true; }
  return false;
}
Xf torsoOf(const Pose& p) { M3 m = rotY(p.yaw) * rotX(p.pitch); m.c0 = m.c0 * p.scale; m.c1 = m.c1 * p.scale; m.c2 = m.c2 * p.scale; return TR(p.pos, m) * T(V3(0, 2 - p.kneel * 1.25f, 0)) * R(rotX(p.lean)) * T(V3(0, 1, 0)); }

void setup() {
  g_epMat = mats;
  // VICTOR: pale skin, slick black side part, thick brows, goatee, orange overall 4471
  youngL.face.skin = hex(0xeec2a2); youngL.face.brow = hex(0x0c0a0a); youngL.face.browThick = .075f; youngL.hairStyle = H_SIDE; youngL.hair = hex(0x14100f); youngL.beard = B_GOATEE; youngL.beardCol = hex(0x14100f);
  youngL.top = hex(0xff7a14); youngL.top2 = hex(0xffffff); youngL.legs = hex(0xff7a14); youngL.shoes = hex(0xf0f0f0);
  // JUDGE: deep brown skin, white hair in a bun, gold glasses, violet robe with a white collar
  judgeL.face.skin = hex(0x7e4c30); judgeL.face.female = true; judgeL.face.lipCol = hex(0x9a2a4a); judgeL.face.glasses = true; judgeL.face.glassCol = hex(0xe0b040); judgeL.face.brow = hex(0xd8d8d8); judgeL.hairStyle = H_BOBCUT; judgeL.hair = hex(0x9ca2b2);
  judgeL.top = hex(0x5a2a9a); judgeL.top2 = hex(0xf4f4f4); judgeL.pattern = 4; judgeL.legs = hex(0x3a1a6a);
  // GUARD: teal uniform, cap, full brown beard
  guardL.face.skin = hex(0xc88a5c); guardL.hairStyle = H_BUZZ; guardL.hair = hex(0x3a2010); guardL.beard = B_FULL; guardL.beardCol = hex(0x4a2812); guardL.hat = HAT_CAP; guardL.hatCol = hex(0x0f5a66); guardL.hatCol2 = hex(0x0a3a44); guardL.top = hex(0x147a88); guardL.pattern = 8; guardL.legs = hex(0x10343c);
  // LILY, the first victim: a woman of twenty-eight, long ginger hair, red raincoat, cream scarf
  lilyL.face.skin = hex(0xf6cdb0); lilyL.face.female = true; lilyL.face.freckles = true; lilyL.face.lipCol = hex(0xb84a56); lilyL.face.brow = hex(0x8a4a1a); lilyL.hairStyle = H_LONG; lilyL.hair = hex(0xd8702a); lilyL.hatCol2 = hex(0xfff0d0); lilyL.top = hex(0xd81e30); lilyL.top2 = hex(0xb01424); lilyL.pattern = 5; lilyL.legs = hex(0x28406a); lilyL.shoes = hex(0xf0c040);
  // the families
  auto F = [](uint32_t skin, bool fem, int hs, uint32_t hair, uint32_t top, uint32_t top2, int pat, uint32_t legs, V3 pos, int beard = B_NONE, float age = 0, bool gl = false) {
    Fam f; f.L.face.skin = hex(skin); f.L.face.female = fem; f.L.face.lipCol = hex(0xb83a4a); f.L.hairStyle = hs; f.L.hair = hex(hair); f.L.top = hex(top); f.L.top2 = hex(top2); f.L.pattern = pat; f.L.legs = hex(legs); f.L.beard = beard; f.L.beardCol = hex(hair); f.L.face.age = age; f.L.face.glasses = gl; if (age > 0) f.L.face.brow = hex(0xf0f0f0); f.pos = pos; f.seed = fam.size() * 3.1f + 1; fam.push_back(f); };
  F(0xf2c4a0, true, H_LONG, 0xc48e68, 0x2a8ae0, 0xf4f4f4, 1, 0x24406a, V3(-.4f, 0, 6.4f), B_NONE, .6f);         // 0: Lily's mother, about sixty, greying ginger hair, sky blue cardigan
  F(0x8a5636, false, H_BUZZ, 0x14100e, 0xf0c020, 0xffffff, 2, 0x3a3a44, V3(3.6f, 0, 6.6f), B_FULL);
  F(0xe0a47a, true, H_BUN, 0xf0f0f0, 0x9a3ac0, 0xf0d0ff, 1, 0x3a2a4a, V3(-4.4f, 0, 6.5f), B_NONE, .9f);
  F(0xd8986a, false, H_SPIKY, 0x8a4a1a, 0x20a060, 0xffffff, 3, 0x2a3a5a, V3(1.7f, 0, 8.8f));
  F(0x6a4028, true, H_AFRO, 0x1a100c, 0xe03a5a, 0xffc0d0, 7, 0x7a1a30, V3(-2.4f, 0, 8.8f));
  F(0xf6d0b4, false, H_OLD, 0xe8e8e8, 0x7a5a3a, 0xf0e8d0, 5, 0x3a2a20, V3(5.7f, 0, 8.9f), B_MOUSTACHE, .8f, true);

  auto B = [](const char* n) { return BUILT[n]; };
  // HOOK: the gavel comes down
  shot(0, 1.2f, [=](float t) { float p = prog(t, 0, 1.2f); float k = std::max(0.f, t - .24f), s = t > .24f ? .1f * std::exp(-k / .12f) * std::sin(k * 60) : 0; return lookCam(BENCH + lerpV(V3(-.9f, 6.4f, 7.4f), V3(-.7f, 6.4f, 6.4f), p) + V3(0, s, 0), BENCH + V3(-.45f, 6.6f, -.6f), 56); });
  // the man in the dock, the families behind him
  shot(1.2f, 2.6f, [=](float t) { float p = prog(t, 1.2f, 2.6f); return lookCam(lerpV(V3(-3.4f, 7.4f, -5.0f), V3(-2.9f, 6.9f, -4.6f), p), V3(-.2f, 3.0f, 3.2f), 60); });
  shot(2.6f, 3.95f, [=](float t) { Built v = B("victor"); float p = prog(t, 2.6f, 3.95f); return faceCam(v, mixf(4.2f, 3.5f, p), -.8f, -.1f, 50, .55f); });
  shot(3.95f, 5.2f, [=](float t) { float p = prog(t, 3.95f, 5.2f); return lookCam(lerpV(V3(.4f, 4.6f, -1.8f), V3(.2f, 4.3f, -1.0f), p), V3(-.3f, 3.6f, 6.6f), 58); });
  shot(5.2f, 6.4f, [=](float t) { float p = prog(t, 5.2f, 6.4f); return lookCam(lerpV(V3(-2.9f, 7.0f, 5.4f), V3(-2.3f, 6.6f, 4.8f), p), CELL + V3(-.9f, 4.2f, .8f), 58); });
  // the machine
  shot(6.4f, C0, [=](float t) { float p = prog(t, 6.4f, C0); return lookCam(CELL + lerpV(V3(1.0f, 5.4f, 5.2f), V3(.8f, 5.2f, 4.6f), p), CELL + V3(0, 5.0f, 0), 52); });
  auto front = [=](float t, float a, float b, float d0, float d1) { float p = prog(t, a, b); return lookCam(CELL + V3(mixf(-.35f, -.15f, p), 5.6f, mixf(d0, d1, p) + 1.9f), CELL + V3(0, 5.75f, .3f), 52); };
  shot(C0, MA, [=](float t) { return front(t, C0, MA, 7.4f, 6.8f); });
  shot(MA, MAe, [=](float t) { float p = prog(t, MA, MAe); return lookCam(STOP + lerpV(V3(-.1f, 4.75f, 5.4f), V3(-.1f, 4.7f, 5.0f), p), STOP + V3(.2f, 4.3f, -10), 60); });
  shot(MAe, MB, [=](float t) { return front(t, MAe, MB, 6.9f, 6.3f); });
  shot(MB, MBe, [=](float t) { float p = prog(t, MB, MBe); return lookCam(STOP + lerpV(V3(1.5f, 4.9f, -3.2f), V3(1.2f, 4.8f, -2.4f), p), STOP + V3(0, 4.2f, 4.2f), 56); });
  shot(MBe, 13.8f, [=](float t) { return front(t, MBe, 13.8f, 6.6f, 6.0f); });
  shot(13.8f, 14.7f, [=](float t) { float p = prog(t, 13.8f, 14.7f); return lookCam(lerpV(V3(-2.2f, 8.6f, 10.2f), V3(-1.8f, 8.4f, 9.6f), p), CELL + V3(-1.6f, 3.6f, 1.0f), 56); });
  // out
  shot(14.7f, 16.2f, [=](float t) { float p = prog(t, 14.7f, 16.2f); return lookCam(CELL + lerpV(V3(-1.4f, 4.6f, 8.6f), V3(-1.2f, 4.2f, 8.0f), p), CELL + V3(0, 5.0f, 0), 62); });
  shot(16.2f, 18.5f, [=](float t) { Built v = B("victor"); float p = prog(t, 16.2f, 18.5f); return lookCam(V3(v.headPos.x - 1.0f, mixf(2.0f, 1.7f, p), v.headPos.z + mixf(4.3f, 3.2f, p)), v.headPos + V3(0, .2f, 0), 54); });
  shot(18.5f, 19.8f, [=](float t) { Built m = B("fam0"); float p = prog(t, 18.5f, 19.8f); return lookCam(m.headPos + V3(.6f, .0f, -mixf(5.7f, 5.0f, p)), m.headPos - V3(0, 1.15f, 0), 52); });
  shot(19.8f, 21.15f, [=](float t) { Built v = B("victor"); float p = prog(t, 19.8f, 21.15f); return lookCam(v.headPos + V3(-1.1f, mixf(1.9f, 1.6f, p), mixf(3.6f, 3.1f, p)), v.headPos - V3(0, .3f, 0), 50); });
  shot(21.15f, 22.6f, [=](float t) { float p = prog(t, 21.15f, 22.6f); return lookCam(lerpV(V3(-1.2f, 2.6f, 2.4f), V3(-1.4f, 2.8f, 1.4f), p), BENCH + V3(.2f, 6.1f, 0), 50); });
  shot(22.6f, MC, [=](float t) { Built v = B("victor"); float p = prog(t, 22.6f, MC); return lookCam(v.headPos + V3(-1.7f, .6f, mixf(5.0f, 4.2f, p)), v.headPos + V3(0, -.5f, 0), 52); });
  // a thousand street lamps, the same man under every one
  shot(MC, MCe, [=](float t) { float p = std::pow(prog(t, MC, MCe), 1.4f); return lookCam(MANY + mix3(V3(1.0f, 4.6f, 11.0f), V3(0, 58, 62), p), MANY + mix3(V3(0, 4.4f, 0), V3(0, 0, -26), p), 60); });
  shot(MCe, MD, [=](float t) { Built v = B("victor"); float p = prog(t, MCe, MD); return lookCam(v.headPos + V3(1.0f, .15f, mixf(3.5f, 3.1f, p)), v.headPos - V3(0, .35f, 0), 48); });
  shot(MD, MDe, [=](float t) { float p = prog(t, MD, MDe); return lookCam(STOP + lerpV(V3(-.1f, 4.7f, 5.2f), V3(-.05f, 4.7f, 4.9f), p), STOP + V3(.2f, 4.0f, -10), 54); });
  shot(MDe, 31.0f, [=](float t) { Built v = B("victor"); float p = prog(t, MDe, 31.0f); return lookCam(v.headPos + V3(-.4f, .1f, mixf(3.1f, 2.6f, p)), v.headPos - V3(0, .25f, 0), 48); });
  // 46 to go
  shot(31.0f, 32.85f, [=](float t) { float p = prog(t, 31.0f, 32.85f); return lookCam(BENCH + lerpV(V3(3.0f, 7.0f, 6.4f), V3(2.6f, 6.9f, 5.8f), p), BENCH + V3(.55f, 6.2f, 0), 54); });
  shot(32.85f, 34.6f, [=](float t) { float p = prog(t, 32.85f, 34.6f); return lookCam(BENCH + lerpV(V3(1.0f, 9.7f, 4.7f), V3(1.0f, 9.3f, 4.3f), p), BENCH + V3(1.0f, 5.35f, .9f), 54); });
  shot(34.6f, 36.45f, [=](float t) { Built v = B("victor"); float p = prog(t, 34.6f, 36.45f); return lookCam(v.headPos + V3(-.9f, .8f, mixf(4.6f, 4.0f, p)), v.headPos - V3(0, .55f, 0), 54); });
  shot(36.45f, SHUT, [=](float t) { Built j = B("judge"); float p = prog(t, 36.45f, SHUT); return faceCam(j, mixf(3.9f, 3.3f, p), .5f, -.1f, 48, .45f); });
  shot(SHUT, END, [=](float t) { float p = prog(t, SHUT, 39.7f); return lookCam(CELL + lerpV(V3(-.8f, 5.4f, 9.2f), V3(-.5f, 5.5f, 8.0f), p), CELL + V3(0, 5.6f, .3f), 54); });
}

// ---------------------------------------------------------------- sets
void court(Scene& S, float t) {
  auto& o = S.parts;
  RoomOpt R; R.floorKind = TILE; R.floor = hex(0x2c3c58); R.wallKind = PLASTER; R.wallA = hex(0x35506e); R.ceil = hex(0x141c28); addRoom(o, V3(0, 0, 0), 10.5f, 11, 12, R);
  for (auto& p : o) if (p.kind == TILE) p.col2 = hex(0x22304a), p.pattern = 1;
  o.push_back(P(V3(1.7f, .03f, 9), .01f, T(V3(-.4f, .02f, 1)), hex(0xa01c34), CARPET));
  // tall pillars, brass strips
  for (int i = 0; i < 4; i++) { float x = -8.2f + i * 2.55f; if (x > 1.5f) continue; o.push_back(box(V3(x, 6, -10.7f), V3(.35f, 6, .3f), hex(0x20344c))); Part l = box(V3(x + 1.27f, 6, -10.95f), V3(.05f, 5.4f, .04f), hex(0xe0a040)); l.emis = V3(1.0f, .55f, .18f) * .55f; o.push_back(l); }
  // the bench
  o.push_back(box(BENCH + V3(0, 2.3f, 1.2f), V3(3.9f, 2.3f, .3f), hex(0x7a3a1c), WOOD)); o.push_back(box(BENCH + V3(0, 1.0f, -.6f), V3(3.9f, 1.0f, 1.6f), hex(0x4a2412), WOOD)); o.push_back(box(BENCH + V3(0, 4.7f, .7f), V3(4.1f, .14f, 1.1f), hex(0x5a2a14), WOOD));
  for (int i = -1; i <= 1; i++) o.push_back(box(BENCH + V3(i * 2.5f, 2.4f, 1.53f), V3(1.0f, 1.6f, .06f), hex(0x8e4824), WOOD));
  o.push_back(box(BENCH + V3(0, 6.2f, -2.0f), V3(1.5f, 2.6f, .2f), hex(0x8a1c30), VELVET, .15f));
  o.push_back(sign(BENCH + V3(0, 9.9f, -3.1f), V3(3.0f, .62f, .08f), 0, hex(0xc89a3c), hex(0x201408), "EQUAL JUSTICE"));
  // gavel block and the files: a tower of 46 on the right, the open one in front of her
  Part gb = P(V3(.42f, .09f, .42f), .04f, T(BENCH + V3(-.75f, 4.92f, 1.15f)), hex(0x3a1c0c), WOOD); gb.shape = 1; o.push_back(gb);
  int left = 23 - (t > 33.1f ? 1 : 0); for (int i = 0; i < left; i++) { float jx = (hash1(i * 3.3f) - .5f) * .16f, jr = (hash1(i * 7.1f) - .5f) * .22f; o.push_back(boxR(BENCH + V3(2.55f + jx, 4.92f + i * .125f, .7f), V3(.72f, .055f, .55f), jr, i % 3 == 0 ? hex(0xe8b84a) : i % 3 == 1 ? hex(0xd8d0b8) : hex(0xd07a4a))); }
  if (t > 30 && t < 36) {
    float cl = kf(t, {{31.4f, 0}, {32.0f, 1}}), nx = kf(t, {{32.95f, 0}, {33.5f, 1}});
    if (nx < 1) { Part f = sign(BENCH + V3(.75f - nx * 3.0f, 4.9f, .95f), V3(.95f, .035f, .62f), .04f, hex(0xe8d8a8), hex(0xb01818), "VICTIM 1|SERVED"); f.pattern = 1; o.push_back(f);
      if (cl < 1) { Part q = P(V3(.95f, .03f, .62f), .01f, TR(BENCH + V3(-.2f, 4.95f, .95f), rotZ(-cl * 3.0f)) * T(V3(-.95f, 0, 0)), hex(0xe8d8a8)); o.push_back(q); } }
    if (nx > 0) { V3 a = BENCH + V3(2.55f, 7.9f, .7f), b = BENCH + V3(.75f, 4.9f, .95f); V3 c = mix3(a, b, nx); c.y += .5f * std::sin(nx * PI); Part f = sign(c, V3(.95f, .035f, .62f), .04f, hex(0xe8d8a8), hex(0xb01818), "VICTIM 2|OF 47"); f.pattern = 1; o.push_back(f); }
  } else { Part f = sign(BENCH + V3(.75f, 4.9f, .95f), V3(.95f, .035f, .62f), .04f, hex(0xe8d8a8), hex(0xb01818), "VICTIM 1|OF 47"); f.pattern = 1; o.push_back(f); }
  // dock rail in front of the families
  o.push_back(box(V3(-.3f, 1.9f, 4.2f), V3(7.6f, .1f, .14f), hex(0x7a3a1c), WOOD)); for (int i = 0; i < 9; i++) o.push_back(box(V3(-7.7f + i * 1.85f, .95f, 4.2f), V3(.09f, .95f, .09f), hex(0xb08a40), METAL));
  for (int k = 0; k < 2; k++) o.push_back(box(V3(-.2f, 1.7f, 7.7f + k * 2.5f), V3(7.0f, .55f, .12f), hex(0x6a3218), WOOD));
  // ---------------- the cell
  float open = kf(t, {{C0 - .55f, 1}, {C0 - .1f, 0}, {C1 + .15f, 0}, {C1 + .85f, 1}, {SHUT, 1}, {SHUT + .5f, 0}}); bool run = (t > C0 && t < C1) || t > SHUT + .55f; float sc = secs(t);
  float fl = run ? .55f + .45f * std::sin(t * 31) * std::sin(t * 17) : .25f; float dark = clampf((sc - 3) / 4) * (run ? 1 : 0);
  V3 st = hex(0x6a7684); o.push_back(box(CELL + V3(0, .1f, 0), V3(2.3f, .1f, 1.9f), st, METAL)); o.push_back(box(CELL + V3(0, 6.55f, 0), V3(2.3f, .25f, 1.9f), st, PLAIN));
  o.push_back(box(CELL + V3(0, 3.25f, -1.85f), V3(2.3f, 3.25f, .1f), hex(0x2a3440))); for (int s = -1; s <= 1; s += 2) { o.push_back(box(CELL + V3(s * 2.25f, 3.25f, 0), V3(.12f, 3.25f, 1.9f), hex(0x3a4654))); Part l = box(CELL + V3(s * 1.95f, 3.6f, -1.7f), V3(.07f, 3.0f, .05f), hex(0x202020)); l.emis = mix3(V3(.4f, 1.0f, 1.3f), V3(1.5f, .12f, .08f), dark) * (.3f + fl); o.push_back(l); }
  for (int i = 0; i < 6; i++) { Part b = P(V3(.07f, 3.05f, .07f), .05f, T(CELL + V3((i < 3 ? -1.f : 1.f) * (.8f + (i % 3) * .5f), 3.2f + open * 6.2f, 1.35f)), hex(0xa0acb8), METAL); b.shape = 1; if (open < .97f) o.push_back(b); }
  for (int k = 0; k < 2; k++) if (open < .97f) o.push_back(box(CELL + V3(0, .4f + k * 5.65f + open * 6.2f, 1.35f), V3(2.1f, .12f, .1f), hex(0xa0acb8), METAL));
  // clock + counter over the door
  char a[16], b[24]; std::snprintf(a, 16, "00:%02d", std::min(30, (int)sc)); int life = t > SHUT ? (int)(sc * 3) + 1 : sc < 2 ? 1 : std::min(1000, (int)(std::pow((sc - 2) / 28.f, 1.5f) * 999) + 1); std::snprintf(b, 24, t < C0 ? "SENTENCE" : "LIVES LIVED %d", life);
  V3 fg = t > C1 && t < SHUT ? hex(0x50ff80) : hex(0xff4a28); o.push_back(box(CELL + V3(0, 7.42f, 1.78f), V3(1.95f, 1.08f, .14f), hex(0x101318)));  o.back().spec = .04f;
  o.push_back(box(CELL + V3(0, 10.25f, 1.7f), V3(1.95f, 1.75f, .1f), hex(0x2a3644))); o.push_back(box(CELL + V3(0, 9.0f, .0f), V3(2.2f, 3.0f, 1.2f), hex(0x202a36)));   // housing the bars slide up into
  o.push_back(sign(CELL + V3(0, 7.7f, 1.93f), V3(1.6f, .62f, .04f), 0, hex(0x080808), fg * 1.3f, t < C0 ? "00:30" : a, true, hex(0x160404))); o.back().spec = .02f;
  o.push_back(sign(CELL + V3(0, 6.68f, 1.93f), V3(1.6f, .24f, .04f), 0, hex(0x080808), hex(0xffc060) * 1.2f, b, true, hex(0x160a02))); o.back().spec = .02f;
  // the headset, on an arm from the ceiling
  float hd = kf(t, {{6.5f, 1.25f}, {7.25f, 0}, {C1 + .1f, 0}, {C1 + .5f, 1.25f}, {SHUT, 1.0f}, {SHUT + .5f, 0}}); V3 hp = CELL + V3(0, 5.42f + hd * .6f, .1f);
  Part h = P(V3(.86f, .26f, .86f), .1f, T(hp), hex(0x3a4654), METAL); h.shape = 1; o.push_back(h); Part h2 = P(V3(.89f, .06f, .89f), .02f, T(hp - V3(0, .1f, 0)), hex(0x102028)); h2.shape = 1; h2.emis = mix3(V3(.3f, 1.2f, 1.5f), V3(1.8f, .12f, .08f), dark) * (run ? .6f + fl : .7f); o.push_back(h2);
  o.push_back(box(hp + V3(0, .75f, 0), V3(.14f, .6f, .14f), hex(0x505c68), METAL)); for (int s = -1; s <= 1; s += 2) o.push_back(P(V3(.05f, .5f, .05f), .04f, TR(hp + V3(s * .5f, .55f, 0), rotZ(s * -.4f)), hex(0xd02a20)));
  // ---------------- light
  float hush = (t > 8 && t < 15.2f) || t > SHUT ? .6f : 1.f;
  S.hasSpot = true; S.spot.pos = V3(1.5f, 11.4f, 7.5f); V3 aim = V3(-.5f, 2.6f, -2.0f); if (t >= 16.2f && t < 36.4f) aim = V3(1.5f, 1.5f, -2.2f); if ((t > 3.95f && t < 5.2f) || (t > 18.5f && t < 19.8f) || (t > 1.2f && t < 2.6f)) { aim = V3(-.4f, 3.0f, 5.5f); S.spot.pos = V3(1.5f, 11.4f, -3.0f); }
  S.spot.dir = norm(aim - S.spot.pos); S.spot.col = V3(1.35f, 1.2f, 1.0f) * 1.25f * hush; S.spot.cosIn = std::cos(.62f); S.spot.cosOut = std::cos(.9f);
  S.points.push_back({BENCH + V3(.5f, 9.4f, 4.5f), V3(1.3f, .9f, .6f) * .42f, .02f}); S.points.push_back({V3(-7, 8, 2), V3(.5f, .7f, 1.2f) * .6f, .02f}); S.points.push_back({V3(5, 9, 5), V3(.6f, .75f, 1.1f) * .5f * hush, .02f}); S.points.push_back({V3(-1, 8, 1.0f), V3(1.0f, .8f, .65f) * .5f, .02f});
  S.points.push_back({CELL + V3(0, 6.2f, 1.3f), mix3(V3(.7f, 1.0f, 1.2f), V3(1.7f, .3f, .2f), dark) * (run ? .35f + .5f * fl : .45f), .12f}); S.points.push_back({CELL + V3(-.6f, 5.6f, 4.0f), V3(1.0f, .85f, .75f) * .42f, .06f});
  S.hemiSky = V3(.085f, .1f, .14f); S.hemiGround = V3(.035f, .03f, .035f); S.fogCol = V3(.014f, .02f, .03f); S.fogDen = .005f; S.beamDen = .012f; S.exposure = .84f;
}
Built victor(Scene& S, const char* n, const Look& L, const Pose& p, bool suit = true) { size_t n0 = S.parts.size(); Built b = put(S, n, L, p); if (suit) S.parts[n0 + 2].kind = SUIT; return b; }
Look victorAt(float a, float t) {   // a: 0 young .. 1 a lifetime older
  Look K = youngL; V3 w = mix3(youngL.hair, hex(0xf4f4f4), sstep(.15f, .85f, a)); K.hair = w; K.beardCol = w; K.face.brow = w; K.face.age = clampf((a - .2f) * 1.25f); K.face.skin = mix3(youngL.face.skin, hex(0xdcc4b2), a); if (a > .45f) K.beard = B_FULL; if (a > .8f) K.hairStyle = H_OLD; if (a > .3f) K.face.browThick = .06f; (void)t; return K;
}
void tears(std::vector<Part>& o, const Built& b, float t) {
  for (int s = -1; s <= 1; s += 2) { float k = std::fmod(t * .6f + (s > 0 ? .4f : 0), 1.f); float an = s * .42f; Part p = P(V3(.034f, .065f, .03f), .028f, b.head * TR(V3(std::sin(an) * .655f, -.02f - k * .4f, std::cos(an) * .655f), rotY(an)), hex(0xa8d8ff)); p.emis = V3(.15f, .25f, .35f); o.push_back(p);
    Part q = P(V3(.018f, .02f + k * .19f, .012f), .01f, b.head * TR(V3(std::sin(an) * .65f, .02f - k * .19f, std::cos(an) * .65f), rotY(an)), hex(0xc8e8ff)); q.emis = V3(.08f, .14f, .2f); o.push_back(q); }
}
void scarfOn(std::vector<Part>& o, const Pose& p, float shadow) { Xf tx = torsoOf(p); Part a = P(V3(.72f, .15f, .68f), .12f, tx * T(V3(0, .98f, .02f)), hex(0xfff0d0)); a.shape = 1; a.noShadow = shadow < .5f; o.push_back(a); o.push_back(P(V3(.19f, .4f, .07f), .05f, tx * TR(V3(-.4f, .58f, .54f), rotZ(-.1f)), hex(0xfff0d0))); }
// the last night of Lily's life: a bus stop, rain, one street lamp, a man under it. Nothing more is ever shown.
void rain(std::vector<Part>& o, V3 c, float t, int n, float spread, float z0, float z1) {
  for (int i = 0; i < n; i++) { float x = (hash1(i * 3.7f) - .5f) * spread, z = mixf(z0, z1, hash1(i * 7.9f)), y = 13 - std::fmod(hash1(i * 5.3f) * 13 + t * (24 + 6 * hash1(i * 2.1f)), 13.f); if (z > 1.6f && z < 7 && y < 8.4f) continue;   // dry under the shelter
    Part p = P(V3(.014f, .42f, .014f), .01f, TR(c + V3(x, y, z), rotZ(.06f)), hex(0x8aa8d0), PLAIN, 1); p.emis = V3(.16f, .21f, .3f); p.alpha = .6f; p.noShadow = true; o.push_back(p); }
}
Look shadeLook() { Look K = youngL; K.top = hex(0x1c1e28); K.top2 = hex(0x30323e); K.pattern = 5; K.legs = hex(0x14141a); K.shoes = hex(0x080808); K.gloves = true; K.face.browAngle = -.6f; K.face.lidTop = .35f; K.face.mouthCurve = -.4f; return K; }
void phone(std::vector<Part>& o, Xf at) { o.push_back(P(V3(.27f, .46f, .045f), .04f, at, hex(0x101218))); Part s = sign(V3(), V3(.235f, .41f, .02f), 0, hex(0x0a0a0a), hex(0xffffff) * 1.2f, "MOM", true, hex(0x1a5a3a)); s.xf = at * T(V3(0, 0, .045f)); o.push_back(s); }
void busStop(Scene& S, float t, int which) {
  auto& o = S.parts; const V3 LAMP = STOP + V3(.6f, 0, -10.5f); float fl = which == 4 && t > 29.2f ? (std::sin(t * 70) > .2f ? 1.f : .35f) : 1.f;
  o.push_back(P(V3(40, .2f, 40), .02f, T(STOP + V3(0, -.42f, 0)), hex(0x2c3444), ASPHALT, 2)); o.push_back(box(STOP + V3(0, -.12f, 5.5f), V3(40, .12f, 6.0f), hex(0x5a6274), CONCRETE)); o.push_back(box(STOP + V3(0, -.12f, -13.0f), V3(40, .12f, 4.4f), hex(0x5a6274), CONCRETE));
  for (int i = -4; i <= 4; i++) o.push_back(box(STOP + V3(i * 5.0f, -.2f, -4.6f), V3(1.3f, .01f, .12f), hex(0xd8d0a0)));
  // far side: a dark row of houses, two windows still lit
  for (int i = -5; i <= 5; i++) { float h = 5.5f + 4 * hash1(i * 3.f + 20); o.push_back(box(STOP + V3(i * 5.6f, h, -20), V3(2.75f, h, 1.5f), mix3(hex(0x2a3450), hex(0x3a2f4a), hash1(i * 9.f + 5)), BRICK)); o.back().col2 = hex(0x1a2030); for (int k = 0; k < 2; k++) { Part w = box(STOP + V3(i * 5.6f - 1.1f + k * 2.2f, h * 1.35f, -18.45f), V3(.55f, .8f, .05f), hex(0x141a28)); if (hash1(i * 5.f + k * 11.f) > .78f) w.emis = V3(1.0f, .6f, .22f) * .7f; o.push_back(w); } }
  // the lamp and its pool of light
  Part post = P(V3(.13f, 4.8f, .13f), .04f, T(LAMP + V3(1.7f, 4.8f, 0)), hex(0x3a4456), METAL); post.shape = 1; o.push_back(post); o.push_back(box(LAMP + V3(.8f, 9.5f, 0), V3(1.0f, .09f, .09f), hex(0x3a4456), METAL)); Part bulb = box(LAMP + V3(0, 9.4f, 0), V3(.62f, .13f, .34f), hex(0xffffff), PLAIN, .1f); bulb.emis = V3(2.0f, 1.35f, .6f) * fl; bulb.noShadow = true; o.push_back(bulb);
  // the stop: sign on a pole, glass shelter, lit timetable
  o.push_back(box(STOP + V3(-2.75f, 3.6f, -3.2f), V3(.09f, 3.6f, .09f), hex(0x8a94a4), METAL)); o.push_back(sign(STOP + V3(-1.75f, 6.3f, -3.1f), V3(1.05f, .75f, .09f), .16f, hex(0x101010), hex(0xffffff) * 1.2f, "NIGHT|BUS", true, hex(0x0a4ac0)));
  for (int s = -1; s <= 1; s += 2) for (int k = 0; k < 2; k++) o.push_back(box(STOP + V3(s * 3.9f, 4.1f, 2.2f + k * 4.2f), V3(.09f, 4.1f, .09f), hex(0x9aa6b6), METAL));
  o.push_back(box(STOP + V3(0, 8.3f, 4.3f), V3(4.2f, .12f, 2.5f), hex(0x3a4456), METAL)); o.push_back(box(STOP + V3(0, 1.45f, 5.9f), V3(2.9f, .1f, .5f), hex(0x9a5a2a), WOOD)); for (int s = -1; s <= 1; s += 2) o.push_back(box(STOP + V3(s * 2.4f, .7f, 5.9f), V3(.1f, .7f, .4f), hex(0x6a7484), METAL));
  if (which == 2) { Part g = box(STOP + V3(0, 4.6f, 6.45f), V3(3.8f, 2.9f, .04f), hex(0x3a5a78)); g.alpha = .55f; g.noShadow = true; o.push_back(g); o.push_back(sign(STOP + V3(-2.4f, 4.9f, 6.3f), V3(1.15f, 1.5f, .07f), PI, hex(0x101010), hex(0xffffff), "LAST|BUS|23:40", true, hex(0x0a4ac0)));
    Part st = box(STOP + V3(0, 8.1f, 3.0f), V3(2.6f, .06f, .12f), hex(0xffffff)); st.emis = V3(.8f, 1.0f, 1.2f); st.noShadow = true; o.push_back(st); }
  // Victor as he was, seen from across the road: he waits, then he starts to walk
  { Look K = shadeLook(); Pose p; float z = which == 1 ? -10.2f + .5f * prog(t, MA, MAe) : which == 2 ? -7.5f : mixf(-6.6f, -4.4f, prog(t, MD, MDe)); p.pos = STOP + V3(.45f, z > -8.6f ? -.22f : 0, z); if (which == 4) { p.legLp = .35f * std::sin(t * 7); p.legRp = -p.legLp; p.armLp = -.15f * std::sin(t * 7); p.armRp = -p.armLp; } p.headPitch = .06f; blinkFace(K.face, t, 2); put(S, "shade", K, p); }
  // whoever waits at the stop: her coat, his face
  if (which == 2) { Look K = lilyL; K.face = youngL.face; K.face.eyeScale = 1.26f; K.face.browAngle = 1; K.face.browRaise = .8f; K.face.mouthOpen = .4f; K.face.mouthCurve = -.6f; K.face.tremble = 1; K.hairStyle = H_SIDE; K.hair = youngL.hair; K.beard = B_GOATEE; K.beardCol = youngL.beardCol;
    Pose p; p.pos = STOP + V3(0, 0, 4.2f); p.yaw = PI; p.armLp = -.12f; p.armRp = -1.3f + .03f * std::sin(t * 25); p.armRr = -.3f; p.lean = .02f * std::sin(t * 8); p.headYaw = -.1f; Built b = put(S, "inlily", K, p); scarfOn(o, p, 1); tears(o, b, t); phone(o, b.handR * TR(V3(0, -.05f, .05f), rotX(PI / 2 + .25f)) * T(V3(0, .4f, 0)) * R(rotY(PI))); }
  else { V3 h = STOP + V3(.34f, 3.86f + .02f * std::sin(t * 21), 2.7f); phone(o, TR(h, rotX(-.35f) * rotZ(-.06f))); Part hd = P(V3(.34f, .2f, .28f), .08f, TR(h + V3(.08f, -.42f, .04f), rotX(-.35f)), lilyL.face.skin); hd.emis = lilyL.face.skin * .12f; o.push_back(hd); Part sl = P(V3(.42f, .5f, .38f), .08f, TR(h + V3(.14f, -1.02f, .2f), rotX(-.35f)), lilyL.top); sl.emis = lilyL.top * .12f; o.push_back(sl); }   // her own hand, calling home
  if (which == 2) rain(o, STOP, t, 60, 10, .2f, 1.6f); else rain(o, STOP, t, 230, 20, -14, 1.6f);
  S.hasSpot = true; S.spot.pos = LAMP + V3(-.1f, 9.2f, -.3f); S.spot.dir = which == 2 ? norm(STOP + V3(0, 3.0f, 4.2f) - S.spot.pos) : norm(V3(0, -1, .42f)); S.spot.col = V3(1.9f, 1.25f, .6f) * (which == 2 ? .5f : 1.7f) * fl; S.spot.cosIn = std::cos(.6f); S.spot.cosOut = std::cos(.85f); S.beamDen = which == 2 ? .01f : .05f;
  S.points.push_back({STOP + V3(-1.5f, 7.6f, 2.0f), V3(.55f, .75f, 1.1f) * (which == 2 ? .5f : .7f), .03f}); S.points.push_back({STOP + V3(-3.0f, 6.4f, 1.4f), V3(.15f, .4f, 1.2f) * .8f, .06f});
  if (which != 2) S.points.push_back({STOP + V3(-.3f, 4.6f, 4.4f), V3(1.0f, .75f, .55f) * .45f, .5f});   // warm light on her own hand
  if (which == 2) S.points.push_back({STOP + V3(.7f, 4.4f, 1.5f), V3(1.0f, .85f, .75f) * .3f, .08f}); else S.points.push_back({STOP + V3(-1.2f, 6.5f, which == 4 ? 1.5f : -5.0f), V3(.9f, .75f, .65f) * .75f, .025f});
  S.points.push_back({STOP + V3(0, 14, -4), V3(.3f, .42f, .8f) * .7f, .004f});
  S.hemiSky = V3(.06f, .085f, .15f); S.hemiGround = V3(.025f, .03f, .045f); S.fogCol = V3(.018f, .028f, .055f); S.fogDen = .01f; S.exposure = .88f; S.vignette = .7f;
}
void thousand(Scene& S, float t) {
  auto& o = S.parts; auto add = [&](Part p) { p.noShadow = true; o.push_back(p); }; o.push_back(P(V3(400, .2f, 400), .02f, T(MANY + V3(0, -.2f, -100)), hex(0x222a3a), LAMPS, 2));
  for (int r = -5; r < 34; r++) for (int c = -12; c <= 12; c++) { float x = c * 9.0f, z = -r * 9.0f; float d = std::hypot(x, z); float on = prog(t, MC + .15f + d * .006f, MC + .22f + d * .006f); if (r < 0 && t < MC + .8f) continue; if (std::fabs(x) > 26 + r * 3.2f) continue; V3 q = MANY + V3(x, 0, z);
    add(P(V3(.12f, 4.8f, .12f), .03f, T(q + V3(1.8f, 4.8f, -.6f)), hex(0x3a4456), PLAIN, 1)); add(P(V3(.95f, .08f, .08f), .03f, T(q + V3(.95f, 9.5f, -.6f)), hex(0x3a4456), PLAIN, 1));
    Part b = P(V3(.62f, .13f, .34f), .05f, T(q + V3(0, 9.4f, -.6f)), hex(0x554a3a), PLAIN, 1); b.emis = V3(2.0f, 1.35f, .6f) * on; add(b);
    if (r == 0 && c == 0) { Look K = shadeLook(); Pose p; p.pos = q; p.headPitch = .06f; put(S, "shade", K, p); continue; }
    V3 dk = hex(0x1c1e28); add(P(V3(.96f, 1, .42f), .05f, T(q + V3(0, 1, 0)), dk, PLAIN, 1)); add(P(V3(1.0f, 1, .45f), .05f, T(q + V3(0, 3, 0)), dk, PLAIN, 1)); for (int s = -1; s <= 1; s += 2) add(P(V3(.44f, 1, .42f), .05f, T(q + V3(s * 1.48f, 2.95f, 0)), dk, PLAIN, 1)); add(P(V3(.6f, .5f, .6f), .2f, T(q + V3(0, 4.6f, 0)), youngL.face.skin, PLAIN, 2)); add(P(V3(.68f, .16f, .68f), .1f, T(q + V3(0, 5.2f, 0)), youngL.hair, PLAIN, 2)); }
  rain(o, MANY + V3(0, 0, 4), t, 120, 16, -12, 3);
  S.hasSpot = true; S.spot.shadow = false; S.spot.pos = MANY + V3(0, 260, 60); S.spot.dir = norm(V3(0, -1, -.5f)); S.spot.col = V3(1.0f, .7f, .42f) * .55f; S.spot.cosIn = std::cos(1.0f); S.spot.cosOut = std::cos(1.2f); S.beamDen = 0;
  S.hemiSky = V3(.05f, .07f, .12f); S.points.push_back({MANY + V3(-1.0f, 7, 5), V3(1.0f, .75f, .5f) * .9f, .05f}); S.fogCol = V3(.018f, .028f, .055f); S.fogDen = .005f; S.exposure = .88f;
}

Scene build(float t) {
  Scene S; g_time = t; auto& o = S.parts;
  if (t >= MA && t < MAe) { busStop(S, t, 1); return S; } if (t >= MB && t < MBe) { busStop(S, t, 2); return S; } if (t >= MC && t < MCe) { thousand(S, t); return S; } if (t >= MD && t < MDe) { busStop(S, t, 4); return S; }
  court(S, t);
  // ---------------- the judge
  {
    Look K = judgeL; Pose p; p.pos = BENCH + V3(0, 2.0f, -.35f); p.lean = .04f; float g = kf(t, {{0, 1}, {.12f, 1}, {.24f, 0}, {.5f, .25f}, {.8f, .1f}, {2.0f, .1f}});
    p.armRp = -1.1f; p.armRr = -.1f; p.armLp = -1.0f; p.armLr = -.15f; p.headPitch = .12f; p.headYaw = .1f * std::sin(t * .8f); K.face.browAngle = -.45f; K.face.lidTop = .28f; K.face.mouthCurve = -.4f;
    if (t < 5) { p.armLp = -1.02f - 1.0f * g; p.armLr = -.05f; }
    if (t > 20) { p.headYaw = .45f; p.headPitch = .28f; K.face.gazeY = -.4f; }
    if (t > 31 && t < 34.6f) { float c1 = kf(t, {{31.2f, 0}, {31.9f, 1}, {32.3f, 0}}), n1 = kf(t, {{32.6f, 0}, {33.0f, 1}, {33.6f, 0}}); p.armLp = -1.1f - .35f * c1; p.armLr = -.1f - .4f * c1; p.armRp = -1.1f - .55f * n1; p.armRr = -.1f + .45f * n1; if (t > 33.35f) p.armRp = mixf(-1.4f, -.1f, prog(t, 33.35f, 33.6f)); p.headYaw = .25f; p.headPitch = .32f - .1f * c1; }
    if (t > 36.4f) { p.headYaw = .3f; p.headPitch = .1f; K.face.browAngle = -.3f; K.face.gazeY = -.2f; }
    K.face.mouthOpen = talk("L1 L5 L7 L9", t) * .75f; blinkFace(K.face, t, 5); size_t n0 = o.size(); Built b = put(S, "judge", K, p); o[n0 + 2].textCol = hex(0xe0b040);
    if (t < 5.3f) { Xf h = b.handL * TR(V3(0, .1f, .1f), rotX(PI / 2)); o.push_back(P(V3(.09f, .75f, .09f), .05f, h * T(V3(0, .75f, 0)), hex(0x8a4a20), WOOD)); Part m = P(V3(.3f, .5f, .3f), .08f, h * TR(V3(0, 1.45f, 0), rotX(PI / 2)), hex(0x9a5424), WOOD); m.shape = 1; o.push_back(m); Part q = P(V3(.315f, .07f, .315f), .02f, h * TR(V3(0, 1.45f, 0), rotX(PI / 2)), hex(0xe0b040), METAL); q.shape = 1; o.push_back(q); }
  }
  // ---------------- Victor
  {
    float a = ageAt(t); Look K = victorAt(a, t); Pose p; float trem = .02f * std::sin(t * 37) * clampf(a * 1.5f); V3 in = CELL + V3(0, .2f, .1f); bool talkOld = t > 16;
    if (t < 5.2f) {
      p.pos = DOCK; p.yaw = PI; p.armLp = p.armRp = -.75f; p.armLr = p.armRr = -.5f; p.lean = -.04f; p.headPitch = -.12f; p.headRoll = .05f; K.face.browAngle = -.35f; K.face.browRaise = .5f; K.face.lidTop = .38f; K.face.mouthCurve = 0;
      float laugh = kf(t, {{3.55f, 0}, {3.7f, 1}, {5.2f, 1}}); if (laugh > 0) { p.headPitch = -.28f * laugh + .06f * std::sin(t * 22) * laugh; p.pos.y += .05f * std::fabs(std::sin(t * 11)) * laugh; K.face.mouthOpen = (.55f + .35f * std::sin(t * 22)) * laugh; K.face.lidTop = .55f; }
      if (t > 3.95f) { p.yaw = PI * .1f; p.pos = DOCK + V3(3.4f, 0, -1.5f); }
    } else if (t < 6.4f) { float k = prog(t, 5.2f, 6.5f); p.pos = mix3(V3(1.2f, 0, .6f), CELL + V3(-.2f, .15f, 1.6f), k); p.yaw = yawTo(V3(1.2f, 0, .6f), CELL); p.legLp = .5f * std::sin(t * 10); p.legRp = -p.legLp; p.armLp = p.armRp = .5f; p.armLr = p.armRr = -.35f; p.headYaw = -.5f; p.headPitch = -.15f; K.face.lidTop = .4f; K.face.browRaise = .4f; K.face.mouthOpen = .3f + .3f * std::sin(t * 20); }
    else if (t < C1 + .75f) {
      p.pos = in; float sc = secs(t), s3 = sstep(2.0f, 3.6f, sc), s10 = sstep(7.5f, 10, sc), s20 = sstep(16, 19, sc); p.armLr = p.armRr = .12f; p.armLp = p.armRp = -.1f; p.headPitch = -.05f;
      K.face.lidTop = mixf(.4f, 0, s3); K.face.browAngle = mixf(-.35f, 1.f, s3); K.face.browRaise = mixf(.5f, .9f, s3); K.face.mouthCurve = -.7f * s3; K.face.mouthOpen = mixf(t > C0 ? .45f + .35f * std::sin(t * 22) : .25f, .1f, s3); K.face.eyeScale = 1 + .26f * s3 * (1 - s10 * .9f); K.face.tremble = s3;
      if (s10 > 0) { K.face.lidTop = .5f * s10 * (1 - s20 * .5f); K.face.mouthOpen = mixf(.1f, .55f + .2f * std::sin(t * 13), s10); p.headPitch = .12f * s10 + .06f * std::sin(t * 9) * s10; p.armLp = p.armRp = mixf(-.1f, -.9f, s10); p.armLr = p.armRr = -.35f * s10; }
      if (s20 > 0) { K.face.mouthOpen = mixf(K.face.mouthOpen, .95f, s20); K.face.eyeScale = 1 + .22f * s20; K.face.lidTop = .1f; p.headPitch = mixf(p.headPitch, -.18f, s20); p.headRoll = .08f * std::sin(t * 14) * s20; }
      if (t > C1) { K.face.mouthOpen = .2f; K.face.lidTop = .6f; p.headPitch = .5f * prog(t, C1, C1 + .5f); p.lean = .3f * prog(t, C1, C1 + .6f); p.kneel = prog(t, C1 + .35f, C1 + .75f); p.armLp = p.armRp = -.3f; K.face.eyeScale = 1; }
      p.lean += trem;
    } else if (t < 18.6f) {      // crawls out on his hands
      float k = (t - 15.9f) * .95f; p.pos = CELL + V3(-.35f * k, .42f, -2.2f + k * 1.25f); p.yaw = -.2f; p.pitch = 1.28f; float c = std::sin(t * 4.2f); p.armLp = -1.95f + .45f * c; p.armRp = -1.95f - .45f * c; p.armLr = p.armRr = .12f; p.legLp = .35f * c; p.legRp = -.35f * c; p.headPitch = -1.08f + .05f * std::sin(t * 9); p.headYaw = .12f * std::sin(t * 1.5f); K.face.lidTop = .3f; K.face.browAngle = 1; K.face.mouthCurve = -.7f; K.face.tremble = 1;
    } else {                     // on his knees before the bench
      p.pos = V3(1.7f, 0, -1.2f); p.yaw = t < 19.8f ? .2f : -.25f; p.kneel = 1; p.lean = .16f + trem + .015f * std::sin(t * 1.8f); p.armLp = -.55f + trem * 3; p.armRp = -.5f - trem * 3; p.armLr = p.armRr = -.15f; p.headPitch = -.1f + trem; p.headYaw = -.15f + .06f * std::sin(t * 1.1f); K.face.browAngle = 1; K.face.browRaise = .2f; K.face.lidTop = .3f; K.face.mouthCurve = -.6f; K.face.tremble = 1; K.face.gazeX = -.2f;
      if (t < 21.2f) { p.headPitch = -.28f; K.face.gazeY = .4f; }
      if (t > 22.6f) { float h = kf(t, {{23.0f, 0}, {24.2f, 1}, {28.0f, 1}}); p.armLp = p.armRp = mixf(-.55f, -1.15f, h) + trem * 3; p.armLr = p.armRr = -.4f * h; p.headPitch = .22f * h; K.face.gazeY = -.5f * h; }
      if (t > MCe && t < 31.0f) { p.headPitch = .04f; K.face.gazeY = 0; K.face.eyeScale = t > MDe ? 1.2f : 1.0f; K.face.lidTop = t > MDe ? .08f : .35f; p.armLp = p.armRp = -.4f; }
      if (t > 34.6f) { float b2 = kf(t, {{34.7f, 0}, {35.2f, 1}}); p.armLp = p.armRp = -1.6f * b2 + trem * 4; p.armLr = p.armRr = -.45f * b2; p.headPitch = -.22f; K.face.eyeScale = 1.18f; if (t > 35.95f) { float d = prog(t, 35.95f, 36.45f); p.pos = p.pos + V3(.9f, 0, -1.4f) * d; p.armLp = p.armRp = -1.9f; } }
      if (t > SHUT - .05f) { p = Pose(); p.pos = in; p.armLp = p.armRp = -1.45f + trem * 3; p.armLr = p.armRr = .05f; p.pos.z += .25f; p.headPitch = -.08f; K.face.eyeScale = 1.26f; K.face.lidTop = 0; K.face.browRaise = .7f; K.face.mouthOpen = t > SHUT + .55f ? .85f : .4f; }
    }
    K.face.mouthOpen = std::max(talkOld && t < SHUT ? 0.f : (speaking("L2", t) ? 0.f : K.face.mouthOpen), talk("L2 L3 L4 L6 L8", t) * .8f); if (t > 8 && t < 15) {} else blinkFace(K.face, t, 3);
    if (!(t > 36.45f && t < SHUT)) { Built b = victor(S, "victor", K, p); if (a > .15f && t > 9.5f && t < SHUT + 3) tears(o, b, t); }
  }
  // ---------------- the guard
  {
    Look K = guardL; Pose p; K.face.browAngle = -.3f; K.face.mouthCurve = -.4f; blinkFace(K.face, t, 8); p.pos = DOCK + V3(-3.4f, 0, -.4f); p.yaw = PI; bool on = t < 5.2f;
    if (t >= 5.2f && t < 6.4f) { float k = prog(t, 5.2f, 6.5f); p.pos = mix3(V3(3.4f, 0, 1.9f), CELL + V3(1.6f, 0, 3.8f), k); p.yaw = yawTo(V3(1.2f, 0, .6f), CELL); p.legLp = -.5f * std::sin(t * 10); p.legRp = -p.legLp; p.armRp = p.armLp = -1.35f; p.armRr = -.1f; on = true; }
    if (t > 35.6f && t < 36.45f) { p.pos = V3(3.7f, 0, -2.3f); p.yaw = yawTo(p.pos, V3(1.7f, 0, -1.2f)); p.armLp = p.armRp = -1.35f; p.armLr = p.armRr = -.2f; p.headPitch = .35f; on = true; }
    if (t > 13.7f && t < 16.2f) { p.pos = CELL + V3(-4.0f, 0, 1.0f); p.yaw = PI / 2 - .5f; on = true; } if (t > 3.95f && t < 5.2f) on = false;
    if (on) put(S, "guard", K, p);
  }
  // ---------------- the families
  for (size_t i = 0; i < fam.size(); i++) {
    if (t > 6.4f && !(t > 13.7f && t < 14.75f) && !(t > 18.4f && t < 19.9f)) { if (i) break; }
    Look K = fam[i].L; Pose p; p.pos = fam[i].pos; p.yaw = PI; float s = fam[i].seed; float rage = kf(t, {{1.0f, .4f}, {2.4f, .8f}, {3.9f, 1}, {7.0f, 1}, {9, 0}}); if (i == 0) rage = 0;
    p.armRp = -.1f - rage * (2.0f + .55f * std::sin(t * 8 + s)); p.armRr = .15f * rage; p.armLp = -.1f - rage * (i % 2 ? 1.2f + .4f * std::sin(t * 7 + s * 2) : .2f); p.lean = .1f * rage; p.headPitch = .04f * std::sin(t * 5 + s) * rage; p.headYaw = .1f * std::sin(t * 1.3f + s);
    K.face.browAngle = mixf(.7f, -.85f, rage); K.face.mouthCurve = -.6f; K.face.mouthOpen = rage * (.35f + .4f * std::max(0.f, std::sin(t * 12 + s * 3))); if (rage < .2f) { p.headYaw -= .35f; K.face.eyeScale = i ? 1.15f : 1.f; }
    if (i == 0) { p.armLp = p.armRp = -1.15f + .02f * std::sin(t * 3); p.armLr = p.armRr = -.42f; p.headPitch = .16f; K.face.browAngle = 1; K.face.lidTop = .3f; K.face.gazeY = -.3f; float h = kf(t, {{18.5f, 0}, {18.9f, 1}}); if (h > 0) { p.headPitch = mixf(.16f, -.02f, h); K.face.lidTop = mixf(.3f, .05f, h); K.face.gazeY = 0; K.face.eyeScale = 1 + .1f * 0; K.face.browRaise = .8f * h; K.face.mouthOpen = .3f * h; K.face.tremble = h; p.lean = .03f * std::sin(t * 8) * h; } }
    blinkFace(K.face, t, s * 2 + 1); std::string nm = "fam" + std::to_string(i); Built b = put(S, nm.c_str(), K, p);
    if (i == 0) {     // Lily's picture in her mother's hands
      tears(o, b, t); Xf f = torsoOf(p) * TR(V3(0, .0f, 1.75f), rotX(-.12f)); o.push_back(P(V3(.78f, .9f, .07f), .04f, f, hex(0xe0a83a), METAL)); o.push_back(P(V3(.66f, .78f, .05f), .02f, f * T(V3(0, 0, .04f)), hex(0x9ad8f0)));
      Look L = lilyL; L.face.mouthCurve = 0; L.face.browRaise = .5f; L.face.browAngle = .35f; L.face.lidTop = .05f; Pose q; q.scale = .3f; size_t n0 = o.size(); Xf at = f * T(V3(0, -1.02f, .16f)); Built lb = put(S, "photo", L, q); (void)lb; scarfOn(o, q, 0); o[n0].alpha = o[n0 + 1].alpha = o[n0 + 3].alpha = o[n0 + 4].alpha = 0; for (size_t k = n0; k < o.size(); k++) { o[k].xf = at * R(M3{V3(1, 0, 0), V3(0, 1, 0), V3(0, 0, .45f)}) * o[k].xf; o[k].noShadow = true; }
      Part n = sign(V3(), V3(.5f, .15f, .03f), 0, hex(0xfff4e0), hex(0x9a2060), "LILY"); n.xf = f * T(V3(0, -.66f, .3f)); o.push_back(n);
    }
  }
  return S;
}
