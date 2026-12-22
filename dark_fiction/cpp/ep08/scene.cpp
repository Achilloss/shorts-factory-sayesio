// EP 8 — THE CRACK IN THE SKY. A boy at a telescope finds a crack in the night sky; behind it, an eye. He waves.
// Pull back: his whole snowy world is a snow globe in a giant girl's hands. Cracked ones go in the bin. Her ceiling has a crack too.
#include "meta.hpp"
#include "lines.hpp"
#include "../episode.hpp"
inline Built putB(Scene& S, const char* n, Look L, const Pose& p) { L.face.eyeScale = std::min(L.face.eyeScale, 1.192f); return put(S, n, L, p); }   // above 1.2 the engine drops the brows
#define put putB

enum { K_SKY = 100, K_CEIL, K_MINISKY };
// ---------------------------------------------------------------- the little world (boy scale). Ground at y = 0, dome centre at DC.
const V3 DC(0, 12, 0); const float DR = 34.f;
const V3 CD = norm(V3(-0.10f, 0.50f, -0.86f)), CU = norm(cross(CD, V3(0, 1, 0))), CV = cross(CU, CD);   // crack centre on the dome, tangent axes (right, up)
const V3 CP = DC + CD * DR;
const V3 EYEP(0, 4.1f, 0);                       // telescope eyepiece
const V3 AIM = norm(CP - EYEP);
const V3 BOY0(0, 0.8f, 0.85f), BOY1(-2.3f, 0.3f, 0.9f), DADD(-3.6f, 0.3f, 8.6f), DAD0(1.6f, 0.3f, 4.6f), DAD1(0, 0.3f, 2.75f), DAD2(0.9f, 0.3f, 3.3f);
const float SPLIT = 10.5f, EYE = 13.2f, WAVE = 16.5f, PULL = 18.9f, DROP = 30.0f, BINT = 30.8f, CEIL = 33.4f;
Look boyL, dadL, girlL, momL;
const float K = 1.08f / DR;                       // the globe in the giant room
const V3 GIRL(0, 0, 0), GLOBE(0, 2.75f, 1.95f), BIN(5.0f, 0, 2.2f), MOMP(-3.6f, 0, -3.6f);
const float RH = 10.5f; const V3 CC(4.0f, RH, 1.0f);

struct Seg { V3 a, b; float s, w; };              // crack segments in tangent coordinates (x, y), s = distance along the branch
std::vector<Seg> CRACK;
void mkCrack() {
  std::function<void(float, float, float, int, float, int, float)> br = [&](float x, float y, float a, int n, float s, int dep, float w) {
    float seed = x * 91.7f + y * 37.3f + a * 11.1f, a0 = a;
    for (int i = 0; i < n; i++) {
      a = a0 + (hash1(seed + i * 2.7f) - .5f) * 1.5f; float L = 0.085f + 0.05f * hash1(seed + i * 5.1f);
      float x2 = x + std::cos(a) * L, y2 = y + std::sin(a) * L; float ww = w * (1.f - 0.75f * i / n);
      CRACK.push_back({V3(x, y, 0), V3(x2, y2, 0), s, ww}); s += L; x = x2; y = y2;
      if (dep < 2 && hash1(seed + i * 9.3f) < 0.3f) br(x, y, a0 + (hash1(seed + i) < .5f ? 1 : -1) * (0.6f + 0.6f * hash1(seed + i * 3.f)), n / 2, s, dep + 1, ww * 0.7f);
    }
  };
  br(0, 0, 1.45f, 17, 0, 0, .34f); br(0, 0, 0.35f, 11, 0, 0, .28f); br(0, 0, 2.6f, 12, 0, 0, .28f); br(0, 0, 3.9f, 7, 0, 0, .24f); br(0, 0, 5.3f, 7, 0, 0, .24f);
}
V3 domeDir(float x, float y) { float a = std::sqrt(x * x + y * y); if (a < 1e-5f) return CD; return CD * std::cos(a) + (CU * (x / a) + CV * (y / a)) * std::sin(a); }
M3 alongY(V3 d) { d = norm(d); V3 x = norm(cross(d, std::fabs(d.z) < .9f ? V3(0, 0, 1) : V3(1, 0, 0))); return {x, d, cross(x, d)}; }
Part ball(V3 c, float r, V3 col, int res = 12) { return P(V3(r, r, r), r, T(c), col, PLAIN, res); }
Part cyl(V3 c, float r, float hh, V3 col, int kind = PLAIN, float e = .05f) { Part p = P(V3(r, hh, r), e, T(c), col, kind); p.shape = 1; return p; }
Part rod(V3 a, V3 b, float r, V3 col, int kind = PLAIN) { Part p = P(V3(r, len(b - a) / 2, r), r * .3f, TR((a + b) * .5f, alongY(b - a)), col, kind); p.shape = 1; return p; }
Part inside(Part p) { p.xf.m.c0 = -p.xf.m.c0; p.noShadow = true; return p; }   // mirrored: seen from the inside

// how far the crack has run, how wide the hole is, where the eye looks, its lid (globals set per frame, read by the sky material)
float gGrow = 0.3f, gOpen = 0, gLid = 0, gLookX = 0, gLookY = 0, gCeilOpen = 0;
const V3 GSKIN = hex(0xb79ae0);

