// EP 13 — THE MAN I SAVED. A boy on the wrong side of a bridge railing, a countdown on his phone, a crowd that only watches.
#include "meta.hpp"
#include "lines.hpp"
#include "../episode.hpp"

// story beats
const float OUTSIDE = 1.9f, RUN = 3.65f, GRAB = 5.3f, PULL = 10.75f, LAND = 12.0f, ZERO = 14.35f, BUZZ = 14.95f, NEWC = 16.2f, STILL = 18.0f, HUSH = 19.3f, PAST = 25.0f, TWIN = 26.3f, RAIL = 28.4f, EDGE = 29.6f, NINE = 30.9f;
const float RZ = -3.0f;                                   // the railing
const V3 LEDGE(0, 0, -3.75f), HOLD(0.75f, 0, -1.7f), SAFE(-1.7f, 0, -0.5f), NOAH1(2.3f, 0, -0.3f), NOAH2(1.1f, 0, -1.9f);
Look noahL, jakeL, twinL, crowdL[9];
V3 CROWD[9] = {V3(-6.4f, 0, 7.0f), V3(-2.1f, 0, 7.4f), V3(6.4f, 0, 7.0f), V3(10.8f, 0, 7.3f), V3(-4.2f, 0, 10.4f), V3(0.1f, 0, 10.8f), V3(4.4f, 0, 10.3f), V3(8.7f, 0, 10.6f), V3(15.2f, 0, 7.2f)};
const V3 TWINP(2.15f, 0, 6.2f);

// ---------------------------------------------------------------- phone: faces a point, held just above a hand
Xf facing(V3 c, V3 to, float tilt = 0) { V3 z = norm(to - c), x = norm(cross(V3(0, 1, 0), z)), y = cross(z, x); return TR(c, M3{x, y, z} * rotZ(tilt)); }
void phone(Scene& S, V3 c, V3 to, const std::string& big, const char* small, V3 shell, float glow = 1, bool dead = false) {
  Xf f = facing(c, to, .04f); auto& o = S.parts;
  o.push_back(P(V3(.48f, .8f, .05f), .05f, f, shell, METAL));
  Part s = sign(V3(), V3(.43f, .72f, .02f), 0, hex(0x0c0608), hex(0xff3a2c), "", true, big.empty() || dead ? hex(0x0a0c12) : hex(0x4a080a)); s.spec = .05f; s.xf = f * T(V3(0, 0, .05f)); o.push_back(s);
  if (!big.empty()) {
    Part n = sign(V3(), V3(.425f, .2f, .02f), 0, hex(0x0c0608), dead ? hex(0x6a7280) : hex(0xff5a40) * (1.5f * glow), big, true, dead ? hex(0x0a0c12) : hex(0x4a080a)); n.spec = 0; n.xf = f * T(V3(0, small && *small ? 0.f : .08f, .06f)); o.push_back(n);
    if (small && *small) { Part m = sign(V3(), V3(.38f, .1f, .02f), 0, hex(0x0c0608), hex(0xf0e0d0), small, true, hex(0x4a080a)); m.xf = f * T(V3(0, .4f, .06f)); o.push_back(m); }
    if (!dead) S.points.push_back({c + norm(to - c) * .6f, V3(1.0f, .16f, .1f) * .5f * glow, .8f});
  }
}
std::string mmss(float s) { int k = std::max(0, (int)std::ceil(s)); char b[8]; snprintf(b, 8, "%02d:%02d", (k / 60) % 100, k % 60); return b; }

