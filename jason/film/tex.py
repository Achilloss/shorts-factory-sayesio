"""Painted textures (PPM files) for windows, signs, paper, screens and art. Everything is drawn here, nothing is downloaded."""
import hashlib, math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "cache", "film", "tex")
F = "/usr/share/fonts/"
FONTS = {"b": F + "opentype/inter/Inter-Bold.otf", "r": F + "opentype/inter/Inter-Medium.otf", "x": F + "opentype/inter/Inter-ExtraBold.otf",
         "s": F + "truetype/liberation/LiberationSerif-Bold.ttf", "si": F + "truetype/liberation/LiberationSerif-Italic.ttf",
         "m": F + "truetype/liberation/LiberationMono-Bold.ttf", "o": "/root/.fonts/Oswald-Bold.ttf"}
VER = "3"


def font(k, s):
    p = FONTS[k]
    return ImageFont.truetype(p if os.path.exists(p) else FONTS["b"], int(s))


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else tuple(int(v) for v in c)


def cached(fn):
    def w(*a, **k):
        h = hashlib.sha1(repr((fn.__name__, a, sorted(k.items()), VER)).encode()).hexdigest()[:12]
        p = os.path.abspath(os.path.join(DIR, f"{fn.__name__}_{h}.ppm"))
        if not os.path.exists(p):
            os.makedirs(DIR, exist_ok=True)
            fn(*a, **k).convert("RGB").save(p + ".tmp", "PPM")
            os.replace(p + ".tmp", p)
        return p
    return w


def vgrad(w, h, *cols):
    ys = np.linspace(0, len(cols) - 1, h)
    c = np.array([rgb(q) for q in cols], float)
    i = np.minimum(ys.astype(int), len(cols) - 2)
    f = (ys - i)[:, None]
    a = c[i] * (1 - f) + c[i + 1] * f
    return Image.fromarray(np.repeat(a[:, None], w, 1).astype(np.uint8))


def text(d, xy, t, f, fill, anchor="mm", track=0):
    if not track:
        d.text(xy, t, font=f, fill=fill, anchor=anchor)
        return
    w = sum(d.textlength(c, font=f) + track for c in t) - track
    x = xy[0] - (w / 2 if anchor[0] == "m" else 0)
    for c in t:
        d.text((x, xy[1]), c, font=f, fill=fill, anchor="l" + anchor[1])
        x += d.textlength(c, font=f) + track


def glow(im, r, k=1.0):
    b = im.filter(ImageFilter.GaussianBlur(r))
    return Image.fromarray(np.clip(np.asarray(im, float) + np.asarray(b, float) * k, 0, 255).astype(np.uint8))


@cached
def gradient(a, b):
    return vgrad(16, 128, a, b)


@cached
def city(seed=0):
    w, h = 2400, 620
    im = vgrad(w, h, "#0a1238", "#22306e", "#5a4a86", "#9a6a86")
    d = ImageDraw.Draw(im)
    r = random.Random(seed + 5)
    for layer, (n, base, amp, col) in enumerate(((60, 330, 170, "#2c3470"), (46, 400, 230, "#1e2658"), (36, 500, 250, "#141a42"))):
        for i in range(n):
            x = r.uniform(-40, w)
            bw, bh = r.uniform(34, 90), r.uniform(.25, 1) * amp
            y = base + 120 - bh
            d.rectangle((x, y, x + bw, h), fill=rgb(col))
            if r.random() < .2:
                d.polygon(((x, y), (x + bw / 2, y - bw * .9), (x + bw, y)), fill=rgb(col))
            for wx in range(int(x) + 5, int(x + bw) - 5, 9):
                for wy in range(int(y) + 8, h, 13):
                    if r.random() < .30:
                        c = r.choice([(255, 206, 120), (255, 180, 90), (190, 210, 255), (255, 230, 170)])
                        k = r.uniform(.45, 1) * (.55 + .22 * layer)
                        d.rectangle((wx, wy, wx + 4, wy + 6), fill=tuple(int(v * k) for v in c))
    # the river city's landmarks, abstracted: a glass shard and a clock tower
    d.polygon(((1500, 120), (1450, h), (1552, h)), fill=(40, 52, 110))
    for y in range(180, h, 12):
        k = (y - 120) / (h - 120) * 50
        d.line((1500 - k, y, 1500 + k, y), fill=(92, 112, 190))
    d.rectangle((620, 250, 668, h), fill=(34, 32, 70))
    d.polygon(((614, 250), (644, 170), (674, 250)), fill=(34, 32, 70))
    d.ellipse((626, 262, 662, 298), fill=(255, 226, 150))
    return glow(im, 9, .5)


