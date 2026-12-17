"""Format sample: the story told as a phone text conversation."""
import math
from common import S, W, H, run, ease

BLUE = (0.04, 0.48, 1.0)
GREY = (0.91, 0.91, 0.93)
# (side, text, appear_time); typing dots shown for 0.7 s before each message after t=0
MSGS = [("l", "you okay? you've been quiet all day", -9),
        ("r", "remember the old man who came in every day at 3:10?", -9),
        ("r", "he always ordered two coffees", 0.55),
        ("r", "he drank one.", 2.2),
        ("r", "the other just sat there until it went cold", 3.75),
        ("l", "wait... why two?", 5.0)]


def wrap(c, s, size, maxw):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if S.text_width(c, t, size, bold=False) > maxw and cur:
            lines.append(cur); cur = w
        else:
            cur = t
    lines.append(cur)
    return lines


def rr(c, x, y, w, h, r):
    c.new_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()


def bubble_h(c, m):
    return len(wrap(c, m[1], 58, 720)) * 72 + 48


def draw(c, t, f):
    c.set_source_rgb(1, 1, 1); c.paint()
    size = 58
    # messages laid out bottom-up above the input bar
    shown = [m for m in MSGS if t >= m[2]]
    typing = next((m for m in MSGS if 0 <= m[2] - t < 0.75), None)
    y = H - 230
    blocks = []
    if typing:
        y -= 110
        blocks.append(("typing", typing[0], y))
    for m in reversed(shown):
        h = bubble_h(c, m)
        y -= h + 26
        blocks.append((m, None, y))
    for b in blocks:
        if b[0] == "typing":
            side, yy = b[1], b[2]
            x = 50 if side == "l" else W - 50 - 170
            c.set_source_rgb(*(GREY if side == "l" else (0.85, 0.9, 1.0))); rr(c, x, yy, 170, 90, 45); c.fill()
            for i in range(3):
                a = 0.35 + 0.65 * max(0, math.sin(t * 9 - i * 0.9))
                c.set_source_rgba(0.45, 0.45, 0.5, a); c.arc(x + 50 + i * 35, yy + 45, 11, 0, 2 * math.pi); c.fill()
            continue
        m, _, yy = b
        lines = wrap(c, m[1], size, 720)
        bw = max(S.text_width(c, l, size, bold=False) for l in lines) + 76
        bh = len(lines) * 72 + 48
        p = ease((t - m[2]) / 0.22) if m[2] >= 0 else 1
        x = 50 if m[0] == "l" else W - 50 - bw
        c.save()
        ox = x if m[0] == "l" else x + bw
        c.translate(ox, yy + bh); c.scale(0.6 + 0.4 * p, 0.6 + 0.4 * p); c.translate(-ox, -(yy + bh))
        c.set_source_rgba(*(GREY if m[0] == "l" else BLUE), p); rr(c, x, yy, bw, bh, 40); c.fill()
        for i, l in enumerate(lines):
            S.text(c, l, x + 38, yy + 82 + i * 72, size, bold=False, col=(0.1, 0.1, 0.1) if m[0] == "l" else (1, 1, 1),
                   align="left", alpha=p)
        c.restore()
        if m[0] == "r" and m is shown[-1] and t - m[2] > 0.6:
            S.text(c, "Read 3:12 PM", W - 60, yy + bh + 34, 30, bold=False, col=(0.55, 0.55, 0.6), align="right")
    # header
    c.set_source_rgb(0.97, 0.97, 0.98); c.rectangle(0, 0, W, 300); c.fill()
    c.set_source_rgb(0.85, 0.85, 0.87); c.rectangle(0, 300, W, 2); c.fill()
    S.text(c, "3:12", 90, 70, 36, col=(0, 0, 0), align="left")
    S.text(c, "< ", 50, 200, 56, bold=False, col=BLUE, align="left")
    c.set_source_rgb(0.75, 0.6, 0.85); c.arc(W / 2, 150, 58, 0, 2 * math.pi); c.fill()
    S.text(c, "M", W / 2, 172, 60, col=(1, 1, 1))
    S.text(c, "Mia", W / 2, 260, 38, bold=False, col=(0.1, 0.1, 0.1))
    # input bar
    c.set_source_rgb(0.97, 0.97, 0.98); c.rectangle(0, H - 190, W, 190); c.fill()
    c.set_source_rgb(0.85, 0.85, 0.87); rr(c, 140, H - 160, 820, 90, 45); c.set_line_width(3); c.stroke()
    S.text(c, "iMessage", 180, H - 100, 38, bold=False, col=(0.7, 0.7, 0.72), align="left")
    c.set_source_rgb(*BLUE); c.arc(80, H - 115, 36, 0, 2 * math.pi); c.fill()
    S.text(c, "+", 80, H - 100, 52, col=(1, 1, 1))


run("2_mesajlasma", draw)