void setup() {
  // NOAH: light brown skin, black hair and full beard, red zip jacket with a white stripe
  noahL.face.skin = hex(0xc88a5a); noahL.hairStyle = H_SHORT; noahL.hair = hex(0x18120e); noahL.beard = B_FULL; noahL.beardCol = hex(0x1c1410); noahL.face.brow = hex(0x18120e);
  noahL.top = hex(0xd8281c); noahL.top2 = hex(0xf4f0e6); noahL.pattern = 3; noahL.legs = hex(0x28345a); noahL.shoes = hex(0xf0ece0);
  // JAKE: pale, freckles, ginger spikes, violet hoodie. THE OTHER ONE: the same face, a green hoodie
  jakeL.face.skin = hex(0xf0c4a2); jakeL.face.freckles = true; jakeL.hairStyle = H_SPIKY; jakeL.hair = hex(0xe0641a); jakeL.face.brow = hex(0xa0481a); jakeL.face.iris = hex(0x3a8a6a);
  jakeL.top = hex(0x7a3ad0); jakeL.top2 = hex(0xf0f0f0); jakeL.pattern = 2; jakeL.legs = hex(0x4a78b0); jakeL.shoes = hex(0xf0c020);
  twinL = jakeL; twinL.top = hex(0x18a050); twinL.legs = hex(0x3a3a44);
  auto mk = [](int i, uint32_t skin, int hs, uint32_t hair, uint32_t top, uint32_t top2, int pat, uint32_t legs) { Look& L = crowdL[i]; L.face.skin = hex(skin); L.hairStyle = hs; L.hair = hex(hair); L.face.brow = hex(hair); L.top = hex(top); L.top2 = hex(top2); L.pattern = pat; L.legs = hex(legs); };
  mk(0, 0x6a4024, H_BUZZ, 0x100c0a, 0xf0b020, 0x202020, 3, 0x303848); crowdL[0].beard = B_GOATEE; crowdL[0].beardCol = hex(0x100c0a);
  mk(1, 0xf4c8a8, H_LONG, 0xf0d060, 0x10a0b8, 0x0a6070, 7, 0x0a6070); crowdL[1].face.female = true; crowdL[1].face.lipCol = hex(0xd03050);
  mk(2, 0xe8b088, H_OLD, 0xc8c8cc, 0x7a5a3a, 0xe8e0d0, 1, 0x4a4038); crowdL[2].face.age = 1; crowdL[2].face.glasses = true; crowdL[2].beard = B_MOUSTACHE; crowdL[2].beardCol = hex(0xf0f0f0);
  mk(3, 0xa86a40, H_BOBCUT, 0x1a1014, 0xe85a9a, 0xffffff, 6, 0x2a2a3a); crowdL[3].face.female = true; crowdL[3].face.glasses = true; crowdL[3].face.lipCol = hex(0xa02040);
  mk(4, 0xf0c49a, H_NONE, 0x503018, 0x2a50c0, 0xf0f0f0, 4, 0x202a48); crowdL[4].hat = HAT_FEDORA; crowdL[4].hatCol = hex(0x3a2a20); crowdL[4].hatCol2 = hex(0xc03020);
  mk(5, 0x8a5430, H_AFRO, 0x1a0e0a, 0xf07820, 0xf8e0a0, 2, 0x384060); crowdL[5].face.female = true; crowdL[5].face.lipCol = hex(0xc04030);
  mk(6, 0xf8d4c0, H_NONE, 0x8a2a1a, 0x60b040, 0x204020, 3, 0x2a3040); crowdL[6].hat = HAT_BEANIE; crowdL[6].hatCol = hex(0xe03a3a); crowdL[6].hatCol2 = hex(0xf0f0f0); crowdL[6].beard = B_FULL; crowdL[6].beardCol = hex(0x9a3a1a);
  mk(7, 0xd8a070, H_BUN, 0x4a2414, 0xf0f0e8, 0xd04040, 6, 0x5a3a5a); crowdL[7].face.female = true; crowdL[7].face.lipCol = hex(0xc03a5a);
  mk(8, 0x5a3820, H_CURLY, 0x120c0a, 0x9040c0, 0xf0e0a0, 8, 0x303038);

  auto B = [](const char* n) { return BUILT[n]; };
  // ---- HOOK: 00:30 in his hand, the river far below
  shot(0, 0.95f, [=](float t) { V3 c = B("jphone").headPos; float p = prog(t, 0, 0.95f); return lookCam(c + lerpV(V3(0.3f, 1.02f, 1.05f), V3(0.28f, 0.92f, 0.95f), p), c, 56); });
  shot(0.95f, OUTSIDE, [=](float t) { V3 c = B("jphone").headPos; float p = prog(t, 0.95f, OUTSIDE); return lookCam(c + lerpV(V3(2.3f, 1.6f, 1.35f), V3(2.5f, 1.85f, 1.45f), p), c + V3(-.2f, -.4f, 0), 64); });
  // outside the railing; everybody watches from far away
  shot(OUTSIDE, RUN, [=](float t) { float p = prog(t, OUTSIDE, RUN); return lookCam(lerpV(V3(-3.6f, 6.6f, -13.2f), V3(-3.2f, 6.3f, -11.8f), p), V3(0.4f, 2.9f, -1.0f), 54); });
  // one man runs, past people who do not move
  shot(RUN, GRAB, [=](float t) { float p = prog(t, RUN, GRAB); return lookCam(lerpV(V3(-5.0f, 4.6f, -1.6f), V3(-4.4f, 4.4f, -1.8f), p), lerpV(V3(6.5f, 3.0f, 4.4f), V3(2.0f, 3.3f, 0.6f), p), 58); });
  // the grab, from the side
  shot(GRAB, 6.25f, [=](float t) { float p = prog(t, GRAB, 6.25f); return lookCam(lerpV(V3(9.0f, 4.8f, -6.2f), V3(8.2f, 4.7f, -5.8f), p), V3(0.3f, 3.2f, -3.75f), 62); });
  // L1
  shot(6.25f, 8.0f, [=](float t) { Built k = B("jake"); float p = prog(t, 6.25f, 8.0f); return lookCam(lerpV(V3(-1.3f, 5.5f, -1.2f), V3(-1.1f, 5.3f, -1.7f), p), k.headPos + V3(-0.1f, -.3f, 0), 50); });
  shot(8.0f, 9.65f, [=](float t) { float p = prog(t, 8.0f, 9.65f); return lookCam(lerpV(V3(-8.0f, 2.0f, -8.6f), V3(-7.2f, 2.2f, -8.0f), p), V3(0, 3.2f, -3.8f), 60); });
  // L2
  shot(9.65f, PULL, [=](float t) { Built n = B("noah"); float p = prog(t, 9.65f, PULL); return lookCam(lerpV(V3(-0.6f, 5.7f, -5.4f), V3(-0.4f, 5.6f, -5.0f), p), n.headPos + V3(.05f, -.5f, 0), 48); });
  // over the railing
  shot(PULL, 12.2f, [=](float t) { float p = prog(t, PULL, 12.2f); return lookCam(lerpV(V3(6.6f, 5.6f, 4.6f), V3(6.0f, 5.3f, 4.2f), p), V3(-0.6f, 3.5f, -2.0f), 60); });
  // applause
  shot(12.2f, 13.55f, [=](float t) { float p = prog(t, 12.2f, 13.55f); return lookCam(lerpV(V3(-0.2f, 6.9f, -6.6f), V3(0.0f, 6.6f, -5.8f), p), V3(0.4f, 3.4f, 6.0f), 58); });
  // his countdown ends
  shot(13.55f, BUZZ, [=](float t) { Built j = B("jake"); V3 c = B("jphone").headPos; float p = prog(t, 13.55f, BUZZ); V3 d = norm(j.headPos - c); return lookCam(c + d * mixf(1.8f, 1.5f, p) + V3(.4f, .3f, 0), c + V3(0, 0, 0), 54); });
  // Noah's pocket
  shot(BUZZ, NEWC, [=](float t) { Built n = B("noah"); return faceCam(n, mixf(5.8f, 5.0f, prog(t, BUZZ, NEWC)), -1.9f, 0.5f, 50, 1.0f); });
  shot(NEWC, STILL, [=](float t) { Built n = B("noah"); V3 c = B("nphone").headPos; float p = prog(t, NEWC, STILL); V3 d = norm(n.headPos - c); return lookCam(c + d * mixf(1.75f, 1.45f, p) + V3(-.4f, .3f, 0), c, 56); });
  // still clapping
  shot(STILL, HUSH, [=](float t) { float p = prog(t, STILL, HUSH); return lookCam(lerpV(V3(4.9f, 6.2f, -5.6f), V3(4.6f, 6.1f, -5.0f), p), V3(0.9f, 3.6f, 5.0f), 56); });
  // silence: they all turn to him
  shot(HUSH, 21.0f, [=](float t) { float p = prog(t, HUSH, 21.0f); return lookCam(lerpV(V3(1.0f, 7.0f, -6.4f), V3(1.2f, 6.8f, -5.3f), p), V3(1.0f, 3.7f, 6.0f), 56); });
  shot(21.0f, 21.85f, [=](float t) { Built c = B("c1"); return faceCam(c, mixf(4.2f, 3.7f, prog(t, 21.0f, 21.85f)), -0.5f, 0.1f, 48, 0.4f); });
  shot(21.85f, 22.65f, [=](float t) { Built c = B("c2"); return faceCam(c, mixf(3.9f, 3.5f, prog(t, 21.85f, 22.65f)), 0.5f, 0.1f, 48, 0.4f); });
  shot(22.65f, 23.8f, [=](float t) { Built n = B("noah"); return faceCam(n, mixf(4.6f, 4.0f, prog(t, 22.65f, 23.8f)), -0.9f, 0.1f, 50, 0.6f); });
  // L3
  shot(23.8f, PAST, [=](float t) { Built j = B("jake"); return lookCam(lerpV(V3(-0.2f, 4.95f, 4.3f), V3(-0.4f, 4.9f, 3.6f), prog(t, 23.8f, PAST)), j.headPos - V3(0, .5f, 0), 48); });
  // last week: the same railing, the other way round
  shot(PAST, TWIN, [=](float t) { float p = prog(t, PAST, TWIN); return lookCam(lerpV(V3(9.4f, 4.9f, -6.4f), V3(8.6f, 4.8f, -6.0f), p), V3(0.3f, 3.2f, -3.75f), 62); });
  // front row: the same face, a dead phone
  shot(TWIN, 27.35f, [=](float t) { float p = prog(t, TWIN, 27.35f); return lookCam(lerpV(V3(-2.3f, 5.5f, -4.9f), V3(-2.2f, 5.4f, -4.5f), p), V3(1.1f, 4.0f, 6.2f), 48); });
  shot(27.35f, RAIL, [=](float t) { float p = prog(t, 27.35f, RAIL); return lookCam(lerpV(V3(1.4f, 5.3f, 0.6f), V3(1.6f, 5.2f, 1.2f), p), TWINP + V3(.05f, 3.8f, 0), 50); });
  // he looks at the railing
  shot(RAIL, EDGE, [=](float t) { Built n = B("noah"); float p = prog(t, RAIL, EDGE); return lookCam(lerpV(V3(3.6f, 4.2f, -7.4f), V3(3.3f, 4.3f, -7.0f), p), n.headPos + V3(-.2f, -.9f, 0), 50); });
  shot(EDGE, NINE, [=](float t) { float p = prog(t, EDGE, NINE); return lookCam(lerpV(V3(2.6f, 7.4f, -12.0f), V3(2.4f, 7.0f, -11.0f), p), V3(1.0f, 3.0f, 0.5f), 56); });
  shot(NINE, END, [=](float t) { Built n = B("noah"); V3 c = B("nphone").headPos; float p = prog(t, NINE, 32.4f); V3 d = norm(n.headPos - c); return lookCam(c + d * mixf(1.35f, 1.15f, p) + V3(.2f, .2f, 0), c, 64); });
}

