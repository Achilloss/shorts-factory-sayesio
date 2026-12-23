"""Title and end cards: the word UNPLUGGED glowing on a cable whose plug is pulled out."""
import math
import os
import subprocess

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1920, 1080, 24
BOLD = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
MED = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"


def _spaced(d, x, y, s, f, sp, fill):
    w = sum(d.textlength(c, font=f) for c in s) + sp * (len(s) - 1)
    x -= w / 2
    for c in s:
        d.text((x, y), c, font=f, fill=fill, anchor="lm")
        x += d.textlength(c, font=f) + sp
    return w


def ss(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def title(path, top, sub, dur=3.8, word="UNPLUGGED", pull=1.7):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "12", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    big, small, mid = ImageFont.truetype(BOLD, 190), ImageFont.truetype(MED, 40), ImageFont.truetype(MED, 58)
    for i in range(round(dur * FPS)):
        t = i / FPS
        on = ss(t / 0.5)
        off = ss((t - pull) / 0.16)
        flick = 1.0
        if pull < t < pull + 0.5:
            flick = 0.35 + 0.65 * (math.sin(t * 90) > 0)
        im = Image.new("RGB", (W, H), (9, 10, 16))
        d = ImageDraw.Draw(im)
        lit = (1 - off * 0.72 * 1.0) * on
        lit = lit if t < pull or t > pull + 0.5 else lit * flick + 0.2
        lit = max(0.0, min(1.0, lit))
        yel, wht = (255, 206, 92), (244, 244, 248)
        c = tuple(int(9 + (a - 9) * (0.12 + 0.88 * lit)) for a in yel)
        g = Image.new("RGB", (W // 4, H // 4), 0)
        gd = ImageDraw.Draw(g)
        gf = ImageFont.truetype(BOLD, 190 // 4)
        sp = 14 + t * 2.0
        _spaced(gd, W / 8, H * 0.47 / 4, word, gf, sp / 4, tuple(int(v * lit * 0.8) for v in yel))
        g = g.filter(ImageFilter.GaussianBlur(14)).resize((W, H), Image.BILINEAR)
        im = Image.fromarray(__import__("numpy").maximum(__import__("numpy").asarray(im), __import__("numpy").asarray(g)))
        d = ImageDraw.Draw(im)
        w = _spaced(d, W / 2, H * 0.47, word, big, sp, c)
        # the cable under the word, ending in a plug; it slides out of the socket when it is pulled
        x1, y = W / 2 + w / 2, int(H * 0.625)
        k = ss(t / 0.9)
        gap = 74 * ss((t - pull) / 0.22)
        col = (120, 124, 140)
        sx = W / 2 + 40
        x0 = W / 2 - w / 2
        d.line([x0, y, x0 + (sx - 60 - gap - x0) * k, y], fill=col, width=7)
        if k > 0.98:
            px = sx - 60 - gap
            d.rounded_rectangle([px, y - 21, px + 46, y + 21], 9, fill=wht)
            for s in (-1, 1):
                d.rectangle([px + 46, y + s * 10 - 3, px + 66, y + s * 10 + 3], fill=(206, 210, 222))
            d.rounded_rectangle([sx - 6, y - 27, sx + 48, y + 27], 10, fill=(74, 80, 100))
            d.line([sx + 48, y, x1, y], fill=col, width=7)
        a = ss((t - 0.4) / 0.6)
        _spaced(d, W / 2, H * 0.31, top, small, 13, tuple(int(9 + (v - 9) * a * 0.8) for v in wht))
        b = ss((t - pull - 0.15) / 0.5)
        if b > 0:
            _spaced(d, W / 2, H * 0.735, sub, mid, 2, tuple(int(9 + (v - 9) * b) for v in wht))
        f = 1 - ss((t - dur + 0.45) / 0.4)
        if f < 1:
            im = im.point(lambda v: int(v * f))
        p.stdin.write(im.tobytes())
    p.stdin.close()
    p.wait()


if __name__ == "__main__":
    title("/tmp/claude-0/s/657292243670/scratchpad/title.mp4", "THE HUMAN EXPERIMENT", "Episode 1  ·  The Perfect World")
