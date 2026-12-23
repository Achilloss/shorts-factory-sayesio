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
    d.rounded_rectangle((x, y, x + 190, y + 66), 14, fill=Y)
    d.text((x + 95, y + 33), f"PART {n}", font=ImageFont.truetype("/root/.fonts/Anton-Regular.ttf", 46), fill=(14, 10, 30), anchor="mm")
    return im


def c1():
    im = scene("bridal", "", [("jason", "shock", (), -.44, 1.0, .22, .10, (.3, 1.6, 5), .42), ("mark", "smirk", (), .30, -.10, .10, -.14, (-.7, 1.6, 4)), ("elena", "fear", (), .72, -.30, -.25, -.30, (-.6, 1.5, 4))], 1, (.06, 1.43, 1.80, .0))
    im = letters(im, [(38, 540, "HE'S WEARING", 106, WH, "lm"), (38, 652, "MY TIE", 106, Y, "lm")])
    return badge(arrow(im, ((345, 652), (640, 690)), (800, 505)), 1, 1064, 26)


def c2():
    im = scene("laundry", "", [("jason", "smirk", ("phone",), .40, .5, -.22, -.12, (-.2, 1.62, 5))], 11, (0, 1.40, 1.62, .0), sat=1.35)
    im = shade(im, 260, 800, .80)
    im = letters(im, [(48, 208, "HIS FIRST", 172, WH, "lm"), (48, 440, "LIE", 290, RD, "lm")])
    return badge(im, 2, 52, 612)


def c3():
    im = scene("pier", "demolition", [("jason", "smirk", (), .42, .5, -.24, -.10, (0, 1.62, 5))], 24, (0, 1.40, 1.66, .0), sat=1.25)
    im = shade(im, 200, 800, .55)
    im = letters(im, [(52, 130, "I PAID", 170, WH, "lm"), (40, 415, "\u00a31", 400, Y, "lm")])
    return badge(im, 3, 52, 636)


def c4():
    def stone(S):
        S.rbox(sets.STONE, .52, .86, .1, .44, .60, .10, "#b0b4cc", -.16)
        S.quad(tex.headstone(), .536, 1.02, .206, .36, .43, -.16)
    im = scene("cemetery", "", [("jason", "sad", (), -.45, .45, .36, .34, (.9, 1.3, 1.6))], 31, (.06, 1.36, 1.85, .0), mod=stone, sat=1.2)
    im = letters(im, [(860, 92, "20 YEARS", 160, Y, "mm"), (860, 238, "LATER", 124, WH, "mm")])
    return badge(im, 4, 30, 630)


if __name__ == "__main__":
    out = sys.argv[1]
    for i in map(int, sys.argv[2:] or "1234"):
        globals()[f"c{i}"]().save(f"{out}/JASON_Part_{i}_cover.jpg", quality=94, subsampling=0)