// ---------------------------------------------------------------- the bridge at dusk
void bridge(Scene& S, float t, bool past) {
  auto& o = S.parts;
  V3 lo = past ? hex(0x4a5a70) : hex(0xff8a4a), hi = past ? hex(0x1a2230) : hex(0x3a2a80);
  auto sky = [&](V3 c, V3 h) { Part p = P(h, .01f, T(c), lo * .8f, SKY, 2); p.col2 = hi * .7f; p.noShadow = true; o.push_back(p); };
  sky(V3(0, 22, -120), V3(130, 58, .5f)); sky(V3(0, 22, 90), V3(130, 58, .5f)); sky(V3(-110, 22, 0), V3(.5f, 58, 130)); sky(V3(110, 22, 0), V3(.5f, 58, 130));
  Part top = P(V3(130, .5f, 130), .01f, T(V3(0, 79, 0)), hex(0x000000)); top.emis = hi * .7f; top.noShadow = true; o.push_back(top);
  Part w = P(V3(130, .5f, 130), .01f, T(V3(0, -34, 0)), past ? hex(0x1a2a38) : hex(0x2a4a78), WATER); w.noShadow = true; w.emis = past ? V3(.01f, .015f, .02f) : V3(.05f, .025f, .03f); o.push_back(w);
  if (!past) {   // sun track on the water, a low sun
    Part sun = P(V3(6.5f, 6.5f, .3f), .3f, TR(V3(-20, 7, -117), rotX(PI / 2)), hex(0)); sun.h = V3(6.5f, .3f, 6.5f); sun.shape = 1; sun.emis = V3(2.6f, 1.3f, .5f); sun.noShadow = true; o.push_back(sun);
    for (int i = 0; i < 26; i++) { float z = -112 + i * 3.6f; float wd = 2.5f + 3 * hash1(i * 3.f + std::floor(t * 3 + i * .37f)); Part g = box(V3(-20 + (112 + z) * .15f + (hash1(i * 5.f) - .5f) * 5, -33.4f, z), V3(wd, .05f, .3f), hex(0)); g.emis = V3(1.3f, .6f, .25f); g.noShadow = true; o.push_back(g); }
  }
  for (int i = 0; i < 26; i++) { float h = 8 + 26 * hash1(i * 2.7f), x = -100 + i * 8 + 3 * hash1(i * 1.3f), wd = 2.6f + 2 * hash1(i * 7.f); Part b = box(V3(x, -34 + h, -106 - 6 * hash1(i * 4.4f)), V3(wd, h, 2), past ? hex(0x222c38) : hex(0x40285a)); b.noShadow = true; b.emis = b.col * .5f; o.push_back(b);
    if (!past) for (int k = 0; k < 4; k++) { Part l = box(V3(x + (hash1(i * 3.f + k) - .5f) * wd * 1.4f, -34 + h * (1.0f + .9f * hash1(i + k * 9.f)), -103.2f), V3(.35f, .5f, .05f), hex(0)); l.emis = V3(1.5f, 1.0f, .4f); l.noShadow = true; o.push_back(l); } }
  // deck, kerb, edge beam
  Part d = box(V3(0, -.6f, 5.6f), V3(70, .6f, 9.6f), hex(0x5a5c6a), ASPHALT); o.push_back(d);
  o.push_back(box(V3(0, .08f, -1.0f), V3(70, .1f, 2.4f), hex(0xa09890), CONCRETE));
  for (int i = -7; i <= 7; i++) o.push_back(box(V3(i * 6.f, .02f, 4.4f), V3(1.6f, .02f, .14f), hex(0xf0d050)));
  V3 steel = hex(0xc03a20); o.push_back(box(V3(0, -.9f, -3.9f), V3(70, .75f, .55f), steel, METAL)); 
  for (int i = -12; i <= 12; i++) o.push_back(box(V3(i * 3.0f, -.9f, -4.48f), V3(.12f, .75f, .06f), steel * .6f, METAL));
  // railing: thin, so that people read through it
  for (int side = 0; side < 2; side++) { float z = side ? 14.6f : RZ; int n = side ? 8 : 15; float st = side ? 4.f : 2.2f;
    for (int i = -n; i <= n; i++) o.push_back(box(V3(i * st + 1.1f, 1.3f, z), V3(.07f, 1.3f, .07f), hex(0xe8dcc8), METAL)); o.push_back(box(V3(0, 2.6f, z), V3(44, .09f, .13f), hex(0xe8dcc8), METAL)); o.push_back(box(V3(0, 1.35f, z), V3(44, .05f, .06f), hex(0xe8dcc8), METAL)); }
  // towers and cables
  for (int s = -1; s <= 1; s += 2) { for (int z = 0; z < 2; z++) o.push_back(box(V3(s * 26.f, 8, z ? 15.6f : -5.2f), V3(1.3f, 42, .9f), steel, METAL)); o.push_back(box(V3(s * 26.f, 26, 5.2f), V3(1.1f, 1.4f, 10), steel, METAL)); o.push_back(box(V3(s * 26.f, 40, 5.2f), V3(1.1f, 1.4f, 10), steel, METAL)); }
  for (int z = 0; z < 2; z++) for (int i = -13; i < 13; i++) { auto cy = [](float x) { return 9 + x * x * .052f; }; float x0 = i * 2, x1 = x0 + 2, y0 = cy(x0), y1 = cy(x1), zz = z ? 15.6f : -5.2f; float a = std::atan2(y1 - y0, x1 - x0);
    o.push_back(P(V3(.5f * std::hypot(x1 - x0, y1 - y0) + .05f, .17f, .17f), .05f, TR(V3((x0 + x1) / 2, (y0 + y1) / 2, zz), rotZ(a)), steel, METAL)); if (i % 2 == 0 && (z || std::abs(i) > 4)) o.push_back(box(V3(x0, y0 / 2, zz), V3(.045f, y0 / 2, .045f), steel * .8f, METAL)); }
  // lamps on the far side and near posts
  for (int i = -1; i <= 1; i++) { V3 p(i * 13.f + 6.0f, 0, 13.6f); o.push_back(box(p + V3(0, 5, 0), V3(.1f, 5, .1f), hex(0x30303a), METAL)); Part b = box(p + V3(0, 10.1f, -.4f), V3(.35f, .16f, .5f), hex(0xffffff)); b.emis = past ? V3(.3f, .4f, .5f) : V3(2.4f, 1.9f, 1.2f); b.noShadow = true; o.push_back(b); }
  if (past) for (int i = 0; i < 120; i++) { float ph = std::fmod(hash1(i * 1.3f) + t * (1.6f + .5f * hash1(i * 4.f)), 1.f); V3 p((hash1(i * 2.3f) - .3f) * 13, 12 * (1 - ph) - 2, -9 + 11.f * hash1(i * 9.1f)); Part r = P(V3(.014f, .35f, .014f), .005f, T(p), hex(0xa0c0f0)); r.emis = V3(.25f, .3f, .42f); r.alpha = .55f; r.noShadow = true; o.push_back(r); }
  // light: the low sun from the river side, a violet sky, fill on the faces inside the railing
  S.hasSpot = true; S.spot.pos = V3(-26, 24, -34); S.spot.dir = norm(V3(1, 1, 2.5f) - S.spot.pos); S.spot.cosIn = std::cos(.42f); S.spot.cosOut = std::cos(.5f);
  if (!past) {
    S.spot.col = V3(1.9f, 1.0f, .5f) * 1.0f;
    S.points.push_back({V3(-5, 8, 3), V3(.75f, .55f, .9f) * 1.0f, .012f}); S.points.push_back({V3(9, 12, -8), V3(1.0f, .75f, .6f) * .55f, .003f}); S.points.push_back({V3(2, 5, -9), V3(1.1f, .6f, .4f) * .7f, .02f}); S.points.push_back({V3(0, 9, 13), V3(1.2f, .95f, .6f) * .45f, .02f});
    S.hemiSky = V3(.2f, .16f, .3f); S.hemiGround = V3(.12f, .06f, .06f); S.fogCol = V3(.42f, .17f, .2f); S.fogDen = .0035f; S.lift = V3(.012f, .006f, .02f); S.exposure = .82f;
  } else {
    S.spot.col = V3(.7f, .85f, 1.1f) * .9f; S.points.push_back({V3(7, 7, -5), V3(.6f, .75f, 1.0f) * .9f, .02f}); S.points.push_back({V3(-4, 7, 3), V3(.5f, .6f, .9f) * .8f, .02f});
    S.hemiSky = V3(.12f, .15f, .2f); S.hemiGround = V3(.05f, .06f, .08f); S.fogCol = V3(.1f, .13f, .17f); S.fogDen = .012f; S.lift = V3(.012f, .02f, .035f); S.grain = .055f; S.vignette = 1.0f; S.exposure = .85f;
  }
  S.beamDen = 0;
}

