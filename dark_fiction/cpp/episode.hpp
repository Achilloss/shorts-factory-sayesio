// Episode framework: an episode includes its generated meta.hpp + lines.hpp, then this file, and defines
//   void setup();   Scene build(float t);   (fills BUILT[...] for cameras)   and pushes SHOTS.
#pragma once
#include "chars.hpp"
#include <cstdlib>
#include <deque>
float g_time = 0;
const float PI = 3.14159265f, FPS = 30.f;

// ------------------------------------------------------------ dialogue helpers
inline const LineData* lineOf(const char* key) { for (const LineData& L : LINES) if (!std::strcmp(L.key, key)) return &L; return nullptr; }
inline bool hasKey(const char* keys, const char* key) {   // keys like "L1 L3 L10" (space separated)
  size_t n = std::strlen(key); const char* p = keys;
  while ((p = std::strstr(p, key))) { if ((p == keys || p[-1] == ' ') && (p[n] == 0 || p[n] == ' ')) return true; p += n; }
  return false;
}
inline float talk(const char* keys, float t) {
  float m = 0;
  for (int i = 0; i < NCUES; i++) {
    if (!hasKey(keys, CUES[i].key)) continue; const LineData* L = lineOf(CUES[i].key); if (!L) continue;
    float a = t - CUES[i].t; if (a < 0 || a > L->dur) continue;
    float fi = a / L->dur * (L->n - 1); int k = (int)fi; float f = fi - k;
    m = std::max(m, mixf(L->env[k], L->env[std::min(k + 1, L->n - 1)], f) * (0.75f + 0.25f * std::sin(a * 31.f)));
  }
  return m;
}
inline bool speaking(const char* keys, float t, float pad = 0) {
  for (int i = 0; i < NCUES; i++) if (hasKey(keys, CUES[i].key)) { const LineData* L = lineOf(CUES[i].key); if (L && t > CUES[i].t - pad && t < CUES[i].t + L->dur + pad) return true; }
  return false;
}
inline float cue(const char* key) { for (int i = 0; i < NCUES; i++) if (!std::strcmp(CUES[i].key, key)) return CUES[i].t; return 0; }
inline float cueEnd(const char* key) { const LineData* L = lineOf(key); return cue(key) + (L ? L->dur : 0); }
inline void blinkFace(Face& f, float t, float seed) {
  float per = 2.6f + 1.7f * hash1(seed); float ph = std::fmod(t + seed * 1.37f, per);
  if (ph < 0.12f) f.lidTop = std::max(f.lidTop, 0.95f);
}

