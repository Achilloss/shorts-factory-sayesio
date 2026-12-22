// DARK FICTION — Episode 1: BREATH (C++ remake, no photos)
// A blind old man counts three sets of footsteps but only two people breathing. The burglar's breath never fogs
// in the cold room. In the black TV screen he sees his partners kneeling over a body: his own.
// usage: breath W H firstFrame count [ss]  -> RGB24 frames on stdout (30 fps)
#include "../chars.hpp"
#include "lines.hpp"
float g_time = 0;
const float PI = 3.14159265f, FPS = 30.f;

// ------------------------------------------------------------ timeline (screen time = story time)
const float CUE_L1 = 1.5f, CUE_L2 = 5.1f, CUE_L3 = 6.5f, CUE_L4 = 9.3f, CUE_L5 = 13.45f, CUE_L6 = 14.3f, CUE_L7 = 16.5f, CUE_L8 = 27.6f, CUE_L9 = 29.8f;
const float GUNUP = 11.9f, EYES_TV = 18.6f, TURN_TV = 19.1f, TURN_BACK = 26.2f, REVEAL = 27.2f, FADE = 31.9f, BLACK = 32.4f, END = 34.6f;
struct Cue { const char* key; float t; };
const Cue CUES[] = {{"L1", CUE_L1}, {"L2", CUE_L2}, {"L3", CUE_L3}, {"L4", CUE_L4}, {"L5", CUE_L5}, {"L6", CUE_L6}, {"L7", CUE_L7}, {"L8", CUE_L8}, {"L9", CUE_L9}};
// mouth opening of a speaker at time t (from the voice envelope), 0 when silent
float talk(const char* who_keys, float t) {
  float m = 0;
  for (const Cue& c : CUES) {
    if (!std::strstr(who_keys, c.key)) continue;
    for (const LineData& L : LINES) if (!std::strcmp(L.key, c.key)) {
      float a = t - c.t; if (a < 0 || a > L.dur) continue;
      float fi = a / L.dur * (L.n - 1); int i = (int)fi; float f = fi - i;
      float e = mixf(L.env[i], L.env[std::min(i + 1, L.n - 1)], f);
      m = std::max(m, e * (0.75f + 0.25f * std::sin(a * 31.f)));
    }
  }
  return m;
}
bool speaking(const char* keys, float t, float pad = 0.f) {
  for (const Cue& c : CUES) if (std::strstr(keys, c.key)) for (const LineData& L : LINES) if (!std::strcmp(L.key, c.key) && t > c.t - pad && t < c.t + L.dur + pad) return true;
  return false;
}

// ------------------------------------------------------------ set
const V3 W0(-3.6f, 0, -3.4f), K0(2.6f, 0, 0.2f), BODY(4.2f, 0, 6.0f), RICK(5.9f, 0, 3.6f), DANA(2.4f, 0, 3.4f), TVC(3.0f, 3.5f, -7.55f);
const float MIRZ = -7.5f;

