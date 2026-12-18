"""Blocky characters, faces and props."""
import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw

from .engine import Box, Quad, rot_x, rot_y, rot_z

# ------------------------------------------------------------------ faces
FT = 256


@lru_cache(maxsize=256)
def face_tex(skin, mouth="neutral", brows="neutral", eyes="open", beard=None, blush=False,
             lashes=False, iris=(92, 58, 34)):
    im = Image.new("RGBA", (FT, FT), skin + (255,))
    d = ImageDraw.Draw(im)
    dark = (40, 28, 24)
    if beard:
        # beard: jaw block plus moustache, mouth cut out later
        d.rectangle([20, 170, 236, 256], fill=beard)
        d.rectangle([0, 120, 26, 256], fill=beard)
        d.rectangle([230, 120, 256, 256], fill=beard)
        d.rectangle([84, 158, 172, 176], fill=beard)
    ey = 108
    for cx in (80, 176):
        if eyes == "closed" or eyes == "happy":
            if eyes == "happy":
                d.arc([cx - 26, ey - 10, cx + 26, ey + 30], 200, 340, fill=dark, width=9)
            else:
                d.line([cx - 24, ey + 8, cx + 24, ey + 8], fill=dark, width=8)
        else:
            d.rounded_rectangle([cx - 24, ey - 20, cx + 24, ey + 26], 12, fill=(250, 250, 248))
            d.ellipse([cx - 17, ey - 13, cx + 17, ey + 25], fill=iris)
            d.ellipse([cx - 9, ey - 3, cx + 9, ey + 17], fill=(22, 16, 14))
            d.ellipse([cx - 13, ey - 9, cx - 3, ey + 1], fill=(255, 255, 255))
            if lashes:
                d.line([cx - 26, ey - 18, cx + 26, ey - 22], fill=dark, width=6)
    # brows
    by = ey - 42
    shapes = {
        "neutral": ((-26, 0), (26, 0)),
        "sad": ((-26, 6), (26, -10)),       # inner end up
        "angry": ((-26, -8), (26, 10)),      # inner end down
        "raised": ((-26, -10), (26, -10)),
        "soft": ((-26, 2), (26, -4)),
    }
    (ax, ay), (bx2, by2) = shapes.get(brows, shapes["neutral"])
    for cx, sgn in ((80, 1), (176, -1)):
        # inner end is toward the centre of the face
        p_out = (cx - 26 * sgn, by + (ay if sgn == 1 else ay))
        p_in = (cx + 26 * sgn, by + (by2 if sgn == 1 else by2))
        d.line([p_out, p_in], fill=(beard or dark) if beard else dark, width=12)
    # mouth
    my = 196
    mc = (70, 30, 30)
    if mouth == "smile":
        d.arc([96, my - 34, 160, my + 10], 20, 160, fill=mc, width=8)
    elif mouth == "big_smile":
        d.chord([88, my - 30, 168, my + 26], 0, 180, fill=(110, 30, 34))
        d.rectangle([100, my - 2, 156, my + 6], fill=(250, 250, 250))
    elif mouth == "frown":
        d.arc([102, my - 2, 154, my + 30], 200, 340, fill=mc, width=8)
    elif mouth == "open":
        d.ellipse([108, my - 14, 148, my + 22], fill=(110, 30, 34))
    elif mouth == "flat":
        d.line([104, my + 2, 152, my + 2], fill=mc, width=8)
    else:  # neutral, a tiny calm smile
        d.arc([106, my - 18, 150, my + 8], 30, 150, fill=mc, width=7)
    if blush:
        for cx in (62, 194):
            d.ellipse([cx - 18, 148, cx + 18, 166], fill=(240, 150, 140))
    return im