// a hole with jagged edge and an eye behind it. (x, y) in units where the hole is about 1 wide. returns 0 outside
float holeEye(float x, float y, float open, V3 skin, V3 iris, float lid, float lx, float ly, V3& c, V3& rim) {
  float ph = std::atan2(y, x), r = std::sqrt(x * x + y * y);
  float k = (ph + PI_F) / (2 * PI_F) * 15; int i = (int)std::floor(k); float f = k - i;
  float jag = mixf(hash1(i % 15 + 3.f), hash1((i + 1) % 15 + 3.f), f); float R = open * (0.78f + 0.42f * jag);
  rim = V3(.75f, .95f, 1.3f) * (open > 0.02f ? sstep(R + 0.09f, R, r) * sstep(R - 0.05f, R, r) : 0.f);
  if (r > R || open < 0.02f) return 0;
  c = skin * (0.55f + 0.25f * y + 0.15f * (1 - r));
  c = c * (0.55f + 0.45f * sstep(R, R - 0.3f, r));                                   // depth under the broken edge
  float ey = y + 0.05f, de = sdEllipse(x, ey, 0.62f, 0.52f), top = 0.52f - 1.04f * lid;
  c = mix3(c, hex(0x7a4aa8) * .8f, 0.5f * fill(sdEllipse(x, ey - .12f, 0.72f, 0.6f), .06f));   // eyeshadow
  if (ey < top) {
    V3 e = V3(.95f, .93f, .98f) * (0.75f + 0.25f * sstep(0.5f, -0.3f, ey - top + .5f));
    float dx = x - lx, dy = ey - ly, d = std::sqrt(dx * dx + dy * dy);
    V3 ir = iris * (0.55f + 0.6f * clampf(d / .3f)) * (0.85f + 0.25f * std::sin(std::atan2(dy, dx) * 26));
    e = mix3(e, ir, fill(d - .31f, .015f)); e = mix3(e, iris * .2f, 1 - sstep(.012f, .03f, std::fabs(d - .31f)));
    e = mix3(e, V3(.004f, .004f, .008f), fill(d - .15f, .015f));
    e = mix3(e, V3(1.6f, 1.6f, 1.7f), fill(std::hypot(dx + .11f, dy - .13f) - .055f, .012f));
    c = mix3(c, e, fill(de, .012f));
  }
  float lidd = std::fabs(ey - std::min(top, 0.52f * std::sqrt(std::max(0.f, 1 - x * x / .3844f))));
  c = mix3(c, V3(.01f, .006f, .02f), (1 - sstep(.02f, .045f, lidd)) * fill(std::fabs(x) - .62f, .02f));
  for (int q = 0; q < 6; q++) { float a = 0.35f + q * 0.48f; V3 p0(std::cos(a) * .62f, std::sin(a) * std::min(.52f, std::max(top, -.4f)), 0); c = mix3(c, V3(.01f, .006f, .02f), 1 - sstep(.014f, .032f, sdSeg(x, ey, p0.x, p0.y, p0.x * 1.18f, p0.y + .13f))); }
  return 1;
}
V3 stars(V3 d, float slide) {
  V3 c; float az = std::atan2(d.x, d.z), el = std::asin(clampf(d.y, -1, 1));
  for (int L = 0; L < 2; L++) {
    float n = L ? 17.f : 9.f; float yy = (el + slide * (1 + .5f * L)) * n; float row = std::floor(yy), ce = std::max(.15f, std::cos((row + .5f) / n - slide)); float m = std::floor(6.2832f * n * ce); float xx = (az + PI_F) / 6.2832f * m, col = std::floor(xx);
    float h = hash2(col + L * 71, row); if (h < (L ? .5f : .55f)) continue;
    float px = xx - col - (.25f + .5f * hash2(col, row + 9)), py = yy - row - (.25f + .5f * hash2(col + 5, row));
    float rr = (L ? .07f : .10f) * (.5f + hash2(col + 2, row + 3)); py /= 1 + 5 * clampf(slide * 3);
    float s = clampf(1.3f - std::sqrt(px * px + py * py) / rr); float tw = .75f + .25f * std::sin(g_time * 3 + h * 90);
    c += mix3(V3(.7f, .85f, 1.3f), V3(1.3f, 1.05f, .7f), hash2(col + 8, row + 1)) * (s * s * tw * 1.3f);
  }
  return c;
}
bool epMat(const Scene& S, const Part& pt, const GB& g, V3& out, V3& emis, float& spec, float& shin, V3& n) {
  if (pt.kind == K_SKY || pt.kind == K_MINISKY) {
    V3 d = norm(V3(-g.l.x, g.l.y, g.l.z)); spec = 0; out = V3();
    float up = clampf(d.y * .8f + .35f);
    V3 c = mix3(V3(.075f, .06f, .17f), V3(.006f, .012f, .06f), std::sqrt(up)); c += V3(.09f, .035f, .11f) * std::pow(clampf(1 - std::fabs(d.y + .28f) * 2.2f), 2.f);
    float neb = vnoise(d.x * 3 + 7, d.y * 4 + d.z * 3); c += V3(.03f, .035f, .10f) * neb * neb;
    if (pt.kind == K_MINISKY) { emis = c * 1.5f + stars(d, 0) * .5f; return true; }
    float cs = clampf(dot(d, CD), -1, 1), a = std::acos(cs); float x = dot(d, CU), y = dot(d, CV), q = std::sqrt(x * x + y * y) + 1e-6f; x = x / q * a; y = y / q * a;
    float slide = clampf((g_time - SPLIT) / 4.5f) * .5f * sstep(1.0f, .15f, a) * (g_time > SPLIT ? 1 : 0);
    c += stars(d, slide);
    float md = std::acos(clampf(dot(d, norm(V3(.62f, .42f, -.66f))), -1, 1)); c += V3(1.5f, 1.45f, 1.2f) * fill(md - .055f, .004f) + V3(.10f, .10f, .13f) * std::exp(-md * 9);
    c += V3(.10f, .22f, .42f) * gGrow * std::exp(-a * 5);
    V3 h, rim; if (holeEye(x / .44f, y / .44f, gOpen, GSKIN, hex(0x38d0b0), gLid, gLookX, gLookY, h, rim) > 0) c = h * .8f; c += rim * .6f;
    emis = c; return true;
  }
  if (pt.kind == K_CEIL) {
    out = pt.col * (.94f + .06f * vnoise(g.p.x * 2, g.p.z * 2)); V3 h, rim;
    float x = (g.p.x - CC.x) / 1.9f, y = (g.p.z - CC.z) / 1.9f; float in = holeEye(x, y, gCeilOpen, hex(0x5aa0a0), hex(0xf0a020), gLid, .05f * std::sin(g_time * 5), -.12f, h, rim);
    if (in > 0) { out = V3(); emis = h * .75f; } emis += rim * .5f; return true;
  }
  return false;
}

// ---------------------------------------------------------------- characters
void setup() {
  g_epMat = epMat; mkCrack();
  // SAM: 8, red bobble hat, emerald coat, freckles
  boyL.face.skin = hex(0xf0b88a); boyL.face.freckles = true; boyL.face.blush = .7f; boyL.hat = HAT_BEANIE; boyL.hatCol = hex(0xe02830); boyL.hatCol2 = hex(0xf6f0e0);
  boyL.hairStyle = H_SHORT; boyL.hair = hex(0xc8702a); boyL.top = hex(0x149a58); boyL.top2 = hex(0xf0d040); boyL.pattern = 3; boyL.legs = hex(0x34406a); boyL.shoes = hex(0xe8a020);
  // DAD: ginger full beard, mustard cardigan over a checked shirt, square glasses
  dadL.face.skin = hex(0xe2a070); dadL.face.brow = hex(0x8a3a10); dadL.hairStyle = H_SIDE; dadL.hair = hex(0xb04a18); dadL.beard = B_FULL; dadL.beardCol = hex(0xc05a20);
  dadL.top = hex(0xd89a20); dadL.top2 = hex(0x3a6ab8); dadL.pattern = 1; dadL.legs = hex(0x4a3226); dadL.shoes = hex(0x241810);
  // THE GIANT GIRL: lavender skin, teal pigtails, pink dress, yellow headband
  girlL.face.skin = GSKIN; girlL.face.female = true; girlL.face.lipCol = hex(0xe04a8a); girlL.face.brow = hex(0x0a5a5a); girlL.face.blush = .5f; girlL.hairStyle = H_PIGTAILS; girlL.hair = hex(0x18a89a);
  girlL.hat = HAT_HEADBAND; girlL.hatCol = hex(0xffd030); girlL.top = hex(0xf05a98); girlL.top2 = hex(0xffe0ec); girlL.pattern = 7; girlL.legs = hex(0xffe0ec); girlL.shoes = hex(0xd02860);
  // HER MOTHER: same skin, dark teal bun, plum coat, gold glasses
  momL.face.skin = hex(0xa488d0); momL.face.female = true; momL.face.lipCol = hex(0x8a1a4a); momL.face.glasses = true; momL.face.glassCol = hex(0xd8a830); momL.face.brow = hex(0x083a40);
  momL.hairStyle = H_BUN; momL.hair = hex(0x0c5a62); momL.top = hex(0x5a2068); momL.top2 = hex(0xe8c860); momL.pattern = 5; momL.legs = hex(0x2c1236); momL.shoes = hex(0x140a18);
}

