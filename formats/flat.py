"""Format sample: flat vector explainer illustration (proportioned characters, soft light)."""
import math
import cairo
from common import S, W, H, run, ease, current_caption

SKIN = (0.96, 0.78, 0.64)
HAIR = (0.95, 0.95, 0.93)
COAT = (0.2, 0.3, 0.5)
COAT_D = (0.15, 0.23, 0.4)
PANTS = (0.28, 0.27, 0.33)
CHAIR = (0.78, 0.45, 0.3)
CHAIR_D = (0.62, 0.34, 0.22)
TABLE = (0.38, 0.24, 0.17)


def rgb(c, col, a=1.0):
    c.set_source_rgba(*col, a)


def rrect(c, x, y, w, h, r, col, a=1.0):
    c.new_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path(); rgb(c, col, a); c.fill()


def limb(c, pts, w, col):
    c.new_path(); c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    rgb(c, col); c.stroke()


def ellipse(c, x, y, rx, ry, col, a=1.0):
    c.save(); c.translate(x, y); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    rgb(c, col, a); c.fill()


def cup(c, x, y, steam, t, seed=0):
    ellipse(c, x, y + 6, 70, 14, (0.85, 0.83, 0.8))
    c.new_path(); c.move_to(x - 46, y - 70); c.line_to(x + 46, y - 70); c.line_to(x + 36, y); c.line_to(x - 36, y)
    c.close_path(); rgb(c, (0.99, 0.98, 0.96)); c.fill()
    ellipse(c, x, y - 70, 46, 10, (0.45, 0.28, 0.18))
    c.new_path(); c.arc(x + 48, y - 40, 18, -math.pi / 2, math.pi / 2); c.set_line_width(9); rgb(c, (0.99, 0.98, 0.96)); c.stroke()
    if steam > 0.02:
        for i in (-1, 1):
            c.new_path()
            for k in range(20):
                f = k / 19
                px = x + i * 16 + 14 * math.sin(f * 5 + t * 2.5 + i + seed)
                py = y - 90 - f * 170
                c.line_to(px, py)
            c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
            rgb(c, (1, 1, 1), 0.45 * steam); c.stroke()


def chair(c, x, facing):
    bx = x - facing * 75
    rrect(c, bx - 18, 880, 36, 420, 16, CHAIR_D)
    rrect(c, bx - 30, 860, 60, 260, 26, CHAIR)
    rrect(c, x - 95, 1150, 190, 34, 16, CHAIR)
    for s in (-1, 1):
        rrect(c, x + s * 70 - 9, 1180, 18, 115, 8, CHAIR_D)