@lru_cache(maxsize=32)
def shirt_tex(kind, base):
    im = Image.new("RGBA", (128, 128), base + (255,))
    d = ImageDraw.Draw(im)
    dk = tuple(int(c * 0.82) for c in base)
    if kind == "sweater":
        d.rectangle([0, 0, 128, 12], fill=dk)
        d.rectangle([0, 116, 128, 128], fill=dk)
        d.polygon([(44, 0), (84, 0), (64, 22)], fill=dk)
    elif kind == "suit":
        d.polygon([(40, 0), (88, 0), (64, 64)], fill=(245, 245, 245))
        d.polygon([(58, 4), (70, 4), (68, 60), (64, 72), (60, 60)], fill=(196, 30, 36))
        d.line([(64, 72), (64, 128)], fill=dk, width=3)
    elif kind == "hoodie":
        d.line([(52, 0), (52, 40)], fill=(240, 240, 240), width=5)
        d.line([(76, 0), (76, 40)], fill=(240, 240, 240), width=5)
        d.rectangle([30, 80, 98, 120], outline=dk, width=5)
    elif kind == "jacket":
        d.line([(64, 0), (64, 128)], fill=dk, width=5)
        d.rectangle([14, 70, 40, 92], fill=(170, 140, 110))
        d.rectangle([88, 30, 108, 46], fill=(170, 140, 110))
    elif kind == "dress":
        d.rectangle([0, 0, 128, 14], fill=dk)
        d.polygon([(48, 0), (80, 0), (64, 20)], fill=(232, 196, 160))
    return im


# ------------------------------------------------------------- characters
PEOPLE = {
    "MAN": dict(skin=(236, 190, 150), shirt=(128, 130, 136), shirt_kind="sweater", pants=(40, 52, 96),
                shoes=(52, 38, 30), hair=(36, 28, 26), hair_style="short", beard=(42, 32, 28)),
    "WIFE": dict(skin=(238, 196, 158), shirt=(122, 164, 128), shirt_kind="dress", pants=(122, 164, 128),
                 shoes=(120, 80, 60), hair=(120, 66, 40), hair_style="long", lashes=True, skirt=True),
    "BOSS": dict(skin=(232, 186, 146), shirt=(34, 34, 40), shirt_kind="suit", pants=(30, 30, 36),
                 shoes=(20, 20, 20), hair=(150, 150, 150), hair_style="short"),
    "FRIEND": dict(skin=(240, 198, 164), shirt=(236, 186, 40), shirt_kind="hoodie", pants=(48, 44, 46),
                   shoes=(235, 235, 235), hair=(214, 110, 40), hair_style="curly"),
    "BOY": dict(skin=(236, 192, 154), shirt=(124, 80, 48), shirt_kind="jacket", pants=(70, 92, 140),
                shoes=(90, 60, 40), hair=(100, 64, 40), hair_style="cap", cap=(52, 72, 150), blush=True,
                scale=0.66, head_scale=1.2),
    "CW1": dict(skin=(226, 180, 140), shirt=(220, 226, 236), shirt_kind="", pants=(60, 60, 70),
                shoes=(30, 30, 30), hair=(90, 56, 36), hair_style="short"),
    "CW2": dict(skin=(198, 150, 112), shirt=(150, 120, 170), shirt_kind="", pants=(60, 60, 70),
                shoes=(30, 30, 30), hair=(40, 32, 30), hair_style="long", lashes=True),
    "CW3": dict(skin=(240, 200, 166), shirt=(170, 196, 220), shirt_kind="", pants=(60, 60, 70),
                shoes=(30, 30, 30), hair=(170, 120, 70), hair_style="short"),
}


def _limb(boxes, pivot, Rw, roll, pitch, length, thick, top_col, bot_col, bot_len):
    Rl = Rw @ rot_z(roll) @ rot_x(-pitch)
    top_len = length - bot_len
    c1 = pivot + Rl @ np.array([0, -top_len / 2, 0])
    c2 = pivot + Rl @ np.array([0, -top_len - bot_len / 2, 0])
    boxes.append(Box(c1, (thick, top_len, thick), top_col, Rl))
    boxes.append(Box(c2, (thick * 1.02, bot_len, thick * 1.02), bot_col, Rl))
    return pivot + Rl @ np.array([0, -length, 0]), Rl


