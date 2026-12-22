// EP 15 - 30 SECONDS. A killer laughs at a thirty second sentence. The machine makes him live his victim's life a thousand times in those thirty seconds. He has 46 victims left.
#include "meta.hpp"
#include "lines.hpp"
#include "../episode.hpp"

// ---------------------------------------------------------------- places: the court (origin), the child's bedroom (x = 100), the thousand doorways (x = 200)
const V3 CELL(4.7f, 0, -5.0f), BENCH(-2.6f, 0, -7.0f), DOCK(-.4f, 0, 1.6f), BED(100, 0, 0), MANY(200, 0, 0);
const float C0 = 7.5f, C1 = 15.3f, MA = 8.9f, MAe = 9.9f, MB = 11.2f, MBe = 12.3f, MC = 25.0f, MCe = 26.8f, MD = 28.6f, MDe = 29.55f, SHUT = 37.85f;
Look youngL, judgeL, guardL, lilyL; struct Fam { Look L; V3 pos; float seed; }; std::vector<Fam> fam;
enum { SUIT = 100, DOORLIGHT };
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
  // LILY, the first victim: pigtails, pink pyjamas
  lilyL.face.skin = hex(0xf6cdb0); lilyL.face.female = true; lilyL.face.freckles = true; lilyL.face.lipCol = hex(0xd8808a); lilyL.hairStyle = H_PIGTAILS; lilyL.hair = hex(0xe08a3a); lilyL.top = hex(0xff8ac0); lilyL.top2 = hex(0xffd0e6); lilyL.pattern = 6; lilyL.legs = hex(0xff8ac0);
  // the families
  auto F = [](uint32_t skin, bool fem, int hs, uint32_t hair, uint32_t top, uint32_t top2, int pat, uint32_t legs, V3 pos, int beard = B_NONE, float age = 0, bool gl = false) {
    Fam f; f.L.face.skin = hex(skin); f.L.face.female = fem; f.L.face.lipCol = hex(0xb83a4a); f.L.hairStyle = hs; f.L.hair = hex(hair); f.L.top = hex(top); f.L.top2 = hex(top2); f.L.pattern = pat; f.L.legs = hex(legs); f.L.beard = beard; f.L.beardCol = hex(hair); f.L.face.age = age; f.L.face.glasses = gl; if (age > 0) f.L.face.brow = hex(0xf0f0f0); f.pos = pos; f.seed = fam.size() * 3.1f + 1; fam.push_back(f); };
  F(0xf2c4a0, true, H_LONG, 0xd07a30, 0x2a8ae0, 0xf4f4f4, 1, 0x24406a, V3(-.4f, 0, 6.4f));                      // 0: Lily's mother, sky blue cardigan, ginger hair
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
  shot(MA, MAe, [=](float t) { float p = prog(t, MA, MAe); return lookCam(BED + lerpV(V3(.2f, 3.0f, 5.2f), V3(.1f, 3.0f, 4.7f), p), BED + V3(0, 3.3f, -5), 58); });
  shot(MAe, MB, [=](float t) { return front(t, MAe, MB, 6.9f, 6.3f); });
  shot(MB, MBe, [=](float t) { float p = prog(t, MB, MBe); return lookCam(BED + lerpV(V3(1.4f, 4.2f, -1.4f), V3(1.1f, 3.9f, -.9f), p), BED + V3(0, 2.6f, 4.4f), 54); });
  shot(MBe, 13.8f, [=](float t) { return front(t, MBe, 13.8f, 6.6f, 6.0f); });
  shot(13.8f, 14.7f, [=](float t) { float p = prog(t, 13.8f, 14.7f); return lookCam(lerpV(V3(-2.2f, 8.6f, 10.2f), V3(-1.8f, 8.4f, 9.6f), p), CELL + V3(-1.6f, 3.6f, 1.0f), 56); });
  // out
  shot(14.7f, 16.2f, [=](float t) { float p = prog(t, 14.7f, 16.2f); return lookCam(CELL + lerpV(V3(-1.4f, 4.6f, 8.6f), V3(-1.2f, 4.2f, 8.0f), p), CELL + V3(0, 5.0f, 0), 62); });
  shot(16.2f, 18.5f, [=](float t) { Built v = B("victor"); float p = prog(t, 16.2f, 18.5f); return lookCam(V3(v.headPos.x - 1.0f, mixf(2.0f, 1.7f, p), v.headPos.z + mixf(4.3f, 3.2f, p)), v.headPos + V3(0, .2f, 0), 54); });
  shot(18.5f, 19.8f, [=](float t) { Built m = B("fam0"); float p = prog(t, 18.5f, 19.8f); return lookCam(m.headPos + V3(.6f, .0f, -mixf(5.7f, 5.0f, p)), m.headPos - V3(0, 1.15f, 0), 52); });
  shot(19.8f, 21.15f, [=](float t) { Built v = B("victor"); float p = prog(t, 19.8f, 21.15f); return lookCam(v.headPos + V3(-1.1f, mixf(1.9f, 1.6f, p), mixf(3.6f, 3.1f, p)), v.headPos - V3(0, .3f, 0), 50); });
  shot(21.15f, 22.6f, [=](float t) { float p = prog(t, 21.15f, 22.6f); return lookCam(lerpV(V3(-1.2f, 2.6f, 2.4f), V3(-1.4f, 2.8f, 1.4f), p), BENCH + V3(.2f, 6.1f, 0), 50); });
  shot(22.6f, MC, [=](float t) { Built v = B("victor"); float p = prog(t, 22.6f, MC); return lookCam(v.headPos + V3(-1.7f, .6f, mixf(5.0f, 4.2f, p)), v.headPos + V3(0, -.5f, 0), 52); });
  // a thousand doorways
  shot(MC, MCe, [=](float t) { float p = std::pow(prog(t, MC, MCe), 1.4f); return lookCam(MANY + mix3(V3(0, 4.0f, 7.0f), V3(0, 8, 62), p), MANY + V3(0, mixf(3.5f, 7.0f, p), 0), 58); });
  shot(MCe, MD, [=](float t) { Built v = B("victor"); float p = prog(t, MCe, MD); return lookCam(v.headPos + V3(1.0f, .15f, mixf(3.5f, 3.1f, p)), v.headPos - V3(0, .35f, 0), 48); });
  shot(MD, MDe, [=](float t) { float p = prog(t, MD, MDe); return lookCam(BED + lerpV(V3(.2f, 2.8f, 4.0f), V3(.1f, 2.9f, 3.4f), p), BED + V3(0, 4.0f, -1.5f), 54); });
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
// the child's bedroom at night: only the hall light is on, a man stands in the door
void bedroom(Scene& S, float t, int which) {
  auto& o = S.parts; RoomOpt R; R.floorKind = FLOOR; R.floor = hex(0x6a4a3a); R.wallKind = WALL; R.wallA = hex(0x5a4a8a); R.wallB = hex(0x6a5a9c); R.wallPattern = 1; R.ceil = hex(0x2a2440); R.door = 0; R.doorW = 3.6f; R.doorH = 7.2f; addRoom(o, BED, 7, 7, 9.5f, R);
  Part hall = box(BED + V3(0, 4, -9.5f), V3(4, 5, .1f), hex(0xffd890)); hall.emis = V3(1.7f, 1.15f, .5f) * .9f; hall.noShadow = true; o.push_back(hall); o.push_back(box(BED + V3(0, -.1f, -8.4f), V3(3, .1f, 1.3f), hex(0xc09050), WOOD));
  for (int s = -1; s <= 1; s += 2) o.push_back(box(BED + V3(s * 1.95f, 3.6f, -6.8f), V3(.14f, 3.7f, .14f), hex(0xf0e8f4))); o.push_back(boxR(BED + V3(-3.3f, 3.5f, -5.6f), V3(1.7f, 3.5f, .1f), .9f, hex(0xf0e8f4)));
  o.push_back(sign(BED + V3(4.3f, 5.6f, -6.75f), V3(1.3f, .6f, .06f), 0, hex(0xffd0e6), hex(0xc02a7a), "LILY"));
  // bed: foot toward the door
  o.push_back(box(BED + V3(0, .8f, 3.9f), V3(2.0f, .55f, 2.7f), hex(0xf4f0ff), FABRIC, .2f)); o.push_back(box(BED + V3(0, 1.32f, 2.9f), V3(2.1f, .28f, 1.9f), hex(0xff7ab4), FABRIC, .22f)); o.push_back(box(BED + V3(0, 2.2f, 6.7f), V3(2.2f, 2.1f, .15f), hex(0xf4f0ff), PLAIN, .1f)); o.push_back(box(BED + V3(0, 1.6f, 6.0f), V3(1.3f, .5f, .3f), hex(0xffffff), FABRIC, .25f));
  Part nl = P(V3(.35f, .35f, .35f), .34f, T(BED + V3(4.4f, 2.6f, 5.0f)), hex(0xffe0a0)); nl.emis = V3(1.2f, .9f, .4f); o.push_back(nl); o.push_back(box(BED + V3(4.4f, 1.1f, 5.0f), V3(.8f, 1.1f, .8f), hex(0xe8dcf4)));
  { Part q = sign(BED + V3(0, 4.05f, 6.5f), V3(1.1f, .42f, .05f), PI, hex(0xffd0e6), hex(0xc02a7a), "LILY"); o.push_back(q); }
  // the man in the door: Victor as he was, black coat
  { Look K = youngL; K.top = hex(0x16161c); K.top2 = hex(0x2a2a32); K.pattern = 5; K.legs = hex(0x14141a); K.shoes = hex(0x080808); K.gloves = true; Pose p; float k = which == 1 ? prog(t, MA, MAe) * .12f : which == 2 ? .45f : .34f + .3f * prog(t, MD, MDe);
    p.pos = BED + V3(0, 0, mixf(-6.6f, 1.0f, k)); p.legLp = .25f * std::sin(t * 5); p.legRp = -p.legLp; p.armLp = p.armRp = which == 4 ? -.7f - .5f * prog(t, MD, MDe) : -.1f; p.armLr = p.armRr = .1f; p.headPitch = .18f; K.face.browAngle = -.8f; K.face.lidTop = .35f; K.face.mouthCurve = -.4f; put(S, "shade", K, p); }
  // whoever lies in the bed: her body, his face
  if (which == 2) { Look K = lilyL; K.face = youngL.face; K.face.eyeScale = 1.26f; K.face.browAngle = 1; K.face.browRaise = .8f; K.face.mouthOpen = .55f; K.face.mouthCurve = -.6f; K.face.tremble = 1; K.hairStyle = H_SIDE; K.hair = youngL.hair; K.beard = B_GOATEE; K.beardCol = youngL.beardCol; K.hands = youngL.face.skin;
    Pose p; p.scale = .76f; p.pos = BED + V3(0, -.05f, 5.0f); p.sit = 1; p.yaw = PI; p.armLp = p.armRp = -1.15f + .05f * std::sin(t * 25); p.armLr = p.armRr = -.5f; p.lean = -.1f; Built b = put(S, "inlily", K, p); tears(o, b, t); }
  if (which == 1 || which == 4) for (int s = -1; s <= 1; s += 2) {   // her small hands on the blanket, seen from the pillow
    float up = which == 4 ? prog(t, MD, MDe) * 1.0f : .15f; Part a = P(V3(.3f, .75f, .3f), .06f, TR(BED + V3(s * .72f, 1.75f + up * .75f, 2.55f), rotX(-1.0f + up * .5f) * rotZ(s * .25f + .02f * std::sin(t * 40))), hex(0xff8ac0), LIMB); a.col2 = lilyL.face.skin; a.skinFrac = .3f; a.xf.m.c1 = a.xf.m.c1 * -1.f; a.xf.m.c0 = a.xf.m.c0 * -1.f; o.push_back(a); }
  S.hasSpot = true; S.spot.pos = BED + V3(.3f, 6.6f, -9.2f); S.spot.dir = norm(BED + V3(0, 1.4f, 4.0f) - S.spot.pos); S.spot.col = V3(1.9f, 1.25f, .6f) * (which == 2 ? .65f : 1.3f); S.spot.cosIn = std::cos(.5f); S.spot.cosOut = std::cos(.75f); S.beamDen = .02f;
  S.points.push_back({BED + V3(3.6f, 3.8f, 3.4f), V3(1.1f, .75f, .45f) * (which == 2 ? 1.1f : which == 4 ? 1.5f : .7f), .04f}); if (which != 2) S.points.push_back({BED + V3(-1.0f, 5.5f, 2.0f), V3(.9f, .65f, .5f) * .6f, .03f}); S.points.push_back({BED + V3(-3, 7, 1), V3(.4f, .4f, 1.0f) * .7f, .03f}); if (which == 2) S.points.push_back({BED + V3(1.5f, 4.5f, 1.4f), V3(1.1f, .8f, .5f) * .7f, .06f});
  S.hemiSky = V3(.07f, .06f, .13f); S.hemiGround = V3(.03f, .025f, .04f); S.fogCol = V3(.02f, .015f, .035f); S.fogDen = .006f; S.exposure = .85f; S.vignette = .8f;
}
void thousand(Scene& S, float t) {
  auto& o = S.parts; auto add = [&](Part p) { p.noShadow = true; o.push_back(p); };
  for (int r = 0; r < 26; r++) for (int c = -9; c <= 9; c++) { float x = c * 5.2f, y = (r - 9) * 8.6f; if (std::fabs(x) > 26 || std::fabs(y - 5) > 48) continue; float d = std::hypot(x, y); float on = prog(t, MC + .1f + d * .018f, MC + .2f + d * .018f); if (on <= 0) continue; V3 q = MANY + V3(x, y, 0);
    Part l = P(V3(1.7f, 3.4f, .06f), .01f, T(q + V3(0, 3.4f, -.8f)), hex(0xffd890), PLAIN, 1); l.emis = V3(1.6f, 1.0f, .4f) * .85f * on; add(l);
    Part k = P(V3(1.85f, .12f, .2f), .01f, T(q + V3(0, -.1f, -.4f)), hex(0xc09050), PLAIN, 1); add(k);
    if (d < 1) { Look K = youngL; K.top = hex(0x16161c); K.top2 = hex(0x2a2a32); K.pattern = 5; K.legs = hex(0x14141a); K.gloves = true; Pose p; p.pos = q; p.headPitch = .1f; K.face.browAngle = -.8f; K.face.lidTop = .35f; K.face.mouthCurve = -.4f; put(S, "shade", K, p); continue; }
    V3 dk = hex(0x101016); add(P(V3(.96f, 1, .4f), .05f, T(q + V3(0, 1, 0)), dk, PLAIN, 1)); add(P(V3(1.0f, 1, .4f), .05f, T(q + V3(0, 3, 0)), dk, PLAIN, 1)); for (int s = -1; s <= 1; s += 2) add(P(V3(.42f, 1, .4f), .05f, T(q + V3(s * 1.46f, 2.95f, 0)), dk, PLAIN, 1)); add(P(V3(.6f, .6f, .5f), .2f, T(q + V3(0, 4.65f, 0)), dk, PLAIN, 2)); }
  S.hemiSky = V3(.05f, .05f, .08f); S.points.push_back({MANY + V3(1.5f, 6, 6), V3(1.0f, .7f, .45f) * .9f, .03f}); S.fogCol = V3(.012f, .01f, .02f); S.fogDen = .006f; S.exposure = .85f;
}

