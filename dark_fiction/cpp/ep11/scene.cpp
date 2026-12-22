// EP 11 — LIE DETECTOR. Dinner, a toy that knows the truth, and a father who is number four.
#include "meta.hpp"
#include "lines.hpp"
#include "../episode.hpp"

const V3 DAD(0, 0, -2.9f), GIRL(0, 0.95f, 2.9f), MOM0(8.6f, 0, 2.6f), MOM1(1.35f, 0, 4.6f), DET(-.55f, 2.7f, -.35f), FRAME(-2.15f, 2.7f, -.55f), BDOOR(3.5f, 0, -7.95f), SH(60, 0, 0);
const float RED = 10.5f, G2 = 16.05f, M0 = 18.1f, M3E = 20.5f, MIN = 21.3f;
Look dadL[5], girlL, momL;   // dadL[0] = the original, 1..4 = the copies

Part cyl(V3 c, float r, float h, V3 col, int kind = PLAIN, float e = .04f) { Part p = P(V3(r, h, r), e, T(c), col, kind); p.shape = 1; return p; }
Part ball(V3 c, float r, V3 col) { return P(V3(r, r, r), r * .98f, T(c), col, PLAIN, 6); }
bool isRed(float t) { return t < 1.25f || (t >= RED && t < G2) || (t >= M0 && t < M3E); }
int whoSits(float t) { return t >= M0 && t < M3E ? 1 + std::min(2, (int)((t - M0) / .8f)) : 4; }

