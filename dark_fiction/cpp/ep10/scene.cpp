// EP 10 — MY FATHER'S FUNERAL. A phone rings at a graveside: DAD. The father is alive at the gate; the face under the coffin glass is the son's.
#include "meta.hpp"
#include "lines.hpp"
#include "../episode.hpp"

// ---------------------------------------------------------------- places: the grave at the origin (coffin along x, head at -x), the gate at +z; the inside of the coffin at x=80
const float HX = 3.5f, HZ = 1.95f, GX = -2.0f;                    // grave half sizes, x of the glass window
const V3 SONP(-0.3f, 0, 3.5f), DADP(0.5f, 0, 14.0f), DIGP(5.1f, 0, -1.6f), IN(80, 0, 0);
const float TURN = 10.0f, BACK = 13.7f, FADEH = 16.4f, GONE = 20.9f, DARK = 22.8f, POV = 31.7f;
Look sonL, dadL, w1L, w2L, manL, digL;
float coffinY(float t) { return kf(t, {{0, 0.1f}, {6, -1.0f}, {14, -2.0f}, {22, -3.1f}}); }   // top of the lid
Look mk(uint32_t skin, int hair, uint32_t hc, uint32_t top, uint32_t top2, int pat, bool fem = false, int beard = B_NONE, uint32_t bc = 0x2a1a10) {
  Look L; L.face.skin = hex(skin); L.hairStyle = hair; L.hair = hex(hc); L.top = hex(top); L.top2 = hex(top2); L.pattern = pat; L.face.female = fem; L.beard = beard; L.beardCol = hex(bc); L.face.mouthCurve = -0.5f; L.face.brow = hex(hc); return L;
}