V3 materialColor(const Scene& S, const Part& pt, const GB& g, V3& emis, float& spec, float& shin, V3& n) {
  emis = pt.emis; V3 p = g.p, l = g.l;
  switch (pt.kind) {
    case HEAD: {
      float u, v, w;
      if (pt.face && headUV(l, u, v, w)) return mix3(pt.col, drawFace(*pt.face, u, v, pt.face->skin), w);
      return pt.col;
    }
    case TORSO: {
      V3 c = pt.col; float front = sstep(0.7f, 0.9f, l.z);
      if (pt.pattern == 1) {   // open cardigan over a shirt, with buttons
        float strip = 1 - sstep(0.2f, 0.24f, std::fabs(l.x + 0.02f * l.y));
        c = mix3(c, pt.col2, strip * front);
        for (int k = 0; k < 4; k++) { float d = std::hypot(l.x - 0.3f, l.y - (0.55f - k * 0.38f)); c = mix3(c, hex(0x6a4a20), front * (1 - sstep(0.04f, 0.06f, d))); }
        c = c * (0.88f + 0.12f * std::sin(l.y * 70 + l.x * 4));   // knit ribs
      } else if (pt.pattern == 2) {   // hoodie: pocket, strings
        float pocket = (1 - sstep(0.55f, 0.58f, std::fabs(l.x))) * (1 - sstep(-0.35f, -0.3f, l.y)) * sstep(-0.95f, -0.9f, l.y);
        c = mix3(c, pt.col * 0.72f, pocket * front);
        for (int s = -1; s <= 1; s += 2) { float d = std::fabs(l.x - s * 0.16f); c = mix3(c, pt.col2, front * (1 - sstep(0.02f, 0.035f, d)) * sstep(0.35f, 0.4f, l.y)); }
        c = mix3(c, pt.col * 0.6f, (1 - sstep(0.88f, 0.92f, l.y)) * 0 );
      } else if (pt.pattern == 3) {   // zip jacket with a stripe
        float zip = 1 - sstep(0.015f, 0.03f, std::fabs(l.x)); c = mix3(c, hex(0xc0c0c8), zip * front);
        float stripe = (1 - sstep(0.06f, 0.09f, std::fabs(l.y - 0.25f))); c = mix3(c, pt.col2, stripe);
      }
      return c;
    }
    case LIMB: return l.y < -1 + 2 * pt.skinFrac ? pt.col2 : pt.col;
    case FLOOR: {   // dark wood planks
      float pz = p.z / 1.1f; int row = (int)std::floor(pz); float off = hash1(row * 7.3f) * 6;
      float px = (p.x + off) / 5.5f; int col = (int)std::floor(px);
      float seam = std::min(std::fabs(pz - std::round(pz)), std::fabs(px - std::round(px)) * 5.5f / 1.1f);
      float v = 0.75f + 0.5f * hash2(row, col) + 0.15f * std::sin(p.x * 3 + hash1(row) * 9);
      spec = 0.35f; shin = 40;
      return pt.col * v * (0.4f + 0.6f * sstep(0.0f, 0.04f, seam));
    }
    case WALL: {   // damask-ish wallpaper stripes
      float u = std::fabs(n.x) > 0.5f ? p.z : p.x;
      float st = std::sin(u * 2.4f); float dam = std::sin(u * 7.2f) * std::sin(p.y * 4.8f);
      V3 c = mix3(pt.col, pt.col2, sstep(0.2f, 0.4f, st));
      c = c * (0.92f + 0.08f * sstep(0.3f, 0.5f, dam));
      if (p.y < 1.1f) c = hex(0x2a1c14);      // skirting
      return c;
    }
    case RUG: {
      float dx = std::fabs(l.x), dz = std::fabs(l.z); float b = std::max(dx, dz);
      V3 c = pt.col; if (b > 0.82f) c = pt.col2; if (b > 0.88f && b < 0.92f) c = hex(0xe0b040);
      float diamond = std::fabs(l.x * 2) + std::fabs(l.z * 2); float rings = std::sin(diamond * 9);
      if (b < 0.78f) c = mix3(c, pt.col2, 0.5f * sstep(0.6f, 0.9f, rings)); return c;
    }
    case VELVET: { float sh = std::pow(1 - std::fabs(n.y), 2); spec = 0.05f; return pt.col * (0.8f + 0.4f * sh); }
    case SHADE: { emis = pt.emis * (0.9f + 0.1f * std::sin(S.t * 13) * std::sin(S.t * 7.1f)); return pt.col; }
    case GLASSWIN: {   // night sky with falling snow
      V3 c = mix3(hex(0x0a1430), hex(0x2a3c70), clampf((p.y - 3) / 5));
      float sn = 0;
      for (int k = 0; k < 3; k++) { float sc = 6 + k * 4; float yy = p.y * sc + S.t * (2.2f + k) * 1.5f, zz = p.z * sc + std::sin(yy * 0.3f + k) * 0.6f;
        float cx = std::floor(zz), cy = std::floor(yy); float h = hash2(cx + k * 31, cy);
        if (h > 0.82f) { float fx = zz - cx - 0.5f, fy = yy - cy - 0.5f; sn += (1 - sstep(0.06f, 0.16f, std::sqrt(fx * fx + fy * fy))) * (0.5f + k * 0.2f); } }
      emis = (c + V3(0.9f, 0.95f, 1.f) * sn * 0.6f) * 1.4f; return V3(0, 0, 0);
    }
    case BOOKS: { float u = std::fabs(n.x) > 0.5f ? p.z : p.x; int b = (int)std::floor(u * 3.3f + std::floor(p.y / 1.3f) * 5);
      const uint32_t pal[] = {0xb02a2a, 0x2a6ab0, 0xe0a030, 0x2a8a5a, 0x7a3aa0, 0xd06a2a, 0xe0d8c0};
      float edge = std::fabs(u * 3.3f + std::floor(p.y / 1.3f) * 5 - b - 0.5f); return hex(pal[(int)(hash1(b) * 7) % 7]) * (edge > 0.44f ? 0.4f : 1.f); }
    case CLOCKF: {
      float d = std::hypot(l.x, l.y); V3 c = hex(0xf0e6c8);
      for (int k = 0; k < 12; k++) { float a = k * PI / 6; float tx = std::sin(a) * 0.8f, ty = std::cos(a) * 0.8f; if (std::hypot(l.x - tx, l.y - ty) < 0.06f) c = hex(0x201810); }
      float ah = 2.1f, am = S.t * 0.1f + 4.4f;
      auto hand = [&](float a, float L, float w) { return sdSeg(l.x, l.y, 0, 0, std::sin(a) * L, std::cos(a) * L) < w; };
      if (hand(ah, 0.45f, 0.05f) || hand(am, 0.7f, 0.035f)) c = hex(0x101010);
      if (d > 0.95f) c = hex(0x6a4a2a); return c;
    }
    case MIRROR: spec = 0.9f; shin = 120; return hex(0x050608);
    case MONEY: { float b = std::fabs(l.x) > 0.8f || std::fabs(l.y) > 0.7f ? 0.7f : 1.f; return pt.col * b; }
    case PAPER: return pt.col * (0.9f + 0.1f * hash2(std::floor(p.x * 20), std::floor(p.y * 20)));
  }
  return pt.col;
}