def character(who, pos, yaw=0.0, pose=None, expr=None, extra=None):
    """Returns (boxes, info). pos = feet position (standing) or seat surface (sitting)."""
    sp = PEOPLE[who] if isinstance(who, str) else who
    p = dict(arm_l=0.0, arm_r=0.0, roll_l=0.06, roll_r=0.06, leg_l=0.0, leg_r=0.0,
             head_yaw=0.0, head_pitch=0.0, sit=False, bob=0.0, lean=0.0)
    p.update(pose or {})
    e = dict(mouth="neutral", brows="neutral", eyes="open")
    e.update(expr or {})
    sc = sp.get("scale", 1.0)
    hs = sp.get("head_scale", 1.0)
    pos = np.asarray(pos, float)
    Rw = rot_y(yaw)
    boxes = []

    hip_y = pos[1] + (0.5 * sc if p["sit"] else 2.0 * sc) + p["bob"]
    hip = np.array([pos[0], hip_y, pos[2]])
    Rt = Rw @ rot_x(p["lean"])
    torso_c = hip + Rt @ np.array([0, 1.0 * sc, 0])
    tex = {}
    if sp.get("shirt_kind"):
        tex["+z"] = shirt_tex(sp["shirt_kind"], sp["shirt"])
    boxes.append(Box(torso_c, (2.0 * sc, 2.0 * sc, 1.0 * sc), sp["shirt"], Rt, tex=tex))

    # legs
    leg_pitch_base = math.pi / 2 if p["sit"] else 0.0
    for side, key in ((-1, "leg_l"), (1, "leg_r")):
        piv = hip + Rw @ np.array([side * 0.5 * sc, 0, 0])
        top = sp["pants"]
        if sp.get("skirt"):
            top = sp["shirt"]
        _limb(boxes, piv, Rw, 0.0, leg_pitch_base + p[key], 2.0 * sc, 0.98 * sc, top, sp["shoes"], 0.38 * sc)
    if sp.get("skirt") and not p["sit"]:
        boxes.append(Box(hip + Rw @ np.array([0, -0.45 * sc, 0]), (2.15 * sc, 0.9 * sc, 1.15 * sc), sp["shirt"], Rw))

    # arms
    hands = {}
    for side, key, rk in ((-1, "arm_l", "roll_l"), (1, "arm_r", "roll_r")):
        piv = torso_c + Rt @ np.array([side * 1.5 * sc, 1.0 * sc, 0])
        roll = p[rk] * side
        end, Rl = _limb(boxes, piv, Rt, roll, p[key], 2.0 * sc, 0.98 * sc, sp["shirt"], sp["skin"], 0.55 * sc)
        hands[key] = (end, Rl)

    # head
    neck = torso_c + Rt @ np.array([0, 1.0 * sc, 0])
    Rh = Rt @ rot_y(p["head_yaw"]) @ rot_x(p["head_pitch"])
    H = 1.32 * sc * hs
    head_c = neck + Rh @ np.array([0, H / 2 + 0.02, 0])
    ft = face_tex(sp["skin"], e["mouth"], e["brows"], e["eyes"], sp.get("beard"), sp.get("blush", False),
                  sp.get("lashes", False))
    boxes.append(Box(head_c, (H, H, H), sp["skin"], Rh, tex={"+z": ft}))

    def hb(c, s, col):
        boxes.append(Box(head_c + Rh @ (np.array(c) * H), np.array(s) * H, col, Rh))

    hc = sp["hair"]
    st = sp["hair_style"]
    if st == "short":
        hb((0, 0.56, -0.02), (1.08, 0.16, 1.1), hc)
        hb((0, 0.12, -0.53), (1.08, 0.9, 0.1), hc)
        hb((-0.53, 0.26, -0.1), (0.08, 0.5, 0.9), hc)
        hb((0.53, 0.26, -0.1), (0.08, 0.5, 0.9), hc)
        hb((0, 0.44, 0.52), (1.08, 0.14, 0.08), hc)
    elif st == "long":
        hb((0, 0.56, -0.02), (1.1, 0.16, 1.12), hc)
        hb((0, -0.2, -0.56), (1.12, 1.6, 0.16), hc)
        hb((-0.56, -0.15, -0.05), (0.12, 1.5, 1.0), hc)
        hb((0.56, -0.15, -0.05), (0.12, 1.5, 1.0), hc)
        hb((-0.22, 0.44, 0.53), (0.62, 0.16, 0.08), hc)
    elif st == "curly":
        for i, (x, z) in enumerate([(-0.35, -0.3), (0.35, -0.3), (0, 0.15), (-0.35, 0.3), (0.35, 0.3), (0, -0.35)]):
            hb((x, 0.6 + 0.05 * (i % 2), z), (0.5, 0.3, 0.5), hc)
        hb((0, 0.15, -0.54), (1.12, 0.9, 0.12), hc)
        hb((-0.54, 0.3, 0), (0.12, 0.5, 0.9), hc)
        hb((0.54, 0.3, 0), (0.12, 0.5, 0.9), hc)
    elif st == "cap":
        hb((0, 0.6, -0.02), (1.1, 0.26, 1.12), sp["cap"])
        hb((0, 0.5, 0.68), (1.0, 0.07, 0.42), sp["cap"])
        hb((0, 0.18, -0.54), (1.08, 0.5, 0.1), hc)
        hb((-0.53, 0.3, 0.2), (0.08, 0.35, 0.4), hc)
        hb((0.53, 0.3, 0.2), (0.08, 0.35, 0.4), hc)

    info = dict(hands=hands, head=head_c, Rw=Rw, torso=torso_c, hip=hip, scale=sc)
    return boxes, info


