// EP 4 — FIVE MINUTES. A shop whose walls are photos of the dead. Daniel buys five minutes with his mother; he is the one who lives in a frame.
#include "meta.hpp"
#include "lines.hpp"
#include "../episode.hpp"

// ---------------------------------------------------------------- photographs: flat pictures of toy people painted by the material hook
enum { PHOTO = 100 };
struct PhotoDef { Look L; bool full = false; V3 bg; float sepia = 0.45f; float glow = 0; float show = 1; };
std::vector<PhotoDef> PH;

inline V3 paintPerson(const Look& L, float x, float y, bool& hit) {   // x across, y up from the feet, in character units
  V3 c; hit = false;
  auto rr = [&](float cx, float cy, float hx, float hy, float r) { float qx = std::fabs(x - cx) - hx + r, qy = std::fabs(y - cy) - hy + r; return std::hypot(std::max(qx, 0.f), std::max(qy, 0.f)) + std::min(std::max(qx, qy), 0.f) - r; };
  auto shape = [&](float cx, float cy, float hx, float hy, float r, V3 col) { if (rr(cx, cy, hx, hy, r) < 0) { float e = std::fabs(x - cx) / hx; c = col * (1 - 0.35f * e * e * e) * (0.9f + 0.1f * (y - cy) / hy); hit = true; } };
  int hs = L.hairStyle;
  if (hs == H_LONG) shape(0, 4.32f, .88f, 1.05f, .2f, L.hair * 0.8f);
  if (hs == H_AFRO) shape(0, 5.05f, .95f, .62f, .5f, L.hair);
  if (hs == H_BUN) shape(0, 5.5f, .3f, .24f, .2f, L.hair);
  if (hs == H_PIGTAILS) for (int s = -1; s <= 1; s += 2) shape(s * .86f, 4.55f, .16f, .45f, .14f, L.hair);
  for (int s = -1; s <= 1; s += 2) {
    shape(s * .5f, 1.f, .48f, 1.f, .06f, y < .32f ? L.shoes : L.legs);
    shape(s * 1.5f, 2.95f, .48f, 1.f, .08f, y < 2.3f ? L.face.skin : L.top);
  }
  if (rr(0, 3, 1.f, 1.f, .06f) < 0) {
    Part p; p.kind = TORSO; p.col = L.top; p.col2 = L.top2; p.pattern = L.pattern; GB g{}; g.l = V3(x, y - 3, 1); g.n = V3(0, 0, 1); V3 em, n(0, 0, 1); float a = 0, b = 0; Scene dummy;
    c = materialColor(dummy, p, g, em, a, b, n) * (1 - 0.2f * std::pow(std::fabs(x), 4.f)); hit = true;
  }
  if (rr(0, 4.66f, .64f, .6f, .2f) < 0) {
    float ang = std::asin(clampf(x / .64f, -1, 1)); c = drawFace(L.face, ang / 1.25f, (y - 4.66f) / .6f * .92f, L.face.skin) * (1 - 0.3f * std::pow(std::fabs(x / .64f), 4.f)); hit = true;
  }
  if (L.beard == B_FULL) { shape(0, 4.06f, .56f, .22f, .14f, L.beardCol); for (int s = -1; s <= 1; s += 2) shape(s * .56f, 4.42f, .1f, .34f, .06f, L.beardCol); shape(0, 4.52f, .24f, .05f, .04f, L.beardCol); }
  if (L.beard == B_GOATEE) shape(0, 4.1f, .17f, .13f, .06f, L.beardCol);
  if (L.beard == B_MOUSTACHE) shape(0, 4.52f, .26f, .06f, .04f, L.beardCol);
  if (hs != H_NONE && hs != H_OLD && hs != H_AFRO) shape(0, 5.2f, .69f, .17f, .1f, L.hair);
  if (hs == H_SHORT || hs == H_SIDE || hs == H_BOBCUT) shape(.06f, 5.08f, .56f, .1f, .06f, L.hair);
  if (hs == H_LONG) for (int s = -1; s <= 1; s += 2) shape(s * .72f, 4.45f, .13f, .85f, .1f, L.hair);
  if (hs == H_BOBCUT) for (int s = -1; s <= 1; s += 2) shape(s * .72f, 4.78f, .12f, .46f, .1f, L.hair);
  if (hs == H_OLD) for (int s = -1; s <= 1; s += 2) shape(s * .68f, 4.8f, .1f, .24f, .08f, L.hair);
  if (hs == H_CURLY) for (int k = -2; k <= 2; k++) shape(k * .28f, 5.27f - .03f * k * k, .2f, .17f, .16f, L.hair);
  if (hs == H_SPIKY) for (int k = -2; k <= 2; k++) shape(k * .26f, 5.4f, .1f, .2f, .05f, L.hair);
  return c;
}
bool photoMat(const Scene&, const Part& pt, const GB& g, V3& out, V3& emis, float& spec, float&, V3&) {
  if (pt.kind != PHOTO) return false;
  const PhotoDef& D = PH[pt.tag]; float lx = g.l.x * pt.h.x, ly = g.l.y * pt.h.y;
  float d = std::hypot(g.l.x * 0.8f, g.l.y - 0.2f); V3 c = mix3(D.bg * 1.25f, D.bg * 0.25f, sstep(0.1f, 1.3f, d));
  bool hit; float k = D.full ? 1.1f : 1.9f / pt.h.y * 0.62f;   // character units per world unit
  float px = lx * k, py = D.full ? (ly + pt.h.y - 0.16f) * k : 4.3f + ly * k;
  if (D.full && py < 0.25f) c = D.bg * 0.55f;
  V3 q = paintPerson(D.L, px, py, hit); if (hit) c = mix3(c, q, D.show);
  float L = c.x * .3f + c.y * .55f + c.z * .15f; c = mix3(c, V3(1.25f, 0.95f, 0.62f) * L, D.sepia);
  if (std::fabs(g.l.x) > 0.93f || std::fabs(g.l.y) > 0.95f) c = hex(0xe8dcc0);   // white print border
  emis = c * 0.28f + V3(1.7f, 1.35f, 0.9f) * D.glow; spec = 0.04f; out = c * (1 - D.glow); return true;
}
void frame(Scene& S, V3 c, V3 h, int id, V3 wood = hex(0x3a2212), const char* plate = nullptr) {   // hung on the back wall, facing +z
  float b = 0.12f; auto& o = S.parts;
  o.push_back(box(c + V3(0, h.y + b, .06f), V3(h.x + 2 * b, b, .14f), wood)); o.push_back(box(c + V3(0, -h.y - b, .06f), V3(h.x + 2 * b, b, .14f), wood));
  for (int s = -1; s <= 1; s += 2) o.push_back(box(c + V3(s * (h.x + b), 0, .06f), V3(b, h.y, .14f), wood));
  Part p = P(V3(h.x, h.y, .04f), .01f, T(c + V3(0, 0, .03f)), V3(.05f, .04f, .03f), id >= 0 ? PHOTO : PLAIN, 2); p.tag = std::max(id, 0); o.push_back(p);
  if (plate) o.push_back(sign(c + V3(0, -h.y - b, .22f), V3(std::min(h.x * .8f, 1.1f), .17f, .02f), 0, hex(0xd8a840), hex(0x1a1008), plate));
}