// ------------------------------------------------------------ cast
Look walterL, kyleL, rickL, danaL, bodyL;
void setupCast() {
  Face& w = walterL.face; w.skin = hex(0xf0c49a); w.blind = true; w.beard = false; w.wrinkles = true; walterL.beard = B_FULL; walterL.beardCol = hex(0xf2f2f2); w.brow = hex(0xf0f0f0); w.browThick = 0.1f; w.age = 1.f; w.skin = hex(0xe6b898); w.lip = hex(0xb07060);
  walterL.top = hex(0xe8a818); walterL.top2 = hex(0xb81e3a); walterL.pattern = 1; walterL.legs = hex(0x1f5a5a); walterL.shoes = hex(0x5a1a28);
  walterL.hat = HAT_OLD; walterL.hair = hex(0xf4f4f4); walterL.beardCol = hex(0xe8e8e4);
  Face& k = kyleL.face; k.mask = true; k.maskCol = hex(0x16161a); k.maskTrim = hex(0xd01e2a); k.skin = hex(0xc88a62); k.iris = hex(0x4a7a3a); k.brow = hex(0x2a1a10);
  kyleL.top = hex(0xd8222e); kyleL.top2 = hex(0xf0f0f0); kyleL.pattern = 2; kyleL.legs = hex(0x1f2a5a); kyleL.shoes = hex(0xf0f0f0); kyleL.gloves = true; kyleL.ghost = true;
  bodyL = kyleL; bodyL.ghost = false; bodyL.face.dead = true; bodyL.face.bullet = true; bodyL.face.lidTop = 1;
  rickL.beard = B_GOATEE; rickL.beardCol = hex(0x2a1a10); Face& r = rickL.face; r.mask = true; r.maskCol = hex(0x3a3a40); r.maskTrim = hex(0xf08a10); r.skin = hex(0xa06a48); r.iris = hex(0x3a2a1a);
  rickL.top = hex(0x7ccc2a); rickL.top2 = hex(0x1a1a1a); rickL.pattern = 3; rickL.legs = hex(0x2a4a8a); rickL.gloves = true; rickL.hat = HAT_BEANIE; rickL.hatCol = hex(0xf08a10); rickL.hatCol2 = hex(0xffd23a);
  danaL.hairStyle = H_PONY; danaL.hair = hex(0xd04a1a); Face& d = danaL.face; d.female = true; d.mask = true; d.maskCol = hex(0x2a1a3a); d.maskTrim = hex(0x20d0e0); d.skin = hex(0xf0c0a0); d.iris = hex(0x2a5ab0); d.lidTop = 0.1f;
  danaL.top = hex(0xa02ad8); danaL.top2 = hex(0x20d0e0); danaL.pattern = 3; danaL.legs = hex(0x18181c); danaL.gloves = true; danaL.hat = HAT_BEANIE; danaL.hatCol = hex(0x20c8d8); danaL.hatCol2 = hex(0xf0f0f0);
}

