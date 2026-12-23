// EP 19 — WOULD YOU DIE FOR ME? He buys a volunteer to die of his disease. The volunteer has his wife's signature.
#include "meta.hpp"
#include "lines.hpp"
#include "../episode.hpp"

// ---------------------------------------------------------------- places: clinic x=0, ward x=40, home x=80
const V3 WA(40, 0, 0), HO(80, 0, 0);
const V3 DOC0(0, 0, -4.2f), RICH0(0, 0, 1.4f), DESK(0, 0, -1.5f), SHEET(-.1f, 2.93f, -.95f);
const V3 RD(81.45f, 0, 0.5f), WF(78.75f, 0, 0.2f), TABLE(74.9f, 0, -1.2f), HALL(82.9f, 0, -8.6f), RPH(81.5f, 0, 1.0f);
const float CLIN = 1.15f, SIGNS = 9.45f, WARD = 10.4f, WAKE = 12.55f, HOME = 13.85f, FLASH = 19.6f, FREEZE = 20.5f, NOSE = 21.7f, MUTE = 23.1f, LETTER = 24.4f, BUZZ = 26.15f, MSG = 27.15f, BOY = 29.6f, BACK = 31.45f, THUMB = 32.75f;
enum { CONTRACT = 100, NOTE, LETTERK };
Look richL, sickL, wifeL, docL, sonL, darkL;

// ---------------------------------------------------------------- papers, drawn: the same signature on the contract and on the fridge
float tx(const char* s, float x0, float y0, float x1, float y1, float u, float v, float asp) { if (u < x0 || u > x1 || v < y0 || v > y1) return 0; return textMask(s, (u - x0) / (x1 - x0), (v - y0) / (y1 - y0), asp * (x1 - x0) / (y1 - y0), 0); }
float claire(float x, float y) {   // her hand: a big looped C, four waves, a long tail and a little heart. x 0..2.4, y 0..1
  if (x < -.1f || x > 2.5f || y < -.1f || y > 1.1f) return 0; float d = 9; V3 a; bool first = true;
  auto to = [&](float px, float py) { if (!first) d = std::min(d, sdSeg(x, y, a.x, a.y, px, py)); a = V3(px, py, 0); first = false; };
  for (int i = 0; i <= 12; i++) { float g = .7f + i / 12.f * 4.6f; to(.42f + .34f * std::cos(g), .52f + .44f * std::sin(g)); }
  for (int i = 1; i <= 22; i++) { float k = i / 22.f; to(.62f + k * 1.0f, .3f + .17f * std::sin(k * 24) * (1 - .3f * k) + .05f); }
  to(2.2f, .12f); to(.5f, -.02f);
  float hx = std::fabs(x - 2.0f), hy = y - .72f; float h = std::hypot(hx - .09f, hy) - .1f; h = std::min(h, std::max(hx * .75f - hy * .66f - .165f, hy)); h = std::max(h, hx * .72f - hy * .69f - .17f);
  return std::max(1 - sstep(.028f, .05f, d), 1 - sstep(-.01f, .015f, h));
}
float richard(float x, float y, float k) { float d = 9; float px = 0, py = 0; for (int i = 0; i <= 20; i++) { float g = i / 20.f; if (g > k) break; float qx = .1f + g * 1.9f, qy = .5f + .42f * std::sin(g * 31) * (1 - g); if (i) d = std::min(d, sdSeg(x, y, px, py, qx, qy)); px = qx; py = qy; } return 1 - sstep(.03f, .055f, d); }

// ---------------------------------------------------------------- props
Xf facing(V3 c, V3 to, float tilt = 0) { V3 z = norm(to - c), x = norm(cross(V3(0, 1, 0), z)), y = cross(z, x); return TR(c, M3{x, y, z} * rotZ(tilt)); }
void bust(Scene& S, const Xf& at, float hw, float hh, const Look& L, V3 bg) {
  auto& o = S.parts; Part b = P(V3(hw, hh, .01f), .005f, at, bg); b.emis = bg * .5f; b.spec = 0; o.push_back(b); float s = hh * 2 / 2.1f; M3 m = at.m; m.c0 = m.c0 * s; m.c1 = m.c1 * s; m.c2 = m.c2 * (s * .2f);
  Xf F = TR(at * V3(0, -4.62f * s, .02f), m); size_t i0 = o.size(); Pose p; put(S, "_bust", L, p); 
  o.erase(o.begin() + i0, o.begin() + i0 + 5);
  for (size_t i = i0; i < o.size(); i++) { o[i].xf = F * o[i].xf; o[i].noShadow = true; o[i].emis = o[i].col * .35f; }
}
void phone(Scene& S, const Xf& f, bool msg, float press = 0) {
  auto& o = S.parts; o.push_back(P(V3(.5f, .92f, .05f), .06f, f, hex(0xd8b060), METAL));
  auto lab = [&](float y, float hw, float hh, V3 bg, V3 fg, const char* s, float x = 0) { Part p = sign(V3(), V3(hw, hh, .008f), 0, bg, fg, s, true, bg); p.spec = 0; p.xf = f * T(V3(x, y, .062f)); o.push_back(p); };
  Part sc = P(V3(.45f, .86f, .01f), .005f, f * T(V3(0, 0, .05f)), hex(0x0c1420)); sc.emis = msg ? hex(0x0e1a2a) : hex(0x04060a); sc.spec = 0; o.push_back(sc); if (!msg) return;
  lab(.76f, .43f, .06f, hex(0x0a6a5a), hex(0xe0fff4), "ASTER CLINIC"); lab(.6f, .42f, .075f, hex(0x0e1a2a), hex(0xffffff), "CURE YOUR WIFE?");
  bust(S, f * T(V3(0, .22f, .058f)), .24f, .27f, sonL, hex(0x3a8ac0));
  lab(-.13f, .3f, .05f, hex(0x0e1a2a), hex(0xa8b8c8), "ONLY MATCH:"); lab(-.27f, .43f, .075f, hex(0x0e1a2a), hex(0xff4a3a) * 1.3f, "YOUR SON (8)");
  lab(-.5f, .4f, .11f, mix3(hex(0x10a050), hex(0x80ffb0), press), hex(0xffffff), "ACCEPT"); lab(-.74f, .4f, .075f, hex(0x2a323e), hex(0x9aa4b0), "DECLINE");
}
void bed(std::vector<Part>& o, V3 c, V3 blanket) {   // along x, head at -x
  o.push_back(box(c + V3(0, 1.0f, 0), V3(3.0f, .18f, 1.25f), hex(0xc8d0d8), METAL)); o.push_back(box(c + V3(0, 1.32f, 0), V3(2.95f, .2f, 1.2f), hex(0xf4f6f8), FABRIC, .1f)); o.push_back(box(c + V3(-2.4f, 1.6f, 0), V3(.5f, .14f, .85f), hex(0xffffff), FABRIC, .12f));
  for (int s = -1; s <= 1; s += 2) for (int k = -1; k <= 1; k += 2) o.push_back(box(c + V3(s * 2.6f, .45f, k * 1.0f), V3(.09f, .45f, .09f), hex(0x9aa4ae), METAL)); o.push_back(box(c + V3(-3.05f, 1.9f, 0), V3(.08f, .9f, 1.25f), hex(0xc8d0d8), METAL)); (void)blanket;
}
void band(std::vector<Part>& o, const Xf& hand) { o.push_back(P(V3(.54f, .09f, .54f), .04f, hand * T(V3(0, .46f, 0)), hex(0x18c8c0), METAL)); }   // her turquoise bracelet