void setup() {
  // DAD: peach skin, sandy hair and beard, blue cardigan. The earlier ones wear red, green and violet
  const uint32_t tops[] = {0xe8b020, 0xc83028, 0x2f9a48, 0x8a48c0, 0x2a6ad8};
  for (int i = 0; i < 5; i++) { Look& L = dadL[i]; L.face.skin = hex(0xf0b88a); L.hairStyle = H_SHORT; L.hair = hex(0xc08a3c); L.beard = B_FULL; L.beardCol = hex(0xc08a3c); L.face.brow = hex(0x8a5a20);
    L.top = hex(tops[i]); L.top2 = hex(0xf4f0e4); L.pattern = 1; L.legs = hex(0x5a4a38); L.shoes = hex(0x2a1a10); }
  dadL[1].face.skin = hex(0xe8c8a8); dadL[1].face.browThick = .035f; dadL[1].hairStyle = H_SIDE;                 // each one slightly wrong
  dadL[2].face.skin = hex(0xe0a070); dadL[2].face.mouthW = .36f; dadL[2].beard = B_MOUSTACHE;
  dadL[3].face.skin = hex(0xf4bca0); dadL[3].face.browThick = .085f; dadL[3].hair = dadL[3].beardCol = hex(0xa06a30);
  // LILY, 9: brown skin, black pigtails with yellow ties, pink striped top. She never blinks
  girlL.face.skin = hex(0xc4845a); girlL.face.female = true; girlL.face.lipCol = hex(0xc05868); girlL.hairStyle = H_PIGTAILS; girlL.hair = hex(0x1c1212); girlL.hat = HAT_HEADBAND; girlL.hatCol = hex(0xffd428);
  girlL.top = hex(0xf46aa8); girlL.top2 = hex(0xffe0ec); girlL.pattern = 6; girlL.legs = hex(0x4a5ab0); girlL.shoes = hex(0xf0f0f0);
  // MOM: same brown skin, black bob, emerald dress, gold earrings, wine lips
  momL.face.skin = hex(0xb87a50); momL.face.female = true; momL.face.lipCol = hex(0x9a1838); momL.hairStyle = H_BOBCUT; momL.hair = hex(0x181014);
  momL.top = hex(0x10a070); momL.top2 = hex(0x0a7050); momL.pattern = 7; momL.legs = hex(0x0a7050); momL.shoes = hex(0x181818);

  auto B = [](const char* n) { return BUILT[n]; };
  auto dadFront = [=](float t, float a, float b, float d0, float d1) { float p = prog(t, a, b); return lookCam(DAD + V3(.9f, 4.95f, mixf(d0, d1, p)), DAD + V3(0, 4.05f, 0), 46); };
  auto girlFront = [=](float t, float a, float b, float d0, float d1, float sx) { Built g = B("girl"); float p = prog(t, a, b); return lookCam(g.headPos + V3(sx, .35f, -mixf(d0, d1, p)), g.headPos - V3(0, .35f, 0), 44); };
  // ---- HOOK: the bulb is red, the wire goes to his finger, then his face
  shot(0, 1.9f, [=](float t) { float p = smooth(prog(t, .35f, 1.6f)); return lookCam(lerpV(DET + V3(.5f, 1.2f, 2.6f), DET + V3(.95f, 2.3f, 2.5f), p), lerpV(DET + V3(-.1f, .75f, 0), DET + V3(.35f, 1.45f, -1.5f), p), mixf(46, 60, p)); });
  // dinner: the whole room
  shot(1.9f, 3.75f, [=](float t) { float p = prog(t, 1.9f, 3.75f); return lookCam(lerpV(V3(-4.6f, 8.3f, 7.4f), V3(-3.7f, 7.8f, 7.0f), p), V3(.45f, 3.2f, -1.4f), 62); });
  // L1 L2
  shot(3.75f, 5.15f, [=](float t) { return girlFront(t, 3.75f, 5.15f, 3.5f, 3.1f, -.5f); });
  shot(5.15f, 6.9f, [=](float t) { return dadFront(t, 5.15f, 6.9f, 5.2f, 4.7f); });
  // GREEN
  shot(6.9f, 7.85f, [=](float t) { float p = prog(t, 6.9f, 7.85f); return lookCam(DET + V3(.6f, 1.3f, mixf(3.2f, 2.8f, p)), DET + V3(0, .55f, 0), 46); });
  // L3 L4
  shot(7.85f, 9.55f, [=](float t) { return girlFront(t, 7.85f, 9.55f, 3.0f, 2.3f, .35f); });
  shot(9.55f, RED, [=](float t) { return dadFront(t, 9.55f, RED, 4.3f, 4.1f); });
  // RED: the room turns
  shot(RED, 11.8f, [=](float t) { float p = prog(t, RED, 11.8f); return lookCam(lerpV(V3(4.8f, 7.4f, 7.2f), V3(4.2f, 7.0f, 6.6f), p), V3(-.5f, 3.2f, -1.0f), 60); });
  shot(11.8f, 12.75f, [=](float t) { return girlFront(t, 11.8f, 12.75f, 2.4f, 2.1f, 0); });
  // L5
  shot(12.75f, 14.4f, [=](float t) { return dadFront(t, 12.75f, 14.4f, 4.6f, 4.0f); });
  // L6: from behind him, the number on his neck
  shot(14.4f, 16.0f, [=](float t) { Built d = B("dad"); float p = prog(t, 14.4f, 16.0f); V3 c = d.headPos + lerpV(V3(-1.8f, .5f, -4.3f), V3(-1.7f, .4f, -3.9f), p); return lookCam(c, c + V3(.30f, -.07f, .95f), 56); });
  // GREEN again
  shot(16.0f, 16.85f, [=](float t) { float p = prog(t, 16.0f, 16.85f); return lookCam(DET + V3(-.7f, 1.5f, mixf(2.9f, 2.5f, p)), DET + V3(.1f, .7f, 0), 46); });
  // L7
  shot(16.85f, M0, [=](float t) { return dadFront(t, 16.85f, M0, 4.3f, 3.9f); });
  // L8: the others, the same chair, the same question
  shot(M0, M3E, [=](float t) { float p = std::fmod(t - M0, .8f) / .8f; return dadFront(p, 0, 1, 4.7f, 4.4f); });
  // GREEN on the whole table
  shot(M3E, 21.4f, [=](float t) { float p = prog(t, M3E, 21.4f); return lookCam(lerpV(V3(-1.2f, 7.6f, 7.2f), V3(-1.0f, 7.2f, 6.6f), p), V3(.1f, 3.0f, -1.2f), 56); });
  // mom comes in
  shot(21.4f, 22.7f, [=](float t) { Built m = B("mom"); float p = prog(t, 21.4f, 22.7f); return lookCam(lerpV(V3(-3.6f, 5.6f, .4f), V3(-3.3f, 5.4f, .7f), p), V3(mixf(3.4f, .9f, smooth(p)), 3.5f, 3.9f), 56); });
  // L9: her hand on the child's hair, both look at him
  shot(22.7f, 24.35f, [=](float t) { float p = prog(t, 22.7f, 24.35f); return lookCam(lerpV(V3(-.6f, 5.1f, -2.0f), V3(-.4f, 5.0f, -1.5f), p), V3(.6f, 4.0f, 3.6f), 54); });
  // L10 "Yes, Mom."
  shot(24.35f, 25.7f, [=](float t) { return girlFront(t, 24.35f, 25.7f, 2.7f, 2.4f, -.4f); });
  shot(25.7f, 26.75f, [=](float t) { return dadFront(t, 25.7f, 26.75f, 4.0f, 3.7f); });
  // the photo at the fourth plate: the first one
  shot(26.75f, 28.0f, [=](float t) { float p = prog(t, 26.75f, 28.0f); return lookCam(FRAME + lerpV(V3(-.5f, 1.5f, 3.7f), V3(-.35f, 1.35f, 3.1f), p), FRAME + V3(.12f, .6f, .1f), 46); });
  // the wall: four years, four fathers
  shot(28.0f, 29.3f, [=](float t) { float p = prog(t, 28.0f, 29.3f); return lookCam(V3(-2.0f, 6.9f, mixf(.5f, -.3f, p)), V3(-2.1f, 5.7f, -7.9f), 53); });
  // L11
  shot(29.3f, 31.0f, [=](float t) { Built m = B("mom"); float p = prog(t, 29.3f, 31.0f); return lookCam(m.headPos + V3(1.7f, .5f, mixf(-4.7f, -4.2f, p)), m.headPos + V3(.3f, -.75f, 0), 48); });
  shot(31.0f, 33.05f, [=](float t) { V3 c = BUILT["tab"].headPos; V3 n = BUILT["tab"].head.m * V3(0, 0, 1); float p = prog(t, 31.0f, 33.05f); return lookCam(c + n * mixf(2.35f, 2.2f, p), c, 66); });
  // knocking under the floor
  shot(33.05f, 34.0f, [=](float t) { float p = prog(t, 33.05f, 34.0f); return lookCam(lerpV(V3(2.0f, 5.7f, 3.0f), V3(1.8f, 5.5f, 2.4f), p), V3(1.05f, 3.9f, -4.9f), 58); });
  // the shelf
  shot(34.0f, END, [=](float t) { float p = std::pow(prog(t, 34.0f, 37.2f), .8f); return lookCam(SH + lerpV(V3(-1.0f, 7.4f, 17.6f), V3(.0f, 7.0f, 15.2f), p), SH + V3(0, 5.9f, 0), 55); });
}