// ---------------------------------------------------------------- places
const float WZ = -7.0f;                                         // the wall of the dead
const V3 SONF(-1.9f, 3.0f, WZ), EMPTYF(0.75f, 4.3f, WZ), MOMF(2.95f, 5.35f, WZ);
const V3 TOUCH(4.0f, 0, -5.25f), DOOR(-8.0f, 0, 1.0f), MOM1(-5.6f, 0, 1.0f), SON1(-4.5f, 0, 0.55f), SON2(-3.55f, 0, 1.0f), OWN0(6.2f, 0, 2.6f), OWN1(-2.35f, 0, -0.9f), MOM3(-4.7f, 0, 1.1f), MOM2(-3.75f, 0, -5.0f);
const float OPEN = 4.3f, ZERO = 16.25f, INTO = 19.4f, AGE0 = 21.4f, AGE1 = 22.9f;
Look sonL, momL, ownL;
int ID_SON, ID_MOM, ID_NEW;

Look mk(uint32_t skin, int hair, uint32_t hc, uint32_t top, uint32_t top2, int pat, bool fem = false, int beard = B_NONE, uint32_t bc = 0x2a1a10) {
  Look L; L.face.skin = hex(skin); L.hairStyle = hair; L.hair = hex(hc); L.top = hex(top); L.top2 = hex(top2); L.pattern = pat; L.face.female = fem; L.beard = beard; L.beardCol = hex(bc); L.face.mouthCurve = -0.35f; L.face.brow = hex(hc); return L;
}
void setup() {
  g_epMat = photoMat;
  // DANIEL: 30, warm brown skin, black curls, goatee, teal zip jacket with an orange stripe
  sonL = mk(0xb5764a, H_CURLY, 0x14100e, 0x0fa3a3, 0xff8a1e, 3, false, B_GOATEE, 0x14100e); sonL.legs = hex(0x2a2c4a); sonL.shoes = hex(0xf0ece4);
  // MOTHER: same brown skin, long black hair with a gold clip, magenta dress; pays with her years
  momL = mk(0xbd8056, H_LONG, 0x1c1216, 0xd0207a, 0x7a1050, 7, true); momL.legs = hex(0x7a1050); momL.shoes = hex(0xf0c040); momL.face.lipCol = hex(0xb01848); momL.hat = HAT_BAND; momL.hatCol = hex(0xffc830);
  // SHOPKEEPER: pale mint skin, purple bowler, emerald vest, white moustache, gold glasses
  ownL = mk(0xc4dcb4, H_OLD, 0xf2f2f2, 0x5a2a9a, 0x18a060, 1, false, B_MOUSTACHE, 0xf2f2f2); ownL.hat = HAT_FEDORA; ownL.hatCol = hex(0x4a1e86); ownL.hatCol2 = hex(0xffc030);
  ownL.face.glasses = true; ownL.face.glassCol = hex(0xb07a10); ownL.face.wrinkles = true; ownL.face.brow = hex(0xe8e8e8); ownL.legs = hex(0x2a2030);
  auto add = [&](Look L, uint32_t bg, bool full = false, float sep = 0.4f) { PhotoDef d; d.L = L; d.bg = hex(bg); d.full = full; d.sepia = sep; PH.push_back(d); return (int)PH.size() - 1; };
  add(mk(0xf0c8a0, H_OLD, 0xf0f0f0, 0x6a7a30, 0xf0e8d0, 1, false, B_FULL, 0xf0f0f0), 0x8a7a5a);
  add(mk(0x7a4a2e, H_AFRO, 0x1a1210, 0xf2a020, 0xffffff, 6, true), 0x5a7a8a);
  add(mk(0xf4d0b0, H_BOBCUT, 0xb03a1a, 0x2a8a4a, 0xffffff, 7, true), 0x8a6a7a);
  add(mk(0xd8a070, H_SPIKY, 0x2a1a10, 0xd03028, 0xffffff, 3), 0x5a6a4a);
  add(mk(0x8ac0e0, H_SHORT, 0x203a6a, 0xf0f0f0, 0x203a6a, 4, false, B_MOUSTACHE, 0x203a6a), 0x7a5a3a);
  add(mk(0xe8b090, H_BUN, 0x9a9aa4, 0x7a4aa0, 0xe0d0f0, 1, true), 0x4a6a6a);
  add(mk(0xf0d850, H_PIGTAILS, 0x8a3a10, 0x3070d0, 0xffffff, 2, true), 0x9a5a3a);
  add(mk(0x5a3420, H_BUZZ, 0x100c0a, 0xe05a20, 0xffe080, 2, false, B_FULL, 0x100c0a), 0x6a7a8a);
  add(mk(0xf2bca0, H_LONG, 0xe0b040, 0x3a5a3a, 0xc0d0a0, 5, true), 0x7a4a5a);
  add(mk(0xb0d890, H_SIDE, 0x3a4a1a, 0x7a2a2a, 0xffffff, 4), 0x4a4a7a);
  add(mk(0xc88a5a, H_PONY, 0x3a1a0a, 0xf060a0, 0xffffff, 6, true), 0x4a7a5a);
  ID_SON = add(sonL, 0x9a7a4a, true, 0.45f); ID_MOM = add(momL, 0x8a7058, false, 0.25f); ID_NEW = add(momL, 0x9a7a4a, false, 0.4f);
  PH[ID_NEW].show = 0;

  auto B = [](const char* n) { return BUILT[n]; };
  // ---- HOOK: the wall of faces, all of them watching the man who touches one
  shot(0, 1.75f, [=](float t) { float p = std::pow(prog(t, 0, 1.75f), 0.8f); return lookCam(lerpV(V3(0.6f, 4.3f, 6.7f), V3(0.9f, 4.4f, 5.2f), p), V3(1.0f, 4.45f, WZ), 67); });
  // L1: his face, from beside the photo
  shot(1.75f, OPEN, [=](float t) { Built s = B("son"); float p = prog(t, 1.75f, OPEN); return lookCam(lerpV(V3(2.2f, 6.4f, -9.8f), V3(2.4f, 6.3f, -9.3f), p), V3(3.05f, 5.25f, -7), 58); });
  // the door opens, she stands in the light
  shot(OPEN, 6.0f, [=](float t) { float p = prog(t, OPEN, 6.0f); return lookCam(lerpV(V3(1.6f, 4.6f, 2.6f), V3(0.2f, 4.3f, 2.2f), p), V3(-8, 4.5f, 1.0f), 58); });
  // he runs to her
  shot(6.0f, 7.4f, [=](float t) { float p = prog(t, 6.0f, 7.4f); return lookCam(lerpV(V3(2.2f, 5.6f, 6.4f), V3(1.0f, 5.2f, 5.8f), p), lerpV(V3(-3.6f, 3.4f, 0.4f), V3(-4.8f, 3.3f, 1.0f), p), 60); });
  // the embrace
  shot(7.4f, 8.7f, [=](float t) { float p = prog(t, 7.4f, 8.7f); return lookCam(lerpV(V3(-0.4f, 5.0f, 6.0f), V3(-0.9f, 4.9f, 5.4f), p), V3(-5.0f, 3.7f, 1.0f), 50); });
  // over his shoulder: she is reading her watch
  shot(8.7f, 10.1f, [=](float t) { float p = prog(t, 8.7f, 10.1f); return lookCam(lerpV(V3(-1.7f, 6.1f, 3.9f), V3(-2.1f, 6.0f, 3.6f), p), V3(-4.98f, 4.15f, 1.75f), 47); });
  // L2: she learns his face with her fingers
  shot(10.1f, 13.05f, [=](float t) { float p = prog(t, 10.1f, 13.05f); return lookCam(lerpV(V3(-1.9f, 5.3f, 4.5f), V3(-2.2f, 5.2f, 4.1f), p), V3(-5.0f, 4.15f, 1.0f), 46); });
  // L3
  shot(13.05f, 13.95f, [=](float t) { Built s = B("son"); float p = prog(t, 13.05f, 13.95f); return lookCam(s.headPos + V3(-mixf(3.1f, 2.8f, p), 0.25f, 2.2f), s.headPos - V3(0.2f, 0.35f, 0), 42); });
  // L4
  shot(13.95f, 15.2f, [=](float t) { Built m = B("mom"); float p = prog(t, 13.95f, 15.2f); return lookCam(m.headPos + V3(mixf(3.2f, 2.9f, p), 0.2f, 2.0f), m.headPos - V3(-0.2f, 0.35f, 0), 42); });
  // the countdown over the door hits zero
  shot(15.2f, 16.6f, [=](float t) { float p = prog(t, 15.2f, 16.6f); return lookCam(lerpV(V3(-0.6f, 4.4f, 2.6f), V3(-1.0f, 4.6f, 2.4f), p), V3(-7.6f, 5.6f, 1.0f), 54); });
  // he walks to a frame that is shining
  shot(16.6f, 18.3f, [=](float t) { float p = prog(t, 16.6f, 18.3f); return lookCam(lerpV(V3(-3.4f, 5.4f, 6.6f), V3(-3.2f, 5.0f, 5.6f), p), V3(-2.6f, 3.2f, WZ), 60); });
  // into it
  shot(18.3f, 19.75f, [=](float t) { float p = prog(t, 18.3f, 19.75f); return lookCam(lerpV(V3(2.2f, 4.6f, 1.6f), V3(1.6f, 4.4f, 0.8f), p), V3(-1.7f, 3.0f, WZ), 50); });
  // the photo is his
  shot(19.75f, 21.2f, [=](float t) { float p = prog(t, 19.75f, 21.2f); return lookCam(lerpV(V3(-1.7f, 3.7f, -0.3f), V3(-1.8f, 3.6f, -1.5f), p), V3(-1.9f, mixf(2.75f, 2.9f, p), WZ), 56); });
  // she pays: young to old in one breath
  shot(21.2f, 23.4f, [=](float t) { Built m = B("mom"); float p = prog(t, 21.2f, 23.4f); return faceCam(m, mixf(4.3f, 3.5f, p), 0.6f, 0.15f, 44, 0.6f); });
  // L5 the shopkeeper opens the ledger (two-shot, wide)
  shot(23.4f, 25.1f, [=](float t) { float p = prog(t, 23.4f, 25.1f); return lookCam(lerpV(V3(-3.7f, 5.8f, 5.9f), V3(-3.6f, 5.6f, 5.4f), p), V3(-3.0f, 3.6f, -0.6f), 58); });
  // the page: visit 47 (L6 begins)
  auto page = [=](float a, float b) { return [=](float t) { Built o = BUILT["ledger"]; float p = prog(t, a, b); return lookCam(o.headPos + V3(0, mixf(2.9f, 2.6f, p), 0) + o.head.m * V3(0, 0, 1) * 0.6f, o.headPos - V3(0, 0.1f, 0), 54); }; };
  shot(25.1f, 26.55f, page(25.1f, 26.55f));
  // L6
  shot(26.55f, 28.9f, [=](float t) { Built m = B("mom"); float p = prog(t, 26.55f, 28.9f); return faceCam(m, mixf(3.7f, 3.2f, p), -0.9f, 0.1f, 44, 0.55f); });
  // L7 him, then what they are both looking at
  shot(28.9f, 30.55f, [=](float t) { Built o = B("own"); float p = prog(t, 28.9f, 30.55f); return faceCam(o, mixf(4.0f, 3.6f, p), 1.0f, 0.3f, 50, 0.7f); });
  shot(30.55f, 32.45f, [=](float t) { float p = prog(t, 30.55f, 32.45f); return lookCam(lerpV(V3(-2.6f, 5.6f, 6.7f), V3(-2.6f, 5.3f, 6.1f), p), V3(-2.9f, 3.5f, -3.0f), 60); });
  // L8 him, then her page: time left
  shot(32.45f, 33.55f, [=](float t) { Built o = B("own"); float p = prog(t, 32.45f, 33.55f); return faceCam(o, mixf(3.2f, 2.9f, p), -0.8f, 0.1f, 46, 0.5f); });
  shot(33.55f, 34.9f, page(33.55f, 34.9f));
  // L9
  shot(34.9f, 37.0f, [=](float t) { Built m = B("mom"); float p = prog(t, 34.9f, 37.0f); return faceCam(m, mixf(3.4f, 2.8f, p), 0.7f, 0.05f, 42, 0.45f); });
  // her hand on his photo, the empty frame beside it fills
  shot(37.0f, END, [=](float t) { float p = prog(t, 37.0f, 39.6f); return lookCam(lerpV(V3(-0.9f, 4.9f, 3.2f), V3(-1.15f, 4.7f, 2.3f), p), V3(-1.65f, 3.8f, WZ), 60); });
}

