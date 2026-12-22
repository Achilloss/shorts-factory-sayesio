// EP 7 — THE PERFECT MURDER. A man confesses to tomorrow's murder; the detective who sends him home is the one who does it.
#include "meta.hpp"
#include "lines.hpp"
#include "../episode.hpp"

// ---------------------------------------------------------------- places: station x=0, kitchen x=40, car x=80, cell x=120
const V3 KI(40, 0, 0), CAR(80, 0, 0), CE(120, 0, 0);
const V3 DET0(0, 0, -4.4f), MAN0(0, 0, 0.9f), DESK(0, 0, -2.1f), DOOR(1.7f, 0, -8.0f);
const V3 WIFE1(39.1f, 0, -3.0f), KILL(40.0f, 0, 2.6f), DOWN(40.9f, 0.5f, 1.6f);
const V3 BUNK(119.1f, 0, -2.6f), VISIT(120.45f, 0, 2.9f); const float BARZ = 1.4f;
// story beats
const float SEE1 = 5.5f, BACK1 = 6.95f, SEE2 = 8.0f, BACK2 = 10.45f, NIGHT = 14.5f, JAIL = 17.7f, RAIN = 21.1f, PEEL = 22.7f, CELL2 = 25.7f, DREAM = 29.1f, AWAKE = 30.4f, NEXT = 35.0f, OPEN = 38.0f;
enum { BLOODY = 7 };
Look manL, detL, wifeL, copL, darkL;

// ---------------------------------------------------------------- props
void knife(std::vector<Part>& o, const Xf& k, float blood = 0) {   // +y = blade direction
  o.push_back(P(V3(.1f, .3f, .08f), .03f, k, hex(0x6a3a1a), WOOD));
  Part b = P(V3(.13f, .8f, .025f), .015f, k * T(V3(0, 1.08f, 0)), hex(0xd8e0e8), METAL); o.push_back(b);
  for (int i = 0; i < 8; i++) o.push_back(P(V3(.05f, .05f, .02f), .01f, k * TR(V3(.13f, .42f + i * .18f, 0), rotZ(.785f)), hex(0xc8d0d8), METAL));
  if (blood > 0) { Part r = P(V3(.135f, .42f, .03f), .015f, k * T(V3(0, 1.45f, 0)), hex(0x8a0a10)); r.spec = .8f; o.push_back(r); }
}
// a framed photograph: small relief busts of real characters inside a frame. local +z faces the viewer
void photo(Scene& S, const Xf& at, float hw, float hh, std::vector<std::pair<Look, float>> who) {
  auto& o = S.parts;
  o.push_back(P(V3(hw + .1f, hh + .1f, .05f), .03f, at * T(V3(0, 0, -.06f)), hex(0xc89a3a), METAL));
  Part bg = P(V3(hw, hh, .02f), .01f, at, hex(0x8ac8e8)); bg.emis = hex(0x6ab0d8) * 0.12f; o.push_back(bg);
  Part gr = P(V3(hw, hh * .3f, .021f), .01f, at * T(V3(0, -hh * .7f, .002f)), hex(0xe8c878)); o.push_back(gr);
  float s = hh * 2 / 4.5f; M3 m = at.m; m.c0 = m.c0 * s; m.c1 = m.c1 * s; m.c2 = m.c2 * (s * .3f);
  Xf F = TR(at * V3(0, -hh - 2.05f * s, .05f), m);
  for (auto& w : who) { size_t i0 = S.parts.size(); Pose p; p.pos = V3(w.second, 0, 0); put(S, "_photo", w.first, p);
    S.parts.erase(S.parts.begin() + i0, S.parts.begin() + i0 + 2);   // no legs in the picture
    for (size_t i = i0; i < S.parts.size(); i++) { S.parts[i].xf = F * S.parts[i].xf; S.parts[i].noShadow = true; S.parts[i].emis = S.parts[i].col * 0.12f; } }
}
void watch(std::vector<Part>& o, const Xf& hand, const char* txt) {   // on the wrist, readable for the wearer
  o.push_back(P(V3(.54f, .16f, .54f), .05f, hand * T(V3(0, .52f, 0)), hex(0xd8a830), METAL));
  o.push_back(P(V3(.42f, .27f, .05f), .04f, hand * T(V3(0, .52f, .55f)), hex(0xe0b038), METAL));
  Part s = sign(V3(), V3(.35f, .2f, .02f), 0, hex(0x061008), hex(0x60ffb0), txt, true, hex(0x04140c)); s.xf = hand * TR(V3(0, .52f, .6f), rotZ(PI)); o.push_back(s);
}