void room(std::vector<Part>& o, float t) {
  V3 wallA = hex(0x2a4a46), wallB = hex(0x22403c);
  auto wall = [&](V3 h, V3 c) { Part p = P(h, .02f, T(c), wallA, WALL, 2); p.col2 = wallB; p.spec = 0.08f; o.push_back(p); };
  { Part f = P(V3(9, .2f, 8.5f), .02f, T(V3(0, -.2f, -0.5f)), hex(0x6a3a20), FLOOR, 2); o.push_back(f); }
  { Part c = P(V3(9, .2f, 8.5f), .02f, T(V3(0, 10.2f, -0.5f)), hex(0x1a1614), PLAIN, 2); c.noShadow = true; o.push_back(c); }
  wall(V3(9, 5, .2f), V3(0, 5, -8.2f));                  // back
  wall(V3(9, 5, .2f), V3(0, 5, 8.2f));                   // front (behind the cameras)
  // left wall with window (z -1.5..2.5, y 3..7.5)
  wall(V3(.2f, 5, 3.25f), V3(-8.2f, 5, -4.75f)); wall(V3(.2f, 5, 2.75f), V3(-8.2f, 5, 5.25f));
  wall(V3(.2f, 1.5f, 2.f), V3(-8.2f, 1.5f, .5f)); wall(V3(.2f, 1.25f, 2.f), V3(-8.2f, 8.75f, .5f));
  { Part g = P(V3(.05f, 2.25f, 2.f), .01f, T(V3(-8.35f, 5.25f, .5f)), V3(0, 0, 0), GLASSWIN, 2); g.noShadow = true; o.push_back(g); }
  for (float z : {-1.5f, .5f, 2.5f}) o.push_back(P(V3(.18f, 2.3f, .1f), .03f, T(V3(-8.f, 5.25f, z)), hex(0xe8e0d0)));
  for (float y : {3.f, 5.25f, 7.5f}) o.push_back(P(V3(.18f, .1f, 2.1f), .03f, T(V3(-8.f, y, .5f)), hex(0xe8e0d0)));
  // curtains (deep red)
  for (int s = -1; s <= 1; s += 2) { Part c = P(V3(.15f, 3.6f, .45f), .12f, T(V3(-7.7f, 6.1f, .5f + s * 2.5f)), hex(0x8a1426), VELVET, 3); o.push_back(c); }
  // right wall with door opening (z 1.5..4.5, y 0..7)
  wall(V3(.2f, 5, 4.75f), V3(8.2f, 5, -3.25f)); wall(V3(.2f, 5, 1.85f), V3(8.2f, 5, 6.35f)); wall(V3(.2f, 1.5f, 1.5f), V3(8.2f, 8.5f, 3.f));
  for (int s = -1; s <= 1; s += 2) o.push_back(P(V3(.3f, 3.6f, .15f), .04f, T(V3(8.f, 3.5f, 3 + s * 1.55f)), hex(0xe8e0d0)));
  o.push_back(P(V3(.3f, .15f, 1.7f), .04f, T(V3(8.f, 7.1f, 3)), hex(0xe8e0d0)));
  // the door, swung open into the hall
  { float a = 1.35f; Xf d = TR(V3(8.3f, 3.5f, 1.55f), rotY(-a)) * T(V3(0, 0, 1.45f)); o.push_back(P(V3(.1f, 3.45f, 1.45f), .04f, d, hex(0x6a2a1a))); }
  // hall (warm)
  { Part h = P(V3(2.5f, 5, 2.5f), .02f, T(V3(11, 5, 3)), hex(0x8a5a30), PLAIN, 2); o.push_back(h); }   // drawn from inside: back faces culled, so use separate panels
  o.pop_back();
  { o.push_back(P(V3(.2f, 5, 2.5f), .02f, T(V3(13.2f, 5, 3)), hex(0x7a4a28))); o.push_back(P(V3(2.5f, .2f, 2.5f), .02f, T(V3(11, -.2f, 3)), hex(0x4a2a18), FLOOR));
    o.push_back(P(V3(2.5f, 5, .2f), .02f, T(V3(11, 5, -.0f)), hex(0x7a4a28))); o.push_back(P(V3(2.5f, 5, .2f), .02f, T(V3(11, 5, 6.f)), hex(0x7a4a28))); }
  // rug (vivid)
  { Part r = P(V3(4.2f, .04f, 3.4f), .02f, T(V3(0.5f, 0.04f, -0.5f)), hex(0x14306a), RUG, 2); r.col2 = hex(0xa0182a); o.push_back(r); }
  // Walter's armchair (emerald velvet)
  {
    Xf c = TR(W0, rotY(yawTo(W0, K0)));
    V3 vel = hex(0x0f6a4a);
    o.push_back(P(V3(1.7f, .55f, 1.5f), .25f, c * T(V3(0, 1.05f, 0.1f)), vel, VELVET, 4));
    o.push_back(P(V3(1.7f, 2.0f, .4f), .3f, c * T(V3(0, 2.6f, -1.25f)), vel, VELVET, 4));
    for (int s = -1; s <= 1; s += 2) o.push_back(P(V3(.35f, .75f, 1.5f), .25f, c * T(V3(s * 1.85f, 1.7f, 0.1f)), vel, VELVET, 4));
    for (int s = -1; s <= 1; s += 2) for (int f = -1; f <= 1; f += 2) o.push_back(P(V3(.12f, .25f, .12f), .04f, c * T(V3(s * 1.9f, .25f, f * 1.3f)), hex(0x2a1a10)));
  }
  // side table + lamp + vase
  { V3 T0(-6.3f, 0, -5.6f); o.push_back(P(V3(.9f, .08f, .9f), .04f, T(T0 + V3(0, 2.4f, 0)), hex(0x4a2a18)));
    o.push_back(P(V3(.12f, 1.2f, .12f), .04f, T(T0 + V3(0, 1.2f, 0)), hex(0x3a2214)));
    o.push_back(P(V3(.12f, .9f, .12f), .05f, T(T0 + V3(-.3f, 3.4f, -.2f)), hex(0xc8a040)));
    Part sh = P(V3(.6f, .45f, .6f), .2f, T(T0 + V3(-.3f, 4.6f, -.2f)), hex(0xf0c080), SHADE); sh.emis = V3(2.6f, 1.5f, .6f); sh.noShadow = true; o.push_back(sh);
    o.push_back(P(V3(.22f, .45f, .22f), .18f, T(T0 + V3(.45f, 2.95f, .35f)), hex(0x2a7ad0))); }
  // TV cabinet + TV (black mirror) + red standby LED
  { o.push_back(P(V3(2.6f, .9f, .7f), .06f, T(V3(3, .9f, -7.6f)), hex(0x3a2418)));
    o.push_back(P(V3(1.85f, 1.15f, .12f), .06f, T(V3(TVC.x, TVC.y, -7.75f)), hex(0x101012)));
    Part scr = P(V3(1.7f, 1.0f, .02f), .005f, T(V3(TVC.x, TVC.y, MIRZ - .02f)), hex(0x050505), MIRROR, 2); scr.noShadow = true; o.push_back(scr);
    Part led = P(V3(.04f, .04f, .02f), .01f, T(V3(TVC.x + 1.6f, TVC.y - 1.05f, MIRZ + .01f)), hex(0xff2020)); led.emis = V3(1.1f, .05f, .04f); o.push_back(led); }
  // bookshelf on the back wall (left), picture frames, clock with a pendulum
  { o.push_back(P(V3(1.6f, 3.4f, .6f), .05f, T(V3(-4.4f, 3.4f, -7.5f)), hex(0x3a2214)));
    for (int k = 0; k < 4; k++) { Part b = P(V3(1.4f, .5f, .45f), .02f, T(V3(-4.4f, 1.0f + k * 1.6f, -7.3f)), hex(0x888888), BOOKS, 2); o.push_back(b); } }
  { Part cf = P(V3(.6f, .6f, .06f), .05f, T(V3(-0.6f, 7.0f, -7.9f)), hex(0xf0e6c8), CLOCKF, 3); o.push_back(cf);
    o.push_back(P(V3(.7f, 1.8f, .15f), .1f, T(V3(-0.6f, 5.4f, -7.95f)), hex(0x5a3218)));
    float sw = 0.35f * std::sin(t * PI);    // 1 s per swing: one tick each second
    Xf pend = TR(V3(-0.6f, 6.2f, -7.75f), rotZ(sw)); o.push_back(P(V3(.03f, .6f, .03f), .02f, pend * T(V3(0, -.6f, 0)), hex(0xc8a040)));
    o.push_back(P(V3(.14f, .14f, .04f), .1f, pend * T(V3(0, -1.25f, 0)), hex(0xe0b040))); }
  { Part fr = P(V3(.9f, .7f, .05f), .03f, T(V3(5.6f, 6.2f, -7.95f)), hex(0xc8a040)); o.push_back(fr);
    o.push_back(P(V3(.75f, .55f, .02f), .01f, T(V3(5.6f, 6.2f, -7.9f)), hex(0x2a3a6a))); }
}

// ------------------------------------------------------------ the frame
struct Shot { float t0, t1; std::function<Cam(float, const Built&, const Built&)> cam; };

Scene buildScene(float t, Cam& cam);

Cam lookCam(V3 pos, V3 tgt, float fov) { Cam c; c.pos = pos; c.tgt = tgt; c.fov = fov; return c; }
V3 lerpV(V3 a, V3 b, float k) { return mix3(a, b, smooth(k)); }

