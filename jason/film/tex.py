"""Painted textures (PPM files) for windows, signs, paper, screens and art. Everything is drawn here, nothing is downloaded."""
import hashlib, math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "cache", "film", "tex")
F = "/usr/share/fonts/"
FONTS = {"b": F + "opentype/inter/Inter-Bold.otf", "r": F + "opentype/inter/Inter-Medium.otf", "x": F + "opentype/inter/Inter-ExtraBold.otf",
         "s": F + "truetype/liberation/LiberationSerif-Bold.ttf", "si": F + "truetype/liberation/LiberationSerif-Italic.ttf",
         "m": F + "truetype/liberation/LiberationMono-Bold.ttf", "o": "/root/.fonts/Oswald-Bold.ttf"}
VER = "5"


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


# ------------------------------------------------------------------------------------------------ paper and screens
INKC = (40, 44, 66)


def sig(d, x, y, k=1.0, col=(36, 66, 170), smudge=True):
    """a quick hand-written signature with the thumb smudge that runs through the story"""
    if smudge:
        for i in range(26):
            a = i * .5
            d.ellipse((x + 236 * k + 34 * k * math.cos(a) * (i / 26) - 9 * k, y - 16 * k + 25 * k * math.sin(a) * (i / 26) - 7 * k,
                       x + 236 * k + 34 * k * math.cos(a) * (i / 26) + 9 * k, y - 16 * k + 25 * k * math.sin(a) * (i / 26) + 7 * k), fill=(138, 152, 212))
    P = []
    for i in range(150):
        t = i / 149
        P.append((x + 270 * k * t + 13 * k * math.sin(t * 34), y - (42 * math.sin(t * 27 + .6) * (1 - .62 * t) + 24 * (t < .15) + 7 * math.sin(t * 60)) * k))
    d.line(P, fill=col, width=max(3, int(5 * k)), joint="curve")
    d.line((x - 8 * k, y + 28 * k, x + 290 * k, y + 14 * k), fill=col, width=max(2, int(4 * k)))


