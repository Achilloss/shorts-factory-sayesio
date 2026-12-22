// EP 14 — SMILE FOR THE PHOTO. An antique camera prints one person too many, closer in every photo. The broken camera's last print
// shows her hands on the father's throat at the top of the stairs; the note on the back says why. The daughter stands up there now.
#include "meta.hpp"
#include "lines.hpp"
#include "../episode.hpp"
inline Built putB(Scene& S, const char* n, Look L, const Pose& p) { L.face.eyeScale = std::min(L.face.eyeScale, 1.192f); return put(S, n, L, p); }   // above 1.2 the engine drops the brows
#define put putB

enum { K_PRINT = 100 };
const V3 POSED(1.75f, 0, 2.0f), POSEM(-1.05f, 0, 1.9f), POSEG(.35f, 0, 3.3f), CAMP(.9f, 0, 7.3f), DCAM(3.5f, 0, 5.1f), LAND(-1.0f, 0, 5.3f);
const float SX = -2.6f, SW = 1.7f, TOPY = 5.5f, TOPZ = -5.4f;      // the stairs: centre x, half width, top
const V3 GTOP(SX + .1f, TOPY, TOPZ - .35f);
const float THROW = 12.6f, HIT = 13.35f, LAST = 23.1f, FLIP = 26.9f, LOOK = 29.5f;
const float SNAP[3] = {0.08f, 5.0f, 8.7f};
Look dadL, momL, girlL, granL;

// ---------------------------------------------------------------- photos: rendered once by this same engine, then used as prints
struct Tex { int w = 0, h = 0; std::vector<V3> c; V3 at(float u, float v) const { float x = clampf(u) * (w - 1), y = (1 - clampf(v)) * (h - 1); int i = std::min((int)x, w - 2), j = std::min((int)y, h - 2); float a = x - i, b = y - j;
  return mix3(mix3(c[j * w + i], c[j * w + i + 1], a), mix3(c[(j + 1) * w + i], c[(j + 1) * w + i + 1], a), b); } };
Tex PH[5];
// ---------------------------------------------------------------- handwriting: a small pen-stroke alphabet
struct Ink { float x0, y0, x1, y1; }; std::vector<Ink> NOTE;
void mkNote() {
  typedef std::vector<std::vector<std::pair<float, float>>> G; std::map<char, std::pair<float, G>> F;
  F['M'] = {.8f, {{{0, 0}, {.1f, .95f}, {.32f, .3f}, {.58f, .95f}, {.66f, 0}}}};
  F['y'] = {.5f, {{{0, .55f}, {.05f, .2f}, {.2f, .08f}, {.36f, .2f}, {.4f, .55f}}, {{.4f, .55f}, {.36f, -.2f}, {.2f, -.4f}, {.02f, -.28f}}}};
  F['s'] = {.44f, {{{.34f, .48f}, {.18f, .57f}, {.05f, .45f}, {.16f, .3f}, {.32f, .18f}, {.2f, 0}, {0, .06f}}}};
  F['o'] = {.5f, {{{.2f, .56f}, {.05f, .44f}, {.02f, .2f}, {.15f, .0f}, {.34f, .08f}, {.4f, .32f}, {.32f, .5f}, {.18f, .56f}}}};
  F['n'] = {.5f, {{{.02f, .55f}, {.02f, 0}, {.03f, .35f}, {.16f, .55f}, {.32f, .5f}, {.36f, .3f}, {.38f, 0}}}};
  F['p'] = {.5f, {{{.02f, .55f}, {0, -.4f}}, {{.02f, .4f}, {.2f, .57f}, {.38f, .4f}, {.33f, .1f}, {.15f, 0}, {.02f, .1f}}}};
  F['u'] = {.52f, {{{.02f, .55f}, {.04f, .15f}, {.16f, 0}, {.32f, .12f}, {.38f, .55f}, {.4f, 0}}}};
  F['h'] = {.5f, {{{.05f, 1.f}, {.02f, 0}, {.03f, .35f}, {.17f, .55f}, {.33f, .48f}, {.37f, .3f}, {.38f, 0}}}};
  F['e'] = {.46f, {{{.03f, .28f}, {.36f, .34f}, {.3f, .52f}, {.14f, .55f}, {.02f, .3f}, {.1f, .04f}, {.24f, 0}, {.38f, .1f}}}};
  F['d'] = {.52f, {{{.36f, .4f}, {.2f, .55f}, {.02f, .35f}, {.06f, .05f}, {.22f, 0}, {.36f, .15f}}, {{.4f, 1.f}, {.38f, 0}}}};
  F['m'] = {.68f, {{{.02f, .55f}, {.02f, 0}, {.03f, .4f}, {.15f, .55f}, {.26f, .45f}, {.27f, 0}, {.28f, .4f}, {.4f, .55f}, {.52f, .45f}, {.54f, 0}}}};
  F['w'] = {.62f, {{{0, .55f}, {.1f, 0}, {.26f, .42f}, {.4f, 0}, {.52f, .55f}}}};
  F['t'] = {.44f, {{{.18f, .92f}, {.14f, .1f}, {.26f, 0}, {.36f, .08f}}, {{0, .6f}, {.36f, .64f}}}};
  F['a'] = {.52f, {{{.36f, .45f}, {.2f, .55f}, {.02f, .32f}, {.08f, .03f}, {.24f, .04f}, {.36f, .3f}}, {{.38f, .55f}, {.38f, .05f}, {.46f, 0}}}};
  F['i'] = {.22f, {{{.06f, .55f}, {.08f, 0}}, {{.08f, .78f}, {.1f, .81f}}}};
  F['r'] = {.38f, {{{.02f, .55f}, {.03f, 0}, {.04f, .35f}, {.16f, .55f}, {.3f, .5f}}}};
  F['.'] = {.2f, {{{.05f, 0}, {.08f, .02f}}}}; F[' '] = {.34f, {}};
  F['2'] = {.55f, {{{.03f, .72f}, {.18f, .95f}, {.38f, .75f}, {.2f, .35f}, {0, .02f}, {.42f, .04f}}}};
  F['0'] = {.52f, {{{.2f, .95f}, {.04f, .7f}, {.03f, .25f}, {.18f, 0}, {.36f, .2f}, {.38f, .7f}, {.2f, .95f}}}};
  F['6'] = {.5f, {{{.34f, .92f}, {.1f, .6f}, {.02f, .25f}, {.15f, 0}, {.34f, .1f}, {.34f, .35f}, {.18f, .45f}, {.04f, .3f}}}};
  const char* L[] = {"My son", "pushed me", "down these", "stairs.", "2006."}; float SC = .155f;
  for (int l = 0; l < 5; l++) { float w = 0; for (const char* c = L[l]; *c; c++) w += F[*c].first + .05f; float x = .5f - w * SC / 2, y = .80f - l * .165f - (l == 4 ? .02f : 0);
    for (const char* c = L[l]; *c; c++) { auto& g = F[*c]; float dy = .012f * (hash1(l * 9 + (c - L[l])) - .5f); for (auto& st : g.second) for (size_t i = 0; i + 1 < st.size(); i++) { auto P2 = [&](std::pair<float, float> q) { return std::make_pair(x + (q.first + q.second * .16f) * SC, y + dy + q.second * SC * .80f); }; auto a = P2(st[i]), b = P2(st[i + 1]); NOTE.push_back({a.first, a.second, b.first, b.second}); }
      x += (g.first + .05f) * SC; } }
}
bool epMat(const Scene& S, const Part& pt, const GB& g, V3& out, V3& emis, float& spec, float& shin, V3& n) {
  if (pt.kind != K_PRINT) return false;
  float asp = pt.h.x / pt.h.y; emis = V3(); spec = .25f; shin = 40; V3 paper = hex(0xf2ecdc); out = paper;
  if (g.l.z > .3f && PH[pt.tag].w) {   // picture side: a white border, wide at the bottom
    float u = (g.l.x + 1) / 2, v = (g.l.y + 1) / 2, bx = .06f, by0 = pt.pattern ? .06f : .19f, by1 = 1 - .06f * asp;
    if (u > bx && u < 1 - bx && v > by0 && v < by1) { V3 c = PH[pt.tag].at((u - bx) / (1 - 2 * bx), (v - by0) / (by1 - by0)); out = c * .42f; emis = c * .42f; float dev = pt.col.x; out = mix3(hex(0x20180f), out, dev); emis = emis * dev; }
    else if (pt.pattern) out = hex(0xb08030);
  } else if (g.l.z < -.3f && pt.tag == 3) {
    float u = 1 - (g.l.x + 1) / 2, v = (g.l.y + 1) / 2; spec = .04f; out = paper * (.86f + .14f * vnoise(u * 9, v * 9)) * V3(1, .95f, .82f); float d = 9; for (const Ink& k : NOTE) d = std::min(d, sdSeg(u, v / asp, k.x0, k.y0 / asp, k.x1, k.y1 / asp)); out = mix3(out, hex(0x1a1450), 1 - sstep(.0065f, .0105f, d));
  }
  return true;
}
Part print(Xf X, int tag, float s, float dev = 1) { Part p = P(V3(.5f * s, .6f * s, .012f * s), .004f, X, V3(dev, dev, dev), K_PRINT, 2); p.tag = tag; return p; }
Part cyl(Xf X, float r, float hh, V3 col, int kind = PLAIN, float e = .03f) { Part p = P(V3(r, hh, r), e, X, col, kind); p.shape = 1; return p; }

