"""Format sample: retro pixel art (drawn at 135x240, scaled 8x) with an RPG dialogue box."""
import math
import numpy as np
from PIL import Image, ImageDraw
import cairo
from common import S, W, H, run, current_caption

PW, PH, K = 135, 240, 8

WALL, WALL2, TRIM = (122, 72, 52), (104, 60, 44), (70, 40, 30)
FLOOR1, FLOOR2 = (176, 128, 84), (160, 112, 72)
SKY, SUN = (120, 190, 240), (255, 220, 90)
WOOD, WOODD = (140, 86, 48), (96, 58, 32)
SKIN, HAIR, CAP, COAT = (240, 196, 160), (235, 235, 235), (96, 70, 56), (52, 78, 130)
CUP, STEAM = (250, 250, 245), (230, 230, 230)


def scene(t):
    im = Image.new("RGB", (PW, PH), WALL)
    d = ImageDraw.Draw(im)
    for y in range(0, 150, 6):                      # wallpaper stripes
        d.line([(0, y), (PW, y)], fill=WALL2)
    d.rectangle([0, 128, PW, 150], fill=WALL2)
    d.line([(0, 128), (PW, 128)], fill=TRIM)
    for y in range(150, PH, 8):                     # checker floor
        for x in range(0, PW, 8):
            d.rectangle([x, y, x + 7, y + 7], fill=FLOOR1 if (x // 8 + y // 8) % 2 else FLOOR2)
    d.line([(0, 150), (PW, 150)], fill=TRIM)
    # window with drifting cloud
    d.rectangle([66, 34, 128, 100], fill=TRIM)
    d.rectangle([69, 37, 125, 97], fill=SKY)
    d.ellipse([108, 42, 120, 54], fill=SUN)
    cx = 60 + int(t * 6) % 80
    d.rectangle([cx, 62, cx + 14, 66], fill=(245, 245, 250)); d.rectangle([cx + 3, 59, cx + 10, 62], fill=(245, 245, 250))
    d.line([(97, 37), (97, 97)], fill=TRIM, width=2); d.line([(69, 67), (125, 67)], fill=TRIM, width=2)
    d.rectangle([66, 100, 128, 103], fill=WOODD)
    # sign + clock
    d.rectangle([8, 20, 56, 30], fill=(60, 30, 25)); d.rectangle([10, 22, 54, 28], fill=(200, 80, 70))
    d.ellipse([18, 38, 40, 60], fill=(240, 235, 220), outline=TRIM)
    d.line([(29, 49), (29, 42)], fill=(30, 30, 30)); d.line([(29, 49), (34, 50)], fill=(200, 40, 40))
    # lamp
    d.line([(96, 0), (96, 104)], fill=(40, 30, 25))
    d.polygon([(88, 112), (104, 112), (100, 104), (92, 104)], fill=(230, 150, 60))
    if int(t * 4) % 2 == 0:
        d.point([(96, 113)], fill=(255, 240, 180))
    # counter (left)
    d.rectangle([0, 112, 34, 150], fill=WOOD); d.rectangle([0, 110, 36, 113], fill=WOODD)
    d.rectangle([6, 96, 18, 110], fill=(150, 150, 160)); d.rectangle([9, 99, 12, 102], fill=(220, 60, 50))
    # table + chairs
    d.rectangle([76, 146, 124, 149], fill=WOODD)
    d.rectangle([98, 149, 101, 176], fill=WOODD); d.rectangle([92, 176, 107, 178], fill=WOODD)
    for (x0, back) in ((58, 58), (122, 131)):       # chairs: seat + backrest
        d.rectangle([x0, 160, x0 + 12, 162], fill=WOOD)
        d.rectangle([back, 136, back + 2, 178], fill=WOOD)
        d.rectangle([x0 + 1, 162, x0 + 2, 178], fill=WOOD); d.rectangle([x0 + 10, 162, x0 + 11, 178], fill=WOOD)
    # old man (seated, facing right)
    sip = 2.3 < t < 3.2
    d.rectangle([62, 140, 74, 160], fill=COAT)                       # torso
    d.rectangle([64, 160, 84, 164], fill=(60, 60, 70))               # thighs
    d.rectangle([82, 164, 85, 177], fill=(60, 60, 70)); d.rectangle([82, 177, 88, 179], fill=(30, 30, 30))
    d.rectangle([63, 126, 74, 139], fill=SKIN)                       # head
    d.rectangle([62, 128, 63, 134], fill=HAIR)
    d.rectangle([61, 122, 76, 126], fill=CAP); d.rectangle([74, 125, 79, 126], fill=CAP)
    blink = (t % 3.1) < 0.12
    d.rectangle([69, 130, 74, 132], outline=(40, 40, 40))           # glasses
    if not blink:
        d.point([(71, 131)], fill=(20, 20, 20))
    d.rectangle([70, 135, 75, 136], fill=HAIR)                       # moustache
    if sip:                                                          # arm up with the cup to the mouth
        d.rectangle([72, 142, 76, 145], fill=COAT); d.rectangle([75, 134, 78, 142], fill=COAT)
        d.rectangle([76, 133, 80, 138], fill=CUP)
    else:
        d.rectangle([72, 143, 84, 146], fill=COAT); d.rectangle([84, 143, 86, 145], fill=SKIN)
        d.rectangle([84, 140, 89, 145], fill=CUP); d.rectangle([89, 141, 90, 143], fill=CUP)
    # second cup across the table
    d.rectangle([108, 140, 113, 145], fill=CUP); d.rectangle([106, 141, 107, 143], fill=CUP)
    d.rectangle([106, 145, 115, 146], fill=(220, 220, 215))
    cold = max(0.0, min(1.0, (t - 4.5) / 0.8))
    for i in range(4):                                               # steam pixels
        for (sx, warm) in ((87, not sip), (110, cold < 1)):
            if not warm:
                continue
            ph = (t * 9 + i * 3.1 + sx) % 12
            if sx == 110 and np.random.default_rng(int(t * 30) + i).random() < cold:
                continue
            x = sx + int(1.5 * math.sin(t * 5 + i * 2))
            d.point([(x, 138 - int(ph))], fill=STEAM)
    return im


def draw(c, t, f):
    im = scene(t).resize((PW * K, PH * K), Image.NEAREST).convert("RGBA")
    a = np.array(im)
    buf = np.ascontiguousarray(a[..., [2, 1, 0, 3]])
    surf = cairo.ImageSurface.create_for_data(memoryview(buf).cast("B"), cairo.FORMAT_RGB24, W, H)
    c.set_source_surface(surf, 0, 0); c.paint()
    # CRT scanlines
    c.set_source_rgba(0, 0, 0, 0.08)
    for y in range(0, H, 8):
        c.rectangle(0, y, W, 2)
    c.fill()
    S.text(c, "ROSE CAFE", 32 * K, 220, 32, font="Press Start 2P", bold=False, col=(1, 0.95, 0.85))


def caption(c, t):
    s, age = current_caption(t)
    if not s:
        return
    x0, y0, bw, bh = 50, 1440, W - 100, 330
    c.set_source_rgb(0.08, 0.1, 0.25); c.rectangle(x0, y0, bw, bh); c.fill()
    c.set_source_rgb(1, 1, 1); c.set_line_width(10); c.rectangle(x0 + 10, y0 + 10, bw - 20, bh - 20); c.stroke()
    n = int(age * 32)                                    # typewriter
    shown = s[:n]
    words, lines, cur = shown.split(" "), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > 20 and cur:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    for i, l in enumerate(lines[:4]):
        S.text(c, l, x0 + 50, y0 + 95 + i * 64, 38, font="Press Start 2P", bold=False, col=(1, 1, 1), align="left")
    if n >= len(s) and int(t * 3) % 2 == 0:
        c.set_source_rgb(1, 1, 1)
        c.move_to(x0 + bw - 70, y0 + bh - 60); c.line_to(x0 + bw - 40, y0 + bh - 60); c.line_to(x0 + bw - 55, y0 + bh - 40)
        c.close_path(); c.fill()


run("4_piksel_sanati", draw, caption)