// ---------------------------------------------------------------- the shop
void shop(Scene& S, float t) {
  RoomOpt R; R.floorKind = FLOOR; R.floor = hex(0x7a4422); R.wallKind = WALL; R.wallA = hex(0x1f5a4e); R.wallB = hex(0x1a4c44); R.ceil = hex(0x241810);
  R.door = 2; R.doorOff = DOOR.z; R.doorW = 3.4f; R.doorH = 6.6f;
  addRoom(S.parts, V3(0, 0, 0), 8, 7, 10.5f, R);
  auto& o = S.parts;
  bool inside = t >= 1.75f && t < OPEN;   // L1 is seen from inside her photograph: only the frame, no wall
  if (inside) {
    o.erase(std::remove_if(o.begin(), o.end(), [](const Part& p) { return p.kind == WALL && p.xf.t.z < WZ; }), o.end());
    for (int s = -1; s <= 1; s += 2) { o.push_back(box(MOMF + V3(0, s * 2.45f, -.1f), V3(4, 1.35f, .1f), hex(0x120c08))); o.push_back(box(MOMF + V3(s * 2.2f, 0, -.1f), V3(1.34f, 1.2f, .1f), hex(0x120c08)));
      o.push_back(box(MOMF + V3(0, s * 1.16f, 0), V3(1.05f, .1f, .2f), hex(0xd8982a))); o.push_back(box(MOMF + V3(s * .92f, 0, 0), V3(.1f, 1.1f, .2f), hex(0xd8982a))); }
    S.points.push_back({V3(2.6f, 6.6f, -7.2f), V3(1.7f, 1.25f, 0.8f) * 0.9f, 0.06f});
  }
  // the wall
  const float px[11] = {-6.7f, -4.6f, -5.7f, -4.5f, -1.0f, 1.05f, 5.0f, 6.9f, 3.1f, 5.6f, -2.9f}, py[11] = {5.6f, 7.4f, 8.9f, 4.6f, 7.7f, 6.85f, 7.7f, 5.6f, 8.0f, 5.0f, 7.9f};
  if (!inside) for (int i = 0; i < 11; i++) {
    float w = 0.72f + 0.14f * hash1(i * 3.3f); V3 c(px[i], py[i], WZ); PhotoDef& D = PH[i]; Face& f = D.L.face;
    f.lidTop = 0.12f; blinkFace(f, t, 20 + i * 3.1f);
    float tx = t < 6 ? TOUCH.x : t < 16.6f ? -5.f : -2.f; f.gazeX = clampf((tx - px[i]) * 0.4f, -1, 1) * 0.9f; f.gazeY = -0.5f; f.browAngle = 0.4f;   // the dead look at him
    frame(S, c, V3(w, w * 1.28f, 0), i, i % 3 == 0 ? hex(0x8a5a1a) : i % 3 == 1 ? hex(0x2a1a12) : hex(0x5a2a1a));
  }
  PhotoDef& Ds = PH[ID_SON]; Ds.L.face.lidTop = 0.1f; Ds.L.face.mouthCurve = -0.5f; Ds.L.face.browAngle = 0.3f;
  Ds.glow = kf(t, {{ZERO, 0}, {17.2f, 0.8f}, {19.0f, 1.0f}, {INTO, 1.3f}, {19.9f, 0.05f}, {20.4f, 0}});
  Ds.show = 1;
  if (!inside) frame(S, SONF, V3(1.3f, 2.72f, 0), ID_SON, hex(0xb07a20), "DANIEL 1994-2024");
  blinkFace(PH[ID_MOM].L.face, t, 4); if (!inside) frame(S, MOMF, V3(0.86f, 1.1f, 0), ID_MOM, hex(0xb07a20));
  PH[ID_NEW].show = kf(t, {{38.2f, 0}, {39.1f, 1}}); PH[ID_NEW].L.hair = hex(0xeeeeea); PH[ID_NEW].L.face.age = 1; PH[ID_NEW].L.face.brow = hex(0xe8e8e8); PH[ID_NEW].L.face.browAngle = 0.4f; PH[ID_NEW].L.face.skin = momL.face.skin;
  if (!inside) frame(S, EMPTYF, V3(0.86f, 1.1f, 0), ID_NEW, hex(0xb07a20), "RESERVED");
  // price list by the door: the clue to who pays
  if (!inside) o.push_back(sign(V3(-6.6f, 3.1f, WZ + .08f), V3(1.05f, .85f, .05f), 0, hex(0xf0e4c4), hex(0x7a1414), "5 MINUTES|THE LIVING|PAY IN YEARS"));
  // door leaf, the light behind it, the countdown above it
  float op = kf(t, {{OPEN, 0}, {OPEN + 0.8f, 1}, {ZERO + 0.1f, 1}, {ZERO + 0.9f, 0}});
  Xf hinge = TR(V3(-7.85f, 0, DOOR.z - 1.7f), rotY(-op * 1.7f)); { Part d = P(V3(.1f, 3.28f, 1.68f), .04f, hinge * T(V3(0, 3.3f, 1.7f)), hex(0x8a1e2e), WOOD); o.push_back(d); Part k = P(V3(.12f, .12f, .12f), .1f, hinge * T(V3(.2f, 3.2f, 3.0f)), hex(0xe8b030)); k.spec = .9f; o.push_back(k); }
  Part gl = box(V3(-10.2f, 4, DOOR.z), V3(.1f, 5, 5), hex(0xffffff)); gl.emis = V3(1.7f, 1.35f, 1.0f) * (0.15f + 1.0f * op); gl.noShadow = true; o.push_back(gl);
  for (int s = -1; s <= 1; s += 2) o.push_back(box(V3(-7.95f, 3.4f, DOOR.z + s * 1.85f), V3(.14f, 3.4f, .16f), hex(0xc8902a)));
  o.push_back(box(V3(-7.95f, 6.85f, DOOR.z), V3(.14f, .2f, 2.0f), hex(0xc8902a)));
  float left = t < OPEN + 0.6f ? 300 : t < 15.2f ? mixf(300, 4, (t - OPEN - 0.6f) / (15.2f - OPEN - 0.6f)) : std::max(0.f, std::ceil(3 - (t - 15.2f) / 0.35f)); char buf[16]; int sec = (int)left; std::snprintf(buf, 16, "%d:%02d", sec / 60, sec % 60);
  bool red = t > 14.5f && t < 21; float bl = red && t > ZERO ? (std::fmod(t, 0.4f) < 0.25f ? 1.f : 0.25f) : 1.f;
  Part cd = sign(V3(-7.75f, 8.0f, DOOR.z), V3(1.5f, .72f, .1f), PI / 2, hex(0x100a08), (red ? V3(2.2f, 0.12f, 0.08f) : V3(2.0f, 1.1f, 0.25f)) * bl, t > 23 ? "CLOSED" : buf, true, V3(.03f, .012f, .008f)); o.push_back(cd);
  // counter and lamp on the right
  o.push_back(box(V3(4.6f, 1.6f, 3.0f), V3(.7f, 1.6f, 2.6f), hex(0x6a3418), WOOD)); o.push_back(box(V3(4.6f, 3.28f, 3.0f), V3(.85f, .1f, 2.75f), hex(0x3a1c0c), WOOD));
  { Part l = P(V3(.42f, .3f, .42f), .12f, T(V3(4.6f, 4.5f, 1.2f)), hex(0xffa040)); l.shape = 1; l.emis = V3(1.5f, 0.8f, 0.3f); o.push_back(l); Part st = P(V3(.07f, .5f, .07f), .02f, T(V3(4.6f, 3.8f, 1.2f)), hex(0xc8902a)); st.shape = 1; o.push_back(st); }
  // hanging bulbs along the wall
  for (int i = -1; i <= 1; i++) { V3 b(i * 4.6f, 9.4f, -4.6f); o.push_back(box(b + V3(0, .75f, 0), V3(.02f, .6f, .02f), hex(0x101010))); Part l = P(V3(.16f, .2f, .16f), .14f, T(b), hex(0xffe0a0)); l.shape = 1; l.emis = V3(2.0f, 1.4f, 0.7f); l.noShadow = true; o.push_back(l); }
  { Part r = P(V3(3.2f, .03f, 2.4f), .02f, T(V3(-1.2f, .03f, -0.6f)), hex(0x8a1e3a), RUG); r.col2 = hex(0x2a2a5a); o.push_back(r); }
  // light
  S.hasSpot = true; S.spot.pos = V3(1.5f, 10.0f, 5.5f); S.spot.dir = norm(V3(0.2f, 3.6f, WZ) - S.spot.pos); S.spot.col = V3(1.5f, 1.12f, 0.7f) * 1.25f; S.spot.cosIn = std::cos(0.62f); S.spot.cosOut = std::cos(0.95f);
  S.points.push_back({V3(-6.9f, 4.6f, DOOR.z), V3(2.2f, 1.6f, 1.15f) * (1.2f * op), 0.09f});
  S.points.push_back({V3(-1.5f, 7.6f, 4.2f), V3(1.2f, 0.85f, 0.6f) * 0.75f, 0.03f});
  S.points.push_back({V3(4.4f, 5.4f, 1.2f), V3(1.5f, 0.8f, 0.35f) * 0.6f, 0.05f});
  S.points.push_back({V3(-1.9f, 3.6f, WZ + 1.4f), V3(2.0f, 1.55f, 1.0f) * Ds.glow * 1.1f, 0.1f});
  if (red) S.points.push_back({V3(-6.8f, 7.6f, DOOR.z), V3(2.0f, 0.15f, 0.1f) * bl * 0.6f, 0.1f});
  S.points.push_back({V3(-3, 5, 5.5f), V3(0.35f, 0.5f, 0.75f) * 0.5f, 0.04f});   // cool fill
  if (t > 21) S.points.push_back({V3(-1.2f, 5.4f, -0.6f), V3(1.3f, 0.95f, 0.68f) * 0.9f, 0.06f});
  S.hemiSky = V3(.1f, .09f, .08f); S.hemiGround = V3(.045f, .03f, .02f); S.fogCol = V3(.02f, .014f, .008f); S.fogDen = 0.006f; S.beamDen = 0.07f; S.exposure = 0.95f; S.vignette = 0.7f;
}
void gait(Pose& p, float t, float amt = 0.55f, float sp = 11) { float s = std::sin(t * sp) * amt; p.legLp = s; p.legRp = -s; p.armLp = -s * .8f; p.armRp = s * .8f; }