// ------------------------------------------------------------ 5x7 pixel font for in-world signs and screens
inline const uint8_t* glyph(char ch) {
  static const uint8_t G[][7] = {
    {0x0E,0x11,0x11,0x1F,0x11,0x11,0x11},{0x1E,0x11,0x11,0x1E,0x11,0x11,0x1E},{0x0E,0x11,0x10,0x10,0x10,0x11,0x0E},{0x1E,0x11,0x11,0x11,0x11,0x11,0x1E},
    {0x1F,0x10,0x10,0x1E,0x10,0x10,0x1F},{0x1F,0x10,0x10,0x1E,0x10,0x10,0x10},{0x0E,0x11,0x10,0x17,0x11,0x11,0x0F},{0x11,0x11,0x11,0x1F,0x11,0x11,0x11},
    {0x0E,0x04,0x04,0x04,0x04,0x04,0x0E},{0x07,0x02,0x02,0x02,0x02,0x12,0x0C},{0x11,0x12,0x14,0x18,0x14,0x12,0x11},{0x10,0x10,0x10,0x10,0x10,0x10,0x1F},
    {0x11,0x1B,0x15,0x15,0x11,0x11,0x11},{0x11,0x11,0x19,0x15,0x13,0x11,0x11},{0x0E,0x11,0x11,0x11,0x11,0x11,0x0E},{0x1E,0x11,0x11,0x1E,0x10,0x10,0x10},
    {0x0E,0x11,0x11,0x11,0x15,0x12,0x0D},{0x1E,0x11,0x11,0x1E,0x14,0x12,0x11},{0x0F,0x10,0x10,0x0E,0x01,0x01,0x1E},{0x1F,0x04,0x04,0x04,0x04,0x04,0x04},
    {0x11,0x11,0x11,0x11,0x11,0x11,0x0E},{0x11,0x11,0x11,0x11,0x11,0x0A,0x04},{0x11,0x11,0x11,0x15,0x15,0x15,0x0A},{0x11,0x11,0x0A,0x04,0x0A,0x11,0x11},
    {0x11,0x11,0x0A,0x04,0x04,0x04,0x04},{0x1F,0x01,0x02,0x04,0x08,0x10,0x1F}};
  static const uint8_t D[][7] = {
    {0x0E,0x11,0x13,0x15,0x19,0x11,0x0E},{0x04,0x0C,0x04,0x04,0x04,0x04,0x0E},{0x0E,0x11,0x01,0x02,0x04,0x08,0x1F},{0x1F,0x02,0x04,0x02,0x01,0x11,0x0E},
    {0x02,0x06,0x0A,0x12,0x1F,0x02,0x02},{0x1F,0x10,0x1E,0x01,0x01,0x11,0x0E},{0x06,0x08,0x10,0x1E,0x11,0x11,0x0E},{0x1F,0x01,0x02,0x04,0x08,0x08,0x08},
    {0x0E,0x11,0x11,0x0E,0x11,0x11,0x0E},{0x0E,0x11,0x11,0x0F,0x01,0x02,0x0C}};
  static const uint8_t SP[7] = {0}, DOT[7] = {0,0,0,0,0,0x0C,0x0C}, COM[7] = {0,0,0,0,0x0C,0x04,0x08}, EX[7] = {4,4,4,4,4,0,4},
    QU[7] = {0x0E,0x11,0x01,0x02,0x04,0,0x04}, COL[7] = {0,0x0C,0x0C,0,0x0C,0x0C,0}, DASH[7] = {0,0,0,0x1F,0,0,0}, AP[7] = {4,4,8,0,0,0,0},
    PCT[7] = {0x18,0x19,0x02,0x04,0x08,0x13,0x03}, DOL[7] = {0x04,0x0F,0x14,0x0E,0x05,0x1E,0x04}, LP[7] = {2,4,8,8,8,4,2}, RP[7] = {8,4,2,2,2,4,8},
    SL[7] = {0,1,2,4,8,0x10,0}, AMP[7] = {0x0C,0x12,0x14,0x08,0x15,0x12,0x0D}, PL[7] = {0,4,4,0x1F,4,4,0}, HT[7] = {0,0x0A,0x1F,0x1F,0x0E,0x04,0},
    LT[7] = {2,4,8,0x10,8,4,2}, GT[7] = {8,4,2,1,2,4,8}, EQ[7] = {0,0,0x1F,0,0x1F,0,0}, HASH[7] = {0x0A,0x0A,0x1F,0x0A,0x1F,0x0A,0x0A};
  if (ch >= 'a' && ch <= 'z') ch -= 32;
  if (ch >= 'A' && ch <= 'Z') return G[ch - 'A'];
  if (ch >= '0' && ch <= '9') return D[ch - '0'];
  switch (ch) { case '.': return DOT; case ',': return COM; case '!': return EX; case '?': return QU; case ':': return COL; case '-': return DASH; case '\'': return AP;
    case '%': return PCT; case '$': return DOL; case '(': return LP; case ')': return RP; case '/': return SL; case '&': return AMP; case '+': return PL; case '*': return HT;
    case '<': return LT; case '>': return GT; case '=': return EQ; case '#': return HASH; }
  return SP;
}
// text block: lines split by '|', drawn centered in [0,1]^2 (u right, v up). Returns coverage 0..1.
inline float textMask(const std::string& s, float u, float v, float aspect = 1.6f, float pad = 0.08f) {   // aspect = width / height of the face
  std::vector<std::string> L; { std::string cur; for (char c : s) { if (c == '|') { L.push_back(cur); cur.clear(); } else cur += c; } L.push_back(cur); }
  size_t mx = 1; for (auto& l : L) mx = std::max(mx, l.size());
  float cw = 6, ch = 9; float bw = mx * cw - 1, bh = L.size() * ch - 2;
  float sc = std::min(aspect * (1 - 2 * pad) / bw, (1 - 2 * pad) / bh);   // world units (height = 1) per font pixel
  float x = (u - 0.5f) * aspect / sc + bw / 2, y = (0.5f - v) / sc + bh / 2;
  if (x < 0 || y < 0 || x >= bw || y >= bh) return 0;
  int li = (int)(y / ch); float ly = y - li * ch; if (ly >= 7 || li >= (int)L.size()) return 0;
  const std::string& l = L[li]; float off = (mx - l.size()) * cw / 2; float lx = x - off; if (lx < 0) return 0;
  int ci = (int)(lx / cw); if (ci >= (int)l.size()) return 0; float gx = lx - ci * cw; if (gx >= 5) return 0;
  const uint8_t* g = glyph(l[ci]); return (g[(int)ly] >> (4 - (int)gx)) & 1 ? 1.f : 0.f;
}