std::vector<Shot> SHOTS;
void setupShots() {
  auto prog = [](float t, float a, float b) { return clampf((t - a) / (b - a)); };
  // HOOK: a hard push into the blind man's white eyes as they open
  SHOTS.push_back({0.0f, 1.3f, [=](float t, const Built& w, const Built& k) {
    V3 h = w.head * V3(0, 0.1f, 0); V3 f = norm(w.head.m * V3(0, 0, 1));
    float p = std::pow(prog(t, 0, 1.3f), 0.6f); V3 pos = h + f * mixf(6.5f, 2.6f, p) + V3(0, 0.05f, 0);
    Cam c = lookCam(pos, h, mixf(36, 30, p)); c.roll = 0.02f * std::sin(t * 20) * (1 - p); return c; }});
  // WIDE: the room. Walter turns his head to the intruder
  SHOTS.push_back({1.3f, 3.4f, [=](float t, const Built& w, const Built& k) {
    float p = prog(t, 1.3f, 3.4f); return lookCam(lerpV(V3(-7.0f, 6.4f, -7.0f), V3(-6.6f, 6.1f, -6.4f), p), V3(1.2f, 2.8f, 0.4f), 62); }});
  // Kyle frozen, looks around (full body)
  SHOTS.push_back({3.4f, 5.0f, [=](float t, const Built& w, const Built& k) {
    V3 h = k.headPos; return lookCam(V3(-2.6f, 4.6f, -3.6f) + V3(0.3f, 0, 0.2f) * prog(t, 3.4f, 5), h + V3(0, -1.9f, 0), 62); }});
  // L2 "I'm alone, old man." medium
  SHOTS.push_back({5.0f, 6.4f, [=](float t, const Built& w, const Built& k) {
    V3 h = k.headPos; V3 f = norm(k.head.m * V3(0, 0, 1)); V3 side = norm(cross(V3(0, 1, 0), f));
    return lookCam(h + f * 6.4f + side * 1.4f + V3(0, -0.2f, 0), h + V3(0, -1.3f, 0), 50); }});
  // L3 Walter seated, medium
  SHOTS.push_back({6.4f, 9.2f, [=](float t, const Built& w, const Built& k) {
    V3 h = w.headPos; V3 f = norm(w.head.m * V3(0, 0, 1)); V3 side = norm(cross(V3(0, 1, 0), f));
    float p = prog(t, 6.4f, 9.2f); return lookCam(h + f * mixf(4.9f, 4.3f, p) - side * 1.6f + V3(0, 0.5f, 0), h + V3(0, -1.2f, 0), 60); }});
  // L4 side two-shot: his breath fogs, the intruder's never does
  SHOTS.push_back({9.2f, 11.8f, [=](float t, const Built& w, const Built& k) {
    V3 m = (w.headPos + k.headPos) * 0.5f; V3 d = norm(k.headPos - w.headPos); V3 side = norm(cross(V3(0, 1, 0), d));
    float p = prog(t, 9.2f, 11.8f); V3 fk = norm(k.head.m * V3(0, 0, 1)); V3 sk = norm(cross(V3(0, 1, 0), fk)); (void)m; (void)side;
    return lookCam(k.headPos - fk * mixf(2.8f, 2.3f, p) - sk * 2.3f + V3(0, 0.6f, 0), w.headPos + V3(0, -0.7f, 0), 48); }});
  // gun comes up, trembling (low wide)
  SHOTS.push_back({11.8f, 13.4f, [=](float t, const Built& w, const Built& k) {
    V3 h = k.headPos; V3 f = norm(k.head.m * V3(0, 0, 1)); V3 side = norm(cross(V3(0, 1, 0), f));
    return lookCam(h + f * 6.2f - side * 2.8f + V3(0, -2.6f, 0), h + V3(0, -1.0f, 0), 56); }});
  // L5 "Shut up!"
  SHOTS.push_back({13.4f, 14.2f, [=](float t, const Built& w, const Built& k) {
    V3 h = k.headPos; V3 f = norm(k.head.m * V3(0, 0, 1)); V3 side = norm(cross(V3(0, 1, 0), f));
    Cam c = lookCam(h + f * 4.6f + side * 1.0f, h + V3(0, -0.8f, 0), 48); c.roll = 0.03f * std::sin(t * 37); return c; }});
  // L6 Walter, head tilted
  SHOTS.push_back({14.2f, 16.4f, [=](float t, const Built& w, const Built& k) {
    V3 h = w.headPos; V3 f = norm(w.head.m * V3(0, 0, 1)); V3 side = norm(cross(V3(0, 1, 0), f));
    float p = prog(t, 14.2f, 16.4f); return lookCam(h + f * mixf(4.2f, 3.8f, p) + side * 1.7f + V3(0, 0.3f, 0), h + V3(0, -0.9f, 0), 56); }});
  // L7 slow push on the white eyes
  SHOTS.push_back({16.4f, 18.4f, [=](float t, const Built& w, const Built& k) {
    V3 h = w.headPos; V3 f = norm(w.head.m * V3(0, 0, 1));
    float p = prog(t, 16.4f, 18.4f); return lookCam(h + f * mixf(4.2f, 2.9f, p) + V3(0, 0.1f, 0), h + V3(0, -0.15f, 0), 38); }});
  // Kyle's eyes slide to the TV
  SHOTS.push_back({18.4f, 20.0f, [=](float t, const Built& w, const Built& k) {
    V3 h = k.headPos; V3 f = norm(k.head.m * V3(0, 0, 1)); V3 side = norm(cross(V3(0, 1, 0), f));
    return lookCam(h + f * 5.0f - side * 1.6f + V3(0, 0.1f, 0), h + V3(0, -0.8f, 0), 48); }});
  // over his shoulder, into the black screen
  SHOTS.push_back({20.0f, 24.6f, [=](float t, const Built& w, const Built& k) {
    float p = prog(t, 20.0f, 24.6f); V3 tg = mix3(V3(3.3f, 3.4f, -7.5f), V3(3.2f, 3.45f, -7.5f), p);
    return lookCam(lerpV(V3(4.5f, 4.9f, 0.6f), V3(2.9f, 4.1f, -3.4f), p), tg, mixf(44, 40, p)); }});
  // the body's face in the reflection
  SHOTS.push_back({24.6f, 26.0f, [=](float t, const Built& w, const Built& k) {
    float p = prog(t, 24.6f, 26.0f); return lookCam(lerpV(V3(3.9f, 4.1f, -4.6f), V3(3.9f, 4.0f, -5.1f), p), V3(3.95f, 3.6f, -7.5f), 46); }});
  // he turns around
  SHOTS.push_back({26.0f, 27.4f, [=](float t, const Built& w, const Built& k) {
    V3 h = k.headPos; return lookCam(V3(5.6f, 5.8f, -5.6f), h + V3(1.0f, -2.3f, 0), 66); }});
  // REVEAL: they are really there
  SHOTS.push_back({27.4f, 29.6f, [=](float t, const Built& w, const Built& k) {
    float p = prog(t, 27.4f, 29.6f); return lookCam(lerpV(V3(7.3f, 8.2f, 7.7f), V3(7.0f, 7.6f, 7.2f), p), V3(3.4f, 1.6f, 2.2f), 62); }});
  // L9 "Not you."
  SHOTS.push_back({29.6f, 31.0f, [=](float t, const Built& w, const Built& k) {
    V3 h = w.headPos; V3 f = norm(w.head.m * V3(0, 0, 1)); float p = prog(t, 29.6f, 31.0f);
    return lookCam(h + f * mixf(4.4f, 3.6f, p) + V3(0, 0.1f, 0), h + V3(0, -0.4f, 0), 40); }});
  // last look at the ghost
  SHOTS.push_back({31.0f, END, [=](float t, const Built& w, const Built& k) {
    V3 h = k.headPos; V3 f = norm(k.head.m * V3(0, 0, 1)); V3 side = norm(cross(V3(0, 1, 0), f)); float p = prog(t, 31.0f, 32.4f);
    return lookCam(h + f * mixf(2.2f, 1.7f, p) + side * 0.5f + V3(0, 0.25f, 0), h + V3(0, -0.1f, 0), 56); }});
}

