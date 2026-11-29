"""Cover images (thumbnails) built from the topic and its photos.

cover.jpg       1080x1920  Reels / TikTok / Shorts cover
cover_16x9.jpg  1280x720   YouTube custom thumbnail
Design ("mystery"): a famous player from the list (never revealing the ranking), half the
image blacked out with a giant "?", "CAN YOU GUESS THE #1?" and the topic in a red pill.
"""
import os
from PIL import Image, ImageDraw, ImageFilter
from engine.render import font, YEL, WHITE

RED = (230, 30, 40)


def _fill(im, w, h, focus_y=0.35):
    s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x = (im.width - w) // 2
    y = int((im.height - h) * focus_y)
    return im.crop((x, y, x + w, y + h))


def _stroke_text(d, xy, text, f, fill, anchor="mm", stroke=10):
    d.text(xy, text, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))


def _fit(text, size, maxw, kind="a"):
    d = ImageDraw.Draw(Image.new("RGB", (4, 4)))
    while size > 20 and d.textlength(text, font=font(kind, size)) > maxw:
        size -= 4
    return font(kind, size)


def _grad(w, h, top, bottom, strength=235):
    g = Image.new("L", (1, h))
    for y in range(h):
        t = y / (h - 1)
        a = 0
        if t < top:
            a = int(strength * 0.55 * (1 - t / top))
        if t > bottom:
            a = max(a, int(strength * (t - bottom) / (1 - bottom)))
        g.putpixel((0, y), a)
    black = Image.new("RGB", (w, h), (0, 0, 0))
    return black, g.resize((w, h))


def _pill(d, cx, cy, text, f):
    tw = d.textlength(text, font=f)
    pad_x, pad_y = 46, 22
    box = (cx - tw / 2 - pad_x, cy - f.size / 2 - pad_y, cx + tw / 2 + pad_x, cy + f.size / 2 + pad_y)
    d.rounded_rectangle(box, radius=40, fill=RED, outline=WHITE, width=8)
    d.text((cx, cy), text, font=f, fill=WHITE, anchor="mm")


def _words(topic):
    t = topic.get("hook_title") or topic["short_title"].replace("TOP 10", "").strip()
    return t.upper()


def make(photo, topic, out_dir):
    """"Mystery" cover: the photo on the left, the right half blurred to black with a giant
    yellow question mark, "CAN YOU GUESS THE #1?" on top, the topic in a red pill below.
    Never shows a ranking."""
    from PIL import ImageEnhance
    label = (topic.get("cover_label") or _words(topic)).upper()
    for name, (w, h) in (("cover.jpg", (1080, 1920)), ("cover_16x9.jpg", (1280, 720))):
        vertical = h > w
        half = w // 2
        pic = ImageEnhance.Color(ImageEnhance.Contrast(photo).enhance(1.18)).enhance(1.25)
        im = _fill(pic, w, h, 0.2).filter(ImageFilter.GaussianBlur(30))      # backdrop
        im = ImageEnhance.Brightness(im).enhance(0.18)
        im.paste(_fill(pic, half, h, 0.15 if vertical else 0.2), (0, 0))   # subject centred in the left half
        black, mask = _grad(w, h, 0.22 if vertical else 0.30, 0.74 if vertical else 0.70, 230)
        im.paste(black, mask=mask)
        d = ImageDraw.Draw(im)
        if vertical:
            _stroke_text(d, (w * 3 / 4, h / 2 - 40), "?", font("a", 700), YEL, stroke=16)
            _stroke_text(d, (w / 2, 150), "CAN YOU GUESS", _fit("CAN YOU GUESS", 140, w - 80), WHITE, stroke=12)
            _stroke_text(d, (w / 2, 300), "THE #1?", font("a", 170), YEL, stroke=12)
            _pill(d, w / 2, 1690, label, _fit(label, 96, w - 260))
        else:
            _stroke_text(d, (w * 3 / 4, h / 2 + 10), "?", font("a", 420), YEL, stroke=12)
            _stroke_text(d, (w / 2, 80), "CAN YOU GUESS THE #1?", _fit("CAN YOU GUESS THE #1?", 104, w - 80), WHITE, stroke=9)
            _pill(d, w / 2, 630, label, _fit(label, 70, w - 260))
        im.convert("RGB").save(os.path.join(out_dir, name), quality=92)
