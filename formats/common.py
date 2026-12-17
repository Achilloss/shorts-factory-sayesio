"""Shared bits for the 5-second format samples: the clip's timing, audio and an ffmpeg writer."""
import json, os, subprocess, sys
import cairo

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from engine import stick as S  # noqa: E402

W, H, FPS = 1080, 1920, 30
ROOT = os.path.join(os.path.dirname(__file__), "..", "out", "formats")
CLIP = json.load(open(os.path.join(ROOT, "clip.json")))
WORDS = CLIP["words"]
DUR = CLIP["dur"]
CAPS = [("He always ordered two coffees.", 0.1, 2.0), ("He drank one.", 2.13, 3.25),
        ("The other just sat there until it went cold.", 3.32, DUR)]


def writer(name):
    out = os.path.join(ROOT, name + ".mp4")
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", os.path.join(ROOT, "clip.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
           "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
           "-movflags", "+faststart", "-shortest", out]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE), out


def run(name, draw, caption=None):
    """draw(c, t, frame) paints one 1080x1920 frame; caption(c, t) optional."""
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)
    proc, out = writer(name)
    n = int(DUR * FPS)
    for f in range(n):
        t = f / FPS
        S.set_boil(f)
        c.save(); draw(c, t, f); c.restore()
        if caption:
            c.save(); caption(c, t); c.restore()
        if f < 4:
            c.set_source_rgba(0, 0, 0, 1 - f / 4); c.paint()
        surf.flush()
        proc.stdin.write(bytes(surf.get_data()))
    proc.stdin.close(); proc.wait()
    print("wrote", out)
    return out


def current_caption(t):
    for s, a, b in CAPS:
        if a - 0.05 <= t < b:
            return s, t - a
    return None, 0


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


import math  # noqa: E402


def rgb(c, col, a=1.0):
    c.set_source_rgba(*col, a)


def rrect(c, x, y, w, h, r, col, a=1.0):
    c.new_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path(); rgb(c, col, a); c.fill()



def pill_caption(c, t):
    s, age = current_caption(t)
    if not s:
        return
    a = ease(age / 0.15)
    size = 60
    words, lines, cur = s.split(), [], ""
    for w in words:
        nt = (cur + " " + w).strip()
        if S.text_width(c, nt, size) > 880 and cur:
            lines.append(cur); cur = w
        else:
            cur = nt
    lines.append(cur)
    bw = max(S.text_width(c, l, size) for l in lines) + 80
    bh = len(lines) * 76 + 50
    rrect(c, W / 2 - bw / 2, 1560, bw, bh, 40, (0.1, 0.08, 0.12), 0.6 * a)
    for i, l in enumerate(lines):
        S.text(c, l, W / 2, 1560 + 82 + i * 76, size, col=(1, 1, 1), alpha=a)


