// EP 6 — VERIFY YOU ARE HUMAN. A captcha asks for humans; his mother's face is one of the squares. Every human is WRONG, nobody is right.
// Then his own face becomes square ten: NOT HUMAN. His mother puts down a seventh cold cup, opens the back of his head: MY SON, VERSION 7.
#include "meta.hpp"
#include "lines.hpp"
#include "../episode.hpp"

// Leo sits at the origin facing +z (the monitor). Cups on the +x side, mouse on the -x side, door in the +x wall.
const V3 MON(0, 4.85f, 3.05f); const float DESK = 2.78f;
const V3 M_DOOR(9.6f, 0, -3.4f), M_AT(3.7f, 0, -0.75f), M_BACK(1.5f, 0, -2.8f);
const float SEL1 = 2.2f, WR1 = 5.4f, SEL2 = 6.6f, WR2 = 8.0f, OK = 11.8f, CAMON = 13.5f, SELF = 13.9f, NOTH = 15.6f, DOOR = 17.4f, HATCH = 30.9f, PRESS = 33.5f;
Look leoL, momL;
struct Tile { Look L; V3 bg; };
std::vector<Tile> TILES; Look LEOLIVE;

// ---------------------------------------------------------------- the monitor picture
V3 over(V3 a, V3 b, float k) { return mix3(a, b, clampf(k)); }
float bx(float x, float y, float cx, float cy, float hx, float hy, float aa = 0.012f) { return (1 - sstep(-aa, aa, std::fabs(x - cx) - hx)) * (1 - sstep(-aa, aa, std::fabs(y - cy) - hy)); }
float txt(const char* s, float x, float y, float cx, float cy, float hx, float hy) {
  float u = (x - cx + hx) / (2 * hx), v = (y - cy + hy) / (2 * hy); if (u < 0 || u > 1 || v < 0 || v > 1) return 0; return textMask(s, u, v, hx / hy, 0.0f);
}
V3 portrait(const Look& L, V3 bg, float x, float y) {   // x, y in -1..1 inside the tile
  V3 c = bg * (0.8f + 0.2f * y);
  int hs = L.hairStyle;
  if (hs == H_LONG) c = over(c, L.hair, bx(x, y, 0, -0.05f, .66f, .62f, .03f));
  if (hs == H_BOBCUT) c = over(c, L.hair, bx(x, y, 0, 0.2f, .64f, .42f, .03f));
  if (hs == H_AFRO || hs == H_CURLY) c = over(c, L.hair, 1 - sstep(.0f, .03f, std::hypot(x, (y - .38f) * 1.1f) - .66f));
  if (hs == H_BUN) c = over(c, L.hair, 1 - sstep(.0f, .03f, std::hypot(x, y - .82f) - .2f));
  c = over(c, L.top, bx(x, y, 0, -0.95f, .86f, .38f, .02f)); c = over(c, L.top2, bx(x, y, 0, -0.95f, .1f, .38f, .02f));
  // head: rounded block
  float qx = std::fabs(x) - .34f, qy = std::fabs(y - .03f) - .4f; float d = std::hypot(std::max(qx, 0.f), std::max(qy, 0.f)) + std::min(std::max(qx, qy), 0.f) - .15f;
  float u = x / .5f * .74f, v = (y - .03f) / .55f * .72f;
  c = over(c, drawFace(L.face, u, v, L.face.skin), 1 - sstep(-.01f, .015f, d));
  if (L.beard == B_FULL) c = over(c, L.beardCol, std::max(bx(x, y, 0, -.47f, .46f, .13f, .02f), bx(std::fabs(x), y, .45f, -.25f, .07f, .24f, .02f)));
  if (L.beard == B_MOUSTACHE || L.beard == B_FULL) c = over(c, L.beardCol, bx(x, y, 0, -.2f, .22f, .05f, .015f));
  if (hs != H_NONE && hs != H_OLD) c = over(c, L.hair, bx(x, y, 0, .52f, .53f, hs == H_BUZZ ? .06f : .13f, .025f));
  if (hs == H_SPIKY) for (int k = -2; k <= 2; k++) c = over(c, L.hair, bx(x + .06f * k * (y - .6f), y, k * .2f, .7f, .08f, .12f, .02f));
  if (hs == H_OLD) c = over(c, L.hair, bx(std::fabs(x), y, .5f, .1f, .07f, .24f, .03f));
  if (hs == H_SIDE) c = over(c, L.hair, bx(x, y + x * .25f, .05f, .42f, .46f, .08f, .025f));
  if (hs == H_LONG || hs == H_BOBCUT) c = over(c, L.hair, bx(std::fabs(x), y, .56f, hs == H_LONG ? -.05f : .1f, .08f, hs == H_LONG ? .5f : .36f, .02f));
  return c;
}
V3 tileC(int i) { return V3((i % 3 - 1) * .6f, .42f - (i / 3) * .5f, 0); }
int picked(float t) { if (t < SEL1) return 0; if (t < WR1 + 1.0f) return std::min(9, 1 + (int)((t - SEL1) / 0.3f)); if (t < SEL2) return 0; if (t < WR2 + 1.0f) return std::min(9, 1 + (int)((t - SEL2) / 0.13f)); return 0; }
V3 monitorPic(float x, float y, float t) {   // x -1..1 (screen right), y -1..1
  const V3 W = hex(0xf2f5f8), BL = hex(0x1a6ad0), DK = hex(0x16202a), RD = hex(0xd8142a), GR = hex(0x18a850);
  V3 c = W; const float ASP = 1.3f / 1.62f;
  if (t > PRESS + 0.2f) {   // reset
    c = hex(0x04120c) * (0.8f + 0.2f * std::sin(y * 200)); V3 g = hex(0x50ffa0);
    if (t < PRESS + 0.45f) return hex(0xffffff) * 0.6f;
    if (t < PRESS + 1.35f) return over(c, g, txt("SON V7|DELETED", x, y, 0, .35f, .82f, .24f));
    c = over(c, g, txt("LOADING|SON V8", x, y, 0, .45f, .84f, .27f)); float p = prog(t, PRESS + 1.35f, PRESS + 2.8f);
    c = over(c, g * .25f, bx(x, y, 0, -.02f, .8f, .08f)); c = over(c, g, bx(x, y, -.8f + .8f * p, -.02f, .8f * p, .06f));
    return c;
  }
  if (t > SELF) {
    c = hex(0x10161e); bool no = t > NOTH; float in = smooth(prog(t, SELF, SELF + .35f)); bool sel = t > NOTH - .3f;
    c = over(c, no ? RD : BL, bx(x, y, 0, .84f, 1, .16f)); c = over(c, W, txt("NOW VERIFY|YOURSELF", x, y, 0, .84f, .8f, .12f));
    float s = mixf(.3f, .78f, in), sy = s * ASP; float px = x / s, py = (y - .02f) / sy;
    if (std::fabs(px) < 1.04f && std::fabs(py) < 1.04f) c = no ? RD : sel ? BL : hex(0xffc020);
    if (std::fabs(px) < .97f && std::fabs(py) < .97f) { c = portrait(LEOLIVE, hex(0x4a6a86), px, py); if (no) c = c * V3(1.f, .55f, .55f);
      c = over(c, DK, bx(px, py, -.76f, .8f, .2f, .14f)); c = over(c, hex(0xffc020), txt("10", px, py, -.76f, .8f, .14f, .1f)); }
    if (sel && !no) { c = over(c, BL, 1 - sstep(.0f, .02f, std::hypot(x - .6f, (y + .5f) / ASP) - .16f)); c = over(c, W, 1 - sstep(.02f, .035f, std::min(sdSeg(x, y / ASP, .53f, -.62f, .59f, -.68f), sdSeg(x, y / ASP, .59f, -.68f, .69f, -.55f)))); }
    if (no) { float d = std::min(sdSeg(x, y / ASP, -.5f, -.45f, .5f, .55f), sdSeg(x, y / ASP, -.5f, .55f, .5f, -.45f)); c = over(c, RD, 1 - sstep(.06f, .075f, d)); }
    c = over(c, no ? RD : hex(0x2a3440), bx(x, y, 0, -.86f, .9f, .1f)); c = over(c, W, txt(no ? "NOT HUMAN" : "SQUARE 10", x, y, 0, -.86f, .74f, .065f));
    return c;
  }
  if (t > OK && t < SELF) {
    c = W; c = over(c, GR, 1 - sstep(0, .012f, std::hypot(x, (y - .3f) / ASP) - .52f)); c = over(c, W, 1 - sstep(.05f, .065f, std::min(sdSeg(x, (y - .3f) / ASP, -.24f, .0f, -.05f, -.2f), sdSeg(x, (y - .3f) / ASP, -.05f, -.2f, .28f, .2f))));
    c = over(c, GR, txt("CORRECT", x, y, 0, -.38f, .8f, .12f)); c = over(c, DK, txt("HUMANS FOUND: 0", x, y, 0, -.72f, .84f, .08f)); return c;
  }
  // the grid
  c = over(c, BL, bx(x, y, 0, .84f, 1, .16f)); c = over(c, W, txt("SELECT ALL|HUMANS", x, y, 0, .84f, .8f, .12f));
  int np = picked(t);
  for (int i = 0; i < 9; i++) {
    V3 q = tileC(i); bool sel = i < np; float s = sel ? .245f : .28f, sy = sel ? .205f : .235f;
    float px = (x - q.x) / s, py = (y - q.y) / sy;
    if (std::fabs(x - q.x) < .285f && std::fabs(y - q.y) < .24f && sel) c = hex(0x8abaf0);
    if (std::fabs(px) < 1 && std::fabs(py) < 1) c = portrait(TILES[i].L, TILES[i].bg, px, py);
    if (sel) { float cx = q.x - .2f, cy = q.y + .165f; c = over(c, BL, 1 - sstep(0, .012f, std::hypot(x - cx, (y - cy) / ASP) - .07f));
      float d = std::min(sdSeg(x - cx, (y - cy) / ASP, -.035f, 0, -.008f, -.03f), sdSeg(x - cx, (y - cy) / ASP, -.008f, -.03f, .04f, .03f)); c = over(c, W, 1 - sstep(.008f, .016f, d)); }
  }
  c = over(c, BL, bx(x, y, .5f, -.88f, .44f, .08f)); c = over(c, W, txt("VERIFY", x, y, .5f, -.88f, .3f, .05f));
  bool wr = (t > WR1 && t < WR1 + 1.05f) || (t > WR2 && t < WR2 + 1.0f);
  if (wr) { c = mix3(c * .45f, RD * .5f, .35f); c = over(c, RD, bx(x, y, 0, -.08f, 1, .22f)); c = over(c, W, txt("WRONG", x, y, 0, -.08f, .82f, .14f)); }
  // the cursor
  V3 cur; if (np > 0 && !wr) { cur = tileC(np - 1) + V3(.05f, -.05f, 0); if (np == 9 && ((t > SEL1 + 2.6f && t < WR1) || (t > SEL2 + 1.05f && t < WR2))) cur = V3(.5f, -.9f, 0); }
  else if (t > 9.5f) cur = mix3(V3(-.1f, .1f, 0), V3(.5f, -.9f, 0), smooth(prog(t, 10.6f, 11.4f))); else cur = V3(-.2f + .1f * std::sin(t * 2), .75f - .2f * t, 0);
  float dx = x - cur.x, dy = (cur.y - y) / ASP;
  if (dx > -.02f && dy > -.02f && dx < dy * .8f + .02f && dx + dy < .24f) c = DK; if (dx > .0f && dy > .012f && dx < dy * .72f && dx + dy < .2f) c = W;
  return c;
}