Scene build(float t) {
  Scene S; shop(S, t); float br = 0.02f * std::sin(t * 1.9f);
  const V3 FRONT(-2.0f, 0, -4.2f), INF(-1.9f, 0.3f, WZ + 0.35f);
  // ---------------------------------------------------------------- Daniel
  if (t < INTO + 0.05f) {
    Look L = sonL; Pose p; Face& f = L.face; p.lean = br;
    if (t < 5.6f) {
      p.pos = TOUCH; float turn = smooth(prog(t, 4.7f, 5.4f)); p.yaw = PI + turn * (yawTo(TOUCH, MOM1) + 2 * PI - PI - 0.f);
      float touch = kf(t, {{0, 0.75f}, {0.7f, 1}, {4.1f, 1}, {4.7f, 0}}); p.armRp = -2.15f * touch; p.armRr = -0.26f * touch; p.armLp = -0.08f;
      p.headYaw = 0.35f * touch + 0.05f * std::sin(t * 1.3f); p.headPitch = -0.2f * touch;
      f.browAngle = 0.95f; f.browRaise = 0.3f; f.mouthCurve = -0.7f; f.gazeX = 0.35f; f.gazeY = 0.4f; f.lidTop = 0.12f; f.tremble = 0.3f;
    } else if (t < 7.5f) {
      float k = smooth(prog(t, 5.6f, 7.3f)); V3 mid(0.0f, 0, -0.6f); p.pos = k < .5f ? mix3(TOUCH, mid, k * 2) : mix3(mid, SON1, k * 2 - 1); p.yaw = yawTo(k < .5f ? TOUCH : mid, k < .5f ? mid : SON1);
      gait(p, t, 0.75f, 14); f.browAngle = 0.9f; f.eyeScale = 1.06f; f.mouthOpen = 0.35f; f.mouthCurve = -0.4f;
      float h = kf(t, {{6.8f, 0}, {7.3f, 1}}); p.armLp = mixf(p.armLp, -1.25f, h); p.armRp = mixf(p.armRp, -1.25f, h);
    } else if (t < 16.7f) {
      float sep = kf(t, {{9.9f, 0}, {10.4f, 1}}); p.pos = mix3(SON1, SON2, sep); p.yaw = -PI / 2; float hug = 1 - sep;
      p.armLp = -1.2f * hug - 0.35f * sep; p.armRp = -1.05f * hug - 0.3f * sep; p.armLr = p.armRr = -0.32f * hug;
      p.headPitch = 0.22f * hug + br * 2; p.headRoll = -0.12f * hug; p.headYaw = 0.15f * hug;
      f.lidTop = hug > .5f ? 0.8f : 0.12f; f.browAngle = 0.8f; f.mouthCurve = -0.4f; f.browRaise = 0.2f; f.gazeY = 0.05f;
      if (t > 13.0f) { float q = kf(t, {{13.0f, 0}, {13.3f, 1}}); f.browAngle = mixf(0.8f, 0.35f, q); f.browRaise = 0.55f * q; p.headRoll = 0.13f * q; f.eyeScale = 1 + 0.07f * q; f.mouthCurve = -0.5f; f.mouthOpen = talk("L3", t) * 0.8f; }
      if (t > ZERO - 0.1f) { float q = prog(t, ZERO - 0.1f, ZERO + 0.3f); f.lidTop = mixf(0.12f, 0.45f, q); f.browAngle = 0; f.mouthCurve = -0.15f; f.eyeScale = 1; f.browRaise = 0; p.headRoll = 0; p.armLp = p.armRp = -0.1f; p.yaw = -PI / 2 - 0.9f * smooth(prog(t, ZERO + 0.1f, 16.7f)); }
    } else {   // empty-eyed, back to his frame
      float k = prog(t, 16.7f, 18.4f), k2 = prog(t, 18.5f, INTO); p.pos = k < 1 ? mix3(SON2, FRONT, k) : mix3(FRONT, INF, smooth(k2)); p.yaw = k < 1 ? yawTo(SON2, FRONT) : PI;
      if (k > .85f && k < 1) p.yaw = mixf(yawTo(SON2, FRONT), PI, (k - .85f) / .15f);
      gait(p, t, 0.42f, 9); p.armLp *= .4f; p.armRp *= .4f; f.lidTop = 0.45f; f.mouthCurve = -0.15f;
    }
    blinkFace(f, t, 1);
    if (t >= 18.9f) { size_t n0 = S.parts.size(); put(S, "son", L, p); float a = 1 - prog(t, 19.05f, INTO); for (size_t i = n0; i < S.parts.size(); i++) { S.parts[i].alpha = a; S.parts[i].emis = V3(1.4f, 1.1f, .7f) * (1 - a); } }
    else put(S, "son", L, p);
  }
  // ---------------------------------------------------------------- his mother
  if (t > OPEN - 0.05f) {
    float age = smooth(prog(t, AGE0, AGE1)); Look L = momL; Pose p; Face& f = L.face;
    L.hair = mix3(momL.hair, hex(0xf0f0ec), age); f.age = age; f.brow = mix3(hex(0x1c1216), hex(0xe8e8e8), age); f.lipCol = mix3(momL.face.lipCol, hex(0x9a5a56), age); f.skin = mix3(momL.face.skin, hex(0xc09a7c), age);
    L.top = mix3(momL.top, hex(0xa8487a), age); L.top2 = mix3(momL.top2, hex(0x5a2848), age); L.legs = L.top2;
    float sh = age * 0.02f * std::sin(t * 23);
    p.lean = br + 0.2f * age; p.scale = 1 - 0.05f * age;
    if (t < 7.0f) { float k = smooth(prog(t, OPEN + 0.3f, 5.9f)); p.pos = mix3(V3(-9.2f, 0, 1.0f), MOM1, k); p.yaw = PI / 2; if (k > 0 && k < 1) gait(p, t, 0.35f, 8); f.browAngle = 0.7f; f.browRaise = 0.4f; f.mouthCurve = -0.3f; f.lidTop = 0.15f; }
    else { p.pos = MOM1; p.yaw = PI / 2; }
    p.pos.z += kf(t, {{6.2f, 0}, {7.0f, 0.5f}, {9.9f, 0.5f}, {10.4f, 0}});
    if (t > 23.4f) p.pos = MOM3;
    float open = kf(t, {{5.9f, 0}, {6.5f, 1}, {7.2f, 1}}), hug = kf(t, {{6.9f, 0}, {7.4f, 1}, {9.9f, 1}, {10.4f, 0}}), watch = kf(t, {{8.6f, 0}, {9.0f, 1}, {9.85f, 1}, {10.2f, 0}}), cheek = kf(t, {{10.2f, 0}, {10.7f, 1}, {14.0f, 1}, {14.4f, 0}});
    if (t > 5.9f && t < 16.7f) {
      float a = std::max(open * (t < 7.2f), hug);
      p.armLp = -1.55f * a; p.armRp = -1.62f * a; p.armLr = p.armRr = (t < 7 ? 0.25f : mixf(0.25f, -0.3f, prog(t, 7.0f, 7.4f))) * a;
      p.headRoll = 0.14f * hug * (1 - watch); p.headYaw = -0.2f * hug * (1 - watch); f.lidTop = mixf(0.15f, 0.7f, hug * (1 - watch)); f.browAngle = 0.75f; f.mouthCurve = -0.45f; f.browRaise = 0.25f;
      // clue: her own wrist, over his shoulder (local -x arm is on the camera side)
      if (watch > 0) { p.armLp = mixf(p.armLp, -1.5f, watch); p.armLr = mixf(p.armLr, -0.3f, watch); p.headYaw = -0.4f * watch; p.headPitch = 0.2f * watch; f.gazeX = -0.9f * watch; f.gazeY = -0.4f * watch; f.lidTop = mixf(f.lidTop, 0.2f, watch); f.browAngle = 0.9f; }
      if (cheek > 0) { p.armRp = mixf(p.armRp, -1.98f + 0.07f * std::sin(t * 2.6f), cheek); p.armRr = mixf(p.armRr, -0.4f + 0.05f * std::sin(t * 1.9f), cheek); p.armLp = mixf(p.armLp, -0.35f, cheek); p.headPitch = 0.04f; p.headRoll = 0.07f * std::sin(t * 0.9f); f.gazeY = 0.25f * std::sin(t * 1.7f); f.gazeX = 0.3f * std::sin(t * 1.3f); }
      f.mouthOpen = talk("L2 L4", t) * 0.75f;
      if (t > 13.7f) { float q = kf(t, {{13.7f, 0}, {14.1f, 1}, {15.0f, 1}, {15.4f, 0}}); p.headYaw = -0.32f * q; p.headPitch = 0.16f * q; f.gazeX = -0.7f * q; f.gazeY = -0.7f * q; f.lidTop = mixf(0.15f, 0.42f, q); f.browAngle = 1.0f; f.mouthCurve = -0.7f; }
    }
    if (t >= 16.6f && t < 37.0f) {
      float lookWall = kf(t, {{16.6f, 0}, {17.1f, 1}, {21.0f, 1}, {21.2f, 0.0f}}), turnO = smooth(prog(t, 23.1f, 23.6f)); 
      float yw = yawTo(MOM1, V3(-2, 0, WZ)), yo = yawTo(MOM3, OWN1);
      p.yaw = t < 21.2f ? mixf(PI / 2, yw, lookWall) : mixf(1.5f, yo, turnO);
      f.browAngle = 1.0f; f.mouthCurve = -0.8f; f.browRaise = 0.2f; f.lidTop = 0.2f; p.armLp = -0.12f; p.armRp = -0.15f;
      if (t >= AGE0 - 0.2f) { float hands = kf(t, {{21.3f, 0}, {21.8f, 1}, {22.9f, 1}, {23.4f, 0}}); p.armLp = -0.1f - 0.9f * hands; p.armRp = -0.1f - 0.9f * hands; p.armLr = p.armRr = -0.2f * hands; p.headPitch = kf(t, {{21.3f, 0.0f}, {21.7f, 0.12f}, {22.7f, 0.12f}, {23.2f, 0.02f}}); f.eyeScale = 1; f.lidTop = kf(t, {{21.4f, 0.2f}, {21.7f, 0.95f}, {21.95f, 0.95f}, {22.3f, 0.28f}}); f.tremble = 0.5f * age; f.mouthOpen = 0.2f * hands; }
      if (t > 23.4f) { p.headPitch = 0.03f; f.lidTop = 0.3f; f.mouthOpen = talk("L6 L9", t) * 0.7f; p.armRp = -0.35f - 0.1f * std::sin(t * 1.4f); p.armLp = -0.3f;
        float toWall = kf(t, {{27.0f, 0}, {27.5f, 0.55f}, {28.6f, 0.5f}, {29.0f, 0}, {30.4f, 0}, {30.8f, 1}, {32.2f, 1}, {32.6f, 0}, {35.6f, 0}, {36.1f, 0.6f}}); p.headYaw = 0.75f * toWall; f.gazeX = 0.7f * toWall; if (t > 34.9f) { f.browAngle = 0.6f; f.mouthCurve = -0.5f; f.lidTop = 0.22f; } }
      if (age > 0.5f) { p.headRoll = 0.03f * std::sin(t * 2.1f) + sh * .4f; }
    }
    if (t >= 37.0f) { p.pos = MOM2; p.yaw = PI - 0.25f; p.armLp = -kf(t, {{37.0f, 0.7f}, {37.7f, 1.5f}}); p.armLr = 0.12f; p.armRp = -0.1f; p.headYaw = -0.35f; p.headPitch = 0.0f; f.browAngle = 1; f.mouthCurve = -0.5f; f.lidTop = 0.3f; }
    p.armLp += sh; p.armRp -= sh; blinkFace(f, t, 7);
    Scene tmp; bool hide = (t >= 25.1f && t < 26.55f) || (t >= 28.9f && t < 30.55f) || (t >= 32.45f && t < 34.9f);   // singles: the other one steps out of the lens
    Scene& SM = hide ? tmp : S; Built m = put(SM, "mom", L, p);
    // her watch
    { Xf w = m.handL * T(V3(0, .52f, 0)); SM.parts.push_back(P(V3(.54f, .09f, .54f), .03f, w, hex(0xffc830)));
      Part d = P(V3(.46f, .27f, .05f), .03f, w * T(V3(0, 0, .57f)), hex(0x101010), SCREEN, 2); d.text = "LATE"; float l = std::max(0.f, mixf(300, 4, (t - OPEN - 0.6f) / (15.2f - OPEN - 0.6f))); char b2[12]; std::snprintf(b2, 12, "%d:%02d", (int)l / 60, (int)l % 60); d.text = b2; d.textCol = V3(2, .5f, .2f); d.emis = V3(.05f, .02f, .01f); SM.parts.push_back(d); }
  }
  // ---------------------------------------------------------------- the shopkeeper and his ledger
  {
    Look L = ownL; Pose p; Face& f = L.face; bool here = t > 23.0f && t < 37.0f; p.pos = here ? OWN1 : OWN0; p.yaw = here ? yawTo(OWN1, MOM3) : yawTo(OWN0, V3(-3, 0, 0)); p.lean = br;
    f.lidTop = 0.32f; f.browAngle = 0.1f; f.mouthCurve = -0.35f;
    float hold = here ? kf(t, {{23.2f, 0.7f}, {23.8f, 1}, {35.2f, 1}, {36.0f, 0.4f}}) : 0; p.armLp = p.armRp = -1.12f * hold - 0.05f; p.armLr = p.armRr = -0.3f * hold;
    float rd = kf(t, {{23.6f, 1}, {24.0f, 0}, {25.0f, 0}, {25.2f, 1}, {28.6f, 1}, {29.0f, 0}, {32.2f, 0.0f}, {33.4f, 1}, {34.7f, 1}, {35.0f, 0}}); p.headPitch = 0.3f * rd - 0.02f; f.gazeY = -0.6f * rd; 
    p.headYaw = kf(t, {{30.4f, 0}, {30.8f, 0.6f}, {32.2f, 0.6f}, {32.5f, 0}}); p.headRoll = 0.05f * std::sin(t * 0.8f);
    if (t > 29) { f.browAngle = 0.45f; f.browRaise = 0.25f; } if (t > 32.4f) { f.browAngle = 0.7f; f.mouthCurve = -0.55f; f.lidTop = 0.38f; }
    f.mouthOpen = talk("L5 L7 L8", t) * 0.7f; blinkFace(f, t, 11);
    Scene tmp; bool hide = (t >= 26.55f && t < 28.9f) || (t >= 34.9f && t < 37.0f); Scene& SO = hide ? tmp : S; size_t n0 = SO.parts.size(); Built b = put(SO, "own", L, p);
    if ((t >= 25.1f && t < 26.55f) || (t >= 33.55f && t < 34.9f)) SO.parts.resize(n0 + 5);   // the page insert is seen through his eyes
    if (here) {
      V3 mid = (b.handL * V3(0, 0, 0) + b.handR * V3(0, 0, 0)) * 0.5f + V3(0, 0.42f, 0); V3 fw = fwdOf(b); Xf bk = TR(mid + fw * 0.15f, rotY(std::atan2(fw.x, fw.z) + PI) * rotX(-1.0f));   // the page looks up at the reader
      Xf rd2 = bk; SO.parts.push_back(P(V3(.98f, 1.24f, .06f), .03f, rd2, hex(0x8a1e2e)));
      Part pg = P(V3(.88f, 1.12f, .03f), .01f, rd2 * T(V3(0, 0, .07f)), hex(0xd8c8a4), SIGN, 2); pg.spec = 0.02f; pg.textCol = hex(0x7a0c0c);
      pg.text = t < 30 ? "DANIEL|DECEASED|VISIT 47|||" : "MOTHER|LIVING|4 MIN|LEFT|"; SO.parts.push_back(pg);
      BUILT["ledger"].headPos = rd2 * V3(0, 0, .07f); BUILT["ledger"].head = rd2;
    }
  }
  return S;
}