void setup() {
  g_epMat = [](const Scene& S, const Part& pt, const GB& g, V3& c, V3& emis, float& spec, float& shin, V3& n) {
    if (pt.tag != BLOODY) return false;
    if (pt.kind == LIMB && g.l.y > -1 + 2 * pt.skinFrac) return false;
    emis = V3(); c = hex(0x1a1a1e); spec = .5f; shin = 30;
    V3 l = g.l; float q = vnoise(l.x * 2.2f + 3.1f, l.z * 2.2f + l.y * 5.f + 1.7f) * .65f + vnoise(l.x * 6 + 9, l.z * 6 + l.y * 14) * .35f;
    float b = sstep(.535f, .58f, q); c = mix3(c, hex(0xc00c18), b); spec = mixf(.25f, .45f, b); shin = mixf(24, 50, b); return true;
  };
  // MR. HALE: gaunt, grey curls, big moustache, mustard coat over a dark red shirt
  manL.face.skin = hex(0xe6b48c); manL.face.stubble = true; manL.face.iris = hex(0x4a7a8a); manL.hairStyle = H_SPIKY; manL.hair = hex(0x7a6e62); manL.beard = B_MOUSTACHE; manL.beardCol = hex(0x7a6e62);
  manL.top = hex(0xd89a20); manL.top2 = hex(0x8a1a24); manL.pattern = 5; manL.legs = hex(0x4a3424); manL.shoes = hex(0x2a1a10); manL.face.brow = hex(0x5a5048);
  // DETECTIVE: deep brown skin, buzz cut, goatee, navy suit, white shirt, teal tie, gold watch
  detL.face.skin = hex(0x8a5430); detL.hairStyle = H_BUZZ; detL.hair = hex(0x14100e); detL.beard = B_GOATEE; detL.beardCol = hex(0x14100e); detL.face.brow = hex(0x140e0a);
  detL.top = hex(0x1e3060); detL.top2 = hex(0xf0f0f0); detL.pattern = 4; detL.legs = hex(0x1a2848); detL.shoes = hex(0x0c0c0c);
  // MRS. HALE: long copper hair, green flower, magenta dress
  wifeL.face.skin = hex(0xf6d0b4); wifeL.face.female = true; wifeL.face.lipCol = hex(0xd02a50); wifeL.hairStyle = H_LONG; wifeL.hair = hex(0xb8481a); wifeL.hat = HAT_BAND; wifeL.hatCol = hex(0x30c080);
  wifeL.top = hex(0xd02a8a); wifeL.top2 = hex(0x8a1460); wifeL.pattern = 7; wifeL.legs = hex(0x8a1460); wifeL.shoes = hex(0xf0e0d0);
  // OFFICER: tan skin, red moustache, light blue uniform, cap
  copL.face.skin = hex(0xf0b890); copL.beard = B_MOUSTACHE; copL.beardCol = hex(0xa84818); copL.hat = HAT_CAP; copL.hatCol = hex(0x16203a); copL.hatCol2 = hex(0x0a0e1a);
  copL.top = hex(0x5a8ac8); copL.pattern = 8; copL.legs = hex(0x16203a); copL.shoes = hex(0x0a0a0a);
  darkL.face.skin = hex(0x020202); darkL.top = darkL.top2 = darkL.legs = darkL.shoes = hex(0x020202); darkL.stud = false; darkL.hat = HAT_FEDORA; darkL.hatCol = darkL.hatCol2 = hex(0x020202);

  auto B = [](const char* n) { return BUILT[n]; };
  // ---- HOOK: the picture in his head
  shot(0, 1.0f, [=](float t) { float p = prog(t, 0, 1.0f); return lookCam(KILL + lerpV(V3(-0.15f, 5.4f, 1.6f), V3(-0.4f, 5.25f, 1.0f), p), V3(39.3f, 4.0f, -2.8f), 62); });
  // wrists held out to be cuffed; he confesses (L1)
  shot(1.0f, 2.5f, [=](float t) { float p = std::pow(prog(t, 1.0f, 2.5f), 0.7f);
    return lookCam(lerpV(V3(0.5f, 3.75f, -3.3f), V3(1.0f, 5.0f, -5.0f), p), lerpV(V3(0, 3.9f, 0.6f), V3(0, 3.7f, 0.9f), p), 58); });
  // L2
  shot(2.5f, 3.5f, [=](float t) { float p = prog(t, 2.5f, 3.5f); return lookCam(V3(-1.0f, 4.7f, mixf(-0.6f, -0.9f, p)), V3(0.35f, 4.45f, -4.4f), 52); });
  // L3 "Tomorrow night."
  shot(3.5f, SEE1, [=](float t) { Built e = B("man"); return faceCam(e, mixf(4.4f, 3.8f, prog(t, 3.5f, SEE1)), 1.1f, 0.5f, 50, 0.7f); });
  // "Eleven fifty-seven." what he saw: the kitchen
  shot(SEE1, BACK1, [=](float t) { float p = prog(t, SEE1, BACK1); return lookCam(KI + lerpV(V3(2.6f, 5.6f, 4.6f), V3(2.1f, 5.4f, 3.8f), p), KI + V3(-0.6f, 4.3f, -4.0f), 58); });
  // his desk: the picture frame between them
  shot(BACK1, SEE2, [=](float t) { float p = prog(t, BACK1, SEE2); return lookCam(lerpV(V3(-2.15f, 5.0f, -5.4f), V3(-2.05f, 4.9f, -5.0f), p), V3(-1.3f, 3.75f, -0.6f), 56); });
  // "...with the bread knife." through the eyes of whoever does it
  shot(SEE2, BACK2, [=](float t) { float p = prog(t, SEE2, BACK2); return lookCam(KILL + lerpV(V3(-0.25f, 5.3f, 1.3f), V3(-0.45f, 5.2f, 0.7f), p), lerpV(V3(39.35f, 3.9f, -2.6f), V3(39.25f, 4.1f, -3.0f), p), 62); });
  // L4 the detective waves it away
  shot(BACK2, 12.4f, [=](float t) { float p = prog(t, BACK2, 12.4f); return lookCam(lerpV(V3(1.3f, 5.0f, 0.4f), V3(1.1f, 4.9f, 0.0f), p), V3(-0.1f, 4.1f, -4.0f), 56); });
  // wide: he turns and goes
  shot(12.4f, NIGHT, [=](float t) { float p = prog(t, 12.4f, NIGHT); return lookCam(lerpV(V3(6.2f, 7.8f, 6.2f), V3(5.8f, 7.5f, 5.8f), p), V3(-1.0f, 2.7f, -1.5f), 62); });
  // ---- THE NEXT NIGHT
  shot(NIGHT, 16.3f, [=](float t) { float p = prog(t, NIGHT, 16.3f); return lookCam(KI + lerpV(V3(3.9f, 7.6f, 5.4f), V3(3.4f, 7.2f, 5.0f), p), KI + V3(-0.5f, 2.9f, -1.9f), 66); });
  // the detective looks up: 11:57, just as he was told
  shot(16.3f, JAIL, [=](float t) { float p = prog(t, 16.3f, JAIL); return lookCam(KI + lerpV(V3(-2.3f, 3.4f, 3.9f), V3(-2.4f, 3.7f, 3.2f), p), KI + V3(-2.1f, 5.0f, -4.0f), 54); });
  // L5 behind bars
  shot(JAIL, RAIN, [=](float t) { float p = prog(t, JAIL, RAIN); return lookCam(CE + lerpV(V3(1.0f, 4.9f, 6.0f), V3(0.6f, 4.7f, 5.2f), p), CE + V3(0, 3.9f, 0.4f), 56); });
  // ---- THE CAR
  shot(RAIN, 22.5f, [=](float t) { float p = prog(t, RAIN, 22.5f); return lookCam(CAR + lerpV(V3(1.9f, 6.3f, 10.0f), V3(1.5f, 6.0f, 8.8f), p), CAR + V3(0, 4.0f, 0), 50); });
  // the gloves
  shot(22.5f, 24.5f, [=](float t) { float p = prog(t, 22.5f, 24.5f); return lookCam(CAR + lerpV(V3(0.8f, 5.9f, 6.9f), V3(0.5f, 5.6f, 5.9f), p), CAR + V3(0, 4.15f, 0.9f), 42); });
  // nothing in his face
  shot(24.5f, CELL2, [=](float t) { Built c = B("det"); return faceCam(c, mixf(3.3f, 2.8f, prog(t, 24.5f, CELL2)), -0.6f, 0.1f, 44, 0.35f); });
  // ---- THE CELL. L6
  shot(CELL2, 27.15f, [=](float t) { float p = prog(t, CELL2, 27.15f); return lookCam(CE + lerpV(V3(-3.7f, 5.3f, -5.4f), V3(-3.4f, 5.2f, -5.1f), p), CE + V3(-0.1f, 4.0f, 1.4f), 54); });
  // L7
  shot(27.15f, DREAM, [=](float t) { Built e = B("man"); return faceCam(e, mixf(4.4f, 3.7f, prog(t, 27.15f, DREAM)), 0.9f, 0.2f, 48, 0.6f); });
  // the dream, seen from the front this time: it is him
  shot(DREAM, AWAKE, [=](float t) { float p = prog(t, DREAM, AWAKE); return lookCam(KI + lerpV(V3(0.3f, 3.6f, -4.0f), V3(0.2f, 3.7f, -3.0f), p), KILL + V3(-0.8f, 4.55f, 0), 56); });
  shot(AWAKE, 31.0f, [=](float t) { Built c = B("det"); return faceCam(c, mixf(3.7f, 3.4f, prog(t, AWAKE, 31.0f)), 0.0f, 0.0f, 46, 0.35f); });
  // L8 "I saw the next one too."
  shot(31.0f, 33.25f, [=](float t) { Built e = B("man"); return faceCam(e, mixf(3.8f, 2.8f, prog(t, 31.0f, 33.25f)), -0.6f, 0.05f, 46, 0.4f); });
  // "Yours."
  shot(33.25f, NEXT, [=](float t) { Built c = B("det"); return faceCam(c, mixf(4.0f, 2.9f, prog(t, 33.25f, NEXT)), 0.0f, 0.0f, 46, 0.35f); });
  // ---- TOMORROW NIGHT: alone at his desk
  shot(NEXT, 36.75f, [=](float t) { float p = prog(t, NEXT, 36.75f); return lookCam(lerpV(V3(-1.2f, 6.2f, 5.4f), V3(-1.0f, 5.9f, 4.4f), p), V3(0.6f, 4.3f, -5.0f), 58); });
  // his watch
  shot(36.75f, 37.8f, [=](float t) { Built c = B("det"); V3 w = c.handR * V3(0, .52f, .5f); float p = prog(t, 36.75f, 37.8f); return lookCam(w + V3(0.15f, mixf(1.7f, 1.45f, p), -0.75f), w + V3(0, 0, 0.05f), 48); });
  // the door behind him
  shot(37.8f, END, [=](float t) { float p = prog(t, 37.8f, 40.2f); return lookCam(lerpV(V3(1.55f, 5.5f, 1.0f), V3(1.6f, 5.3f, 0.3f), p), lerpV(V3(0.85f, 4.75f, -5.0f), V3(0.95f, 4.7f, -5.4f), p), 58); });
}