void setup() {
  // OWEN: 26, freckled light skin, copper spiky hair, cobalt suit, yellow... the same clothes as the one under the glass
  sonL = mk(0xf4c09a, H_SPIKY, 0xc8501a, 0x2450c8, 0xf4f4f4, 4); sonL.face.freckles = true; sonL.legs = hex(0x1c3c9a); sonL.shoes = hex(0x5a2a12);
  // DAD: ruddy skin, grey hair and full grey beard, burgundy coat, green scarf stripe
  dadL = mk(0xe0a07c, H_SIDE, 0x9a9aa0, 0x8a1830, 0x2a8a5a, 5, false, B_FULL, 0xa8a8ae); dadL.face.wrinkles = true; dadL.legs = hex(0x3a3a48); dadL.face.blush = 0.8f;
  // mourners: violet, teal and olive, one red umbrella
  w1L = mk(0x6a3e26, H_BUN, 0x18100e, 0x7a3ad0, 0xe0c0ff, 5, true); w1L.face.lipCol = hex(0xa02858); w1L.legs = hex(0x2a1a4a);
  w2L = mk(0xf6d2b8, H_BOBCUT, 0xf0c850, 0x0f9a90, 0xffffff, 1, true); w2L.face.lipCol = hex(0xd84a5a); w2L.legs = hex(0x10403c);
  manL = mk(0xc48a58, H_BUZZ, 0x201410, 0x8a8a2a, 0xf0e0b0, 3, false, B_MOUSTACHE, 0x201410); manL.legs = hex(0x3a3420);
  // GRAVEDIGGER: orange raincoat and hood, deep brown skin, white goatee
  digL = mk(0x7a4a30, H_NONE, 0xe8e8e8, 0xf07818, 0xffd040, 3, false, B_GOATEE, 0xe8e8e8); digL.hat = HAT_HOOD; digL.hatCol = hex(0xf07818); digL.legs = hex(0x4a3a20); digL.shoes = hex(0x1a4a2a); digL.gloves = true;

  // ---- HOOK: DAD is calling, over a coffin going down
  shot(0, 1.7f, [=](float t) { float p = std::pow(prog(t, 0, 1.7f), 0.7f); return lookCam(lerpV(V3(-0.75f, 5.3f, 4.0f), V3(-0.6f, 5.9f, 4.7f), p), V3(-0.95f, 2.0f, 0.4f), 58); });
  // wide: he is alone at the grave; everyone else is far behind, around someone
  shot(1.7f, 3.0f, [=](float t) { float p = prog(t, 1.7f, 3.0f); return lookCam(lerpV(V3(0.6f, 5.2f, -8.4f), V3(0.3f, 5.0f, -7.6f), p), V3(-2.15f, 2.3f, 3), 63); });
  // L1 on the phone
  shot(3.0f, 5.8f, [=](float t) { Built s = BUILT["son"]; float p = prog(t, 3.0f, 5.8f); return faceCam(s, mixf(4.6f, 3.6f, p), -1.0f, 0.2f, 46, 0.55f); });
  // L2 from down in the grave
  shot(5.8f, 7.7f, [=](float t) { float p = prog(t, 5.8f, 7.7f); return lookCam(lerpV(V3(1.6f, 0.9f, -1.5f), V3(1.3f, 1.0f, -1.2f), p), V3(-0.4f, 3.9f, 3.5f), 58); });
  // L3: "No, son." / "Turn around."
  shot(7.7f, 9.3f, [=](float t) { Built s = BUILT["son"]; float p = prog(t, 7.7f, 9.3f); return faceCam(s, mixf(3.3f, 2.8f, p), 0.9f, 0.1f, 46, 0.4f); });
  shot(9.3f, 10.5f, [=](float t) { float p = prog(t, 9.3f, 10.5f); return lookCam(lerpV(V3(-3.4f, 4.6f, -2.6f), V3(-3.0f, 4.6f, -2.2f), p), SONP + V3(0.3f, 3.6f, 0), 56); });
  // over his shoulder: the gate, and his father
  shot(10.5f, 12.0f, [=](float t) { float p = prog(t, 10.5f, 12.0f); return lookCam(lerpV(V3(1.9f, 5.7f, 1.0f), V3(2.1f, 5.4f, 2.6f), p), DADP + V3(-0.1f, 3.6f, 0), mixf(50, 40, p)); });
  shot(12.0f, 13.5f, [=](float t) { float p = prog(t, 12.0f, 13.5f); return lookCam(DADP + lerpV(V3(0.9f, 4.9f, -6.2f), V3(0.7f, 4.8f, -5.3f), p), DADP + V3(0.1f, 3.9f, 0), 50); });
  // he looks back down
  shot(13.5f, 14.4f, [=](float t) { Built s = BUILT["son"]; float p = prog(t, 13.5f, 14.4f); return lookCam(lerpV(V3(-0.2f, 4.6f, -1.6f), V3(-0.3f, 4.5f, -1.1f), p), s.headPos - V3(0, 0.5f, 0), 50); });
  // the glass: his own face
  shot(14.4f, 16.4f, [=](float t) { float p = prog(t, 14.4f, 16.4f); V3 g(GX, coffinY(t), 0); return lookCam(g + lerpV(V3(1.5f, 4.6f, 0.3f), V3(0.8f, 2.7f, 0.15f), p), g + V3(0.1f, 0, 0), 50); });
  // his hands, through his own eyes; then all of him
  shot(16.4f, 17.6f, [=](float t) { float p = prog(t, 16.4f, 17.6f); return lookCam(lerpV(V3(-0.5f, 5.5f, 4.3f), V3(-0.6f, 5.3f, 3.9f), p), V3(-0.75f, 1.2f, 0.6f), 66); });
  shot(17.6f, 18.5f, [=](float t) { Built s = BUILT["son"]; float p = prog(t, 17.6f, 18.5f); return lookCam(lerpV(V3(1.4f, 4.4f, -3.2f), V3(1.2f, 4.3f, -2.8f), p), s.headPos - V3(0.1f, 1.0f, 0), 56); });
  // L4 his father, then the grave with nobody beside it
  shot(18.5f, 20.9f, [=](float t) { Built d = BUILT["dad"]; float p = prog(t, 18.5f, 20.9f); return faceCam(d, mixf(4.2f, 3.4f, p), -0.8f, 0.15f, 46, 0.5f); });
  shot(20.9f, 22.7f, [=](float t) { float p = prog(t, 20.9f, 22.7f); return lookCam(lerpV(V3(1.6f, 6.6f, -4.0f), V3(0.6f, 5.2f, -3.0f), p), V3(-1.3f, -1.0f, 1.0f), 60); });
  // ---- INSIDE
  shot(22.7f, 25.4f, [=](float t) { Built s = BUILT["son"]; float p = prog(t, 23.0f, 25.4f); return lookCam(s.headPos + lerpV(V3(2.0f, 3.1f, 0.3f), V3(1.5f, 2.5f, 0.2f), p), s.headPos + V3(0.35f, 0, 0), 52); });
  shot(25.4f, 26.7f, [=](float t) { Built f = BUILT["phoneIn"]; float p = prog(t, 25.4f, 26.7f); return lookCam(f.headPos + f.head.m * V3(0.1f, 0.15f, mixf(2.3f, 1.9f, p)), f.headPos, 46); });
  shot(26.7f, 28.3f, [=](float t) { float p = prog(t, 26.7f, 28.3f); return lookCam(IN + lerpV(V3(-2.7f, 1.05f, 1.2f), V3(-2.5f, 1.0f, 1.0f), p), IN + V3(-0.7f, 2.0f, -0.35f), 66); });
  shot(28.3f, 29.9f, [=](float t) { Built s = BUILT["son"]; float p = prog(t, 28.3f, 29.9f); return lookCam(s.headPos + lerpV(V3(1.3f, 2.3f, 0.25f), V3(1.05f, 1.95f, 0.2f), p), s.headPos + V3(0.2f, 0, 0), 48); });
  // the earth in section: a small blue light under the falling soil
  shot(29.9f, POV, [=](float t) { float p = prog(t, 29.9f, POV); return lookCam(IN + lerpV(V3(0.0f, 2.6f, 11.6f), V3(-0.4f, 2.5f, 9.4f), p), IN + V3(-0.4f, 2.4f, 0), 58); });
  // up through the glass
  shot(POV, END, [=](float t) { return lookCam(V3(GX + 0.35f, coffinY(t) - 0.95f, 0.35f), V3(GX + 0.75f, 6, -0.9f), 74); });
}