@cached
def garden_night():
    im = vgrad(400, 700, "#1a2a68", "#4a5aa0", "#8a7ab0", "#2a3a50")
    d = ImageDraw.Draw(im)
    r = random.Random(2)
    d.ellipse((250, 70, 320, 140), fill=(250, 240, 214))
    for i in range(60):
        x, y = r.uniform(0, 400), r.uniform(430, 700)
        s = r.uniform(30, 80)
        d.ellipse((x - s, y - s * .7, x + s, y + s), fill=(int(20 + 20 * r.random()), int(44 + 26 * r.random()), int(60 + 20 * r.random())))
    for i in range(26):
        x, y = 16 * i, 420 + 34 * math.sin(i * .5)
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(255, 214, 130))
    return glow(im, 7, .7)


@cached
def rainy_window(k=0):
    im = vgrad(640, 460, "#1c2a62", "#3a4a8a", "#5a5486")
    d = ImageDraw.Draw(im)
    r = random.Random(k)
    for i in range(38):
        x, y, s = r.uniform(0, 640), r.uniform(160, 460), r.uniform(8, 32)
        c = r.choice([(255, 180, 90), (255, 120, 100), (130, 170, 255), (255, 220, 150)])
        q = r.uniform(.3, .8)
        d.ellipse((x - s, y - s, x + s, y + s), fill=tuple(int(v * q) for v in c))
    im = im.filter(ImageFilter.GaussianBlur(7))
    d = ImageDraw.Draw(im)
    for i in range(420):
        x, y, s = r.uniform(0, 640), r.uniform(0, 460), r.uniform(.8, 2.8)
        d.ellipse((x - s, y - s, x + s, y + s * 1.4), fill=(150, 175, 225))
    for i in range(26):
        x, y = r.uniform(0, 640), r.uniform(0, 300)
        d.line((x, y, x + r.uniform(-4, 4), y + r.uniform(40, 150)), fill=(120, 145, 205), width=2)
    return im


@cached
def day_street():
    im = vgrad(900, 560, "#a8c8f0", "#f0dcc0", "#d8b898")
    d = ImageDraw.Draw(im)
    r = random.Random(6)
    x = -20
    while x < 900:
        w = r.uniform(90, 160)
        c = rgb(r.choice(["#b87a68", "#d0a080", "#8a7aa0", "#c89070", "#90a0b8"]))
        y = r.uniform(60, 160)
        d.rectangle((x, y, x + w, 460), fill=c)
        for a in range(int(x) + 14, int(x + w) - 20, 32):
            for b in range(int(y) + 20, 330, 46):
                d.rectangle((a, b, a + 16, b + 26), fill=(244, 236, 214))
        d.rectangle((x + 8, 372, x + w - 8, 460), fill=tuple(int(v * .6) for v in c))
        d.rectangle((x + 4, 356, x + w - 4, 374), fill=rgb(r.choice(["#c84a4a", "#3a7a8a", "#e0a040"])))
        x += w
    d.rectangle((0, 460, 900, 560), fill=(150, 140, 150))
    return im.filter(ImageFilter.GaussianBlur(3.5))


@cached
def shopfront(k):
    r = random.Random(k)
    im = vgrad(420, 330, "#ffd890", "#f0a860", "#a8623c")
    d = ImageDraw.Draw(im)
    for y in (120, 210, 300):
        d.rectangle((0, y, 420, y + 8), fill=(110, 62, 44))
        x = 8
        while x < 410:
            w, h = r.uniform(12, 34), r.uniform(24, 72)
            d.rounded_rectangle((x, y - h, x + w, y), 4, fill=rgb(r.choice(["#b84a4a", "#4a7a9a", "#e8d8b0", "#5a9a6a", "#8a5aa0", "#d88a3a"])))
            x += w + r.uniform(3, 14)
    return im.filter(ImageFilter.GaussianBlur(1.6))


@cached
def sign(t, col="#ffe6b0", big=False, back="#1a1836", script=False):
    f = font("si" if script else "o" if big else "s", 150)
    w = int(ImageDraw.Draw(Image.new("RGB", (8, 8))).textlength(t, font=f) + (0 if script else 14 * len(t)))
    im = Image.new("RGB", (max(w + 130, 700), 230), rgb(back))
    text(ImageDraw.Draw(im), (im.width / 2, 116), t, f, rgb(col), track=0 if script else 14)
    return glow(im, 14, .55 if sum(rgb(back)) < 300 else 0)


