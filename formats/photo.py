"""Format sample: photo documentary (free Wikimedia Commons photos, Ken Burns moves, film grade).
The photos are illustrative stock shots, not the people in the story."""
import json, math, os
import numpy as np
from PIL import Image
import cairo
from common import S, W, H, run, ease, current_caption, ROOT

PH = os.path.join(ROOT, "photos")
# (file, start, end, zoom from→to, pan (dx, dy) in px, colour: 0 warm .. 1 cold)
SHOTS = [("img1.jpg", 0.0, 2.25, (1.05, 1.18), (0, -60), 0.0),
         ("img2.jpg", 2.0, 3.45, (1.0, 1.1), (-140, 0), 0.0),
         ("img5.jpg", 3.2, 5.5, (1.12, 1.0), (0, 40), 1.0)]
_keep = []


def load(fn, cold):
    im = Image.open(os.path.join(PH, fn)).convert("RGB")
    s = max(W * 1.25 / im.width, H * 1.25 / im.height)          # cover with room to move
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255
    lum = a.mean(axis=2, keepdims=True)
    warm = np.clip((a - 0.5) * 1.08 + 0.5, 0, 1) * np.array((1.06, 1.0, 0.9))
    coldv = (lum * 0.55 + a * 0.45) * np.array((0.9, 0.97, 1.1))
    out = []
    for k in (0.0, 1.0) if cold else (0.0,):
        g = np.clip(warm * (1 - k) + coldv * k, 0, 1)
        out.append(S.np_to_surface(g))
    return out, im.width, im.height


IMGS = {s[0]: load(s[0], s[5] > 0) for s in SHOTS}
rng = np.random.default_rng(1)
GRAIN = []
for i in range(4):
    n = (rng.standard_normal((H // 2, W // 2)) * 0.5 + 0.5)
    n = np.kron(np.clip(n, 0, 1), np.ones((2, 2)))
    GRAIN.append(S.np_to_surface(np.repeat(n[..., None], 3, 2)))


def paint_shot(c, shot, t, alpha):
    fn, a, b, (z0, z1), (dx, dy), cold = shot
    p = ease((t - a) / (b - a))
    surfs, iw, ih = IMGS[fn]
    z = z0 + (z1 - z0) * p
    base = max(W / iw, H / ih)
    for i, surf in enumerate(surfs):
        k = 1.0 if i == 0 else ease((t - 4.4) / 1.0)
        if k <= 0:
            continue
        c.save()
        c.translate(W / 2 + dx * p, H / 2 + dy * p); c.scale(base * z, base * z); c.translate(-iw / 2, -ih / 2)
        c.set_source_surface(surf, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD)
        c.paint_with_alpha(alpha * k)
        c.restore()


def draw(c, t, f):
    c.set_source_rgb(0, 0, 0); c.paint()
    for sh in SHOTS:
        fn, a, b = sh[:3]
        if a <= t < b + 0.01:
            fade_in = ease((t - a) / 0.35) if a > 0 else 1
            paint_shot(c, sh, t, fade_in)
    # vignette + grain + letterbox
    v = cairo.RadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, H * 0.75)
    v.add_color_stop_rgba(0, 0, 0, 0, 0); v.add_color_stop_rgba(1, 0, 0, 0, 0.55)
    c.set_source(v); c.paint()
    c.save(); c.set_operator(cairo.OPERATOR_OVERLAY)
    c.set_source_surface(GRAIN[f % 4], 0, 0); c.paint_with_alpha(0.18); c.restore()
    c.set_source_rgb(0, 0, 0); c.rectangle(0, 0, W, 110); c.rectangle(0, H - 110, W, 110); c.fill()


def caption(c, t):
    s, age = current_caption(t)
    if not s:
        return
    a = ease(age / 0.25)
    size = 58
    words, lines, cur = s.split(), [], ""
    for w in words:
        nt = (cur + " " + w).strip()
        if S.text_width(c, nt, size, font="Inter", bold=False) > 900 and cur:
            lines.append(cur); cur = w
        else:
            cur = nt
    lines.append(cur)
    for i, l in enumerate(lines):
        y = 1560 + i * 74
        S.text(c, l, W / 2 + 3, y + 3, size, bold=False, col=(0, 0, 0), alpha=0.6 * a)
        S.text(c, l, W / 2, y, size, bold=False, col=(1, 0.97, 0.92), alpha=a)


run("6_fotografli_belgesel", draw, caption)
pick = json.load(open(os.path.join(PH, "pick.json")))
with open(os.path.join(ROOT, "6_fotografli_belgesel_kredi.txt"), "w") as fh:
    for p in pick:
        if p["file"] in [s[0] for s in SHOTS]:
            fh.write(f"{p['title']} — {p['artist']} — {p['lic']} — {p['page']}\n")