@cached
def doc(title, rows, total="", signed=0, stamp="", kind="doc", frozen=0):
    w, h = 1400, 1000
    im = paper(w, h, (247, 242, 230), len(title))
    d = ImageDraw.Draw(im)
    bar = {"doc": (44, 58, 110), "statement": (36, 96, 104)}[kind]
    d.rectangle((0, 0, w, 118), fill=bar)
    f = 58
    while d.textlength(title, font=font("x", f)) > w - 110:
        f -= 2
    d.text((54, 60), title, font=font("x", f), fill=(255, 250, 238), anchor="lm")
    y = 196
    rs = [r.split("|") for r in rows.split(";") if r]
    single = all(len(r) == 1 or not r[0].strip() or len(r) > 1 for r in rs)
    step = min(112, 480 // max(1, len(rs)))
    for r in rs:
        r = [c.strip() for c in r]
        if len(r) == 1:
            d.text((70, y), r[0], font=font("b", 50), fill=INKC)
        else:
            d.text((70, y), r[0], font=font("b", 50), fill=(92, 96, 122))
            fs = 52
            while d.textlength(r[1], font=font("x", fs)) > 760:
                fs -= 2
            d.text((w - 70, y), r[1], font=font("x", fs), fill=(176, 40, 44) if r[1].startswith("-") else INKC, anchor="ra")
        y += step
        d.line((70, y - 26, w - 70, y - 26), fill=(206, 200, 188), width=3)
    if total:
        d.rectangle((54, 700, w - 54, 822), fill=(214, 228, 240) if frozen else (252, 226, 160))
        d.text((84, 761), "BALANCE" if kind == "statement" else "TOTAL", font=font("x", 54), fill=INKC, anchor="lm")
        d.text((w - 84, 761), total, font=font("x", 70), fill=(30, 100, 190) if frozen else (170, 34, 40), anchor="rm")
    if signed:
        d.text((70, 906), "Signed", font=font("r", 38), fill=(110, 112, 132), anchor="lm")
        d.line((230, 940, 620, 940), fill=(120, 120, 140), width=3)
        sig(d, 260, 918, 1.0)
    else:
        for i in range(3):
            d.line((70, 868 + i * 36, w * (.62 - .13 * i), 868 + i * 36), fill=(190, 188, 190), width=9)
    if stamp:
        s = Image.new("RGBA", (900, 170), (0, 0, 0, 0))
        q = ImageDraw.Draw(s)
        fs = 66
        while q.textlength(stamp, font=font("x", fs)) > 800:
            fs -= 2
        q.rounded_rectangle((6, 6, 893, 163), 18, outline=(206, 34, 40, 235), width=11)
        q.text((450, 86), stamp, font=font("x", fs), fill=(206, 34, 40, 235), anchor="mm")
        s = s.rotate(7, expand=True, resample=3).resize((760, 215))
        im.paste(s, (616, 806 if not total else 800), s)
    return im


def cwrap(d, t, f, w):
    out, cur = [], ""
    for q in t.split():
        if cur and d.textlength(cur + " " + q, font=f) > w:
            out.append(cur)
            cur = q
        else:
            cur = (cur + " " + q).strip()
    return out + [cur]


@cached
def phone(mode, a="", b="", out=0):
    w, h = 1300, 640       # the phone lies sideways to the lens so that its text can be large
    im = vgrad(w, h, "#101a44", "#26408a")
    d = ImageDraw.Draw(im)
    if mode == "call":
        d.ellipse((90, 170, 390, 470), fill=(86, 110, 190))
        d.ellipse((190, 230, 290, 330), fill=(232, 238, 255))
        d.pieslice((140, 340, 340, 540), 180, 360, fill=(232, 238, 255))
        fs = 104
        while d.textlength(a, font=font("x", fs)) > 780:
            fs -= 2
        d.text((450, 240), a, font=font("x", fs), fill=(255, 255, 255), anchor="lm")
        d.text((450, 336), b, font=font("r", 54), fill=(180, 200, 250), anchor="lm")
        for x, c in ((520, (228, 62, 56)), (760, (54, 190, 96))):
            d.ellipse((x - 62, 430, x + 62, 554), fill=c)
            d.arc((x - 30, 470, x + 30, 530), 200, 340, fill=(255, 255, 255), width=14)
    elif mode == "web":
        im = Image.new("RGB", (w, h), (244, 246, 250))
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, w, 120), fill=(26, 60, 120))
        d.text((50, 62), a, font=font("x", 62), fill=(255, 255, 255), anchor="lm")
        L = b.split(";")
        for i, t in enumerate(L):
            f = font("x" if i in (0, 2) else "r", 74 if i in (0, 2) else 50)
            d.text((60, 190 + i * 104), t, font=f, fill=(184, 36, 40) if i == 2 else (34, 42, 70), anchor="lm")
    elif mode == "msg":
        d.rectangle((0, 0, w, 104), fill=(18, 28, 66))
        d.text((50, 54), a, font=font("x", 54), fill=(255, 255, 255), anchor="lm")
        f = font("b", 68)
        L = cwrap(d, b, f, 960)
        bw = max(d.textlength(t, font=f) for t in L) + 90
        x = w - bw - 50 if out else 50
        d.rounded_rectangle((x, 170, x + bw, 210 + 92 * len(L)), 40, fill=(60, 130, 240) if out else (238, 241, 250))
        for i, t in enumerate(L):
            d.text((x + 45, 236 + i * 92), t, font=f, fill=(255, 255, 255) if out else (26, 32, 60), anchor="lm")
        d.text((x + 10 if not out else w - 60, 244 + 92 * len(L)), "Delivered" if out else "now", font=font("r", 38), fill=(170, 190, 240), anchor="lm" if not out else "rm")
    elif mode in ("voice", "rec"):
        d.text((60, 90), ("Voice note to " + a) if mode == "voice" else "RECORDING", font=font("x", 66), fill=(255, 255, 255) if mode == "voice" else (255, 90, 80), anchor="lm")
        wave(d, 60, 1240, 330, 130, (110, 220, 255) if mode == "voice" else (255, 120, 100), 5, step=16, w=9)
        d.ellipse((70, 510, 130, 570), fill=(255, 60, 54))
        d.text((160, 540), "00:14" if mode == "voice" else "00:02", font=font("b", 58), fill=(255, 255, 255), anchor="lm")
    elif mode == "video":
        d.text((60, 92), a, font=font("x", 66), fill=(255, 255, 255), anchor="lm")
        d.rounded_rectangle((60, 160, 1240, 570), 30, fill=(12, 16, 36))
        d.polygon(((590, 270), (590, 460), (750, 365)), fill=(255, 255, 255))
    return im