void house(Scene& S, float t, bool photo);
void lights(Scene& S, float t, float flash);
// ---- the family as it stood for photo i, and the fourth person
void posePhoto(Scene& S, int i) {
  Look D = dadL, M = momL, C = girlL, N = granL; Pose d, m, c, n; d.pos = POSED; m.pos = POSEM; c.pos = POSEG; c.scale = .72f; d.yaw = -.1f; m.yaw = .15f;
  m.armLp = m.armRp = -.12f; d.armLp = -.1f; c.armLp = c.armRp = -.1f; float w = i * .35f;
  for (Face* f : {&D.face, &M.face, &C.face}) { f->mouthCurve = -.15f - w * .4f; f->browAngle = w * .8f; f->browRaise = .2f + w * .5f; f->eyeScale = 1 + .04f * i; }
  N.face.mouthCurve = -.5f; N.face.browAngle = -.55f; N.face.lidTop = .12f;
  if (i == 0) { n.pos = V3(SX + .5f, 3.0f, -2.8f); n.yaw = .3f; n.lean = .1f; n.armLp = n.armRp = -.15f; }
  if (i == 1) { n.pos = V3(.42f, 0.55f, -.6f); n.yaw = .05f; n.lean = .08f; n.armLp = n.armRp = -.1f; n.headPitch = -.05f; }
  if (i == 2) { n.pos = V3(-2.95f, 1.2f, .35f); n.yaw = .12f; n.lean = .06f; n.armRp = -1.14f; n.armRr = -.44f; n.armLp = -.15f; n.headYaw = .3f; n.headPitch = .1f; M.face.eyeScale = 1.08f; }
  if (i == 3) {
    d.pos = GTOP + V3(0, 0, .15f); d.yaw = 0; d.lean = -.1f; d.armLp = -.75f; d.armRp = -1.0f; d.armLr = .95f; d.armRr = .75f; d.headPitch = -.12f; d.headRoll = -.1f; D.face.eyeScale = 1.3f; D.face.mouthOpen = .8f; D.face.browAngle = .9f; D.face.browRaise = 1;
    n.pos = GTOP + V3(-.12f, 1.65f, -1.05f); n.yaw = .04f; n.lean = .05f; n.armLp = n.armRp = -.88f; n.armLr = n.armRr = -.42f; n.headPitch = .3f; N.face.eyeScale = 1.05f; put(S, "p_dad", D, d); put(S, "p_gran", N, n); return;
  }
  if (i == 4) {   // the framed portrait by the stairs: her, and her boy
    n.pos = V3(-.75f, 0, 0); n.armLp = -.1f; n.armRp = -.5f; n.armRr = .1f; N = granL; N.face.skin = hex(0x7a4c34); N.face.age = .35f; N.hair = hex(0x4a4448); N.face.mouthCurve = -.1f; put(S, "p_gran", N, n); D.beard = B_NONE; D.hair = hex(0x14100e); d.scale = .72f; d.pos = V3(.95f, 0, .6f); d.yaw = 0; D.top = hex(0xd8d0b0); D.pattern = 0; put(S, "p_dad", D, d); return; }
  put(S, "p_dad", D, d); put(S, "p_mom", M, m); put(S, "p_girl", C, c); put(S, "p_gran", N, n);
}
void setup() {
  g_epMat = epMat; mkNote();
  // DAD: deep brown skin, black buzz cut, goatee, teal cardigan over a cream shirt
  dadL.face.skin = hex(0x8a5434); dadL.hairStyle = H_BUZZ; dadL.hair = hex(0x14100e); dadL.beard = B_GOATEE; dadL.beardCol = hex(0x14100e); dadL.top = hex(0x169a94); dadL.top2 = hex(0xf4ead0); dadL.pattern = 1; dadL.legs = hex(0x3c3a4a); dadL.shoes = hex(0x5a2c14);
  // MOM: golden skin, red curls, violet dress
  momL.face.skin = hex(0xf0b478); momL.face.female = true; momL.face.lipCol = hex(0xd03848); momL.face.brow = hex(0x7a2410); momL.face.freckles = true; momL.hairStyle = H_CURLY; momL.hair = hex(0xc8401c); momL.top = hex(0x7a3ac0); momL.top2 = hex(0xf0c848); momL.pattern = 7; momL.legs = hex(0xf0c848); momL.shoes = hex(0x3a1a5a);
  // ROSE: 6, brown skin, black pigtails, a pink flower, sunny yellow and lime
  girlL.face.skin = hex(0xb0754a); girlL.face.female = true; girlL.face.lipCol = hex(0xc85a68); girlL.face.blush = .4f; girlL.hairStyle = H_PIGTAILS; girlL.hair = hex(0x1a1210); girlL.hat = HAT_BAND; girlL.hatCol = hex(0xff4a9a); girlL.top = hex(0xffd42a); girlL.top2 = hex(0xff8a2a); girlL.pattern = 7; girlL.legs = hex(0xf4f0e8); girlL.shoes = hex(0xff4a9a);
  // THE OLD WOMAN: ashen skin, white bun, bottle-green coat with a cream front
  granL.face.skin = hex(0x84887e); granL.face.female = true; granL.face.lipCol = hex(0x6a4a54); granL.face.age = 1; granL.face.brow = hex(0xe8e8e8); granL.hairStyle = H_BUN; granL.hair = hex(0xf2f2f2); granL.top = hex(0x1c4a34); granL.top2 = hex(0xe8dcc0); granL.pattern = 5; granL.legs = hex(0x10281c); granL.shoes = hex(0x101010);
  // develop the photos
  for (int i : {4, 0, 1, 2, 3}) {
    Scene S; g_time = .5f; Cam c;
    if (i == 4) { S.parts.push_back(box(V3(0, 4, -2), V3(9, 9, .2f), hex(0x8a6a3a))); S.hemiSky = V3(.3f, .24f, .16f); S.hemiGround = V3(.1f, .08f, .05f); S.points.push_back({V3(3, 7, 6), V3(1.6f, 1.3f, .9f), .01f}); c = lookCam(V3(.1f, 4.0f, 6.2f), V3(.05f, 3.6f, 0), 50); }
    else { house(S, 0, true); lights(S, 0, .22f); c = i < 3 ? lookCam(V3(.7f, 5.0f, 8.2f), V3(i == 0 ? -.35f : i == 2 ? -.75f : -.1f, i == 0 ? 4.7f : 3.9f, 0), i == 0 ? 58 : 50) : lookCam(V3(-2.5f, 8.4f, .8f), V3(-2.7f, 8.7f, -6), 58); if (i == 3) S.points.push_back({V3(-2, 10, -1), V3(1.1f, 1.1f, 1.2f), .02f}); }
    posePhoto(S, i); S.exposure = .9f; S.vignette = .8f; Renderer R; R.W = 420; R.H = 400; R.SS = 2; std::vector<uint8_t> rgb; R.render(S, c, rgb);
    Tex& T_ = PH[i]; T_.w = R.W; T_.h = R.H; T_.c.resize(R.W * R.H); for (int k = 0; k < R.W * R.H; k++) { V3 q(std::pow(rgb[k * 3] / 255.f, 2.2f), std::pow(rgb[k * 3 + 1] / 255.f, 2.2f), std::pow(rgb[k * 3 + 2] / 255.f, 2.2f)); float l = q.x * .3f + q.y * .55f + q.z * .15f; V3 z = mix3(q, V3(l * 1.25f, l, l * .68f), .4f); auto cn = [](float v) { return 1.25f * std::pow(v, 1.35f); }; T_.c[k] = V3(cn(z.x), cn(z.y), cn(z.z)); }
  }

  auto B = [](const char* n) { return BUILT[n]; }; const float Y = 50;   // the prints are filmed on a small insert set at y = 50
  shot(0, 1.5f, [=](float t) { float p = prog(t, 0, 1.5f); return lookCam(lerpV(V3(.5f, 4.5f, 3.75f), V3(.7f, 4.0f, 4.15f), p), V3(.85f, 3.7f, 7.0f), 72); });                      // HOOK the camera flashes and a print slides out
  shot(1.5f, 3.4f, [=](float t) { float p = prog(t, 1.5f, 3.4f); return lookCam(lerpV(V3(.0f, 50.1f, 5.4f), V3(-.45f, 50.75f, 3.5f), p), lerpV(V3(0, 50.0f, 0), V3(-.45f, 50.72f, 0), p), 42); });   // one too many
  shot(3.4f, 4.9f, [=](float t) { float p = prog(t, 3.4f, 4.9f); return lookCam(lerpV(V3(5.8f, 6.7f, 9.5f), V3(5.4f, 6.4f, 9.3f), p), V3(-.1f, 3.3f, 0), 62); });                    // nobody behind them
  shot(4.9f, 5.8f, [=](float t) { float p = prog(t, 4.9f, 5.8f); return lookCam(lerpV(V3(1.0f, 7.5f, 9.7f), V3(.95f, 7.2f, 9.5f), p), V3(.4f, 3.0f, 2.0f), 58); });                  // second photo, from behind the camera
  shot(5.8f, 7.5f, [=](float t) { float p = prog(t, 5.8f, 7.5f); return lookCam(lerpV(V3(.0f, 50.0f, 5.2f), V3(.1f, 50.6f, 3.5f), p), lerpV(V3(0, 50.0f, 0), V3(.1f, 50.6f, 0), p), 42); });
  shot(7.5f, 8.6f, [=](float t) { float p = prog(t, 7.5f, 8.6f); Built d = B("dad"); return faceCam(d, mixf(4.0f, 3.4f, p), -.7f, .15f, 50, .75f); });
  shot(8.6f, 9.4f, [=](float t) { float p = prog(t, 8.6f, 9.4f); return lookCam(lerpV(V3(-2.4f, 4.6f, 7.6f), V3(-2.2f, 4.5f, 7.2f), p), V3(.4f, 3.4f, 2.4f), 60); });                  // third
  shot(9.4f, 11.1f, [=](float t) { float p = prog(t, 9.4f, 11.1f); return lookCam(lerpV(V3(.0f, 50.0f, 5.2f), V3(-.75f, 50.35f, 2.9f), p), lerpV(V3(0, 50.0f, 0), V3(-.75f, 50.33f, 0), p), 42); });
  shot(11.1f, 12.3f, [=](float t) { float p = prog(t, 11.1f, 12.3f); Built m = B("mom"); return faceCam(m, mixf(4.4f, 3.8f, p), .6f, .2f, 50, .8f); });                              // she feels her shoulder: no one
  shot(12.3f, 14.1f, [=](float t) { float p = prog(t, 12.3f, 14.1f); return lookCam(lerpV(V3(-3.6f, 5.2f, 2.9f), V3(-3.2f, 4.8f, 3.2f), p), lerpV(V3(2.0f, 4.0f, 6.2f), V3(1.0f, 2.8f, 5.9f), p), 64); });            // he hurls it
  shot(14.1f, 15.9f, [=](float t) { float p = prog(t, 14.1f, 15.9f); Built g = B("girl"); return lookCam(g.headPos + lerpV(V3(-.8f, .7f, 3.6f), V3(-.6f, .6f, 3.1f), p), g.headPos - V3(0, .55f, 0), 52); });   // L1
  shot(15.9f, 18.9f, [=](float t) { float p = prog(t, 15.9f, 18.9f); Built d = B("dad"), g = B("girl"); return lookCam(g.headPos + lerpV(V3(-2.1f, 1.7f, -1.6f), V3(-1.8f, 1.5f, -1.2f), p), d.headPos - V3(.2f, .9f, 0), 50); });       // L2 over her shoulder
  shot(18.9f, 20.5f, [=](float t) { float p = prog(t, 18.9f, 20.5f); Built g = B("girl"); return faceCam(g, mixf(3.0f, 2.6f, p), .5f, .15f, 50, .45f); });                          // L3 "I know."
  shot(20.5f, 22.8f, [=](float t) { float p = prog(t, 20.5f, 22.8f); return lookCam(lerpV(V3(-.5f, 4.6f, 4.0f), V3(-.2f, 4.5f, 4.2f), p), V3(3.3f, 3.8f, 7.0f), 58); });                 // "she always stands behind you"
  shot(22.8f, 24.3f, [=](float t) { float p = prog(t, 22.8f, 24.3f); return lookCam(LAND + lerpV(V3(-2.5f, 2.1f, 3.0f), V3(-2.0f, 1.7f, 2.4f), p), LAND + V3(-.35f, .4f, .4f), 50); });   // the broken camera prints by itself
  shot(24.3f, LOOK, [=](float t) { float p = t < FLIP ? prog(t, 24.3f, FLIP) : 0, q = prog(t, FLIP + .7f, LOOK); return lookCam(mix3(lerpV(V3(0, Y, 5.8f), V3(-.1f, Y + .35f, 3.9f), p), V3(0, Y, 5.8f - .8f * q), prog(t, FLIP - .1f, FLIP + .3f)), mix3(lerpV(V3(0, Y, 0), V3(-.1f, Y + .35f, 0), p), V3(0, Y, 0), prog(t, FLIP - .1f, FLIP + .3f)), 42); });
  shot(LOOK, 31.2f, [=](float t) { float p = prog(t, LOOK, 31.2f); Built d = B("dad"); V3 f(-.82f, 0, -.57f); return lookCam(d.headPos + f * mixf(4.8f, 4.0f, p) + V3(.7f, -.2f, -.5f), d.headPos - V3(0, .55f, 0), 50); });   // he raises his head
  shot(31.2f, 33.3f, [=](float t) { float p = prog(t, 31.2f, 33.3f); return lookCam(lerpV(V3(3.5f, 6.6f, 9.5f), V3(3.0f, 6.8f, 8.8f), p), lerpV(V3(-.4f, 4.9f, -1), V3(-1.0f, 6.0f, -2), p), mixf(58, 46, p)); });       // she is up there
  shot(33.3f, END, [=](float t) { float p = prog(t, 33.3f, 35.8f); return lookCam(lerpV(V3(SX + 1.5f, 8.7f, -.9f), V3(SX + .8f, 8.8f, -2.0f), p), lerpV(V3(SX + .1f, 8.6f, -5.8f), V3(SX + .1f, 9.0f, -5.8f), p), 52); });   // L4
}

