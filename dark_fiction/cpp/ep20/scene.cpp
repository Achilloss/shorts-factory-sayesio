// EP 20 — SEEN THIS BEFORE. Jade opens a video of herself warning her. Every warning comes true. Then the video turns to whoever is
// watching: the screen reflects another room, and something stands behind the viewer. The last frame is the first frame (no end card).
#include "meta.hpp"
#include "lines.hpp"
#include "../episode.hpp"
inline Built putB(Scene& S, const char* n, Look L, const Pose& p) { L.face.eyeScale = std::min(L.face.eyeScale, 1.192f); return put(S, n, L, p); }   // above 1.2 the engine drops the brows
#define put putB

enum { K_SCREEN = 100, K_TALLY };
const float LOOKB = 3.75f, KNOCK = 8.95f, CALL = 15.4f, DROPT = 17.05f, FLOORT = 17.5f, DOORT = 18.3f, REACH = 20.0f, GRAB = 20.65f, SLAM = 21.95f, HEADUP = 25.2f;
const V3 JADE0(-.2f, 0, .4f), DOORC(1.9f, 0, -7), FPH(1.1f, .07f, 2.7f); const float DW = 1.55f, DH = 7.0f;
const V3 VIEW(0, 0, 0);
Look jadeL, vidL, momL, viewL;
const V3 PALE = hex(0xb4bcc0);

// ---------------------------------------------------------------- the picture on the phone: rendered live by this same engine
struct Tex { int w = 0, h = 0; std::vector<V3> c; V3 at(float u, float v) const { if (!w) return V3(); float x = clampf(u) * (w - 1), y = (1 - clampf(v)) * (h - 1); int i = std::min((int)x, w - 2), j = std::min((int)y, h - 2); float a = x - i, b = y - j;
  return mix3(mix3(c[j * w + i], c[j * w + i + 1], a), mix3(c[(j + 1) * w + i], c[(j + 1) * w + i + 1], a), b); } };
Tex VID, MOMT, REF0, REF1; float gRef = 0, gRefFig = 0, gDim = 1;
int gMode = 0; float gUi = 1; int gTry = 213; float gGlitch = 0;
void grab(Scene& S, const Cam& c, int w, int h, int ss, Tex& T_) { static Renderer R; static std::vector<uint8_t> rgb; R.W = w; R.H = h; R.SS = ss; S.t = g_time; R.render(S, c, rgb); T_.w = w; T_.h = h; T_.c.resize((size_t)w * h);
  static float lut[256]; if (lut[255] == 0) for (int i = 0; i < 256; i++) lut[i] = std::pow(i / 255.f, 2.2f); for (size_t k = 0; k < T_.c.size(); k++) T_.c[k] = V3(lut[rgb[k * 3]], lut[rgb[k * 3 + 1]], lut[rgb[k * 3 + 2]]); }

float rr(float x, float y, float hx, float hy, float r) { float a = std::max(std::fabs(x) - hx + r, 0.f), b = std::max(std::fabs(y) - hy + r, 0.f); return std::sqrt(a * a + b * b) - r; }
bool epMat(const Scene& S, const Part& pt, const GB& g, V3& out, V3& emis, float& spec, float& shin, V3& n) {
  if (pt.kind == K_TALLY) {   // scratches: one for every girl who looked
    out = pt.col * (.86f + .14f * vnoise(g.p.x * 3, g.p.y * 3)); float x = g.p.x * 1.5f, y = g.p.y * 1.15f; int row = (int)std::floor(y); float fy = y - row; float cx = std::floor(x / 1.5f); float fx = (x / 1.5f - cx) * 1.5f; int num = (int)((8 - row) * 9 + cx + 5);
    if (row >= 2 && row <= 9 && g.l.z > .5f) { float d = 9; float j = hash2(cx, row); int nl = row == 4 && cx > 0 ? 0 : 5; for (int k = 0; k < std::min(nl, 4); k++) d = std::min(d, sdSeg(fx, fy, .22f + k * .22f + .05f * (hash1(num * 3 + k) - .5f), .2f + .06f * hash1(k + j), .24f + k * .22f, .82f - .06f * hash1(k * 3 + j))); if (nl == 5) d = std::min(d, sdSeg(fx, fy, .1f, .3f + .1f * j, 1.02f, .72f)); out = mix3(out, hex(0x9a94a0), .8f * (1 - sstep(.018f, .035f, d))); }
    return true;
  }
  if (pt.kind != K_SCREEN) return false;
  out = V3(.004f, .004f, .006f); spec = .35f; shin = 90; emis = V3(); if (g.l.z < .5f) { out = hex(0x141418); return true; }
  float u = (g.l.x + 1) / 2, v = (g.l.y + 1) / 2, asp = .5f; if (rr(u - .5f, (v - .5f) / asp, .5f, 1.f, .07f) > 0) return true; V3 c;
  auto txt = [&](const std::string& s, float cx, float cy, float hw, float hh, V3 col) { float a = (u - cx) / hw * .5f + .5f, b = (v - cy) / hh * .5f + .5f; if (a > 0 && a < 1 && b > 0 && b < 1) c = mix3(c, col, textMask(s, a, b, hw * asp / hh, .0f)); };
  if (gMode == 0) {
    float sh = gGlitch * (hash2(std::floor(v * 40), std::floor(S.t * 20)) - .5f) * .25f; c = VID.at(u + sh, v); if (gGlitch > .02f) { c.x = VID.at(u + sh + .02f * gGlitch, v).x; c.z = VID.at(u + sh - .02f * gGlitch, v).z; }
    c = c * 1.15f * (.94f + .06f * std::sin(v * 700)) * gDim;
    float bar = rr(u - .5f, (v - .055f) / asp, .42f, .008f, .008f); c = mix3(c, V3(.5f, .5f, .5f), .6f * gUi * fill(bar, .003f)); if (u < .08f + .84f * clampf(S.t / END)) c = mix3(c, V3(.9f, .03f, .06f), gUi * fill(bar, .003f));
    if (gUi > .02f) { float pill = rr(u - .24f, (v - .93f) / asp, .19f, .05f, .05f); c = mix3(c, V3(.75f, .02f, .05f), .92f * gUi * fill(pill, .004f)); V3 keep = c; txt("REPLAY " + std::to_string(gTry), .24f, .93f, .165f, .014f, V3(1, 1, 1)); c = mix3(keep, c, gUi); }
  } else {   // an incoming call
    c = mix3(V3(.01f, .02f, .05f), V3(.03f, .10f, .13f), v); float x = u - .5f, y = (v - .60f) / asp; float d = std::sqrt(x * x + y * y); float pul = .5f + .5f * std::sin(S.t * 9);
    c = mix3(c, V3(.1f, .5f, .45f), .5f * (1 - sstep(.0f, .03f, std::fabs(d - .33f - .05f * pul)))); if (d < .30f) c = MOMT.at(.5f + x / .62f, .5f + y / .62f) * 1.1f;
    txt("MOM", .5f, .86f, .30f, .055f, V3(1, 1, 1)); txt("INCOMING CALL", .5f, .775f, .30f, .012f, V3(.55f, .8f, .8f));
    float d1 = std::hypot(u - .26f, (v - .17f) / asp), d2 = std::hypot(u - .74f, (v - .17f) / asp - .02f * pul); c = mix3(c, V3(.85f, .03f, .04f), fill(d1 - .1f, .004f)); c = mix3(c, V3(.03f, .65f, .12f), fill(d2 - .1f, .004f));
    float a = std::fabs(rr((u - .26f + v / asp - .34f) * .7071f, ((v - .17f) / asp - u + .26f) * .7071f, .045f, .01f, .005f)); (void)a; c = mix3(c, V3(1, 1, 1), fill(std::min(rr(u - .26f, (v - .17f) / asp, .05f, .014f, .01f), 9.f), .004f)); c = mix3(c, V3(1, 1, 1), fill(std::min(rr(u - .74f, (v - .17f) / asp - .02f * pul, .05f, .014f, .01f), rr(u - .74f, (v - .17f) / asp - .02f * pul, .014f, .05f, .01f)), .004f));
  }
  if (gRef > .01f) { V3 r = mix3(REF0.at(1 - u, v), REF1.at(1 - u, v), gRefFig); c = c + r * gRef; }
  emis = c * .95f; return true;
}

