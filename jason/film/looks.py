"""Who looks like what, per episode: faces, hair, wardrobe. Clothing colour follows the goodness scale of the bible."""
import json, os

B = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bible", "characters.json"), encoding="utf8"))
CH = B["characters"] if isinstance(B["characters"], dict) else {c["id"]: c for c in B["characters"]}
SCALE = B["morality_catalog"]["scale"]
SUIT, DRESS, BLOUSE, BLAZER, CARDI, HOODIE, WORK, POLICE, COAT, OPEN = range(10)
STYLE = {"side_part": 0, "swept": 1, "long_wavy": 2, "bob": 3, "slick_back": 4, "receding": 5, "shaved": 6, "chignon": 7, "beanie": 8,
         "flat_cap": 9, "thin_back": 10, "sleek_bob": 11}
JAW = {"oval": .35, "round": .55, "square": 1.0, "heart": -.1, "broad": .95, "heavy": 1.25, "narrow": 0, "gaunt": .15}
HEADW = {"round": 1.05, "broad": 1.05, "heavy": 1.07, "narrow": .95, "gaunt": .94}
OUT = {"jason": SUIT, "ruth": CARDI, "ben": SUIT, "mark": SUIT, "elena": BLOUSE, "victor": SUIT, "nina": BLAZER, "leo": HOODIE, "frank": WORK,
       "arthur": COAT, "ellis": SUIT, "celeste": BLOUSE, "planner": BLAZER, "guard": SUIT, "reporter": BLAZER, "anchor": BLAZER, "clerk": BLOUSE,
       "officer": POLICE, "auditor": WORK, "malta": SUIT, "cabbie": HOODIE, "dispatch": BLAZER}
SIZE = {"ruth": .90, "victor": 1.03, "frank": 1.0, "arthur": .99, "mark": 1.01, "guard": 1.05, "elena": .96, "nina": .96, "celeste": .96}
GIRTH = {"victor": 1.14, "frank": 1.16, "guard": 1.2, "ruth": 1.10, "arthur": .94, "ben": 1.05, "leo": 1.0, "malta": 1.08, "officer": 1.06}
NOSE = {"victor": 1.15, "arthur": 1.2, "frank": 1.1, "ellis": 1.05, "nina": .95, "elena": .92, "guard": 1.1, "malta": 1.15, "cabbie": .95, "leo": 1.08}


def hx(c):
    return tuple(float(int(c[i:i + 2], 16)) for i in (1, 3, 5)) if isinstance(c, str) else tuple(map(float, c))


def mix(a, b, t):
    a, b = hx(a), hx(b)
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def mul(c, k):
    return tuple(min(255., v * k) for v in hx(c))


def goodness(cid, ep):
    c = CH[cid]
    g = c.get("goodness_by_episode")
    if isinstance(g, list):
        return g[ep - 1]
    if g:
        return g.get(str(ep), g["default"])
    return c.get("goodness", 50)


def cloth(cid, ep):
    g = goodness(cid, ep)
    h = next((s["hex"] for s in SCALE if g >= s["min"]), SCALE[-1]["hex"])
    c = hx(h)
    # black cloth still has to show its folds under moonlight
    k = max(0, (62 - max(c)) / 62)
    c = mix(c, (46, 46, 62), .75 * k)
    return tuple(v * (.90 if max(c) > 200 else 1) for v in c)