// ---------------------------------------------------------------- the old house
void lights(Scene& S, float t, float flash) {
  S.hasSpot = true; S.spot.pos = V3(5.5f, 11.2f, 8.5f); S.spot.dir = norm(V3(-.6f, 1.5f, 0) - S.spot.pos); S.spot.col = V3(1.5f, 1.1f, .72f) * 1.15f; S.spot.cosIn = std::cos(.55f); S.spot.cosOut = std::cos(.85f);
  float fl = t > 20.6f && t < 22.4f ? .45f + .35f * std::fabs(std::sin(t * 17) * std::sin(t * 7.3f)) : t > 22.6f ? .55f : 1.f; S.spot.col = S.spot.col * fl;   // the bulb falters
  S.points.push_back({V3(0, 8.6f, 3.0f), V3(1.7f, 1.05f, .55f) * .75f * fl, .035f}); S.points.push_back({V3(6.6f, 4.6f, -2.2f), V3(1.7f, .9f, .4f) * .6f, .08f});
  S.points.push_back({V3(-1.0f, 9.6f, -6.0f), V3(.5f, .8f, 1.6f) * (t > 29 ? 1.35f : .7f), .06f}); S.points.push_back({V3(-3.5f, 5.0f, 8.0f), V3(.9f, .55f, .7f) * .35f, .04f});
  if (flash > 0) S.points.push_back({t > LAST - 1 ? LAND + V3(-.6f, 1.6f, 1.2f) : CAMP + V3(0, 4.6f, -1.0f), V3(1.5f, 1.55f, 1.7f) * 2.2f * flash, .02f});
  S.hemiSky = V3(.1f, .08f, .085f); S.hemiGround = V3(.05f, .035f, .03f); S.fogCol = V3(.03f, .02f, .025f); S.fogDen = .006f; S.beamDen = .04f; S.exposure = .85f; S.vignette = .65f;
}
void house(Scene& S, float t, bool photo) {
  auto& o = S.parts; RoomOpt R; R.floorKind = FLOOR; R.floor = hex(0x7a4826); R.wallKind = WALL; R.wallA = hex(0x7c2f48); R.wallB = hex(0x682640); R.ceil = hex(0x2a1c1a); R.window = 0; R.winOff = 1.9f; R.winW = 3.6f; R.winY0 = 7.2f; R.winY1 = 10.8f; R.sky0 = hex(0x16305a); R.sky1 = hex(0x4a74b0);
  addRoom(o, V3(0, 0, 1), 8, 9, 12, R);
  V3 wd = hex(0x5a3018), tr = hex(0x7e4826), rl = hex(0xd8c8a8);
  // stairs up the back, an open landing across the back wall
  const int N = 11; const float D = (.5f - TOPZ) / N; for (int i = 0; i < N; i++) { float y = (i + 1) * TOPY / N, z = .5f - (i + .5f) * D; o.push_back(box(V3(SX, y / 2, z), V3(SW, y / 2, D / 2), wd, WOOD, .01f)); o.push_back(box(V3(SX, y - .03f, z + .04f), V3(SW + .05f, .05f, D / 2 + .05f), tr, WOOD, .02f)); o.push_back(box(V3(SX, y + .005f, z + .02f), V3(.95f, .03f, D / 2 + .06f), hex(0xb83040), FABRIC, .01f)); }
  o.push_back(box(V3(0, TOPY - .25f, -6.7f), V3(8, .25f, 1.3f), wd, WOOD)); o.push_back(box(V3(0, TOPY - .02f, -5.42f), V3(8, .06f, .08f), tr, WOOD));
  for (int i = 0; i < 22; i++) { float x = -7.7f + i * .73f; if (x > SX - SW - .2f && x < SX + SW + .2f) continue; o.push_back(box(V3(x, TOPY + .75f, -5.45f), V3(.06f, .75f, .06f), rl)); }
  o.push_back(box(V3((-8 + SX - SW) / 2, TOPY + 1.55f, -5.45f), V3((SX - SW + 8) / 2, .09f, .13f), tr, WOOD)); o.push_back(box(V3((8 + SX + SW) / 2, TOPY + 1.55f, -5.45f), V3((8 - SX - SW) / 2, .09f, .13f), tr, WOOD));
  for (int s = -1; s <= 1; s += 2) { o.push_back(box(V3(SX + s * (SW + .1f), TOPY + .9f, -5.45f), V3(.15f, 1.0f, .15f), tr, WOOD)); o.push_back(box(V3(SX + s * (SW + .1f), 1.1f, .6f), V3(.17f, 1.2f, .17f), tr, WOOD)); o.push_back(box(V3(SX + s * (SW + .1f), 2.4f, .6f), V3(.24f, .14f, .24f), rl));
    V3 a(SX + s * (SW + .1f), 2.0f, .6f), b(SX + s * (SW + .1f), TOPY + 1.55f, -5.4f); Part r = P(V3(.09f, .09f, len(b - a) / 2), .03f, TR((a + b) * .5f, rotX(std::atan2(b.y - a.y, a.z - b.z))), tr, WOOD); o.push_back(r);
    for (int i = 0; i < N; i++) { float y = (i + 1) * TOPY / N, z = .5f - (i + .5f) * D; o.push_back(box(V3(a.x, y + .55f, z), V3(.05f, .75f, .05f), rl)); } }
  // furniture: rug, sofa on the right, lamp, moving boxes with the sale sign, her portrait beside the stairs
  { Part r = P(V3(4.2f, .04f, 3.2f), .02f, T(V3(1.2f, .04f, 3.4f)), hex(0x1f5a6a), RUG, 2); r.col2 = hex(0xd8a850); o.push_back(r); }
  auto bx = [&](V3 c, V3 h, float yaw, const char* tx) { Part b = sign(c, h, yaw, hex(0xc08a50), hex(0x5a3010), tx); o.push_back(b); o.push_back(boxR(c + V3(0, h.y, 0), V3(.14f, .012f, h.z + .01f), yaw, hex(0xe0c890))); };
  bx(V3(5.6f, .95f, -2.6f), V3(1.3f, .95f, 1.0f), -.1f, "KITCHEN"); bx(V3(5.3f, 2.65f, -2.7f), V3(1.0f, .75f, .85f), .12f, "BOOKS"); bx(V3(2.9f, .7f, -3.4f), V3(.95f, .7f, .8f), .25f, "TOYS");
  o.push_back(sign(V3(1.0f, 6.1f, -5.25f), V3(1.45f, .8f, .06f), 0, hex(0xb8965a), hex(0x8a0c18), "HOUSE SOLD|ONLY $900"));
  o.push_back(cyl(T(V3(6.9f, 1.8f, 1.0f)), .08f, 1.8f, hex(0xc8a040), METAL)); { Part l = cyl(T(V3(6.9f, 4.2f, 1.0f)), .7f, .55f, hex(0xffd8a0), PLAIN, .2f); l.emis = V3(1.2f, .8f, .42f); l.noShadow = true; o.push_back(l); }
  { Part f = print(TR(V3(-7.85f, 6.4f, 1.6f), rotY(PI / 2)), 4, 2.5f); f.pattern = 1; f.h.x = 1.4f; f.h.y = 1.4f; f.h.z = .08f; o.push_back(f); }
  o.push_back(box(V3(2.5f, 9.2f, -7.7f), V3(.05f, .05f, .05f), wd));
  // front wall: the door with the coat hooks
  o.push_back(box(V3(-1.6f, 3.4f, 9.85f), V3(1.6f, 3.4f, .1f), hex(0x2a5a58), WOOD)); o.push_back(box(V3(-.4f, 3.2f, 9.7f), V3(.1f, .1f, .12f), hex(0xe0b040), METAL)); o.push_back(sign(V3(3.6f, 5.6f, 9.8f), V3(1.3f, .8f, .05f), PI, hex(0xf0e6d0), hex(0x3a2a1a), "HOME|SWEET HOME"));
  // chandelier
  o.push_back(cyl(T(V3(0, 11, 3)), .05f, 1.f, hex(0x3a2a1a))); o.push_back(cyl(T(V3(0, 10, 3)), 1.1f, .07f, hex(0xc8a040), METAL)); for (int i = 0; i < 6; i++) { float a = i * 1.047f; Part b = cyl(T(V3(std::sin(a), 10.3f, 3 + std::cos(a))), .11f, .2f, hex(0xffe0a0)); b.emis = V3(1.8f, 1.2f, .6f) * (t > 22.6f && !photo ? .5f : 1.f); b.noShadow = true; o.push_back(b); }
}
// the antique instant camera: body frame B looks along its local +z
void camera(std::vector<Part>& o, Xf B, float flash, bool broken) {
  auto add = [&](Part p) { p.xf = B * p.xf; o.push_back(p); };
  add(box(V3(0, 0, 0), V3(.85f, .62f, .5f), hex(0x7a3c1a), WOOD, .08f)); add(box(V3(0, .63f, 0), V3(.87f, .05f, .52f), hex(0xd8a840), METAL)); add(box(V3(0, -.63f, 0), V3(.87f, .05f, .52f), hex(0xd8a840), METAL));
  Xf lx = TR(V3(0, .08f, .75f), rotX(PI / 2)); add(cyl(lx, .42f, .28f, hex(0x18181c), METAL)); add(cyl(TR(V3(0, .08f, 1.05f), rotX(PI / 2)), .46f, .05f, hex(0xd8a840), METAL)); { Part g = cyl(TR(V3(0, .08f, 1.09f), rotX(PI / 2)), .33f, .03f, hex(0x0a1830)); g.spec = 1.6f; g.shin = 90; g.emis = V3(.02f, .05f, .12f); add(g); }
  if (broken) { float pts[5][4] = {{0, 0, .3f, .2f}, {0, 0, -.28f, .16f}, {0, 0, .08f, -.32f}, {0, 0, -.2f, -.24f}, {0, 0, -.02f, .33f}}; for (auto& q : pts) { V3 a(q[0], q[1] + .08f, 1.13f), b(q[2], q[3] + .08f, 1.13f); V3 y = norm(b - a); Part k = P(V3(.014f, len(b - a) / 2, .008f), .002f, Xf{{cross(y, V3(0, 0, 1)), y, V3(0, 0, 1)}, (a + b) * .5f}, hex(0xffffff), PLAIN, 1); k.emis = V3(.7f, .8f, .9f); add(k); } }
  add(cyl(T(V3(.55f, .85f, .1f)), .07f, .2f, hex(0xd8a840), METAL)); { Part d = cyl(TR(V3(.55f, 1.3f, .12f), rotX(PI / 2)), .4f, .1f, hex(0xe8e0d0), METAL); d.emis = V3(2.6f, 2.6f, 2.9f) * flash; add(d); Part b = cyl(TR(V3(.55f, 1.3f, .26f), rotX(PI / 2)), .13f, .08f, hex(0xffffff)); b.emis = V3(.3f, .3f, .3f) + V3(4, 4, 4.4f) * flash; add(b); }
  add(box(V3(0, -.45f, .5f), V3(.6f, .06f, .05f), hex(0x060606)));
}