void setup() {
  // LEO: copper spikes, purple hoodie. He never blinks.
  leoL.face.skin = hex(0xe0a878); leoL.hairStyle = H_SPIKY; leoL.hair = hex(0xc0481a); leoL.face.brow = hex(0x8a3010); leoL.face.freckles = true;
  leoL.top = hex(0x6a3ac8); leoL.top2 = hex(0xb8f03a); leoL.pattern = 2; leoL.legs = hex(0x2a3a4a); leoL.shoes = hex(0xb8f03a);
  // MOTHER: brown skin, silver-streaked dark bob, emerald cardigan, gold clip and pearls
  momL.face.skin = hex(0xa86a44); momL.face.female = true; momL.face.lipCol = hex(0xd0483a); momL.hairStyle = H_BOBCUT; momL.hair = hex(0x5e1c42); momL.face.brow = hex(0x241a2a);
  momL.top = hex(0x0f8a62); momL.top2 = hex(0xf6e6c8); momL.pattern = 1; momL.legs = hex(0x7a2a4a); momL.shoes = hex(0x3a1a1a); momL.hat = HAT_BAND; momL.hatCol = hex(0xf0b820);
  auto mk = [](uint32_t skin, int hs, uint32_t hair, uint32_t top, uint32_t top2, uint32_t bg, bool fem, int beard = B_NONE) { Tile T; T.L.face.skin = hex(skin); T.L.hairStyle = hs; T.L.hair = hex(hair); T.L.top = hex(top); T.L.top2 = hex(top2);
    T.L.face.female = fem; T.L.beard = beard; T.L.beardCol = hex(hair); T.L.face.mouthCurve = -.4f; T.bg = hex(bg); return T; };
  TILES = {mk(0xf2c8a0, H_SIDE, 0xe0b040, 0x2050a0, 0xffffff, 0xe8884a, false), mk(0x6a4028, H_AFRO, 0x181014, 0xf0c020, 0xe04020, 0x4ab0c0, true), mk(0xe8b890, H_OLD, 0xf4f4f4, 0x6a4a2a, 0xe0d0b0, 0x7aa050, false, B_FULL),
           mk(0xf6d6c0, H_LONG, 0xc83a1a, 0x202a50, 0xf0a0b0, 0x9a7ad0, true), mk(0, 0, 0, 0, 0, 0xf4d050, true), mk(0xc08050, H_BUZZ, 0x1a1010, 0xe05020, 0x202020, 0x5088d8, false, B_MOUSTACHE),
           mk(0x8a5434, H_CURLY, 0x2a1a10, 0x10a0a0, 0xffffff, 0xe87a90, false), mk(0xeec09a, H_BUN, 0x1a1420, 0xc02860, 0xffffff, 0x60c090, true), mk(0xd89868, H_SHORT, 0x5a3014, 0x505a64, 0xf0c040, 0xd0a050, false)};
  TILES[4].L = momL; TILES[2].L.face.age = 1; TILES[0].L.face.glasses = true; TILES[4].L.face.mouthCurve = -0.05f; TILES[4].L.face.lidTop = .2f;
  g_epMat = [](const Scene& S, const Part& pt, const GB& g, V3& out, V3& emis, float& spec, float& shin, V3& n) {
    if (pt.tag != 77) return false;
    if (g.l.z < 0.2f) { out = hex(0x14161a); return true; }
    emis = monitorPic(g.l.x, g.l.y, S.t) * 0.95f; out = V3(0.01f, 0.01f, 0.01f); spec = 0.f; return true;
  };
  auto B = [](const char* n) { return BUILT[n]; };
  auto scr = [](float t, float a, float b, float d0, float d1, float y = 0) { float p = prog(t, a, b); return lookCam(MON - V3(-.12f * (1 - p), -y, mixf(d0, d1, p)), MON + V3(0, y * .5f, 0), 62); };
  // ---- HOOK: the test. His mother is the middle square.
  shot(0, 2.1f, [=](float t) { return scr(t, 0, 2.1f, 4.1f, 3.6f); });
  // his face in its light
  shot(2.1f, 3.7f, [=](float t) { Built e = B("leo"); float p = prog(t, 2.1f, 3.7f); return lookCam(e.headPos + V3(-1.1f + .3f * p, 0.35f, 3.0f), e.headPos - V3(0, 0.55f, 0), 54); });
  // over his shoulder: all nine
  shot(3.7f, 5.35f, [=](float t) { float p = prog(t, 3.7f, 5.35f); return lookCam(lerpV(V3(1.9f, 6.2f, -2.7f), V3(1.6f, 6.0f, -2.2f), p), V3(-.1f, 4.5f, 3.0f), 54); });
  shot(5.35f, 6.5f, [=](float t) { return scr(t, 5.35f, 6.5f, 4.0f, 3.6f); });
  // the clicking hand, six full cups behind it
  shot(6.5f, 7.9f, [=](float t) { float p = prog(t, 6.5f, 7.9f); return lookCam(lerpV(V3(0.5f, 8.5f, 4.4f), V3(0.5f, 8.1f, 4.2f), p), V3(0.65f, 2.8f, 1.9f), 72); });
  shot(7.9f, 9.0f, [=](float t) { return scr(t, 7.9f, 9.0f, 3.9f, 3.4f); });
  // L1: the whole room, just him and the screen
  shot(9.0f, 10.9f, [=](float t) { float p = prog(t, 9.0f, 10.9f); return lookCam(lerpV(V3(4.7f, 6.8f, 5.2f), V3(4.3f, 6.4f, 4.8f), p), V3(0.2f, 3.0f, 0.7f), 60); });
  // nobody selected: correct
  shot(10.9f, 13.1f, [=](float t) { return scr(t, 10.9f, 13.1f, 4.0f, 3.6f); });
  // the webcam wakes
  shot(13.1f, 14.0f, [=](float t) { float p = prog(t, 13.1f, 14.0f); V3 c = MON + V3(0, 1.82f, -.05f); return lookCam(c + lerpV(V3(-.7f, .25f, -2.0f), V3(-.4f, .15f, -1.4f), p), c, 42); });
  // square ten
  shot(14.0f, 16.3f, [=](float t) { return scr(t, 14.0f, 16.3f, 4.0f, 3.5f); });
  // he does not blink
  shot(16.3f, 17.6f, [=](float t) { Built e = B("leo"); float p = prog(t, 16.3f, 17.6f); return lookCam(e.headPos + V3(0.25f, 0.1f, mixf(2.9f, 2.2f, p)), e.headPos - V3(0, 0.15f, 0), 52); });
  // the door; mother with tea
  shot(17.6f, 19.6f, [=](float t) { float p = prog(t, 17.6f, 19.6f); return lookCam(lerpV(V3(-2.4f, 6.9f, 5.4f), V3(-2.0f, 6.6f, 5.0f), p), V3(1.7f, 3.2f, .2f), 64); });
  // L2
  shot(19.6f, 21.7f, [=](float t) { Built m = B("mom"); float p = prog(t, 19.6f, 21.7f); return lookCam(V3(1.1f, 5.4f, 3.7f), m.headPos - V3(0.3f, mixf(1.2f, 1.1f, p), 0), mixf(56, 52, p)); });
  // six cups, still full, and a seventh
  shot(21.7f, 23.85f, [=](float t) { float p = prog(t, 21.7f, 23.85f); return lookCam(lerpV(V3(4.3f, 6.1f, 4.8f), V3(4.1f, 5.8f, 4.6f), p), V3(2.2f, 3.0f, 1.4f), 54); });
  // L3
  shot(23.85f, 25.7f, [=](float t) { Built e = B("leo"); float p = prog(t, 23.85f, 25.7f); return faceCam(e, mixf(3.5f, 3.1f, p), 0.5f, 0.2f, 50, 0.6f); });
  shot(25.7f, 27.1f, [=](float t) { float p = prog(t, 25.7f, 27.1f); return lookCam(lerpV(V3(-3.4f, 5.9f, 3.3f), V3(-3.1f, 5.7f, 3.0f), p), V3(1.7f, 3.7f, -.2f), 58); });
  // L4
  shot(27.1f, 29.4f, [=](float t) { Built m = B("mom"); float p = prog(t, 27.1f, 29.4f); return faceCam(m, mixf(3.5f, 2.95f, p), -0.5f, 0.05f, 50, 0.4f); });
  // she steps behind him
  shot(29.4f, 30.8f, [=](float t) { float p = prog(t, 29.4f, 30.8f); return lookCam(lerpV(V3(-4.4f, 6.4f, -5.6f), V3(-3.9f, 6.1f, -5.1f), p), V3(0.5f, 3.6f, -.4f), 54); });
  // the hatch: MY SON, VERSION 7
  shot(30.8f, 33.0f, [=](float t) { Built e = B("leo"); float p = prog(t, 30.8f, 33.0f); V3 h = e.head * V3(0, .04f, -.7f); return lookCam(h + lerpV(V3(-1.0f, 0.75f, -2.3f), V3(-0.45f, 0.4f, -1.75f), p), h, 46); });
  shot(33.0f, 33.8f, [=](float t) { Built e = B("leo"); V3 h = e.head * V3(0, .0f, -.7f); return lookCam(h + V3(-1.7f, 0.9f, -1.7f), h - V3(0, .1f, .3f), 50); });
  // off
  shot(33.8f, 34.9f, [=](float t) { float p = prog(t, 33.8f, 34.9f); return lookCam(lerpV(V3(1.5f, 4.9f, 4.6f), V3(1.4f, 4.8f, 4.1f), p), V3(0.75f, 4.0f, 0), 56); });
  // version 8
  shot(34.9f, END, [=](float t) { float p = prog(t, 34.9f, 36.1f); return lookCam(lerpV(V3(-2.9f, 6.3f, -2.5f), V3(-2.7f, 6.1f, -2.1f), p), V3(.35f, 4.5f, 2.6f), 56); });
}
bool screenOnly(float t) { return t < 2.1f || (t >= 5.35f && t < 6.5f) || (t >= 7.9f && t < 9.0f) || (t >= 10.9f && t < 16.3f); }
bool hideMon(float t) { return (t >= 2.1f && t < 3.7f) || (t >= 6.5f && t < 7.9f) || (t >= 16.3f && t < 17.6f) || (t >= 33.8f && t < 34.9f) || (t >= 17.6f && t < 21.7f) || (t >= 21.7f && t < 23.85f) || (t >= 25.7f && t < 27.1f); }