// ------------------------------------------------------------ materials
enum EpKind { SIGN = 60, SCREEN, TILE, CONCRETE, GRASS, ASPHALT, METAL, WOOD, PLASTER, SKY, STONE, FABRIC, CARPET, WATER, SOIL, LEAVES, BRICK };
std::function<bool(const Scene&, const Part&, const GB&, V3&, V3&, float&, float&, V3&)> g_epMat;   // optional episode hook

V3 materialColor(const Scene& S, const Part& pt, const GB& g, V3& emis, float& spec, float& shin, V3& n) {
  emis = pt.emis; V3 p = g.p, l = g.l;
  if (g_epMat) { V3 out; if (g_epMat(S, pt, g, out, emis, spec, shin, n)) return out; }
  auto wallU = [&]() { return std::fabs(n.x) > 0.5f ? p.z : p.x; };
  switch (pt.kind) {
    case HEAD: {
      float u, v, w;
      if (pt.face && headUV(l, u, v, w)) return mix3(pt.col, drawFace(*pt.face, u, v, pt.face->skin), w);
      return pt.col;
    }
    case TORSO: {
      V3 c = pt.col; float front = sstep(0.7f, 0.9f, l.z);
      if (pt.pattern == 1) {   // cardigan over shirt
        c = mix3(c, pt.col2, (1 - sstep(0.2f, 0.24f, std::fabs(l.x))) * front);
        for (int k = 0; k < 4; k++) { float d = std::hypot(l.x - 0.3f, l.y - (0.55f - k * 0.38f)); c = mix3(c, hex(0x5a4020), front * (1 - sstep(0.04f, 0.06f, d))); }
        c = c * (0.88f + 0.12f * std::sin(l.y * 70));
      } else if (pt.pattern == 2) {   // hoodie
        float pocket = (1 - sstep(0.55f, 0.58f, std::fabs(l.x))) * (1 - sstep(-0.35f, -0.3f, l.y)) * sstep(-0.95f, -0.9f, l.y);
        c = mix3(c, pt.col * 0.72f, pocket * front);
        for (int s = -1; s <= 1; s += 2) c = mix3(c, pt.col2, front * (1 - sstep(0.02f, 0.035f, std::fabs(l.x - s * 0.16f))) * sstep(0.35f, 0.4f, l.y));
      } else if (pt.pattern == 3) {   // zip jacket + chest stripe
        c = mix3(c, hex(0xc0c0c8), (1 - sstep(0.015f, 0.03f, std::fabs(l.x))) * front);
        c = mix3(c, pt.col2, 1 - sstep(0.06f, 0.09f, std::fabs(l.y - 0.25f)));
      } else if (pt.pattern == 4) {   // suit: lapels (col2 = shirt), tie (textCol)
        float v = (l.y + 1) * 0.5f; float shirt = (1 - sstep(0.0f, 0.02f, std::fabs(l.x) - (0.06f + 0.34f * v))) * sstep(0.35f, 0.4f, v);
        c = mix3(c, pt.col2, shirt * front);
        float tie = (1 - sstep(0.06f, 0.08f, std::fabs(l.x) - 0.02f * (1 - v))) * sstep(0.05f, 0.1f, v); c = mix3(c, pt.textCol, tie * front * sstep(0.35f, 0.4f, v + 0.6f));
      } else if (pt.pattern == 5) {   // coat / lab coat: open front, col2 inside, pockets
        c = mix3(c, pt.col2, (1 - sstep(0.12f, 0.16f, std::fabs(l.x))) * front);
        for (int s = -1; s <= 1; s += 2) c = mix3(c, c * 0.85f, front * (1 - sstep(0.0f, 0.02f, std::max(std::fabs(l.x - s * 0.55f) - 0.2f, std::fabs(l.y + 0.5f) - 0.15f))));
      } else if (pt.pattern == 6) {   // stripes (prison / sailor)
        c = mix3(c, pt.col2, sstep(-0.1f, 0.1f, std::sin(l.y * 9)));
      } else if (pt.pattern == 7) {   // dress / apron: col2 lower half
        c = mix3(c, pt.col2, sstep(-0.1f, -0.05f, -l.y));
      } else if (pt.pattern == 8) {   // uniform: badge + pocket flaps
        for (int s = -1; s <= 1; s += 2) c = mix3(c, c * 0.8f, front * (1 - sstep(0.0f, 0.02f, std::max(std::fabs(l.x - s * 0.45f) - 0.22f, std::fabs(l.y - 0.35f) - 0.12f))));
        c = mix3(c, hex(0xe0b030), front * (1 - sstep(0.07f, 0.09f, std::hypot(l.x + 0.45f, l.y - 0.62f))));
      }
      return c;
    }
    case LIMB: return l.y < -1 + 2 * pt.skinFrac ? pt.col2 : pt.col;
    case FLOOR: {
      float pz = p.z / 1.1f; int row = (int)std::floor(pz); float off = hash1(row * 7.3f) * 6;
      float px = (p.x + off) / 5.5f; int col = (int)std::floor(px);
      float seam = std::min(std::fabs(pz - std::round(pz)), std::fabs(px - std::round(px)) * 5.f);
      spec = 0.35f; shin = 40;
      return pt.col * (0.75f + 0.5f * hash2(row, col)) * (0.4f + 0.6f * sstep(0.0f, 0.04f, seam));
    }
    case TILE: { float a = p.x / 2.f, b = p.z / 2.f; float s = std::min(std::fabs(a - std::round(a)), std::fabs(b - std::round(b))); spec = 0.5f; shin = 60;
      int ch = ((int)std::floor(a) + (int)std::floor(b)) & 1; return mix3(pt.col, pt.col2, pt.pattern ? ch : 0) * (0.92f + 0.08f * hash2(std::floor(a), std::floor(b))) * (0.55f + 0.45f * sstep(0.01f, 0.03f, s)); }
    case CARPET: return pt.col * (0.85f + 0.15f * vnoise(p.x * 9, p.z * 9));
    case WALL: {
      float u = wallU(); float st = std::sin(u * 2.4f), dam = std::sin(u * 7.2f) * std::sin(p.y * 4.8f);
      V3 c = mix3(pt.col, pt.col2, sstep(0.2f, 0.4f, st)) * (0.92f + 0.08f * sstep(0.3f, 0.5f, dam));
      if (p.y < 1.0f && pt.pattern == 0) c = c * 0.45f; return c;
    }
    case PLASTER: { float u = wallU(); return pt.col * (0.9f + 0.1f * vnoise(u * 2, p.y * 2)) * (p.y < 0.9f ? 0.7f : 1.f); }
    case CONCRETE: { float u = std::fabs(n.y) > 0.5f ? p.x : wallU(); float w = std::fabs(n.y) > 0.5f ? p.z : p.y; return pt.col * (0.8f + 0.2f * vnoise(u * 1.5f, w * 1.5f) + 0.06f * vnoise(u * 12, w * 12)); }
    case BRICK: { float u = wallU(); float r = p.y / 0.7f; int ri = (int)std::floor(r); float b = u / 1.6f + (ri & 1) * 0.5f; float s = std::min(std::fabs(r - std::round(r)) * 0.7f, std::fabs(b - std::round(b)) * 1.6f);
      return (s < 0.05f ? pt.col2 : pt.col * (0.8f + 0.3f * hash2(ri, std::floor(b)))); }
    case GRASS: return pt.col * (0.7f + 0.5f * vnoise(p.x * 3, p.z * 3)) * (0.9f + 0.2f * hash2(std::floor(p.x * 30), std::floor(p.z * 30)));
    case SOIL: return pt.col * (0.7f + 0.4f * vnoise(p.x * 4, p.z * 4));
    case LEAVES: return pt.col * (0.6f + 0.6f * vnoise(p.x * 5 + p.y, p.z * 5 - p.y));
    case ASPHALT: { V3 c = pt.col * (0.8f + 0.3f * hash2(std::floor(p.x * 40), std::floor(p.z * 40))); spec = 0.5f; shin = 30;
      if (pt.pattern == 1) { float m = std::fabs(p.x - pt.xf.t.x); if (m < 0.12f && std::fmod(std::fabs(p.z) + 100, 6.f) < 3.f) c = hex(0xe8d070); } return c; }
    case METAL: spec = 0.9f; shin = 70; return pt.col;
    case WOOD: return pt.col * (0.8f + 0.2f * std::sin((std::fabs(n.y) > 0.5f ? p.x : wallU()) * 6 + vnoise(p.y * 3, p.x) * 4));
    case STONE: return pt.col * (0.7f + 0.3f * vnoise(p.x * 2 + p.z, p.y * 2)) * (0.9f + 0.1f * hash2(std::floor(p.x * 8), std::floor(p.y * 8 + p.z * 8)));
    case FABRIC: case VELVET: { float sh = std::pow(1 - std::fabs(n.y), 2); spec = 0.05f; return pt.col * (0.8f + 0.4f * sh); }
    case SHADE: { emis = pt.emis * (0.92f + 0.08f * std::sin(S.t * 13) * std::sin(S.t * 7.1f)); return pt.col; }
    case SKY: { emis = mix3(pt.col, pt.col2, clampf((p.y - pt.xf.t.y) / (pt.h.y * 2) + 0.5f)); return V3(); }
    case WATER: spec = 1.f; shin = 120; return pt.col * (0.8f + 0.2f * std::sin(p.x * 3 + S.t) * std::sin(p.z * 2.5f - S.t * 0.7f));
    case GLASSWIN: {
      V3 c = mix3(pt.col, pt.col2, clampf((p.y - 3) / 5)); emis = c; return V3();
    }
    case BOOKS: { float u = wallU(); int b = (int)std::floor(u * 3.3f + std::floor(p.y / 1.3f) * 5);
      const uint32_t pal[] = {0xb02a2a, 0x2a6ab0, 0xe0a030, 0x2a8a5a, 0x7a3aa0, 0xd06a2a, 0xe0d8c0};
      float edge = std::fabs(u * 3.3f + std::floor(p.y / 1.3f) * 5 - b - 0.5f); return hex(pal[(int)(hash1(b) * 7) % 7]) * (edge > 0.44f ? 0.4f : 1.f); }
    case MIRROR: spec = 0.9f; shin = 120; return hex(0x050608);
    case MONEY: return pt.col * ((std::fabs(l.x) > 0.8f || std::fabs(l.y) > 0.7f) ? 0.7f : 1.f);
    case RUG: {
      float b = std::max(std::fabs(l.x), std::fabs(l.z)); V3 c = pt.col; if (b > 0.82f) c = pt.col2; if (b > 0.88f && b < 0.92f) c = hex(0xe0b040);
      if (b < 0.78f) c = mix3(c, pt.col2, 0.5f * sstep(0.6f, 0.9f, std::sin((std::fabs(l.x * 2) + std::fabs(l.z * 2)) * 9))); return c;
    }
    case SIGN: case SCREEN: {
      // text on the face whose normal is local +z (or +y for flat signs with pattern 1)
      float u, v, w, asp;
      if (pt.pattern == 1) { u = (l.x + 1) / 2; v = (-l.z + 1) / 2; w = sstep(0.05f, 0.25f, l.y); asp = pt.h.x / pt.h.z; }
      else { u = (l.x + 1) / 2; v = (l.y + 1) / 2; w = sstep(0.05f, 0.25f, l.z); asp = pt.h.x / pt.h.y; }
      float m = w * textMask(pt.text, u, v, asp);
      if (pt.kind == SCREEN) {
        float scan = 0.85f + 0.15f * std::sin(v * 300 + S.t * 8);
        emis = (pt.emis + (pt.textCol - pt.emis) * m) * scan * w + pt.emis * 0.2f * (1 - w); return pt.col * 0.2f;
      }
      return mix3(pt.col, pt.textCol, m);
    }
  }
  return pt.col;
}