// ---------------------------------------------------------------- pieces
Part rod(V3 a, V3 b, float r, V3 col, int kind = PLAIN) { V3 y = norm(b - a), x = norm(cross(y, std::fabs(y.z) < .9f ? V3(0, 0, 1) : V3(1, 0, 0))); Part p = P(V3(r, len(b - a) / 2 + r * .6f, r), r * .7f, Xf{{x, y, cross(x, y)}, (a + b) * .5f}, col, kind, 4); return p; }
Part cylP(V3 c, float r, float hh, V3 col, int kind = PLAIN, float e = .04f) { Part p = P(V3(r, hh, r), e, T(c), col, kind); p.shape = 1; return p; }
void phones(std::vector<Part>& o, const Built& b, V3 pad) {   // headphones
  auto add = [&](Part p) { p.xf = b.head * p.xf; o.push_back(p); };
  for (int s = -1; s <= 1; s += 2) { Part c = P(V3(.3f, .14f, .3f), .08f, TR(V3(s * .86f, .06f, .0f), rotZ(PI / 2)), pad); c.shape = 1; add(c); Part d = P(V3(.2f, .17f, .2f), .05f, TR(V3(s * .92f, .06f, .0f), rotZ(PI / 2)), hex(0x1a1a20)); d.shape = 1; add(d); add(box(V3(s * .82f, .42f, 0), V3(.06f, .36f, .1f), hex(0x1a1a20))); }
  add(box(V3(0, .79f, 0), V3(.87f, .06f, .1f), hex(0x1a1a20)));
}
void phoneBody(std::vector<Part>& o, Xf X, float s) {   // half size (.5, 1) * s
  o.push_back(P(V3(.54f * s, 1.04f * s, .07f * s), .05f * s, X * T(V3(0, 0, -.03f * s)), hex(0x1c1c22), METAL)); Part f = P(V3(.5f * s, 1.f * s, .012f * s), .004f * s, X * T(V3(0, 0, .036f * s)), hex(0x0a0a0a), K_SCREEN, 2); f.noShadow = true; o.push_back(f); }
void longHand(std::vector<Part>& o, V3 from, V3 to, float curl, float k = 1, float alpha = 1) {   // the thing's arm: too long, too many joints
  size_t i0 = o.size(); V3 d = norm(to - from), sd = norm(cross(d, V3(0, 1, 0))), up = cross(sd, d); V3 el = mix3(from, to, .55f) + V3(0, .55f, 0) * k; o.push_back(rod(from, el, .2f * k, PALE)); o.push_back(rod(el, to, .16f * k, PALE)); d = norm(to - el); up = cross(sd, d);
  o.push_back(P(V3(.42f, .15f, .42f) * k, .1f * k, Xf{{sd, up, -d}, to + d * (.25f * k)}, PALE)); for (int f = 0; f < 5; f++) { float s = (f - 2) * .2f; V3 a = to + d * (.55f * k) + sd * (s * k), b = a + (d * std::cos(curl * .5f) - up * std::sin(curl * .5f) + sd * (s * .5f)) * (.62f * k), c = b + (d * std::cos(curl * 1.5f) - up * std::sin(curl * 1.5f)) * (.62f * k); o.push_back(rod(a, b, .075f * k, PALE)); o.push_back(rod(b, c, .06f * k, PALE)); o.push_back(rod(c, c + norm(c - b) * (.16f * k), .035f * k, hex(0x2a2c30))); }
  for (size_t i = i0; i < o.size(); i++) o[i].alpha = alpha; }