// a saver holds someone who leans out over the river
void rescue(Scene& S, float t, const Look& in, const char* nin, const Look& out, const char* nout, float lean, bool phoneOut, const std::string& txt) {
  Pose a, b; b.pos = LEDGE; b.yaw = 0; b.pitch = -lean - .03f * std::sin(t * 3.1f); b.armRp = -1.74f + lean; b.armRr = -.22f; b.armLp = .35f + .15f * std::sin(t * 5); b.armLr = .5f; b.headPitch = .35f; b.legRp = .15f;
  a.pos = HOLD + V3(0, 0, .04f * std::sin(t * 13)); a.yaw = PI; a.lean = -.06f + .3f * std::max(0.f, lean - .35f); a.armLp = -1.62f; a.armRp = -1.62f; a.armLr = -.35f; a.armRr = -.45f; a.legLp = -.45f; a.legRp = .35f; a.headPitch = .02f;
  if (phoneOut) { b.armLp = -1.0f; b.armLr = .35f; }
  put(S, nin, in, a); Built k = put(S, nout, out, b);
  if (phoneOut) { V3 h = k.handL * V3(0, -.15f, .75f); phone(S, h, V3(-1.2f, 5.4f, -1.4f), txt, "", hex(0x20202a)); BUILT["jphone"].headPos = h; }
}