def look(cid, ep, flags=(), loc="", lod=0, tears=0):
    c = CH[cid]
    l = c["look"]
    fem = int(bool(l.get("female") or c.get("female")))
    age = max(0, min(1, (c["age"] + (20 if ep >= 31 and cid != "cabbie" else 0) - 34) / 30))
    skin = tuple(a * k for a, k in zip(hx(l["skin"]), (1.05, .985, .93)))
    dark = sum(skin) < 420
    flush = mix(skin, (226, 104, 90) if not dark else (190, 84, 66), .42)
    lips = mix(skin, (188, 58, 74) if fem else (178, 90, 82), .62 if fem else .42)
    hair = hx(l["hair"])
    if ep >= 31 and cid != "cabbie":
        hair = (232, 232, 236) if cid == "ruth" else mix(hair, (186, 188, 196), .55)
    hair = mix(hair, (60, 40, 50), .12)
    hair2 = mix(mul(hair, 1.45), (150, 100, 90), .18)
    out = OUT[cid]
    base = cloth(cid, ep)
    acc = hx(c["accent"])
    style = STYLE[l["hair_style"]]
    tie = 0
    coat, coat2, shirt, tiec = base, mul(base, 1.16), (250, 243, 232), acc
    leg, shoe = mul(base, .62), (48, 36, 40)
    if cid == "jason":
        if 16 <= ep <= 30:
            shirt = mix(shirt, (120, 130, 160), .45 if ep < 25 else .72)
        leg = mul(base, .80)
        if ep in (30,) and loc in ("yacht", "terrace"):
            shirt = (226, 226, 232)
    elif cid == "mark":
        tie = 1
        coat = mix(base, (58, 40, 66), .55)
        if "tie" in flags or ep == 1:
            tiec = hx("#d8bf8c")
        if ep == 31:
            coat, tie = (92, 92, 108), 0
        coat2 = mul(coat, 1.25)
        leg = mul(coat, .85)
    elif cid == "victor":
        tie, coat = 1, (44, 42, 62)
        coat2, leg = (60, 57, 82), (38, 36, 54)
    elif cid == "elena":
        coat, coat2 = mix(acc, (232, 120, 130), .35), (74, 52, 88)
        if ep == 1:
            out, coat, coat2 = DRESS, (250, 236, 232), (246, 230, 226)
        elif loc == "banquet":
            out, coat, coat2 = DRESS, (198, 92, 112), (188, 82, 102)
        elif loc in ("street", "court"):
            out, coat, coat2, shirt = COAT, (150, 82, 96), (172, 100, 112), (240, 226, 222)
        elif ep in (11, 12):                          # his shirt
            coat = (226, 226, 234)
    elif cid == "nina":
        coat = mix(acc, base, .15)
        coat2 = mul(coat, 1.2)
        shirt = (244, 236, 230)
    elif cid == "ruth":
        coat, coat2 = (232, 222, 210), acc
        leg = mix(skin, (150, 110, 100), .3)
    elif cid == "ben":
        coat, coat2 = mix(base, acc, .5), mix(mul(base, 1.2), acc, .5)
        leg = (58, 56, 66)
    elif cid == "leo":
        coat, coat2, shirt = (92, 100, 128), (206, 62, 50), (226, 220, 212)
        leg = (52, 58, 86)
    elif cid == "frank":
        coat, coat2, shirt = (214, 104, 44), (150, 70, 40), (232, 224, 214)
        leg = (62, 62, 82)
    elif cid == "arthur":
        coat, coat2, shirt = (122, 90, 62), (144, 108, 76), (208, 198, 186)
        leg = (60, 52, 56)
    elif cid == "ellis":
        tie = 1
        coat, coat2, leg = (98, 106, 132), (118, 127, 154), (72, 78, 100)
    elif cid == "celeste":
        coat, coat2 = (222, 212, 198), (196, 178, 160)
    elif cid == "guard":
        tie, tiec, coat, coat2, leg = 1, (30, 32, 44), (46, 50, 68), (60, 65, 88), (40, 42, 58)
    elif cid in ("planner", "reporter", "anchor", "dispatch"):
        coat, coat2, shirt = acc, mul(acc, 1.18), (250, 240, 236)
    elif cid == "clerk":
        coat, coat2 = mul(acc, 1.25), (44, 56, 88)
    elif cid == "officer":
        tie, tiec, coat, coat2, shirt, leg = 1, (34, 38, 60), (42, 50, 84), (54, 64, 104), (232, 238, 248), (34, 38, 60)
        style = 12
    elif cid == "auditor":
        coat, coat2, shirt, leg = (228, 190, 44), (236, 206, 80), (236, 236, 240), (58, 62, 84)
    elif cid == "malta":
        coat, coat2, shirt, leg = (222, 222, 228), (206, 208, 218), (232, 232, 236), (200, 202, 212)
    elif cid == "cabbie":
        coat, coat2, shirt, leg = (222, 160, 62), (196, 136, 50), (240, 234, 226), (56, 62, 92)
    if fem:
        leg = mix(skin, (96, 66, 74), .35) if cid != "ruth" else leg
        shoe = mul(coat2, .55) if out != DRESS else mul(coat, .8)
    beard = 0
    if l.get("beard"):
        beard = {"leo": 1, "frank": 1, "arthur": 2, "malta": 1}.get(cid, 1)
    if cid == "jason" and ep >= 31:
        beard = 1
    stub = .55 if l.get("stubble") else {"jason": .26 if ep < 10 else .42, "mark": .08, "officer": .15, "ellis": .2, "cabbie": .1}.get(cid, 0)
    head = [int(lod), fem, style, out, tie, beard, 2 if cid == "ruth" else int(bool(l.get("glasses"))),
            2 if cid == "celeste" else int(bool(l.get("earrings"))), int(lod >= 1), 1 if "chair" in flags else 0]
    nums = [JAW[l["face"]], HEADW.get(l["face"], 1), NOSE.get(cid, 1), age, (.85 if fem else 1.3), stub, GIRTH.get(cid, 1), SIZE.get(cid, .95 if fem else 1), tears]
    cols = [skin, flush, hair, hair2, hx(l["eyes"]), lips, coat, coat2, shirt, tiec, leg, shoe]
    cols[4] = mul(cols[4], 1.3)
    return head, nums, cols