// ------------------------------------------------------------ sets
inline Part box(V3 c, V3 h, V3 col, int kind = PLAIN, float r = 0.04f, int res = 3) { Part p = P(h, r, T(c), col, kind, res); return p; }
inline Part boxR(V3 c, V3 h, float yaw, V3 col, int kind = PLAIN, float r = 0.04f) { Part p = P(h, r, TR(c, rotY(yaw)), col, kind, 3); return p; }
inline Part sign(V3 c, V3 h, float yaw, V3 bg, V3 fg, const std::string& txt, bool screen = false, V3 glow = V3()) {
  Part p = P(h, 0.02f, TR(c, rotY(yaw)), bg, screen ? SCREEN : SIGN, 2); p.text = txt; p.textCol = fg; p.emis = glow; return p;
}
// a room centred at c (floor at c.y), half sizes hx, hz, height h. door: wall index 0 back(-z) 1 right(+x) 2 left(-x) 3 front(+z), -1 none.
struct RoomOpt { int floorKind = FLOOR, wallKind = WALL; V3 floor = hex(0x6a3a20), wallA = hex(0x2a4a46), wallB = hex(0x22403c), ceil = hex(0x1a1614);
  int door = -1; float doorOff = 0, doorW = 3.0f, doorH = 7.0f; int window = -1; float winOff = 0, winW = 4, winY0 = 3, winY1 = 7.5f; V3 sky0 = hex(0x0a1430), sky1 = hex(0x2a3c70); bool frontWall = true; bool ceiling = true; int wallPattern = 0; };