void setup() {
  g_epMat = [](const Scene& S, const Part& pt, const GB& g, V3& c, V3& emis, float& spec, float& shin, V3& n) {
    if (pt.kind < CONTRACT || pt.kind > LETTERK) return false;
    float u = (g.l.x + 1) / 2, v = pt.pattern == 1 ? (-g.l.z + 1) / 2 : (g.l.y + 1) / 2, asp = pt.h.x / (pt.pattern == 1 ? pt.h.z : pt.h.y); bool face = pt.pattern == 1 ? g.l.y > .5f : g.l.z > .5f;
    emis = V3(); spec = .05f; shin = 10; c = pt.col; if (!face) return true; V3 ink = hex(0x1c2430), blue = hex(0x1238c0), red = hex(0xd01818);
    auto put_ = [&](float m, V3 col) { c = mix3(c, col, m); };
    if (pt.kind == CONTRACT) {
      if (v > .885f) c = hex(0x0a7a68); put_(tx("ASTER CLINIC", .12f, .91f, .88f, .97f, u, v, asp), hex(0xffffff));
      put_(tx("TRANSFER YOUR ILLNESS|TO A VOLUNTEER", .07f, .74f, .93f, .85f, u, v, asp), ink);
      put_(tx("$10,000,000", .08f, .585f, .92f, .70f, u, v, asp), hex(0x0a8a4a)); put_(tx("TO THE VOLUNTEER'S FAMILY", .1f, .525f, .9f, .565f, u, v, asp), ink * 1.5f);
      put_(tx("VOLUNTEER:", .07f, .405f, .42f, .455f, u, v, asp), ink); if (u > .47f && u < .93f && v > .39f && v < .47f) c = hex(0x060608);
      for (int k = 0; k < 2; k++) { float x0 = k ? .53f : .06f; if (u > x0 && u < x0 + .41f && std::fabs(v - .15f) < .003f) c = ink; }
      put_(tx("VOLUNTEER", .1f, .09f, .4f, .125f, u, v, asp), ink * 1.5f); put_(tx("PATIENT", .6f, .09f, .86f, .125f, u, v, asp), ink * 1.5f);
      float sc = .165f; put_(claire((u - .05f) / sc, (v - .17f) / (sc * asp)), blue); if (pt.tag) put_(richard((u - .54f) / .2f, (v - .17f) / (.2f * asp), pt.tag / 100.f), hex(0x101014));
      if (std::fabs(u - .5f) > .485f || v < .012f) c = c * .85f;
    } else if (pt.kind == NOTE) {
      put_(tx("LEO:|PILLS AT 8", .1f, .55f, .9f, .9f, u, v, asp), ink); float sc = .34f; put_(claire((u - .08f) / sc, (v - .12f) / (sc * asp)), blue);
    } else {
      if (v > .86f) c = hex(0x16305a); put_(tx("FIRST CITY BANK", .1f, .9f, .9f, .96f, u, v, asp), hex(0xffffff)); put_(tx("TO: RICHARD VALE", .08f, .76f, .7f, .81f, u, v, asp), ink);
      for (int k = 0; k < 9; k++) { float y = .7f - k * .03f - (k > 3 ? .33f : 0); if (std::fabs(v - y) < .004f && u > .08f && u < .92f - .2f * hash1(k)) c = mix3(c, ink, .35f); }
      float a = -.14f, x = (u - .5f) * asp, y = v - .42f; float rx = x * std::cos(a) + y * std::sin(a), ry = -x * std::sin(a) + y * std::cos(a); float bx = std::max(std::fabs(rx) - .345f, std::fabs(ry) - .155f); put_(1 - sstep(.008f, .014f, std::fabs(bx)), red);
      put_(tx("ACCOUNTS|FROZEN", 0, 0, 1, 1, rx / .62f + .5f, ry / .24f + .5f, .62f / .24f), red);
    }
    return true;
  };
  // RICHARD: wine-red suit, gold tie, dark blond side parting. Sick: grey, sunken
  richL.face.skin = hex(0xf0b48a); richL.face.stubble = true; richL.hairStyle = H_SIDE; richL.hair = hex(0xa87830); richL.face.brow = hex(0x7a5420); richL.face.iris = hex(0x3a6a9a);
  richL.top = hex(0x8a1a34); richL.top2 = hex(0xf4f0ea); richL.pattern = 4; richL.legs = hex(0x5a1022); richL.shoes = hex(0x1a1010);
  sickL = richL; sickL.face.skin = hex(0xb4b89c); sickL.face.age = .45f; sickL.hair = hex(0x8a7a58); sickL.face.brow = hex(0x4a3c24);
  // CLAIRE: brown skin, big dark curls, turquoise headband and bracelet, yellow dress
  wifeL.face.skin = hex(0xb87048); wifeL.face.female = true; wifeL.face.lipCol = hex(0xe05a50); wifeL.hairStyle = H_PONY; wifeL.hair = hex(0x3a1c10); wifeL.face.brow = hex(0x2a140c); wifeL.hat = HAT_HEADBAND; wifeL.hatCol = wifeL.hatCol2 = hex(0x18c8c0);
  wifeL.top = hex(0xf8c420); wifeL.top2 = hex(0xf08a30); wifeL.pattern = 7; wifeL.legs = hex(0xf08a30); wifeL.shoes = hex(0xf4f0e8);
  // DOCTOR: silver hair, gold glasses, silver goatee, white coat, emerald shirt
  docL.face.skin = hex(0xf2caa0); docL.face.glasses = true; docL.face.glassCol = hex(0xb88a20); docL.face.wrinkles = true; docL.hairStyle = H_SHORT; docL.hair = hex(0xb8c0c8); docL.face.brow = hex(0x8a929a); docL.beard = B_GOATEE; docL.beardCol = hex(0xb8c0c8);
  docL.top = hex(0xf4f6f8); docL.top2 = hex(0x0e9a6a); docL.pattern = 5; docL.legs = hex(0x2a3a44); docL.shoes = hex(0xf0f0f0);
  // LEO (8): teal beanie, striped pyjamas
  sonL.face.skin = hex(0xdca27a); sonL.face.freckles = true; sonL.hat = HAT_BEANIE; sonL.hatCol = hex(0x1aa8a0); sonL.hatCol2 = hex(0xf4f4f0); sonL.top = hex(0xf4f4f0); sonL.top2 = hex(0xe04a3a); sonL.pattern = 6; sonL.legs = hex(0xe04a3a); sonL.shoes = hex(0xdca27a);
  darkL.face.skin = hex(0x08100e); darkL.top = darkL.top2 = darkL.legs = darkL.shoes = hex(0x08100e); darkL.stud = false; darkL.hairStyle = H_PONY; darkL.hatCol2 = hex(0x08100e); darkL.hair = hex(0x08100e);

  auto B = [](const char* n) { return BUILT[n]; };
  // ---- HOOK: the contract
  shot(0, CLIN, [=](float t) { float p = prog(t, 0, CLIN); return lookCam(SHEET + lerpV(V3(.0f, 3.45f, 1.1f), V3(.0f, 3.05f, 1.0f), p), SHEET + V3(0, 0, .06f), 56); });
  shot(CLIN, 2.55f, [=](float t) { float p = prog(t, CLIN, 2.55f); return lookCam(lerpV(V3(5.0f, 6.6f, 6.0f), V3(4.6f, 6.3f, 5.6f), p), V3(-0.3f, 3.0f, -1.6f), 60); });
  // L1 doctor
  shot(2.55f, 4.55f, [=](float t) { float p = prog(t, 2.55f, 4.55f); return lookCam(lerpV(V3(1.6f, 5.0f, 0.3f), V3(1.4f, 4.9f, -.1f), p), V3(-.05f, 4.25f, -4.2f), 50); });
  shot(4.55f, 5.6f, [=](float t) { Built r = B("rich"); return faceCam(r, mixf(4.2f, 3.8f, prog(t, 4.55f, 5.6f)), 1.0f, 0.2f, 48, 0.5f); });
  // "...ten million dollars": the paper, a blacked-out name, a signature already there
  shot(5.6f, 7.35f, [=](float t) { float p = prog(t, 5.6f, 7.35f); return lookCam(SHEET + lerpV(V3(.0f, 2.95f, 1.0f), V3(-.0f, 2.45f, 1.1f), p), SHEET + lerpV(V3(0, 0, .0f), V3(-.0f, 0, .3f), p), 57); });
  shot(7.35f, SIGNS, [=](float t) { Built r = B("rich"); return faceCam(r, mixf(4.0f, 3.2f, prog(t, 7.35f, SIGNS)), -0.9f, 0.0f, 48, 0.5f); });
  // he signs
  shot(SIGNS, WARD, [=](float t) { float p = prog(t, SIGNS, WARD); return lookCam(SHEET + lerpV(V3(.0f, 2.6f, 1.1f), V3(.0f, 2.35f, 1.1f), p), SHEET + V3(.08f, 0, .35f), 57); });
  // ---- THE TRANSFER
  shot(WARD, WAKE, [=](float t) { float p = prog(t, WARD, WAKE); return lookCam(WA + lerpV(V3(0.9f, 7.4f, 8.6f), V3(0.4f, 7.0f, 7.8f), p), WA + V3(-.35f, 3.3f, -2.2f), 62); });
  shot(WAKE, HOME, [=](float t) { float p = prog(t, WAKE, HOME); return lookCam(WA + lerpV(V3(1.0f, 5.0f, 5.4f), V3(.8f, 4.9f, 4.7f), p), WA + V3(-.2f, 3.9f, -.6f), 50); });
  // ---- HOME
  shot(HOME, 15.4f, [=](float t) { float p = prog(t, HOME, 15.4f); return lookCam(HO + lerpV(V3(0.9f, 6.3f, 7.6f), V3(0.6f, 5.9f, 6.9f), p), HO + V3(-.2f, 3.4f, -3.0f), 60); });
  // L2
  shot(15.4f, 17.85f, [=](float t) { float p = prog(t, 15.4f, 17.85f); return lookCam(HO + lerpV(V3(2.9f, 5.3f, 5.0f), V3(2.6f, 5.2f, 4.5f), p), HO + V3(-.95f, 3.75f, 0.4f), 50); });
  // L3
  shot(17.85f, 18.6f, [=](float t) { Built r = B("rich"); return lookCam(HO + V3(-2.0f, 5.0f, 2.3f), r.headPos - V3(0, .5f, 0), 48); });
  // L4
  shot(18.6f, FLASH, [=](float t) { Built w = B("wife"); float p = prog(t, 18.6f, FLASH); return lookCam(HO + lerpV(V3(2.3f, 5.0f, 2.0f), V3(1.9f, 4.9f, 1.8f), p), w.headPos - V3(0, .35f, 0), 46); });
  // the other side of the curtain
  shot(FLASH, FREEZE, [=](float t) { float p = prog(t, FLASH, FREEZE); return lookCam(WA + lerpV(V3(1.2f, 6.2f, -3.6f), V3(.7f, 5.6f, -3.8f), p), WA + V3(-1.5f, 2.2f, -4.75f), 52); });
  shot(FREEZE, NOSE, [=](float t) { Built r = B("rich"); float p = prog(t, FREEZE, NOSE); return lookCam(HO + lerpV(V3(-1.9f, 5.0f, 2.1f), V3(-1.2f, 4.9f, 1.8f), p), r.headPos - V3(0, .3f, 0), 46); });
  shot(NOSE, MUTE, [=](float t) { Built w = B("wife"); float p = prog(t, NOSE, MUTE); return lookCam(HO + lerpV(V3(1.9f, 4.9f, 1.9f), V3(1.4f, 4.8f, 1.7f), p), w.headPos - V3(0, .35f, 0), 46); });
  shot(MUTE, LETTER, [=](float t) { float p = prog(t, MUTE, LETTER); return lookCam(HO + lerpV(V3(-1.6f, 5.4f, 7.3f), V3(-1.4f, 5.2f, 6.6f), p), HO + V3(.25f, 3.7f, .3f), 57); });
  shot(LETTER, BUZZ, [=](float t) { float p = prog(t, LETTER, BUZZ); V3 c = TABLE + V3(.5f, 2.9f, .35f); return lookCam(c + lerpV(V3(1.6f, 3.6f, 2.6f), V3(.3f, 2.4f, 1.1f), smooth(p)), c, 54); });
  shot(BUZZ, MSG, [=](float t) { float p = prog(t, BUZZ, MSG); return lookCam(HO + lerpV(V3(0.2f, 6.0f, 7.2f), V3(0.4f, 5.7f, 6.7f), p), HO + V3(.2f, 3.0f, -1.0f), 56); });
  shot(MSG, BOY, [=](float t) { Xf f = B("phone").head; float p = prog(t, MSG, BOY); return lookCam(f * V3(.05f, .1f, mixf(2.35f, 1.95f, p)), f * V3(0, -.02f, 0), 58); });
  // L6
  shot(BOY, BACK, [=](float t) { float p = prog(t, BOY, BACK); return lookCam(HO + lerpV(V3(1.6f, 4.2f, -2.4f), V3(1.9f, 4.0f, -3.6f), p), HALL + V3(-.1f, 2.6f, 0), 50); });
  shot(BACK, THUMB, [=](float t) { float p = prog(t, BACK, THUMB); return lookCam(HO + lerpV(V3(3.7f, 5.6f, 8.0f), V3(3.6f, 5.5f, 7.4f), p), HO + V3(1.9f, 3.7f, -1.0f), 55); });
  shot(THUMB, END, [=](float t) { Xf f = B("phone").head; float p = prog(t, THUMB, 34.0f); return lookCam(f * V3(.05f, mixf(-.05f, -.25f, p), mixf(1.7f, 1.3f, p)), f * V3(0, mixf(-.12f, -.3f, p), 0), 58); });
}