void figure(std::vector<Part>& o, V3 p, float yaw, float hgt) {   // tall, thin, no face
  Xf X = TR(p, rotY(yaw)); auto add = [&](Part q) { q.xf = X * q.xf; o.push_back(q); }; add(box(V3(0, hgt * .33f, 0), V3(.55f, hgt * .33f, .32f), hex(0x101216))); add(box(V3(0, hgt * .74f, 0), V3(.75f, hgt * .1f, .35f), hex(0x101216)));
  Part h = cylP(V3(0, hgt * .93f, .1f), .5f, .68f, PALE, PLAIN, .3f); h.emis = PALE * .12f; add(h); for (int s = -1; s <= 1; s += 2) { Part e = cylP(V3(s * .2f, hgt * .94f, .55f), .12f, .17f, hex(0x040404)); add(e); add(rod(V3(s * .85f, hgt * .8f, 0), V3(s * 1.0f, hgt * .42f, .25f), .13f, PALE)); add(rod(V3(s * 1.0f, hgt * .42f, .25f), V3(s * .9f, hgt * .2f, .4f), .1f, PALE)); } }

// ---- the girl in the video, in front of a scratched wall
void videoFrame(float t, int w, int h, int ss) {
  Scene S; auto& o = S.parts; Part wall = box(V3(0, 5, -2.6f), V3(8, 6, .1f), hex(0x222a3a), K_TALLY); o.push_back(wall);
  if (t > 24.55f) { float k = prog(t, 24.55f, 24.75f); Part m = box(V3(.95f, 4.75f - .3f * (1 - k), -2.48f), V3(.03f, .3f * k + .01f, .02f), hex(0xffffff)); m.emis = V3(.5f, .45f, .4f); o.push_back(m); }
  Look C = vidL; Pose p; p.pos = V3(0, 0, 0); float sw = std::sin(PI * t / END); sw = sw * sw;   // all idle motion vanishes at both ends, so the last frame is the first
  p.lean = .06f + .012f * std::sin(t * 2.1f) * sw; p.headYaw = .05f * std::sin(t * 1.3f) * sw;
  C.face.eyeScale = kf(t, {{0, 1.24f}, {2.2f, 1.24f}, {5.4f, 1.06f}, {8.8f, 1.06f}, {10.4f, 1.22f}, {15, 1.22f}, {22.4f, 1.04f}, {29.2f, 1.04f}, {29.5f, 1.24f}, {END, 1.24f}});
  C.face.browAngle = kf(t, {{0, .7f}, {5.4f, .7f}, {5.5f, -.7f}, {7.2f, -.5f}, {8, .5f}, {15, .8f}, {22.4f, .5f}, {26, .05f}, {29.1f, .05f}, {29.5f, .7f}, {END, .7f}}); C.face.browRaise = -.3f; C.face.mouthCurve = -.4f;
  p.armRp = -1.5f; p.armRr = .25f; p.armLp = kf(t, {{0, -.2f}, {5.5f, -.2f}, {5.8f, -1.3f}, {7.0f, -1.1f}, {7.5f, -.3f}, {12.3f, -.3f}, {12.6f, -1.5f}, {15, -1.2f}, {22, -.2f}}); p.armLr = p.armLp < -.8f ? .1f : 0;
  if (t > 5.4f && t < 9) p.headYaw += .22f * std::sin((t - 5.5f) * 7) * std::exp(-(t - 5.5f) * 1.4f); if (t > 7.2f && t < 15) p.headYaw += .25f * std::exp(-std::pow((t - 8.0f) * 1.8f, 2.f)); if (t > 12.3f && t < 13.6f) p.headYaw += .14f * std::sin((t - 12.3f) * 9);
  float down = kf(t, {{22.3f, 0}, {23.0f, 1}, {HEADUP, 1}, {HEADUP + .7f, 0}}); p.headPitch = .62f * down; p.lean += .08f * down; C.face.lidTop = std::max(.05f, .5f * down); C.face.gazeY = -.6f * down; if (t > 23.2f && t < 24.6f) p.headYaw += .13f * std::sin((t - 23.2f) * 6.5f);
  if (t > HEADUP + .5f && t < 29.3f) C.face.lidTop = .22f;
  C.face.mouthOpen = talk("L1 L2 L3 L4 L5", t); if (t > 2.3f && t < 28.8f) blinkFace(C.face, t, 9);
  Built b = put(S, "vjade", C, p); phones(o, b, hex(0xff3aa0));
  S.hasSpot = true; S.spot.pos = V3(1.6f, 6.6f, 5.5f); S.spot.dir = norm(V3(0, 4.0f, 0) - S.spot.pos); S.spot.col = V3(1.05f, 1.1f, 1.25f) * .62f; S.spot.cosIn = std::cos(.35f); S.spot.cosOut = std::cos(.75f); S.points.push_back({V3(-3.5f, 5, 1.5f), V3(1.4f, .25f, .8f) * .55f, .06f});
  S.hemiSky = V3(.06f, .07f, .09f); S.hemiGround = V3(.03f, .03f, .04f); S.fogDen = 0; S.beamDen = 0; S.vignette = .95f; S.exposure = .9f; S.fade = .9999f; float z = 5.6f - kf(t, {{0, 0}, {26, 0}, {29, .7f}, {END, 0}});
  grab(S, lookCam(V3(.12f + .03f * std::sin(t * 1.9f) * sw, 5.2f + .03f * std::sin(t * 2.3f) * sw, z), V3(0, 4.35f, 0), 52, .02f * std::sin(t * 1.1f) * sw), w, h, ss, VID);
}
// ---- the room the screen reflects: not Jade's
void viewerRoom(Scene& S, float fig, float t, bool person) {
  auto& o = S.parts; RoomOpt R; R.floorKind = CARPET; R.floor = hex(0x6a5a4a); R.wallKind = PLASTER; R.wallA = hex(0x8a7a62); R.ceil = hex(0x5a5040); R.window = 1; R.winOff = -1.5f; R.winW = 4.5f; R.winY0 = 3; R.winY1 = 7.5f; R.sky0 = hex(0x2a4a80); R.sky1 = hex(0x7aa0d0); R.door = 0; R.doorOff = 1.7f; addRoom(o, V3(0, 0, -2), 6, 8, 9, R);
  o.push_back(box(V3(1.7f, 3.5f, -13.5f), V3(3, 5, .1f), hex(0x020203)));
  o.push_back(box(V3(-.2f, 1.0f, -.2f), V3(2.7f, .9f, 1.3f), hex(0x5a6a3a), FABRIC, .2f)); o.push_back(box(V3(-.2f, 2.3f, -1.5f), V3(2.7f, 1.35f, .35f), hex(0x5a6a3a), FABRIC, .2f)); for (int s = -1; s <= 1; s += 2) o.push_back(box(V3(-.2f + s * 2.8f, 1.6f, -.2f), V3(.35f, 1.4f, 1.5f), hex(0x4e5c32), FABRIC, .2f));
  o.push_back(cylP(V3(-4.6f, 3.0f, -5.0f), .08f, 3.0f, hex(0x2a2a2a))); { Part l = cylP(V3(-4.6f, 6.3f, -5.0f), .8f, .6f, hex(0xffd8a0), PLAIN, .2f); l.emis = V3(1.6f, 1.1f, .55f); l.noShadow = true; o.push_back(l); } { Part bk = box(V3(-3.4f, 3.2f, -9.7f), V3(1.6f, 3.0f, .25f), hex(0x4a3420), BOOKS); o.push_back(bk); }
  if (person) { Look vw = viewL; if (t <= 0) vw.face.skin = hex(0x0c0c10); Pose p; p.pos = V3(-.2f, -.05f, -.1f); p.sit = 1; p.armLp = p.armRp = -1.05f; p.armLr = p.armRr = -.28f; p.headPitch = .22f; p.lean = .05f; Built b = put(S, "viewer", vw, p); if (t > 0) { V3 h = (b.handL * V3() + b.handR * V3()) * .5f; phoneBody(o, TR(h + V3(0, .55f, .1f), rotY(PI) * rotX(-.55f)), .75f); } }
  if (fig > 0) figure(o, V3(-1.5f, 0, -2.3f), .1f, 8.7f);
  S.points.push_back({V3(-4.2f, 6.2f, -4.0f), V3(1.8f, 1.15f, .6f) * .9f, .05f}); S.points.push_back({V3(4.5f, 5.5f, -2.5f), V3(.4f, .6f, 1.1f) * .8f, .05f}); if (person) S.points.push_back({V3(0, 4.4f, 2.4f), V3(.5f, .6f, .9f) * .7f, .25f}); if (fig > 0) S.points.push_back({V3(-1.0f, 7.8f, .6f), V3(1.1f, 1.25f, 1.4f) * 1.3f, .12f});
  S.hemiSky = V3(.05f, .05f, .06f); S.hemiGround = V3(.03f, .025f, .02f); S.fogDen = .004f; S.beamDen = 0; S.exposure = .9f; S.fade = .9999f;
}