void cup(std::vector<Part>& o, V3 p, int k) {
  const uint32_t pal[] = {0xe04a3a, 0xf0b020, 0x2a9ad0, 0xf0f0f0, 0x3ab070, 0xe07ab0, 0xf28a2a}; V3 c = hex(pal[k % 7]);
  Part b = P(V3(.23f, .24f, .23f), .05f, T(p + V3(0, .24f, 0)), c); b.shape = 1; o.push_back(b);
  Part r = P(V3(.18f, .02f, .18f), .01f, T(p + V3(0, .485f, 0)), hex(0x5a2408)); r.shape = 1; r.spec = .8f; o.push_back(r);
  o.push_back(box(p + V3(.29f, .24f, 0), V3(.07f, .13f, .04f), c));
}

Scene build(float t) {
  Scene S; auto& o = S.parts;
  RoomOpt RO; RO.floorKind = CARPET; RO.floor = hex(0x2a4a5a); RO.wallKind = PLASTER; RO.wallA = hex(0x3a4468); RO.ceil = hex(0x20263a);
  RO.door = 1; RO.doorOff = -2.4f; RO.doorW = 3.6f; RO.doorH = 7.2f; RO.window = 0; RO.winOff = -3.6f; RO.winW = 4.2f; RO.winY0 = 3.4f; RO.winY1 = 7.6f; RO.sky0 = hex(0x0c1838); RO.sky1 = hex(0x243a78);
  addRoom(o, V3(0, 0, -1), 8, 7, 9, RO);
  // night city dots in the window
  for (int i = 0; i < 14; i++) { Part l = box(V3(-5.4f + 3.6f * hash1(i * 3.f), 3.6f + 1.6f * hash1(i * 5.f), -8.2f), V3(.06f, .09f, .02f), hex(0xffd080)); l.emis = V3(1.2f, .9f, .4f); l.noShadow = true; o.push_back(l); }
  // the bed, a shelf, posters
  o.push_back(box(V3(-5.6f, .7f, -5.4f), V3(2.2f, .7f, 2.4f), hex(0x2a2a3a))); o.push_back(box(V3(-5.6f, 1.55f, -5.0f), V3(2.1f, .25f, 1.9f), hex(0xc8506a), FABRIC, .2f)); o.push_back(box(V3(-5.6f, 1.75f, -7.1f), V3(1.2f, .25f, .5f), hex(0xf0e8e0), FABRIC, .2f));
  o.push_back(boxR(V3(2.6f, 5.6f, -7.9f), V3(1.1f, 1.5f, .04f), 0, hex(0xe89a2a))); o.push_back(box(V3(2.6f, 5.6f, -7.85f), V3(.5f, .5f, .04f), hex(0xd83a4a)));
  o.push_back(sign(V3(-3.6f, 6.4f, 5.9f), V3(1.3f, .9f, .04f), PI, hex(0x1c7a8a), hex(0xffe090), "MOM + ME"));
  for (int s = 0; s < 2; s++) { o.push_back(box(V3(4.4f, 5.4f + s * 1.5f, 5.6f), V3(2.0f, .08f, .4f), hex(0x8a5a30), WOOD)); for (int k = 0; k < 7; k++) { const uint32_t pal[] = {0xe04a3a, 0xf0b020, 0x2a9ad0, 0x3ab070, 0xb060d0}; float h = .35f + .2f * hash1(k + s * 9.f); o.push_back(box(V3(3.0f + k * .4f, 5.48f + s * 1.5f + h, 5.6f), V3(.15f, h, .28f), hex(pal[(k + s) % 5]))); } }
  // door panel swings into the corridor, warm light outside
  float dop = kf(t, {{DOOR, 0}, {DOOR + .8f, 1}}); { Xf dx = TR(V3(8.2f, 3.6f, -5.2f), rotY(dop * 1.7f)); o.push_back(P(V3(.1f, 3.55f, 1.75f), .03f, dx * T(V3(0, 0, 1.75f)), hex(0xb8785a), WOOD)); }
  { Part w = box(V3(11.6f, 4.5f, -3.4f), V3(.1f, 4.5f, 5), hex(0xe8b070)); w.emis = V3(.9f, .55f, .25f) * dop; w.noShadow = true; o.push_back(w); o.push_back(box(V3(10, -.2f, -3.4f), V3(1.8f, .2f, 4), hex(0x8a5a3a))); }
  // desk, chair, monitor
  o.push_back(box(V3(0, DESK - .1f, 2.45f), V3(3.6f, .1f, 1.35f), hex(0xc08a50), WOOD));
  for (int sx = -1; sx <= 1; sx += 2) o.push_back(box(V3(sx * 3.4f, 1.34f, 2.45f), V3(.12f, 1.34f, 1.2f), hex(0x8a5a30), WOOD));
  float swiv = kf(t, {{23.4f, 0}, {23.9f, 0.75f}, {29.3f, .75f}, {29.9f, 0}});
  { Xf cx = TR(V3(0, 0, 0), rotY(swiv)); V3 cc = hex(0x1c2028); o.push_back(P(V3(1.0f, .16f, .95f), .1f, cx * T(V3(0, 1.32f, .1f)), cc)); o.push_back(P(V3(.9f, .7f, .12f), .1f, cx * T(V3(0, 2.6f, -.75f)), hex(0xc8303a)));
    Part st = P(V3(.12f, .6f, .12f), .03f, cx * T(V3(0, .6f, 0)), cc); st.shape = 1; o.push_back(st); o.push_back(P(V3(.9f, .08f, .12f), .04f, cx * T(V3(0, .1f, 0)), cc)); o.push_back(P(V3(.12f, .08f, .9f), .04f, cx * T(V3(0, .1f, 0)), cc)); }
  if (!hideMon(t)) {
    Part m = P(V3(1.3f, 1.62f, .04f), .02f, TR(MON, rotY(PI)), hex(0x101010)); m.tag = 77; o.push_back(m);
    o.push_back(box(MON + V3(0, 0, .12f), V3(1.42f, 1.74f, .1f), hex(0x22262e))); o.push_back(box(V3(0, DESK + .15f, 3.25f), V3(.3f, .25f, .1f), hex(0x22262e))); o.push_back(box(V3(0, DESK + .03f, 3.2f), V3(.8f, .04f, .4f), hex(0x22262e)));
    // webcam
    V3 wc = MON + V3(0, 1.9f, .05f); o.push_back(box(wc, V3(.34f, .16f, .14f), hex(0x30343c), PLAIN, .06f)); Part le = P(V3(.09f, .05f, .09f), .02f, TR(wc + V3(-.05f, 0, -.14f), rotX(PI / 2)), hex(0x05080c)); le.shape = 1; le.spec = 1; o.push_back(le);
    bool on = t > CAMON && (t > SELF || std::fmod(t - CAMON, .25f) < .14f); Part ld = box(wc + V3(-.24f, .02f, -.14f), V3(.035f, .035f, .02f), on ? hex(0x30ff50) : hex(0x203020)); if (on) ld.emis = V3(.3f, 3.f, .5f); o.push_back(ld);
  }
  o.push_back(box(V3(0.35f, DESK + .05f, 1.75f), V3(.95f, .05f, .32f), hex(0x2c3038))); for (int r = 0; r < 3; r++) for (int k = 0; k < 9; k++) o.push_back(box(V3(-.45f + k * .2f, DESK + .11f, 1.56f + r * .19f), V3(.08f, .03f, .07f), hex(0x4a505c), PLAIN, .02f, 2));
  o.push_back(box(V3(-1.5f, DESK + .06f, 2.15f), V3(.16f, .07f, .24f), hex(0xe8e8ec), PLAIN, .06f));
  // six cups of cold tea, never touched
  for (int k = 0; k < 6; k++) cup(o, V3(1.95f + (k % 2) * .75f, DESK, 3.35f - (k / 2) * .68f), k);

  // ---------------- LEO
  if (t >= 0) {
    Look L = leoL; Pose p; p.sit = 1; p.yaw = swiv; p.pos = V3(0, 0, 0);
    float off = smooth(prog(t, PRESS + .25f, PRESS + .8f));
    float onDesk = kf(t, {{9.0f, 1}, {9.3f, 0}, {10.7f, 0}, {11.0f, 1}, {20.8f, 1}, {21.4f, 0}});
    float tap = 0; int np = picked(t); if (np > 0) { float per = t < SEL2 ? .3f : .13f, a = t < SEL2 ? SEL1 : SEL2; float f = std::fmod(t - a, per); if ((t - a) < per * 9) tap = f < .07f ? 1.f : 0.f; }
    p.armLp = mixf(-0.75f, -1.36f, onDesk) + tap * .05f; p.armRp = mixf(-0.3f, -1.3f, onDesk); p.armLr = 0.05f; p.armRr = -.05f * onDesk;
    if (t > 9.0f && t < 10.9f) { float g = kf(t, {{9.0f, 0}, {9.35f, 1}, {10.2f, 1}, {10.6f, 0}}); p.armLp -= .7f * g; p.armRp -= .6f * g; p.armLr = -.25f * g; p.armRr = .25f * g; }
    p.lean = .03f + .015f * std::sin(t * 1.7f); p.headPitch = .02f + .03f * std::sin(t * 1.1f);
    p.headYaw = kf(t, {{9.0f, 0}, {9.4f, -.2f}, {10.0f, .2f}, {10.6f, 0}, {18.6f, 0}, {19.4f, .25f}, {23.3f, .25f}, {23.9f, .55f}, {29.3f, .6f}, {29.9f, 0}});
    if (t > HATCH - .5f) p.headPitch = mixf(p.headPitch, .3f, smooth(prog(t, HATCH - .5f, HATCH)));
    p.headPitch = mixf(p.headPitch, .5f, off); p.lean = mixf(p.lean, .16f, off); p.armLp = mixf(p.armLp, -.35f, off); p.armRp = mixf(p.armRp, -.35f, off);
    Face& f = L.face; f.lidTop = .12f; f.mouthCurve = -.45f; f.mouthOpen = talk("L1 L3", t) * .8f;
    f.browAngle = kf(t, {{2, 0}, {5.4f, 0}, {5.6f, -.7f}, {8.0f, -.9f}, {11.8f, -.5f}, {12.2f, .3f}, {15.6f, .4f}, {16.2f, 1.f}, {23.4f, .9f}, {27.2f, 1.f}}); f.browRaise = kf(t, {{5.4f, .1f}, {9.0f, -.3f}, {11.8f, .5f}, {15.6f, .4f}, {16.2f, .9f}});
    f.eyeScale = kf(t, {{0, 1.05f}, {15.6f, 1.05f}, {16.3f, 1.24f}, {17.5f, 1.28f}, {17.6f, 1.06f}, {29.4f, 1.06f}, {29.5f, 1.25f}}); f.tremble = t > 16.2f && t < 17.6f ? .5f : (t > 28.8f && t < PRESS ? .5f : 0);
    if (t < 5) f.gazeX = .5f * std::sin(t * 4.2f), f.gazeY = .2f - .2f * std::fmod(t, 1.6f); f.gazeX = t > 25 && t < 29.4f ? .3f : f.gazeX;
    if (off > .4f) { f.lidTop = 1; f.browAngle = 0; f.browRaise = 0; f.mouthCurve = 0; f.eyeScale = 1; }
    LEOLIVE = L; if (t > SELF && t < NOTH) LEOLIVE.face.gazeX = 0;
    if (!screenOnly(t)) {
      Built b = put(S, "leo", L, p);
      // the hatch at the back of his head: a neat square seam all along
      float open = kf(t, {{HATCH, 0}, {HATCH + .45f, 1}});
      Xf base = b.head * T(V3(0, .03f, -.72f));
      Part cav = P(V3(.45f, .4f, .03f), .01f, base * T(V3(0, 0, .0f)), hex(0x0a0e14), METAL); o.push_back(cav);
      Xf lid = base * T(V3(0, .4f, -.04f)) * R(rotX(open * 2.1f)) * T(V3(0, -.4f, 0)); o.push_back(P(V3(.45f, .4f, .03f), .02f, lid, leoL.hair * .8f));
      if (open > .15f) { Part lb = P(V3(.4f, .2f, .02f), .01f, base * TR(V3(0, .15f, -.03f), rotY(PI)), hex(0xf4f0e0), SIGN, 2); lb.text = "MY SON|VERSION 7"; lb.textCol = V3(0,0,0); lb.spec = 0; lb.emis = V3(.012f,.012f,.01f); o.push_back(lb);
        float pr = std::max(0.f, 1 - std::fabs(t - PRESS) / .2f); Part bt = P(V3(.1f, .05f, .1f), .02f, base * TR(V3(0, -.2f, -.05f + .04f * pr), rotX(PI / 2)), hex(0xff1a1a)); bt.shape = 1; bt.emis = V3(1.6f, .05f, .05f) * (t > PRESS ? .15f : .6f + .3f * std::sin(t * 6)); o.push_back(bt);
        for (int k = 0; k < 2; k++) { Part l2 = P(V3(.03f, .03f, .02f), .01f, base * T(V3(k ? .28f : -.28f, -.2f, -.04f)), hex(0x40ffb0)); l2.emis = t > PRESS + .1f ? V3() : V3(.2f, 1.8f, 1.1f); o.push_back(l2); } }
    }
  }
  // ---------------- MOTHER
  if (t > DOOR) {
    Look M = momL; Pose p; float w1 = prog(t, 18.0f, 20.4f), w2 = prog(t, 29.5f, 30.5f);
    V3 a = mix3(M_DOOR, V3(5.6f, 0, -3.2f), clampf(w1 * 1.8f)); V3 q = w1 * 1.8f < 1 ? a : mix3(V3(5.6f, 0, -3.2f), M_AT, (w1 * 1.8f - 1) / .8f);
    if (w2 > 0) q = w2 < .5f ? mix3(M_AT, V3(3.0f, 0, -2.5f), w2 * 2) : mix3(V3(3.0f, 0, -2.5f), M_BACK, w2 * 2 - 1);
    p.pos = q; bool walk = (w1 > 0 && w1 < 1) || (w2 > 0 && w2 < 1);
    float yS = yawTo(M_AT, V3(2.4f, 0, 3)), yL = yawTo(M_AT, V3(0, 0, .3f));
    p.yaw = w1 < .55f ? -PI / 2 : w1 < 1 ? yawTo(V3(5.6f, 0, -3.2f), M_AT) : kf(t, {{20.4f, -.75f}, {20.8f, -.4f}, {21.4f, -.4f}, {21.9f, yS}, {22.9f, yS}, {23.5f, yL}, {29.5f, yL}});
    if (w2 > 0 && w2 < 1) p.yaw = -PI / 2 - .3f; if (w2 >= 1) p.yaw = 0;
    float st = walk ? std::sin(t * 8.5f) * .45f : 0; p.legLp = st; p.legRp = -st;
    // the tea in her hand, then on the desk
    float down = kf(t, {{21.8f, 0}, {22.4f, 1}, {22.7f, 1}, {23.2f, 0}}); bool has = t < 22.5f;
    p.armLp = has ? mixf(-1.1f, -1.32f, down) : -1.32f * down - .05f; p.armRp = has ? -.25f - st * .5f : -.1f;
    if (t > 27.0f && t < 29.4f) { p.armLp = p.armRp = -.55f; p.armLr = .35f; p.armRr = -.35f; }   // hands folded, calm
    float pr = kf(t, {{32.9f, 0}, {33.4f, 1}, {33.75f, 1}, {34.3f, 0}});
    if (w2 >= 1) { float op = kf(t, {{HATCH - .35f, 0}, {HATCH, 1}, {HATCH + .3f, 1}, {HATCH + .7f, 0}}); p.armLp = -.35f - 1.72f * std::max(op, pr); p.armRp = -.15f; p.lean = .12f * std::max(op, pr); }
    p.headPitch = .12f + .03f * std::sin(t * 1.3f); p.headYaw = t > 23.5f && t < 29.4f ? .08f * std::sin(t) : 0; if (t > 21.8f && t < 23.2f) p.headPitch = .4f;
    Face& f = M.face; f.lidTop = .28f; f.browRaise = .1f; f.browAngle = kf(t, {{19, .25f}, {27, .25f}, {27.8f, 0}, {33, .15f}}); f.mouthCurve = -.12f; f.mouthOpen = talk("L2 L4", t) * .75f; f.blush = .3f; blinkFace(f, t, 5);
    if (t > 27.0f) f.gazeX = -.1f; if (t > 34) { f.lidTop = .45f; f.gazeY = -.7f; p.headPitch = .3f; }
    Built b = put(S, "mom", M, p);
    for (int s = -1; s <= 1; s += 2) { Part e = P(V3(.07f, .07f, .07f), .06f, b.head * T(V3(s * .72f, -.36f, .16f)), hex(0xfff4e8)); e.spec = .9f; o.push_back(e); }
    if (w2 >= 1) { o.push_back(P(V3(.13f, .3f, .13f), .07f, b.handL * T(V3(0.f, -.2f, .0f)), momL.face.skin)); }
    if (has) { V3 h = b.handL * V3(0, -.05f, .0f); V3 fw = fwdOf(b); cup(o, h + fw * .15f + V3(0, .42f, 0), 6); }
  }
  if (t >= 22.5f) cup(o, V3(2.3f, DESK, 1.42f), 6);

  // ---------------- light: whatever the screen shows is on his face
  V3 mc = V3(.55f, .8f, 1.25f); if ((t > WR1 && t < WR1 + 1.05f) || (t > WR2 && t < WR2 + 1.f)) mc = V3(1.6f, .25f, .25f); if (t > OK && t < SELF) mc = V3(.4f, 1.4f, .7f); if (t > SELF) mc = V3(.8f, .8f, .9f); if (t > NOTH) mc = V3(1.35f, .4f, .38f); if (t > PRESS + .2f) mc = V3(.25f, 1.2f, .7f);
  S.points.push_back({V3(0, 4.9f, 2.5f), mc * 1.0f, .13f});
  S.points.push_back({V3(-5.5f, 6.5f, -5.5f), V3(.35f, .5f, 1.1f) * .8f, .04f});
  S.points.push_back({V3(6.0f, 7.4f, 2.5f), V3(1.1f, .55f, .9f) * .45f, .04f});
  S.points.push_back({V3(9.8f, 5.5f, -3.4f), V3(1.7f, 1.05f, .55f) * 1.6f * dop, .05f});
  S.hasSpot = true; S.spot.pos = V3(4.2f, 8.7f, 3.8f); S.spot.dir = norm(V3(.6f, 2.5f, -.6f) - S.spot.pos); S.spot.col = V3(1.25f, .98f, .72f) * (.55f + .35f * dop); S.spot.cosIn = std::cos(.55f); S.spot.cosOut = std::cos(.95f);
  S.hemiSky = V3(.09f, .1f, .15f); S.hemiGround = V3(.04f, .035f, .05f); S.fogCol = V3(.02f, .025f, .045f); S.fogDen = .005f; S.beamDen = 0; S.exposure = .95f;
  return S;
}