// ---------------------------------------------------------------- the snowy yard (boy scale)
void crackGeo(std::vector<Part>& o, float grow, float bright) {
  for (const Seg& s : CRACK) {
    float k = clampf((grow * 2.0f - s.s) / .09f); if (k <= 0) continue;
    V3 a = domeDir(s.a.x, s.a.y), b = domeDir(s.b.x, s.b.y); b = norm(mix3(a, b, k)); V3 pa = DC + a * (DR - .25f), pb = DC + b * (DR - .25f);
    V3 y = norm(pb - pa), nn = norm(a + b), x = cross(y, nn); float w = s.w * (.5f + .6f * grow);
    Part p = P(V3(w, len(pb - pa) / 2 + w * .4f, .3f), .02f, Xf{{x, y, nn}, (pa + pb) * .5f}, hex(0xeaf6ff), PLAIN, 1); p.emis = V3(.75f, 1.0f, 1.35f) * bright; p.noShadow = true; o.push_back(p);
  }
}
void miniGlobe(std::vector<Part>& o, V3 c, float r) {   // the little snow globe on the table: cracked
  Xf X = T(c); auto add = [&](Part p) { p.xf = X * p.xf; o.push_back(p); };
  add(cyl(V3(0, .12f * r, 0), .85f * r, .2f * r, hex(0x6a3a1c), WOOD)); add(cyl(V3(0, .36f * r, 0), .88f * r, .06f * r, hex(0xd8a830)));
  add(cyl(V3(0, .5f * r, 0), .78f * r, .08f * r, hex(0xf0f6ff))); add(box(V3(.2f * r, .75f * r, -.1f * r), V3(.2f, .2f, .2f) * r, hex(0xb84a30))); add(box(V3(.2f * r, 1.0f * r, -.1f * r), V3(.27f, .07f, .27f) * r, hex(0xffffff)));
  add(box(V3(-.25f * r, .78f * r, .2f * r), V3(.08f, .2f, .07f) * r, hex(0x149a58))); add(box(V3(-.25f * r, 1.04f * r, .2f * r), V3(.08f, .08f, .08f) * r, hex(0xe02830)));   // a tiny boy in green, red hat
  Part gl = ball(V3(0, 1.1f * r, 0), r, hex(0xbfe4ff), 14); gl.alpha = .26f; gl.spec = 1.2f; gl.shin = 90; gl.noShadow = true; gl.emis = V3(.03f, .06f, .1f); add(gl);
  V3 cc(0, 1.1f * r, 0); float pts[7][2] = {{-.5f, .75f}, {-.32f, .5f}, {-.1f, .55f}, {.05f, .2f}, {.3f, .12f}, {.12f, -.1f}, {.5f, .45f}};
  auto D = [&](int i) { return cc + norm(V3(pts[i][0], pts[i][1], .8f)) * (r * 1.01f); };
  int e[6][2] = {{0, 1}, {1, 2}, {2, 3}, {3, 4}, {3, 5}, {4, 6}};
  for (auto& q : e) { Part p = rod(D(q[0]), D(q[1]), .028f * r, hex(0xffffff)); p.emis = V3(.7f, .85f, 1.f); add(p); }
}
void yard(std::vector<Part>& o, float t, bool outside) {
  Part sky = inside(P(V3(DR, DR, DR), DR, T(DC), V3(), K_SKY, 26)); o.push_back(sky);
  o.push_back(cyl(V3(0, -.5f, 0), 31.9f, .5f, hex(0xc4d4f0), PLAIN, .1f));
  for (int i = 0; i < 9; i++) { float a = i * .7f + .4f, r = 13 + 9 * hash1(i * 3.f); Part m = ball(V3(std::sin(a) * r, -1.6f, std::cos(a) * r), 3.f + 1.5f * hash1(i), hex(0xc4d4f0), 8); m.xf.m.c1 = V3(0, .6f, 0); o.push_back(m); }
  // deck
  o.push_back(box(V3(0, .15f, 1.6f), V3(5.4f, .15f, 4.6f), hex(0x9a5a2e), WOOD)); for (int i = 0; i < 9; i++) o.push_back(box(V3(0, .305f, -2.6f + i * 1.05f), V3(5.4f, .006f, .03f), hex(0x4a2814)));
  for (int s = -1; s <= 1; s += 2) for (int i = 0; i < 4; i++) { o.push_back(box(V3(s * 5.2f, 1.2f, -2.6f + i * 2.8f), V3(.12f, 1.1f, .12f), hex(0xe8ecf4))); if (i < 3) o.push_back(box(V3(s * 5.2f, 2.1f, -1.2f + i * 2.8f), V3(.08f, .1f, 1.4f), hex(0xe8ecf4))); }
  // lantern posts at the two front corners
  for (int s = -1; s <= 1; s += 2) { Part l = box(V3(s * 5.2f, 2.65f, -2.6f), V3(.24f, .32f, .24f), hex(0xffc060)); l.emis = V3(1.7f, .95f, .35f); l.noShadow = true; o.push_back(l); o.push_back(box(V3(s * 5.2f, 3.05f, -2.6f), V3(.3f, .07f, .3f), hex(0x2a2a34))); }
  // house behind (+z)
  o.push_back(box(V3(0, 4.6f, 12.4f), V3(9, 4.8f, 2.4f), hex(0xb8432e), BRICK)); o.back().col2 = hex(0x6a2418);
  o.push_back(boxR(V3(0, 10.3f, 11.6f), V3(9.8f, .35f, 2.4f), 0, hex(0xe2ecff))); o.back().xf.m = rotX(.5f); o.push_back(box(V3(0, 9.4f, 9.7f), V3(9.8f, .2f, .3f), hex(0xe2ecff)));
  o.push_back(box(V3(5, 12.0f, 12.4f), V3(.8f, 1.8f, .8f), hex(0x7a2c20), BRICK)); o.push_back(box(V3(5, 13.9f, 12.4f), V3(.95f, .15f, .95f), hex(0xe2ecff)));
  auto win = [&](V3 c, V3 h) { o.push_back(box(c, h + V3(.18f, .18f, 0), hex(0xf0f0f0))); Part w = box(c + V3(0, 0, -.06f), h, hex(0xffc060)); w.emis = V3(1.35f, .8f, .32f); w.noShadow = true; o.push_back(w); o.push_back(box(c + V3(0, 0, -.12f), V3(.06f, h.y, .04f), hex(0xf0f0f0))); o.push_back(box(c + V3(0, 0, -.12f), V3(h.x, .06f, .04f), hex(0xf0f0f0))); };
  win(V3(3.6f, 5.2f, 9.98f), V3(1.7f, 1.4f, .05f)); win(V3(-7.0f, 5.2f, 9.98f), V3(.9f, 1.2f, .05f));
  { Part d = box(V3(-3.6f, 3.3f, 9.96f), V3(1.5f, 3.1f, .05f), hex(0xffc060)); d.emis = V3(1.1f, .6f, .22f); d.noShadow = true; o.push_back(d); o.push_back(boxR(V3(-5.6f, 3.3f, 9.2f), V3(1.1f, 3.1f, .1f), .75f, hex(0x2a6a5a), WOOD)); }   // open door
  // pines around
  for (int i = 0; i < 15; i++) { float a = i * .42f - 3.0f; float r = 19 + 8 * hash1(i * 5.f); V3 c(std::sin(a) * r, 0, -std::cos(a) * r); if (c.z > 6) continue; float s = 1.1f + .7f * hash1(i * 2.f);
    o.push_back(cyl(c + V3(0, 1 * s, 0), .35f * s, 1.f * s, hex(0x4a2c1a)));
    for (int k = 0; k < 4; k++) { float rr = (2.1f - k * .5f) * s; Part q = cyl(c + V3(0, (2.3f + k * 1.35f) * s, 0), rr, .62f * s, hex(k % 2 ? 0x1f6a54 : 0x185a4a), PLAIN, .45f * s); o.push_back(q); Part w = cyl(c + V3(0, (2.72f + k * 1.35f) * s, 0), rr * .82f, .25f * s, hex(0xd4e2fa), PLAIN, .2f * s); o.push_back(w); } }
  // table with the snow globe, a mug, a star chart
  V3 tb(3.2f, .3f, 2.0f); o.push_back(cyl(tb + V3(0, 2.0f, 0), 1.05f, .09f, hex(0xf0e6d0), WOOD)); o.push_back(cyl(tb + V3(0, 1.f, 0), .14f, 1.f, hex(0xd0c4a8)));
  miniGlobe(o, tb + V3(-.25f, 2.09f, -.1f), .52f); o.push_back(cyl(tb + V3(.62f, 2.3f, .35f), .17f, .2f, hex(0x3a8ae0)));
  // crate, telescope on its tripod
  o.push_back(box(V3(0, .55f, .95f), V3(.95f, .25f, .75f), hex(0xc88a48), WOOD));
  V3 ax = AIM; Part tube = rod(EYEP + ax * .45f, EYEP + ax * 3.6f, .3f, hex(0xc8202c)); tube.spec = .8f; tube.shin = 50; o.push_back(tube);
  o.push_back(rod(EYEP + ax * 3.3f, EYEP + ax * 3.9f, .38f, hex(0xe0b040), METAL)); o.push_back(rod(EYEP + ax * .05f, EYEP + ax * .5f, .15f, hex(0x20222a), METAL)); o.push_back(rod(EYEP + ax * 1.5f, EYEP + ax * 1.75f, .34f, hex(0xe0b040), METAL));
  V3 pv = EYEP + ax * 1.6f - V3(0, .3f, 0); for (int i = 0; i < 3; i++) { float a = i * 2.094f + .5f; o.push_back(rod(pv, V3(pv.x + std::sin(a) * 1.0f, .3f, pv.z - .3f + std::cos(a) * .9f), .07f, hex(0x2c2e38), METAL)); }
  crackGeo(o, gGrow, outside ? .8f : 1.f);
  // snow in the air
  for (int i = 0; i < (outside ? 90 : 170); i++) { float sp = 1.0f + hash1(i * 3.f); float y = 14 - std::fmod(t * sp + hash1(i) * 14, 14.f); float R = outside ? 24 : 13;
    V3 p((hash1(i * 7.f) - .5f) * 2 * R + .5f * std::sin(t + i), y, (hash1(i * 11.f) - .5f) * 2 * R - 2); if (std::fabs(p.x) < 3.6f && p.z > -6 && p.z < 9 && y > 2.5f) continue; float r = outside ? .16f : .05f; Part f = P(V3(r, r, r), r * .5f, T(p), hex(0xffffff), PLAIN, 1); f.emis = V3(.3f, .34f, .42f); f.noShadow = true; o.push_back(f); }
}