// ---------------------------------------------------------------- props
void phone(std::vector<Part>& o, Xf x, const char* txt, float glow, float k = 1.f, V3 col = V3(0.25f, 0.75f, 1.6f)) {   // screen on local +z
  o.push_back(P(V3(.46f, .82f, .06f) * k, .05f, x, hex(0x101014)));
  Part s = P(V3(.4f, .74f, .02f) * k, .01f, x * T(V3(0, 0, .065f * k)), hex(0x0a1020), SCREEN, 2); s.text = txt; s.textCol = V3(1.9f, 1.9f, 1.9f) * glow; s.emis = col * (0.35f * glow); s.noShadow = true; o.push_back(s);
}
void coffinBox(std::vector<Part>& o, float top, float t) {   // origin column; lid top at y = top; a window over the head
  V3 w = hex(0x8a3a1a), w2 = hex(0xa04a20), gold = hex(0xe8b040); float mid = top - .95f;
  o.push_back(box(V3(0, mid - .72f, 0), V3(3.2f, .1f, 1.5f), hex(0xf0e8e0)));
  for (int s = -1; s <= 1; s += 2) { o.push_back(box(V3(0, mid, s * 1.5f), V3(3.2f, .85f, .1f), w, WOOD)); o.push_back(box(V3(s * 3.2f, mid, 0), V3(.1f, .85f, 1.6f), w, WOOD));
    for (int k = -1; k <= 1; k++) o.push_back(box(V3(k * 2.1f, mid + .1f, s * 1.66f), V3(.4f, .07f, .08f), gold, METAL)); }
  const float a = -3.0f, b = -0.95f, zz = .92f;
  o.push_back(box(V3((b + 3.35f) / 2, top - .08f, 0), V3((3.35f - b) / 2, .1f, 1.65f), w2, WOOD)); o.push_back(box(V3((a - 3.35f) / 2, top - .08f, 0), V3((a + 3.35f) / 2, .1f, 1.65f), w2, WOOD));
  for (int s = -1; s <= 1; s += 2) { o.push_back(box(V3((a + b) / 2, top - .08f, s * (zz + 1.65f) / 2), V3((b - a) / 2, .1f, (1.65f - zz) / 2), w2, WOOD));
    o.push_back(box(V3((a + b) / 2, top + .03f, s * zz), V3((b - a) / 2 + .06f, .05f, .06f), gold, METAL)); o.push_back(box(V3(s < 0 ? a : b, top + .03f, 0), V3(.06f, .05f, zz), gold, METAL)); }
  if (t < POV) { Part g = box(V3((a + b) / 2, top - .04f, 0), V3((b - a) / 2, .02f, zz), hex(0xc8e8ff)); g.alpha = .2f; g.spec = 1.2f; g.shin = 90; g.noShadow = true; o.push_back(g); }
  // white flowers on the lid
  for (int i = 0; i < 7; i++) { Part f = P(V3(.16f, .09f, .16f), .07f, T(V3(0.6f + .32f * i - .2f * (i % 2), top + .1f, (i % 3 - 1) * .3f)), i % 2 ? hex(0xfff4f0) : hex(0xffd0dc)); f.shape = 1; o.push_back(f); }
}
void umbrella(std::vector<Part>& o, V3 c) {
  Part a = P(V3(2.7f, .1f, 2.7f), .08f, T(c), hex(0xd01828)); a.shape = 1; o.push_back(a); a.h = V3(1.9f, .14f, 1.9f); a.xf = T(c + V3(0, .22f, 0)); a.col = hex(0xe02838); o.push_back(a); a.h = V3(.9f, .14f, .9f); a.xf = T(c + V3(0, .45f, 0)); o.push_back(a);
  o.push_back(box(c - V3(0, 1.9f, 0), V3(.06f, 2.0f, .06f), hex(0x202024), METAL));
}
void tears(std::vector<Part>& o, const Built& b, float t, float seed) {
  for (int s = -1; s <= 1; s += 2) for (int k = 0; k < 2; k++) { float q = std::fmod(t * .7f + seed + k * .5f + (s > 0 ? .23f : 0), 1.f); float a = s * .38f; Xf x = b.head * TR(V3(std::sin(a) * .655f, -.03f - q * .2f, std::cos(a) * .655f), rotY(a)); Part p = P(V3(.028f, .06f, .014f), .014f, x, hex(0x9ad8ff)); p.emis = V3(.12f, .22f, .3f); p.spec = 1; o.push_back(p); }
}
void stone(std::vector<Part>& o, V3 c, float w, float h, float yaw, V3 col, const char* txt = nullptr) {
  o.push_back(boxR(c + V3(0, h / 2, 0), V3(w, h / 2, .22f), yaw, col, STONE, .1f)); Part r = P(V3(w, .23f, w), .05f, T(c), col, STONE);
  o.push_back(boxR(c + V3(0, .12f, 0), V3(w + .25f, .16f, .45f), yaw, col * .8f, STONE));
  if (txt) { V3 n = rotY(yaw) * V3(0, 0, .24f); o.push_back(sign(c + V3(0, h * .56f, 0) + n, V3(w * .86f, h * .34f, .02f), yaw, col * 1.1f, hex(0x1a1410), txt)); }
}