@cached
def painting(k):
    r = random.Random(k)
    im = vgrad(600, 440, *(("#f0b070", "#c8607a", "#3a3a7a") if k == 1 else ("#f0e0c0", "#e08a60", "#7a3a5a")))
    d = ImageDraw.Draw(im)
    for i in range(5):
        y = 230 + i * 44
        pts = [(x, y + 24 * math.sin(x / 90 + i * 1.7) + 10 * math.sin(x / 31 + i)) for x in range(0, 601, 12)]
        q = 1 - i * .16
        d.polygon(pts + [(600, 440), (0, 440)], fill=(int(90 * q), int(80 * q), int(150 * q)))
    d.ellipse((360, 90, 440, 170), fill=(255, 236, 190))
    d.rectangle((0, 0, 599, 439), outline=(206, 164, 84), width=26)
    d.rectangle((26, 26, 573, 413), outline=(120, 84, 44), width=5)
    return im


@cached
def crest():
    im = Image.new("RGB", (400, 400), rgb("#4a2a34"))
    d = ImageDraw.Draw(im)
    g = (226, 186, 100)
    d.ellipse((20, 20, 380, 380), outline=g, width=12)
    d.ellipse((46, 46, 354, 354), outline=g, width=4)
    d.line((200, 110, 200, 290), fill=g, width=10)
    d.line((110, 150, 290, 150), fill=g, width=8)
    for x in (110, 290):
        d.line((x, 150, x - 34, 220), fill=g, width=4)
        d.line((x, 150, x + 34, 220), fill=g, width=4)
        d.pieslice((x - 40, 190, x + 40, 254), 0, 180, fill=g)
    d.rectangle((150, 288, 250, 302), fill=g)
    return im