Scene build(float t) {
  Scene S; g_time = t; auto& o = S.parts;
  if (t >= MA && t < MAe) { bedroom(S, t, 1); return S; } if (t >= MB && t < MBe) { bedroom(S, t, 2); return S; } if (t >= MC && t < MCe) { thousand(S, t); return S; } if (t >= MD && t < MDe) { bedroom(S, t, 4); return S; }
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
      Look L = lilyL; L.face.mouthCurve = 0; L.face.browRaise = .3f; Pose q; q.scale = .3f; size_t n0 = o.size(); Xf at = f * T(V3(0, -1.02f, .16f)); Built lb = put(S, "photo", L, q); (void)lb; o[n0].alpha = o[n0 + 1].alpha = o[n0 + 3].alpha = o[n0 + 4].alpha = 0; for (size_t k = n0; k < o.size(); k++) { o[k].xf = at * R(M3{V3(1, 0, 0), V3(0, 1, 0), V3(0, 0, .45f)}) * o[k].xf; o[k].noShadow = true; }
      Part n = sign(V3(), V3(.5f, .15f, .03f), 0, hex(0xfff4e0), hex(0x9a2060), "LILY"); n.xf = f * T(V3(0, -.66f, .3f)); o.push_back(n);
    }
  }
  return S;
}