// ---------------------------------------------------------------- the cemetery at dusk, in rain
void cemetery(Scene& S, float t) {
  auto& o = S.parts;
  V3 gr = hex(0x3c8a3a), so = hex(0x6a4028);
  auto ground = [&](V3 c, V3 h) { Part p = box(c, h, gr, GRASS, .01f, 2); p.spec = .12f; o.push_back(p); };
  ground(V3(0, -.3f, -HZ - 15), V3(40, .3f, 15)); ground(V3(0, -.3f, HZ + 20), V3(40, .3f, 20)); ground(V3(-HX - 18, -.3f, 0), V3(18, .3f, HZ)); ground(V3(HX + 18, -.3f, 0), V3(18, .3f, HZ));
  for (int s = -1; s <= 1; s += 2) { o.push_back(box(V3(0, -3.3f, s * (HZ + .15f)), V3(HX + .3f, 3.05f, .15f), so, SOIL)); o.push_back(box(V3(s * (HX + .15f), -3.3f, 0), V3(.15f, 3.05f, HZ), so, SOIL)); }
  o.push_back(box(V3(0, -6.2f, 0), V3(HX + .3f, .2f, HZ + .3f), so, SOIL));
  // path from the grave to the gate
  { Part p = box(V3(0.5f, .02f, 10.5f), V3(1.7f, .03f, 6.0f), hex(0x9a8a78), STONE); o.push_back(p); }
  // sky: storm violet above, a burning strip on the horizon behind the gate
  V3 lo(1.05f, 0.42f, 0.16f), hi(0.13f, 0.12f, 0.27f);
  for (int s = -1; s <= 1; s += 2) { Part k = box(V3(0, 11, s * 42), V3(60, 13, .5f), lo, SKY, .01f, 2); k.col2 = hi; if (s < 0) k.col = V3(.3f, .24f, .4f); k.noShadow = true; o.push_back(k); Part q = box(V3(s * 42, 11, 0), V3(.5f, 13, 42), V3(.5f, .27f, .28f), SKY, .01f, 2); q.col2 = hi; q.noShadow = true; o.push_back(q); }
  { Part k = box(V3(0, 26, 0), V3(60, .5f, 60), hi, PLAIN, .01f, 2); k.emis = V3(.24f, .22f, .4f); k.noShadow = true; o.push_back(k); }
  // his headstone (at the head of the grave), other graves
  stone(o, V3(-4.6f, 0, 0.9f), 1.35f, 3.3f, PI * 0.8f, hex(0xb8b4c0), "OWEN|1998-2026");
  for (int i = 0; i < 16; i++) { float x = (i % 2 ? 1 : -1) * (4.6f + 3.4f * (i / 2 % 3) + hash1(i) * 1.2f), z = 6.0f + 3.8f * (i / 6) + hash1(i * 3.f) * 1.5f; stone(o, V3(x, 0, z), .8f + .3f * hash1(i * 5.f), 1.7f + 1.1f * hash1(i * 7.f), PI + (hash1(i * 9.f) - .5f) * .3f, mix3(hex(0x8a8a9a), hex(0xa89a8a), hash1(i * 2.f)));
    if (i % 3 == 0) { Part f = P(V3(.35f, .2f, .3f), .12f, T(V3(x, .2f, z - .8f)), i % 2 ? hex(0xe03050) : hex(0xf0b020)); o.push_back(f); } }
  for (int i = 0; i < 8; i++) { float x = -12 + 3.6f * i; stone(o, V3(x + hash1(i * 4.f), 0, -9.5f - 2 * hash1(i * 6.f)), .9f, 2.0f + hash1(i * 8.f), 0, hex(0x8a88a0)); }
  // trees with burning autumn crowns
  const float tx[6] = {-9, 9.5f, -13, 14, -8, 10}, tz[6] = {11, 10, 20, 19, -12, -13};
  for (int i = 0; i < 6; i++) { Part tr = P(V3(.45f, 3.2f, .45f), .1f, T(V3(tx[i], 3.0f, tz[i])), hex(0x4a2c1c), WOOD); tr.shape = 1; o.push_back(tr);
    for (int k = 0; k < 4; k++) { Part c = P(V3(2.2f - k * .3f, 1.0f, 2.2f - k * .3f), .7f, T(V3(tx[i] + .7f * std::sin(i * 2.f + k * 2.1f), 5.8f + k * 1.1f, tz[i] + .7f * std::cos(i + k * 2.1f))), i % 2 ? hex(0xe0641a) : hex(0xc83a22), LEAVES); c.shape = 1; o.push_back(c); } }
  // the gate
  for (int s = -1; s <= 1; s += 2) { V3 c(0.5f + s * 4.2f, 0, 17.5f); o.push_back(box(c + V3(0, 3.6f, 0), V3(.7f, 3.6f, .7f), hex(0x9a90a0), STONE)); o.push_back(box(c + V3(0, 7.3f, 0), V3(.9f, .2f, .9f), hex(0x7a7080), STONE));
    Part l = box(c + V3(0, 7.95f, 0), V3(.35f, .45f, .35f), hex(0xffd080)); l.emis = V3(2.2f, 1.4f, .5f); l.noShadow = true; o.push_back(l);
    for (int k = 0; k < 9; k++) o.push_back(box(V3(0.5f + s * (5.4f + k * .8f), 2.4f, 17.5f), V3(.07f, 2.4f, .07f), hex(0x18141c), METAL)); o.push_back(box(V3(0.5f + s * 8.6f, 4.4f, 17.5f), V3(3.6f, .08f, .08f), hex(0x18141c), METAL)); }
  o.push_back(box(V3(0.5f, 8.7f, 17.5f), V3(4.6f, .12f, .12f), hex(0x18141c), METAL));
  // the soil heap, straps
  for (int i = 0; i < 9; i++) { Part h = P(V3(1.0f + .4f * hash1(i), .45f + .25f * hash1(i * 2.f), .9f), .4f, TR(V3(-3.0f + i * 1.0f, .25f, -3.7f - .5f * (i % 2)), rotY(i * 1.3f)), so * 1.1f, SOIL); o.push_back(h); }
  float top = coffinY(t);
  coffinBox(o, top, t);
  if (t < 22) for (int s = -1; s <= 1; s += 2) for (int e = -1; e <= 1; e += 2) { float L = (0.15f - (top - .5f)) / 2; if (L > .05f) o.push_back(box(V3(s * 1.7f + .6f, .1f - L, e * 1.75f), V3(.12f, L, .02f), hex(0xe8d8a0), FABRIC)); o.push_back(box(V3(s * 1.7f + .6f, .12f, e * (1.75f + .5f)), V3(.12f, .02f, .55f), hex(0xe8d8a0), FABRIC)); }
  // rain
  V3 rc = t < 10.5f ? V3(0, 0, 0) : t < 13.5f ? V3(1, 0, 8) : t > 18.5f && t < 20.9f ? V3(0.5f, 0, 11) : V3(0, 0, 0);
  if (t < POV) for (int i = 0; i < 170; i++) { float q = std::fmod(t * 1.7f + hash1(i * 3.7f), 1.f); V3 c(rc.x + (hash1(i * 1.3f) - .5f) * 15, 11 - q * 11, rc.z + (hash1(i * 2.9f) - .5f) * 15); Part r = P(V3(.012f, .3f, .012f), .005f, TR(c, rotZ(.06f)), hex(0xb8c8e0), PLAIN, 1); r.emis = V3(.16f, .19f, .26f); r.noShadow = true; o.push_back(r); }
  // light: cold key from the storm side, burning rim from the gate
  S.hasSpot = true; S.spot.pos = V3(-13, 26, -17); S.spot.dir = norm(V3(0, 1, 5) - S.spot.pos); S.spot.col = V3(0.85f, 0.95f, 1.3f) * 1.15f; S.spot.cosIn = std::cos(0.5f); S.spot.cosOut = std::cos(0.62f); S.spot.range = 80;
  S.points.push_back({V3(4, 9, 24), V3(2.6f, 1.15f, 0.4f) * 1.6f, 0.006f});
  S.points.push_back({V3(0.5f, 7.4f, 16.4f), V3(1.8f, 1.0f, 0.4f) * 0.8f, 0.05f});
  S.points.push_back({V3(-3, 5.5f, -4.5f), V3(0.55f, 0.65f, 0.95f) * 0.7f, 0.02f});
  S.points.push_back({V3(1.5f, 6.0f, 7.5f), V3(0.6f, 0.65f, 0.9f) * 0.7f, 0.03f});
  S.hemiSky = V3(.17f, .17f, .25f); S.hemiGround = V3(.05f, .055f, .05f); S.fogCol = V3(.3f, .19f, .2f); S.fogDen = 0.011f; S.beamDen = 0; S.exposure = 0.92f; S.vignette = 0.65f;
}
// ---------------------------------------------------------------- inside the coffin, earth in section
void inside(Scene& S, float t) {
  auto& o = S.parts; V3 so = hex(0x5a3622), w = hex(0x8a3a1a); bool sect = t >= 29.9f, face = (t < 26.7f) || (t >= 28.3f && t < 29.9f);
  o.push_back(box(IN + V3(0, -.1f, 0), V3(3.3f, .1f, 2.15f), hex(0xc8b8b0), FABRIC));
  { Part pl = P(V3(.75f, .16f, 1.0f), .14f, T(IN + V3(-2.4f, .12f, 0)), hex(0xe8dcd8), FABRIC); o.push_back(pl); }
  o.push_back(box(IN + V3(0, 1.1f, -2.2f), V3(3.4f, 1.2f, .1f), w, WOOD)); if (!sect) o.push_back(box(IN + V3(0, 1.1f, 2.2f), V3(3.4f, 1.2f, .1f), w, WOOD));
  for (int s = -1; s <= 1; s += 2) o.push_back(box(IN + V3(s * 3.35f, 1.1f, 0), V3(.1f, 1.2f, 2.2f), w, WOOD));
  if (!face) {
    o.push_back(box(IN + V3(0, 2.4f, 0), V3(3.5f, .1f, 2.3f), hex(0xb8703c), WOOD));
    // nail marks: groups of four on the underside of the lid
    const float sx[5] = {-1.5f, -0.6f, -1.1f, 0.2f, -0.1f}, sz[5] = {-0.9f, -0.2f, 0.7f, -1.1f, 0.6f};
    for (int g = 0; g < 5; g++) for (int k = 0; k < 4; k++) { float L = .3f + .16f * hash1(g * 4 + k); o.push_back(P(V3(L, .012f, .028f), .005f, TR(IN + V3(sx[g] + .06f * k, 2.292f, sz[g] + k * .13f), rotY(.35f * (hash1(g * 3.f) - .5f) + .05f * k)), k % 3 == 1 ? hex(0x6a0c0c) : hex(0x2a1208))); }
  }
  if (sect) {   // cutaway
    o.push_back(box(IN + V3(0, -3.2f, 0), V3(12, 3.0f, 2.6f), so, SOIL)); for (int s = -1; s <= 1; s += 2) o.push_back(box(IN + V3(s * 8.0f, 2.6f, 0), V3(4.4f, 2.9f, 2.6f), so, SOIL));
    for (int s = -1; s <= 1; s += 2) o.push_back(box(IN + V3(s * 8.0f, 5.55f, 0), V3(4.4f, .12f, 2.7f), hex(0x3c8a3a), GRASS));
    for (int i = 0; i < 14; i++) o.push_back(P(V3(.15f + .2f * hash1(i), .12f + .12f * hash1(i * 2.f), .1f), .08f, T(IN + V3((i % 2 ? 1 : -1) * (4.3f + 3 * hash1(i * 3.f)), -2.5f + 7.5f * hash1(i * 5.f), 2.6f)), hex(0x8a7a6a), STONE));
    { Part k = box(IN + V3(0, 9, -9), V3(18, 12, .3f), V3(.5f, .22f, .14f), SKY, .01f, 2); k.col2 = V3(.1f, .09f, .2f); o.push_back(k); }
    o.push_back(box(IN + V3(0, 3.9f, -2.7f), V3(3.6f, 1.6f, .1f), so * .7f, SOIL));
    // soil: a rising heap and lumps in the air
    float fill = kf(t, {{30.2f, 0}, {30.7f, .35f}, {31.0f, .4f}, {31.6f, .8f}});
    if (fill > .02f) for (int i = 0; i < 9; i++) { float x = -3 + i * .75f; float h = fill * (1.0f - .05f * (x - .4f) * (x - .4f)); o.push_back(P(V3(.6f, std::max(.05f, h * .6f), 1.7f), .2f, T(IN + V3(x, 2.5f + h * .5f, 0)), so * (1.0f + .25f * hash1(i)), SOIL)); }
    for (int b = 0; b < 2; b++) for (int i = 0; i < 26; i++) { float a = t - (29.95f + b * .8f) - .35f * hash1(i * 3.f + b); if (a < 0) continue; float y = 9.5f - 9 * a * a - 3 * a; if (y < 2.7f) continue; o.push_back(P(V3(1, .8f, .9f) * (.12f + .2f * hash1(i * 7.f)), .06f, TR(IN + V3(.4f + (hash1(i * 5.f + b) - .5f) * 3.6f, y, (hash1(i * 9.f) - .5f) * 2), rotZ(a * 5 + i) * rotX(a * 3)), so * 1.3f, SOIL)); }
  }
  S.hemiSky = V3(.012f, .016f, .032f); S.hemiGround = V3(.01f, .01f, .02f); S.fogCol = V3(.002f, .003f, .008f); S.fogDen = 0.01f; S.exposure = 1.0f; S.vignette = 0.9f; S.beamDen = 0;
  if (sect) { S.hemiSky = V3(.07f, .06f, .09f); S.hemiGround = V3(.03f, .03f, .04f); S.points.push_back({IN + V3(-4, 9, 8), V3(1.1f, .6f, .4f) * .5f, .01f}); S.points.push_back({IN + V3(5, 4, 9), V3(.4f, .45f, .8f) * .35f, .01f}); }
}
void gait(Pose& p, float t, float amt, float sp) { float s = std::sin(t * sp) * amt; p.legLp = s; p.legRp = -s; }
void earPhone(Scene& S, const Built& b, const char* txt, float glow) { Xf x = b.head * TR(V3(.8f, -.12f, .12f), rotY(PI / 2 + 0.25f) * rotX(0.12f)); phone(S.parts, x, "", glow, .72f); (void)txt; }