// the boy, the dad: poses over the inside story (also used, tiny, inside the globe)
void family(Scene& S, float t) {
  { Look B = boyL; Pose p; p.scale = .72f; float side = prog(t, 5.0f, 5.9f), back = prog(t, 9.7f, 10.4f); p.pos = mix3(BOY0, BOY1, smooth(side)); if (t > 9.7f) p.pos = mix3(BOY1, V3(-1.5f, .3f, 1.6f), smooth(back));
    float call = kf(t, {{1.55f, 0}, {1.8f, 1}, {4.6f, 1}, {5.0f, .6f}, {5.9f, 0}}); if (t < 5.9f) p.yaw = PI + .0f; else p.yaw = mixf(PI - .55f, PI, prog(t, 9.7f, 10.4f));
    if (t < 1.55f) { p.lean = .06f; } p.headYaw = 0;
    // on "Dad!" the head whips round to the house, then back up at the sky
    float hy = kf(t, {{1.55f, 0}, {1.8f, 1.15f}, {2.9f, 1.15f}, {3.2f, .15f}, {4.4f, .15f}, {4.8f, 1.1f}, {5.6f, .6f}, {6.0f, 0}}); p.headYaw = hy;
    p.headPitch = kf(t, {{1.55f, -.1f}, {2.9f, -.12f}, {3.3f, -.5f}, {4.4f, -.45f}, {4.8f, -.1f}, {9.8f, -.1f}, {10.6f, -.62f}, {PULL + 6, -.62f}});
    float hold = kf(t, {{1.4f, 1}, {1.8f, 0}}); p.armLp = -1.35f * hold - .1f; p.armRp = -1.35f * hold - .1f; p.armLr = p.armRr = -.12f * hold;
    float pt = kf(t, {{2.9f, 0}, {3.25f, 1}, {4.5f, 1}, {4.9f, 0}}); p.armLp = mixf(p.armLp, -2.35f, pt);   // points at the sky
    float wv = kf(t, {{WAVE, 0}, {WAVE + .45f, 1}, {60, 1}}); p.armRp = mixf(p.armRp, -2.95f, wv); p.armRr = wv * (.25f + .32f * std::sin(t * 8.5f)); p.pos.y += .02f * std::sin(t * 2.2f);
    if (t > 10.5f && t < WAVE) p.lean = -.08f;
    B.face.browRaise = .1f; B.face.browAngle = kf(t, {{0, .3f}, {WAVE - .4f, .6f}, {WAVE + .4f, .15f}}); B.face.eyeScale = kf(t, {{1.4f, 1.f}, {1.8f, 1.22f}, {5.2f, 1.22f}, {5.5f, 1.05f}, {10.4f, 1.05f}, {10.8f, 1.22f}, {WAVE, 1.2f}, {WAVE + .6f, 1.06f}});
    B.face.mouthCurve = -.25f; B.face.mouthOpen = std::max(talk("L1", t), kf(t, {{10.5f, 0}, {10.9f, .4f}, {WAVE, .3f}, {WAVE + .5f, .1f}})); B.face.gazeY = t > 10 ? .8f : 0; if (t < 1.5f) B.face.lidTop = .1f; blinkFace(B.face, t, 1);
    put(S, "boy", B, p); }
  { Look D = dadL; Pose p; float w1 = prog(t, 3.5f, 5.3f), w2 = prog(t, 6.5f, 7.2f), b = prog(t, 9.2f, 10.2f);
    p.pos = mix3(DADD, DAD0, smooth(w1)); p.pos = mix3(p.pos, DAD1, smooth(w2)); if (t > 9.2f) p.pos = mix3(DAD1, DAD2, smooth(b));
    p.yaw = w1 < 1 ? yawTo(DADD, DAD0) : w2 < 1 ? yawTo(DAD0, BOY0) : PI; if (t < 3.5f) p.yaw = PI - .5f;
    float wk = (w1 > 0 && w1 < 1) || (w2 > 0 && w2 < 1) ? std::sin(t * 9) * .55f : 0; p.legLp = wk; p.legRp = -wk; p.armLp = -wk * .7f; p.armRp = wk * .7f;
    float bend = kf(t, {{6.8f, 0}, {7.4f, 1}, {9.15f, 1}, {9.5f, 0}}); p.lean = .82f * bend; p.headPitch = -.7f * bend; p.armLp = mixf(p.armLp, -1.0f, bend); p.armRp = mixf(p.armRp, -1.75f, bend); p.armRr = -.1f * bend;
    float awe = kf(t, {{9.2f, 0}, {9.6f, 1}}); if (awe > 0) { p.headPitch = mixf(-.7f * bend, -.5f, awe); p.lean = mixf(p.lean, -.1f, awe * (1 - bend)); }
    float guard = kf(t, {{15.3f, 0}, {15.8f, 1}}); p.armLp = mixf(p.armLp, -1.15f, guard); p.armLr = .18f * guard; p.armRp = mixf(p.armRp, -.9f, guard * .6f);   // an arm out over the boy
    if (awe >= 1) { p.pos.x += .012f * std::sin(t * 31); }
    if (t < 6.5f) p.headYaw = .25f * std::sin(t * 1.3f);
    D.face.mouthCurve = -.3f; D.face.browRaise = kf(t, {{5, .3f}, {9.2f, .2f}, {9.6f, .5f}}); D.face.browAngle = .7f * awe; D.face.eyeScale = 1 + .24f * awe; D.face.tremble = awe * .8f; D.face.gazeY = awe * .7f;
    D.face.mouthOpen = std::max(talk("L2", t), awe * .45f); if (t < 9.2f) blinkFace(D.face, t, 6);
    put(S, "dad", D, p); }
}

