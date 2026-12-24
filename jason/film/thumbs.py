"""YouTube covers for the four films: staged in the film's own world, then lettered."""
import math, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sets, stage, tex
BIN = os.path.join(HERE, "..", "..", "cache", "film", "bin", "film")
W, H = 1280, 720


def scene(loc, var, people, ep, cam, mod=None, bright=1.12, sat=1.14):
    """people: (id, expression, flags, x, z, yaw, headyaw, gaze point). cam: (x, height, width of view, swing)"""
    with tempfile.TemporaryDirectory() as td:
        o = stage.Out(td)
        real = o.shot

        def shot(S, c, cast, n, head, curves):
            for A, p in zip(curves, people):
                A[:, 0], A[:, 2], A[:, 3], A[:, 7] = p[3], p[4], p[5], p[6]
                A[:, 10:13] = p[7]
                A[:, 20] = 0                                     # nobody blinks on a cover
                A[:, 17] *= 1.15
                if len(p) > 8:
                    A[:, 13] = p[8]                              # an open mouth
            ax, ay, w, ang = cam
            d = 4.6
            c.update(aim=(ax, ay, 0), eye=(ax + d * math.sin(ang), ay + .06, d * math.cos(ang)), w=w, focus=d - people[0][4], ap=6, at=(ax, 1, .3), span=4.)
            head[:] = head[:1]
            S.grade[4] *= sat
            return real(S, c, cast, n, head, curves)
        o.shot = shot
        sh = dict(k="shot", ep=ep, loc=loc, var=var, start=0., end=2., size="two" if len(people) > 1 else "ms", move="hold",
                  people=[dict(id=p[0], pos="LRC"[i], expr=p[1], flags=list(p[2])) for i, p in enumerate(people)])
        stage.shot(o, dict(part=0, says=[], shots=[]), 1, sh, mod=mod)
        o.write()
        r = subprocess.run([BIN, td + "/scene.txt", str(W * 2), str(H * 2), "@24"], capture_output=True)
        assert len(r.stdout) == W * H * 12, r.stderr[-300:]
        im = Image.frombytes("RGB", (W * 2, H * 2), r.stdout).resize((W, H), Image.LANCZOS)
    a = np.asarray(im, float) / 255
    return Image.fromarray((np.clip(a ** (1 / bright), 0, 1) * 255).astype("uint8"))


def shade(im, x0, x1, k=.62, col=(8, 6, 26)):
    """a soft dark side for the letters: full at x0, gone at x1"""
    x = np.clip((np.arange(W) - x1) / (x0 - x1), 0, 1) ** 1.2 * k
    a = np.asarray(im, float)
    return Image.fromarray((a * (1 - x[None, :, None]) + np.array(col) * x[None, :, None]).astype("uint8"))


def letters(im, rows, tilt=0):
    """rows: (x, y, text, size, fill, anchor)"""
    L = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(L)
    for x, y, t, s, c, a in rows:
        d.text((x, y), t, font=ImageFont.truetype("/root/.fonts/Anton-Regular.ttf", s), fill=c, anchor=a, stroke_width=max(6, s // 16), stroke_fill=(10, 8, 24))
    if tilt:
        L = L.rotate(tilt, Image.BICUBIC, center=(rows[0][0], rows[0][1]))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh.putalpha(L.split()[3].filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * .75)))
    im = im.convert("RGBA")
    im.alpha_composite(sh, (0, 6)) if False else im.alpha_composite(sh)
    im.alpha_composite(L)
    return im.convert("RGB")


def arrow(im, pts, tip, c=(255, 214, 40)):
    """a curved arrow through three points, ending at tip"""
    A = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(A)
    P = [tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * e for a, b, e in zip(*pts, tip)) for t in np.linspace(0, 1, 200)]
    v = np.array(P[-1]) - P[-8]
    v /= np.hypot(*v)
    q = np.array((-v[1], v[0]))
    e = np.array(tip, float)
    head = [tuple(e), tuple(e - v * 62 + q * 34), tuple(e - v * 62 - q * 34)]
    for col, g in (((10, 8, 24), 8), (c, 0)):
        for p in [k for k in P if np.hypot(k[0] - e[0], k[1] - e[1]) > 56]:
            d.ellipse((p[0] - 9 - g, p[1] - 9 - g, p[0] + 9 + g, p[1] + 9 + g), fill=col)
        d.polygon(head, fill=col, outline=col, width=1)
        if g:
            d.line(head + head[:2], fill=col, width=2 * g, joint="curve")
    im = im.convert("RGBA")
    im.alpha_composite(A)
    return im.convert("RGB")