Scene build(float t) {
  Scene S; g_time = t;
  if (t >= PAST && t < TWIN) {   // LAST WEEK: Jake is the one who saves
    bridge(S, t, true); Look J = jakeL, W = twinL; float k = prog(t, PAST, TWIN);
    J.face.eyeScale = 1.12f; J.face.browAngle = .5f; J.face.lidBot = .1f; J.face.mouthOpen = .4f; J.face.mouthCurve = -.5f; W.face.eyeScale = 1.2f; W.face.browAngle = 1; W.face.mouthOpen = .3f; W.face.mouthCurve = -.7f;
    rescue(S, t, J, "jake", W, "twin", .52f - .3f * smooth(k), false, ""); return S;
  }
  bridge(S, t, false);
  Look N = noahL, J = jakeL, W = twinL; blinkFace(N.face, t, 3); blinkFace(J.face, t, 5); blinkFace(W.face, t, 8);
  std::string jt = mmss(30 - t * 30 / ZERO);
  // ---------------- JAKE
  N.face.mouthOpen = talk("L2", t); J.face.mouthOpen = talk("L1 L3", t) * .9f; J.face.mouthCurve = -.65f; J.face.browAngle = .8f; J.face.browRaise = .4f;
  if (t < GRAB) {
    Pose p; p.pos = LEDGE + V3(.03f * std::sin(t * 2.3f), 0, 0); p.yaw = PI; p.armRp = -1.2f + .02f * std::sin(t * 9); p.armRr = -.45f; p.armLp = .75f; p.armLr = .15f; p.headPitch = .42f + .04f * std::sin(t * 1.7f); p.lean = .04f + .04f * prog(t, 3.6f, GRAB);
    J.face.eyeScale = 1.1f; J.face.gazeY = -.6f; J.face.tremble = .6f; Built b = put(S, "jake", J, p);
    V3 h = b.handR * V3(-.05f, -.1f, .85f); BUILT["jphone"].headPos = h; phone(S, h, t < OUTSIDE ? h + V3(.2f, 1.2f, 1.15f) : b.headPos, jt, "", hex(0x20202a));
  } else if (t < PULL) {
    J.face.eyeScale = 1.22f; J.face.tremble = .8f; J.face.browAngle = 1; N.face.browAngle = -.5f; N.face.lidBot = .15f; N.face.eyeScale = 1.08f; N.face.mouthCurve = -.7f; if (!speaking("L2", t)) N.face.mouthOpen = .18f;
    float ln = kf(t, {{GRAB, .1f}, {GRAB + .3f, .62f}, {6.0f, .5f}, {9.6f, .56f}, {PULL, .45f}});
    rescue(S, t, N, "noah", J, "jake", ln, t > 6.2f && t < 9.7f, jt);
  } else {
    float k = smooth(prog(t, PULL, LAND)); Pose p; p.pos = mix3(LEDGE, SAFE, k); p.pos.y = 3.0f * std::sin(k * PI); p.pitch = mixf(-.45f, 0, clampf(k * 1.6f)); p.yaw = .15f * k;
    float tk = std::sin(k * PI); p.legLp = -1.1f * tk; p.legRp = -.7f * tk; p.armRp = mixf(-1.8f, -.2f, k); p.armLp = -1.0f * tk - .1f; p.lean = .5f * tk + .12f * k + .03f * std::sin(t * 2.6f);
    float ph = kf(t, {{12.9f, 0}, {13.4f, 1}, {BUZZ + .6f, 1}, {16.4f, 0}}), look = prog(t, 23.3f, 23.8f);
    p.armLp = mixf(p.armLp, -1.15f, ph); p.armLr = -.35f * ph; p.headPitch = .3f * ph + .12f * (1 - ph); 
    p.yaw = mixf(p.yaw, .5f, look); p.headYaw = (.28f - .4f * smooth(prog(t, 24.0f, 24.5f))) * look; p.headPitch = mixf(p.headPitch, .05f, look);
    if (t > TWIN) { p.yaw = .2f; p.headYaw = .1f; p.headPitch = .15f; }
    J.face.browAngle = .9f; J.face.lidTop = std::max(J.face.lidTop, .3f); J.face.gazeY = -.4f * (1 - look); J.face.gazeX = .3f * look; if (t < LAND) J.face.eyeScale = 1.2f;
    Built b = put(S, "jake", J, p); V3 h = b.handL * V3(.05f, -.1f, .75f); BUILT["jphone"].headPos = h; if (ph > .3f) phone(S, h, b.headPos, t < ZERO + .3f ? jt : "--:--", "", hex(0x20202a), 1, t >= ZERO + .3f);
  }
  // ---------------- NOAH
  if (t < GRAB) {
    float k = prog(t, RUN - .15f, GRAB - .05f); if (t >= RUN - .15f) { V3 a(14.5f, 0, 5.0f), b(5.0f, 0, 2.2f); Pose p; p.pos = k < .6f ? mix3(a, b, k / .6f) : mix3(b, HOLD, (k - .6f) / .4f); p.yaw = k < .6f ? yawTo(a, b) : yawTo(b, HOLD);
      float s = std::sin(t * 17) * .95f; p.legLp = s; p.legRp = -s; p.armLp = -s * 1.1f; p.armRp = s * 1.1f; p.lean = .22f; p.pos.y = .18f * std::fabs(std::cos(t * 17)); N.face.eyeScale = 1.1f; N.face.browAngle = .5f; N.face.mouthOpen = .4f; N.face.mouthCurve = -.5f; put(S, "noah", N, p); }
  } else if (t >= PULL) {
    float k = smooth(prog(t, PULL, LAND)); Pose p; p.pos = mix3(HOLD, NOAH1, k); p.yaw = mixf(PI, PI + .9f, k); p.armLp = p.armRp = mixf(-1.62f, -1.0f, k); p.armLr = p.armRr = -.4f; p.lean = mixf(-.08f, -.3f, std::sin(k * PI)); p.legLp = -.4f * (1 - k); p.legRp = .4f * (1 - k);
    float turn = prog(t, 12.05f, 12.6f), ph = kf(t, {{15.45f, 0}, {15.95f, 1}, {18.0f, 1}, {18.5f, .55f}, {28.2f, .55f}, {30.6f, .55f}, {30.85f, 1}});
    if (t > 12.0f) { p.yaw = mixf(PI + .9f, 2 * PI + .1f, smooth(turn)); p.armLp = -.1f - .06f * std::sin(t * 2.2f); p.armRp = mixf(-.12f, -1.2f, ph); p.armRr = -.3f * ph; p.armLr = 0; p.lean = .06f + .035f * std::sin(t * 3.0f); }
    float dig = kf(t, {{BUZZ + .1f, 0}, {15.25f, 1}, {15.5f, 0}}); p.armRp += .25f * dig; p.armRr += -.1f * dig;
    p.headPitch = kf(t, {{12.0f, .1f}, {BUZZ, .05f}, {15.2f, .4f}, {18.0f, .36f}, {18.5f, 0}, {30.7f, .1f}, {31.0f, .4f}}); p.headYaw = kf(t, {{BUZZ, .0f}, {15.2f, .35f}, {15.8f, .1f}, {19.8f, 0}, {20.2f, -.25f}, {20.8f, .25f}, {22.6f, .1f}, {23.3f, -.55f}, {25, -.55f}, {27, 0}});
    N.face.browAngle = kf(t, {{12.2f, .2f}, {15.1f, .1f}, {NEWC, .6f}, {20, .9f}}); N.face.browRaise = kf(t, {{15.0f, 0}, {15.3f, .4f}, {20, .7f}}); N.face.eyeScale = kf(t, {{12.1f, 1}, {16.0f, 1.05f}, {18.4f, 1.12f}, {20, 1.25f}, {32, 1.3f}}); N.face.mouthCurve = -.55f; N.face.mouthOpen = t > 12 ? kf(t, {{12, .25f}, {14, .1f}, {19.8f, .05f}, {20.2f, .25f}, {32, .3f}}) : .4f; N.face.tremble = prog(t, 19.8f, 21.0f) * .8f; N.face.gazeY = -.5f * prog(t, 15.1f, 15.4f) * (1 - prog(t, 18.0f, 18.4f));
    if (t < 12.0f) N.face.browAngle = -.5f;
    float go = smooth(prog(t, RAIL - .1f, RAIL + .75f));
    if (go > 0) { p.pos = mix3(NOAH1, NOAH2, go); p.yaw = mixf(2 * PI + .1f, 3 * PI, go); float s = std::sin(t * 10) * .35f * (go < 1); p.legLp = s; p.legRp = -s; p.armLp = mixf(p.armLp, -1.05f, prog(t, 29.1f, 29.6f)); p.headPitch = mixf(p.headPitch, t < 30.7f ? .22f : .4f, go); N.face.gazeY = -.55f * go; }
    Built b = put(S, "noah", N, p); V3 h = b.handR * V3(-.05f, -.1f, .75f); BUILT["nphone"].headPos = h;
    float left = t < 20 ? 60 - std::max(0.f, t - 16.75f) * 1.55f : 9 - std::max(0.f, t - 31.2f) * 1.6f;
    if (ph > .4f) phone(S, h, b.headPos, t < NEWC + .12f ? "" : mmss(left), "YOUR TURN", hex(0xe8e8ee), t < NEWC + .3f ? 1.6f : 1);
  }
  // ---------------- the crowd: they watch, they clap, and then they wait
  bool clap = t > LAND + .05f && t < HUSH; V3 noahAt = t < RAIL ? NOAH1 : NOAH2, first = t < LAND ? LEDGE : V3(0, 0, -.4f);
  if (t >= OUTSIDE && !(t >= NEWC && t < STILL)) for (int i = 0; i < 10; i++) {
    bool tw = i == 9; Look C = tw ? twinL : crowdL[i]; Pose p; p.pos = tw ? TWINP : CROWD[i]; p.scale = tw ? 1.f : .95f + .08f * hash1(i * 3.3f); p.yaw = yawTo(p.pos, first); p.lean = .015f * std::sin(t * 1.3f + i);
    float turn = smooth(prog(t, HUSH + .05f * i * .5f, HUSH + .35f + .05f * i * .5f)); p.yaw = mixf(p.yaw, yawTo(p.pos, noahAt), turn);
    p.armLp = -.05f; p.armRp = -.08f; if (clap) { float c = std::fabs(std::sin(t * 9.5f + i * 1.7f)); p.armLp = p.armRp = -1.35f; p.armLr = p.armRr = -.45f - .3f * c; p.headPitch = .04f * std::sin(t * 9.5f + i); } else if (t < HUSH) p.headYaw = .04f * std::sin(t * .9f + i);
    if (i == 2) { p.lean += .1f; C.face.tremble = .2f; }
    C.face.mouthCurve = t > HUSH ? -.3f : -.15f; C.face.browAngle = t > HUSH ? -.12f : .15f; C.face.lidTop = t > HUSH ? .16f : .1f; C.face.eyeScale = t > HUSH ? 1.05f : 1; if (t < HUSH) blinkFace(C.face, t, 20 + i);   // after the silence nobody even blinks
    if (tw) { p.armRp = clap ? p.armRp : kf(t, {{TWIN, -.75f}, {TWIN + .8f, -1.12f}}); p.armRr = clap ? p.armRr : -.6f; C.face.lidTop = t > HUSH ? .3f : C.face.lidTop; C.face.mouthCurve = -.05f; C.face.browAngle = .1f; p.headPitch = clap ? p.headPitch : 0; }
    char nm[8]; snprintf(nm, 8, tw ? "tw" : "c%d", i); Built b = put(S, nm, C, p);
    if (tw && !clap && t > HUSH) phone(S, b.handR * V3(0, -.1f, .75f) - V3(0, t > TWIN ? .25f : 0.f, 0), t > 27.0f ? V3(1.5f, 4.9f, 1.4f) : V3(-.5f, 4.8f, -1.5f), t > TWIN ? "--:--" : "", "", hex(0x20202a), 1, true);
  }
  return S;
}