// ---------------------------------------------------------------- the giant's room
void binGlobe(std::vector<Part>& o, Xf X, int i, float t) {   // a thrown-away globe with a child looking up through a telescope, waving
  auto add = [&](Part p) { p.xf = X * p.xf; o.push_back(p); };
  const uint32_t tops[] = {0xe8a020, 0x3a8ae0, 0xd83a5a, 0x8a4ad0, 0x20b0a0, 0xf07030, 0x149a58}, hats[] = {0x3a5ae0, 0xffd030, 0x20a060, 0xf05a98, 0xf0f0f0, 0xe02830, 0x20c0d0}, sk[] = {0xf0b88a, 0x8a5a3a, 0xd89a6a, 0xf6d0b0, 0x5a3a28, 0x8ad0a0, 0xe0c060};
  add(cyl(V3(0, -.62f, 0), .82f, .24f, hex(i % 3 ? 0x6a3a1c : 0x3a2a5a), WOOD)); add(cyl(V3(0, -.36f, 0), .92f, .05f, hex(0xd8a830), METAL));
  Part sky = inside(P(V3(.98f, .98f, .98f), .98f, T(V3()), V3(), K_MINISKY, 12)); add(sky);
  Part sn = cyl(V3(0, -.36f, 0), .9f, .1f, hex(0xd8e6ff)); sn.emis = V3(.02f, .03f, .05f); add(sn);
  int c = i % 7; float w = .3f + .5f * std::sin(t * 7 + i * 1.7f);
  auto em = [&](Part p) { p.emis = p.col * .16f; add(p); };
  em(box(V3(0, -.08f, 0), V3(.13f, .15f, .08f), hex(0x34406a))); em(box(V3(0, .2f, 0), V3(.15f, .15f, .09f), hex(tops[c])));
  em(box(V3(-.22f, .2f, 0), V3(.06f, .15f, .07f), hex(tops[c]))); { Part a = P(V3(.06f, .17f, .07f), .02f, TR(V3(.22f, .34f, 0), rotZ(-w * .5f)) * T(V3(0, .1f, 0)), hex(tops[c]), PLAIN, 2); em(a); Part hd = P(V3(.06f, .06f, .07f), .02f, TR(V3(.22f, .34f, 0), rotZ(-w * .5f)) * T(V3(0, .3f, 0)), hex(sk[c]), PLAIN, 2); em(hd); }
  em(cyl(V3(0, .47f, 0), .125f, .12f, hex(sk[c]), PLAIN, .04f)); em(cyl(V3(0, .59f, -.01f), .14f, .06f, hex(hats[c]), PLAIN, .04f));
  for (int s = -1; s <= 1; s += 2) add(box(V3(s * .045f, .49f, .12f), V3(.017f, .03f, .01f), hex(0x101010)));
  em(rod(V3(-.42f, .12f, .18f), V3(-.2f, .5f, .42f), .06f, hex(0xc8202c))); em(rod(V3(-.34f, .24f, .28f), V3(-.4f, -.3f, .3f), .02f, hex(0x202028)));
  Part gl = ball(V3(), 1.f, hex(0xcfe8ff), 12); gl.alpha = .14f; gl.spec = 1.3f; gl.shin = 80; gl.noShadow = true; add(gl);
  for (int k = 0; k < 7; k++) { float a = i * 1.3f + k * .55f; float el = .75f - .13f * k + .25f * hash1(i * 7.f + k); float a2 = a + .5f, el2 = .75f - .13f * (k + 1) + .25f * hash1(i * 7.f + k + 1);
    V3 p0 = V3(std::cos(el) * std::sin(a), std::sin(el), std::cos(el) * std::cos(a)) * 1.01f, p1 = V3(std::cos(el2) * std::sin(a2), std::sin(el2), std::cos(el2) * std::cos(a2)) * 1.01f; Part q = rod(p0, p1, .013f, hex(0xffffff)); q.emis = V3(.5f, .6f, .75f); q.noShadow = true; add(q); }
}
void giantRoom(Scene& S, float t) {
  RoomOpt R; R.floorKind = CARPET; R.floor = hex(0x3a9a90); R.wallKind = WALL; R.wallA = hex(0xf0b060); R.wallB = hex(0xe89848); R.ceiling = false; R.window = 2; R.winOff = 1.5f; R.winW = 4; R.winY0 = 3.4f; R.winY1 = 7.4f; R.sky0 = hex(0xe07050); R.sky1 = hex(0x5a3a80);
  auto& o = S.parts; addRoom(o, V3(0, 0, 0), 8, 9, RH, R);
  { Part c = P(V3(8, .2f, 9), .02f, T(V3(0, RH + .2f, 0)), hex(0xe8dcd0), K_CEIL, 2); c.noShadow = true; o.push_back(c); }
  // the crack in her ceiling
  float cg = kf(t, {{0, .22f}, {CEIL + .3f, .24f}, {CEIL + 1.6f, .7f}, {36.4f, 1}});
  for (const Seg& s : CRACK) { float k = clampf((cg * 2.0f - s.s) / .09f); if (k <= 0) continue; V3 a = CC + V3(s.a.x, 0, -s.a.y) * 3.8f, b = CC + V3(s.b.x, 0, -s.b.y) * 3.8f; b = mix3(a, b, k); a.y = b.y = RH - .01f;
    if (std::fabs(a.x) > 7.8f || std::fabs(b.z) > 8.8f || std::fabs(b.x) > 7.8f || std::fabs(a.z) > 8.8f) continue; float w = s.w * (.12f + .1f * cg);
    Part p = P(V3(w, len(b - a) / 2 + w * .5f, .02f), .005f, Xf{{norm(cross(norm(b - a), V3(0, 1, 0))), norm(b - a), V3(0, 1, 0)}, (a + b) * .5f}, hex(0x201010), PLAIN, 1); float gl = sstep(CEIL + .8f, CEIL + 2.2f, t); p.emis = V3(.75f, 1.f, 1.3f) * gl * .9f; p.noShadow = true; o.push_back(p); }
  // back wall: shelves with uncracked globes, a drawing, toy blocks
  for (int r = 0; r < 2; r++) { o.push_back(box(V3(3.4f, 4.6f + r * 2.3f, -8.3f), V3(3.0f, .1f, .7f), hex(0xf6f0e6), WOOD));
    for (int i = 0; i < 3; i++) { V3 c(1.5f + i * 1.9f, 5.55f + r * 2.3f, -8.2f); o.push_back(cyl(c - V3(0, .62f, 0), .55f, .2f, hex(0x6a3a1c), WOOD)); Part g = ball(c, .72f, hex(i % 2 ? 0x2a3a80 : 0x3a2a70), 10); g.spec = 1; g.shin = 70; g.emis = V3(.03f, .04f, .12f); o.push_back(g); } }
  { Part rg = P(V3(3.6f, .05f, 3.0f), .02f, T(V3(0, .05f, 1.4f)), hex(0xd84a78), RUG, 2); rg.col2 = hex(0xffe0a0); o.push_back(rg); }
  const uint32_t bc[] = {0xe02830, 0x3a8ae0, 0xffd030, 0x20a060}; for (int i = 0; i < 6; i++) o.push_back(boxR(V3(-5.5f + i * .8f + .3f * (i % 2), .4f + .78f * (i == 5), 3.8f + .9f * (i % 3) - (i == 5)), V3(.38f, .38f, .38f), i * .8f, hex(bc[i % 4])));
  // armchair + floor lamp
  V3 A = MOMP; float ay = .75f; auto ch = [&](V3 l, V3 h, uint32_t c) { o.push_back(P(h, .15f, TR(A, rotY(ay)) * T(l), hex(c), FABRIC)); };
  ch(V3(0, 1.1f, 0), V3(1.9f, 1.1f, 1.6f), 0x2a5a8a); ch(V3(0, 3.6f, -1.5f), V3(1.9f, 2.6f, .45f), 0x2a5a8a); ch(V3(-2.2f, 1.7f, 0), V3(.4f, 1.7f, 1.6f), 0x224a74); ch(V3(2.2f, 1.7f, 0), V3(.4f, 1.7f, 1.6f), 0x224a74);
  o.push_back(cyl(V3(-6.7f, 3.4f, -5.6f), .1f, 3.4f, hex(0xc8a040), METAL)); { Part l = cyl(V3(-6.7f, 7.3f, -5.6f), .95f, .7f, hex(0xffd8a0)); l.emis = V3(1.2f, .8f, .42f); l.noShadow = true; o.push_back(l); }
  // the bin
  for (int i = 0; i < 4; i++) { bool x = i < 2; float s = i % 2 ? 1.f : -1.f; o.push_back(box(BIN + (x ? V3(s * 2.7f, 1.5f, 0) : V3(0, 1.5f, s * 2.7f)), x ? V3(.1f, 1.5f, 2.8f) : V3(2.8f, 1.5f, .1f), hex(0x4a5a6a), METAL)); }
  o.push_back(sign(BIN + V3(0, 1.7f, 2.83f), V3(1.7f, .55f, .02f), 0, hex(0x4a5a6a), hex(0xffffff), "CRACKED")); { Part b2 = sign(BIN + V3(-2.83f, 1.7f, 0), V3(1.7f, .55f, .02f), -PI / 2, hex(0x4a5a6a), hex(0xffffff), "CRACKED"); o.push_back(b2); }
  bool nearBin = t > DROP - .1f || (t > PULL && t < 0);
  o.push_back(box(BIN + V3(0, .5f, 0), V3(2.6f, .1f, 2.6f), hex(0x101420)));
  int n = 0; for (int L = 0; L < (nearBin ? 2 : 1); L++) for (int ix = -1; ix <= 1; ix++) for (int iz = -1; iz <= 1; iz++) { n++; if (L == 1 && ix == 0 && iz == 0) continue; if (L == 1 && n == 14) continue;
      V3 c = BIN + V3(ix * 1.74f + .06f * std::sin(n * 3.f), 1.3f + L * 1.35f + .22f * hash1(n), iz * 1.74f + .06f * std::cos(n * 5.f)); if (L == 1) c = c + V3(-ix * .02f, 0, -iz * .02f);
      M3 m = rotY(hash1(n * 3.f) * 1.4f - .7f) * rotX((hash1(n * 5.f) - .35f) * .5f) * rotZ((hash1(n * 9.f) - .5f) * .6f); float s = .82f; m.c0 = m.c0 * s; m.c1 = m.c1 * s; m.c2 = m.c2 * s; binGlobe(o, TR(c, m), n, t); }
  // ---- the globe with Sam's world
  float fall = prog(t, DROP, BINT); V3 lift = V3(.35f, 0, 0) * 0.f; V3 gp = GLOBE; float turn = kf(t, {{29.0f, 0}, {29.7f, 1}});   // she carries it to the bin
  V3 over = BIN + V3(-.8f, 3.75f, -1.9f); gp = mix3(GLOBE, over, smooth(turn)); V3 rest = BIN + V3(0, 2.75f, 0); gp = mix3(gp, rest, fall * fall); (void)lift;
  M3 gr = rotZ(-.5f * fall * fall) * rotX(.35f * fall * fall) * rotY(2.45f);   // she has turned it: the deck faces us
  size_t i0 = o.size(); std::vector<Part> w; Scene W; yard(w, t, true); W.parts = std::move(w); family(W, t); 
  { Built b = BUILT["boy"]; (void)b; }
  // base of the globe
  W.parts.push_back(cyl(V3(0, -2.2f, 0), 33.4f, 2.0f, hex(0xe0b040), METAL, 1.0f)); W.parts.push_back(cyl(V3(0, -13.5f, 0), 30.f, 10.f, hex(0x7a3a1c), PLAIN, 2.f));
  Part gl = P(V3(DR + .4f, DR + .4f, DR + .4f), DR + .4f, T(DC), hex(0xcfe8ff), PLAIN, 24); gl.alpha = .13f; gl.spec = 1.3f; gl.shin = 90; gl.noShadow = true; W.parts.push_back(gl);
  M3 m = gr; m.c0 = m.c0 * K; m.c1 = m.c1 * K; m.c2 = m.c2 * K; Xf G = TR(gp, m);
  for (auto& p : W.parts) { p.xf = G * p.xf; if (p.kind != K_SKY && p.kind != HEAD) p.emis += p.col * .10f; o.push_back(p); } (void)i0;
  BUILT["globe"].headPos = gp + gr * (DC * K);
  { Xf bx = G; BUILT["mboy"].headPos = bx * V3(-1.5f, 3.4f, 1.6f); }
  // ---- the giant girl
  { Look C = girlL; Pose p; p.pos = mix3(GIRL, BIN + V3(-1.2f, 0, -4.0f) , smooth(turn)); p.yaw = mixf(0, .2f, smooth(turn));
    float let = kf(t, {{DROP - .05f, 0}, {DROP + .2f, 1}, {DROP + .9f, 1}, {DROP + 1.6f, 2}}); float o1 = std::min(let, 1.f), o2 = std::max(0.f, let - 1);
    float up = smooth(turn); p.armLp = p.armRp = mixf(mixf(-1.22f, -1.5f, up), -.15f, o2) + .02f * std::sin(t * 1.7f); p.armLr = p.armRr = .03f + .3f * o1 * (1 - o2);
    float toMom = kf(t, {{23.0f, 0}, {23.4f, 0}, {25.0f, 0}, {25.5f, 1}, {28.0f, 1}, {28.5f, 0}}); p.headYaw = -1.05f * toMom;
    p.headPitch = kf(t, {{0, .5f}, {21.8f, .42f}, {22.4f, .12f}, {24.2f, .12f}, {24.7f, .3f}, {25.4f, 0}, {28.0f, 0}, {28.5f, .45f}, {DROP, .5f}, {CEIL + .6f, .55f}, {CEIL + 1.2f, -.75f}});
    C.face.mouthOpen = talk("L3", t); C.face.mouthCurve = -.2f; C.face.browRaise = .5f + .3f * toMom; C.face.eyeScale = kf(t, {{0, 1.05f}, {CEIL + .8f, 1.05f}, {CEIL + 1.2f, 1.24f}}); C.face.gazeY = kf(t, {{21.8f, -.8f}, {22.4f, 0}, {28.2f, 0}, {28.6f, -.7f}, {CEIL + .6f, -.7f}, {CEIL + 1.2f, .6f}}); if (t < CEIL + .7f) blinkFace(C.face, t, 9);
    if (t > CEIL + 1) { C.face.browAngle = .7f; C.face.mouthOpen = .3f; }
    put(S, "girl", C, p); }
  // ---- her mother, knitting, does not look up
  { Look M = momL; Pose p; p.scale = 1.12f; p.pos = A + rotY(ay) * V3(0, -.0f, .1f); p.pos.y = -.05f; p.yaw = ay; p.sit = 1; float kn = std::sin(t * 6.5f); p.armLp = -.85f + .09f * kn; p.armRp = -.85f - .09f * kn; p.armLr = p.armRr = -.3f;
    p.headPitch = kf(t, {{25.5f, .35f}, {25.9f, .08f}, {27.0f, .08f}, {27.5f, .35f}}); p.headYaw = kf(t, {{25.5f, 0}, {25.9f, .3f}, {27.0f, .3f}, {27.5f, 0}});
    M.face.lidTop = .42f; M.face.mouthCurve = -.35f; M.face.browAngle = -.25f; M.face.mouthOpen = talk("L4", t) * .8f; blinkFace(M.face, t, 4); Built b = put(S, "gmom", M, p);
    V3 h = (b.handL * V3() + b.handR * V3()) * .5f + V3(0, .1f, 0); o.push_back(P(V3(.75f, .55f, .1f), .08f, TR(h + V3(.1f, -.5f, .1f), rotY(ay)), hex(0xffd030), FABRIC)); o.push_back(rod(b.handL * V3(), b.handR * V3(-.2f, 0, .9f), .04f, hex(0xe0e0e8), METAL)); o.push_back(rod(b.handR * V3(), b.handL * V3(.2f, 0, .9f), .04f, hex(0xe0e0e8), METAL)); }
  // light
  S.hasSpot = true; S.spot.pos = V3(2.0f, 10.2f, 7.5f); S.spot.dir = norm(V3(.4f, 2.0f, .4f) - S.spot.pos); S.spot.col = V3(1.5f, 1.2f, .92f) * 1.15f; S.spot.cosIn = std::cos(.55f); S.spot.cosOut = std::cos(.9f);
  S.points.push_back({V3(-5.6f, 7.2f, -4.4f), V3(1.7f, 1.0f, .5f) * .9f, .05f}); S.points.push_back({V3(5, 8, 2), V3(.7f, .6f, .9f) * .55f, .03f}); S.points.push_back({gp + V3(0, 1.4f, .5f), V3(.4f, .55f, 1.1f) * .5f, .5f});
  if (t > CEIL) S.points.push_back({CC - V3(0, 1.5f, 0), V3(.6f, .9f, 1.3f) * .8f * sstep(CEIL + .8f, CEIL + 2.4f, t), .06f}); if (t > DROP) S.points.push_back({BIN + V3(0, 5.5f, 1.5f), V3(.8f, .85f, 1.1f) * .16f, .06f});
  S.hemiSky = V3(.12f, .1f, .12f); S.hemiGround = V3(.06f, .04f, .04f); S.fogDen = .001f; S.beamDen = 0; S.exposure = .8f;
}