// ---------------------------------------------------------------- sets
void clinic(Scene& S, float t) {
  auto& o = S.parts; RoomOpt R; R.floorKind = TILE; R.floor = hex(0xf0f4f4); R.wallKind = PLASTER; R.wallA = hex(0x58c0b0); R.ceil = hex(0xe8f0f0); R.window = 0; R.winOff = -.2f; R.winW = 7; R.winY0 = 3.2f; R.winY1 = 8.4f; R.sky0 = hex(0xf08a60); R.sky1 = hex(0x5a4a9a);
  addRoom(o, V3(), 8, 7.5f, 9.6f, R); for (auto& p : o) if (p.kind == TILE) p.col2 = hex(0xc8dcdc), p.pattern = 1;
  for (int i = 0; i < 9; i++) { float h = 1.0f + 2.6f * hash1(i * 3.3f); o.push_back(box(V3(-3.6f + i * .85f, 3.2f + h, -7.8f), V3(.4f, h, .04f), hex(0x3a3468))); o.back().emis = hex(0x2a2450) * .5f; o.back().noShadow = true; }
  for (int s = -1; s <= 1; s += 2) { o.push_back(box(V3(s * 5.9f, 1.1f, -6.2f), V3(.7f, 1.1f, .7f), hex(0xf4f4f4))); for (int k = 0; k < 5; k++) o.push_back(P(V3(.12f, 1.0f, .3f), .1f, TR(V3(s * 5.9f, 3.0f, -6.2f), rotY(k * 1.26f) * rotX(.5f)), hex(0x2a9a4a), LEAVES)); }
  o.push_back(sign(V3(0, 9.0f, -7.4f), V3(2.6f, .36f, .06f), 0, hex(0x0a5a50), hex(0xd0fff0), "ASTER CLINIC", true, hex(0x0a4a40)));
  // desk: white top, coral front
  o.push_back(box(DESK + V3(0, 2.76f, 0), V3(2.9f, .12f, 1.35f), hex(0xfafafa), PLAIN, .08f)); o.push_back(box(DESK + V3(0, 1.35f, -.2f), V3(2.5f, 1.3f, .7f), hex(0xf0785a), PLAIN, .06f));
  for (V3 c : {DOC0, RICH0}) { float s = c.z < 0 ? -1 : 1; o.push_back(box(c + V3(0, 1.3f, 0), V3(1.05f, .16f, .9f), hex(0x1a7a8a), FABRIC, .1f)); o.push_back(box(c + V3(0, 3.0f, s * 1.0f), V3(1.05f, 1.35f, .14f), hex(0x1a7a8a), FABRIC, .1f)); o.push_back(box(c + V3(0, .6f, 0), V3(.14f, .6f, .14f), hex(0xc8ccd0), METAL)); }
  // the contract
  Part c = P(V3(.86f, .012f, 1.12f), .005f, T(SHEET), hex(0xf8f6ee), CONTRACT, 2); c.pattern = 1; c.tag = t > SIGNS + .2f ? 1 + (int)(99 * prog(t, SIGNS + .2f, SIGNS + .8f)) : 0; o.push_back(c);
  o.push_back(box(SHEET + V3(0, -.03f, 0), V3(.95f, .02f, 1.2f), hex(0x0a5a50)));
  // a case of money beside it: what a volunteer costs
  V3 m = DESK + V3(1.75f, 2.88f, -.3f); o.push_back(boxR(m + V3(0, .16f, 0), V3(.75f, .16f, .52f), .12f, hex(0x4a3020))); for (int i = 0; i < 6; i++) { Part b = boxR(m + V3(-.44f + (i % 3) * .44f, .34f, -.22f + (i / 3) * .42f), V3(.19f, .06f, .17f), .12f, hex(0x58b070), MONEY, .02f); o.push_back(b); }
  S.hasSpot = true; S.spot.pos = V3(1.5f, 9.4f, 3.2f); S.spot.dir = norm(V3(-.2f, 2.0f, -1.6f) - S.spot.pos); S.spot.col = V3(1.05f, 1.02f, .95f) * .95f; S.spot.cosIn = std::cos(.65f); S.spot.cosOut = std::cos(1.05f);
  S.points.push_back({V3(0, 6.5f, -6.0f), V3(1.3f, .65f, .45f) * .7f, .05f}); S.points.push_back({V3(-5, 7, 3), V3(.5f, .9f, .9f) * .6f, .03f}); S.points.push_back({V3(4, 6, -3), V3(.8f, .85f, 1.0f) * .5f, .04f}); S.points.push_back({V3(-1.5f, 5.0f, -1.2f), V3(.8f, 1.0f, .95f) * .35f, .12f});
  S.hemiSky = V3(.11f, .13f, .14f); S.hemiGround = V3(.07f, .06f, .055f); S.fogDen = .003f; S.beamDen = 0; S.exposure = .8f;
}
void ward(Scene& S, float t, bool behind) {
  auto& o = S.parts; RoomOpt R; R.floorKind = TILE; R.floor = hex(0x3a5a78); R.wallKind = PLASTER; R.wallA = hex(0x2a5a80); R.ceil = hex(0x1a2a3a);
  addRoom(o, WA, 7, 9, 9, R); for (auto& p : o) if (p.kind == TILE) p.col2 = hex(0x2a4660), p.pattern = 1;
  V3 b1 = WA + V3(0, 0, -.4f), b2 = WA + V3(0, 0, -4.9f); bed(o, b1, V3()); bed(o, b2, V3());
  // the curtain between the beds, lit from behind
  if (!behind) for (int i = 0; i < 18; i++) { Part c = box(WA + V3(-5.1f + i * .6f, 3.6f, -2.55f + .1f * (i % 2)), V3(.32f, 3.5f, .05f), hex(0xa8f0e0), FABRIC, .04f, 2); c.alpha = .42f; c.emis = V3(.02f, .09f, .08f); c.noShadow = true; o.push_back(c); }
  o.push_back(box(WA + V3(0, 7.2f, -2.5f), V3(5.6f, .07f, .07f), hex(0xc8d0d8), METAL));
  if (!behind) { Part lw = box(WA + V3(.2f, 3.9f, -7.6f), V3(4.6f, 3.0f, .1f), hex(0x80f0d8)); lw.emis = V3(.35f, 1.05f, .9f); lw.noShadow = true; o.push_back(lw); }
  // the machine and its tubes: something dark leaves him and goes to the other bed
  bool run = t < WAKE - .1f || behind; float pr = behind ? 1 : prog(t, WARD, WAKE - .2f); V3 mc = WA + V3(-2.55f, 0, -2.5f);
  o.push_back(box(mc + V3(0, 3.1f, 0), V3(.75f, 3.1f, .55f), hex(0xe8ecf0), METAL, .12f)); char pc[24]; snprintf(pc, 24, "TRANSFER|%d%%", (int)(100 * pr));
  if (!behind) o.push_back(sign(mc + V3(0, 4.7f, .57f), V3(.65f, .5f, .04f), 0, hex(0x081410), hex(0x60ffb0), t < WAKE ? pc : "PATIENT|CURED", true, hex(0x06281c)));
  Part tank = P(V3(.5f, .75f, .5f), .1f, T(mc + V3(0, 7.0f, 0)), hex(0x9af0e0)); tank.shape = 1; tank.alpha = .45f; tank.emis = V3(.05f, .2f, .18f); o.push_back(tank); Part ink = P(V3(.42f, .6f, .42f), .1f, T(mc + V3(0, 6.95f, 0)), hex(0x14041c)); ink.shape = 1; ink.emis = V3(.10f, .0f, .16f); o.push_back(ink);
  auto tube = [&](V3 a, V3 m, V3 b, float dir) { V3 prev = a; for (int i = 1; i <= 16; i++) { float k = i / 16.f; V3 q = a * ((1 - k) * (1 - k)) + m * (2 * k * (1 - k)) + b * (k * k); V3 d = q - prev; float L = len(d); V3 y = d / L, x = norm(cross(y, V3(.1f, .2f, 1))), z = cross(x, y); V3 mid = (q + prev) * .5f;
      float w = .5f + .5f * std::sin(k * 26 - t * 13 * dir); Part p = P(V3(.075f, L * .56f, .075f), .03f, TR(mid, M3{x, y, z}), mix3(hex(0xc0a0f0), hex(0x1a0428), run ? w : 0.f)); p.emis = V3(.35f, .06f, .55f) * (run ? (1 - w) * .8f : .1f); o.push_back(p); prev = q; } };
  if (t < WAKE || behind) tube(b1 + V3(-.35f, 2.35f, 1.25f), WA + V3(-1.0f, 8.6f, .6f), mc + V3(.1f, 7.6f, .2f), 1); tube(mc + V3(.2f, 7.6f, 0), WA + V3(1.6f, 9.2f, -2.2f), behind ? b2 + V3(-.2f, 2.35f, 1.0f) : WA + V3(1.55f, 2.75f, -1.95f), 1);
  S.hasSpot = true; S.spot.pos = WA + V3(1.5f, 8.8f, 4.5f); S.spot.dir = norm(b1 + V3(-.4f, 1.5f, 0) - S.spot.pos); S.spot.col = V3(.9f, 1.05f, 1.15f) * .95f; S.spot.cosIn = std::cos(.4f); S.spot.cosOut = std::cos(.75f);
  S.points.push_back({WA + V3(1.0f, 5.5f, -6.8f), V3(.5f, 1.5f, 1.3f) * 1.5f, .04f}); S.points.push_back({mc + V3(.6f, 7.0f, 1.4f), V3(.9f, .25f, 1.4f) * (run ? 1.0f + .3f * std::sin(t * 13) : .2f), .1f}); S.points.push_back({WA + V3(-4, 6, 5), V3(.4f, .6f, .9f) * .7f, .03f});
  if (!behind && t > WAKE) { S.points.push_back({WA + V3(2, 6.5f, 4), V3(1.4f, 1.0f, .7f) * .4f, .04f}); S.spot.col = S.spot.col * .55f; }
  if (behind) { S.points.push_back({WA + V3(.6f, 5.5f, -3.4f), V3(1.1f, .9f, .8f) * .5f, .08f}); S.grain = .05f; S.vignette = .95f; }
  S.hemiSky = V3(.07f, .1f, .13f); S.hemiGround = V3(.03f, .04f, .05f); S.fogCol = V3(.02f, .05f, .07f); S.fogDen = .006f; S.beamDen = .04f; S.exposure = .92f;
}
void home(Scene& S, float t) {
  auto& o = S.parts; RoomOpt R; R.floorKind = FLOOR; R.floor = hex(0xa86a3a); R.wallKind = WALL; R.wallA = hex(0xe89a6a); R.wallB = hex(0xe08a5c); R.ceil = hex(0xe0d0b8); R.door = 0; R.doorOff = HALL.x - 80; R.doorW = 3.2f; R.doorH = 7; R.window = 1; R.winOff = -2; R.winW = 4; R.sky0 = hex(0x2a2a60); R.sky1 = hex(0x8a5a90);
  addRoom(o, HO, 7, 8, 9.2f, R);
  // hallway
  o.push_back(box(HO + V3(2.9f, -.2f, -11), V3(1.8f, .2f, 2.9f), hex(0x8a5a3a), WOOD)); for (int s = -1; s <= 1; s += 2) o.push_back(box(HO + V3(2.9f + s * 1.9f, 4, -11), V3(.2f, 4, 2.8f), hex(0x3a6a7a))); o.push_back(box(HO + V3(2.9f, 4, -13.8f), V3(1.8f, 4, .2f), hex(0x3a6a7a))); o.push_back(box(HO + V3(2.9f, 7.6f, -11), V3(1.8f, .2f, 2.9f), hex(0x3a4a50)));
  for (int s = -1; s <= 1; s += 2) o.push_back(box(HO + V3(2.9f + s * 1.7f, 3.5f, -7.85f), V3(.14f, 3.5f, .16f), hex(0xf4ece0))); o.push_back(box(HO + V3(2.9f, 7.1f, -7.85f), V3(1.84f, .14f, .16f), hex(0xf4ece0)));
  // the fridge and her note
  o.push_back(box(HO + V3(-2.2f, 3.5f, -7.0f), V3(1.35f, 3.5f, 1.0f), hex(0x3ab0b8), METAL, .2f)); o.push_back(box(HO + V3(-2.2f, 4.5f, -5.98f), V3(1.3f, .03f, .03f), hex(0x1a6a70))); for (int k = 0; k < 2; k++) o.push_back(box(HO + V3(-3.2f, k ? 5.3f : 3.5f, -5.9f), V3(.07f, .45f, .09f), hex(0xf0f0f0), METAL));
  Part n = P(V3(.72f, .72f, .02f), .005f, TR(HO + V3(-1.95f, 5.95f, -5.93f), rotZ(.06f)), hex(0xfff08a), NOTE, 2); o.push_back(n); o.push_back(box(HO + V3(-1.95f, 6.6f, -5.9f), V3(.1f, .1f, .05f), hex(0xe03030)));
  Part dr = sign(HO + V3(-2.5f, 3.4f, -5.94f), V3(.55f, .42f, .02f), -.0f, hex(0xffffff), hex(0xe04a3a), "MOM|DAD * ME"); dr.xf.m = rotZ(-.08f); o.push_back(dr);
  // table: letter (unopened mail pushed under a fruit bowl), sofa, picture, lamp
  o.push_back(box(TABLE + V3(0, 2.7f, 0), V3(1.6f, .12f, 1.4f), hex(0x7a4424), WOOD)); for (int s = -1; s <= 1; s += 2) for (int k = -1; k <= 1; k += 2) o.push_back(box(TABLE + V3(s * 1.4f, 1.3f, k * 1.2f), V3(.1f, 1.3f, .1f), hex(0x5a3018), WOOD));
  Part l = P(V3(.72f, .012f, .95f), .005f, TR(TABLE + V3(.5f, 2.84f, .35f), rotY(.18f)), hex(0xfafaf4), LETTERK, 2); l.pattern = 1; o.push_back(l); Part env = P(V3(.7f, .01f, .45f), .005f, TR(TABLE + V3(-.75f, 2.83f, .8f), rotY(-.5f)), hex(0xe8d8b8)); o.push_back(env); Part st = P(V3(.12f, .012f, .15f), .005f, TR(TABLE + V3(-.35f, 2.85f, .75f), rotY(-.5f)), hex(0xc02020)); o.push_back(st);
  Part bw = P(V3(.5f, .16f, .5f), .08f, T(TABLE + V3(-.7f, 3.0f, -.7f)), hex(0xf4f4f0)); bw.shape = 1; o.push_back(bw); for (int i = 0; i < 4; i++) o.push_back(P(V3(.17f, .17f, .17f), .16f, T(TABLE + V3(-.7f + .22f * std::cos(i * 1.6f), 3.25f, -.7f + .22f * std::sin(i * 1.6f))), hex(i % 2 ? 0xf07820 : 0xd82a2a)));
  o.push_back(box(HO + V3(5.8f, 1.0f, 2.0f), V3(1.1f, .9f, 2.8f), hex(0x2a7a70), FABRIC, .25f)); o.push_back(box(HO + V3(6.6f, 2.2f, 2.0f), V3(.4f, 1.3f, 2.8f), hex(0x2a7a70), FABRIC, .2f));
  o.push_back(box(HO + V3(.35f, 6.2f, -7.92f), V3(.75f, .95f, .06f), hex(0xc8983a), METAL)); { Look w = wifeL; bust(S, T(HO + V3(.35f, 6.2f, -7.84f)), .62f, .82f, w, hex(0x6ab0a0)); }
  float dim = t > FREEZE ? mixf(1, .55f, prog(t, FREEZE, FREEZE + .8f)) : 1;
  S.hasSpot = true; S.spot.pos = HO + V3(.5f, 9.0f, 4.0f); S.spot.dir = norm(HO + V3(0, 1.5f, -.8f) - S.spot.pos); S.spot.col = V3(1.25f, .95f, .65f) * .95f * dim; S.spot.cosIn = std::cos(.75f); S.spot.cosOut = std::cos(1.15f);
  S.points.push_back({HO + V3(2.9f, 6.2f, -11.5f), V3(.7f, 1.2f, 1.5f) * (t > BOY - .6f ? 1.6f : .6f), .05f}); S.points.push_back({HO + V3(-4.5f, 7, -3), V3(1.3f, .9f, .55f) * .6f * dim, .04f}); S.points.push_back({HO + V3(5, 6, -3), V3(.5f, .5f, 1.1f) * .7f, .03f}); S.points.push_back({HO + V3(-3, 6, 6), V3(.9f, .75f, .8f) * .45f, .025f});
  S.hemiSky = V3(.12f, .1f, .09f) * mixf(.65f, 1, dim); S.hemiGround = V3(.06f, .045f, .035f); S.fogDen = .003f; S.beamDen = 0; S.exposure = .84f; if (t > FREEZE) S.vignette = .8f;
}