Y, WH, RD = (255, 214, 40), (255, 255, 255), (255, 70, 60)


def badge(im, n, x, y):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x, y, x + 132, y + 48), 10, fill=Y)
    d.text((x + 66, y + 24), f"PART {n}", font=ImageFont.truetype("/root/.fonts/Anton-Regular.ttf", 33), fill=(14, 10, 30), anchor="mm")
    return im


def mood(rim, key=1.12, fill=.80):
    """portrait light: a darker room, a coloured edge on the faces"""
    def f(S):
        S.key = (S.key[0], tuple(v * key for v in S.key[1]), tuple(v * fill for v in S.key[2]))
        S.rim = ((-.7, .35, -.7), rim, 2.6)
    return f


def foot(im, k=.80):
    """darker towards the bottom edge, where the words are"""
    y = np.clip((np.arange(H) - 470) / 230, 0, 1) ** 1.1 * k
    a = np.asarray(im, float)
    return Image.fromarray((a * (1 - y[:, None, None]) + np.array((8, 6, 20)) * y[:, None, None]).astype("uint8"))


def cover(n, im, text, word):
    """one short line, the last words in yellow"""
    im = foot(im)
    f = ImageFont.truetype("/root/.fonts/Anton-Regular.ttf", 92)
    x = 640 - (f.getlength(text + " ") + f.getlength(word)) / 2
    im = letters(im, [(x, 640, text, 92, WH, "lm"), (x + f.getlength(text + " "), 640, word, 92, Y, "lm")])
    return badge(im, n, 28, 26)


def c1():
    return cover(1, scene("bridal", "", [("jason", "shock", (), -.18, .30, .30, .16, (.12, 1.62, 5), .34), ("mark", "smirk", (), .215, -.12, -.22, -.20, (-.5, 1.62, 2.5))], 1, (0, 1.615, .82, 0), mood((1., .62, .40))), "HE TRUSTED", "HIM")


def c2():
    return cover(2, scene("laundry", "", [("jason", "smirk", (), .0, .30, -.24, -.12, (0, 1.62, 5))], 11, (0, 1.625, .72, 0), mood((.35, .75, 1.)), sat=1.3), "I KNOW", "EVERYTHING")


def c3():
    return cover(3, scene("boardroom", "", [("jason", "cold", (), -.18, .30, .28, .16, (.05, 1.62, 5)), ("victor", "smirk", (), .215, -.12, -.24, -.20, (-.5, 1.62, 2.5))], 21, (0, 1.632, .83, 0), mood((.45, .60, 1.)), sat=1.25), "JUST SIGN", "IT")


def c4():
    return cover(4, scene("banquet", "", [("jason", "cold", (), .17, .30, -.28, -.16, (0, 1.25, 5)), ("elena", "smirk", (), -.20, -.12, .25, .22, (.4, 1.24, 2.5))], 29, (0, 1.23, .82, 0), mood((1., .45, .35)), sat=1.2), "ONE LAST", "SECRET")


def poster():
    """the picture of the posting page: 1200x630, the title large enough to read on a small card"""
    im = scene("boardroom", "", [("mark", "smirk", (), -.40, -.35, .26, .22, (.3, 1.62, 2.5)), ("elena", "worry", (), .40, -.35, -.26, -.22, (-.3, 1.6, 2.5)), ("jason", "cold", (), .0, .45, .0, .0, (0, 1.64, 5))],
               21, (0, 1.545, 1.12, 0), mood((.45, .60, 1.)), sat=1.25)
    y = np.clip((np.arange(H) - 380) / 300, 0, 1) ** 1.0 * .86
    a = np.asarray(im, float)
    im = Image.fromarray((a * (1 - y[:, None, None]) + np.array((8, 14, 50)) * y[:, None, None]).astype("uint8"))
    im = letters(im, [(640, 566, "JASON", 250, Y, "mm")])
    return im.crop((0, 24, 1280, 696)).resize((1200, 630), Image.LANCZOS)


if __name__ == "__main__":
    out = sys.argv[1]
    if sys.argv[2:] == ["poster"]:
        poster().save(f"{out}/thumb.jpg", quality=90)
        sys.exit()
    for i in map(int, sys.argv[2:] or "1234"):
        globals()[f"c{i}"]().save(f"{out}/JASON_Part_{i}_cover.jpg", quality=94, subsampling=0)