// ---------------------------------------------------------------- props
void bust(std::vector<Part>& o, const Look& L, Xf at, float sc) {   // a flat relief of a character for photographs, waist at the origin
  LOOKPOOL.push_back(L); std::vector<Part> tmp; Pose p; buildChar(tmp, LOOKPOOL.back(), p);
  M3 m; m.c0 = V3(sc, 0, 0); m.c1 = V3(0, sc, 0); m.c2 = V3(0, 0, sc * .08f); Xf g = at * TR(V3(), m) * T(V3(0, -2.0f, 0));
  for (size_t i = 2; i < tmp.size(); i++) { tmp[i].xf = g * tmp[i].xf; tmp[i].noShadow = true; o.push_back(tmp[i]); }
}
void photo(std::vector<Part>& o, Xf at, float w, float h, V3 bg, const Look* dad, bool family) {
  o.push_back(P(V3(w + .1f, h + .1f, .05f), .03f, at, hex(0xc89a3c), WOOD, 2));
  o.push_back(P(V3(w, h, .03f), .01f, at * T(V3(0, 0, .04f)), bg, PLAIN, 1));
  float s = family ? h * .43f : h * .42f;
  if (family) { bust(o, momL, at * T(V3(w * .48f, -h, .1f)), s * .94f); Look g = girlL; bust(o, *dad, at * T(V3(-w * .4f, -h, .13f)), s); bust(o, g, at * T(V3(w * .08f, -h, .22f)), s * .66f); }
  else bust(o, *dad, at * T(V3(0, -h, .12f)), s);
}
void chair(std::vector<Part>& o, V3 p, float yaw, V3 col, float cushion = 0) {
  Xf x = TR(p, rotY(yaw)); o.push_back(P(V3(1.0f, .12f, .8f), .05f, x * T(V3(0, 1.36f, .1f)), col, WOOD, 3));
  for (int k = -1; k <= 1; k++) o.push_back(P(V3(.12f, 1.2f, .08f), .04f, x * T(V3(k * .7f, 2.6f, -.75f)), col, WOOD, 2)); o.push_back(P(V3(1.0f, .2f, .1f), .06f, x * T(V3(0, 3.75f, -.75f)), col, WOOD, 3));
  for (int a = -1; a <= 1; a += 2) for (int b = -1; b <= 1; b += 2) o.push_back(P(V3(.1f, .66f, .1f), .03f, x * T(V3(a * .8f, .66f, .1f + b * .6f)), col, WOOD, 2));
  if (cushion > 0) o.push_back(P(V3(.85f, cushion / 2, .7f), .1f, x * T(V3(0, 1.48f + cushion / 2, .1f)), hex(0xd84a30), FABRIC, 4));
}
void plate(std::vector<Part>& o, V3 p) { o.push_back(cyl(p, .56f, .035f, hex(0xffffff))); o.push_back(cyl(p + V3(0, .04f, 0), .38f, .02f, hex(0xdfe4ea)));
  o.push_back(P(V3(.24f, .1f, .16f), .09f, T(p + V3(-.06f, .14f, .04f)), hex(0x9a4a1c), PLAIN, 5)); for (int k = 0; k < 4; k++) o.push_back(ball(p + V3(.2f, .1f, -.15f + k * .1f), .06f, hex(0x4ab030)));
  o.push_back(P(V3(.03f, .015f, .4f), .01f, T(p + V3(.72f, 0, 0)), hex(0xd8dce0), METAL, 1)); }