inline void addRoom(std::vector<Part>& o, V3 c, float hx, float hz, float h, const RoomOpt& R) {
  Part f = P(V3(hx, .2f, hz), .02f, T(c + V3(0, -.2f, 0)), R.floor, R.floorKind, 2); f.col2 = R.floor * 0.6f; o.push_back(f);
  if (R.ceiling) { Part cl = P(V3(hx, .2f, hz), .02f, T(c + V3(0, h + .2f, 0)), R.ceil, PLAIN, 2); cl.noShadow = true; o.push_back(cl); }
  auto wall = [&](V3 ctr, V3 hh) { Part p = P(hh, .02f, T(ctr), R.wallA, R.wallKind, 2); p.col2 = R.wallB; p.spec = 0.08f; p.pattern = R.wallPattern; o.push_back(p); };
  for (int w = 0; w < 4; w++) {
    if (w == 3 && !R.frontWall) continue;
    bool alongX = (w == 0 || w == 3); float L = alongX ? hx : hz; float s = (w == 0 || w == 2) ? -1.f : 1.f;
    auto at = [&](float along, float y) { return alongX ? c + V3(along, y, s * (hz + .2f)) : c + V3(s * (hx + .2f), y, along); };
    auto hh = [&](float halfAlong, float halfY) { return alongX ? V3(halfAlong, halfY, .2f) : V3(.2f, halfY, halfAlong); };
    bool hasDoor = R.door == w, hasWin = R.window == w;
    if (!hasDoor && !hasWin) { wall(at(0, h / 2), hh(L, h / 2)); continue; }
    float o0 = hasDoor ? R.doorOff : R.winOff, ow = (hasDoor ? R.doorW : R.winW) / 2;
    float y0 = hasDoor ? 0 : R.winY0, y1 = hasDoor ? R.doorH : R.winY1;
    float a0 = -L, a1 = o0 - ow, b0 = o0 + ow, b1 = L;
    if (a1 > a0) wall(at((a0 + a1) / 2, h / 2), hh((a1 - a0) / 2, h / 2));
    if (b1 > b0) wall(at((b0 + b1) / 2, h / 2), hh((b1 - b0) / 2, h / 2));
    wall(at(o0, (y1 + h) / 2), hh(ow, (h - y1) / 2));
    if (y0 > 0) wall(at(o0, y0 / 2), hh(ow, y0 / 2));
    if (hasWin) {
      V3 gc = alongX ? c + V3(o0, (y0 + y1) / 2, s * (hz + .35f)) : c + V3(s * (hx + .35f), (y0 + y1) / 2, o0);
      Part g = P(alongX ? V3(ow, (y1 - y0) / 2, .05f) : V3(.05f, (y1 - y0) / 2, ow), .01f, T(gc), R.sky0, GLASSWIN, 2); g.col2 = R.sky1; g.noShadow = true; o.push_back(g);
      V3 fc = alongX ? c + V3(o0, (y0 + y1) / 2, s * (hz + .05f)) : c + V3(s * (hx + .05f), (y0 + y1) / 2, o0);
      o.push_back(P(alongX ? V3(.08f, (y1 - y0) / 2, .1f) : V3(.1f, (y1 - y0) / 2, .08f), .02f, T(fc), hex(0xe8e0d0)));
      o.push_back(P(alongX ? V3(ow, .08f, .1f) : V3(.1f, .08f, ow), .02f, T(fc), hex(0xe8e0d0)));
    }
  }
}