def walk_pose(phase, amp=0.55, run=False):
    s = math.sin(phase)
    a = amp * (1.5 if run else 1.0)
    return dict(leg_l=a * s, leg_r=-a * s, arm_l=-a * 0.85 * s, arm_r=a * 0.85 * s,
                bob=abs(math.cos(phase)) * (0.14 if run else 0.07), lean=0.12 if run else 0.0)


def blink(t, period=3.7, offset=0.0):
    return "closed" if ((t + offset) % period) < 0.13 else "open"


# ------------------------------------------------------------------ props
def table(c, w, d, h, top=(170, 112, 66), leg=(140, 90, 52)):
    x, y, z = c
    out = [Box((x, y + h - 0.2, z), (w, 0.4, d), top)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            out.append(Box((x + sx * (w / 2 - 0.3), y + (h - 0.4) / 2, z + sz * (d / 2 - 0.3)), (0.4, h - 0.4, 0.4), leg))
    return out


def chair(c, yaw, col=(150, 98, 58)):
    x, y, z = c
    R = rot_y(yaw)
    out = [Box((x, 1.5, z), (2.0, 0.3, 2.0), col, R)]
    back = np.array([x, 3.0, z]) + R @ np.array([0, 0, -0.9])
    out.append(Box(back, (2.0, 2.8, 0.25), col, R))
    for sx in (-1, 1):
        for sz in (-1, 1):
            out.append(Box(np.array([x, 0.7, z]) + R @ np.array([sx * 0.8, 0, sz * 0.8]), (0.25, 1.4, 0.25), col, R))
    return out


def mug(c, col=(236, 232, 222)):
    return [Box(c, (0.55, 0.65, 0.55), col), Box(np.array(c) + [0.36, 0, 0], (0.16, 0.36, 0.14), col)]


def cardboard(c, R):
    return [Box(c, (2.0, 1.2, 1.3), (196, 150, 98), R),
            Box(np.array(c) + R @ np.array([-0.4, 0.75, -0.1]), (0.35, 0.5, 0.35), (60, 140, 60), R),
            Box(np.array(c) + R @ np.array([0.45, 0.8, 0.0]), (0.5, 0.6, 0.1), (110, 70, 40), R)]


def bench(c, length=5.4):
    x, y, z = c
    wood, iron = (160, 104, 60), (50, 50, 56)
    out = [Box((x, 1.85, z), (length, 0.3, 1.5), wood),
           Box((x, 3.2, z - 0.7), (length, 1.1, 0.22), wood)]
    for sx in (-1, 1):
        out.append(Box((x + sx * (length / 2 - 0.4), 0.85, z), (0.3, 1.7, 1.3), iron))
        out.append(Box((x + sx * (length / 2 - 0.4), 2.5, z - 0.72), (0.3, 1.5, 0.22), iron))
    return out


def lamp_post(c, height=9.0, lit=False, scene=None, arm=0.0):
    x, y, z = c
    out = [Box((x, 0.4, z), (0.9, 0.8, 0.9), (60, 58, 62)),
           Box((x, height / 2, z), (0.4, height, 0.4), (60, 58, 62))]
    hx = x + arm
    if arm:
        out.append(Box((x + arm / 2, height - 0.1, z), (abs(arm) + 0.4, 0.3, 0.3), (60, 58, 62)))
    head = (hx, height - 0.6, z)
    out.append(Box((hx, height + 0.15, z), (1.3, 0.3, 1.3), (60, 58, 62)))
    out.append(Box(head, (0.9, 1.0, 0.9), (255, 214, 140) if lit else (210, 210, 200), emissive=lit))
    if lit and scene is not None:
        scene.lights.append((np.array([hx, height - 1.2, z]), (1.25, 0.82, 0.45), 6.5))
        scene.glows.append((np.array(head), 170, (255, 190, 110), 0.85))
    return out


def tree(c, seed=0, size=1.0):
    rng = np.random.default_rng(seed)
    x, y, z = c
    out = [Box((x, 2.2 * size, z), (0.9 * size, 4.4 * size, 0.9 * size), (110, 76, 50))]
    greens = [(78, 140, 60), (92, 156, 68), (66, 124, 54)]
    for i in range(9):
        dx, dy, dz = rng.uniform(-1.5, 1.5), rng.uniform(4.2, 7.0), rng.uniform(-1.5, 1.5)
        s = rng.uniform(1.6, 2.4)
        out.append(Box((x + dx * size, dy * size, z + dz * size), (s * size,) * 3, greens[i % 3]))
    return out


def building(c, w, h, d, col, rng, lit=0.0, win=(250, 214, 140), facade="+x"):
    x, y, z = c
    out = [Box((x, h / 2, z), (w, h, d), col)]
    dk = tuple(int(v * 0.7) for v in col)
    # windows on facade
    nx = 1 if facade == "+x" else -1
    for wy in np.arange(2.5, h - 1.0, 2.6):
        for wz in np.arange(z - d / 2 + 1.2, z + d / 2 - 0.8, 2.2):
            on = rng.random() < lit
            colw = win if on else dk
            fx = x + nx * (w / 2 + 0.02)
            p = [(fx, wy, wz + 0.6 * nx), (fx, wy, wz - 0.6 * nx), (fx, wy + 1.4, wz - 0.6 * nx), (fx, wy + 1.4, wz + 0.6 * nx)]
            out.append(Quad(p, colw, emissive=on))
    return out


def ground(scene, x0, x1, z0, z1, tile, colors, seed=1):
    rng = np.random.default_rng(seed)
    for gx in np.arange(x0, x1, tile):
        for gz in np.arange(z0, z1, tile):
            col = colors(gx, gz, rng) if callable(colors) else colors[rng.integers(0, len(colors))]
            scene.quads.append(Quad([(gx, 0, gz + tile), (gx + tile, 0, gz + tile), (gx + tile, 0, gz), (gx, 0, gz)],
                                    col, layer=0))


def wall_quad(x0, x1, y0, y1, z, col, emissive=False, tex=None, facing=1, layer=1, bias=60.0):
    """Vertical quad at depth z facing +z (facing=1) or -z."""
    if facing == 1:
        p = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    else:
        p = [(x1, y0, z), (x0, y0, z), (x0, y1, z), (x1, y1, z)]
    return Quad(p, col, tex=tex, emissive=emissive, layer=layer, bias=bias)


@lru_cache(maxsize=8)
def drawing_tex(kind="house", seed=3):
    rng = np.random.default_rng(seed)
    im = Image.new("RGBA", (320, 240), (250, 246, 232, 255))
    d = ImageDraw.Draw(im)

    def scribble(box, col, n=40, wd=5):
        x0, y0, x1, y1 = box
        for _ in range(n):
            a = (rng.uniform(x0, x1), rng.uniform(y0, y1))
            b = (a[0] + rng.uniform(-30, 30), a[1] + rng.uniform(-6, 6))
            d.line([a, b], fill=col, width=wd)

    if kind == "house":
        scribble((10, 10, 310, 90), (120, 160, 230), 70, 4)
        d.ellipse([236, 18, 290, 72], fill=(250, 208, 60))
        for k in range(8):
            a = k * math.pi / 4
            d.line([(263 + 32 * math.cos(a), 45 + 32 * math.sin(a)), (263 + 46 * math.cos(a), 45 + 46 * math.sin(a))],
                   fill=(240, 190, 40), width=4)
        d.polygon([(70, 128), (130, 72), (190, 128)], fill=(220, 70, 50))
        d.rectangle([84, 128, 176, 200], fill=(246, 214, 150), outline=(150, 100, 60), width=4)
        d.rectangle([116, 156, 142, 200], fill=(170, 100, 60))
        d.rectangle([94, 140, 110, 156], fill=(110, 160, 230))
        d.rectangle([150, 140, 166, 156], fill=(110, 160, 230))
        d.rectangle([228, 132, 240, 200], fill=(140, 90, 50))
        d.ellipse([206, 96, 262, 146], fill=(90, 170, 80))
        scribble((10, 196, 310, 230), (90, 180, 80), 60, 5)
    elif kind == "tree":
        scribble((10, 10, 310, 120), (150, 190, 240), 50, 4)
        d.rectangle([146, 120, 172, 210], fill=(140, 90, 50))
        d.ellipse([96, 40, 222, 140], fill=(80, 160, 80))
        scribble((10, 200, 310, 232), (90, 180, 80), 50, 5)
    elif kind == "sun":
        d.ellipse([110, 60, 210, 160], fill=(250, 208, 60))
        for k in range(12):
            a = k * math.pi / 6
            d.line([(160 + 60 * math.cos(a), 110 + 60 * math.sin(a)), (160 + 90 * math.cos(a), 110 + 90 * math.sin(a))],
                   fill=(240, 190, 40), width=5)
    elif kind == "flowers":
        for x in (90, 160, 230):
            d.line([(x, 120), (x, 210)], fill=(70, 150, 70), width=6)
            for k in range(6):
                a = k * math.pi / 3
                d.ellipse([x + 20 * math.cos(a) - 12, 100 + 20 * math.sin(a) - 12, x + 20 * math.cos(a) + 12,
                           100 + 20 * math.sin(a) + 12], fill=(220, 70, 90))
            d.ellipse([x - 10, 90, x + 10, 110], fill=(250, 210, 60))
    return im


@lru_cache(maxsize=4)
def chart_tex():
    im = Image.new("RGBA", (400, 260), (246, 248, 252, 255))
    d = ImageDraw.Draw(im)
    for i, hgt in enumerate([60, 90, 120, 150, 200]):
        d.rectangle([40 + i * 56, 230 - hgt, 80 + i * 56, 230], fill=(70, 120, 220))
    d.pieslice([300, 20, 380, 100], 0, 250, fill=(70, 120, 220))
    d.pieslice([300, 20, 380, 100], 250, 360, fill=(240, 140, 60))
    d.line([(30, 232), (330, 232)], fill=(150, 150, 160), width=3)
    return im


def held_paper(info, scene_list, size=(1.9, 1.4), tilt=0.55, fwd=1.3, up=0.0, kind="house", hand_key=None):
    """A drawing held in front of the body. Its picture faces away from the holder (toward camera)
    when tilt=0; tilt rotates it to face up toward the holder."""
    Rw = info["Rw"]
    sc = info["scale"]
    c = info["torso"] + Rw @ np.array([0, 0.35 * sc + up, fwd * sc])
    R = Rw @ rot_x(-tilt)
    w, h = size[0] * sc, size[1] * sc
    bl = c + R @ np.array([-w / 2, -h / 2, 0.0])
    br = c + R @ np.array([w / 2, -h / 2, 0.0])
    tr = c + R @ np.array([w / 2, h / 2, 0.0])
    tl = c + R @ np.array([-w / 2, h / 2, 0.0])
    scene_list.append(Quad([bl, br, tr, tl], tex=drawing_tex(kind)))
    # paper back (seen from the holder's side)
    scene_list.append(Quad([br, bl, tl, tr], (236, 230, 214)))


# ------------------------------------------------------------ background life
_SKINS = [(236, 190, 150), (224, 172, 128), (198, 146, 104), (160, 110, 76), (242, 204, 170), (120, 84, 60)]
_CLOTH = [(200, 60, 60), (60, 110, 190), (240, 200, 60), (90, 160, 90), (150, 90, 170), (230, 130, 50),
          (60, 60, 70), (220, 220, 225), (40, 140, 150), (170, 60, 100)]
_HAIR = [(30, 24, 22), (90, 56, 36), (170, 120, 70), (210, 180, 120), (140, 140, 140), (60, 40, 30)]


def extra_spec(seed):
    r = np.random.default_rng(seed + 1000)
    pick = lambda xs: tuple(int(v) for v in xs[r.integers(0, len(xs))])
    shirt = pick(_CLOTH)
    return dict(skin=pick(_SKINS), shirt=shirt, shirt_kind="", pants=pick(_CLOTH[6:] + [(40, 52, 96)]),
                shoes=(40, 34, 30), hair=pick(_HAIR), hair_style=["short", "long", "curly", "short"][r.integers(0, 4)],
                lashes=bool(r.integers(0, 2)), scale=float(r.uniform(0.92, 1.04)))


def walker(seed, x, z_start, z_end, t, speed=1.3, yaw_fwd=None):
    """An extra walking along z from z_start toward z_end, looping. Returns boxes and (x, z)."""
    span = abs(z_end - z_start)
    sgn = 1 if z_end > z_start else -1
    rng = np.random.default_rng(seed)
    ph0 = rng.uniform(0, span)
    z = z_start + sgn * ((ph0 + speed * t) % span)
    yaw = (0.0 if sgn > 0 else math.pi) if yaw_fwd is None else yaw_fwd
    pose = walk_pose(t * speed * 3.4 + seed, 0.45)
    b, _ = character(extra_spec(seed), (x, 0, z), yaw, pose,
                     dict(mouth=["neutral", "smile", "flat"][seed % 3], eyes=blink(t, 3.3, seed * 0.37)))
    return b, (x, z)


def walker_x(seed, z, x_start, x_end, t, speed=1.2):
    """An extra walking across the frame along x, looping."""
    span = abs(x_end - x_start)
    sgn = 1 if x_end > x_start else -1
    rng = np.random.default_rng(seed)
    x = x_start + sgn * ((rng.uniform(0, span) + speed * t) % span)
    pose = walk_pose(t * speed * 3.4 + seed, 0.45)
    b, _ = character(extra_spec(seed), (x, 0, z), sgn * math.pi / 2, pose,
                     dict(mouth=["neutral", "smile", "flat"][seed % 3], eyes=blink(t, 3.3, seed * 0.37)))
    return b, (x, z)


_CAR_COLS = [(200, 50, 50), (50, 90, 180), (235, 235, 240), (40, 40, 46), (240, 190, 50), (80, 150, 90), (150, 150, 160)]


def car(c, yaw, seed=0, lights=False):
    r = np.random.default_rng(seed + 77)
    col = tuple(int(v) for v in _CAR_COLS[r.integers(0, len(_CAR_COLS))])
    R = rot_y(yaw)
    c = np.asarray(c, float)
    at = lambda v: c + R @ np.array(v, float)
    out = [Box(at((0, 1.1, 0)), (2.6, 1.3, 5.2), col, R),
           Box(at((0, 2.2, -0.3)), (2.3, 1.0, 2.8), col, R),
           Box(at((0, 2.2, 1.12)), (2.1, 0.8, 0.06), (120, 170, 210), R),       # windscreen
           Box(at((0, 2.2, -1.72)), (2.1, 0.8, 0.06), (120, 170, 210), R)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            out.append(Box(at((sx * 1.3, 0.5, sz * 1.65)), (0.4, 1.0, 1.0), (26, 26, 30), R))
        out.append(Box(at((sx * 0.85, 1.25, 2.62)), (0.55, 0.32, 0.06), (255, 236, 180) if lights else (230, 230, 220),
                       R, emissive=lights))
        out.append(Box(at((sx * 0.85, 1.25, -2.62)), (0.55, 0.32, 0.06), (230, 40, 40), R, emissive=lights))
    return out


def traffic(scene, t, lanes, z0, z1, n=4, seed=0, lights=False, speed=7.0):
    """Cars looping along z. lanes: list of (x, direction)."""
    span = z1 - z0
    for i in range(n):
        lx, d = lanes[i % len(lanes)]
        off = (i * span / n + seed * 13.0) % span
        z = z0 + ((off + d * speed * t) % span)
        scene.add(car((lx, 0, z), 0.0 if d > 0 else math.pi, seed=seed + i, lights=lights))
        scene.shadow(lx, z, 1.6, 2.8, 0.4)
        if lights:
            scene.glows.append((np.array([lx, 1.25, z + d * 2.7]), 60, (255, 220, 160), 0.6))


def birds(scene, t, n=6, seed=0, center=(0, 18, -30), spread=(30, 4, 10), speed=3.0, dark=False):
    """A loose flock of small blocky birds drifting across the sky, wings flapping."""
    r = np.random.default_rng(seed)
    col = (30, 30, 36) if dark else (60, 56, 60)
    cx, cy, cz = center
    for i in range(n):
        ox, oy, oz = r.uniform(-1, 1) * spread[0], r.uniform(-1, 1) * spread[1], r.uniform(-1, 1) * spread[2]
        x = cx - spread[0] * 1.5 + ((ox + spread[0] * 1.5 + speed * t) % (spread[0] * 3))
        y = cy + oy + 0.4 * math.sin(t * 1.3 + i)
        z = cz + oz
        flap = math.sin(t * 9 + i * 1.7) * 0.6
        body = np.array([x, y, z])
        scene.boxes.append(Box(body, (0.7, 0.25, 0.3), col))
        for sgn in (-1, 1):
            R = rot_z(sgn * flap)
            wc = body + R @ np.array([sgn * 0.55, 0, 0])
            scene.boxes.append(Box(wc, (0.8, 0.07, 0.35), col, R))