void dining(Scene& S, float t) {
  auto& o = S.parts; bool red = isRed(t);
  RoomOpt R; R.floorKind = FLOOR; R.floor = hex(0x7a4826); R.wallKind = WALL; R.wallA = hex(0x2c6a72); R.wallB = hex(0x255a64); R.ceil = hex(0x2a2a2c); R.door = 1; R.doorOff = 2.6f; R.doorW = 3.4f; R.doorH = 7.2f;
  addRoom(o, V3(0, 0, 0), 8, 8, 9.5f, R);
  // the kitchen glow behind the doorway
  { Part k = box(V3(10.4f, 4, 2.6f), V3(.1f, 5, 3), hex(0xffe0a8)); k.emis = V3(.75f, .55f, .3f); o.push_back(k); }
  Part rug = box(V3(0, .03f, 0), V3(4.6f, .03f, 4.8f), hex(0xa8402c), RUG, .02f, 2); rug.col2 = hex(0x2a3a5a); o.push_back(rug);
  // table
  o.push_back(box(V3(0, 2.52f, 0), V3(3.0f, .13f, 1.75f), hex(0xa0622e), WOOD, .06f)); for (int a = -1; a <= 1; a += 2) for (int b = -1; b <= 1; b += 2) o.push_back(box(V3(a * 2.7f, 1.2f, b * 1.45f), V3(.14f, 1.2f, .14f), hex(0x7a4820), WOOD));
  o.push_back(box(V3(0, 2.66f, 0), V3(.8f, .012f, 1.74f), hex(0xf0e4c8), FABRIC, .01f));
  V3 ch = hex(0x8a5226); chair(o, DAD, 0, ch); chair(o, V3(0, 0, 2.95f), PI, ch, .52f); chair(o, V3(4.0f, 0, .2f), -PI / 2, ch); chair(o, V3(-4.0f, 0, .2f), PI / 2, ch);
  // three plates: hers, mom's, and one for a photograph. None for him
  plate(o, V3(.35f, 2.7f, 1.05f)); plate(o, V3(2.2f, 2.7f, .1f)); plate(o, V3(-2.1f, 2.7f, .5f));
  photo(o, TR(FRAME + V3(0, .78f, 0), rotY(.12f) * rotX(-.12f)), .62f, .72f, hex(0xbfd8ea), &dadL[0], false);
  o.push_back(P(V3(.5f, .05f, .02f), .01f, TR(FRAME + V3(0, .78f, 0), rotY(.12f) * rotX(-.12f)) * TR(V3(-.36f, .46f, .11f), rotZ(.8f)), hex(0x101014), PLAIN, 1));   // mourning ribbon
  { V3 c = FRAME + V3(.95f, .22f, -.1f); o.push_back(cyl(c, .1f, .24f, hex(0xf4ecd8))); Part f = ball(c + V3(0, .34f, 0), .07f, hex(0xffc050)); f.emis = V3(2.0f, 1.1f, .35f) * (.85f + .15f * std::sin(t * 17)); o.push_back(f); }
  // the toy: yellow box, big bulb, wire
  Xf d = TR(DET, rotY(.12f)); V3 on = red ? V3(2.6f, .06f, .06f) : V3(.08f, 2.1f, .3f);
  float pulse = red ? .85f + .15f * std::sin(t * 14) : .9f + .1f * std::sin(t * 4); for (float g : {1.3f, 6.95f, G2, 20.55f}) if (t > g && t < g + .5f) pulse += .8f * (1 - (t - g) / .5f); if (t > RED && t < RED + .6f) pulse += .9f * (1 - (t - RED) / .6f);
  o.push_back(P(V3(.72f, .3f, .45f), .1f, d * T(V3(0, .3f, 0)), hex(0xffc81c), PLAIN, 5)); o.push_back(cyl(DET + V3(0, .63f, 0), .3f, .06f, hex(0x2a2a30), METAL));
  Part b = ball(DET + V3(0, .98f, 0), .36f, red ? hex(0xff2020) : hex(0x30ff60)); b.emis = on * pulse * .75f; b.noShadow = true; o.push_back(b);
  Part lb = sign(V3(), V3(.6f, .13f, .02f), 0, hex(0x1a2a5a), hex(0xffffff), "TRUTH TOY"); lb.xf = d * T(V3(0, .34f, .45f)); o.push_back(lb);
  for (int k = 0; k < 2; k++) { Part q = P(V3(.07f, .05f, .07f), .03f, d * TR(V3(k ? .5f : -.5f, .13f, .45f), rotX(PI / 2)), k ? hex(0xe02020) : hex(0x20b040)); q.shape = 1; o.push_back(q); }
  // photographs on the back wall
  const uint32_t bgs[] = {0xe8c8a0, 0xa8d0e0, 0xd8b8d8, 0xc0d8a8};
  for (int i = 0; i < 4; i++) { V3 c(i % 2 ? -.95f : -3.25f, i < 2 ? 7.35f : 5.05f, -7.9f); photo(o, TR(c, rotZ(i == 2 ? .03f : i == 1 ? -.02f : 0)), 1.0f, .98f, hex(bgs[i]), &dadL[i + 1], true); }
  // the basement door: bolted from this side, light under it
  float sh = (t > 33.1f && t < 34) ? .05f * std::sin(t * 70) * std::exp(-4 * std::fmod(t - 33.15f + .25f, .25f)) : 0;
  o.push_back(box(BDOOR + V3(0, 3.4f, 0), V3(1.65f, 3.5f, .08f), hex(0x3a2212), WOOD)); o.push_back(box(BDOOR + V3(sh, 3.3f, .1f), V3(1.4f, 3.2f, .1f), hex(0x6a4022), WOOD));
  for (int k = 0; k < 3; k++) { o.push_back(box(BDOOR + V3(-1.0f, 2.2f + k * 1.5f, .26f), V3(.7f, .1f, .07f), hex(0x9aa0a8), METAL)); o.push_back(box(BDOOR + V3(-1.05f + sh, 1.95f + k * 1.5f, .34f), V3(.18f, .2f, .08f), hex(0xd8a020), METAL, .04f)); }
  o.push_back(sign(BDOOR + V3(.15f, 6.0f, .24f), V3(.95f, .24f, .03f), 0, hex(0xf0e4c8), hex(0x501010), "BASEMENT"));
  Part un = box(BDOOR + V3(0, .06f, .22f), V3(1.35f, .05f, .03f), hex(0xff6030)); un.emis = V3(1.8f, .5f, .15f) * (t > 33 ? 1.5f : .6f); o.push_back(un);
  // pendant lamp
  Part lampS = cyl(V3(0, 7.9f, .3f), .85f, .3f, hex(0xe0602a), PLAIN, .2f); lampS.noShadow = true; o.push_back(lampS); Part lb2 = ball(V3(0, 7.55f, .3f), .3f, hex(0xffe8c0)); lb2.noShadow = true; float lampK = red ? .22f : 1.f; lb2.emis = V3(2.0f, 1.5f, .8f) * lampK; o.push_back(lb2);
  o.push_back(cyl(V3(0, 8.9f, .3f), .03f, .8f, hex(0x101010)));
  // ---- light
  S.hasSpot = true; S.spot.pos = V3(-3.6f, 9.0f, 3.8f); S.spot.dir = norm(V3(.3f, 1.8f, -1.6f) - S.spot.pos); S.spot.cosIn = std::cos(.55f); S.spot.cosOut = std::cos(.95f); S.spot.col = V3(1.25f, .92f, .6f) * (.8f * lampK);
  S.points.push_back({V3(.4f, 6.9f, .2f), V3(1.3f, .92f, .58f) * (.85f * lampK), .06f});
  S.points.push_back({DET + V3(.1f, 1.5f, .2f), (red ? V3(2.4f, .10f, .08f) : V3(.12f, 1.0f, .22f)) * (pulse * (red ? .85f : .42f)), .05f});
  if (red) { S.points.push_back({V3(0, 7.5f, 5.5f), V3(1.3f, .12f, .1f) * .55f, .03f}); S.points.push_back({V3(0, 7.5f, -5.0f), V3(1.3f, .12f, .1f) * .4f, .03f}); }
  S.points.push_back({V3(7.2f, 5.0f, 2.8f), V3(1.3f, .95f, .55f) * .5f, .07f});
  S.points.push_back({BDOOR + V3(0, .6f, 1.2f), V3(1.6f, .45f, .15f) * (t > 33 ? 1.2f : .35f), .3f});
  S.hemiSky = red ? V3(.09f, .03f, .04f) : V3(.10f, .10f, .12f); S.hemiGround = V3(.04f, .03f, .03f); S.fogCol = red ? V3(.05f, .008f, .008f) : V3(.02f, .025f, .03f); S.fogDen = .006f; S.beamDen = .05f; S.exposure = .92f;
  if (t >= M0 && t < M3E) { S.grain = .05f; S.vignette = .9f; }
}
// the basement: four compartments on a rack, like stock
void shelf(Scene& S, float t) {
  auto& o = S.parts; RoomOpt R; R.floorKind = CONCRETE; R.floor = hex(0x3a3e44); R.wallKind = BRICK; R.wallA = hex(0x4a3430); R.wallB = hex(0x241a18); R.ceil = hex(0x14161a);
  addRoom(o, SH + V3(0, 0, 6), 9, 12, 15, R); V3 st = hex(0x7a8894);
  const float W = 2.25f, H = 6.1f;
  for (int y = 0; y <= 2; y++) { o.push_back(box(SH + V3(0, .25f + y * H, 0), V3(2 * W, .14f, 1.5f), st, METAL)); }
  for (int x = -1; x <= 1; x++) o.push_back(box(SH + V3(x * W * 2, 6.3f, 0), V3(.12f, 6.3f, 1.5f), st, METAL));
  o.push_back(box(SH + V3(0, 6.3f, -1.5f), V3(2 * W, 6.3f, .06f), hex(0x1c2428), METAL));
  float last = t > 36.3f ? (t < 36.42f || (t > 36.5f && t < 36.56f) ? .5f : 1.f) : 0.f;
  for (int i = 0; i < 4; i++) { V3 c = SH + V3(i % 2 ? W : -W, i < 2 ? .4f + H : .4f, 0); char s[16]; snprintf(s, 16, "DAD %d", i + 1);
    bool dark = i == 3; Part l = sign(c + V3(0, 5.55f, 1.55f), V3(1.25f, .34f, .04f), 0, dark ? hex(0xfff0d0) : hex(0xf0c020), hex(0x18120c), s); if (dark) l.emis = V3(.12f, .10f, .06f) * last; o.push_back(l);
    if (!dark) { Part g = box(c + V3(0, 2.6f, 1.45f), V3(W - .15f, 2.6f, .02f), hex(0xc8e4f0), PLAIN, .01f, 1); g.alpha = .13f; g.noShadow = true; o.push_back(g); Part rs = sign(c + V3(0, .35f, 1.58f), V3(1.1f, .22f, .02f), 0, hex(0xc02020), hex(0xffffff), "DEFECTIVE"); o.push_back(rs); }
    S.points.push_back({c + V3(0, 4.9f, 2.3f), (dark ? V3(1.5f, 1.2f, .75f) * (.95f * last) : V3(.6f, 1.05f, 1.1f) * (1.15f + .12f * std::sin(t * 9 + i * 2))), .16f}); }
  S.points.push_back({SH + V3(0, 1.0f, 6.0f), V3(1.3f, .35f, .15f) * .5f, .05f}); S.hemiSky = V3(.08f, .1f, .11f); S.hemiGround = V3(.03f, .02f, .02f); S.fogCol = V3(.012f, .016f, .02f); S.fogDen = .008f; S.exposure = .95f;
  const char* key[3] = {"L12", "L13", "L14"};
  for (int i = 0; i < 3; i++) { Look L = dadL[i + 1]; Pose p; p.pos = SH + V3(i % 2 ? W : -W, i < 2 ? .4f + H : .4f, -.15f); p.scale = .93f; float m = talk(key[i], t); if (i < 2) m = std::max(m, talk("L14", t) * .8f); if (i == 0) m = std::max(m, talk("L13", t) * .8f);
    L.face.skin = mix3(L.face.skin, hex(0xa8b4b4), .45f); L.face.mouthOpen = m; L.face.browAngle = 1; L.face.browRaise = 0; L.face.lidTop = 0; L.face.eyeScale = 1.18f; L.face.lidBot = .1f; L.face.mouthCurve = -.7f; L.face.tremble = .6f;
    if (i == 0) L.face.blind = true;
    float s = std::sin(t * 1.4f + i * 2); p.headRoll = .12f * s; p.headYaw = .15f * std::sin(t + i); p.armLp = -1.35f - .15f * s; p.armRp = i == 1 ? -.3f : -1.3f + .15f * s; p.armLr = p.armRr = -.1f; p.lean = .05f; blinkFace(L.face, t, i + 2); put(S, i == 0 ? "s1" : i == 1 ? "s2" : "s3", L, p); }
}