// ---------------------------------------------------------------- telescope view: a black ring in front of the camera
bool scopeT(float t) { return t < 1.5f || (t >= 7.7f && t < 9.2f); }
Cam scopeCam(float t) {
  bool a = t < 1.5f; float p = a ? prog(t, 0, 1.5f) : prog(t, 7.7f, 9.2f); V3 pos = EYEP + AIM * 5.f; V3 j(0.004f * std::sin(t * 5), .004f * std::cos(t * 4.1f), 0);
  float f = a ? mixf(66, 52, smooth(p)) : mixf(50, 38, smooth(p)); return lookCam(pos, pos + norm(CP - pos) + j, f, a ? .05f * p : -.04f * p);
}
void scopeRing(Scene& S, float t) {
  Cam c = scopeCam(t); V3 fw = norm(c.tgt - c.pos), rt = norm(cross(fw, V3(0, 1, 0))), up = cross(rt, fw); float hw = std::tan(c.fov * PI / 360) * .5625f; float R = hw * .94f; const int N = 60;
  for (int i = 0; i < N; i++) { float a = 2 * PI * i / N; V3 d = rt * std::cos(a) + up * std::sin(a), s = cross(d, fw); float L = hw * 1.6f; Part p = P(V3(hw * .26f, L, .01f), .002f, Xf{{s, d, fw}, c.pos + fw + d * (R + L)}, hex(0x020204), PLAIN, 1); p.spec = 0; p.noShadow = true; S.parts.push_back(p);
    Part q = P(V3(R * .06f, R * .014f, .01f), .001f, Xf{{s, d, fw}, c.pos + fw * .98f + d * (R * .985f)}, hex(0xe0b040), PLAIN, 1); q.emis = V3(.35f, .24f, .08f) * (.4f + .6f * std::fabs(std::sin(a * 1.5f + .6f))); q.noShadow = true; S.parts.push_back(q); }
}