@cached
def text_overlay(*rows, w=1920, h=1080):
    """rows: (x, y, text, font, size, colour, anchor, track). Black is transparent."""
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    for r in rows:
        if r[0] == "rect":
            d.rectangle(r[1:5], outline=r[5], width=r[6])
            continue
        if r[0] == "dot":
            d.ellipse((r[1] - r[3], r[2] - r[3], r[1] + r[3], r[2] + r[3]), fill=r[4])
            continue
        x, y, t, f, s, c, a, tr = r
        text(d, (x, y), t, font(f, s), c, a, tr)
    return im


def portrait(d, x, y, w, h, r):
    skin = r.choice([(240, 200, 172), (150, 100, 72), (214, 164, 126), (104, 66, 48), (228, 184, 150)])
    bg = r.choice([(120, 150, 190), (190, 160, 120), (130, 170, 150), (170, 140, 170)])
    d.rectangle((x, y, x + w, y + h), fill=(250, 246, 236))
    d.rectangle((x + w * .07, y + w * .07, x + w * .93, y + h * .80), fill=bg)
    cx, cy, q = x + w / 2, y + h * .38, w * .20
    d.pieslice((cx - q * 2, cy + q * .95, cx + q * 2, cy + q * 4.2), 180, 360, fill=r.choice([(226, 120, 40), (54, 84, 140), (200, 204, 60), (120, 60, 60)]))
    d.rectangle((x + w * .07, y + h * .80, x + w * .93, y + h * .815), fill=(250, 246, 236))
    d.ellipse((cx - q * 1.08, cy - q * 1.35, cx + q * 1.08, cy + q * .2), fill=r.choice([(50, 36, 32), (120, 80, 50), (170, 170, 176), (240, 180, 50)]))
    d.ellipse((cx - q, cy - q * 1.1, cx + q, cy + q * 1.25), fill=skin)
    for s in (-1, 1):
        d.ellipse((cx + s * q * .42 - q * .12, cy - q * .14, cx + s * q * .42 + q * .12, cy + q * .14), fill=(40, 30, 34))
    d.arc((cx - q * .45, cy + q * .2, cx + q * .45, cy + q * .8), 20, 160, fill=(130, 60, 56), width=max(2, int(q * .12)))
    d.line((x + w * .2, y + h * .9, x + w * .8, y + h * .9), fill=(120, 120, 140), width=max(2, int(w * .03)))


@cached
def worker_photo(k):
    im = Image.new("RGB", (220, 280))
    portrait(ImageDraw.Draw(im), 0, 0, 219, 279, random.Random(k * 7 + 1))
    return im


@cached
def banner_names():
    w, h = 1500, 800
    im = Image.new("RGB", (w, h), (30, 54, 116))
    d = ImageDraw.Draw(im)
    for i in range(0, w, 150):
        d.rectangle((i, 0, i + 74, 70), fill=(236, 184, 60))
        d.rectangle((i, h - 70, i + 74, h), fill=(236, 184, 60))
    text(d, (w / 2, 150), "PAY THE EASTGATE 37", font("o", 110), (255, 240, 210), track=8)
    N = ("F. Osei;A. Bello;T. Byrne;M. Costa;S. Khan;P. Doran;L. Novak;R. Singh;J. Adeyemi;K. Walsh;D. Petrov;G. Mensah;H. Ali;C. Murphy;E. Silva;"
         "O. Danso;W. Clarke;Y. Demir;N. Popa;B. Quinn;V. Ionescu;I. Owusu;Z. Kaya;A. Flynn;M. Lopes;S. Reid;T. Boateng;P. Nowak;J. Grant;R. Amari;"
         "D. Lynch;K. Mori;L. Evans;F. Santos;H. Boyle;G. Rossi;C. Appiah").split(";")
    for i, n in enumerate(N):
        d.text((90 + (i % 5) * 272, 236 + (i // 5) * 60), n, font=font("si", 46), fill=(250, 236, 206))
    return im


@cached
def plate_text(t, size=90, col="#2a2030", back="#e0b860", w=700, h=240, f="x"):
    im = Image.new("RGB", (w, h), rgb(back))
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, w - 11, h - 11), outline=rgb(col), width=6)
    L = t.split("|")
    for i, q in enumerate(L):
        s = size
        while d.textlength(q, font=font(f, s)) > w - 60:
            s -= 2
        d.text((w / 2, h / 2 + (i - (len(L) - 1) / 2) * size * 1.15), q, font=font(f, s), fill=rgb(col), anchor="mm")
    return im


@cached
def ticket(name):
    im = paper(1100, 460, (250, 244, 232), 3)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1100, 96), fill=(196, 44, 60))
    d.text((40, 50), "AIR MALTA   BOARDING PASS", font=font("x", 50), fill=(255, 250, 240), anchor="lm")
    for x, y, a, b in ((44, 130, "PASSENGER", name), (44, 290, "FROM - TO", "LONDON - MALTA"), (690, 130, "ONE WAY", "SEAT 4A")):
        d.text((x, y), a, font=font("r", 34), fill=(130, 126, 140))
        d.text((x, y + 42), b, font=font("x", 64 if len(b) < 12 else 58), fill=(34, 36, 64))
    r = random.Random(4)
    x = 700
    while x < 1060:
        w = r.choice([4, 7, 11])
        d.rectangle((x, 320, x + w, 430), fill=(34, 36, 64))
        x += w + r.choice([4, 8])
    return im