// ---------------------------------------------------------------- people
Built suit(Scene& S, const Look& L, const Pose& p) { size_t i0 = S.parts.size(); Built b = put(S, "rich", L, p); S.parts[i0 + 2].textCol = hex(0xe0a820); return b; }
Scene build(float t) {
  Scene S; g_time = t; Look Ri = richL, W = wifeL, D = docL, L = sonL; Pose rp, wp, dp, sp;
  if (t < WARD) {   // ---------------- CLINIC
    clinic(S, t); float sick = 1; Ri = sickL; (void)sick; blinkFace(Ri.face, t, 3); blinkFace(D.face, t, 7);
    dp.pos = DOC0; dp.sit = 1; dp.armLp = -1.0f + .06f * std::sin(t * 2.7f); dp.armRp = -1.1f - .2f * std::max(0.f, std::sin(t * 1.9f)) * (speaking("L1", t) ? 1 : 0); dp.armLr = -.3f; dp.armRr = -.3f; dp.headPitch = .02f + .04f * std::sin(t * 1.6f); dp.headYaw = .06f * std::sin(t * 1.1f); D.face.mouthOpen = talk("L1", t) * .8f; D.face.lidTop = std::max(D.face.lidTop, .3f); D.face.browAngle = -.05f; D.face.mouthCurve = -.15f;
    if (t > CLIN && !(t > 7.35f && t < SIGNS)) put(S, "doc", D, dp);
    float cough = kf(t, {{1.5f, 0}, {1.7f, 1}, {2.0f, .4f}, {2.2f, 1}, {2.55f, 0}, {4.7f, 0}, {4.95f, 1}, {5.2f, .3f}}); rp.pos = RICH0; rp.yaw = PI; rp.sit = 1; rp.lean = .12f + .12f * cough + .02f * std::sin(t * 1.7f);
    float rd = prog(t, 7.6f, 7.9f), sg = kf(t, {{9.1f, 0}, {SIGNS, 1}}); rp.armRp = mixf(-.75f, -1.7f, cough); rp.armRr = -.55f * cough - .2f; rp.armLp = -.7f; rp.armLr = -.15f; rp.headPitch = .1f + .18f * cough + kf(t, {{5.4f, 0}, {5.8f, .3f}, {8.3f, .3f}, {8.55f, -.05f}, {9.2f, 0}, {9.5f, .3f}}); rp.headYaw = .05f * std::sin(t * 1.5f);
    if (t > SIGNS - .3f) { rp.armRp = mixf(-.75f, -1.22f, sg); rp.armRr = -.55f * sg; }
    Ri.face.lidTop = std::max({Ri.face.lidTop, .28f, .75f * cough}); Ri.face.lidBot = .14f; Ri.face.browAngle = .75f; Ri.face.browRaise = .15f; Ri.face.mouthCurve = -.75f; Ri.face.mouthOpen = std::max(talk("L0", t) * .8f, .35f * cough); Ri.face.tremble = .5f; Ri.face.gazeY = t > 5.4f && t < 8.4f ? -.6f : 0; Ri.face.gazeX = rd > 0 && t < 8.4f ? .35f * std::sin(t * 5) : 0;
    if (t > CLIN && !(t > 5.6f && t < 7.35f)) { if (t < SIGNS) suit(S, Ri, rp);
      else {   // only the signing hand
        V3 tip = SHEET + V3(.08f + .72f * prog(t, SIGNS + .2f, SIGNS + .8f), .02f, .72f + .05f * std::sin(t * 45)); auto& o = S.parts; o.push_back(P(V3(.035f, .5f, .035f), .02f, TR(tip + V3(.2f, .42f, .2f), rotZ(-.42f) * rotX(.42f)), hex(0x101014), METAL));
        Xf h = TR(tip + V3(.62f, .5f, .75f), rotY(.5f) * rotX(.22f)); o.push_back(P(V3(.36f, .3f, .36f), .1f, h, Ri.face.skin)); o.push_back(P(V3(.37f, .32f, .1f), .04f, h * T(V3(0, 0, .42f)), hex(0xf4f0ea))); o.push_back(P(V3(.4f, .35f, 1.2f), .06f, h * T(V3(0, 0, 1.65f)), Ri.top)); } }
    return S;
  }
  if (t < HOME || (t >= FLASH && t < FREEZE)) {   // ---------------- WARD
    bool behind = t >= FLASH; ward(S, t, behind); auto& o = S.parts;
    if (behind) {   // the volunteer
      wp.pos = WA + V3(2.6f, 2.0f, -4.9f); wp.yaw = PI / 2; wp.pitch = -PI / 2; wp.armLr = .12f; wp.armRr = .12f; wp.headYaw = .75f; W.face.browAngle = .9f; W.face.browRaise = .5f; W.face.lidTop = .2f; W.face.mouthCurve = -.6f; W.face.eyeScale = 1.1f; W.face.tremble = .6f; W.face.gazeX = .3f; Built b = put(S, "wife", W, wp); band(o, b.handL);
      for (int s = -1; s <= 1; s += 2) { Part d = P(V3(.035f, .15f, .012f), .01f, b.head * TR(V3(s * .22f, -.16f, .62f), rotY(s * .35f)), hex(0xa0e0ff)); d.emis = V3(.12f, .2f, .26f); o.push_back(d); }
      return S;
    }
    float cure = smooth(prog(t, WARD + .3f, WAKE - .2f)); Look M = richL; M.face.skin = mix3(sickL.face.skin, richL.face.skin, cure); M.hair = mix3(sickL.hair, richL.hair, cure); M.face.age = .45f * (1 - cure); M.top = hex(0x8ab4d8); M.pattern = 0; M.legs = hex(0x8ab4d8); M.shoes = M.face.skin; blinkFace(M.face, t, 3);
    // her silhouette behind the curtain; only a yellow sleeve, a bracelet and a hand on this side
    Pose q; q.pos = WA + V3(2.6f, 2.0f, -4.4f); q.yaw = PI / 2; q.pitch = -PI / 2; q.armLr = .1f; q.armRr = .1f; put(S, "dark", darkL, q);
    Xf arm = TR(WA + V3(1.55f, 2.35f, -2.1f), rotX(-1.35f)); Part sl = P(V3(.46f, .45f, .46f), .06f, arm * T(V3(0, .3f, 0)), wifeL.top); o.push_back(sl); o.push_back(P(V3(.44f, .3f, .44f), .08f, arm * T(V3(0, -.4f, 0)), wifeL.face.skin)); o.push_back(P(V3(.5f, .09f, .5f), .04f, arm * T(V3(0, -.12f, 0)), hex(0x18c8c0), METAL)); 
    if (t < WAKE) { rp.pos = WA + V3(2.6f, 2.0f, -.4f); rp.yaw = PI / 2; rp.pitch = -PI / 2; rp.armLr = rp.armRr = .08f; rp.headYaw = .55f; M.face.lidTop = 1; M.face.browAngle = .6f * (1 - cure); M.face.mouthCurve = -.5f * (1 - cure) - .1f; }
    else { float up = prog(t, WAKE, WAKE + .35f); rp.pos = WA + V3(-.2f, 0, -.6f); rp.sit = 1; rp.lean = -.2f + .24f * smooth(up); float lk = kf(t, {{WAKE + .3f, 0}, {WAKE + .6f, 1}}); rp.armLp = mixf(-.4f, -1.25f, lk); rp.armRp = mixf(-.4f, -1.2f, lk) + .05f * std::sin(t * 5); rp.armLr = rp.armRr = -.3f * lk; rp.headPitch = kf(t, {{WAKE, -.1f}, {WAKE + .4f, .3f}, {WAKE + .9f, .28f}, {WAKE + 1.15f, -.02f}}); M.face.eyeScale = 1.18f; M.face.browRaise = .8f; M.face.browAngle = .15f; M.face.mouthOpen = .3f; M.face.gazeY = t < WAKE + 1.0f ? -.6f : 0; M.face.lidTop = std::min(M.face.lidTop, .05f); M.face.mouthCurve = -.05f; }
    put(S, "rich", M, rp); return S;
  }
  // ---------------- HOME
  home(S, t); auto& o = S.parts; blinkFace(Ri.face, t, 3); blinkFace(W.face, t, 5); blinkFace(L.face, t, 9);
  {   // Richard
    float in = prog(t, HOME, HOME + 1.0f); V3 a = HO + V3(4.4f, 0, 5.0f); rp.pos = mix3(a, RD, smooth(in)); rp.yaw = in < 1 ? mixf(yawTo(a, RD), yawTo(RD, WF) + 2 * PI * 0, prog(in, .7f, 1)) : yawTo(RD, WF); float st = in > 0 && in < 1 ? std::sin(t * 11) * .5f : 0; rp.legLp = st; rp.legRp = -st; rp.armLp = -st * .7f - .1f; rp.armRp = st * .7f - .1f;
    float hold = kf(t, {{14.9f, 0}, {15.3f, 1}, {18.2f, 1}, {FREEZE + .5f, .0f}}); rp.armRp -= .12f * hold; rp.armLp -= .1f * hold; rp.headPitch = .06f; rp.headYaw = .04f * std::sin(t * 1.3f);
    float fz = prog(t, FREEZE - .9f, FREEZE - .3f), cry = kf(t, {{MUTE, 0}, {MUTE + .35f, 1}, {MUTE + .85f, .8f}, {MUTE + 1.15f, 0}}); Ri.face.browRaise = .25f + .4f * fz; Ri.face.browAngle = mixf(.2f, .85f, fz); Ri.face.eyeScale = 1.02f + .24f * fz; Ri.face.mouthCurve = -.1f - .6f * fz; Ri.face.mouthOpen = std::max({talk("L3", t), .95f * cry, .1f * fz}); Ri.face.tremble = .6f * fz;
    if (cry > 0) { rp.lean = .2f * cry; rp.armLp = mixf(rp.armLp, -.9f, cry); rp.armRp = mixf(rp.armRp, -.9f, cry); rp.armLr = .5f * cry; rp.armRr = .5f * cry; Ri.face.browAngle = -.3f * cry; }
    float tl = prog(t, MUTE + .95f, LETTER - .1f); rp.headYaw += .25f * tl * (t < BUZZ); Ri.face.gazeX = .8f * tl * (t < BUZZ);
    if (t >= BUZZ) {   // he turns away with the phone
      rp.pos = RPH; float tn = smooth(prog(t, BUZZ, BUZZ + .6f)); rp.yaw = mixf(-1.4f, -.12f, tn); rp.armRp = mixf(-.3f, -1.18f, tn); rp.armRr = -.42f * tn; rp.armLp = -.12f; rp.armLr = 0; rp.lean = .05f; rp.headPitch = .3f * tn; Ri.face.gazeY = -.6f; Ri.face.mouthCurve = -.75f; Ri.face.browAngle = .9f; Ri.face.lidTop = std::max(Ri.face.lidTop, .1f); Ri.face.mouthOpen = .12f;
      float he = kf(t, {{BACK + .2f, 0}, {BACK + .5f, 1}, {THUMB - .1f, .9f}}); if (t > BOY) { rp.headPitch = .3f - .28f * he; rp.headYaw = .45f * he; Ri.face.gazeX = .9f * he; Ri.face.gazeY = -.5f * (1 - he); Ri.face.eyeScale = 1.3f; }
    }
    bool soloW = (t >= 15.4f && t < 17.85f) || (t >= 18.6f && t < FLASH) || (t >= NOSE && t < MUTE); if (t >= 15.4f && t < 17.85f) { rp.armLp = -.15f; rp.armRp = -.2f; }
    if (!soloW) { size_t r0 = S.parts.size(); Built b = suit(S, Ri, rp);
    if (t >= BUZZ) { V3 h = b.handR * V3(-.25f, -.05f, .9f); Xf f = facing(h, b.headPos + V3(-.1f, .25f, .2f)); bool ins = (t >= MSG && t < BOY) || t >= THUMB; BUILT["phone"].head = f; if (ins) { S.parts.resize(r0); auto& o = S.parts; o.push_back(P(V3(.42f, .4f, .2f), .12f, f * T(V3(-.32f, -.62f, -.3f)), Ri.face.skin)); for (int k = 0; k < 3; k++) o.push_back(P(V3(.1f, .1f, .16f), .08f, f * TR(V3(-.57f, -.38f - .21f * k, -.02f), rotY(-.25f)), Ri.face.skin)); o.push_back(P(V3(.44f, .1f, .24f), .05f, f * T(V3(-.36f, -1.06f, -.34f)), hex(0xf4f0ea))); o.push_back(P(V3(.5f, .8f, .3f), .06f, f * T(V3(-.4f, -1.9f, -.4f)), Ri.top)); }
      float pr = prog(t, THUMB + .3f, 33.95f); phone(S, f, t > BUZZ + .45f, t > 33.9f);
      if (ins) S.points.push_back({f * V3(0, .4f, 2.2f), V3(.5f, .6f, .7f) * .5f, .1f});
      if (t >= THUMB || (t > MSG + 1.2f && t < BOY)) { float k = t >= THUMB ? pr : 0; Xf th = f * TR(V3(mixf(.62f, .26f, smooth(k)), mixf(-.86f, -.62f, smooth(k)), mixf(.5f, .15f, k * k) + .015f * std::sin(t * 23)), rotZ(.75f) * rotX(-.25f)); o.push_back(P(V3(.115f, .26f, .1f), .095f, th, Ri.face.skin)); o.push_back(P(V3(.075f, .09f, .02f), .02f, th * T(V3(0, .15f, .09f)), hex(0xf8d8c4))); } }
    }
  }
  {   // Claire
    float run = prog(t, HOME + .15f, HOME + 1.15f); V3 a = HO + V3(-2.6f, 0, -4.2f); wp.pos = mix3(a, WF, smooth(run)); wp.yaw = run < 1 ? mixf(yawTo(a, WF), yawTo(WF, RD), smooth(prog(run, .6f, 1))) : yawTo(WF, RD); float st = run > 0 && run < 1 ? std::sin(t * 14) * .6f : 0; wp.legLp = st; wp.legRp = -st;
    float hug = kf(t, {{HOME + .9f, 0}, {15.2f, 1}, {18.7f, 1}, {FREEZE, .55f}, {NOSE + .4f, .3f}}); wp.armLp = -st * .7f - 1.25f * hug; wp.armRp = st * .7f - 1.3f * hug - .05f * std::sin(t * 6) * hug; wp.armLr = -.1f; wp.armRr = -.1f; wp.headYaw = .04f * std::sin(t * 1.9f); wp.headPitch = -.04f + .05f * std::sin(t * 2.3f); wp.lean = .05f;
    W.face.mouthOpen = talk("L2 L4", t) * .9f; W.face.browAngle = .8f; W.face.browRaise = .6f; W.face.mouthCurve = -.12f; W.face.lidBot = .16f; W.face.eyeScale = 1.08f; W.face.blush = .4f; if (t > 18.6f) W.face.mouthCurve = -.35f;
    float nb = prog(t, NOSE + .15f, NOSE + .85f), hn = kf(t, {{NOSE + .75f, 0}, {NOSE + 1.1f, 1}, {BUZZ, 1}}); W.face.skin = mix3(wifeL.face.skin, hex(0xa08a78), .9f * prog(t, NOSE, NOSE + 1.3f)); if (t > NOSE) { W.face.mouthCurve = -.6f; W.face.lidTop = std::max(W.face.lidTop, .25f); W.face.mouthOpen = .15f; wp.headPitch = .1f * hn; }
    if (hn > 0) { wp.armLp = mixf(wp.armLp, -.95f, hn); wp.armLr = -.55f * hn; wp.armRp = mixf(wp.armRp, -.2f, hn); }
    if (t >= BUZZ) { wp.pos = HO + V3(-2.0f, 0, -1.6f); wp.kneel = 1; wp.yaw = .7f; wp.armLp = wp.armRp = -1.75f; wp.armLr = wp.armRr = -.75f; wp.lean = .3f; wp.headPitch = .45f + .05f * std::sin(t * 7); W.face.lidTop = .8f; }
    bool soloR = (t >= 17.85f && t < 18.6f) || (t >= FREEZE && t < NOSE); if (t >= 15.4f && t < 17.85f) { wp.armLp = -1.0f - .06f * std::sin(t * 9); wp.armLr = .1f; wp.armRp = -.5f; }
    if ((t < BOY || t >= BACK) && !soloR) { Built b = put(S, "wife", W, wp); band(o, b.handL);
      if (t > 15.0f && t < NOSE + .1f) for (int s = -1; s <= 1; s += 2) { float dr = std::fmod(t * .9f + s * .3f + 2, 1.f); Part d = P(V3(.035f, .13f, .012f), .01f, b.head * TR(V3(s * .26f, -.08f - .22f * dr, .6f), rotY(s * .4f)), hex(0xa0e0ff)); d.emis = V3(.12f, .2f, .26f); o.push_back(d); }
      if (nb > 0) for (int k = 0; k < 3; k++) { float a = (k - 1) * .82f; Part d = P(V3(.026f, .03f + .025f * nb, .012f), .011f, b.head * R(rotY(a)) * T(V3(0, .3f - (k == 1 ? .26f : .5f) * nb, .65f)), hex(0x9ad8f0)); d.spec = .6f; o.push_back(d); }   // a cold sweat, no blood
      // the hospital bill she could pay at last
      if (t < 17.85f && t > HOME) { Part bill = sign(V3(), V3(.62f, .78f, .015f), 0, hex(0xfafaf4), hex(0x0a8a4a), "LEO|TREATMENT|PAID"); bill.xf = facing(b.handL * V3(0, -.3f, .7f), HO + V3(2.4f, 5.0f, 3.6f), .06f); o.push_back(bill); } }
  }
  if (t > BUZZ) {   // Leo in the hallway door
    sp.pos = HALL + V3(-.1f, 0, .15f * prog(t, BOY, BACK)); sp.scale = .72f; sp.yaw = -.22f; sp.headYaw = kf(t, {{30.0f, 0}, {30.8f, -.35f}, {31.4f, -.1f}}); sp.headRoll = .06f; sp.armLp = -.1f; sp.armRp = -.25f; sp.armRr = .05f; L.face.browAngle = .9f; L.face.browRaise = .5f; L.face.mouthCurve = -.5f; L.face.mouthOpen = talk("L6", t) * .85f; L.face.eyeScale = 1.15f;
    if (t > BOY - .4f) { Built b = put(S, "leo", L, sp); Xf h = b.handR * T(V3(0, -.35f, .1f)); V3 br = hex(0xb87838);   // his bear
      o.push_back(P(V3(.3f, .34f, .24f), .2f, h * T(V3(0, -.3f, 0)), br, FABRIC)); o.push_back(P(V3(.26f, .24f, .24f), .2f, h * T(V3(0, .2f, 0)), br, FABRIC)); for (int s = -1; s <= 1; s += 2) { o.push_back(P(V3(.1f, .1f, .07f), .07f, h * T(V3(s * .2f, .44f, 0)), br * .8f, FABRIC)); o.push_back(P(V3(.12f, .2f, .12f), .1f, h * T(V3(s * .2f, -.7f, 0)), br * .9f, FABRIC)); o.push_back(P(V3(.035f, .035f, .02f), .02f, h * T(V3(s * .1f, .24f, .24f)), hex(0x101010))); } }
  }
  return S;
}