// ---------------------------------------------------------------- sets
void station(Scene& S, float t) {
  bool night = t >= NEXT; auto& o = S.parts;
  RoomOpt R; R.floorKind = TILE; R.floor = hex(0x5a6a72); R.wallKind = PLASTER; R.wallA = hex(0x4e7268); R.ceil = hex(0x2a3230); R.door = 0; R.doorOff = DOOR.x;
  addRoom(o, V3(), 7, 8, 9.6f, R);
  for (auto& p : o) if (p.kind == TILE) p.col2 = hex(0x42525a), p.pattern = 1;
  // door leaf (hinged on its right side), the dark corridor behind it
  float a = night ? 1.5f * smooth(prog(t, OPEN, OPEN + 1.7f)) : 0;
  Xf hinge = TR(DOOR + V3(1.45f, 0, -.05f), rotY(-a));
  o.push_back(P(V3(1.45f, 3.45f, .08f), .03f, hinge * T(V3(-1.45f, 3.45f, 0)), hex(0x6a4a2a), WOOD));
  Part pane = P(V3(.9f, 1.0f, .09f), .02f, hinge * T(V3(-1.45f, 5.0f, 0)), hex(0x9ab8b0)); pane.emis = night ? hex(0x1a0604) : hex(0x5a7a70) * .3f; o.push_back(pane);
  o.push_back(P(V3(.12f, .12f, .16f), .06f, hinge * T(V3(-2.6f, 3.3f, 0)), hex(0xd0a040), METAL));
  if (night) {
    Part glow = box(DOOR + V3(0, 3.5f, -5.0f), V3(3, 3.6f, .1f), hex(0x100000)); glow.emis = V3(.75f, .05f, .02f) * prog(t, OPEN, OPEN + .8f); glow.noShadow = true; o.push_back(glow);
    for (int s = -1; s <= 1; s += 2) o.push_back(box(DOOR + V3(s * 1.9f, 3.5f, -2.7f), V3(.2f, 3.6f, 2.4f), hex(0x2a1010)));
    o.push_back(box(DOOR + V3(0, -.1f, -2.7f), V3(2, .1f, 2.4f), hex(0x2a1010)));
  }
  // clock over the door, the precinct sign
  o.push_back(sign(DOOR + V3(0, 8.05f, .14f), V3(1.15f, .5f, .08f), 0, hex(0x100404), hex(0xff5030), night ? (t < 39.0f ? "11:56" : "11:57") : "10:40", true, hex(0x1a0403)));
  o.push_back(sign(V3(-3.6f, 6.6f, -7.95f), V3(2.0f, .8f, .06f), 0, hex(0xe8e4d8), hex(0x16285a), "POLICE|HOMICIDE UNIT"));
  o.push_back(box(V3(-5.6f, 2.2f, -7.1f), V3(1.1f, 2.2f, .8f), hex(0x7a8a90), METAL)); o.push_back(box(V3(-3.2f, 2.2f, -7.1f), V3(1.1f, 2.2f, .8f), hex(0x7a8a90), METAL));
  for (int c = 0; c < 2; c++) for (int k = 0; k < 3; k++) { o.push_back(box(V3(-5.6f + c * 2.4f, .85f + k * 1.4f, -6.28f), V3(.95f, .58f, .04f), hex(0x8a9aa0), METAL)); o.push_back(box(V3(-5.6f + c * 2.4f, .95f + k * 1.4f, -6.2f), V3(.25f, .05f, .05f), hex(0x202428))); }
  // exit door on the left wall
  o.push_back(box(V3(-6.95f, 3.4f, 1.4f), V3(.1f, 3.4f, 1.5f), hex(0x6a4a2a), WOOD)); o.push_back(sign(V3(-6.9f, 7.4f, 1.4f), V3(.9f, .32f, .05f), PI / 2, hex(0x0a3018), hex(0x80ffa0), "EXIT", true, hex(0x083a1a)));
  // desk, chair, lamp, files
  o.push_back(box(DESK + V3(0, 2.72f, 0), V3(2.9f, .13f, 1.15f), hex(0x7a4824), WOOD)); for (int s = -1; s <= 1; s += 2) o.push_back(box(DESK + V3(s * 2.3f, 1.3f, 0), V3(.5f, 1.3f, 1.0f), hex(0x643a1c), WOOD));
  o.push_back(box(DESK + V3(0, 1.6f, .95f), V3(1.9f, 1.0f, .06f), hex(0x5a3418), WOOD));
  o.push_back(box(DET0 + V3(0, 1.3f, -.1f), V3(1.0f, .15f, .9f), hex(0x1c1c20))); o.push_back(box(DET0 + V3(0, 3.1f, -.95f), V3(1.0f, 1.3f, .12f), hex(0x1c1c20))); o.push_back(box(DET0 + V3(0, .6f, -.1f), V3(.15f, .6f, .15f), hex(0x303036), METAL));
  V3 L = DESK + V3(2.5f, 2.86f, -.25f); o.push_back(box(L, V3(.4f, .06f, .4f), hex(0x1a6a44))); o.push_back(box(L + V3(0, .7f, 0), V3(.05f, .7f, .05f), hex(0xc89a3a), METAL));
  Part sh = box(L + V3(-.1f, 1.45f, 0), V3(.6f, .22f, .35f), hex(0x1f8a58), PLAIN, .12f); sh.emis = V3(.03f, .22f, .1f); o.push_back(sh); Part bl = box(L + V3(-.1f, 1.22f, 0), V3(.5f, .03f, .28f), hex(0xffe0a0)); bl.emis = V3(2.0f, 1.5f, .8f); bl.noShadow = true; o.push_back(bl);
  for (int i = 0; i < 4; i++) o.push_back(boxR(DESK + V3(1.3f, 2.89f + i * .08f, .1f), V3(.5f, .035f, .65f), .08f * (i % 3) - .05f, hex(i % 2 ? 0xe0c070 : 0xd0a850)));
  // THE PHOTO: him and the wife of the man in front of him
  Look d = detL, w = wifeL; d.face.lidTop = .1f; w.face.lidTop = .1f; w.face.mouthCurve = 0;
  photo(S, TR(DESK + V3(-1.75f, 3.38f, -.15f), rotY(PI - .15f) * rotX(-.12f)), .62f, .46f, {{d, -1.0f}, {w, 1.05f}});
  // light
  S.hasSpot = true; S.spot.pos = V3(.5f, 9.4f, 1.5f); S.spot.dir = norm(V3(0, 1.5f, -1.6f) - S.spot.pos); S.spot.cosIn = std::cos(.6f); S.spot.cosOut = std::cos(1.0f);
  if (!night) {
    S.spot.col = V3(1.1f, 1.05f, .9f) * .85f;
    S.points.push_back({L + V3(-.3f, 1.0f, .3f), V3(1.7f, 1.15f, .55f) * 1.0f, .16f});
    S.points.push_back({V3(-2.5f, 6.5f, -4.8f), V3(.7f, .9f, 1.0f) * .75f, .05f}); S.points.push_back({V3(3, 6, 5), V3(.5f, .75f, .8f) * .6f, .03f});
    S.points.push_back({V3(-5, 6, 3), V3(.4f, .8f, .6f) * .5f, .05f});
    S.hemiSky = V3(.09f, .11f, .11f); S.hemiGround = V3(.04f, .035f, .03f);
  } else {
    S.spot.col = V3(.3f, .42f, .7f) * .55f;
    S.points.push_back({L + V3(-.7f, 1.1f, .5f), V3(1.8f, 1.15f, .5f) * 1.35f, .12f}); S.points.push_back({V3(-3.5f, 6.5f, 1), V3(.25f, .4f, .8f) * .9f, .03f});
    S.points.push_back({DOOR + V3(-.1f, 5.5f, 1.2f), V3(1.4f, .16f, .06f) * 1.5f * prog(t, OPEN, OPEN + 1.2f), .06f});
    S.points.push_back({DOOR + V3(0, 7.3f, 1.2f), V3(.9f, .2f, .1f) * .5f, .2f});
    S.hemiSky = V3(.05f, .065f, .1f); S.hemiGround = V3(.02f, .02f, .03f);
  }
  S.fogDen = .004f; S.beamDen = .02f; S.exposure = .95f;
}
void kitchen(Scene& S, float t, bool vision) {
  auto& o = S.parts; bool rb = std::sin(t * 9) > 0; float pul = std::pow(std::fabs(std::sin(t * 9)), .6f);
  RoomOpt R; R.floorKind = TILE; R.floor = hex(0xe0d4b8); R.wallKind = PLASTER; R.wallA = hex(0xd8b060); R.ceil = hex(0x8a8070); R.window = 1; R.winOff = -1.0f; R.winW = 3.4f; R.winY0 = 3.4f; R.winY1 = 7;
  R.sky0 = vision ? hex(0x0a1a40) : rb ? hex(0xb01020) : hex(0x1030d0); R.sky1 = vision ? hex(0x2040a0) : R.sky0 * .4f;
  addRoom(o, KI, 6, 6.2f, 8.8f, R);
  for (auto& p : o) if (p.kind == TILE) p.col2 = hex(0x9a5a40), p.pattern = 1;
  o.push_back(box(KI + V3(-1.2f, 1.35f, -5.2f), V3(4.6f, 1.35f, .95f), hex(0x1f7a80))); o.push_back(box(KI + V3(-1.2f, 2.8f, -5.15f), V3(4.7f, .12f, 1.05f), hex(0xf0ece0)));
  for (int i = 0; i < 4; i++) { o.push_back(box(KI + V3(-4.6f + i * 2.25f, 1.4f, -4.23f), V3(1.0f, 1.1f, .04f), hex(0x2a929a))); o.push_back(box(KI + V3(-4.6f + i * 2.25f, 2.2f, -4.16f), V3(.3f, .05f, .05f), hex(0xe0c060), METAL)); }
  for (int s = 0; s < 2; s++) o.push_back(box(KI + V3(s ? 1.9f : -4.2f, 6.6f, -5.6f), V3(1.3f, 1.2f, .6f), hex(0x1f7a80)));
  o.push_back(box(KI + V3(4.7f, 3.4f, -5.1f), V3(1.15f, 3.4f, 1.05f), hex(0xf0f0f0), METAL, .12f)); o.push_back(box(KI + V3(3.75f, 3.8f, -4.0f), V3(.06f, .8f, .08f), hex(0x8a8a90), METAL));
  // the clock
  o.push_back(box(KI + V3(-1.1f, 6.7f, -6.1f), V3(1.45f, .78f, .1f), hex(0x3a1a10), WOOD));
  o.push_back(sign(KI + V3(-1.1f, 6.7f, -5.98f), V3(1.25f, .6f, .05f), 0, hex(0x100404), hex(0xff5030), "11:57", true, hex(0x200503)));
  // stove pot, bread on the board, knife block
  o.push_back(box(KI + V3(-1.0f, 3.0f, -4.8f), V3(.7f, .06f, .4f), hex(0xb07a40), WOOD)); o.push_back(box(KI + V3(-1.1f, 3.25f, -4.8f), V3(.5f, .2f, .22f), hex(0xc8843a), PLAIN, .16f));
  o.push_back(box(KI + V3(1.4f, 3.35f, -5.2f), V3(.35f, .45f, .3f), hex(0x6a3a1a), WOOD)); for (int i = 0; i < 3; i++) o.push_back(box(KI + V3(1.2f + i * .2f, 3.95f, -5.1f), V3(.05f, .2f, .05f), hex(0x141414)));
  Part pot = P(V3(.45f, .35f, .45f), .06f, T(KI + V3(-3.6f, 3.3f, -5.1f)), hex(0xc83020), METAL); pot.shape = 1; o.push_back(pot);
  if (vision) {
    S.hasSpot = true; S.spot.pos = KI + V3(5.5f, 7.5f, 3.4f); S.spot.dir = norm(KI + V3(-1.2f, 2.6f, -3.2f) - S.spot.pos); S.spot.col = V3(.55f, .8f, 1.5f) * 1.5f; S.spot.cosIn = std::cos(.4f); S.spot.cosOut = std::cos(.8f);
    S.points.push_back({KI + V3(-1.1f, 6.2f, -4.6f), V3(1.5f, .25f, .12f) * .9f, .1f}); S.points.push_back({KI + V3(-4, 6, 2), V3(.3f, .5f, 1.0f) * .8f, .04f}); S.points.push_back({KI + V3(1.5f, 5.5f, -.5f), V3(.4f, .6f, 1.0f) * .8f, .06f});
    S.hemiSky = V3(.06f, .09f, .17f); S.hemiGround = V3(.02f, .03f, .06f); S.fogCol = V3(.03f, .05f, .12f); S.fogDen = .02f; S.beamDen = .1f; S.lift = V3(.006f, .014f, .04f); S.grain = .055f; S.vignette = 1.0f; S.exposure = .95f;
  } else {
    S.hasSpot = true; S.spot.pos = KI + V3(-.5f, 8.7f, 1.0f); S.spot.dir = norm(V3(0, -1, -.12f)); S.spot.col = V3(1.2f, 1.1f, .85f) * .9f; S.spot.cosIn = std::cos(.75f); S.spot.cosOut = std::cos(1.15f);
    S.points.push_back({KI + V3(5.0f, 5.5f, 1.5f), (rb ? V3(2.2f, .15f, .2f) : V3(.2f, .4f, 2.6f)) * pul, .05f}); S.points.push_back({KI + V3(-4.5f, 5.5f, 4.0f), (rb ? V3(.3f, .4f, 1.6f) : V3(1.4f, .15f, .2f)) * pul * .6f, .06f});
    S.points.push_back({KI + V3(-1, 6, -2.5f), V3(.9f, .8f, .6f) * .5f, .06f});
    float fl = std::max({0.f, 1 - std::fabs(t - 15.34f) * 14, .8f - std::fabs(t - 16.12f) * 12}); if (fl > 0) S.points.push_back({KI + V3(3, 6, 3), V3(2.5f, 2.6f, 2.8f) * fl, .03f});
    S.hemiSky = V3(.1f, .1f, .12f); S.hemiGround = V3(.05f, .04f, .03f); S.fogDen = .004f; S.beamDen = 0; S.exposure = .85f;
  }
}
void car(Scene& S, float t) {
  auto& o = S.parts; V3 body = hex(0x1f4450);
  o.push_back(box(CAR + V3(0, -.2f, 0), V3(40, .2f, 40), hex(0x1a1e2a), ASPHALT));
  o.push_back(box(CAR + V3(0, 1.4f, .6f), V3(2.7f, .9f, 5.2f), body, METAL, .25f));                         // lower body
  o.push_back(box(CAR + V3(0, 2.45f, 4.0f), V3(2.55f, .3f, 1.9f), body, METAL, .2f));                        // hood
  for (int s = -1; s <= 1; s += 2) {
    Part hl = box(CAR + V3(s * 1.9f, 1.7f, 5.82f), V3(.5f, .3f, .08f), hex(0xfff0c0)); hl.emis = V3(2.0f, 1.7f, 1.1f); o.push_back(hl);
    o.push_back(P(V3(.11f, 1.75f, .11f), .05f, CAR.y == 0 ? TR(CAR + V3(s * 2.4f, 4.45f, 1.75f), rotX(-.22f)) : Xf(), body, METAL));
    o.push_back(box(CAR + V3(s * 2.55f, 2.5f, -.6f), V3(.12f, .5f, 2.6f), body, METAL)); o.push_back(box(CAR + V3(s * 2.45f, 4.4f, -2.8f), V3(.15f, 1.7f, .3f), body, METAL));
    Part w = P(V3(.95f, .35f, .95f), .1f, TR(CAR + V3(s * 2.7f, .95f, 3.6f), rotZ(PI / 2)), hex(0x101012)); w.shape = 1; o.push_back(w);
  }
  o.push_back(box(CAR + V3(0, 6.2f, -.7f), V3(2.55f, .15f, 2.3f), body, METAL, .12f));                      // roof
  o.push_back(box(CAR + V3(0, 1.9f, 6.0f), V3(1.0f, .18f, .04f), hex(0x202020))); o.push_back(sign(CAR + V3(0, 1.45f, 5.86f), V3(.75f, .22f, .04f), 0, hex(0xf0f0e8), hex(0x16285a), "HOM-12"));
  o.push_back(box(CAR + V3(0, 2.75f, 2.2f), V3(2.4f, .3f, .45f), hex(0x18181c)));                          // dashboard
  o.push_back(box(CAR + V3(0, 3.3f, -.95f), V3(1.1f, 1.7f, .25f), hex(0xb89060), PLAIN, .15f)); o.push_back(box(CAR + V3(0, 1.6f, 0), V3(2.2f, .1f, 1.2f), hex(0x8a6a44)));   // seat
  for (int k = 0; k < 14; k++) { float a = k * 2 * PI / 14; o.push_back(P(V3(.17f, .07f, .07f), .04f, CAR.x ? TR(CAR + V3(std::cos(a) * .68f, 2.95f + std::sin(a) * .5f, 1.62f - std::sin(a) * .25f), rotZ(a + PI / 2)) : Xf(), hex(0x0c0c0e))); }
  Part rw = box(CAR + V3(0, 4.7f, -3.05f), V3(2.2f, 1.2f, .05f), hex(0x0a1222)); rw.emis = hex(0x14264a) * .7f; o.push_back(rw);
  // the street: blurred lamps and shop lights far behind
  const uint32_t pal[] = {0xffa040, 0xff5060, 0x40c0ff, 0xffd070, 0x60ff90};
  for (int i = 0; i < 26; i++) { float x = (hash1(i * 3.1f) - .5f) * 26, y = 2 + hash1(i * 7.7f) * 9; float s = .2f + .3f * hash1(i * 1.9f); Part l = P(V3(s, s, .05f), .04f, T(CAR + V3(x, y, -15 - 5 * hash1(i * 5.f))), hex(0x000000)); l.emis = hex(pal[i % 5]) * 1.1f; l.noShadow = true; o.push_back(l); }
  for (int i = 0; i < 6; i++) o.push_back(box(CAR + V3(-14 + i * 5.6f, 5, -22), V3(2.7f, 5 + 4 * hash1(i * 2.7f), 1), hex(0x101626)));
  // rain
  for (int i = 0; i < 110; i++) { float ph = std::fmod(hash1(i * 1.3f) + t * (1.5f + .5f * hash1(i * 4.f)), 1.f); V3 p = CAR + V3((hash1(i * 2.3f) - .5f) * 13, 11 * (1 - ph), -4 + 12.f * hash1(i * 9.1f)); if (std::fabs(p.x - CAR.x) < 2.7f && p.z < 6 && p.z > -3.2f && p.y < 6.4f) continue;
    Part r = P(V3(.012f, .3f, .012f), .005f, T(p), hex(0xa0c0f0)); r.emis = V3(.25f, .33f, .5f); r.alpha = .55f; r.noShadow = true; o.push_back(r); }
  // light: a cold street lamp, a warm one passing, the dash
  S.hasSpot = true; S.spot.pos = CAR + V3(6, 12, 9); S.spot.dir = norm(CAR + V3(0, 3.4f, .5f) - S.spot.pos); S.spot.col = V3(1.5f, 1.1f, .65f) * 1.25f; S.spot.cosIn = std::cos(.35f); S.spot.cosOut = std::cos(.6f);
  S.points.push_back({CAR + V3(-.6f, 3.9f, 2.9f), V3(.55f, .95f, 1.4f) * (1.0f + .1f * std::sin(t * 3)), .12f}); S.points.push_back({CAR + V3(-5, 6, 6), V3(.4f, .6f, 1.3f) * .8f, .02f}); S.points.push_back({CAR + V3(1.6f, 5.6f, 1.2f), V3(1.3f, .8f, .4f) * .55f, .15f});
  S.hemiSky = V3(.08f, .1f, .17f); S.hemiGround = V3(.03f, .03f, .05f); S.fogCol = V3(.02f, .03f, .06f); S.fogDen = .012f; S.beamDen = .06f; S.exposure = 1.0f;
}
void cell(Scene& S, float t) {
  auto& o = S.parts;
  RoomOpt R; R.floorKind = CONCRETE; R.floor = hex(0x7a7a80); R.wallKind = BRICK; R.wallA = hex(0x4a6a78); R.wallB = hex(0x33474f); R.ceil = hex(0x20262a); R.window = 0; R.winOff = 2.6f; R.winW = 1.6f; R.winY0 = 5.6f; R.winY1 = 7.4f; R.sky0 = hex(0x2a4a90); R.sky1 = hex(0x4a70c0);
  addRoom(o, CE, 5, 6.4f, 8.6f, R);
  auto bar = [&](V3 c, float hy) { Part b = P(V3(.075f, hy, .075f), .02f, T(c), hex(0x9aa4ac), METAL); b.shape = 1; o.push_back(b); };
  for (int i = -5; i <= 5; i++) bar(CE + V3(i * .95f + .475f, 4.2f, BARZ), 4.2f);
  o.push_back(box(CE + V3(0, 2.7f, BARZ), V3(5, .1f, .11f), hex(0x88929a), METAL)); o.push_back(box(CE + V3(0, 7.2f, BARZ), V3(5, .1f, .11f), hex(0x88929a), METAL));
  for (int i = 0; i < 3; i++) bar(CE + V3(2.1f + i * .5f, 6.5f, -6.3f), .95f);
  o.push_back(box(CE + V3(-1.4f, 1.25f, -3.1f), V3(3.0f, .2f, 1.0f), hex(0x6a7278), METAL)); o.push_back(box(CE + V3(-1.4f, 1.5f, -3.1f), V3(2.9f, .1f, .95f), hex(0xc8b890), FABRIC));
  o.push_back(sign(CE + V3(-2.6f, 6.5f, -6.33f), V3(1.2f, .5f, .03f), 0, hex(0x4a6a78), hex(0x9ab0b8), "CELL 4"));
  Part bulb = box(CE + V3(-.4f, 8.1f, -1.2f), V3(.25f, .15f, .25f), hex(0xffe8b0)); bulb.emis = V3(2.6f, 2.0f, 1.1f); bulb.noShadow = true; o.push_back(bulb);
  float fk = std::sin(t * 31) * std::sin(t * 7.3f) > .7f ? .8f : 1.f;
  S.hasSpot = true; S.spot.pos = CE + V3(-.4f, 8.2f, -1.2f); S.spot.dir = V3(.03f, -1, .02f); S.spot.col = V3(1.5f, 1.15f, .65f) * 1.25f * fk; S.spot.cosIn = std::cos(.85f); S.spot.cosOut = std::cos(1.2f);
  S.points.push_back({CE + V3(1.5f, 6.6f, 5.4f), V3(.6f, .85f, 1.2f) * 1.1f, .05f}); S.points.push_back({CE + V3(-1.5f, 5.0f, .6f), V3(1.2f, .85f, .5f) * .8f, .1f}); S.points.push_back({CE + V3(2.6f, 6, -5), V3(.3f, .5f, 1.2f) * .9f, .06f});
  S.hemiSky = V3(.09f, .1f, .12f); S.hemiGround = V3(.04f, .035f, .03f); S.fogCol = V3(.02f, .025f, .03f); S.fogDen = .006f; S.beamDen = .05f; S.exposure = .95f;
}