void setup() {
  g_epMat = epMat;
  // JADE: warm beige skin, violet bob, lime hoodie, pink headphones
  jadeL.face.skin = hex(0xecb68c); jadeL.face.female = true; jadeL.face.lipCol = hex(0xc83a78); jadeL.face.brow = hex(0x3a1470); jadeL.hairStyle = H_BOBCUT; jadeL.hair = hex(0x7430d8); jadeL.top = hex(0xa2dc1c); jadeL.top2 = hex(0x1a1a20); jadeL.pattern = 2; jadeL.legs = hex(0x2a3a78); jadeL.shoes = hex(0xff3aa0);
  // the same girl in the video: paler, sleepless
  vidL = jadeL; vidL.face.skin = hex(0xd8bcaa); vidL.face.age = .28f; vidL.face.lipCol = hex(0x9a4a6a); vidL.face.brow = hex(0x3a1470);
  // the caller: almost her mother
  momL.face.skin = hex(0xc8b4a8); momL.face.female = true; momL.face.lipCol = hex(0x7a1828); momL.face.age = .4f; momL.hairStyle = H_LONG; momL.hair = hex(0x4a1a78); momL.top = hex(0xd86a30); momL.top2 = hex(0xf0e0c0); momL.pattern = 1; momL.face.mouthCurve = -.6f; momL.face.mouthW = .36f;
  // whoever is watching: a grey hood, no face shown
  viewL.face.skin = hex(0x8a8a90); viewL.hat = HAT_HOOD; viewL.hatCol = hex(0x4a4c54); viewL.top = hex(0x4a4c54); viewL.top2 = hex(0x4a4c54); viewL.pattern = 0; viewL.legs = hex(0x2c2e34); viewL.shoes = hex(0x1a1a1a); viewL.face.lidTop = 1; viewL.stud = false;
  g_time = .5f; { Scene S; S.parts.push_back(box(V3(0, 4, -2), V3(6, 6, .1f), hex(0x24484a))); Pose p; p.headPitch = .06f; Look M = momL; M.face.eyeScale = 1.35f; M.face.browAngle = -.2f; M.face.gazeY = 0; put(S, "callmom", M, p); S.points.push_back({V3(2, 7, 5), V3(1.2f, 1.2f, 1.2f), .02f}); S.points.push_back({V3(-3, 2, 3), V3(.3f, .7f, .7f), .05f}); S.hemiSky = V3(.08f, .1f, .1f); S.fogDen = 0; grab(S, lookCam(V3(0, 4.6f, 3.6f), V3(0, 4.45f, 0), 34), 260, 260, 2, MOMT); }
  for (int k = 0; k < 2; k++) { Scene S; viewerRoom(S, k ? 1.f : 0, 0, true); S.exposure = 1.1f; grab(S, lookCam(V3(0, 3.6f, 5.6f), V3(0, 5.0f, -2), 62), 260, 520, 2, k ? REF1 : REF0); }

  auto B = [](const char* n) { return BUILT[n]; }; const V3 A0(0, .05f, 7.6f), A1(0, .15f, 6.4f);
  shot(0, 2.1f, [=](float t) { return lookCam(lerpV(A0, A1, prog(t, 0, 2.1f)), V3(0, 0, 0), 52); });                                                                                  // HOOK: a phone, a video, her
  shot(2.1f, LOOKB, [=](float t) { float p = prog(t, 2.1f, LOOKB); return lookCam(lerpV(V3(3.0f, 5.6f, 6.6f), V3(2.4f, 5.2f, 5.9f), p), V3(.1f, 3.1f, -.4f), 58); });                  // "That's... me?"
  shot(LOOKB, 5.4f, [=](float t) { float p = prog(t, LOOKB, 5.4f); return lookCam(lerpV(V3(-3.6f, 5.4f, 5.4f), V3(-3.2f, 5.2f, 4.6f), p), V3(.9f, 3.2f, -4.0f), 62); });              // she looks behind: nobody
  shot(5.4f, 7.3f, [=](float t) { float p = prog(t, 5.4f, 7.3f); return lookCam(lerpV(V3(.5f, -.3f, 7.4f), V3(.3f, .1f, 6.2f), p), V3(0, .1f, 0), 52, .03f); });
  shot(7.3f, 8.9f, [=](float t) { float p = prog(t, 7.3f, 8.9f); Built j = B("jade"); return lookCam(j.headPos + lerpV(V3(-1.3f, .4f, 4.4f), V3(-1.0f, .3f, 3.5f), p), j.headPos + V3(.3f, -.55f, 0), 50); });     // "now someone will knock"
  shot(8.9f, 10.3f, [=](float t) { float p = prog(t, 8.9f, 10.3f); return lookCam(lerpV(V3(-3.2f, 5.0f, 4.8f), V3(-2.7f, 4.8f, 3.6f), p) + V3(0, .02f * std::sin(t * 60) * (std::fmod(t - KNOCK + 9, .35f) < .1f && t < 10), 0), V3(1.2f, 3.5f, -7), 50); });   // the knock
  shot(10.3f, 12.2f, [=](float t) { float p = prog(t, 10.3f, 12.2f); return lookCam(lerpV(V3(-.5f, .3f, 7.2f), V3(-.2f, .3f, 6.0f), p), V3(0, .15f, 0), 52, -.03f); });
  shot(12.2f, 13.8f, [=](float t) { float p = prog(t, 12.2f, 13.8f); Built j = B("jade"); return lookCam(j.headPos + lerpV(V3(1.9f, .7f, 4.0f), V3(1.5f, .6f, 3.3f), p), j.headPos + V3(0, -.6f, .2f), 50); });       // "don't answer"
  shot(13.8f, CALL, [=](float t) { float p = prog(t, 13.8f, CALL); return lookCam(lerpV(V3(.2f, .3f, 6.4f), V3(0, .5f, 4.9f), p), lerpV(V3(0, .2f, 0), V3(0, .5f, 0), p), 52); });
  shot(CALL, 16.9f, [=](float t) { float p = prog(t, CALL, 16.9f); return lookCam(lerpV(V3(0, .0f, 7.4f), V3(0, .3f, 5.6f), p), lerpV(V3(0, 0, 0), V3(0, .35f, 0), p), 52, .015f * std::sin(t * 50)); });                                         // MOM
  shot(16.9f, DOORT, [=](float t) { float p = prog(t, 16.9f, DOORT); return lookCam(lerpV(V3(-3.4f, 5.4f, 6.3f), V3(-3.1f, 5.0f, 6.0f), p), V3(.3f, 2.3f, .9f), 62); });                      // she throws it down
  shot(DOORT, REACH, [=](float t) { float p = prog(t, DOORT, REACH); return lookCam(lerpV(V3(-3.4f, 5.0f, 5.4f), V3(-2.7f, 4.7f, 4.0f), p), V3(1.4f, 3.3f, -7), 52); });                  // the door opens
  shot(REACH, 22.4f, [=](float t) { float p = prog(t, REACH, 22.4f); return lookCam(lerpV(V3(-4.6f, 4.6f, 3.4f), V3(-4.0f, 4.4f, 2.6f), p), lerpV(V3(1.0f, 3.4f, -2.8f), V3(1.7f, 3.3f, -6), prog(t, GRAB, SLAM)), 62, t > SLAM ? .02f * std::sin((t - SLAM) * 40) * std::exp(-(t - SLAM) * 8) : 0); });   // the hand
  shot(22.4f, 25.0f, [=](float t) { float p = prog(t, 22.4f, 25.0f); return lookCam(lerpV(FPH + V3(-.5f, 5.6f, 3.2f), FPH + V3(-.05f, 3.2f, 1.1f), p), lerpV(FPH + V3(0, 0, -.6f), FPH, p), 46); });                 // the phone on the floor
  shot(25.0f, 28.35f, [=](float t) { float p = prog(t, 25.0f, 28.35f); return lookCam(lerpV(V3(0, .1f, 7.4f), V3(0, .5f, 5.0f), p), lerpV(V3(0, 0, 0), V3(0, .45f, 0), p), 52); });        // she looks at you
  shot(28.35f, 29.3f, [=](float t) { float p = prog(t, 28.35f, 29.3f); return lookCam(lerpV(V3(3.3f, 7.2f, -3.9f), V3(2.8f, 6.8f, -3.0f), p), V3(.0f, 3.7f, 1.5f), 54, .03f * std::sin(t * 3)); });                  // from behind whoever is watching
  shot(29.3f, END + 1, [=](float t) { return lookCam(lerpV(V3(0, .3f, 5.6f), A0, prog(t, 29.3f, END - .06f)), lerpV(V3(0, .3f, 0), V3(0, 0, 0), prog(t, 29.3f, END - .06f)), 52); });       // back to the first frame
}

