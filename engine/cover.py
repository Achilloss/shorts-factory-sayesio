"""Cover images (thumbnails) built from the topic and its photos.

cover.jpg       1080x1920  Reels / TikTok / Shorts cover
cover_16x9.jpg  1280x720   YouTube custom thumbnail
Design: sharp #1 photo, dark gradient, giant yellow "TOP 10", the topic in white, red
"WAIT FOR #1" pill (curiosity gap). Text stays inside the safe area of each platform.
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
    """Blurred full-bleed backdrop + sharp framed photo (faces never sit under text)."""
    title = _words(topic)
    for name, (w, h) in (("cover.jpg", (1080, 1920)), ("cover_16x9.jpg", (1280, 720))):
        vertical = h > w
        bg = _fill(photo, w, h, 0.3).filter(ImageFilter.GaussianBlur(28))
        bg = Image.blend(bg, Image.new("RGB", (w, h), (10, 14, 30)), 0.55)
        if vertical:
            box = (40, 520, w - 40, 1340)                     # photo frame
        else:
            box = (640, 0, w, h)
        fw, fh = box[2] - box[0], box[3] - box[1]
        fg = _fill(photo, fw, fh, 0.12)                       # faces are usually in the upper part
        d = ImageDraw.Draw(bg)
        bg.paste(fg, box[:2])
        d.rectangle(box, outline=YEL, width=10)
        if vertical:
            _stroke_text(d, (w / 2, 300), "TOP 10", font("a", 330), YEL, stroke=14)
            words = title.split(" ")
            half = (len(words) + 1) // 2
            for i, line in enumerate((" ".join(words[:half]), " ".join(words[half:]))):
                if line:
                    _stroke_text(d, (w / 2, 1425 + i * 135), line, _fit(line, 140, w - 120), WHITE, stroke=8)
            _pill(d, w / 2, 1745, "WAIT FOR #1", font("a", 110))
        else:
            cx = 320
            _stroke_text(d, (cx, 150), "TOP 10", font("a", 230), YEL, stroke=12)
            words = title.split(" ")
            half = (len(words) + 1) // 2
            for i, line in enumerate((" ".join(words[:half]), " ".join(words[half:]))):
                if line:
                    _stroke_text(d, (cx, 330 + i * 100), line, _fit(line, 100, 580), WHITE, stroke=7)
            _pill(d, cx, 580, "WAIT FOR #1", font("a", 90))
        bg.convert("RGB").save(os.path.join(out_dir, name), quality=92)