@cached
def card_back():
    im = Image.new("RGB", (900, 560), (32, 38, 70))
    d = ImageDraw.Draw(im)
    d.rectangle((14, 14, 885, 545), outline=(210, 170, 90), width=8)
    text(d, (450, 130), "ARTHUR WARD", font("s", 78), (240, 214, 150))
    text(d, (450, 210), "1959 - 2024", font("si", 56), (210, 196, 170))
    d.rectangle((250, 290, 650, 490), fill=(246, 244, 238))
    r = random.Random(9)
    for i in range(20):
        for j in range(10):
            if r.random() < .5:
                d.rectangle((250 + i * 20, 290 + j * 20, 269 + i * 20, 309 + j * 20), fill=(26, 26, 40))
    d.line([(250, 420), (390, 370), (470, 410), (650, 330)], fill=(246, 244, 238), width=8)
    return im


@cached
def headstone(tie=0):
    im = paper(700, 900, (150, 154, 176), 6)
    d = ImageDraw.Draw(im)
    for x, y, t, f, s in ((350, 250, "ELENA WARD", "s", 88), (350, 370, "1997 - 2046", "s", 60), (350, 520, "She was going", "si", 54), (350, 590, "to tell you.", "si", 54)):
        text(d, (x + 3, y + 4), t, font(f, s), (206, 210, 226))
        text(d, (x, y), t, font(f, s), (52, 54, 78))
    return im


@cached
def clock(h, m):
    im = Image.new("RGB", (700, 700), (30, 32, 54))
    d = ImageDraw.Draw(im)
    d.ellipse((4, 4, 696, 696), fill=(240, 232, 214))
    for i in range(60):
        a = i * math.pi / 30
        r0 = 286 if i % 5 else 262
        d.line((350 + r0 * math.sin(a), 350 - r0 * math.cos(a), 350 + 312 * math.sin(a), 350 - 312 * math.cos(a)), fill=(40, 38, 54), width=6 if i % 5 else 14)
    for i in range(1, 13):
        a = i * math.pi / 6
        d.text((350 + 220 * math.sin(a), 350 - 220 * math.cos(a)), str(i), font=font("b", 60), fill=(40, 38, 54), anchor="mm")
    for a, L, w in ((math.tau * ((h % 12) + m / 60) / 12, 150, 22), (math.tau * m / 60, 236, 14)):
        d.line((350 - 30 * math.sin(a), 350 + 30 * math.cos(a), 350 + L * math.sin(a), 350 - L * math.cos(a)), fill=(26, 24, 40), width=w)
    a = math.tau * .52
    d.line((350, 350, 350 + 240 * math.sin(a), 350 - 240 * math.cos(a)), fill=(206, 40, 40), width=6)
    d.ellipse((332, 332, 368, 368), fill=(26, 24, 40))
    return im


@cached
def led(big, small):
    im = Image.new("RGB", (1200, 560), (14, 12, 22))
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, 1191, 551), outline=(70, 66, 90), width=16)
    text(d, (600, 230), big, font("m", 270), (255, 150, 40))
    text(d, (600, 450), small, font("m", 92), (255, 96, 70))
    return glow(im, 16, .8)


@cached
def lift(caption):
    from PIL import ImageOps
    im = still_image("office", "", [("jason", "C", "neutral", [])], "ms", 1, 900, 506)
    im = ImageOps.grayscale(im).convert("RGB")
    c = Image.new("RGB", (900, 700), (150, 24, 30))
    c.paste(im, (0, 0))
    d = ImageDraw.Draw(c)
    d.rectangle((0, 500, 900, 700), fill=(176, 28, 34))
    text(d, (450, 560), "SECURITY ALERT", font("x", 50), (255, 220, 200), track=6)
    text(d, (450, 638), caption, font("x", 74), (255, 255, 255))
    return c