// ------------------------------------------------------------ cameras and shots
inline Cam lookCam(V3 pos, V3 tgt, float fov, float roll = 0) { Cam c; c.pos = pos; c.tgt = tgt; c.fov = fov; c.roll = roll; return c; }
inline V3 fwdOf(const Built& b) { V3 f = b.head.m * V3(0, 0, 1); f.y = 0; return norm(f); }
// in front of a character's face: dist along facing, side offset, height offset, target drop
inline Cam faceCam(const Built& b, float dist, float side = 0, float up = 0, float fov = 46, float drop = 0.6f) {
  V3 f = fwdOf(b), s = norm(cross(V3(0, 1, 0), f)); V3 h = b.headPos;
  return lookCam(h + f * dist + s * side + V3(0, up, 0), h - V3(0, drop, 0), fov);
}
inline Cam overShoulder(const Built& from, const Built& to, float back = 2.4f, float side = 1.8f, float up = 0.5f, float fov = 48, float drop = 0.7f) {
  V3 d = to.headPos - from.headPos; d.y = 0; d = norm(d); V3 s = norm(cross(V3(0, 1, 0), d));
  return lookCam(from.headPos - d * back - s * side + V3(0, up, 0), to.headPos - V3(0, drop, 0), fov);
}
inline float prog(float t, float a, float b) { return clampf((t - a) / (b - a)); }
inline V3 lerpV(V3 a, V3 b, float k) { return mix3(a, b, smooth(k)); }
struct Shot { float t0, t1; std::function<Cam(float)> cam; };
std::vector<Shot> SHOTS;
std::map<std::string, Built> BUILT;
inline void shot(float t0, float t1, std::function<Cam(float)> f) { SHOTS.push_back({t0, t1, f}); }
// Parts keep a pointer to their Look's Face, so every Look used in a frame must outlive build(): always build characters with put().
std::deque<Look> LOOKPOOL;
inline Built put(Scene& S, const char* name, const Look& L, const Pose& p) { LOOKPOOL.push_back(L); Built b = buildChar(S.parts, LOOKPOOL.back(), p); BUILT[name] = b; return b; }