// ---------------------------------------------------------------- Jade's bedroom at night
void bedroom(Scene& S, float t) {
  auto& o = S.parts; RoomOpt R; R.floorKind = FLOOR; R.floor = hex(0x4a3a5a); R.wallKind = PLASTER; R.wallA = hex(0x24506e); R.ceil = hex(0x141c2a); R.door = 0; R.doorOff = DOORC.x; R.doorW = DW * 2; R.doorH = DH; R.window = 2; R.winOff = -1.0f; R.winW = 4; R.winY0 = 3.2f; R.winY1 = 7.4f; R.sky0 = hex(0x0a1a40); R.sky1 = hex(0x2a4a8a); addRoom(o, V3(0, 0, 0), 6, 7, 9, R);
  for (int s = -1; s <= 1; s += 2) o.push_back(box(DOORC + V3(s * (DW + .15f), DH / 2, .08f), V3(.16f, DH / 2 + .1f, .2f), hex(0xe8e0d0))); o.push_back(box(DOORC + V3(0, DH + .12f, .08f), V3(DW + .3f, .16f, .2f), hex(0xe8e0d0)));
  o.push_back(box(DOORC + V3(0, 3.5f, -6), V3(6, 6, .1f), hex(0x010102))); for (int s = -1; s <= 1; s += 2) o.push_back(box(DOORC + V3(s * 2.2f, 3.5f, -3.2f), V3(.1f, 5, 3), hex(0x05060a))); o.push_back(box(DOORC + V3(0, -.1f, -3.2f), V3(2.2f, .1f, 3), hex(0x0a0a10)));
  // the door swings away into the dark
  float op = kf(t, {{DOORT + .1f, 0}, {DOORT + 1.7f, 1.35f}, {SLAM - .22f, 1.35f}, {SLAM, 0}}); float rat = 0; for (int k = 0; k < 3; k++) { float a = t - KNOCK - k * .35f; if (a > 0 && a < .3f) rat += .035f * std::exp(-a * 14) * std::sin(a * 90); }
  Xf hg = TR(DOORC + V3(-DW, 0, -.1f), rotY(op + rat)); o.push_back(P(V3(DW, DH / 2, .1f), .03f, hg * T(V3(DW, DH / 2, 0)), hex(0xc85a34), WOOD)); for (int k = 0; k < 2; k++) o.push_back(P(V3(DW * .66f, 1.25f, .03f), .02f, hg * T(V3(DW, 1.9f + k * 3.2f, .1f)), hex(0xa84824), WOOD)); o.push_back(P(V3(.12f, .12f, .14f), .1f, hg * T(V3(DW * 2 - .3f, 3.3f, .2f)), hex(0xe0b040), METAL));
  // bed, rug, desk, neon, posters, plant
  o.push_back(box(V3(-3.9f, .7f, -4.0f), V3(1.8f, .5f, 2.8f), hex(0xe8e0d0))); o.push_back(box(V3(-3.9f, 1.35f, -3.3f), V3(1.85f, .3f, 2.1f), hex(0xf07040), FABRIC, .15f)); o.push_back(box(V3(-3.9f, 1.55f, -6.0f), V3(1.3f, .3f, .55f), hex(0xf8f4e8), FABRIC, .2f)); o.push_back(box(V3(-3.9f, 1.7f, -6.85f), V3(1.95f, 1.7f, .12f), hex(0x6a4a30), WOOD));
  { Part r = P(V3(2.7f, .04f, 2.4f), .02f, T(V3(.1f, .04f, 1.6f)), hex(0xd84a8a), RUG, 2); r.col2 = hex(0x30c0b0); o.push_back(r); }
  o.push_back(box(V3(4.9f, 2.5f, -3.0f), V3(1.0f, .1f, 2.2f), hex(0xe8e0d0), WOOD)); for (int s = -1; s <= 1; s += 2) o.push_back(box(V3(4.9f, 1.2f, -3.0f + s * 2.0f), V3(.9f, 1.2f, .08f), hex(0xe8e0d0))); o.push_back(boxR(V3(5.3f, 3.6f, -3.0f), V3(1.3f, .8f, .07f), -PI / 2, hex(0x16161c))); 
  o.push_back(cylP(V3(5.0f, 2.9f, -1.4f), .28f, .3f, hex(0xf0c040))); for (int i = 0; i < 6; i++) { float a = i * 1.05f; o.push_back(rod(V3(5.0f, 3.1f, -1.4f), V3(5.0f + .5f * std::sin(a), 4.2f + .3f * (i % 2), -1.4f + .5f * std::cos(a)), .07f, hex(0x2aa050))); }
  Part ne = sign(V3(-3.2f, 6.4f, -6.86f), V3(1.6f, .6f, .05f), 0, hex(0x100810), hex(0xff40b0), "AGAIN", true, V3(.02f, .0f, .015f)); ne.textCol = V3(1.6f, .15f, .9f); o.push_back(ne);
  o.push_back(sign(V3(5.9f, 6.2f, 1.2f), V3(1.1f, 1.4f, .04f), -PI / 2, hex(0xf0c040), hex(0x20202a), "LOOP|TOUR")); o.push_back(sign(V3(4.6f, 6.0f, -6.9f), V3(.8f, 1.1f, .04f), 0, hex(0x30b0a0), hex(0x10202a), "DEJA|VU"));
  // a round stool
  o.push_back(cylP(JADE0 + V3(0, .8f, 0), .95f, .7f, hex(0xf0c040), FABRIC, .2f));
  bool dark = t > 18.0f; float mo = 1.f;
  S.hasSpot = true; S.spot.pos = V3(-4.6f, 8.4f, 6.2f); S.spot.dir = norm(V3(1.2f, 1.5f, -2.8f) - S.spot.pos); S.spot.col = V3(.75f, .92f, 1.4f) * 1.0f * mo; S.spot.cosIn = std::cos(.5f); S.spot.cosOut = std::cos(.85f);
  S.points.push_back({V3(-3.0f, 6.0f, -5.4f), V3(1.7f, .25f, 1.0f) * .8f, .06f}); S.points.push_back({V3(4.2f, 5.6f, 3.0f), V3(1.3f, .8f, .4f) * .4f, .05f}); if (dark) S.points.push_back({DOORC + V3(-.5f, 6.0f, 2.2f), V3(.4f, .55f, .7f) * .8f, .08f});
  S.hemiSky = V3(.085f, .1f, .15f); S.hemiGround = V3(.04f, .035f, .055f); S.fogCol = V3(.01f, .014f, .03f); S.fogDen = .004f; S.beamDen = .03f; S.exposure = .95f; S.vignette = .6f; S.fade = .9999f;
}
// ---- the phone filling the frame. who = 0: the viewer's grey hands, another room; 1: Jade's lime sleeves
void phoneSet(Scene& S, float t, int who) {
  auto& o = S.parts; float loop = std::sin(PI * t / END); float br = .03f * std::sin(t * 1.7f) * loop + (gMode == 1 ? .025f * std::sin(t * 95) : 0); Xf X = TR(V3(br * .5f, br, 0), rotZ(br * .15f)); phoneBody(o, X, 2.62f);
  V3 sk = who ? jadeL.face.skin : viewL.face.skin, sl = who ? jadeL.top : viewL.top;
  for (int s = -1; s <= 1; s += 2) { o.push_back(P(V3(.42f, .75f, .4f), .1f, X * TR(V3(s * 1.72f, -1.75f, .05f), rotZ(s * .28f)), sk)); o.push_back(P(V3(.2f, .5f, .2f), .1f, X * TR(V3(s * 1.36f, -1.35f, .34f), rotZ(s * .55f)), sk)); o.push_back(P(V3(.62f, 1.5f, .6f), .1f, X * TR(V3(s * 2.05f, -3.7f, -.1f), rotZ(s * .16f)), sl)); }
  // what lies behind the phone: knees and floor
  Part f = P(V3(14, .1f, 14), .02f, TR(V3(0, 0, -9), rotX(PI / 2)), who ? hex(0x4a3a5a) : hex(0x6a5a4a), PLAIN, 2); o.push_back(f); if (who) { for (int i = -5; i <= 5; i++) o.push_back(box(V3(i * 1.6f, 0, -8.88f), V3(.05f, 14, .02f), hex(0x1a1224))); o.push_back(boxR(V3(0, 5.6f, -8.8f), V3(6, 2.6f, .05f), 0, hex(0xd84a8a))); o.push_back(box(V3(0, 5.4f, -8.75f), V3(6, .3f, .05f), hex(0x30c0b0))); }
  else { o.push_back(box(V3(0, 5.0f, -8.6f), V3(5.0f, 1.6f, .4f), hex(0x7a4a2a), WOOD)); o.push_back(box(V3(-1.8f, 5.0f, -8.0f), V3(.5f, .5f, .3f), hex(0xd8d0c0))); }
  for (int s = -1; s <= 1; s += 2) o.push_back(P(V3(1.35f, 4.2f, 1.2f), .15f, TR(V3(s * 1.75f, -4.2f, -4.6f), rotZ(s * -.05f)), who ? jadeL.legs : viewL.legs));
  S.hasSpot = true; S.spot.pos = V3(4, 7, 7); S.spot.dir = norm(V3(0, -1, -2) - S.spot.pos); S.spot.col = who ? V3(.6f, .75f, 1.2f) * .8f : V3(1.2f, .85f, .5f) * .75f; S.spot.cosIn = std::cos(.5f); S.spot.cosOut = std::cos(.8f);
  S.points.push_back({V3(0, .5f, 2.2f), V3(.7f, .8f, 1.1f) * .28f, .15f}); S.points.push_back({V3(-5, 2, 2), who ? V3(1.4f, .2f, .8f) * .5f : V3(.4f, .6f, 1.0f) * .4f, .04f});
  S.hemiSky = V3(.05f, .055f, .07f); S.hemiGround = V3(.03f, .03f, .035f); S.fogDen = 0; S.beamDen = 0; S.exposure = .95f; S.vignette = .7f; S.fade = .9999f;
}