def draw(c, t, f):
    z = 1.0 + 0.07 * ease(t / 5.5)
    c.translate(600, 1050); c.scale(z, z); c.translate(-600, -1050)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.99, 0.88, 0.75); g.add_color_stop_rgb(1, 0.95, 0.74, 0.58)
    c.set_source(g); c.paint()
    # window with a city outside
    wx, wy, ww, wh = 130, 230, 820, 720
    rrect(c, wx - 22, wy - 22, ww + 44, wh + 44, 30, (1, 0.96, 0.9))
    c.save(); c.rectangle(wx, wy, ww, wh); c.clip()
    sky = cairo.LinearGradient(0, wy, 0, wy + wh)
    sky.add_color_stop_rgb(0, 0.62, 0.8, 0.95); sky.add_color_stop_rgb(1, 1, 0.84, 0.7)
    c.set_source(sky); c.paint()
    ellipse(c, wx + ww * 0.72, wy + wh * 0.52, 80, 80, (1, 0.93, 0.7))
    for i, (bx, bh) in enumerate(((0, 300), (120, 420), (230, 260), (360, 380), (480, 220), (600, 340), (720, 280))):
        rrect(c, wx + bx, wy + wh - bh, 110, bh + 20, 10, (0.72, 0.68, 0.78) if i % 2 else (0.66, 0.62, 0.74))
        for wy2 in range(int(wy + wh - bh + 30), int(wy + wh), 55):
            for wx2 in (25, 65):
                rrect(c, wx + bx + wx2, wy2, 20, 26, 4, (1, 0.95, 0.75), 0.7)
    c.restore()
    rrect(c, wx + ww / 2 - 10, wy, 20, wh, 6, (1, 0.96, 0.9))
    rrect(c, wx, wy + wh / 2 - 10, ww, 20, 6, (1, 0.96, 0.9))
    rrect(c, wx - 40, wy + wh + 10, ww + 80, 30, 12, (0.9, 0.82, 0.72))
    # light beams
    for i, (a, b) in enumerate(((300, 560), (640, 860))):
        c.new_path(); c.move_to(a, wy + wh); c.line_to(b, wy + wh); c.line_to(b + 220, H); c.line_to(a + 120, H); c.close_path()
        rgb(c, (1, 1, 0.95), 0.08); c.fill()
    # floor
    rgb(c, (0.62, 0.42, 0.32)); c.rectangle(-200, 1290, W + 400, H); c.fill()
    for i in range(8):
        rgb(c, (0.68, 0.47, 0.36)); c.rectangle(-200, 1310 + i * 80, W + 400, 6); c.fill()
    # plant
    rrect(c, 20, 1150, 130, 150, 20, (0.85, 0.5, 0.35))
    for i, (dx, dy, r) in enumerate(((-10, -60, 70), (60, -110, 80), (120, -50, 60), (40, -20, 60))):
        ellipse(c, 85 + dx - 40, 1150 + dy, r * 0.55, r, (0.3, 0.6, 0.42) if i % 2 else (0.36, 0.68, 0.48))
    # lamp
    rgb(c, (0.25, 0.2, 0.2)); c.rectangle(598, 0, 4, 640); c.fill()
    c.new_path(); c.move_to(520, 720); c.line_to(680, 720); c.line_to(640, 640); c.line_to(560, 640); c.close_path()
    rgb(c, (0.95, 0.55, 0.3)); c.fill()
    glow = cairo.RadialGradient(600, 760, 10, 600, 760, 420)
    glow.add_color_stop_rgba(0, 1, 0.9, 0.6, 0.35); glow.add_color_stop_rgba(1, 1, 0.9, 0.6, 0)
    c.set_source(glow); c.paint()

    chair(c, 860, -1)
    chair(c, 330, 1)
    ellipse(c, 600, 1300, 230, 22, (0, 0, 0), 0.12)
    # ---- old man (seated, facing right)
    breath = 3 * math.sin(t * 2.2)
    limb(c, [(330, 1150), (480, 1160), (490, 1285)], 66, PANTS)
    rrect(c, 470, 1272, 80, 34, 16, (0.15, 0.12, 0.12))
    c.new_path()
    c.move_to(250, 1170); c.curve_to(240, 1000, 270, 900 + breath, 340, 880 + breath)
    c.curve_to(400, 875 + breath, 420, 940, 415, 1170); c.close_path(); rgb(c, COAT); c.fill()
    # head
    hx, hy = 365, 790 + breath
    ellipse(c, hx, hy, 82, 88, SKIN)
    ellipse(c, hx - 55, hy + 8, 14, 20, (0.93, 0.72, 0.58))
    c.new_path(); c.arc(hx - 10, hy + 10, 86, math.pi * 0.75, math.pi * 1.25); c.set_line_width(30); rgb(c, HAIR); c.stroke()
    ellipse(c, hx + 80, hy + 18, 16, 14, (0.94, 0.72, 0.58))
    # cap
    c.new_path(); c.move_to(hx - 92, hy - 22); c.curve_to(hx - 85, hy - 110, hx + 60, hy - 120, hx + 86, hy - 40)
    c.line_to(hx + 130, hy - 30); c.curve_to(hx + 120, hy - 12, hx + 20, hy - 18, hx - 92, hy - 22); c.close_path()
    rgb(c, (0.42, 0.32, 0.27)); c.fill()
    # face
    blink = (t % 3.3) < 0.12
    ex, ey = hx + 42, hy + 4
    if blink:
        limb(c, [(ex - 9, ey), (ex + 9, ey)], 5, (0.15, 0.12, 0.12))
    else:
        ellipse(c, ex, ey, 7, 9, (0.15, 0.12, 0.12))
    c.new_path(); c.arc(ex, ey, 24, 0, 2 * math.pi); c.set_line_width(5); rgb(c, (0.25, 0.22, 0.22)); c.stroke()
    limb(c, [(ex - 24, ey - 2), (hx - 40, ey - 6)], 4, (0.25, 0.22, 0.22))
    limb(c, [(ex - 16, ey - 34), (ex + 16, ey - 36)], 8, HAIR)
    c.new_path(); c.move_to(hx + 32, hy + 48); c.curve_to(hx + 55, hy + 36, hx + 75, hy + 38, hx + 92, hy + 52)
    c.curve_to(hx + 70, hy + 62, hx + 48, hy + 62, hx + 32, hy + 48); rgb(c, HAIR); c.fill()
    ellipse(c, hx + 20, hy + 34, 16, 10, (0.98, 0.62, 0.55), 0.5)
    # sipping: cup 1 travels to the mouth and back
    s = ease((t - 2.25) / 0.4) * (1 - ease((t - 3.05) / 0.4))
    c1 = (500 + (hx + 95 - 500) * s, 1140 + (hy + 120 - 1140) * s)
    # table top
    ellipse(c, 600, 1150, 290, 48, TABLE)
    ellipse(c, 600, 1140, 290, 44, (0.48, 0.31, 0.22))
    rrect(c, 585, 1170, 30, 120, 10, TABLE)
    ellipse(c, 600, 1292, 90, 14, TABLE)
    cold = ease((t - 4.55) / 0.8)
    other = ease((t - 3.45) / 0.5)
    if other > 0:
        sp = cairo.RadialGradient(745, 1090, 5, 745, 1090, 190)
        sp.add_color_stop_rgba(0, 1, 0.95, 0.75, 0.5 * other * (1 - 0.6 * cold)); sp.add_color_stop_rgba(1, 1, 0.95, 0.75, 0)
        c.set_source(sp); c.paint()
    cup(c, 745, 1135, 1 - cold, t, seed=2)
    cup(c, c1[0], c1[1], 1 - 0.7 * s, t)
    # arm reaching to cup 1
    sh = (370, 925 + breath)
    el = (400 + 20 * s, 1060 - 120 * s)
    limb(c, [sh, el, (c1[0] - 52, c1[1] - 40)], 54, COAT_D)
    ellipse(c, c1[0] - 46, c1[1] - 40, 22, 20, SKIN)
    if cold > 0:
        rgb(c, (0.45, 0.6, 0.85), 0.12 * cold); c.paint()


def caption(c, t):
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


run("5_duz_vektor_anlatim", draw, caption)