def still_image(loc, var, people, size, ep, w, h, mod=None, cam=None):
    """a picture taken inside the film's own world, used on screens and in photographs"""
    import subprocess, tempfile
    import stage
    with tempfile.TemporaryDirectory() as td:
        o = stage.Out(td)
        tl = dict(part=0, says=[], shots=[])
        sh = dict(k="shot", ep=ep, loc=loc, var=var, start=0., end=2., size=size, move="hold",
                  people=[dict(id=a, pos=b, expr=c, flags=list(f)) for a, b, c, f in people])
        stage.shot(o, tl, 1, sh, mod=mod, camfix=cam)
        o.write()
        r = subprocess.run([os.path.join(DIR, "..", "bin", "film"), td + "/scene.txt", str(w), str(h), "@24"], capture_output=True)
        assert len(r.stdout) == w * h * 3, r.stderr[-300:]
        return Image.frombytes("RGB", (w, h), r.stdout)


@cached
def news(headline, ticker, tag="", smoke=0):
    im = still_image("street", "fire" if smoke else "", [("reporter", "L", "neutral", []), ("jason", "R", "fear" if smoke else "smile", [])], "two", 5 if smoke else 1, 1280, 720)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 520, 1280, 640), fill=(180, 24, 36))
    s = 60
    while d.textlength(headline, font=font("x", s)) > 1200:
        s -= 1
    d.text((40, 582), headline, font=font("x", s), fill=(255, 255, 255), anchor="lm")
    d.rectangle((0, 640, 1280, 720), fill=(18, 26, 64))
    d.text((40, 680), ticker, font=font("b", 40), fill=(236, 240, 255), anchor="lm")
    d.rectangle((40, 36, 250, 96), fill=(180, 24, 36))
    d.text((145, 66), "NEWS 6", font=font("x", 42), fill=(255, 255, 255), anchor="mm")
    if tag:
        d.rectangle((960, 36, 1240, 96), fill=(255, 206, 90))
        d.text((1100, 66), tag, font=font("x", 38), fill=(30, 24, 40), anchor="mm")
    return im


def _ribbon(S):
    import sets
    for sx in (-1, 1):
        S.cyl(sets.METAL, (sx * 1.25, 0, .75), (sx * 1.25, 1.0, .75), .035, "#e0b860")
    S.tube(sets.FABRIC, (-1.25, .95, .75), (0, .74, .75), (1.25, .95, .75), .045, "#d02038")
    S.box(sets.WOOD, 0, 2.15, -2.6, 1.9, .32, .03, "#f0e8d8")
    S.quad(plate_text("VALE MARINA|GRAND OPENING", 84, "#1a3a7a", "#f6eedc", 900, 260), 0, 2.15, -2.56, 1.8, .30)


@cached
def snap(scene):
    ph = lambda im, w, h: im.resize((w, h), 3)
    if scene in ("ribbon", "banner"):
        im = still_image("pier", "", [("mark", "C", "grin", []), ("victor", "L", "neutral", []), ("nina", "R", "smile", [])], "wide", 1, 1200, 760, mod=_ribbon)
        if scene == "banner":
            im = im.crop((330, 40, 930, 420)).resize((1200, 760), 3)
            d = ImageDraw.Draw(im)
            d.rectangle((250, 470, 960, 610), fill=(240, 234, 220))
            text(d, (605, 542), "BELL AUDIT", font("x", 96), (30, 60, 120), track=8)
            d.ellipse((190, 430, 1020, 650), outline=(220, 40, 40), width=12)
    else:
        a = still_image("pier", "", [("mark", "C", "grin", [])], "est", 1, 640, 760, mod=_ribbon, cam="lighthouse")
        a = a.transpose(Image.FLIP_LEFT_RIGHT)
        b = still_image("pier", "", [], "est", 1, 640, 760, cam="lighthouse")
        im = Image.new("RGB", (1200, 760), (246, 240, 228))
        for x, q, t in ((0, a, "THE PHOTO"), (604, b, "THE REAL PIER")):
            im.paste(q.resize((596, 708), 3).crop((0, 0, 596, 640)), (x, 0))
            text(ImageDraw.Draw(im), (x + 298, 700), t, font("x", 54), (40, 40, 66))
    f = Image.new("RGB", (1280, 860), (250, 246, 236))
    f.paste(ph(im, 1200, 760), (40, 40))
    return f