Scene build(float t) {
  Scene S; g_time = t; S.hemiSky = V3(.1f, .13f, .24f);
  if (SHOTS.empty()) return S;
  gGrow = kf(t, {{0, .10f}, {1.4f, .34f}, {7.7f, .36f}, {9.2f, .55f}, {SPLIT, .5f}, {12.8f, 1.f}}); gOpen = kf(t, {{12.4f, 0}, {EYE + .5f, 1}}); gLid = kf(t, {{12.4f, .95f}, {EYE + .3f, .95f}, {EYE + .9f, .1f}, {14.55f, .1f}, {14.7f, 1}, {14.9f, .06f}});
  gLookX = kf(t, {{14.0f, -.1f}, {14.3f, .12f}, {14.9f, .05f}}); gLookY = kf(t, {{14.0f, .02f}, {14.4f, -.12f}}); gCeilOpen = 0;
  if (t > CEIL) { gCeilOpen = kf(t, {{34.6f, 0}, {35.4f, 1}}); gLid = kf(t, {{35.0f, .95f}, {35.6f, .12f}}); }
  if (t > PULL + .4f) { gOpen = kf(t, {{PULL + .4f, 1}, {PULL + 1.0f, 0}}); }
  if (t >= PULL) { giantRoom(S, t); return S; }
  yard(S.parts, t, false); family(S, t);
  // falling pieces of sky
  if (t > SPLIT) for (int i = 0; i < 46; i++) { float t0 = SPLIT + .1f + 4.6f * hash1(i * 3.7f), a = t - t0; if (a < 0) continue; V3 d = domeDir((hash1(i * 5.f) - .5f) * 1.3f, (hash1(i * 7.f) - .3f) * .9f); V3 p = DC + d * (DR - 2.f) + V3(0, -4.5f * a * a, a * (2 + 3 * hash1(i))); if (p.y < 0) continue; float s = .25f + .55f * hash1(i * 9.f);
      Part q = P(V3(s, s * .7f, .05f), .01f, TR(p, rotY(a * 3 + i) * rotX(a * 4 + i * 2.f)), hex(0xaad4ff), PLAIN, 1); q.emis = V3(.25f, .4f, .75f) * (.5f + hash1(i * 2.f)); q.spec = 1; q.noShadow = true; S.parts.push_back(q); }
  if (scopeT(t)) scopeRing(S, t);
  // night light: a blue moon with shadows, the warm house, two lanterns, the crack's cold glow
  S.hasSpot = true; S.spot.pos = V3(12, 22, -10); S.spot.dir = norm(V3(0, 1, 2) - S.spot.pos); S.spot.col = V3(.62f, .78f, 1.25f) * 1.0f; S.spot.cosIn = std::cos(.5f); S.spot.cosOut = std::cos(.75f);
  S.points.push_back({V3(-3.4f, 5.0f, 8.6f), V3(1.8f, 1.0f, .42f) * 1.1f, .03f}); S.points.push_back({V3(3.4f, 5.2f, 8.6f), V3(1.7f, .95f, .4f) * .8f, .04f});
  S.points.push_back({V3(-4.4f, 3.6f, -3.0f), V3(1.7f, .9f, .4f) * .85f, .09f}); S.points.push_back({V3(4.4f, 3.6f, -3.0f), V3(1.7f, .9f, .4f) * .85f, .09f});
  float cg = t < SPLIT ? .15f : kf(t, {{SPLIT, .3f}, {EYE, 1.f}}); S.points.push_back({V3(-2, 13, -11), V3(.5f, .85f, 1.4f) * 2.0f * cg, .012f});
  S.hemiSky = V3(.085f, .11f, .2f); S.hemiGround = V3(.05f, .055f, .08f); S.fogCol = V3(.03f, .035f, .08f); S.fogDen = .0012f; S.beamDen = 0; S.exposure = .95f; S.vignette = .5f;
  return S;
}