Scene build(float t) {
  Scene S; g_time = t;
  // ---------------------------------------------------------------- insert set: a print in his hands
  int ins = t >= 1.5f && t < 3.4f ? 0 : t >= 5.8f && t < 7.5f ? 1 : t >= 9.4f && t < 11.1f ? 2 : t >= 24.3f && t < LOOK ? 3 : -1;
  if (ins >= 0) {
    V3 c(0, 50, 0); auto& o = S.parts; Part f = P(V3(9, .1f, 9), .02f, TR(c + V3(0, 0, -3), rotX(PI / 2)), hex(0x5a3018), PLAIN, 2); o.push_back(f); for (int i = -4; i < 5; i++) o.push_back(box(c + V3(i * 1.2f, 0, -2.88f), V3(.03f, 9, .02f), hex(0x20100a)));
    float fl = smooth(prog(t, FLIP, FLIP + .6f)) * PI, sh = .012f * std::sin(t * 23) * (ins == 3 ? 1.2f : .5f); o.push_back(print(TR(c + V3(0, sh, 0), rotY(fl) * rotZ(.02f + sh)), ins, 2.4f, sstep(0, .5f, ins == 0 ? 1 : t - (ins == 1 ? 5.8f : ins == 2 ? 9.4f : 24.3f) + .15f)));
    float away = std::sin(fl) * .8f; for (int s = -1; s <= 1; s += 2) { Xf h = TR(c + V3(s * (1.32f + away), -1.62f, .14f + sh), rotZ(s * .35f)); o.push_back(P(V3(.34f, .46f, .26f), .08f, h, dadL.face.skin)); o.push_back(P(V3(.44f, .9f, .4f), .08f, h * T(V3(0, -1.2f, -.05f)), dadL.top)); }
    S.hasSpot = true; S.spot.pos = c + V3(2.5f, 5, 7); S.spot.dir = norm(c - S.spot.pos); S.spot.col = V3(1.15f, 1.0f, .82f) * (ins == 3 ? .85f : 1.f); S.spot.cosIn = std::cos(.3f); S.spot.cosOut = std::cos(.6f); S.points.push_back({c + V3(-4, -1, 5), V3(.3f, .4f, .7f) * .6f, .02f});
    S.hemiSky = V3(.12f, .1f, .1f); S.hemiGround = V3(.06f, .05f, .05f); S.fogDen = 0; S.beamDen = 0; S.vignette = .8f; S.exposure = .9f; return S;
  }
  float flash = 0; for (float s : SNAP) flash = std::max(flash, t >= s ? std::exp(-(t - s) * 6.f) : 0.f); if (t >= LAST) flash = std::exp(-(t - LAST) * 6.f); if (flash < .02f) flash = 0;
  house(S, t, false); lights(S, t, flash); auto& o = S.parts;
  // ---- the antique camera: on its tripod, hurled, broken
  { Xf B = TR(CAMP + V3(0, 3.75f, 0), rotY(PI)); if (t < THROW + .75f) for (int i = 0; i < 3; i++) { float a = i * 2.094f + PI; V3 p0 = CAMP + V3(0, 3.1f, 0), p1 = CAMP + V3(std::sin(a) * 1.0f, 0, std::cos(a) * 1.0f); V3 y = norm(p0 - p1), x = norm(cross(y, V3(0, 0, 1))); o.push_back(P(V3(.07f, len(p0 - p1) / 2, .07f), .02f, Xf{{x, y, cross(x, y)}, (p0 + p1) * .5f}, hex(0x8a5a30), WOOD)); }
    V3 top(2.5f, 6.3f, 5.9f); M3 lie = rotY(-.55f) * rotZ(.06f); V3 rest = LAND + V3(0, .68f, 0);
    if (t > THROW - .3f) { float k = smooth(prog(t, THROW - .3f, THROW)); B.t = mix3(CAMP + V3(0, 3.75f, 0), top, k); }
    if (t > THROW + .1f) { float k = prog(t, THROW + .1f, HIT); B.t = mix3(top, rest, k) + V3(0, 1.6f * k * (1 - k) - 0.f, 0); B.m = rotY(PI + (-.55f + PI) * k) * rotX(-6.283f * k) * rotZ(.06f * k); }
    if (t >= HIT) { float b = std::max(0.f, 1 - (t - HIT) * 3); B = TR(rest + V3(0, .35f * b * std::fabs(std::sin((t - HIT) * 9)), 0), lie * rotX(.15f * b)); if (t > LAST - .5f && t < LAST + .9f) B.t.x += .02f * std::sin(t * 70); }
    camera(o, B, flash, t >= HIT);
    if (t >= HIT) for (int i = 0; i < 9; i++) { float a = i * .7f, k = std::min(1.f, (t - HIT) * 3), r = (.9f + 1.0f * hash1(i * 3.f)) * k + .3f; V3 p = LAND + V3(std::sin(a) * r, .05f + 1.2f * k * (1 - k), std::cos(a) * r); if (i < 6 || t > 0) o.push_back(P(i % 3 ? V3(.1f, .02f, .07f) : V3(.12f, .07f, .1f), .01f, TR(p, rotY(i * 2.f)), i % 3 ? hex(0xbcd4e8) : hex(0x7a3c1a), i % 3 ? METAL : WOOD, 2)); }
    // prints sliding out of the slot
    for (int i = 0; i < 4; i++) { float s0 = i < 3 ? SNAP[i] + .18f : LAST + .15f, k = smooth(prog(t, s0, s0 + (i == 3 ? .8f : .6f))); float te = i == 0 ? 1.5f : i == 1 ? 5.8f : i == 2 ? 9.4f : 24.3f; if (k <= 0 || t > te) continue;
      Xf X = i < 3 ? B * TR(V3(0, -.55f - .72f * k, .56f + .05f * k), rotX(-.10f)) : B * TR(V3(0, -.58f + .02f * k, .62f + 1.15f * k), rotX(-PI / 2 + .06f)); o.push_back(print(X, i, 1.15f, .25f + .75f * k)); } }
  // ---- DAD
  { Look D = dadL; Pose p; bool pose = t < 1.5f || (t >= 4.9f && t < 5.8f) || (t >= 8.6f && t < 9.4f); V3 at = pose ? POSED : t < 11.1f ? DCAM : V3(2.75f, 0, 6.2f); if (t > 22.8f) at = V3(3.9f, 0, 5.2f); if (t > 31.2f) at = V3(1.9f, 0, 4.0f); p.pos = at;
    p.yaw = pose ? -.1f : t < 11.1f ? yawTo(at, V3(-.6f, 0, 1.0f)) : t < 14.0f ? yawTo(at, LAND) : t < 22.8f ? yawTo(at, V3(1.0f, 0, 3.4f)) : yawTo(at, GTOP); p.armLp = p.armRp = -.1f; float br = std::sin(t * 2.4f); p.lean = .015f * br;
    float hold = !pose && t < 11.1f ? 1.f : t > 24 ? kf(t, {{30.2f, 1}, {31.0f, .35f}}) : 0.f; p.armLp = mixf(p.armLp, -1.15f, hold); p.armRp = mixf(p.armRp, -1.15f, hold); p.armLr = p.armRr = -.22f * hold;
    if (t > 11 && t < 14.1f) { float up = kf(t, {{THROW - .35f, .5f}, {THROW, 1}, {THROW + .1f, 1}, {THROW + .3f, .2f}, {14.0f, .05f}}); p.armLp = p.armRp = -2.95f * up; p.lean = kf(t, {{THROW - .3f, 0}, {THROW + .05f, -.2f}, {THROW + .3f, .35f}, {13.6f, .1f}}); }
    float worry = kf(t, {{0, .1f}, {3.4f, .5f}, {7.5f, .8f}, {11, 1}}); D.face.browAngle = worry * .7f; D.face.browRaise = .5f * worry; D.face.mouthCurve = -.3f - .4f * worry; D.face.eyeScale = 1 + .06f * worry;
    if (t > 3.4f && t < 11.1f && !pose) { p.headPitch = kf(t, {{3.4f, .3f}, {4.1f, .3f}, {4.5f, -.05f}, {7.6f, .4f}, {7.95f, .4f}, {8.25f, -.05f}}); D.face.gazeY = p.headPitch > .2f ? -.6f : 0; if (t > 8.1f) D.face.eyeScale = 1.24f; }
    if (t > THROW - .6f && t < 14.0f) { D.face.browAngle = -.9f; D.face.mouthOpen = kf(t, {{THROW - .3f, .2f}, {THROW + .1f, .9f}, {13.6f, .2f}}); }
    if (t > 14.1f && t < 22.8f) { p.headPitch = .16f; p.armRp = -.35f - .25f * std::max(0.f, std::sin((t - 16) * 2.2f)) * (t < 18.8f); p.headYaw = .08f * std::sin(t * 1.6f); D.face.browAngle = .55f; D.face.mouthOpen = talk("L2", t); D.face.eyeScale = kf(t, {{19.5f, 1.05f}, {20.9f, 1.05f}, {21.1f, 1.28f}}); float turn = kf(t, {{21.7f, 0}, {22.2f, 1}}); p.headYaw = mixf(p.headYaw, 1.35f, turn); p.yaw += .55f * turn; if (t > 20.9f) { D.face.tremble = .7f; D.face.mouthOpen = std::max(D.face.mouthOpen, .15f); } }
    if (t > 24) { float r = kf(t, {{LOOK + .3f, 0}, {30.9f, 1}}); p.headPitch = mixf(.5f, -.38f, r); D.face.gazeY = mixf(-.7f, .5f, r); D.face.eyeScale = mixf(1.05f, 1.32f, r); D.face.browAngle = 1; D.face.browRaise = .4f + .5f * r; D.face.mouthOpen = .35f * r; D.face.tremble = .9f; if (r > .8f) p.lean = -.06f; }
    if (t > .5f && !(t > 30.3f)) blinkFace(D.face, t, 3); Built b = put(S, "dad", D, p);
    int pi = t < 4.9f ? 0 : t < 8.6f ? 1 : 3; if (hold > .1f && !pose) { V3 h = (b.handL * V3() + b.handR * V3()) * .5f; V3 f = fwdOf(b); o.push_back(print(TR(h + f * .35f + V3(0, .25f, 0), rotY(std::atan2(-f.x, -f.z)) * rotX(-.75f)), pi, 1.0f)); } }
  // ---- MOM
  if (t < 22.8f || t > LOOK) { Look M = momL; Pose p; p.pos = POSEM; p.yaw = .15f; p.armLp = p.armRp = -.12f; p.lean = .012f * std::sin(t * 2.1f); float w = kf(t, {{1.5f, .1f}, {4, .5f}, {9.4f, .8f}}); M.face.browAngle = .7f * w; M.face.browRaise = .5f * w; M.face.mouthCurve = -.2f - .4f * w; if (t > 3.4f && t < 4.9f) p.headYaw = .35f;
    if (t > 11.1f && t < 12.35f) { float k = kf(t, {{11.15f, 0}, {11.5f, 1}}); p.armLp = -1.0f * k; p.armLr = .1f; p.armRp = -1.75f * k - .1f; p.armRr = -.75f * k; p.headYaw = -.75f * k; p.headPitch = .12f * k; M.face.eyeScale = 1 + .21f * k; M.face.browRaise = 0; M.face.browAngle = 1.2f * k; M.face.gazeX = -.7f * k; M.face.mouthOpen = .3f * k; M.face.tremble = .5f * k; }
    if (t > 12.3f && t < 14.1f) { p.pos = V3(.7f, 0, .5f); p.headYaw = .5f; M.face.eyeScale = 1.25f; M.face.mouthOpen = .35f; p.armLp = p.armRp = -1.9f; p.armLr = p.armRr = -.35f; }
    if (t > 14.1f) { p.pos = V3(4.6f, 0, .4f); p.yaw = yawTo(p.pos, V3(2.0f, 0, 4.5f)); M.face.eyeScale = 1.22f; if (t > LOOK) { p.pos = V3(5.8f, 0, 2.0f); p.yaw = yawTo(p.pos, GTOP); p.headPitch = -.3f; p.armLp = p.armRp = -1.9f; p.armLr = p.armRr = -.35f; } }
    if (t > .5f) blinkFace(M.face, t, 5); put(S, "mom", M, p); }
  // ---- ROSE
  { Look C = girlL; Pose p; p.scale = .72f; bool top = t > 24; p.pos = top ? GTOP + V3(0, 0, .18f) : t < 14.0f ? POSEG : V3(1.0f, 0, 3.4f); p.yaw = t < 14.0f ? 0 : t < 15.9f ? .35f : top ? .18f : yawTo(p.pos, V3(2.75f, 0, 6.2f)); p.armLp = p.armRp = -.1f; p.lean = .012f * std::sin(t * 2.7f); C.face.browRaise = .2f; C.face.mouthCurve = -.12f; C.face.mouthOpen = talk("L1 L3 L4", t);
    if (t > 14.0f && t < 22.8f) { float hp = kf(t, {{14.1f, .5f}, {14.9f, .45f}, {15.5f, .1f}, {16.0f, -.22f}}); p.headPitch = hp; C.face.gazeY = hp > .3f ? -.6f : .4f; p.armLp = p.armRp = mixf(-1.0f, -1.3f, prog(t, 14.1f, 14.5f)); p.armLr = p.armRr = -.25f; p.headYaw = t > 20 ? .28f * prog(t, 20.3f, 20.8f) : 0; C.face.browAngle = .15f; }
    if (top) { p.headPitch = .24f; C.face.gazeY = -.4f; C.face.lidTop = .12f; p.pos.x += .015f * std::sin(t * 1.9f); }
    if (t > .5f) blinkFace(C.face, t, 9); Built b = put(S, "girl", C, p);
    if (t > 14.0f && t < 20.5f) { V3 h = (b.handL * V3() + b.handR * V3()) * .5f; V3 f = fwdOf(b); o.push_back(print(TR(h + f * .3f + V3(0, .1f, 0), rotY(std::atan2(-f.x, -f.z)) * rotX(-.9f)), 2, .95f)); } }
  // ---- what stands behind them: a shape in the dark behind Dad; at the end, her hands on the girl's shoulders
  if (t > 20.5f && t < 22.3f) { Look N = granL; Pose p; p.pos = V3(4.5f, .3f, 9.0f); p.yaw = yawTo(p.pos, V3(2.7f, 0, 6)); p.armLp = p.armRp = -.1f; float a = kf(t, {{20.6f, 0}, {21.0f, .85f}, {21.95f, .85f}, {22.15f, 0}}); size_t i0 = o.size(); put(S, "shade", N, p); for (size_t i = i0; i < o.size(); i++) { o[i].alpha = a; o[i].col = o[i].col * .4f; o[i].col2 = o[i].col2 * .4f; o[i].noShadow = true; } }
  if (t > 33.9f) { Look N = granL; N.face.browAngle = -.5f; N.face.mouthCurve = -.6f; N.face.lidTop = .1f; Pose p; p.pos = GTOP + V3(-.1f, .15f, -1.25f); p.yaw = .1f; p.lean = .18f; p.armLp = p.armRp = -1.0f; p.armLr = p.armRr = -.28f; p.headPitch = .1f; float a = kf(t, {{34.0f, 0}, {34.9f, .8f}}); size_t i0 = o.size(); put(S, "ghost", N, p); for (size_t i = i0; i < o.size(); i++) { o[i].alpha = a; o[i].noShadow = true; o[i].emis = o[i].col * .10f; } }
  return S;
}