Scene buildScene(float t, Cam& cam) {
  Scene S; S.t = t; g_time = t;
  room(S.parts, t);
  static Look W, K, Rk, Dn, Bd; W = walterL; K = kyleL; Rk = rickL; Dn = danaL; Bd = bodyL;
  // ---------------- Walter
  Pose wp; wp.pos = W0 + V3(0, 0.05f, 0.1f); wp.yaw = yawTo(W0, K0); wp.sit = 1; wp.armLp = wp.armRp = -0.75f; wp.armLr = wp.armRr = 0.12f; wp.lean = 0.22f; wp.armRp += 0.05f * std::sin(t * 23) * std::sin(t * 3.1f); wp.armLp += 0.035f * std::sin(t * 19 + 1);
  wp.headYaw = kf(t, {{0, 0.75f}, {1.45f, 0.75f}, {2.3f, 0.f}});
  wp.headPitch = kf(t, {{0, 0.15f}, {1.3f, 0.12f}, {2.3f, 0.f}});
  wp.headRoll = kf(t, {{14.0f, 0}, {14.8f, 0.2f}, {17.5f, 0.2f}, {18.2f, 0}});
  wp.headPitch += 0.015f * std::sin(t * 1.3f) + 0.12f + 0.02f * std::sin(t * 17) * std::sin(t * 2.3f);
  W.face.lidTop = kf(t, {{0, 1.f}, {0.22f, 1.f}, {0.4f, 0.02f}, {6.0f, 0.22f}, {29.6f, 0.22f}, {30.0f, 0.4f}});
  W.face.browRaise = kf(t, {{0, 0.9f}, {1.0f, 0.4f}, {6.5f, 0.2f}, {29.6f, 0.2f}, {30.0f, -0.3f}});
  W.face.browAngle = kf(t, {{0, 0.2f}, {29.6f, 0.1f}, {30.0f, -0.35f}});
  W.face.mouthOpen = talk("L1L3L4L6L7L9", t) * 0.7f; W.face.mouthCurve = -0.4f;
  Built bw = buildChar(S.parts, W, wp);
  // ---------------- Kyle (the ghost)
  Pose kp; float yawW = yawTo(K0, W0);
  V3 start(5.8f, 0, 2.4f); float wk = clampf(t / 1.6f);
  kp.pos = mix3(start, K0, smooth(wk));
  float stride = (t < 1.6f) ? std::sin(t * 9.f) * 0.55f * (1 - smooth((t - 1.2f) / 0.4f)) : 0;
  kp.legLp = stride; kp.legRp = -stride;
  float yawTV = yawTo(K0, TVC) - 2 * PI;   // continuous unwrap
  float yawBack = yawTV + PI;              // facing the bodies behind him
  if (yawTV < yawW - PI) yawTV += 2 * PI, yawBack = yawTV + PI;
  kp.yaw = kf(t, {{0, yawTo(start, K0)}, {1.4f, yawTo(start, K0)}, {1.9f, yawW}, {TURN_TV, yawW}, {TURN_TV + 0.9f, yawTV}, {TURN_BACK, yawTV}, {TURN_BACK + 1.1f, yawTV - PI}});
  kp.headYaw = kf(t, {{3.4f, 0}, {3.8f, 0.7f}, {4.2f, 0.7f}, {4.6f, -0.6f}, {4.9f, -0.6f}, {5.1f, 0}});
  kp.headPitch = kf(t, {{19.5f, 0}, {20.0f, 0.12f}, {TURN_BACK, 0.12f}, {TURN_BACK + 1.1f, 0.35f}});
  float raise = kf(t, {{GUNUP, 0}, {GUNUP + 0.6f, 1}, {TURN_TV, 1}, {TURN_TV + 0.6f, 0.35f}});
  float trem = raise * (0.05f + (t > CUE_L5 ? 0.03f : 0)) * std::sin(t * 41);
  kp.armRp = mixf(-0.35f, -1.45f, raise) + trem; kp.armLp = mixf(0.05f, -1.35f, raise) + trem * 0.8f;
  kp.armRr = mixf(0.05f, -0.18f, raise); kp.armLr = mixf(0.05f, -0.42f, raise);
  if (t < 1.6f) { kp.armLp += -stride * 0.6f; kp.armRp += stride * 0.4f; }
  kp.gun = true;
  Face& kf_ = K.face;
  kf_.eyeScale = kf(t, {{0, 1}, {CUE_L1, 1}, {CUE_L1 + 0.3f, 1.18f}, {6, 1.05f}, {CUE_L4, 1.05f}, {CUE_L4 + 1.5f, 1.2f}, {EYES_TV, 1.1f}, {21, 1.28f}, {TURN_BACK, 1.3f}, {REVEAL, 1.38f}});
  kf_.browRaise = kf(t, {{0, 0}, {CUE_L1 + 0.2f, 0.9f}, {CUE_L2, -0.2f}, {CUE_L4 + 0.8f, 0.8f}, {CUE_L5, -0.6f}, {CUE_L5 + 0.8f, 0.6f}, {21, 1.1f}, {END, 1.2f}});
  kf_.browAngle = kf(t, {{0, 0}, {CUE_L2, -0.6f}, {CUE_L4 + 0.8f, 0.6f}, {CUE_L5, -0.9f}, {CUE_L5 + 0.8f, 0.7f}, {END, 0.9f}});
  kf_.gazeX = kf(t, {{3.4f, 0}, {3.7f, -0.8f}, {4.3f, -0.8f}, {4.5f, 0.8f}, {4.9f, 0.8f}, {5.1f, 0}, {EYES_TV, 0}, {EYES_TV + 0.3f, -0.9f}, {TURN_TV + 0.8f, 0}});
  kf_.gazeY = kf(t, {{19.5f, 0}, {20, -0.3f}, {TURN_BACK + 0.6f, -0.6f}});
  kf_.lidTop = kf(t, {{0, 0.15f}, {CUE_L1, 0.12f}, {CUE_L1 + 0.3f, 0.0f}, {CUE_L5, 0.3f}, {CUE_L5 + 0.6f, 0.02f}});
  kf_.tremble = t > 20 ? 1 : 0;
  kf_.mouthOpen = std::max(talk("L2L5", t), t > 21 ? 0.12f + 0.06f * std::sin(t * 9) : 0.f);
  kf_.mouthCurve = -0.6f;
  for (float bt : {2.7f, 7.9f, 12.2f, 15.4f, 22.8f, 28.6f}) if (t > bt && t < bt + 0.12f) kf_.lidTop = 1;
  for (float bt : {5.6f, 11.2f, 20.4f, 25.0f}) if (t > bt && t < bt + 0.12f) W.face.lidTop = std::max(W.face.lidTop, 0.9f);
  Built bk = buildChar(S.parts, K, kp);
  // ---------------- the partners and the body (unseen by him until he turns; always in the mirror)
  bool inRoom = t >= 20.0f;   // in the room before the camera ever looks that way again: nothing pops in
  size_t first = S.parts.size();
  Pose bp; bp.pos = BODY + V3(0, 0.52f, 0); bp.yaw = 0; bp.pitch = -PI / 2; bp.armLr = 0.4f; bp.armRp = -0.3f; bp.armRr = 0.5f; bp.headPitch = -0.85f; bp.headYaw = 0.15f; bp.legLp = 0.12f;
  buildChar(S.parts, Bd, bp);
  Pose rp; rp.pos = RICK; rp.yaw = yawTo(RICK, BODY + V3(0, 0, -3.5f)); rp.kneel = 1; rp.lean = 0.45f; rp.headPitch = 0.3f; rp.money = true;
  rp.armRp = -0.9f + 0.25f * std::sin(t * 2.2f); rp.armLp = -0.7f; rp.armRr = 0.15f;
  Rk.face.gazeY = -0.6f; Rk.face.browAngle = -0.3f; Rk.face.mouthCurve = -0.3f;
  if (t > CUE_L8 + 0.3f) { rp.headPitch = kf(t, {{CUE_L8 + 0.3f, 0.3f}, {CUE_L8 + 0.8f, -0.05f}}); rp.headYaw = kf(t, {{CUE_L8 + 0.3f, 0}, {CUE_L8 + 0.8f, 0.6f}}); Rk.face.gazeY = 0; Rk.face.gazeX = 0.6f; }
  Built br = buildChar(S.parts, Rk, rp);
  Pose dp; dp.pos = DANA; dp.yaw = yawTo(DANA, BODY + V3(0, 0, -3.5f)); dp.kneel = 1; dp.lean = 0.35f; dp.headPitch = 0.3f; dp.flashlight = true; dp.armLp = -1.1f; dp.armRp = -0.8f;
  dp.headYaw = kf(t, {{CUE_L8 - 0.5f, 0}, {CUE_L8, -0.9f}}); dp.headPitch = kf(t, {{CUE_L8 - 0.5f, 0.3f}, {CUE_L8, -0.1f}});
  Dn.face.mouthOpen = talk("L8", t) * 0.8f; Dn.face.browAngle = kf(t, {{CUE_L8, 0}, {CUE_L8 + 0.4f, 0.5f}}); Dn.face.browRaise = kf(t, {{CUE_L8, 0}, {CUE_L8 + 0.4f, 0.6f}});
  Dn.face.gazeX = kf(t, {{CUE_L8 - 0.5f, 0}, {CUE_L8, -0.5f}});
  Built bd = buildChar(S.parts, Dn, dp);
  for (size_t i = first; i < S.parts.size(); i++) S.parts[i].reflectOnly = !inRoom;
  // ---------------- lights
  S.hasSpot = true; S.spot.pos = V3(-17, 12.5f, 1.2f); S.spot.dir = norm(V3(1.2f, -0.2f, 0.6f) - S.spot.pos);
  S.spot.col = V3(0.55f, 0.72f, 1.25f) * 2.6f; S.spot.cosIn = std::cos(0.2f); S.spot.cosOut = std::cos(0.32f);
  float fl = 1 + 0.04f * std::sin(t * 17) * std::sin(t * 5.3f);
  S.points.push_back({V3(-6.6f, 4.6f, -5.8f), V3(2.6f, 1.45f, 0.6f) * 0.9f * fl, 0.12f});   // lamp
  S.points.push_back({V3(11, 6, 3), V3(3.0f, 1.6f, 0.7f) * 1.1f, 0.05f});                       // hall
  S.points.push_back({V3(TVC.x + 1.6f, TVC.y - 1.0f, MIRZ + .3f), V3(1.2f, 0.05f, 0.05f), 2.f});   // standby LED
  S.points.push_back({V3(2.8f, 7.5f, 1.5f), V3(0.35f, 0.42f, 0.6f) * 0.5f, 0.02f});              // cold fill
  if (inRoom) S.points.push_back({bd.handL * V3(0, -0.4f, 0.5f), V3(2.4f, 2.2f, 1.9f) * 0.35f, 0.3f});   // flashlight
  if (t >= 18.4f && t < 27.4f) S.points.push_back({V3(4.2f, 6.5f, 0.6f), V3(2.0f, 1.8f, 1.6f) * 1.3f, 0.06f});   // the reflected group must read clearly
  // ---------------- breath (cold room): only the living fog
  auto breathe = [&](const Built& b, const char* keys, float period, float phase, bool visible) {
    if (!visible) return;
    V3 m = b.mouth * V3(0, 0, 0); V3 f = norm(b.head.m * V3(0, 0, 1));
    for (float t0 = -2; t0 < t + 0.01f; t0 += 0.1f) {
      float a = t - t0; if (a > 1.8f) continue;
      bool born = false;
      if (speaking(keys, t0) && std::fmod(t0 + 10.05f, 0.3f) < 0.1f) born = true;
      if (std::fmod(t0 + phase + 100, period) < 0.1f) born = true;
      if (born) addPuff(S.puffs, m, f, a, 1.7f, speaking(keys, t0) ? 1.f : 0.8f);
    }
  };
  breathe(bw, "L1L3L4L6L7L9", 2.8f, 0.4f, true);
  breathe(br, "-", 2.4f, 1.1f, inRoom);
  breathe(bd, "L8", 2.6f, 0.2f, inRoom);
  // light the puffs by the moon beam + lamp
  for (Puff& p : S.puffs) {
    V3 L = norm(S.spot.pos - p.c); float cone = sstep(S.spot.cosOut, S.spot.cosIn, dot(-L, norm(S.spot.dir)));
    p.col = V3(0.4f, 0.44f, 0.52f) + S.spot.col * (0.06f * cone) + V3(0.12f, 0.07f, 0.03f) * clampf(1 - len(p.c - V3(-6.6f, 4.6f, -5.8f)) / 7);
  }
  S.mirror.on = false; S.mirror.z = MIRZ;
  S.hemiSky = V3(0.05f, 0.065f, 0.1f) * 1.4f; S.hemiGround = V3(0.03f, 0.02f, 0.015f);
  S.fogCol = V3(0.012f, 0.016f, 0.028f); S.fogDen = 0.018f; S.beamDen = 0.35f;
  S.exposure = 1.0f;
  S.fade = t < 0.15f ? t / 0.15f : (t > FADE ? clampf(1 - (t - FADE) / (BLACK - FADE)) : 1.f);
  // camera
  for (const Shot& s : SHOTS) if (t >= s.t0 && t < s.t1) { cam = s.cam(t, bw, bk); break; }
  if (t >= SHOTS.back().t1) cam = SHOTS.back().cam(t, bw, bk);
  // the TV mirror pass is only needed when the screen can be in view
  if (t >= 18.4f && t < 26.0f) S.mirror.on = true;
  return S;
}

int main(int argc, char** argv) {
  int W = argc > 1 ? atoi(argv[1]) : 1080, H = argc > 2 ? atoi(argv[2]) : 1920;
  int first = argc > 3 ? atoi(argv[3]) : 0, count = argc > 4 ? atoi(argv[4]) : (int)(END * FPS);
  int ss = argc > 5 ? atoi(argv[5]) : 2;
  setupCast(); setupShots();
  Renderer R; R.W = W; R.H = H; R.SS = ss;
  std::vector<uint8_t> rgb;
  for (int fr = first; fr < first + count; fr++) {
    float t = fr / FPS; Cam cam;
    if (t >= BLACK) { rgb.assign((size_t)W * H * 3, 0); fwrite(rgb.data(), 1, rgb.size(), stdout); continue; }
    Scene S = buildScene(t, cam);
    R.render(S, cam, rgb);
    fwrite(rgb.data(), 1, rgb.size(), stdout);
    fprintf(stderr, "frame %d\n", fr);
  }
}