def paper(w, h, c=(246, 240, 226), seed=1):
    r = np.random.default_rng(seed)
    n = np.asarray(Image.fromarray(r.integers(0, 255, (h // 8, w // 8), np.uint8)).resize((w, h), 3), float) - 127
    a = np.array(c, float)[None, None] + n[..., None] * .035 + r.normal(0, 1.6, (h, w, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


@cached
def noticeboard(k=0):
    im = paper(900, 600, (176, 130, 84), k)
    d = ImageDraw.Draw(im)
    r = random.Random(k)
    for i in range(12):
        x, y = 30 + (i % 4) * 215 + r.uniform(-10, 10), 26 + (i // 4) * 186 + r.uniform(-10, 10)
        w, h = r.uniform(130, 180), r.uniform(120, 160)
        c = r.choice([(246, 240, 226), (250, 226, 140), (190, 220, 240), (244, 190, 180)])
        d.rectangle((x + 4, y + 5, x + w + 4, y + h + 5), fill=(120, 84, 52))
        d.rectangle((x, y, x + w, y + h), fill=c)
        for j in range(int(h // 18) - 2):
            d.line((x + 12, y + 26 + j * 17, x + w * r.uniform(.6, .92), y + 26 + j * 17), fill=(90, 90, 110), width=4)
        d.ellipse((x + w / 2 - 7, y + 2, x + w / 2 + 7, y + 16), fill=(214, 60, 50))
    d.rectangle((0, 0, 899, 599), outline=(110, 74, 46), width=18)
    return im


@cached
def spreadsheet():
    im = Image.new("RGB", (560, 340), (236, 240, 248))
    d = ImageDraw.Draw(im)
    r = random.Random(1)
    d.rectangle((0, 0, 560, 34), fill=(48, 84, 150))
    for y in range(44, 340, 20):
        for x in range(8, 560, 92):
            d.rectangle((x, y, x + r.uniform(20, 76), y + 8), fill=(110, 124, 160) if r.random() < .85 else (214, 90, 70))
    return im


@cached
def shipyard_view():
    im = vgrad(800, 420, "#16204e", "#3a4884", "#8a6a80")
    d = ImageDraw.Draw(im)
    for x in (120, 420, 640):
        c = (196, 128, 48)
        d.rectangle((x, 90, x + 12, 420), fill=c)
        d.rectangle((x + 60, 90, x + 72, 420), fill=c)
        d.rectangle((x - 80, 80, x + 190, 94), fill=c)
        for y in range(100, 420, 44):
            d.line((x, y, x + 72, y + 44), fill=c, width=5)
        d.ellipse((x + 28, 60, x + 42, 74), fill=(255, 80, 60))
    d.rectangle((0, 330, 800, 420), fill=(26, 32, 66))
    r = random.Random(2)
    for i in range(50):
        x, y = r.uniform(0, 800), r.uniform(280, 410)
        d.ellipse((x, y, x + 6, y + 6), fill=(255, 210, 130))
    return glow(im, 8, .6)


@cached
def menu():
    im = Image.new("RGB", (800, 620), (38, 44, 50))
    d = ImageDraw.Draw(im)
    text(d, (400, 74), "Cafe Rosa", font("si", 88), (250, 226, 180))
    for i, (a, b) in enumerate((("Flat white", "3.20"), ("Cappuccino", "3.40"), ("Pot of tea", "2.60"), ("Lemon cake", "3.80"), ("Toast & jam", "2.90"))):
        d.text((90, 160 + i * 80), a, font=font("si", 56), fill=(236, 232, 222))
        d.text((710, 160 + i * 80), b, font=font("si", 56), fill=(250, 200, 120), anchor="ra")
    d.rectangle((0, 0, 799, 619), outline=(170, 110, 70), width=22)
    return im


@cached
def drum(k):
    im = Image.new("RGB", (300, 300), (30, 44, 84))
    d = ImageDraw.Draw(im)
    r = random.Random(k)
    for i in range(16):
        a, q = r.uniform(0, 6.28), r.uniform(0, 90)
        x, y, s = 150 + q * math.cos(a), 170 + q * math.sin(a), r.uniform(24, 56)
        d.ellipse((x - s, y - s * .7, x + s, y + s * .7), fill=rgb(r.choice(["#c84a5a", "#e8d8c0", "#4a80b8", "#e0a040", "#6a5aa0", "#f0f0f4"])))
    return im.filter(ImageFilter.GaussianBlur(3))


@cached
def blueprint():
    im = Image.new("RGB", (900, 560), (36, 78, 150))
    d = ImageDraw.Draw(im)
    for x in range(0, 900, 30):
        d.line((x, 0, x, 560), fill=(56, 100, 172))
    for y in range(0, 560, 30):
        d.line((0, y, 900, y), fill=(56, 100, 172))
    w = (224, 236, 255)
    d.line([(90, 330), (160, 420), (700, 420), (820, 310), (90, 330)], fill=w, width=5)
    d.rectangle((300, 220, 480, 322), outline=w, width=4)
    d.rectangle((520, 180, 570, 318), outline=w, width=4)
    text(d, (450, 80), "EASTGATE  DRY DOCK 2", font("m", 44), w)
    d.line((90, 470, 820, 470), fill=w, width=2)
    return im


def wave(d, x0, x1, y, amp, col, seed, step=5, w=3):
    r = random.Random(seed)
    v = 0
    for x in range(x0, x1, step):
        v = .6 * v + .4 * r.random() * (1 if math.sin(x / 47 + seed) > -.35 else .12)
        d.line((x, y - amp * v, x, y + amp * v), fill=col, width=w)


@cached
def waves():
    im = Image.new("RGB", (1200, 580), (14, 20, 44))
    d = ImageDraw.Draw(im)
    for i, (y, c, t) in enumerate(((170, (90, 220, 255), "HALE_AWARD_ORIGINAL.wav"), (420, (255, 120, 90), "HALE_AWARD_EDIT_v7.wav"))):
        d.rounded_rectangle((20, y - 130, 1180, y + 110), 14, fill=(24, 34, 70))
        d.text((44, y - 122), t, font=font("m", 30), fill=(210, 220, 245))
        wave(d, 40, 1160, y + 10, 84, c, 5)
        if i:
            d.rectangle((560, y - 80, 640, y + 98), fill=(24, 34, 70))
            text(d, (600, y + 10), "- 2.0 s", font("b", 26), (255, 220, 120))
    return im


@cached
def editor(k):
    im = Image.new("RGB", (900, 510), (18, 22, 46))
    d = ImageDraw.Draw(im)
    r = random.Random(k)
    if k in (0, 2):
        for i in range(6):
            y = 30 + i * 78
            x = 20
            while x < 870:
                w = r.uniform(50, 190)
                d.rounded_rectangle((x, y, min(x + w, 880), y + 58), 6, fill=rgb(r.choice(["#3a6ad0", "#30a08a", "#c85a5a", "#8a5ad0", "#d0a040"])))
                x += w + 5
        d.line((470, 0, 470, 510), fill=(255, 90, 80), width=5)
    elif k == 1:
        im.paste(vgrad(820, 380, "#28407a", "#8a6a8a", "#30304a"), (40, 30))
        d.ellipse((400, 90, 500, 210), fill=(226, 180, 150))
        d.pieslice((390, 70, 510, 190), 180, 360, fill=(60, 42, 34))
        d.rounded_rectangle((340, 214, 560, 410), 40, fill=(206, 200, 190))
        d.ellipse((56, 46, 78, 68), fill=(255, 60, 50))
        d.text((90, 42), "REC  AWARD NIGHT", font=font("m", 26), fill=(255, 255, 255))
        d.rounded_rectangle((40, 440, 860, 470), 6, fill=(50, 60, 110))
        d.rounded_rectangle((40, 440, 420, 470), 6, fill=(255, 110, 90))
    else:
        for i in range(4):
            wave(d, 20, 880, 80 + i * 116, 46, (130, 240, 190), k * 10 + i)
    return im