// ---------------------------------------------------------------- people
void bloodyArms(Scene& S, size_t i0, bool l, bool r) { if (l) S.parts[i0 + 3].tag = BLOODY, S.parts[i0 + 3].skinFrac = .22f; if (r) S.parts[i0 + 4].tag = BLOODY, S.parts[i0 + 4].skinFrac = .22f; }
Built putDet(Scene& S, const Look& L, const Pose& p, const char* nm = "det") { size_t i0 = S.parts.size(); Built b = put(S, nm, L, p); S.parts[i0 + 2].textCol = hex(0x14988c); return b; }
Scene build(float t) {
  Scene S; g_time = t; Look M = manL, D = detL, W = wifeL; Pose mp, dp, wp;
  blinkFace(M.face, t, 3); blinkFace(D.face, t, 7);
  bool hook = t < 1.0f, vision = hook || (t >= SEE1 && t < BACK1) || (t >= SEE2 && t < BACK2) || (t >= DREAM && t < AWAKE);
  if (vision) {
    kitchen(S, t, true);
    wp.pos = WIFE1; wp.yaw = PI + .1f + .06f * std::sin(t * 1.3f); wp.armLp = -1.0f - .1f * std::sin(t * 7); wp.armRp = -1.1f + .12f * std::sin(t * 7); wp.headPitch = .25f; wp.headYaw = .12f * std::sin(t * 1.1f);
    if (t >= SEE2 && t < BACK2) { float k = prog(t, 9.4f, 10.1f); wp.headYaw = -.7f * k; wp.headPitch = .2f - .2f * k; }     // she begins to turn round
    if (t < DREAM) put(S, "wife", W, wp);
    if (t >= DREAM) S.points.push_back({KI + V3(-1.8f, 6.4f, .4f), V3(.9f, 1.2f, 1.8f) * .9f, .12f});
    if (t >= SEE2 || hook) {   // the one with the knife: gloves, a navy sleeve, a gold watch
      size_t i0 = S.parts.size(); D.gloves = true; dp.pos = KILL + V3(0, 0, t >= DREAM ? 0 : -.5f * prog(t, SEE2, BACK2)); dp.yaw = PI; bool pov = t < DREAM;
      float up = pov ? hook ? kf(t, {{0, -1.2f}, {.8f, -1.55f}}) : kf(t, {{SEE2, -.75f}, {SEE2 + .9f, -1.42f}, {BACK2, -1.55f}}) : -1.9f; dp.armRp = up; dp.armRr = pov ? -.45f : .1f; dp.armLp = -.2f;
      D.face.lidTop = .35f; D.face.lidBot = .08f; D.face.browAngle = -.45f; D.face.mouthCurve = -.35f; dp.headPitch = .12f;
      Built b = putDet(S, D, dp, "killer");
      watch(S.parts, b.handR, "11:57"); knife(S.parts, b.handR * TR(V3(0, .05f, .75f), rotX(PI / 2 - (pov ? .35f : .1f)) * rotY(pov ? 1.2f : .5f)));
      if (pov) S.parts.erase(S.parts.begin() + i0 + 5, S.parts.begin() + i0 + 5 + (S.parts.size() - (i0 + 5) - (3 + 2 + 8)));   // seen from inside: no head
    }
    return S;
  }
  if (t < NIGHT || t >= NEXT) {
    station(S, t); bool night = t >= NEXT;
    dp.pos = DET0; dp.sit = 1; dp.armLp = t > BACK1 && t < SEE2 ? -.55f : -1.05f; dp.armRp = -1.0f; dp.armLr = dp.armRr = -.25f; dp.lean = .04f;
    if (!night) {
      float wrist = kf(t, {{0, .85f}, {.5f, 1}, {10.9f, 1}, {11.6f, 0}}), go = prog(t, 12.6f, 14.6f);
      mp.pos = mix3(MAN0, V3(-5.6f, 0, 1.4f), smooth(go)); mp.yaw = go > 0 ? mixf(PI, PI * 1.5f, smooth(clampf(go * 3.5f))) : PI;
      mp.armLp = mp.armRp = -1.35f * wrist - .05f * std::sin(t * 1.9f); mp.armLr = mp.armRr = -.74f * wrist; mp.headPitch = kf(t, {{0, .22f}, {1.0f, 0}, {11.2f, .05f}, {11.8f, .4f}});
      mp.headYaw = .06f * std::sin(t * 1.4f); mp.lean = .06f + .015f * std::sin(t * 2.1f);
      if (go > 0 && go < 1) { float s = std::sin(t * 9) * .5f; mp.legLp = s; mp.legRp = -s; mp.armLp = -s * .5f; mp.armRp = s * .5f; }
      M.face.eyeScale = kf(t, {{3.5f, 1.05f}, {4.5f, 1.22f}, {10.4f, 1.15f}, {11.5f, 1.f}}); M.face.lidBot = .1f; M.face.browAngle = .85f; M.face.browRaise = .45f; M.face.mouthCurve = -.7f; M.face.tremble = .7f; M.face.mouthOpen = talk("L1 L3", t) * .85f;
      M.face.gazeY = t < 1 ? -.4f : 0; put(S, "man", M, mp);
      // the detective: bored, then the pen stops, then he waves it off
      float pt = kf(t, {{11.9f, 0}, {12.4f, 1}, {14.0f, 1}, {14.4f, .4f}}), wave = kf(t, {{10.6f, 0}, {10.9f, 1}, {11.8f, 1}, {12.1f, 0}});
      dp.armRp = -1.0f - .55f * std::max(pt, wave); dp.armRr = mixf(-.25f, .85f, pt) + wave * (.15f + .25f * std::sin(t * 10)); dp.headYaw = pt * .5f; dp.headPitch = kf(t, {{2.4f, .22f}, {2.65f, -.02f}, {10.4f, 0}, {13.6f, .02f}});
      D.face.lidTop = std::max(D.face.lidTop, .42f); D.face.browRaise = kf(t, {{2.4f, 0}, {2.7f, .7f}, {3.6f, .1f}, {10.6f, .5f}, {12.0f, 0}}); D.face.browAngle = -.25f; D.face.mouthCurve = -.25f; D.face.mouthOpen = talk("L2 L4", t) * .8f; D.face.gazeY = t < 2.6f ? -.8f : .1f;
      if (t >= 2.5f) { Built b = putDet(S, D, dp); watch(S.parts, b.handR, "22:40"); }
    } else {
      float lk = kf(t, {{36.1f, 0}, {36.6f, 1}, {37.8f, 1}, {38.2f, 0}}), fear = prog(t, OPEN + .3f, OPEN + .9f);
      dp.armRp = mixf(-1.0f, -1.5f, lk); dp.armRr = mixf(-.25f, -.6f, lk); dp.armLp = -1.0f; dp.headPitch = mixf(-.02f, .4f, lk) * (1 - fear); dp.headYaw = kf(t, {{35.0f, .25f}, {35.6f, -.2f}, {36.1f, -.05f}, {36.6f, -.1f}, {OPEN + .5f, 0}, {OPEN + 1.3f, .5f}, {40.2f, .62f}});
      D.face.eyeScale = 1.12f + .2f * fear; D.face.browAngle = .6f + .3f * fear; D.face.browRaise = .4f + .4f * fear; D.face.mouthCurve = -.7f; D.face.lidTop = std::max(D.face.lidTop > .9f && !fear ? .95f : 0.f, .02f); D.face.gazeX = .9f * fear; D.face.gazeY = -.6f * lk * (1 - fear); D.face.tremble = .4f + .6f * fear; D.face.mouthOpen = .3f * fear;
      Built b = putDet(S, D, dp); watch(S.parts, b.handR, t < 39.0f ? "11:56" : "11:57");
      if (t > OPEN) { Pose sp; float w = prog(t, OPEN + .9f, OPEN + 2.4f); sp.pos = DOOR + V3(0, 0, mixf(-2.6f, -1.2f, w)); sp.armRp = -1.15f; sp.armRr = -.75f; sp.armLp = -.1f; sp.legLp = .2f * std::sin(w * PI); sp.legRp = -sp.legLp; Built x = put(S, "dark", darkL, sp); knife(S.parts, x.handR * TR(V3(0, .05f, .7f), rotX(PI / 2 - .1f) * rotY(1.0f))); }
    }
    return S;
  }
  if (t < JAIL) {
    kitchen(S, t, false); auto& o = S.parts;
    // she lies as he described; a small dark pool, the knife beside her
    wp.pos = DOWN; wp.pitch = -PI / 2; wp.yaw = .45f; wp.armLr = 1.1f; wp.armRr = .5f; wp.legLp = -.05f; wp.headYaw = .45f; W.face.dead = true; W.face.lidTop = 1; W.face.mouthCurve = -.4f; W.face.skin = hex(0xe0ccc0);
    put(S, "wife", W, wp);
    Part bl = P(V3(1.15f, .012f, 1.15f), .005f, T(KI + V3(-1.35f, .02f, -.9f)), hex(0x7a0810)); bl.shape = 1; bl.spec = 1; bl.shin = 90; o.push_back(bl); bl.h = V3(.6f, .013f, .6f); bl.xf.t = KI + V3(-2.35f, .02f, -.1f); o.push_back(bl);
    knife(o, TR(KI + V3(2.7f, .06f, 1.5f), rotY(.6f) * rotZ(PI / 2) * rotY(PI / 2)), 1);
    o.push_back(sign(KI + V3(2.9f, .3f, .7f), V3(.28f, .3f, .04f), .2f, hex(0xf8c81c), hex(0x101010), "1"));
    Part tp = P(V3(6.2f, .16f, .02f), .01f, TR(KI + V3(0, 3.2f, 5.6f), rotZ(.1f)), hex(0xf8c81c)); o.push_back(tp);
    // the officer writes it down; the detective looks at the clock
    Pose cp; cp.pos = KI + V3(3.2f, 0, -2.3f); cp.yaw = -1.1f; cp.armLp = -1.2f; cp.armLr = -.4f; cp.armRp = -1.25f + .06f * std::sin(t * 14); cp.armRr = -.5f; cp.headPitch = .3f; Look C = copL; C.face.browAngle = .4f; C.face.mouthCurve = -.6f; C.face.gazeY = -.5f; blinkFace(C.face, t, 11); Built cb = put(S, "cop", C, cp);
    o.push_back(P(V3(.4f, .5f, .04f), .02f, TR(cb.headPos + fwdOf(cb) * 1.55f - V3(0, 1.0f, 0), rotY(-1.1f) * rotX(-1.0f)), hex(0xf0ead0)));
    dp.pos = KI + V3(-3.2f, 0, -2.1f); float up = kf(t, {{15.2f, 0}, {16.4f, 1}}); dp.yaw = mixf(1.0f, 1.75f, up); dp.headPitch = mixf(.35f, -.28f, up); dp.armLp = -.1f; dp.armRp = -.05f; dp.headYaw = .1f * std::sin(t) + .45f * up; D.gloves = true;
    D.face.lidTop = std::max(D.face.lidTop, .35f); D.face.browAngle = -.2f; D.face.mouthCurve = -.3f; D.face.gazeY = up * .4f; putDet(S, D, dp);
    return S;
  }
  if (t < RAIN || t >= CELL2) {
    cell(S, t);
    if (t < RAIN) {   // he shakes the bars
      float sh = .05f * std::sin(t * 17) * (speaking("L5", t, .1f) ? 1.f : .25f);
      mp.pos = CE + V3(0, 0, BARZ - 1.65f + sh); mp.armLp = mp.armRp = -1.5f; mp.armLr = -.32f; mp.armRr = -.32f; mp.headYaw = .14f * std::sin(t * 2.6f); mp.headPitch = -.06f; mp.lean = .05f;
      M.face.eyeScale = 1.25f; M.face.browAngle = 1; M.face.browRaise = .8f; M.face.mouthCurve = -.8f; M.face.tremble = .8f; M.face.mouthOpen = talk("L5", t); put(S, "man", M, mp);
      return S;
    }
    float in = prog(t, CELL2 - .3f, 26.3f);
    dp.pos = mix3(VISIT + V3(2.2f, 0, 1.6f), VISIT, smooth(in)); dp.yaw = in < 1 ? mixf(yawTo(VISIT + V3(2.2f, 0, 1.6f), VISIT), yawTo(VISIT, BUNK) + 2 * PI * 0, smooth(in)) : yawTo(VISIT, BUNK); if (in < 1) { dp.yaw = -PI + .3f * (1 - in) + yawTo(VISIT, BUNK) + PI; float s = std::sin(t * 10) * .4f; dp.legLp = s; dp.legRp = -s; }
    float fz = prog(t, AWAKE - .1f, AWAKE + .3f), yo = prog(t, 33.45f, 33.8f);
    dp.armLp = -.1f; dp.armRp = -.15f; dp.headPitch = .06f - .08f * fz; dp.headYaw = .05f * std::sin(t * 1.2f) * (1 - fz); dp.lean = .04f - .06f * yo;
    D.face.lidTop = std::max(D.face.lidTop * (1 - fz), .35f * (1 - fz)); D.face.eyeScale = 1 + .14f * fz + .16f * yo; D.face.browAngle = mixf(-.35f, .7f, fz); D.face.browRaise = .5f * fz + .4f * yo; D.face.mouthCurve = mixf(-.2f, -.75f, fz); D.face.mouthOpen = std::max(talk("L6", t) * .8f, .22f * yo); D.face.tremble = .35f * fz + .5f * yo;
    putDet(S, D, dp);
    mp.pos = BUNK; mp.sit = 1; mp.yaw = yawTo(BUNK, VISIT); mp.armLp = mp.armRp = -.75f; mp.armLr = mp.armRr = -.45f; mp.lean = .1f + .06f * prog(t, 31.0f, 33.0f); mp.headPitch = kf(t, {{25.7f, .35f}, {27.0f, .3f}, {27.5f, 0}, {31.0f, 0}, {33.2f, -.05f}}); mp.headYaw = .05f * std::sin(t * 1.1f);
    M.face.lidTop = std::max(M.face.lidTop, .12f); M.face.lidBot = .1f; M.face.eyeScale = 1.08f + .14f * prog(t, 28.8f, 29.2f); M.face.browAngle = .35f; M.face.browRaise = .15f; M.face.mouthCurve = -.45f; M.face.mouthOpen = talk("L7 L8", t) * .85f; put(S, "man", M, mp);
    return S;
  }
  // ---------------- the car: the gloves come off
  car(S, t);
  dp.pos = CAR; dp.sit = 1; float pe = kf(t, {{22.2f, 0}, {22.7f, 1}, {24.4f, 1}, {24.9f, .55f}}), pull = smooth(prog(t, PEEL + .2f, PEEL + 1.2f));
  dp.armLp = mixf(-1.2f, -1.6f, pe); dp.armLr = mixf(-.35f, -.5f, pe); dp.armRp = mixf(-1.2f, -1.57f, pe) - .1f * pull; dp.armRr = mixf(-.35f, -.62f, pe) + .5f * pull; dp.headPitch = kf(t, {{21.1f, 0}, {22.3f, .05f}, {22.8f, .32f}, {24.3f, .3f}, {24.8f, -.02f}}); dp.headYaw = kf(t, {{21.1f, .3f}, {21.8f, -.15f}, {22.5f, 0}});
  D.gloves = false; D.face.lidTop = std::max(D.face.lidTop, .38f); D.face.lidBot = .06f; D.face.browAngle = -.3f; D.face.mouthCurve = -.2f; D.face.gazeY = kf(t, {{22.3f, 0}, {22.8f, -.7f}, {24.4f, -.7f}, {24.8f, .1f}});
  size_t i0 = S.parts.size(); Built b = putDet(S, D, dp); bloodyArms(S, i0, false, true); watch(S.parts, b.handR, "12:31");
  Part gl = P(V3(.54f, .3f, .54f), .1f, b.handL * T(V3(0, .24f - 1.0f * pull, 0)), hex(0x1a1a1e)); gl.tag = BLOODY;
  if (pull >= 1) gl.xf = b.handR * TR(V3(-.75f, .1f, 0), rotZ(.4f)); else if (pull > .5f) gl.xf.t = mix3(gl.xf.t, b.handR * V3(-.75f, .1f, 0), smooth((pull - .5f) * 2));
  S.parts.push_back(gl);
  for (int k = 0; k < 1; k++) { Part f = P(V3(.16f, .26f, .2f), .1f, gl.xf * TR(V3(.55f, -.05f, .2f), rotZ(-.5f)), hex(0x1a1a1e)); f.tag = BLOODY; S.parts.push_back(f); }
  return S;
}