Scene build(float t) {
  Scene S; g_time = t; auto& o = S.parts;
  if (t >= 34.0f) { shelf(S, t); return S; }
  dining(S, t); float br = .025f * std::sin(t * 1.8f); bool red = isRed(t);
  // ---------------- the father (or the ones before him)
  {
    int n = whoSits(t); bool old = n != 4; Look L = dadL[n]; Pose p; p.pos = DAD; p.sit = 1; p.lean = br; Face& f = L.face;
    p.armLp = -1.28f; p.armLr = -.12f; p.armRp = -1.2f; p.armRr = -.15f; f.mouthCurve = -.12f; f.browRaise = .15f;
    if (old) { float u = std::fmod(t - M0, .8f); p.headYaw = (n - 2) * .12f; p.lean = -.06f; f.eyeScale = 1.18f; f.browAngle = .9f; f.mouthCurve = -.6f; f.mouthOpen = .2f + .45f * std::max(0.f, std::sin(u * 14)); p.armRp = -1.2f - .3f * n * u; f.tremble = .5f; }
    else {
      float pan = kf(t, {{RED, 0}, {RED + .5f, 1}});
      f.mouthOpen = talk("L2 L4 L5 L7", t) * .85f; f.browAngle = mixf(.1f, .95f, pan); f.browRaise = mixf(.15f, 0.f, pan); f.mouthCurve = mixf(-.1f, -.65f, pan); f.eyeScale = mixf(1.f, 1.18f, pan); f.tremble = .5f * pan;
      if (t < 1.9f) { f.eyeScale = 1.18f; f.browAngle = .8f; f.gazeY = -.7f; f.gazeX = -.5f; p.headPitch = .16f; p.headYaw = -.12f; f.mouthCurve = -.5f; }
      p.headPitch += speaking("L2", t) ? .05f * std::sin(t * 6) : 0; if (speaking("L2", t, .1f)) p.armRp = -1.35f - .2f * std::sin(t * 4); if (speaking("L4", t, .1f)) { f.gazeX = .5f; f.browRaise = .1f; }
      if (t > 6.9f && t < 7.85f) { p.headPitch = .15f; f.gazeY = -.6f; }
      if (t > RED + .1f && t < 11.8f) { p.headPitch = .2f; p.headYaw = -.2f; f.gazeY = -.7f; p.lean = -.12f * pan; }
      if (t > 12.6f && t < 14.4f) { float k = kf(t, {{12.7f, 0}, {13.1f, 1}, {13.7f, 1}, {14.0f, 0}}); p.armRp = mixf(-1.2f, -1.5f, k); p.armRr = -.35f * k; p.headPitch = .22f * k; p.headYaw = .2f * k; f.gazeY = -.6f * k; }   // looks at his own hand
      if (t > 14.4f && t < 21.4f) { p.lean = -.05f; }
      if (t > 16.85f && t < 18.2f) { p.lean = .12f; p.headYaw = .12f * std::sin(t * 5); p.armRp = -1.5f; }
      if (t > 21.3f && t < 34) { p.headYaw = kf(t, {{21.3f, 0}, {21.8f, .5f}, {22.8f, .4f}, {24.4f, .2f}}); p.lean = -.1f; }
      if (t > 25.7f && t < 26.8f) { f.mouthCurve = -.3f + .3f * std::sin(t * 22); f.mouthW = .26f + .06f * std::sin(t * 9); f.tremble = 1; }
      if (t > 33.0f) { p.headYaw = kf(t, {{33.15f, .1f}, {33.6f, .95f}}); f.gazeX = .8f; f.eyeScale = 1.185f; p.lean = -.05f; }
      if (f.eyeScale > 1.1f) f.lidTop = 0; blinkFace(f, t, 3);
    } if (old) { f.lidTop = 0; f.browRaise = 0; }
    Built b = put(S, "dad", L, p);
    // the number printed on the back of the neck
    char s[16]; snprintf(s, 16, "NO. %d", n); Part tg = sign(V3(), V3(.4f, .17f, .02f), 0, L.face.skin * .97f, hex(0x101018), s); tg.xf = b.head * TR(V3(0, -.27f, -.635f), rotY(PI)); o.push_back(tg);
    // the finger clip and the wire to the toy
    Xf h = b.handL * T(V3(0, .05f, 0)); o.push_back(P(V3(.2f, .2f, .56f), .04f, h * T(V3(.1f, 0, 0)), hex(0x202026), PLAIN, 3)); V3 a = h * V3(.1f, -.2f, .2f), e = DET + V3(-.72f, .3f, 0);
    for (int k = 0; k <= 16; k++) { float u = k / 16.f; V3 c = mix3(a, e, u); c.y -= .25f * std::sin(PI * u); c.y = std::max(c.y, 2.74f); c.z += .35f * std::sin(PI * u); o.push_back(ball(c, .05f, red ? hex(0xb02020) : hex(0x202028))); }
  }
  // ---------------- Lily: calm, dead still, no blink
  {
    Look L = girlL; Pose p; p.pos = GIRL; p.scale = .72f; p.sit = 1; p.yaw = PI; p.lean = .4f * br; p.armLp = p.armRp = -1.35f; p.armLr = p.armRr = -.15f; Face& f = L.face;
    f.lidTop = .12f; f.browAngle = -.12f; f.mouthCurve = -.15f; f.mouthOpen = talk("L1 L3 L6 L8 L10", t) * .75f; p.headPitch = -.05f; p.headRoll = kf(t, {{7.9f, 0}, {8.8f, .16f}, {9.8f, .16f}, {10.5f, 0}, {14.4f, 0}, {15.2f, -.14f}, {18, 0}});
    if (t > 11.7f && t < 13) { f.eyeScale = 1.05f; p.headPitch = .04f; f.lidTop = .05f; }
    if (t > 22.7f) { p.headYaw = kf(t, {{24.4f, 0}, {24.7f, -.4f}, {25.4f, -.4f}, {25.7f, 0}}); f.gazeX = p.headYaw < -.1f ? -.5f : 0; }
    put(S, "girl", L, p);
  }
  // ---------------- mom
  {
    Look L = momL; Pose p; float w = prog(t, 21.2f, 22.6f); p.pos = mix3(MOM0, MOM1, smooth(w)); if (w < 1) p.yaw = yawTo(MOM0, MOM1); else p.yaw = -PI; float st = (w > 0 && w < 1) ? std::sin(t * 9) * .5f : 0; p.legLp = st; p.legRp = -st; p.armLp = -st * .6f; p.armRp = st * .6f;
    Face& f = L.face; f.lidTop = .3f; f.browAngle = -.25f; f.browRaise = .1f; f.mouthCurve = -.3f; f.mouthOpen = talk("L9 L11", t) * .75f; blinkFace(f, t, 8);
    if (w >= 1) { float s = std::sin(t * 2.6f); p.yaw = -PI; p.armRp = -2.15f - .05f * s; p.armRr = .02f + .09f * s; p.armLp = -.12f; p.headYaw = kf(t, {{22.6f, .3f}, {23.0f, .12f}, {24.4f, .12f}, {24.7f, .35f}}); p.headPitch = t > 24.6f && t < 29 ? .2f : 0; f.gazeY = p.headPitch > .1f ? -.6f : 0; }
    bool tab = t > 29.0f; if (tab) { p.yaw = PI - .55f; p.headYaw = -.05f; p.headPitch = .28f; f.gazeY = -.7f; p.armLp = -1.15f; p.armLr = .02f; p.armRp = -1.2f - .12f * std::sin(t * 7) * (t > 31 ? 1 : .3f); p.armRr = -.06f; }
    if (t > 21.1f) { Built b = put(S, "mom", L, p); for (int k = -1; k <= 1; k += 2) o.push_back(P(V3(.05f, .16f, .05f), .04f, b.head * T(V3(k * .68f, -.42f, .3f)), hex(0xf0b830), METAL, 3));
      if (tab) { V3 fw(std::sin(p.yaw), 0, std::cos(p.yaw)); V3 c = p.pos + fw * 2.0f + V3(0, 3.35f, 0); Xf x = TR(c, rotY(p.yaw + PI) * rotX(-.7f)); o.push_back(P(V3(.82f, 1.05f, .06f), .06f, x, hex(0x202428), PLAIN, 3)); bool done = t > 32.6f;
        Part sc = sign(V3(), V3(.74f, .96f, .02f), 0, hex(0x0a1420), done ? hex(0x40ff80) : hex(0xffffff), done ? "DAD 5||ORDERED|ARRIVES|MONDAY" : t > 31.6f ? "DAD 5|SMILE: FIX|SMELL: FIX||ORDER NOW" : t > 31.1f ? "DAD 5|SMILE: FIX|||ORDER NOW" : "DAD 5||||ORDER NOW", true, done ? hex(0x083018) : hex(0x103a6a)); sc.xf = x * T(V3(0, 0, .055f)); o.push_back(sc);
        Built q; q.headPos = x * V3(0, 0, .08f); q.head = x; BUILT["tab"] = q; S.points.push_back({x * V3(0, .2f, 1.0f), V3(.35f, .6f, 1.0f) * .45f, .3f}); } }
  }
  return S;
}