Scene build(float t) {
  Scene S; float br = 0.02f * std::sin(t * 2.0f);
  if (t >= DARK - 0.1f && t < POV) {   // ------------------------------------------------ in the coffin
    inside(S, t);
    float lit = kf(t, {{23.0f, 0}, {23.12f, 1}}) * (0.82f + 0.18f * (std::sin(t * 9) > 0 ? 1.f : 0.f)) * (t > 31.3f ? 0.6f : 1.f);
    Look L = sonL; Pose p; Face& f = L.face; p.pos = IN + V3(2.75f, 0.52f, 0); p.yaw = PI / 2; p.pitch = -PI / 2;
    float pant = 0.5f + 0.5f * std::sin(t * 7.5f); p.lean = 0;
    p.headYaw = 0.16f * std::sin(t * 1.1f); p.headRoll = 0.05f * std::sin(t * 1.7f);
    f.eyeScale = 1.24f; f.browAngle = 0.95f; f.browRaise = 0.6f; f.mouthCurve = -0.8f; f.mouthOpen = 0.18f + 0.25f * pant; f.tremble = 1; f.gazeX = 0.8f * std::sin(t * 2.3f); f.gazeY = 0.4f * std::sin(t * 1.9f);
    if (t < 23.35f) { f.lidTop = 1 - prog(t, 23.12f, 23.3f); }
    if (t > 28.3f) { f.mouthOpen = std::max(0.08f, talk("L5", t) * 0.6f); f.gazeX = 0.2f; f.gazeY = 0.3f; f.eyeScale = 1.15f; f.browAngle = 1.0f; f.lidTop = 0.1f; }
    f.skin = mix3(sonL.face.skin, hex(0xc8c0d0), 0.35f); blinkFace(f, t, 2);
    float claw = (t > 26.7f && t < 28.3f) || t > 29.9f ? 1.f : 0.f;
    p.armLp = -1.0f - 0.5f * claw - 0.12f * claw * std::sin(t * 13); p.armLr = -0.35f + 0.15f * claw; p.armRp = -0.95f + 0.02f * std::sin(t * 6); p.armRr = -0.25f; p.legLp = 0.05f * std::sin(t * 5) * claw; if (t > 29.9f) { p.armLp = -0.55f; p.armLr = 0; }
    Built b = put(S, "son", L, p); if (t > 23.4f) tears(S.parts, b, t * .5f, .3f);
    // the phone lies on his chest side, its screen toward his face
    V3 pc = b.headPos + V3(1.35f, 0.62f, 0.75f); if (t >= 25.4f && t < 26.7f) pc = b.headPos + V3(1.3f, 1.25f, 0.1f);
    V3 n = norm(b.headPos + V3(0, 0.35f, 0) - pc); if (t >= 25.4f && t < 26.7f) n = norm(V3(-0.75f, 0.66f, 0)); else if (t > 29.9f) { pc = b.headPos + V3(1.25f, 0.55f, 0.9f); n = norm(V3(-0.6f, 0.1f, 0.8f)); } V3 up = norm(V3(0, 1, 0) - n * n.y), rt = cross(up, n); Xf px = {{rt, up, n}, pc};
    if (t >= 25.4f && t < 26.7f) phone(S.parts, px, std::fmod(t, .5f) < .3f || t > 26.2f ? "DAD||BATTERY|1%" : "DAD||BATTERY|", lit, 1.0f, V3(.9f, .1f, .12f));
    else phone(S.parts, px, "DAD|1%", lit, .8f);
    BUILT["phoneIn"].headPos = pc; BUILT["phoneIn"].head = px;
    V3 lp = b.headPos + V3(0.95f, 1.05f, 0.35f); if (t >= 26.7f && t < 28.3f) lp = IN + V3(-1.3f, 1.35f, 0.4f); if (t >= 29.9f) lp = b.headPos + V3(1.1f, .75f, 1.1f);
    S.points.push_back({lp, V3(0.6f, 1.0f, 1.9f) * (lit * (t >= 29.9f ? 2.6f : 1.25f)), t >= 29.9f ? 0.2f : 0.28f}); S.points.push_back({lp + V3(-1.4f, 0.2f, -1.4f), V3(0.5f, 0.2f, 0.9f) * (0.35f * lit), 0.3f});
    return S;
  }
  // ---------------------------------------------------------------------------------- the funeral
  cemetery(S, t); float top = coffinY(t);
  { // the one under the glass
    Look L = sonL; Pose p; p.pos = V3(2.62f, top - 1.22f, 0); p.yaw = PI / 2; p.pitch = -PI / 2; L.face.lidTop = 1; L.face.mouthCurve = -0.4f; L.face.skin = hex(0xd8c4c0); L.face.freckles = true;
    if (t < POV) { Scene tmp; Built b = put(tmp, "dead", L, p); for (size_t i = 0; i < tmp.parts.size(); i++) if (i == 2 || i >= 5) { Part q = tmp.parts[i]; if (i == 2) q.pattern = 4; S.parts.push_back(q); }
      float ring = t > GONE - .3f ? (std::fmod(t, .5f) < .3f ? 1.4f : .5f) : (t < 2.7f ? .5f : 0.f);
      if (t > 14) S.points.push_back({V3(GX + .6f, top + 1.6f, .3f), V3(.8f, .85f, 1.0f) * .26f, .12f});
      if (t > GONE - .3f) { phone(S.parts, TR(b.headPos + V3(.75f, .5f, -.35f), rotX(-PI / 2) * rotZ(0.4f)), "DAD", ring, .55f); S.points.push_back({V3(GX, top + .7f, 0), V3(.1f, .6f, 2.0f) * ring * 0.75f, .1f}); S.points.push_back({V3(GX, top - .4f, 0), V3(.08f, .5f, 2.0f) * ring * 0.8f, .3f}); } }
  }
  // ---- Owen beside his grave
  if (t < GONE + 0.9f) {
    Look L = sonL; Pose p; Face& f = L.face; p.pos = SONP; p.lean = br;
    float ear = kf(t, {{2.3f, 0}, {2.8f, 1}, {14.6f, 1}, {15.4f, 0}}), turn = kf(t, {{TURN, 0}, {TURN + 0.7f, 1}, {BACK - 0.5f, 1}, {BACK, 0}});
    p.yaw = PI + PI * turn; if (turn > 0 && turn < 1) gait(p, t, 0.3f, 12);
    p.armRp = mixf(-1.2f, -2.8f, ear); p.armRr = mixf(-0.42f, -0.3f, ear); p.armLp = -0.08f - 0.25f * prog(t, 7, 9);
    f.browAngle = 0.8f; f.mouthCurve = -0.6f; f.lidTop = 0.15f; f.browRaise = 0.2f;
    if (t < 2.6f) { p.headPitch = 0.3f; f.gazeY = -0.7f; f.eyeScale = 1.05f; }
    else if (t < 9.6f) { float q = kf(t, {{3.2f, 0}, {3.6f, 1}}); f.eyeScale = 1 + 0.2f * q; f.browRaise = 0.5f * q; f.mouthOpen = std::max(talk("L2", t) * 0.75f, t < 5.8f ? 0.12f * q : 0.f); p.headPitch = 0.08f + 0.05f * std::sin(t * 2.2f); p.headYaw = 0.1f * std::sin(t * 1.4f); f.gazeX = 0.5f * std::sin(t * 1.9f); f.tremble = 0.5f;
      if (t > 7.6f) f.eyeScale = kf(t, {{7.6f, 1.05f}, {8.6f, 1.05f}, {9.0f, 1.22f}}); }
    else if (t < BACK) { f.eyeScale = 1.22f; f.browRaise = 0.6f; f.mouthOpen = 0.2f; p.headYaw = kf(t, {{9.6f, 0}, {TURN, 0.8f}, {TURN + .7f, 0}}); }
    else { p.headPitch = kf(t, {{BACK, 0}, {14.1f, 0.35f}, {16.2f, 0.35f}, {16.7f, 0.38f}, {18.2f, 0.12f}}); f.eyeScale = 1.24f; f.browAngle = 1; f.browRaise = 0.6f; f.mouthOpen = 0.3f + 0.1f * std::sin(t * 5); f.gazeY = -0.5f; f.tremble = 0.8f;
      float look = kf(t, {{15.4f, 0}, {16.3f, 1}}); p.armRp = mixf(p.armRp, -1.45f + .04f * std::sin(t * 9), look); p.armLp = mixf(p.armLp, -1.4f + .04f * std::sin(t * 8 + 1), look); p.armRr = mixf(p.armRr, -0.38f, look); p.armLr = -0.38f * look; if (t > 16.3f) { f.gazeX = 0.8f * std::sin(t * 2.4f); } }
    blinkFace(f, t, 1);
    size_t n0 = S.parts.size(); Built b = put(S, "son", L, p);
    float arms = 1 - 0.72f * smooth(prog(t, FADEH, 17.6f)), body = 1 - 0.4f * smooth(prog(t, 17.3f, 18.5f)); if (t > 19) body = arms = 0.4f * (1 - prog(t, GONE + 0.1f, GONE + 0.9f));
    if (t > FADEH) for (size_t i = n0; i < S.parts.size(); i++) { bool arm = i == n0 + 3 || i == n0 + 4; S.parts[i].alpha = arm ? arms : body; S.parts[i].emis = V3(.1f, .16f, .26f) * (1 - S.parts[i].alpha); if (arm || body < .95f) S.parts[i].noShadow = true; }
    if (t < 1.7f || (t >= 16.4f && t < 17.6f)) { S.parts.resize(n0 + 5); S.parts[n0 + 2].alpha = 0; }   // through his own eyes
    if (t < 2.6f) { Xf x = TR(b.handR * V3(0, 0, 0) + V3(0.36f, 0.8f + 1.2f * ear, 0.0f), rotX(-0.62f) * rotZ(0.05f * std::sin(t * 40))); phone(S.parts, x, "DAD||", 1.0f, 1.0f); for (int k = -1; k <= 1; k += 2) { Part q = P(V3(.12f, .02f, .12f), .015f, x * TR(V3(k * .2f, -.42f + (k > 0 ? .05f * std::fabs(std::sin(t * 9)) : 0), .1f), rotX(PI / 2)), hex(0x101010)); q.shape = 1; q.emis = k > 0 ? V3(.1f, 1.5f, .3f) : V3(1.6f, .1f, .1f); S.parts.push_back(q); } S.points.push_back({x * V3(0, 0, 1.2f), V3(.3f, .8f, 1.5f) * .5f, .3f}); }
    else if (t < 15.2f) earPhone(S, b, "", .8f);
  }
  // ---- his father at the gate, held by everyone, under one red umbrella
  {
    Look L = dadL; Pose p; Face& f = L.face; p.pos = DADP; p.yaw = PI; p.lean = 0.06f + br; p.armRp = -2.75f; p.armRr = -0.3f; p.armLp = -0.5f; p.armLr = -0.2f; float sob = 0.05f * std::sin(t * 6.5f);
    p.headPitch = 0.1f + sob * .6f; p.headYaw = 0.05f * std::sin(t); f.browAngle = 1.0f; f.browRaise = 0.35f; f.lidTop = 0.28f; f.lidBot = 0.16f; f.mouthCurve = -0.9f; f.mouthOpen = std::max(talk("L1 L3 L4", t) * 0.8f, 0.06f); f.tremble = 0.4f; f.gazeY = -0.1f; blinkFace(f, t, 6);
    Built b = put(S, "dad", L, p); tears(S.parts, b, t, 0); earPhone(S, b, "", .6f);
    struct M { Look* l; const char* n; V3 d; float yaw; float al, ar; } ms[3] = {{&w1L, "w1", V3(-2.15f, 0, .65f), 0, -1.35f, -0.9f}, {&w2L, "w2", V3(2.15f, 0, .5f), 0, -0.9f, -1.35f}, {&manL, "man", V3(-0.2f, 0, 2.0f), 0, -0.4f, -2.2f}};
    float part = smooth(prog(t, 10.3f, 11.0f)); if (part < 1) { ms[0].d = mix3(V3(-1.0f, 0, -1.7f), ms[0].d, part); ms[1].d = mix3(V3(1.25f, 0, -1.5f), ms[1].d, part); }   // they hide him until Owen turns
    int k = 0; for (auto& m : ms) { Look Q = *m.l; Pose q; q.pos = DADP + m.d; q.yaw = yawTo(q.pos, DADP) + (k == 0 ? 0.35f : k == 1 ? -0.35f : 0); q.armLp = m.al; q.armRp = m.ar; q.armLr = q.armRr = -0.15f; q.headPitch = 0.2f; q.headYaw = 0.1f * std::sin(t * .9f + k); q.lean = 0.08f + br;
      Q.face.browAngle = 0.9f; Q.face.lidTop = 0.5f; Q.face.mouthCurve = -0.7f; blinkFace(Q.face, t, 8 + k); put(S, m.n, Q, q); k++; }
    umbrella(S.parts, DADP + V3(0.2f, 7.4f, 1.1f));
  }
  // ---- the gravedigger: never once looks at Owen
  {
    Look L = digL; Pose p; p.pos = DIGP; p.yaw = yawTo(DIGP, V3(-1, 0, -.5f)); p.armLp = -0.9f; p.armRp = -0.7f; p.armLr = -0.35f; p.headPitch = 0.28f + br; L.face.lidTop = 0.4f; L.face.mouthCurve = -0.3f; L.face.gazeY = -0.6f; p.lean = 0.08f + br;
    if (t >= POV) { p.pos = V3(-0.2f, 0, -2.9f); p.yaw = -0.25f; float th = std::fmod(std::max(0.f, t - POV) + .25f, .5f) / .5f; p.lean = 0.25f + .15f * std::sin(th * PI); p.armLp = p.armRp = -1.1f - .35f * std::sin(th * PI); p.armLr = p.armRr = -.3f; p.headPitch = 0.55f; L.face.browAngle = -0.1f; }
    blinkFace(L.face, t, 12); Built b = put(S, "dig", L, p);
    V3 h = (b.handL * V3(0, 0, 0) + b.handR * V3(0, 0, 0)) * .5f; V3 fw = fwdOf(b);
    if (t < POV) { V3 c = h + fw * .1f; S.parts.push_back(box(V3(c.x, 2.6f, c.z), V3(.08f, 2.2f, .08f), hex(0xb87838), WOOD)); S.parts.push_back(boxR(V3(c.x, .55f, c.z), V3(.42f, .55f, .06f), p.yaw, hex(0xa8b0b8), METAL)); }
    else { Xf x = TR(h, rotY(std::atan2(fw.x, fw.z)) * rotX(PI / 2 + .25f)); S.parts.push_back(P(V3(.07f, 1.5f, .07f), .03f, x * T(V3(0, -.3f, 0)), hex(0xb87838), WOOD)); S.parts.push_back(P(V3(.5f, .55f, .06f), .05f, x * T(V3(0, 1.5f, 0)), hex(0xa8b0b8), METAL)); }
  }
  if (t >= POV) {   // soil on the glass: three shovels and it is dark
    V3 so = hex(0x5a3622);
    for (int b = 0; b < 3; b++) for (int i = 0; i < 24; i++) {
      float tl = 31.95f + b * .5f + .1f * hash1(i * 3.f + b); float a = tl - t; V3 e(GX + (hash1(i * 5.f + b * 7) - .5f) * 2.0f, top + .06f + .06f * hash1(i + b), (hash1(i * 9.f + b * 3) - .5f) * 1.9f); if (a > .3f) continue; a = std::max(a, 0.f);
      V3 c = e + V3(.3f * a, 14 * a, -6 * a); S.parts.push_back(P(V3(1, .4f, .9f) * (.1f + .07f * b + .16f * hash1(i * 7.f + b)), .08f, TR(c, rotY(i) * rotZ(a * 9)), so * (.8f + .6f * hash1(i * 2.f)), SOIL)); }
    S.points.push_back({V3(GX + .5f, top - .7f, .3f), V3(.4f, .85f, 1.7f) * (1 - prog(t, 32.9f, 33.2f)) * .6f, .4f}); S.fade = 1 - prog(t, 33.0f, 33.35f) * .999f;
    S.points.push_back({V3(-.5f, 4.5f, .5f), V3(.7f, .75f, 1.0f) * .7f, .03f});
  }
  if (t >= 22.62f && t < DARK) S.fade = 0.001f;
  return S;
}
