// Dark Fiction C++ engine: a small software renderer for toy-block (Roblox-like) characters with
// procedural, expressive faces. No textures, no photos: every face is drawn from shapes at shading time.
// Pipeline per frame: shadow map -> G-buffer raster (supersampled) -> deferred shading (spot + points + hemi + SSAO)
// -> optional planar mirror pass -> downsample -> volumetric light, breath puffs -> bloom, grade, grain -> RGB24 stdout.
#pragma once
#include <cmath>
#include <cstdio>
#include <cstdint>
#include <cstring>
#include <vector>
#include <map>
#include <tuple>
#include <thread>
#include <functional>
#include <algorithm>
#include <string>
#include <mutex>
constexpr float PI_F = 3.14159265f;

// ============================================================ math
struct V3 { float x = 0, y = 0, z = 0; V3() {} V3(float a, float b, float c) : x(a), y(b), z(c) {} };
inline V3 operator+(V3 a, V3 b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
inline V3 operator-(V3 a, V3 b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
inline V3 operator*(V3 a, float s) { return {a.x * s, a.y * s, a.z * s}; }
inline V3 operator*(float s, V3 a) { return a * s; }
inline V3 operator*(V3 a, V3 b) { return {a.x * b.x, a.y * b.y, a.z * b.z}; }
inline V3 operator/(V3 a, float s) { return a * (1.f / s); }
inline V3 operator-(V3 a) { return {-a.x, -a.y, -a.z}; }
inline V3& operator+=(V3& a, V3 b) { a = a + b; return a; }
inline float dot(V3 a, V3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
inline V3 cross(V3 a, V3 b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
inline float len(V3 a) { return std::sqrt(dot(a, a)); }
inline V3 norm(V3 a) { float l = len(a); return l > 1e-12f ? a / l : V3(0, 1, 0); }
inline float clampf(float x, float a = 0, float b = 1) { return x < a ? a : x > b ? b : x; }
inline float mixf(float a, float b, float t) { return a + (b - a) * t; }
inline V3 mix3(V3 a, V3 b, float t) { return a + (b - a) * t; }
inline float smooth(float x) { x = clampf(x); return x * x * (3 - 2 * x); }
inline float sstep(float a, float b, float x) { return smooth((x - a) / (b - a)); }
inline V3 hex(uint32_t h) { auto c = [](uint32_t v) { float f = v / 255.f; return std::pow(f, 2.2f); }; return {c(h >> 16 & 255), c(h >> 8 & 255), c(h & 255)}; }
inline float hash1(float n) { float s = std::sin(n * 12.9898f) * 43758.5453f; return s - std::floor(s); }
inline float hash2(float x, float y) { return hash1(x * 1.7f + y * 113.1f); }
inline float vnoise(float x, float y) {
  float ix = std::floor(x), iy = std::floor(y), fx = x - ix, fy = y - iy; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy);
  return mixf(mixf(hash2(ix, iy), hash2(ix + 1, iy), fx), mixf(hash2(ix, iy + 1), hash2(ix + 1, iy + 1), fx), fy);
}
// keyframes: piecewise smooth interpolation through (t, v) pairs
inline float kf(float t, std::initializer_list<std::pair<float, float>> k) {
  auto b = k.begin(); if (t <= b->first) return b->second;
  for (auto it = b; it + 1 != k.end(); ++it) { auto a = *it, c = *(it + 1); if (t < c.first) return mixf(a.second, c.second, smooth((t - a.first) / (c.first - a.first))); }
  return (k.end() - 1)->second;
}

struct M3 { V3 c0{1, 0, 0}, c1{0, 1, 0}, c2{0, 0, 1}; };   // columns
inline V3 operator*(const M3& m, V3 v) { return m.c0 * v.x + m.c1 * v.y + m.c2 * v.z; }
inline M3 operator*(const M3& a, const M3& b) { return {a * b.c0, a * b.c1, a * b.c2}; }
inline M3 rotX(float a) { float c = std::cos(a), s = std::sin(a); return {{1, 0, 0}, {0, c, s}, {0, -s, c}}; }
inline M3 rotY(float a) { float c = std::cos(a), s = std::sin(a); return {{c, 0, -s}, {0, 1, 0}, {s, 0, c}}; }
inline M3 rotZ(float a) { float c = std::cos(a), s = std::sin(a); return {{c, s, 0}, {-s, c, 0}, {0, 0, 1}}; }
struct Xf { M3 m; V3 t; };
inline Xf operator*(const Xf& a, const Xf& b) { return {a.m * b.m, a.m * b.t + a.t}; }
inline V3 operator*(const Xf& a, V3 p) { return a.m * p + a.t; }
inline Xf T(V3 t) { return {M3(), t}; }
inline Xf R(const M3& m) { return {m, V3()}; }
inline Xf TR(V3 t, const M3& m) { return {m, t}; }
inline float yawTo(V3 from, V3 to) { return std::atan2(to.x - from.x, to.z - from.z); }

// ============================================================ faces (drawn procedurally at shading time)
struct Face {
  V3 skin = hex(0xe8b48a), iris = hex(0x5a3a22), brow = hex(0x3a2618), lip = hex(0xb05a50);
  bool blind = false, dead = false, mask = false, beard = false, glasses = false, wrinkles = false, bullet = false, freckles = false, stubble = false;
  V3 maskCol = hex(0x151518), beardCol = hex(0xe8e8e8), glassCol = hex(0x202020), maskTrim = hex(0x000000);
  float lidTop = 0.15f, lidBot = 0.f;        // 0 open .. 1 closed
  float browRaise = 0, browAngle = 0;        // angle>0: inner ends up (worry); <0: angry
  float browThick = 0.055f;
  float gazeX = 0, gazeY = 0;                // -1..1
  float eyeScale = 1.f;                      // >1 wide with fear
  float mouthOpen = 0, mouthW = 0.26f, mouthCurve = 0;   // curve<0: frown
  float blush = 0, tremble = 0;
  float age = 0;   // 0..1: deep wrinkles, eye bags, sagging lids, jowls, age spots, bushy white brows
  bool female = false; V3 lipCol = hex(0xd86a7a), lashCol = hex(0x141012);
};

// ============================================================ parts and materials
enum Kind { PLAIN = 0, HEAD, TORSO, FLOOR, WALL, MIRROR, GLASSWIN, RUG, LIMB, SHADE, BOOKS, CLOCKF, SCREENOFF, LED, WOODK, VELVET, PAPER, MONEY };
struct Part {
  V3 h{.5f, .5f, .5f}; float r = 0.08f; int res = 4;
  Xf xf; V3 col{.5f, .5f, .5f}; V3 col2{.2f, .2f, .2f}; V3 emis{0, 0, 0};
  float spec = 0.25f, shin = 24.f; int kind = PLAIN; int pattern = 0;
  const Face* face = nullptr; float skinFrac = 0;   // LIMB: bottom fraction drawn in col2 (hands/shoes)
  bool noReflect = false, noShadow = false, reflectOnly = false;
  int shape = 0;                  // 0 rounded box, 1 classic Roblox head (rounded cylinder)
  float alpha = 1.f;              // <1: screen-door transparency (ghosts, fades)
  std::string text; V3 textCol{1, 1, 1}; int tag = 0;   // signs/screens (episode materials)
};

struct Vtx { V3 p, n, l; };   // object-space position, normal, normalized local coords
struct Mesh { std::vector<Vtx> v; std::vector<int> idx; };
inline const Mesh& roundedBox(V3 h, float r, int N) {
  static std::map<std::tuple<int, int, int, int, int>, Mesh> cache;
  static std::mutex mu; std::lock_guard<std::mutex> lk(mu);
  auto key = std::make_tuple(int(h.x * 1000), int(h.y * 1000), int(h.z * 1000), int(r * 1000), N);
  auto it = cache.find(key); if (it != cache.end()) return it->second;
  Mesh m; r = std::min({r, h.x * .99f, h.y * .99f, h.z * .99f}); V3 in = h - V3(r, r, r);
  for (int f = 0; f < 6; f++) {
    int ax = f / 2; float s = (f % 2) ? -1.f : 1.f; int base = m.v.size();
    for (int j = 0; j <= N; j++) for (int i = 0; i <= N; i++) {
      float u = -1 + 2.f * i / N, w = -1 + 2.f * j / N; V3 p;
      // distribute more vertices near edges for smooth rounding
      auto bend = [](float a) { return a; };
      u = bend(u); w = bend(w);
      if (ax == 0) p = V3(s, u * s, w); else if (ax == 1) p = V3(w, s, u * s); else p = V3(u * s, w, s);
      V3 q = p * h; V3 c(clampf(q.x, -in.x, in.x), clampf(q.y, -in.y, in.y), clampf(q.z, -in.z, in.z));
      V3 d = q - c; V3 n = len(d) > 1e-6f ? norm(d) : V3(ax == 0 ? s : 0, ax == 1 ? s : 0, ax == 2 ? s : 0);
      V3 pos = c + n * r; m.v.push_back({pos, n, V3(pos.x / h.x, pos.y / h.y, pos.z / h.z)});
    }
    for (int j = 0; j < N; j++) for (int i = 0; i < N; i++) {
      int a = base + j * (N + 1) + i, b = a + 1, c = a + N + 1, d = c + 1;
      m.idx.insert(m.idx.end(), {a, b, d, a, d, c});
    }
  }
  // orient triangles outward
  for (size_t k = 0; k < m.idx.size(); k += 3) {
    V3 a = m.v[m.idx[k]].p, b = m.v[m.idx[k + 1]].p, c = m.v[m.idx[k + 2]].p;
    if (dot(cross(b - a, c - a), a + b + c) < 0) std::swap(m.idx[k + 1], m.idx[k + 2]);
  }
  return cache[key] = m;
}

// classic toy-avatar head: a vertical cylinder (radius h.x, half height h.y) with rounded rims
inline const Mesh& robloxHead(V3 h, float e, int N) {
  static std::map<std::tuple<int, int, int, int>, Mesh> cache; static std::mutex mu; std::lock_guard<std::mutex> lk(mu);
  auto key = std::make_tuple(int(h.x * 1000), int(h.y * 1000), int(e * 1000), N);
  auto it = cache.find(key); if (it != cache.end()) return it->second;
  float R = h.x, H = h.y; std::vector<std::pair<V3, V3>> prof;   // (r, y) point and (nr, ny) normal in .x/.y
  prof.push_back({V3(0, -H, 0), V3(0, -1, 0)});
  for (int i = 0; i <= 3; i++) prof.push_back({V3((R - e) * i / 3.f, -H, 0), V3(0, -1, 0)});
  for (int i = 1; i <= 6; i++) { float a = -PI_F / 2 + (PI_F / 2) * i / 6; prof.push_back({V3(R - e + e * std::cos(a), -H + e + e * std::sin(a), 0), V3(std::cos(a), std::sin(a), 0)}); }
  for (int i = 1; i <= 4; i++) prof.push_back({V3(R, -H + e + (2 * H - 2 * e) * i / 4.f, 0), V3(1, 0, 0)});
  for (int i = 1; i <= 6; i++) { float a = (PI_F / 2) * i / 6; prof.push_back({V3(R - e + e * std::cos(a), H - e + e * std::sin(a), 0), V3(std::cos(a), std::sin(a), 0)}); }
  for (int i = 2; i >= 0; i--) prof.push_back({V3((R - e) * i / 3.f, H, 0), V3(0, 1, 0)});
  Mesh m; int P = prof.size();
  for (int j = 0; j <= N; j++) { float th = 2 * PI_F * j / N; float cs = std::cos(th), sn = std::sin(th);
    for (int i = 0; i < P; i++) { V3 q = prof[i].first, nq = prof[i].second; V3 pos(q.x * sn, q.y, q.x * cs); V3 n = norm(V3(nq.x * sn, nq.y, nq.x * cs));
      m.v.push_back({pos, n, V3(pos.x / h.x, pos.y / h.y, pos.z / h.z)}); } }
  for (int j = 0; j < N; j++) for (int i = 0; i + 1 < P; i++) { int a = j * P + i, b = a + 1, c = a + P, d = c + 1; m.idx.insert(m.idx.end(), {a, b, d, a, d, c}); }
  for (size_t k = 0; k < m.idx.size(); k += 3) {
    V3 a = m.v[m.idx[k]].p, b = m.v[m.idx[k + 1]].p, c = m.v[m.idx[k + 2]].p; V3 nn = cross(b - a, c - a);
    if (len(nn) < 1e-9f) continue; if (dot(nn, (m.v[m.idx[k]].n + m.v[m.idx[k + 1]].n + m.v[m.idx[k + 2]].n)) < 0) std::swap(m.idx[k + 1], m.idx[k + 2]); }
  return cache[key] = m;
}
// face coordinates on a Roblox head: u across the front (-1..1 ~ +-70 degrees), v up. w = how much of the face decal applies here
inline bool headUV(V3 l, float& u, float& v, float& w) {
  float ang = std::atan2(l.x, l.z); float rad = std::sqrt(l.x * l.x + l.z * l.z);
  u = ang / 1.25f; v = l.y * 0.92f; w = sstep(1.3f, 1.1f, std::fabs(ang)) * sstep(0.55f, 0.8f, rad);
  return w > 0;
}

// ============================================================ lights, camera, scene
struct Spot { V3 pos, dir, col; float cosIn = .9f, cosOut = .8f, range = 40; bool shadow = true; };
struct Point { V3 pos, col; float k = 0.05f; };
struct Puff { V3 c; float r, d; V3 col{1, 1, 1}; };
struct Cam { V3 pos, tgt; float fov = 45, roll = 0; };
struct Mirror { bool on = false; float z = 0; V3 lo, hi; float glare = 0.05f, gain = 1.f; };   // a plane z = const facing +z, used for the TV
struct Scene {
  std::vector<Part> parts; std::vector<Point> points; Spot spot; bool hasSpot = false;
  V3 hemiSky{.05f, .06f, .09f}, hemiGround{.02f, .015f, .012f};
  V3 fogCol{.01f, .012f, .02f}; float fogDen = 0.012f;
  std::vector<Puff> puffs; Mirror mirror; float beamDen = 0.05f; float t = 0;
  float exposure = 1.0f; float grain = 0.022f; float vignette = 0.55f; float fade = 1.f;
  V3 lift{0.008f, 0.010f, 0.016f};
};
extern float g_time;

// ============================================================ raster
struct GB { float z; int id; V3 p, n, l; };
struct Proj {
  V3 pos, fw, rt, up; float f, cx, cy; int W, H;
  void setup(const Cam& c, int w, int h) {
    W = w; H = h; pos = c.pos; fw = norm(c.tgt - c.pos); rt = norm(cross(fw, V3(0, 1, 0))); up = cross(rt, fw);
    if (c.roll != 0) { V3 r2 = rt * std::cos(c.roll) + up * std::sin(c.roll); up = up * std::cos(c.roll) - rt * std::sin(c.roll); rt = r2; }
    f = (h * .5f) / std::tan(c.fov * 3.14159265f / 360.f); cx = w * .5f; cy = h * .5f;
  }
  V3 view(V3 p) const { V3 d = p - pos; return {dot(d, rt), dot(d, up), dot(d, fw)}; }
  V3 ray(float sx, float sy) const { return norm(fw + rt * ((sx - cx) / f) - up * ((sy - cy) / f)); }
};

struct RTri { float sx[3], sy[3], iz[3]; V3 a[3][3]; int id; float alpha; };   // a[v][0]=world p, [1]=n, [2]=local; all pre-divided by z

template <class F> inline void parallelRows(int H, F fn) {
  int nt = std::max(1u, std::thread::hardware_concurrency()); std::vector<std::thread> th;
  for (int k = 0; k < nt; k++) th.emplace_back([&, k] { for (int y = k; y < H; y += nt) fn(y); });
  for (auto& x : th) x.join();
}

// Build screen triangles. mirrorZ: if set, raster positions are reflected across z=mirrorZ (attributes keep the real world pos).
inline void buildTris(const Scene& S, const Proj& P, std::vector<RTri>& out, bool shadowPass, bool mirrorPass, float mz) {
  out.clear();
  const float NEAR = 0.05f;
  for (int id = 0; id < (int)S.parts.size(); id++) {
    const Part& pt = S.parts[id];
    if (shadowPass && pt.noShadow) continue;
    if (pt.alpha <= 0.01f) continue;
    if (mirrorPass && pt.noReflect) continue;
    if (!mirrorPass && pt.reflectOnly) continue;
    const Mesh& m = pt.shape == 1 ? robloxHead(pt.h, pt.r, 40) : roundedBox(pt.h, pt.r, pt.res);
    std::vector<V3> wp(m.v.size()), wn(m.v.size()), vp(m.v.size());
    for (size_t i = 0; i < m.v.size(); i++) {
      wp[i] = pt.xf * m.v[i].p; wn[i] = norm(pt.xf.m * m.v[i].n);
      V3 rp = wp[i]; if (mirrorPass) rp.z = 2 * mz - rp.z;
      vp[i] = P.view(rp);
    }
    for (size_t k = 0; k < m.idx.size(); k += 3) {
      int I[3] = {m.idx[k], m.idx[k + 1], m.idx[k + 2]};
      if (vp[I[0]].z < NEAR && vp[I[1]].z < NEAR && vp[I[2]].z < NEAR) continue;
      // backface cull in view space (skip for mirror: winding flips)
      V3 a = vp[I[0]], b = vp[I[1]], c = vp[I[2]];
      V3 nrm = cross(b - a, c - a); bool back = dot(nrm, a) < 0;   // view space is left-handed
      if (!mirrorPass && back) continue;
      if (mirrorPass && !back) continue;
      // clip against near plane (polygon)
      struct CV { V3 v; V3 p, n, l; };
      std::vector<CV> poly = {{a, wp[I[0]], wn[I[0]], m.v[I[0]].l}, {b, wp[I[1]], wn[I[1]], m.v[I[1]].l}, {c, wp[I[2]], wn[I[2]], m.v[I[2]].l}};
      std::vector<CV> cl;
      for (size_t i = 0; i < poly.size(); i++) {
        CV A = poly[i], B = poly[(i + 1) % poly.size()]; bool ia = A.v.z >= NEAR, ib = B.v.z >= NEAR;
        if (ia) cl.push_back(A);
        if (ia != ib) { float t = (NEAR - A.v.z) / (B.v.z - A.v.z); cl.push_back({mix3(A.v, B.v, t), mix3(A.p, B.p, t), norm(mix3(A.n, B.n, t)), mix3(A.l, B.l, t)}); }
      }
      if (cl.size() < 3) continue;
      for (size_t i = 1; i + 1 < cl.size(); i++) {
        RTri t; const CV* q[3] = {&cl[0], &cl[i], &cl[i + 1]};
        for (int j = 0; j < 3; j++) {
          float iz = 1.f / q[j]->v.z; t.iz[j] = iz;
          t.sx[j] = P.cx + q[j]->v.x * iz * P.f; t.sy[j] = P.cy - q[j]->v.y * iz * P.f;
          t.a[j][0] = q[j]->p * iz; t.a[j][1] = q[j]->n * iz; t.a[j][2] = q[j]->l * iz;
        }
        t.id = id; t.alpha = pt.alpha; out.push_back(t);
      }
    }
  }
}

inline void rasterize(const std::vector<RTri>& tris, int W, int H, std::vector<GB>& gb, bool depthOnly, bool mirrorPass, float mz) {
  gb.assign((size_t)W * H, GB{1e30f, -1, {}, {}, {}});
  int nt = std::max(1u, std::thread::hardware_concurrency()); std::vector<std::thread> th;
  for (int k = 0; k < nt; k++) th.emplace_back([&, k] {
    int y0 = H * k / nt, y1 = H * (k + 1) / nt;
    for (const RTri& t : tris) {
      float minx = std::min({t.sx[0], t.sx[1], t.sx[2]}), maxx = std::max({t.sx[0], t.sx[1], t.sx[2]});
      float miny = std::min({t.sy[0], t.sy[1], t.sy[2]}), maxy = std::max({t.sy[0], t.sy[1], t.sy[2]});
      int ix0 = std::max(0, (int)std::floor(minx)), ix1 = std::min(W - 1, (int)std::ceil(maxx));
      int iy0 = std::max(y0, (int)std::floor(miny)), iy1 = std::min(y1 - 1, (int)std::ceil(maxy));
      if (ix0 > ix1 || iy0 > iy1) continue;
      float area = (t.sx[1] - t.sx[0]) * (t.sy[2] - t.sy[0]) - (t.sx[2] - t.sx[0]) * (t.sy[1] - t.sy[0]);
      if (std::fabs(area) < 1e-9f) continue; float ia = 1.f / area;
      for (int y = iy0; y <= iy1; y++) for (int x = ix0; x <= ix1; x++) {
        float px = x + .5f, py = y + .5f;
        float w0 = ((t.sx[1] - px) * (t.sy[2] - py) - (t.sx[2] - px) * (t.sy[1] - py)) * ia;
        float w1 = ((t.sx[2] - px) * (t.sy[0] - py) - (t.sx[0] - px) * (t.sy[2] - py)) * ia;
        float w2 = 1 - w0 - w1;
        if (w0 < 0 || w1 < 0 || w2 < 0) continue;
        if (t.alpha < 1.f) { static const float B4[16] = {0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5}; if (t.alpha <= (B4[(y & 3) * 4 + (x & 3)] + .5f) / 16.f) continue; }
        float iz = w0 * t.iz[0] + w1 * t.iz[1] + w2 * t.iz[2]; float z = 1.f / iz;
        GB& g = gb[(size_t)y * W + x]; if (z >= g.z) continue;
        if (depthOnly) { g.z = z; g.id = t.id; continue; }
        V3 p = (t.a[0][0] * w0 + t.a[1][0] * w1 + t.a[2][0] * w2) * z;
        if (mirrorPass && p.z < mz) continue;   // only what stands in front of the mirror is reflected
        g.z = z; g.id = t.id; g.p = p;
        g.n = (t.a[0][1] * w0 + t.a[1][1] * w1 + t.a[2][1] * w2) * z;
        g.l = (t.a[0][2] * w0 + t.a[1][2] * w1 + t.a[2][2] * w2) * z;
      }
    }
  });
  for (auto& x : th) x.join();
}

// ============================================================ shadow map for the spot light
struct ShadowMap {
  Proj P; std::vector<float> d; int N = 0;
  void build(const Scene& S, int n) {
    N = n; Cam c; c.pos = S.spot.pos; c.tgt = S.spot.pos + S.spot.dir; c.fov = 2 * std::acos(S.spot.cosOut) * 180 / 3.14159f + 4;
    P.setup(c, n, n); std::vector<RTri> tr; buildTris(S, P, tr, true, false, 0);
    std::vector<GB> gb; rasterize(tr, n, n, gb, true, false, 0);
    d.resize((size_t)n * n); for (size_t i = 0; i < d.size(); i++) d[i] = gb[i].z;
  }
  float vis(V3 p, float bias = 0.06f) const {
    V3 v = P.view(p); if (v.z <= 0.05f) return 1;
    float sx = P.cx + v.x / v.z * P.f - .5f, sy = P.cy - v.y / v.z * P.f - .5f;
    float s = 0; int c = 0;
    for (int dy = -1; dy <= 1; dy++) for (int dx = -1; dx <= 1; dx++) {
      int x = (int)std::floor(sx + dx), y = (int)std::floor(sy + dy);
      if (x < 0 || y < 0 || x >= N || y >= N) { s += 1; c++; continue; }
      s += (v.z - bias <= d[(size_t)y * N + x]) ? 1.f : 0.f; c++;
    }
    return s / c;
  }
  float visFast(V3 p) const {
    V3 v = P.view(p); if (v.z <= 0.05f) return 1;
    int x = (int)(P.cx + v.x / v.z * P.f), y = (int)(P.cy - v.y / v.z * P.f);
    if (x < 0 || y < 0 || x >= N || y >= N) return 0;
    return (v.z - 0.1f <= d[(size_t)y * N + x]) ? 1.f : 0.f;
  }
};

// ============================================================ shading
V3 materialColor(const Scene& S, const Part& pt, const GB& g, V3& emis, float& spec, float& shin, V3& n);   // episode may extend

inline V3 shadeLights(const Scene& S, const ShadowMap& sm, V3 p, V3 n, V3 vdir, V3 alb, float spec, float shin, float ao) {
  V3 c = mix3(S.hemiGround, S.hemiSky, n.y * .5f + .5f) * alb * ao;
  auto add = [&](V3 L, V3 col) {
    float nd = std::max(0.f, dot(n, L)); if (nd <= 0) return;
    V3 hv = norm(L + vdir); float sp = std::pow(std::max(0.f, dot(n, hv)), shin) * spec * (shin + 8) / 25.f;
    c += col * (alb * nd + V3(1, 1, 1) * sp * nd);
  };
  if (S.hasSpot) {
    V3 L = S.spot.pos - p; float d = len(L); L = L / d;
    float cs = dot(-L, norm(S.spot.dir)); float cone = sstep(S.spot.cosOut, S.spot.cosIn, cs);
    if (cone > 0) { float v = S.spot.shadow ? sm.vis(p + n * 0.05f) : 1; if (v > 0) add(L, S.spot.col * (cone * v)); }
  }
  for (const Point& pl : S.points) {
    V3 L = pl.pos - p; float d2 = dot(L, L); L = L / std::sqrt(d2);
    add(L, pl.col / (1 + pl.k * d2));
  }
  return c;
}

struct Renderer {
  int W, H, SS;   // output size, supersample factor
  std::vector<GB> gb, gbm; std::vector<RTri> tris;
  std::vector<V3> hdr, mir, out;
  ShadowMap sm;

  // Light one sample. Albedo/emission are given, so a whole supersample block on one surface can share one lighting evaluation.
  V3 lightSample(const Scene& S, const Proj& P, const std::vector<GB>& g, int x, int y, V3 n, V3 alb, V3 emis, float spec, float shin, bool mirrorPass) {
    int w = P.W, h = P.H; const GB& gg = g[(size_t)y * w + x]; const Part& pt = S.parts[gg.id];
    V3 vdir = norm(P.pos - gg.p);
    if (mirrorPass) { V3 rp = gg.p; rp.z = 2 * S.mirror.z - rp.z; vdir = norm(P.pos - rp); vdir.z = -vdir.z; }
    static const float CA[8][2] = {{.955f, .296f}, {.466f, .885f}, {-.296f, .955f}, {-.885f, .466f}, {-.955f, -.296f}, {-.466f, -.885f}, {.296f, -.955f}, {.885f, -.466f}};
    float ao = 1;   // SSAO (screen-space, cheap): compare neighbours' view depth
    if (!mirrorPass) {
      float occ = 0; int cnt = 0; float rad = std::max(3.f, 0.6f * P.f / gg.z);
      for (int k = 0; k < 8; k++) {
        int xx = x + (int)(CA[k][0] * rad), yy = y + (int)(CA[k][1] * rad);
        if (xx < 0 || yy < 0 || xx >= w || yy >= h) continue;
        float dz = gg.z - g[(size_t)yy * w + xx].z; if (dz > 0.04f && dz < 1.2f) occ += 1 - dz / 1.2f; cnt++;
      }
      ao = 1 - 0.55f * (cnt ? occ / cnt : 0);
    }
    V3 c;
    if (pt.kind == MIRROR && !mirrorPass) {
      V3 r = mir.empty() ? V3() : mir[(size_t)y * w + x];
      float fr = 0.25f + 0.55f * std::pow(1 - std::max(0.f, dot(n, vdir)), 3.f);
      c = alb * 0.2f + r * ((0.8f + 0.2f * fr) * S.mirror.gain) * V3(0.95f, 0.98f, 1.05f);
      c += shadeLights(S, sm, gg.p, n, vdir, V3(0, 0, 0), 0.9f, 90, 1) * S.mirror.glare;   // lamps must not smear over the reflection
    } else c = shadeLights(S, sm, gg.p, n, vdir, alb, spec, shin, ao);
    c += emis;
    return mix3(c, S.fogCol, 1 - std::exp(-S.fogDen * gg.z));
  }
  void shadeBuffer(const Scene& S, const Proj& P, std::vector<GB>& g, std::vector<V3>& col, bool mirrorPass) {
    int w = P.W, h = P.H; col.assign((size_t)w * h, V3());
    parallelRows(h / SS, [&](int by) {
      for (int bx = 0; bx < w / SS; bx++) {
        int n2 = SS * SS; V3 alb[16], emi[16], nn[16]; float sp[16], sh[16]; int id0 = g[(size_t)by * SS * w + bx * SS].id; bool same = id0 >= 0;
        for (int k = 0; k < n2; k++) {
          GB& gg = g[(size_t)(by * SS + k / SS) * w + bx * SS + k % SS]; if (gg.id != id0) same = false;
          if (gg.id < 0) continue;
          const Part& pt = S.parts[gg.id]; nn[k] = norm(gg.n); sp[k] = pt.spec; sh[k] = pt.shin;
          alb[k] = materialColor(S, pt, gg, emi[k], sp[k], sh[k], nn[k]);
        }
        if (same && S.parts[id0].kind != MIRROR) for (int k = 1; k < n2; k++) if (dot(nn[0], nn[k]) < 0.985f) same = false;
        if (same && S.parts[id0].kind != MIRROR) {
          V3 a, e, n; for (int k = 0; k < n2; k++) { a += alb[k]; e += emi[k]; n += nn[k]; }
          float q = 1.f / n2; V3 c = lightSample(S, P, g, bx * SS, by * SS, norm(n), a * q, e * q, sp[0], sh[0], mirrorPass);
          for (int k = 0; k < n2; k++) col[(size_t)(by * SS + k / SS) * w + bx * SS + k % SS] = c;
        } else for (int k = 0; k < n2; k++) {
          int x = bx * SS + k % SS, y = by * SS + k / SS; size_t i = (size_t)y * w + x;
          col[i] = g[i].id < 0 ? S.fogCol : lightSample(S, P, g, x, y, nn[k], alb[k], emi[k], sp[k], sh[k], mirrorPass);
        }
      }
    });
  }

  void render(Scene& S, const Cam& cam, std::vector<uint8_t>& rgb) {
    int w = W * SS, h = H * SS;
    if (S.hasSpot && S.spot.shadow) sm.build(S, 2048);
    Proj P; P.setup(cam, w, h);
    mir.clear();
    if (S.mirror.on) {
      buildTris(S, P, tris, false, true, S.mirror.z); rasterize(tris, w, h, gbm, false, true, S.mirror.z);
      shadeBuffer(S, P, gbm, mir, true);
    }
    buildTris(S, P, tris, false, false, 0); rasterize(tris, w, h, gb, false, false, 0);
    shadeBuffer(S, P, gb, hdr, false);
    // downsample
    out.assign((size_t)W * H, V3());
    std::vector<float> zmin((size_t)W * H);
    parallelRows(H, [&](int y) {
      for (int x = 0; x < W; x++) {
        V3 s; float zm = 1e30f;
        for (int j = 0; j < SS; j++) for (int i = 0; i < SS; i++) { size_t k = (size_t)(y * SS + j) * w + x * SS + i; s += hdr[k]; zm = std::min(zm, gb[k].z); }
        out[(size_t)y * W + x] = s / float(SS * SS); zmin[(size_t)y * W + x] = zm;
      }
    });
    // volumetric beam + breath puffs
    Proj Po; Po.setup(cam, W, H);
    bool beam = S.hasSpot && S.beamDen > 0; int hw = W / 2, hh = H / 2; std::vector<V3> bm(beam ? (size_t)hw * hh : 0);   // the beam is soft: half resolution
    if (beam) parallelRows(hh, [&](int y) {
      V3 sd = norm(S.spot.dir);
      for (int x = 0; x < hw; x++) {
        V3 rd = Po.ray(x * 2 + 1.f, y * 2 + 1.f); float zv = zmin[(size_t)(y * 2) * W + x * 2];
        float tmax = std::min(30.f, zv / std::max(0.2f, dot(rd, Po.fw))); V3 acc;
        int NS = 24; float jit = std::fmod(52.9829189f * std::fmod(0.06711056f * x + 0.00583715f * y, 1.f), 1.f);
        for (int k = 0; k < NS; k++) {
          float tt = (k + jit) / NS * tmax; V3 q = Po.pos + rd * tt;
          V3 L = S.spot.pos - q; float dl = len(L); L = L / dl; float cs = dot(-L, sd);
          float cone = sstep(S.spot.cosOut, S.spot.cosIn, cs); if (cone <= 0) continue;
          float v = sm.visFast(q); if (v <= 0) continue;
          float dust = 0.6f + 0.8f * vnoise(q.x * 1.3f + S.t * 0.15f, q.y * 1.3f + q.z * 0.7f - S.t * 0.1f);
          acc += S.spot.col * (cone * v * dust * S.beamDen * tmax / NS * 0.05f);
        }
        bm[(size_t)y * hw + x] = acc;
      }
    });
    parallelRows(H, [&](int y) {
      for (int x = 0; x < W; x++) {
        V3 rd = Po.ray(x + .5f, y + .5f); float zv = zmin[(size_t)y * W + x];
        V3 acc;
        if (beam) {
          float fx = (x - .5f) / 2, fy = (y - .5f) / 2; int ix = std::clamp((int)fx, 0, hw - 2), iy = std::clamp((int)fy, 0, hh - 2); float ax = clampf(fx - ix), ay = clampf(fy - iy);
          const V3* q = &bm[(size_t)iy * hw + ix]; acc = mix3(mix3(q[0], q[1], ax), mix3(q[hw], q[hw + 1], ax), ay);
        }
        V3 c = out[(size_t)y * W + x] + acc;
        for (const Puff& pf : S.puffs) {
          V3 oc = pf.c - Po.pos; float tc = dot(oc, rd); if (tc <= 0) continue;
          float dz = dot(oc, Po.fw); if (dz > zv + pf.r) continue;
          V3 cl = Po.pos + rd * tc; float d2 = dot(cl - pf.c, cl - pf.c); float rr = pf.r * pf.r;
          if (d2 > rr * 4) continue;
          float wob = 0.75f + 0.5f * vnoise((cl.x + cl.z) * 6 + S.t * 1.5f, cl.y * 6 - S.t);
          float a = clampf(pf.d * std::exp(-d2 / rr * 1.6f) * wob);
          if (dz > zv) a *= clampf(1 - (dz - zv) / pf.r);
          c = mix3(c, pf.col, a);
        }
        out[(size_t)y * W + x] = c;
      }
    });
    // bloom (quarter res box blur of highlights)
    int bw = W / 4, bh = H / 4; std::vector<V3> b((size_t)bw * bh), b2((size_t)bw * bh);
    parallelRows(bh, [&](int y) { for (int x = 0; x < bw; x++) {
      V3 s; for (int j = 0; j < 4; j++) for (int i = 0; i < 4; i++) { V3 c = out[(size_t)(y * 4 + j) * W + x * 4 + i] * S.exposure; float l = std::max({c.x, c.y, c.z}); s += c * clampf((l - 0.8f) / 1.5f); }
      b[(size_t)y * bw + x] = s / 16.f;
    } });
    for (int pass = 0; pass < 3; pass++) {
      int R = 6;
      parallelRows(bh, [&](int y) { for (int x = 0; x < bw; x++) { V3 s; int c = 0; for (int k = -R; k <= R; k++) { int xx = x + k; if (xx < 0 || xx >= bw) continue; s += b[(size_t)y * bw + xx]; c++; } b2[(size_t)y * bw + x] = s / float(c); } });
      parallelRows(bh, [&](int y) { for (int x = 0; x < bw; x++) { V3 s; int c = 0; for (int k = -R; k <= R; k++) { int yy = y + k; if (yy < 0 || yy >= bh) continue; s += b2[(size_t)yy * bw + x]; c++; } b[(size_t)y * bw + x] = s / float(c); } });
    }
    rgb.resize((size_t)W * H * 3);
    parallelRows(H, [&](int y) {
      for (int x = 0; x < W; x++) {
        float fx = (x + .5f) / 4 - .5f, fy = (y + .5f) / 4 - .5f; int ix = std::clamp((int)fx, 0, bw - 2), iy = std::clamp((int)fy, 0, bh - 2);
        float ax = clampf(fx - ix), ay = clampf(fy - iy);
        V3 bl = mix3(mix3(b[(size_t)iy * bw + ix], b[(size_t)iy * bw + ix + 1], ax), mix3(b[(size_t)(iy + 1) * bw + ix], b[(size_t)(iy + 1) * bw + ix + 1], ax), ay);
        V3 c = out[(size_t)y * W + x] * S.exposure + bl * 0.6f;
        auto aces = [](float v) { return clampf((v * (2.51f * v + 0.03f)) / (v * (2.43f * v + 0.59f) + 0.14f)); };
        c = {aces(c.x), aces(c.y), aces(c.z)};
        float u = (x + .5f) / W - .5f, v = (y + .5f) / H - .5f; float vg = 1 - S.vignette * std::pow(u * u * 1.6f + v * v, 1.1f) * 1.6f;
        c = c * clampf(vg) + S.lift;
        float gr = (hash2(x + S.t * 711.f, y * 1.3f + S.t * 97.f) - .5f) * S.grain;
        c = c * S.fade;
        auto enc = [&](float v) { v = std::pow(clampf(v), 1 / 2.2f) + gr; return (uint8_t)std::lround(clampf(v) * 255); };
        uint8_t* o = &rgb[((size_t)y * W + x) * 3]; o[0] = enc(c.x); o[1] = enc(c.y); o[2] = enc(c.z);
      }
    });
  }
};

// ============================================================ face drawing
inline float sdEllipse(float x, float y, float rx, float ry) { float k = std::sqrt((x * x) / (rx * rx) + (y * y) / (ry * ry)); return (k - 1) * std::min(rx, ry); }
inline float sdSeg(float px, float py, float ax, float ay, float bx, float by) {
  float dx = bx - ax, dy = by - ay, t = clampf(((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)); float qx = ax + dx * t - px, qy = ay + dy * t - py; return std::sqrt(qx * qx + qy * qy);
}
inline float fill(float sd, float aa = 0.012f) { return 1 - sstep(-aa, aa, sd); }

inline V3 drawFaceRoblox(const Face& f, float u, float v, V3 base);
inline bool g_robloxFace = true;
inline V3 drawFace(const Face& f, float u, float v, V3 base) {
  extern float g_time;
  if (g_robloxFace) return drawFaceRoblox(f, u, v, base);
  V3 c = base;
  const float AA = 0.01f;
  float tr = f.tremble * 0.006f * std::sin(g_time * 60.f);
  // subtle cheek / nose shading
  c = c * (1 - 0.08f * clampf(1 - (u * u + (v + 0.05f) * (v + 0.05f)) * 2.f));
  if (f.blush > 0) for (int s = -1; s <= 1; s += 2) c = mix3(c, hex(0xe0606a), f.blush * 0.5f * fill(sdEllipse(u - s * 0.36f, v + 0.12f, 0.11f, 0.06f), 0.05f));
  if (f.freckles) for (int k = 0; k < 14; k++) { float fx = (hash1(k * 3.1f) - .5f) * 0.7f, fy = -0.05f - hash1(k * 7.7f) * 0.15f; if (std::fabs(fx) > 0.15f) c = mix3(c, hex(0x8a4a2a), 0.6f * fill(sdEllipse(u - fx, v - fy, 0.012f, 0.012f), 0.006f)); }
  if (f.stubble) { float sm = sstep(-0.18f, -0.32f, v) * (0.5f + 0.5f * hash2(std::floor(u * 120), std::floor(v * 120))); c = mix3(c, hex(0x3a2a22), 0.35f * sm); }
  if (f.wrinkles) {
    for (int k = 0; k < 3; k++) { float y0 = 0.45f + k * 0.07f; float d = std::fabs(v - (y0 + 0.02f * std::sin(u * 9))) ; c = mix3(c, c * 0.62f, (1 - sstep(0.004f, 0.012f, d)) * sstep(0.32f, 0.2f, std::fabs(u))); }
    for (int s = -1; s <= 1; s += 2) { float d = sdSeg(u, v, s * 0.24f, -0.08f, s * 0.4f, -0.06f); c = mix3(c, c * 0.68f, 1 - sstep(0.004f, 0.012f, d)); }
    for (int s = -1; s <= 1; s += 2) { float d = sdSeg(u, v, s * 0.18f, -0.22f, s * 0.26f, -0.42f); c = mix3(c, c * 0.7f, 1 - sstep(0.004f, 0.013f, d)); }
  }
  // nose
  c = mix3(c, c * 0.72f, 0.7f * fill(sdEllipse(u, v + 0.17f, 0.05f, 0.025f), 0.03f));
  // balaclava: covers all except an eye band and the mouth hole
  float maskA = 0;
  if (f.mask) {
    float eyeBand = sdEllipse(u, v - 0.1f, 0.56f, 0.15f);
    float mouthHole = sdEllipse(u, v + 0.44f, 0.2f, 0.11f);
    maskA = 1 - fill(std::min(eyeBand, mouthHole), 0.01f);
    float knit = 0.85f + 0.15f * std::sin(u * 140) * std::sin(v * 60);
    V3 mc = f.maskCol * knit;
    // stitched rim around holes
    float rim = std::min(std::fabs(eyeBand), std::fabs(mouthHole));
    mc = mix3(mc, f.maskTrim, 1 - sstep(0.012f, 0.03f, rim));
    c = mix3(c, mc, maskA);
  }
  // beard (old man)
  if (f.beard) {
    float b = sdEllipse(u, v + 0.52f, 0.52f, 0.36f); float b2 = sdEllipse(u, v + 0.42f, 0.16f, 0.07f);
    float a = fill(b, 0.03f) * (1 - fill(b2, 0.02f)) * sstep(-0.08f, -0.24f, v);
    float hair = 0.85f + 0.15f * std::sin(u * 90 + std::sin(v * 30) * 2);
    c = mix3(c, f.beardCol * hair, a);
    // moustache
    for (int s = -1; s <= 1; s += 2) { float d = sdEllipse(u - s * 0.13f, v + 0.3f + 0.04f * std::fabs(u) * 4, 0.15f, 0.05f); c = mix3(c, f.beardCol * 0.92f, fill(d, 0.02f)); }
  }
  // eyes
  for (int s = -1; s <= 1; s += 2) {
    float ex = s * 0.3f, ey = 0.1f + tr;
    float rx = 0.13f * f.eyeScale, ry = 0.15f * f.eyeScale;
    float x = u - ex, y = v - ey;
    float de = sdEllipse(x, y, rx, ry);
    if (de < 0.04f) {
      float top = ry - 2 * ry * f.lidTop;             // eyelid line (moves down when closing)
      float bot = -ry + 2 * ry * f.lidBot;
      float inEye = fill(de, AA) * (1 - sstep(top - AA, top + AA, y)) * sstep(bot - AA, bot + AA, y);
      V3 e;
      if (f.dead) e = mix3(c, hex(0x2a1a1a), 0);
      else {
        V3 scl = f.blind ? hex(0xe4e8ee) : hex(0xf4f2ee);
        e = scl * (0.85f + 0.15f * clampf(1 + y / ry));
        float gx = f.gazeX * rx * 0.45f, gy = f.gazeY * ry * 0.35f;
        float di = std::sqrt((x - gx) * (x - gx) + (y - gy) * (y - gy));
        float ir = rx * 0.62f;
        if (f.blind) {
          V3 milk = hex(0xb8c4cc); float cl = 0.5f + 0.5f * vnoise(x * 40, y * 40);
          e = mix3(e, mix3(milk, hex(0x9aa8b4), cl), fill(di - ir * 1.05f, 0.02f) * 0.9f);
        } else {
          V3 ic = f.iris * (0.7f + 0.6f * clampf(di / ir)) ; ic = mix3(ic, f.iris * 0.4f, sstep(ir * 0.75f, ir, di));
          e = mix3(e, ic, fill(di - ir, AA));
          e = mix3(e, hex(0x050505), fill(di - ir * 0.45f, AA));
          float hl = std::sqrt((x - gx + ir * 0.35f) * (x - gx + ir * 0.35f) + (y - gy - ir * 0.4f) * (y - gy - ir * 0.4f));
          e = mix3(e, V3(1.2f, 1.2f, 1.2f), fill(hl - ir * 0.2f, AA));
        }
        // shadow under upper lid
        e = e * (1 - 0.35f * sstep(top - 0.07f, top, y));
      }
      c = mix3(c, e, inEye);
      // eye outline and lids
      float outline = 1 - sstep(0.008f, 0.016f, std::fabs(de));
      float lidLine = (1 - sstep(0.006f, 0.016f, std::fabs(y - top))) * fill(de - 0.005f, AA);
      V3 lineC = f.mask ? hex(0x050505) : hex(0x2a1810);
      c = mix3(c, lineC, std::max(outline * (y > top ? 0.f : 0.8f), lidLine));
      if (f.lidTop > 0.02f && y > top) c = mix3(c, (f.mask ? f.skin : c) * 0.9f, fill(de, AA) * 0.7f);   // eyelid skin
      if (f.dead) { float d1 = sdSeg(x, y, -rx * 0.8f, 0.01f, rx * 0.8f, -0.01f); c = mix3(c, hex(0x2a1210), 1 - sstep(0.008f, 0.02f, d1)); }
    }
    // brows (thick tapered bars)
    float bx0 = ex - s * 0.13f, bx1 = ex + s * 0.12f;
    float by = 0.31f + f.browRaise * 0.08f + tr;
    float yi = by + f.browAngle * 0.07f, yo = by - f.browAngle * 0.03f;
    float db = sdSeg(u, v, bx0, yi, bx1, yo);
    float th = f.browThick * (0.75f + 0.25f * clampf((u - bx0) / (bx1 - bx0) * s * (s > 0 ? 1.f : 1.f)));
    if (!(f.mask)) c = mix3(c, f.brow, fill(db - th * 0.6f, 0.012f));
    else c = mix3(c, f.brow * 0.5f + f.maskCol * 0.5f, 0.6f * fill(db - th * 0.6f, 0.012f) * (1 - maskA * 0.2f));
  }
  // glasses
  if (f.glasses) {
    for (int s = -1; s <= 1; s += 2) { float d = std::fabs(sdEllipse(u - s * 0.3f, v - 0.1f, 0.19f, 0.17f)); c = mix3(c, f.glassCol, 1 - sstep(0.012f, 0.024f, d)); }
    float br = sdSeg(u, v, -0.11f, 0.14f, 0.11f, 0.14f); c = mix3(c, f.glassCol, 1 - sstep(0.01f, 0.02f, br));
  }
  // mouth
  {
    float mx = u, my = v + 0.42f + tr; float w = f.mouthW, curve = f.mouthCurve;
    float yc = curve * (mx * mx / (w * w) - 0.5f) * 0.08f;   // frown: corners down
    float o = f.mouthOpen;
    if (o < 0.04f) {
      float d = std::fabs(my - yc); float a = (1 - sstep(0.008f, 0.02f, d)) * sstep(w + 0.01f, w - 0.02f, std::fabs(mx));
      c = mix3(c, hex(0x3a1610), a);
      // lower lip hint
      float dl = std::fabs(my - yc + 0.045f); c = mix3(c, f.lip * 0.9f, 0.25f * (1 - sstep(0.01f, 0.03f, dl)) * sstep(w * 0.7f, w * 0.4f, std::fabs(mx)));
    } else {
      float hgt = 0.02f + o * 0.13f; float ww = w * (1 - 0.25f * o);
      float d = sdEllipse(mx, my - yc + hgt * 0.15f, ww, hgt);
      float a = fill(d, AA);
      V3 inside = hex(0x2a0808);
      if (my - yc > hgt * 0.45f) inside = hex(0xeeeae0);                      // upper teeth
      if (my - yc < -hgt * 0.5f) inside = mix3(inside, hex(0xb04050), 0.7f);   // tongue
      c = mix3(c, inside, a);
      c = mix3(c, f.lip * 0.75f, (1 - sstep(0.008f, 0.022f, std::fabs(d))));
    }
  }
  if (f.bullet) {
    float d = sdEllipse(u + 0.04f, v - 0.5f, 0.055f, 0.055f);
    c = mix3(c, hex(0x5a0606), fill(d - 0.04f, 0.03f) * 0.8f);
    c = mix3(c, hex(0x100202), fill(d, 0.01f));
    float drip = sdSeg(u, v, -0.04f, 0.46f, -0.02f, 0.3f); c = mix3(c, hex(0x6a0808), 1 - sstep(0.012f, 0.024f, drip));
  }
  return c;
}

// ============================================================ classic toy-avatar face decal (flat ink shapes)
inline V3 drawFaceRoblox(const Face& f, float u, float v, V3 base) {
  extern float g_time;
  V3 c = base; const V3 INK = hex(0x141012); const float AA = 0.012f;
  float tr = f.tremble * 0.007f * std::sin(g_time * 60.f);
  v -= tr;
  if (f.blush > 0) for (int s = -1; s <= 1; s += 2) c = mix3(c, hex(0xe86a70), f.blush * 0.55f * fill(sdEllipse(u - s * 0.42f, v + 0.14f, 0.11f, 0.06f), 0.04f));
  if (f.freckles) for (int k = 0; k < 12; k++) { float fx = (hash1(k * 3.1f) - .5f) * 0.8f, fy = -0.06f - hash1(k * 7.7f) * 0.12f; if (std::fabs(fx) > 0.18f) c = mix3(c, hex(0x8a4a2a), 0.7f * fill(sdEllipse(u - fx, v - fy, 0.014f, 0.014f), 0.006f)); }
  if (f.stubble) c = mix3(c, hex(0x3a2a22), 0.3f * sstep(-0.22f, -0.36f, v) * (0.5f + 0.5f * hash2(std::floor(u * 120), std::floor(v * 120))));
  if (f.wrinkles) {
    for (int k = 0; k < 2; k++) { float d = std::fabs(v - (0.56f + k * 0.08f + 0.015f * std::sin(u * 8))); c = mix3(c, INK, 0.55f * (1 - sstep(0.006f, 0.014f, d)) * sstep(0.3f, 0.18f, std::fabs(u))); }
    for (int s = -1; s <= 1; s += 2) { float d = sdSeg(u, v, s * 0.2f, -0.2f, s * 0.27f, -0.36f); c = mix3(c, INK, 0.45f * (1 - sstep(0.006f, 0.014f, d))); }
  }
  if (f.age > 0) {
    float A = f.age; V3 crease = mix3(c, hex(0x5a3020), 0.8f);
    c = mix3(c, c * V3(0.92f, 0.86f, 0.84f), A * 0.5f * sstep(0.1f, 0.5f, std::fabs(u)));                   // sallow, sunken temples
    for (int k = 0; k < 4; k++) { float d = std::fabs(v - (0.5f + k * 0.065f + 0.02f * std::sin(u * 7 + k))); c = mix3(c, crease, A * 0.8f * (1 - sstep(0.005f, 0.013f, d)) * sstep(0.42f, 0.2f, std::fabs(u))); }
    for (int s = -1; s <= 1; s += 2) {
      float ex = s * 0.3f;
      for (int k = 0; k < 2; k++) { float d = std::fabs(sdEllipse(u - ex, v - 0.07f + k * 0.045f, 0.12f, 0.06f + k * 0.02f)); c = mix3(c, crease, A * 0.75f * (1 - sstep(0.005f, 0.013f, d)) * sstep(0.03f, -0.05f, v - 0.03f)); }   // eye bags
      c = mix3(c, c * V3(0.8f, 0.68f, 0.66f), A * 0.6f * fill(sdEllipse(u - ex, v + 0.0f, 0.13f, 0.06f), 0.04f) * sstep(0.05f, 0.0f, v - 0.03f));
      for (int k = -1; k <= 1; k++) { float d = sdSeg(u, v, s * 0.44f, 0.13f + k * 0.04f, s * 0.56f, 0.13f + k * 0.08f); c = mix3(c, crease, A * 0.7f * (1 - sstep(0.005f, 0.012f, d))); }   // crow's feet
      float d = sdSeg(u, v, s * 0.17f, -0.1f, s * 0.3f, -0.5f); c = mix3(c, crease, A * 0.8f * (1 - sstep(0.006f, 0.015f, d)));   // deep nose-to-mouth folds
      float j = sdSeg(u, v, s * 0.22f, -0.5f, s * 0.2f, -0.68f); c = mix3(c, crease, A * 0.6f * (1 - sstep(0.006f, 0.014f, j)));    // jowl lines
    }
    for (int k = 0; k < 7; k++) { float fx = (hash1(k * 5.3f) - .5f) * 1.3f, fy = 0.3f + hash1(k * 9.1f) * 0.4f; c = mix3(c, hex(0x8a5a3a), A * 0.55f * fill(sdEllipse(u - fx, v - fy, 0.025f + 0.015f * hash1(k), 0.02f), 0.01f)); }   // age spots
  }
  float maskA = 0;
  if (f.mask) {
    float band = sdEllipse(u, v - 0.12f, 0.6f, 0.2f), hole = sdEllipse(u, v + 0.38f, 0.2f, 0.11f);
    maskA = 1 - fill(std::min(band, hole), 0.01f);
    V3 mc = f.maskCol * (0.86f + 0.14f * std::sin(u * 130) * std::sin(v * 60));
    mc = mix3(mc, f.maskTrim, 1 - sstep(0.015f, 0.035f, std::min(std::fabs(band), std::fabs(hole))));
    c = mix3(c, mc, maskA);
  }
  if (f.beard) {   // chunky toy beard
    float b = sdEllipse(u, v + 0.5f, 0.58f, 0.36f), hole = sdEllipse(u, v + 0.38f, 0.17f, 0.075f);
    float a = fill(b, 0.015f) * (1 - fill(hole, 0.015f)) * sstep(-0.1f, -0.2f, v);
    c = mix3(c, f.beardCol * (0.9f + 0.1f * std::sin(u * 60 + v * 20)), a);
    for (int s = -1; s <= 1; s += 2) c = mix3(c, f.beardCol * 0.95f, fill(sdEllipse(u - s * 0.14f, v + 0.27f + 0.06f * std::fabs(u), 0.16f, 0.055f), 0.015f));
  }
  // eyes
  for (int s = -1; s <= 1; s += 2) {
    float ex = s * 0.3f, ey = 0.12f;
    float sc = f.eyeScale, scared = sstep(1.08f, 1.2f, sc);
    float x = u - ex, y = v - ey;
    float rx = 0.085f * sc, ry = 0.14f * sc;
    float top = ry - 2 * ry * f.lidTop, bot = -ry + 2 * ry * f.lidBot;
    float clipY = (1 - sstep(top - AA, top + AA, y)) * sstep(bot - AA, bot + AA, y);
    if (f.dead) {
      float d = std::min(sdSeg(x, y, -0.07f, -0.07f, 0.07f, 0.07f), sdSeg(x, y, -0.07f, 0.07f, 0.07f, -0.07f));
      c = mix3(c, INK, 1 - sstep(0.016f, 0.028f, d));
    } else if (f.blind) {   // milky white eyes, a faint grey iris, no pupil
      float de = sdEllipse(x, y, rx * 1.4f, ry * 1.1f);
      float r = std::sqrt(x * x + y * y);
      V3 milk = mix3(hex(0xf6f8fa), hex(0xd8dee4), clampf(r / (ry * 1.1f)));
      milk = mix3(milk, hex(0xb4bec8), 0.55f * fill(r - 0.055f, 0.02f) * (0.7f + 0.3f * vnoise(x * 60, y * 60)));
      c = mix3(c, milk, fill(de, AA) * clipY);
      c = mix3(c, INK, (1 - sstep(0.008f, 0.02f, std::fabs(de))) * clipY);
      c = mix3(c, INK, (1 - sstep(0.008f, 0.02f, std::fabs(y - top))) * fill(de, AA) * (f.lidTop > 0.03f ? 1.f : 0.f));
    } else {
      float gx = f.gazeX * 0.05f, gy = f.gazeY * 0.04f;
      if (scared > 0) {   // white eyes with a small pupil: fear
        float de = sdEllipse(x, y, rx * 1.25f, ry * 1.0f);
        c = mix3(c, hex(0xfafafa), fill(de, AA) * clipY * scared);
        c = mix3(c, INK, (1 - sstep(0.008f, 0.02f, std::fabs(de))) * scared * (y < top ? 1.f : 0.f));
        float dp = sdEllipse(x - gx * 1.6f, y - gy * 1.6f, 0.04f, 0.055f);
        c = mix3(c, INK, fill(dp, AA) * clipY * scared);
        if (scared > 0.99f) continue;
      }
      float de = sdEllipse(x - gx, y - gy, rx, ry);
      c = mix3(c, INK, fill(de, AA) * clipY * (1 - scared));
      float hl = sdEllipse(x - gx + rx * 0.3f, y - gy - ry * 0.38f, 0.024f, 0.03f);
      c = mix3(c, hex(0xffffff), fill(hl, AA) * clipY * (1 - scared));
      if (f.lidTop > 0.85f) c = mix3(c, INK, (1 - sstep(0.01f, 0.022f, std::fabs(y + 0.02f))) * fill(sdEllipse(x, y, rx * 1.3f, ry), AA));
    }
    // brows
    float bx0 = ex - s * 0.15f, bx1 = ex + s * 0.13f;
    float by = 0.36f + f.browRaise * 0.07f;
    float yi = by + f.browAngle * 0.075f, yo = by - f.browAngle * 0.03f;
    float db = sdSeg(u, v, bx0, yi, bx1, yo - f.age * 0.06f);
    if (f.age > 0) db += 0.012f * f.age * std::sin(u * 90 + v * 40);   // shaggy
    V3 bc = (f.blind || f.age > 0) ? f.brow : (f.mask ? INK : mix3(INK, f.brow, 0.35f));
    if (f.mask && maskA > 0.5f) bc = mix3(f.maskCol, INK, 0.7f);
    c = mix3(c, bc, fill(db - f.browThick * 0.55f, 0.012f));
  }
  if (f.glasses) {
    for (int s = -1; s <= 1; s += 2) { float d = std::fabs(sdEllipse(u - s * 0.3f, v - 0.12f, 0.19f, 0.19f)); c = mix3(c, f.glassCol, 1 - sstep(0.014f, 0.026f, d)); }
    c = mix3(c, f.glassCol, 1 - sstep(0.012f, 0.022f, sdSeg(u, v, -0.11f, 0.16f, 0.11f, 0.16f)));
  }
  if (f.female && !f.dead && !f.blind) for (int s = -1; s <= 1; s += 2) {   // lashes + a touch of eyeshadow
    float ex = s * 0.3f, ey = 0.12f, ry = 0.14f * f.eyeScale, rx = 0.085f * f.eyeScale; float top = ry - 2 * ry * f.lidTop;
    for (int k = 0; k < 2; k++) { float ax = ex + s * (rx * 0.6f + k * 0.03f), ay = ey + top * 0.75f; float d = sdSeg(u, v, ax, ay, ax + s * 0.06f, ay + 0.04f + k * 0.015f); c = mix3(c, f.lashCol, 1 - sstep(0.007f, 0.016f, d)); }
    c = mix3(c, mix3(c, hex(0x9a6a8a), 0.5f), 0.5f * fill(sdEllipse(u - ex, v - ey - top * 0.6f, rx * 1.5f, 0.05f), 0.03f) * (1 - fill(sdEllipse(u - ex, v - ey, rx * 1.1f, ry), 0.01f)));
  }
  // mouth
  {
    float mx = u, my = v + 0.38f; float w = f.mouthW * 0.9f;
    if (f.female && f.mouthOpen < 0.05f) { float yc0 = f.mouthCurve * (mx * mx / (w * w) - 0.5f) * 0.09f; c = mix3(c, f.lipCol, fill(sdEllipse(mx, my - yc0, w * 0.62f, 0.042f), 0.012f)); }
    float yc = f.mouthCurve * (mx * mx / (w * w) - 0.5f) * 0.09f;
    float o = f.mouthOpen;
    if (o < 0.05f) {
      float d = std::fabs(my - yc); c = mix3(c, INK, (1 - sstep(0.012f, 0.024f, d)) * sstep(w + 0.01f, w - 0.02f, std::fabs(mx)));
    } else {
      float hgt = 0.025f + o * 0.13f; float ww = w * (0.95f - 0.25f * o);
      float d = sdEllipse(mx, my - yc + hgt * 0.1f, ww, hgt);
      V3 in = INK; if (my - yc > hgt * 0.5f) in = hex(0xf4f4f0); if (my - yc < -hgt * 0.55f) in = hex(0xc04a5a);
      c = mix3(c, in, fill(d, AA));
      c = mix3(c, INK, 1 - sstep(0.01f, 0.02f, std::fabs(d)));
    }
  }
  if (f.bullet) {
    float d = sdEllipse(u + 0.05f, v - 0.58f, 0.06f, 0.06f);
    c = mix3(c, hex(0x5a0606), fill(d - 0.045f, 0.03f) * 0.8f); c = mix3(c, hex(0x100202), fill(d, 0.01f));
    c = mix3(c, hex(0x7a0a0a), 1 - sstep(0.014f, 0.026f, sdSeg(u, v, -0.05f, 0.52f, -0.03f, 0.3f)));
  }
  return c;
}