// breath puffs (cold scenes)
inline void breathe(Scene& S, const Built& b, const char* keys, float t, float period, float phase, float bright = 0.4f) {
  V3 m = b.mouth * V3(0, 0, 0); V3 f = norm(b.head.m * V3(0, 0, 1));
  for (float t0 = std::floor((t - 1.8f) * 10) / 10; t0 < t + 0.01f; t0 += 0.1f) {
    float a = t - t0; bool sp = speaking(keys, t0);
    bool born = (sp && std::fmod(t0 + 10.05f, 0.3f) < 0.1f) || std::fmod(t0 + phase + 100.05f, period) < 0.1f;
    if (born) addPuff(S.puffs, m, f, a, 1.7f, sp ? 1.f : 0.8f);
  }
  for (auto& p : S.puffs) p.col = V3(bright, bright * 1.08f, bright * 1.25f);
}

// ------------------------------------------------------------ program
void setup();
Scene build(float t);
int main(int argc, char** argv) {
  int W = argc > 1 ? atoi(argv[1]) : 1080, H = argc > 2 ? atoi(argv[2]) : 1920;
  int first = argc > 3 ? atoi(argv[3]) : 0, count = argc > 4 ? atoi(argv[4]) : (int)(END * FPS);
  int ss = argc > 5 ? atoi(argv[5]) : 2;
  setup();
  Renderer R; R.W = W; R.H = H; R.SS = ss; std::vector<uint8_t> rgb;
  for (int fr = first; fr < first + count; fr++) {
    float t = fr / FPS; g_time = t;
    if (t >= BLACK) { rgb.assign((size_t)W * H * 3, 0); fwrite(rgb.data(), 1, rgb.size(), stdout); continue; }
    LOOKPOOL.clear(); Scene S = build(t); S.t = t;
    Cam cam; bool got = false;
    for (const Shot& s : SHOTS) if (t >= s.t0 && t < s.t1) { cam = s.cam(t); got = true; break; }
    if (!got) cam = SHOTS.back().cam(t);
    if (S.fade == 1.f) S.fade = t < 0.12f ? t / 0.12f : (t > FADE ? clampf(1 - (t - FADE) / (BLACK - FADE)) : 1.f);
    R.render(S, cam, rgb);
    fwrite(rgb.data(), 1, rgb.size(), stdout);
    fprintf(stderr, "frame %d\n", fr);
  }
}