Scene build(float t) {
  Scene S; g_time = t;
  int ins = t < 2.1f || (t >= 25.0f && t < 28.35f) || t >= 29.3f ? 0 : (t >= 5.4f && t < 7.3f) || (t >= 10.3f && t < 12.2f) || (t >= 13.8f && t < 16.9f) ? 1 : -1;
  gMode = t >= CALL && t < FLOORT ? 1 : 0; gTry = t > 24.6f ? 214 : 213; gUi = kf(t, {{.5f, 0}, {1.2f, 1}, {29.6f, 1}, {30.6f, 0}});
  gGlitch = kf(t, {{0, 0}, {5.35f, 0}, {5.4f, 1}, {5.65f, 0}, {15.1f, 0}, {15.38f, 1}, {17.4f, 1}, {17.9f, .4f}, {22.4f, .5f}, {23.0f, 0}, {27.9f, 0}, {28.2f, .5f}, {29.3f, .6f}, {29.6f, 0}});
  gRef = 0; gRefFig = 0; gDim = 1; if (ins == 0) { gRef = kf(t, {{0, .75f}, {1.2f, .4f}, {2.1f, .35f}, {25.0f, .3f}, {27.4f, .45f}, {29.3f, .75f}, {END, .75f}}); gRefFig = kf(t, {{0, 1}, {.45f, 1}, {.9f, 0}, {27.0f, 0}, {28.2f, .8f}, {29.3f, 1}, {END, 1}}); gDim = kf(t, {{0, .62f}, {1.2f, .95f}, {27.0f, .95f}, {29.3f, .62f}, {END, .62f}}); }
  if (gMode == 0) { if (ins >= 0) videoFrame(t, 480, 960, 2); else videoFrame(t, t > 22.4f ? 300 : 120, t > 22.4f ? 600 : 240, 2); }
  if (ins >= 0) { phoneSet(S, t, ins); return S; }
  if (t >= 28.35f && t < 29.3f) {   // the watcher's room, from the thing's eyes
    viewerRoom(S, 0, 1, true); float k = prog(t, 28.35f, 29.3f); longHand(S.parts, V3(4.2f, 5.4f, -2.6f), mix3(V3(2.6f, 5.0f, -1.5f), V3(1.75f, 4.55f, -.65f), smooth(k)), .9f + .25f * std::sin(t * 5), .95f); S.points.push_back({V3(0, 5.2f, 2.6f), V3(.7f, .9f, 1.2f) * 1.2f, .1f}); S.exposure = 1.1f; return S; }
  bedroom(S, t); auto& o = S.parts; bool held = t < DROPT + .1f;
  // ---- JADE
  float gone = prog(t, GRAB + .1f, SLAM - .25f);
  if (gone < 1) { Look C = jadeL; Pose p; p.pos = JADE0; p.lean = .012f * std::sin(t * 2.3f);
    float st = prog(t, DROPT, DROPT + .5f); p.sit = 1 - smooth(st); if (t < DROPT) p.sit = 1; p.pos.y = -.0f; p.pos.z += .9f * smooth(st);
    float hold = held ? 1.f : 0.f; p.armLp = -1.2f * hold - .1f; p.armRp = -1.2f * hold - .1f; p.armLr = p.armRr = -.28f * hold; p.headPitch = .3f * hold; C.face.gazeY = -.5f * hold;
    float back = kf(t, {{LOOKB, 0}, {LOOKB + .4f, 1}, {5.0f, 1}, {5.4f, 0}, {KNOCK, 0}, {KNOCK + .25f, 1}, {10.3f, 1}, {10.4f, 0}}); p.headYaw = 1.45f * back; p.yaw = .85f * back; p.headPitch *= 1 - back; C.face.gazeY *= 1 - back; p.headYaw += .06f * std::sin(t * 1.4f) * (1 - back);
    float fear = kf(t, {{2.1f, .2f}, {2.6f, .5f}, {5, .5f}, {7.3f, .7f}, {KNOCK, .8f}, {KNOCK + .2f, 1}, {60, 1}}); C.face.browAngle = fear; C.face.browRaise = -.25f; C.face.mouthCurve = -.5f; C.face.eyeScale = kf(t, {{2.2f, 1.04f}, {2.5f, 1.22f}, {6, 1.22f}, {KNOCK, 1.22f}, {KNOCK + .2f, 1.34f}}); C.face.tremble = t > KNOCK ? .7f : 0; C.face.mouthOpen = std::max(talk("L0", t), t > KNOCK ? .18f : t > LOOKB ? .08f : 0.f);
    if (t > 7.3f && t < KNOCK) { p.headPitch = kf(t, {{7.3f, .3f}, {8.2f, .3f}, {8.6f, .02f}}); C.face.gazeX = kf(t, {{8.2f, 0}, {8.6f, .8f}}); C.face.gazeY = 0; } if (t > 12.2f && t < 13.8f) { p.headYaw = .12f * std::sin(t * 9) * .4f; p.headPitch = .24f; }
    if (t > 16.8f && t < DROPT + .6f) { float th = kf(t, {{16.8f, 0}, {DROPT, 1}, {DROPT + .25f, .2f}, {DROPT + .6f, 0}}); p.armRp = mixf(-1.25f, -2.6f, th); p.armLp = -.6f; }
    if (t >= DROPT + .3f) { float tu = prog(t, DOORT - .3f, DOORT + .25f); p.yaw = (PI - .6f) * smooth(tu) ; p.headPitch = .1f * (1 - tu); p.armLp = p.armRp = mixf(-.5f, -.9f, tu); p.armLr = p.armRr = -.2f; if (t > REACH) p.pos.z += .25f * prog(t, REACH, GRAB); }
    if (t > GRAB) { float g = gone * gone * (3 - 2 * gone); p.pos = mix3(JADE0 + V3(0, 0, 1.15f), DOORC + V3(0, 0, -3.4f), g); p.pos.y = .55f * std::sin(std::min(1.f, gone * 2.2f) * PI / 2); p.yaw = mixf(PI - .6f, yawTo(DOORC, JADE0 + V3(-3.5f, 0, 2)) + 2 * PI, sstep(0, .22f, gone)); p.lean = .55f; p.pitch = .0f; p.armLp = p.armRp = -1.9f; p.armLr = .25f; p.armRr = .15f; p.legLp = -.5f + .4f * std::sin(t * 22); p.legRp = -.5f - .4f * std::sin(t * 22); p.headPitch = -.45f; C.face.mouthOpen = .95f; C.face.eyeScale = 1.4f; }
    if (t < 15) blinkFace(C.face, t, 3); Built b = put(S, "jade", C, p); phones(o, b, hex(0xff3aa0));
    if (held) { V3 h = (b.handL * V3() + b.handR * V3()) * .5f, f = fwdOf(b); Xf X = TR(h + V3(0, .5f, 0) + f * .1f, rotY(std::atan2(-f.x, -f.z)) * rotX(-.55f)); if (t > 16.8f) X.t = b.handR * V3(0, -.2f, .2f); phoneBody(o, X, .72f); S.points.push_back({h + V3(0, 1.0f, 0) - f * .1f + f * .2f, V3(.75f, .95f, 1.3f) * .75f, .5f}); } }
  // ---- the phone in the air and on the floor
  if (!held) { float k = prog(t, DROPT + .1f, FLOORT); V3 a = JADE0 + V3(1.2f, 4.6f, 2.6f); Xf X = TR(mix3(a, FPH, k) + V3(0, 1.5f * k * (1 - k), 0), rotY(.12f * k) * rotX(-PI / 2 + 7.f * (1 - k))); phoneBody(o, X, .85f); if (k >= 1) S.points.push_back({FPH + V3(0, .9f, 0), V3(.7f, .85f, 1.2f) * .8f, .35f}); }
  // ---- the arm from the dark
  if (t > REACH && t < SLAM) { V3 sh = DOORC + V3(.3f, 4.9f, -3.5f); V3 jd = BUILT["jade"].headPos; float r = smooth(prog(t, REACH, GRAB)); V3 to = mix3(DOORC + V3(.2f, 4.4f, -1.5f), JADE0 + V3(.55f, 3.9f, .2f), r); if (t > GRAB) { V3 bk = norm(DOORC + V3(0, 4, -4) - jd); to = jd + bk * .95f + V3(0, -.55f, 0); if (gone >= 1) to = sh + V3(0, -.5f, .6f); sh.z -= 3 * gone; } longHand(o, sh, to, t < GRAB ? .15f + .1f * std::sin(t * 9) : 1.1f, 1.25f); }
  return S;
}