// ---------------------------------------------------------------- shots
struct Shots { Shots() {
  auto B = [](const char* n) { return BUILT[n]; };
  shot(0, 1.5f, scopeCam);                                                                                       // HOOK through the telescope
  shot(1.5f, 3.0f, [=](float t) { float p = prog(t, 1.5f, 3.0f); Built b = B("boy"); return lookCam(b.headPos + lerpV(V3(-3.4f, .1f, -2.5f), V3(-2.9f, .1f, -2.0f), p), b.headPos + V3(.1f, -.45f, 0), 54); });   // "Dad!"
  shot(3.0f, 5.1f, [=](float t) { float p = prog(t, 3.0f, 5.1f); return lookCam(lerpV(V3(6.6f, 4.8f, -5.0f), V3(5.6f, 4.6f, -4.6f), p), V3(0, 3.0f, 2.4f), 58); });             // the yard: boy points up, dad comes out, the table
  shot(5.1f, 6.7f, [=](float t) { float p = prog(t, 5.1f, 6.7f); Built d = B("dad"); return lookCam(d.headPos + lerpV(V3(-1.0f, -.2f, -4.6f), V3(-.8f, -.1f, -3.9f), p), d.headPos - V3(0, .7f, 0), 50); });   // L2
  shot(6.7f, 7.7f, [=](float t) { float p = prog(t, 6.7f, 7.7f); return lookCam(lerpV(V3(4.4f, 4.6f, -6.4f), V3(4.1f, 4.5f, -5.6f), p), V3(-.2f, 3.5f, 1.0f), 54); });          // he bends to look
  shot(7.7f, 9.2f, scopeCam);
  shot(9.2f, 10.5f, [=](float t) { float p = prog(t, 9.2f, 10.5f); Built d = B("dad"); return lookCam(d.headPos + lerpV(V3(1.8f, .0f, -4.2f), V3(1.3f, .0f, -3.7f), p), d.headPos - V3(0, .35f, 0), 48); });   // his face
  shot(10.5f, 13.0f, [=](float t) { float p = prog(t, 10.5f, 13.0f); return lookCam(lerpV(V3(-.9f, 1.7f, 9.5f), V3(-.6f, 1.5f, 9.0f), p), lerpV(V3(-1.0f, 9.4f, -10), V3(-1.2f, 11.0f, -10), p), 76); });        // the sky splits
  shot(13.0f, 15.4f, [=](float t) { float p = prog(t, 13.0f, 15.4f); return lookCam(lerpV(V3(-.7f, 2.2f, 9.2f), V3(-.9f, 2.2f, 8.9f), p), lerpV(V3(-1.2f, 10.5f, -10), V3(-1.6f, 11.8f, -10), p), mixf(72, 62, p)); });   // the eye
  shot(15.4f, 16.6f, [=](float t) { float p = prog(t, 15.4f, 16.6f); return lookCam(lerpV(V3(-3.3f, 2.9f, -3.9f), V3(-3.0f, 3.0f, -3.2f), p), V3(-.3f, 3.9f, 2.4f), 56); });       // father and son look up
  shot(16.6f, PULL, [=](float t) { float p = prog(t, 16.6f, PULL); return lookCam(lerpV(V3(-4.4f, 11.5f, -8.0f), V3(-3.6f, 9.4f, -5.8f), p), V3(-1.1f, 2.6f, 2.0f), 48); });         // seen from the eye: he waves
  shot(PULL, 22.0f, [=](float t) { float p = prog(t, PULL, 21.4f); p = p * p * (3 - 2 * p); float d = 11.f * K * std::pow(7.2f / (11.f * K), p); float el = mixf(.42f, .20f, smooth(p)), az = mixf(-.22f, .10f, p);
    V3 mb = GLOBE + rotY(2.45f) * V3(-.6f, 3.4f, 1.8f) * K; V3 tg = mix3(mb, V3(0, 3.5f, .8f), sstep(.45f, 1, p)); return lookCam(tg + V3(std::sin(az) * std::cos(el), std::sin(el), std::cos(az) * std::cos(el)) * d, tg, 58); });   // the pull back
  shot(22.0f, 25.4f, [=](float t) { float p = prog(t, 22.0f, 25.4f); return lookCam(lerpV(V3(1.6f, 5.0f, 7.4f), V3(1.2f, 4.9f, 6.4f), p), V3(0, 3.7f, .8f), 46); });                 // L3
  shot(25.4f, 27.4f, [=](float t) { float p = prog(t, 25.4f, 27.4f); return lookCam(lerpV(V3(-2.1f, 5.3f, 5.6f), V3(-2.2f, 5.0f, 4.6f), p), V3(-2.7f, 3.6f, -3.6f), 50); });              // L4 the mother
  shot(27.4f, 29.1f, [=](float t) { float p = prog(t, 27.4f, 29.1f); V3 g = B("globe").headPos, m = B("mboy").headPos; return lookCam(lerpV(g + V3(.9f, 1.3f, 3.6f), m + V3(-.15f, .42f, 1.25f), p), lerpV(g + V3(0, .1f, 0), m, p), 46); });   // "the cracked one": Sam still waves inside
  shot(29.1f, BINT + .15f, [=](float t) { float p = prog(t, 29.1f, BINT); return lookCam(lerpV(V3(7.2f, 6.6f, 8.6f), V3(7.0f, 6.2f, 8.5f), p), V3(4.2f, 3.5f, .8f), 60); });         // over the bin; it falls
  shot(BINT + .15f, CEIL, [=](float t) { float p = prog(t, BINT + .15f, CEIL); return lookCam(BIN + lerpV(V3(.4f, 8.0f, 5.9f), V3(.1f, 6.6f, 4.6f), p), BIN + V3(0, 1.6f, .1f), mixf(56, 52, p)); });   // the bin full of worlds
  shot(CEIL, END, [=](float t) { float p = smooth(prog(t, CEIL + .9f, 34.9f)), q = prog(t, 34.9f, 36.7f); return lookCam(mix3(V3(4.3f, 5.0f, 5.4f), V3(4.0f, 4.6f, 6.4f), p), mix3(V3(3.8f, 4.9f, -1.8f), CC, p), mixf(50, mixf(56, 46, q), p)); });   // she looks up: the ceiling
} };
static Shots shots_;
