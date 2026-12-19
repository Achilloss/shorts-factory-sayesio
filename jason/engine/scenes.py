"""Locations (backgrounds) and full-screen inserts, drawn with cairo at 1080x1920."""
import math, random
import cairo
import draw
from draw import rgb, mix, dark, light, set_c

W, H = 1080, 1920


def text(c, s, x, y, size, col=(1, 1, 1), font="Inter", bold=True, align="l", alpha=1.0, slant=False):
    c.select_font_face(font, cairo.FONT_SLANT_ITALIC if slant else cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    w = c.text_extents(s).x_advance
    if align == "c":
        x -= w / 2
    elif align == "r":
        x -= w
    c.set_source_rgba(*col, alpha)
    c.move_to(x, y)
    c.show_text(s)
    return w


def vgrad(c, top, bot, y0=0, y1=H):
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0, *top)
    g.add_color_stop_rgb(1, *bot)
    c.set_source(g)
    c.rectangle(0, y0, W, y1 - y0)
    c.fill()


def glow(c, x, y, r, col, a=0.6):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *col, a)
    g.add_color_stop_rgba(1, *col, 0)
    c.set_source(g)
    c.arc(x, y, r, 0, 2 * math.pi)
    c.fill()


def rect(c, x, y, w, h, col, a=1.0):
    set_c(c, col, a)
    c.rectangle(x, y, w, h)
    c.fill()


def rrect(c, x, y, w, h, r, col, a=1.0):
    set_c(c, col, a)
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()
    c.fill()


def skyline(c, base_y, col, seed=1, lit=None, dens=0.35):
    rnd = random.Random(seed)
    x = -20
    while x < W + 20:
        w = rnd.randint(60, 150)
        h = rnd.randint(120, 520)
        rect(c, x, base_y - h, w, h + 400, col)
        if lit:
            for wy in range(int(base_y - h + 20), int(base_y), 34):
                for wx in range(x + 12, x + w - 16, 26):
                    if rnd.random() < dens:
                        rect(c, wx, wy, 12, 18, lit, 0.75)
        if rnd.random() < 0.15:
            rect(c, x + w / 2 - 3, base_y - h - 80, 6, 80, col)
        x += w + rnd.randint(-10, 10)


def window(c, x, y, w, h, sky_top, sky_bot, frame, city=None, seed=3, lit=(1, 0.85, 0.5)):
    c.save()
    c.rectangle(x, y, w, h)
    c.clip()
    vgrad(c, sky_top, sky_bot, y, y + h)
    if city:
        skyline(c, y + h, city, seed, lit)
    c.restore()
    set_c(c, frame)
    c.set_line_width(14)
    c.rectangle(x, y, w, h)
    c.stroke()
    c.move_to(x + w / 2, y)
    c.line_to(x + w / 2, y + h)
    c.stroke()


FLOOR_Y = {}
_painting = [None]


def floor(c, y, col, lines=None):
    if _painting[0] is not None:
        FLOOR_Y[_painting[0]] = y
    g = cairo.LinearGradient(0, y, 0, H)
    g.add_color_stop_rgb(0, *col)
    g.add_color_stop_rgb(1, *dark(col, 0.5))
    c.set_source(g)
    c.rectangle(0, y, W, H - y)
    c.fill()
    if lines:
        set_c(c, lines, 0.25)
        c.set_line_width(2)
        for i in range(-12, 13):
            c.move_to(W / 2 + i * 40, y)
            c.line_to(W / 2 + i * 260, H)
            c.stroke()


def rain_streaks(c, seed, n=160, a=0.25):
    rnd = random.Random(seed)
    c.set_line_width(2)
    for _ in range(n):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        set_c(c, (0.8, 0.85, 0.95), a * rnd.uniform(0.4, 1))
        c.move_to(x, y)
        c.line_to(x - 8, y + rnd.uniform(40, 90))
        c.stroke()


def frosted_panel(c, x, y, w, h, tint=(0.85, 0.9, 0.95), a=0.55):
    set_c(c, tint, a)
    c.rectangle(x, y, w, h)
    c.fill()
    rnd = random.Random(int(x + y))
    for _ in range(400):
        set_c(c, (1, 1, 1), rnd.uniform(0.02, 0.08))
        c.arc(x + rnd.uniform(0, w), y + rnd.uniform(0, h), rnd.uniform(3, 12), 0, 2 * math.pi)
        c.fill()


def lamp(c, x, y, col=(1, 0.8, 0.5)):
    glow(c, x, y, 260, col, 0.45)
    glow(c, x, y, 60, (1, 0.95, 0.85), 0.9)


# ------------------------------------------------------------------ locations
# each: (painter, light colour for rim light, flags)
def L_hall(c, v):
    vgrad(c, (0.86, 0.8, 0.7), (0.6, 0.52, 0.42))
    for x in (60, 760):
        rect(c, x, 360, 260, 900, (0.45, 0.3, 0.2))
        rect(c, x + 20, 380, 220, 860, (0.52, 0.36, 0.24))
    rect(c, 330, 300, 420, 980, (0.5, 0.34, 0.22))
    frosted_panel(c, 370, 360, 340, 700, (0.95, 0.93, 0.88), 0.85)
    set_c(c, (0.85, 0.7, 0.35))
    c.arc(700, 900, 14, 0, 2 * math.pi)
    c.fill()
    for x in (200, 880):
        lamp(c, x, 300, (1, 0.8, 0.5))
    floor(c, 1280, (0.42, 0.3, 0.22), (0.2, 0.12, 0.08))
    if v == "shadows":
        pass


def L_bridal(c, v):
    vgrad(c, (0.92, 0.84, 0.82), (0.7, 0.58, 0.56))
    set_c(c, (0.75, 0.62, 0.4))
    c.save()
    c.translate(540, 700)
    c.scale(1, 1.35)
    c.arc(0, 0, 330, 0, 2 * math.pi)
    c.restore()
    c.fill()
    set_c(c, (0.78, 0.84, 0.88))
    c.save()
    c.translate(540, 700)
    c.scale(1, 1.35)
    c.arc(0, 0, 300, 0, 2 * math.pi)
    c.restore()
    c.fill()
    for i in range(9):
        a = math.pi * (1.1 + i * 0.1)
        glow(c, 540 + 360 * math.cos(a), 700 + 470 * math.sin(a), 40, (1, 0.95, 0.8), 0.9)
    set_c(c, (0.97, 0.96, 0.94))  # dress on stand
    c.move_to(900, 600)
    c.line_to(860, 1300)
    c.line_to(1080, 1300)
    c.line_to(980, 600)
    c.close_path()
    c.fill()
    floor(c, 1300, (0.62, 0.5, 0.45))


def L_street(c, v):
    vgrad(c, (0.05, 0.07, 0.12), (0.12, 0.14, 0.2))
    rnd = random.Random(4)
    x = 0
    while x < W:
        w = rnd.randint(160, 240)
        h = rnd.randint(700, 1000)
        rect(c, x, 1300 - h, w, h, (0.17, 0.12, 0.11))
        for wy in range(1300 - h + 60, 1240, 150):
            for wx in (x + 30, x + w - 80):
                rect(c, wx, wy, 50, 90, (1, 0.8, 0.45) if rnd.random() < 0.4 else (0.08, 0.08, 0.1), 0.85)
        x += w + 6
    rect(c, 0, 1300, W, 620, (0.08, 0.09, 0.11))
    for x in (160, 880):
        rect(c, x, 520, 12, 800, (0.06, 0.06, 0.07))
        lamp(c, x + 6, 520, (1, 0.75, 0.4))
    for i in range(14):  # wet reflections
        glow(c, rnd.uniform(0, W), rnd.uniform(1400, 1900), 90, (1, 0.7, 0.35), 0.12)
    if v == "fire":
        glow(c, 540, 1000, 700, (1, 0.35, 0.1), 0.35)
        for x in (300, 780):
            glow(c, x, 1250, 160, (0.3, 0.5, 1), 0.5)
            glow(c, x + 40, 1250, 160, (1, 0.2, 0.2), 0.4)


def L_office(c, v):
    vgrad(c, (0.78, 0.82, 0.86), (0.6, 0.64, 0.7))
    window(c, 40, 160, 1000, 900, (0.62, 0.74, 0.86), (0.85, 0.88, 0.9), (0.3, 0.32, 0.36), (0.55, 0.6, 0.68), 7, None)
    for y in (120, 140):
        rect(c, 0, y, W, 6, (0.95, 0.97, 1), 0.8)
    floor(c, 1200, (0.45, 0.48, 0.52), (0.3, 0.32, 0.36))
    for x in (60, 620):
        rect(c, x, 1150, 400, 30, (0.85, 0.86, 0.88))
        rect(c, x + 120, 1000, 160, 120, (0.12, 0.13, 0.16))
        rect(c, x + 128, 1008, 144, 104, (0.35, 0.55, 0.75))


def L_lobby(c, v):
    vgrad(c, (0.3, 0.31, 0.34), (0.18, 0.19, 0.22))
    for i in range(8):
        rect(c, i * 140, 0, 4, 1300, (0.4, 0.41, 0.44))
    text(c, "VALE HOLDING", 540, 330, 92, (0.78, 0.66, 0.36), font="Oswald", bold=False, align="c")
    floor(c, 1250, (0.32, 0.32, 0.35), (0.5, 0.5, 0.55))
    light_col = (0.06, 0.85, 0.45) if v == "green" else (0.95, 0.15, 0.15)
    for x in (80, 380, 680, 980):
        rect(c, x - 40, 1100, 80, 380, (0.55, 0.57, 0.6))
        glow(c, x, 1130, 70, light_col, 0.7)
        rect(c, x - 16, 1122, 32, 16, light_col)


def L_lift(c, v):
    vgrad(c, (0.55, 0.57, 0.6), (0.35, 0.37, 0.4))
    for x in range(0, W, 180):
        rect(c, x, 0, 3, H, (0.75, 0.77, 0.8), 0.6)
    floor(c, 1450, (0.25, 0.25, 0.27))


def L_boardroom(c, v):
    vgrad(c, (0.36, 0.22, 0.13), (0.22, 0.13, 0.08))
    for x in range(0, W, 120):
        rect(c, x, 0, 6, 1300, (0.28, 0.16, 0.09))
    window(c, 180, 200, 720, 760, (0.95, 0.6, 0.35), (0.5, 0.3, 0.35), (0.2, 0.12, 0.08), (0.18, 0.12, 0.15), 11)
    if v == "blinds":
        for y in range(200, 960, 40):
            rect(c, 180, y, 720, 14, (0.3, 0.2, 0.12), 0.85)
    lamp(c, 120, 520, (1, 0.75, 0.4))
    floor(c, 1200, (0.3, 0.18, 0.1))
    rect(c, 0, 1240, W, 70, (0.45, 0.28, 0.16))


def L_kitchen(c, v):
    vgrad(c, (0.93, 0.85, 0.66), (0.78, 0.66, 0.48))
    for y in range(820, 1300, 70):
        for x in range(0, W, 70):
            rect(c, x + 2, y + 2, 66, 66, (0.92, 0.92, 0.86))
    window(c, 640, 240, 360, 440, (0.65, 0.75, 0.85), (0.85, 0.85, 0.85), (0.95, 0.95, 0.92), (0.5, 0.45, 0.45), 5)
    rect(c, 60, 300, 380, 260, (0.15, 0.15, 0.17))  # telly
    rect(c, 76, 316, 348, 228, (0.3, 0.45, 0.6))
    lamp(c, 540, 120, (1, 0.85, 0.55))
    floor(c, 1300, (0.55, 0.4, 0.28))


def L_shop(c, v):
    vgrad(c, (0.08, 0.1, 0.14), (0.14, 0.15, 0.2))
    rect(c, 60, 300, 960, 1100, (0.22, 0.28, 0.3))
    rect(c, 90, 330, 900, 150, (0.12, 0.2, 0.22))
    text(c, "RUTH'S TAILORING", 540, 430, 70, (0.9, 0.75, 0.4), font="Oswald", bold=False, align="c")
    rect(c, 120, 520, 840, 860, (0.55, 0.57, 0.6))
    for y in range(520, 1380, 26):
        rect(c, 120, y, 840, 4, (0.4, 0.42, 0.45))
    if v != "burnt":
        rnd = random.Random(9)
        for i in range(9):
            x, y = rnd.uniform(150, 800), rnd.uniform(560, 1250)
            c.save()
            c.translate(x, y)
            c.rotate(rnd.uniform(-0.2, 0.2))
            rect(c, 0, 0, 170, 120, (0.92, 0.9, 0.84))
            for k in range(5):
                rect(c, 12, 14 + k * 20, 140 if k else 100, 8 if k else 14, (0.2, 0.2, 0.2), 0.7)
            c.restore()
    floor(c, 1380, (0.1, 0.11, 0.13))
    glow(c, 540, 280, 500, (0.6, 0.7, 0.9), 0.15)


def L_bank(c, v):
    vgrad(c, (0.35, 0.4, 0.45), (0.2, 0.24, 0.28))
    for r in range(14):
        for k in range(8):
            rrect(c, 40 + k * 128, 120 + r * 82, 116, 72, 6, (0.62, 0.64, 0.66))
            set_c(c, (0.3, 0.3, 0.32))
            c.arc(40 + k * 128 + 96, 120 + r * 82 + 36, 6, 0, 2 * math.pi)
            c.fill()
    frosted_panel(c, 0, 0, W, H, (0.7, 0.8, 0.9), 0.12)
    floor(c, 1300, (0.3, 0.32, 0.34))


def L_pier(c, v):
    night = v in ("night", "demolition")
    vgrad(c, (0.04, 0.05, 0.1) if night else (0.55, 0.6, 0.65), (0.12, 0.14, 0.22) if night else (0.75, 0.75, 0.72), 0, 1000)
    rect(c, 0, 900, W, 300, (0.1, 0.14, 0.2) if night else (0.45, 0.5, 0.52))
    rect(c, 820, 700, 40, 200, (0.75, 0.12, 0.1))  # red lighthouse
    rect(c, 812, 680, 56, 30, (0.25, 0.25, 0.25))
    if night:
        glow(c, 840, 690, 120, (1, 0.3, 0.2), 0.6)
    skyline(c, 900, (0.08, 0.1, 0.15) if night else (0.5, 0.52, 0.55), 21, (1, 0.8, 0.5) if night else None, 0.2)
    rect(c, 820, 700, 40, 200, (0.75, 0.12, 0.1))
    vgrad(c, (0.28, 0.22, 0.16), (0.16, 0.12, 0.08), 1150, H)  # mud
    rnd = random.Random(5)
    for _ in range(60):
        set_c(c, (0.1, 0.08, 0.05), 0.5)
        c.arc(rnd.uniform(0, W), rnd.uniform(1180, H), rnd.uniform(10, 40), 0, 2 * math.pi)
        c.fill()
    set_c(c, (0.3, 0.24, 0.18))  # pier deck
    c.move_to(0, 1100)
    c.line_to(700, 1050)
    c.line_to(700, 1080)
    c.line_to(0, 1160)
    c.fill()
    for x in range(40, 700, 90):
        rect(c, x, 1060 - x * 0.07, 14, 140, (0.22, 0.17, 0.12))
    if night:
        for x in (200, 900):
            glow(c, x, 300, 420, (0.95, 0.95, 1), 0.35)
            rect(c, x - 40, 280, 80, 40, (0.9, 0.9, 0.95))
    if v == "demolition":
        set_c(c, (0.85, 0.6, 0.1))  # excavator
        c.rectangle(520, 900, 260, 160)
        c.fill()
        rect(c, 540, 860, 110, 70, (0.2, 0.25, 0.3))
        set_c(c, (0.8, 0.55, 0.1))
        c.set_line_width(36)
        c.move_to(760, 940)
        c.line_to(920, 760)
        c.line_to(980, 980)
        c.stroke()
        rect(c, 500, 1060, 300, 50, (0.15, 0.15, 0.15))


def L_station(c, v):
    vgrad(c, (0.5, 0.6, 0.68), (0.35, 0.42, 0.48))
    rect(c, 80, 300, 560, 560, (0.15, 0.17, 0.2))
    frosted_panel(c, 100, 320, 520, 520, (0.55, 0.65, 0.75), 0.35)
    rect(c, 720, 340, 280, 360, (0.65, 0.5, 0.35))
    rnd = random.Random(2)
    for _ in range(9):
        rect(c, 730 + rnd.uniform(0, 200), 350 + rnd.uniform(0, 280), 70, 60, (0.95, 0.95, 0.9))
    floor(c, 1250, (0.38, 0.4, 0.42), (0.5, 0.5, 0.5))


def L_interview(c, v):
    vgrad(c, (0.9, 0.91, 0.9), (0.75, 0.77, 0.76))
    rect(c, 140, 260, 800, 500, (0.1, 0.11, 0.12))
    frosted_panel(c, 160, 280, 760, 460, (0.3, 0.33, 0.36), 0.4)
    for x in (270, 810):
        rect(c, x - 120, 80, 240, 22, (1, 1, 1))
        glow(c, x, 100, 240, (0.95, 1, 1), 0.4)
    floor(c, 1250, (0.6, 0.62, 0.62))
    rect(c, 0, 1300, W, 80, (0.5, 0.5, 0.52))


def L_laundry(c, v):
    vgrad(c, (0.7, 0.85, 0.72), (0.4, 0.55, 0.45))
    for k in range(4):
        x = 40 + k * 260
        rect(c, x, 760, 230, 360, (0.88, 0.9, 0.88))
        set_c(c, (0.3, 0.35, 0.35))
        c.arc(x + 115, 940, 80, 0, 2 * math.pi)
        c.fill()
        set_c(c, (0.55, 0.7, 0.75))
        c.arc(x + 115, 940, 64, 0, 2 * math.pi)
        c.fill()
    for x in (200, 540, 880):
        rect(c, x - 140, 60, 280, 20, (0.85, 1, 0.85))
        glow(c, x, 70, 300, (0.7, 1, 0.7), 0.35)
    floor(c, 1140, (0.55, 0.62, 0.55), (0.3, 0.35, 0.3))


def L_flat(c, v):
    vgrad(c, (0.24, 0.24, 0.28), (0.14, 0.14, 0.17))
    window(c, 520, 220, 500, 760, (0.05, 0.07, 0.14), (0.15, 0.15, 0.25), (0.1, 0.1, 0.12), (0.08, 0.09, 0.13), 13)
    lamp(c, 160, 620, (1, 0.75, 0.45))
    rect(c, 40, 1080, 600, 220, (0.45, 0.3, 0.25))
    floor(c, 1300, (0.3, 0.24, 0.2))


def L_balcony(c, v):
    vgrad(c, (0.04, 0.06, 0.14), (0.2, 0.18, 0.3), 0, 1300)
    skyline(c, 1250, (0.08, 0.09, 0.15), 31, (1, 0.8, 0.5), 0.3)
    rect(c, 0, 1250, W, 670, (0.12, 0.12, 0.15))
    set_c(c, (0.6, 0.62, 0.66))
    c.set_line_width(10)
    c.move_to(0, 1180)
    c.line_to(W, 1180)
    c.stroke()
    for x in range(0, W, 70):
        c.move_to(x, 1180)
        c.line_to(x, 1400)
        c.stroke()


def L_cafe(c, v):
    vgrad(c, (0.6, 0.42, 0.28), (0.38, 0.25, 0.16))
    window(c, 60, 260, 600, 700, (0.75, 0.8, 0.85), (0.9, 0.88, 0.82), (0.25, 0.15, 0.1), (0.55, 0.55, 0.58), 17)
    rect(c, 720, 300, 300, 420, (0.12, 0.12, 0.12))
    for k in range(5):
        rect(c, 750, 340 + k * 70, 200 - k * 20, 10, (0.95, 0.95, 0.9), 0.8)
    for x in (300, 800):
        lamp(c, x, 180, (1, 0.75, 0.45))
    floor(c, 1250, (0.35, 0.22, 0.14))


def L_lockers(c, v):
    vgrad(c, (0.5, 0.55, 0.6), (0.3, 0.33, 0.38))
    for r in range(6):
        for k in range(6):
            x, y = 40 + k * 168, 200 + r * 190
            rect(c, x, y, 160, 180, (0.35, 0.45, 0.6))
            rect(c, x + 130, y + 80, 12, 30, (0.8, 0.8, 0.82))
            text(c, str(10 + r * 6 + k), x + 16, y + 40, 26, (0.85, 0.88, 0.92))
    floor(c, 1360, (0.4, 0.4, 0.42), (0.55, 0.55, 0.58))


def L_workers(c, v):
    vgrad(c, (0.55, 0.32, 0.22), (0.35, 0.2, 0.14))
    for y in range(0, 1300, 50):
        off = 0 if (y // 50) % 2 else 60
        for x in range(-60 + off, W, 120):
            rect(c, x + 3, y + 3, 114, 44, (0.6, 0.36, 0.25))
    rect(c, 140, 200, 800, 300, (0.75, 0.2, 0.15))
    text(c, "EASTGATE WORKERS", 540, 330, 66, (1, 0.92, 0.8), font="Oswald", bold=False, align="c")
    text(c, "PAY US WHAT YOU OWE", 540, 430, 50, (1, 0.92, 0.8), font="Oswald", bold=False, align="c")
    lamp(c, 540, 80, (1, 0.75, 0.45))
    floor(c, 1250, (0.3, 0.22, 0.16))


def L_edit(c, v, olive=False):
    vgrad(c, (0.06, 0.07, 0.1), (0.03, 0.03, 0.05))
    if olive:
        for x in range(0, W, 180):
            rect(c, x + 10, 100, 160, 900, (0.28, 0.3, 0.16))
    for k, x in enumerate((90, 560)):
        rect(c, x, 300, 430, 280, (0.02, 0.02, 0.03))
        rect(c, x + 10, 310, 410, 260, (0.1, 0.18, 0.3))
        set_c(c, (0.4, 0.8, 1), 0.8)
        c.set_line_width(3)
        for i in range(0, 400, 6):
            h = 60 * abs(math.sin(i * 0.11 + k)) * abs(math.sin(i * 0.031))
            c.move_to(x + 15 + i, 440 - h)
            c.line_to(x + 15 + i, 440 + h)
        c.stroke()
        glow(c, x + 215, 440, 400, (0.3, 0.6, 1), 0.2)
    glow(c, 980, 1000, 30, (1, 0.15, 0.1), 0.9)
    floor(c, 1250, (0.08, 0.08, 0.1))


def L_suite(c, v):
    L_edit(c, v, olive=True)


def L_mirror(c, v):
    vgrad(c, (0.85, 0.88, 0.88), (0.6, 0.65, 0.66))
    for y in range(0, H, 90):
        for x in range(0, W, 90):
            rect(c, x + 3, y + 3, 84, 84, (0.9, 0.93, 0.93))
    rect(c, 90, 180, 900, 1300, (0.7, 0.72, 0.72))
    rect(c, 110, 200, 860, 1260, (0.5, 0.58, 0.62))
    glow(c, 540, 160, 400, (1, 1, 0.95), 0.5)


def L_banquet(c, v):
    dark_ = v == "dark"
    vgrad(c, (0.45, 0.32, 0.25), (0.2, 0.13, 0.1))
    for x in (220, 860):
        set_c(c, (0.95, 0.85, 0.6))
        c.arc(x, 180, 70, 0, 2 * math.pi)
        c.fill()
        glow(c, x, 200, 320, (1, 0.85, 0.5), 0.45)
    rnd = random.Random(8)
    for k in range(5):  # empty tables
        x, y = rnd.uniform(80, 1000), rnd.uniform(900, 1100)
        set_c(c, (0.92, 0.9, 0.86))
        c.save()
        c.translate(x, y)
        c.scale(1, 0.32)
        c.arc(0, 0, 150, 0, 2 * math.pi)
        c.restore()
        c.fill()
        rect(c, x - 150, y, 300, 120, (0.88, 0.86, 0.82))
    floor(c, 1250, (0.35, 0.22, 0.16))
    if dark_:
        rect(c, 0, 0, W, H, (0, 0, 0), 0.75)


def L_registry(c, v):
    vgrad(c, (0.85, 0.84, 0.8), (0.65, 0.63, 0.58))
    for r in range(4):
        for k in range(7):
            rect(c, 60 + k * 140, 1150 + r * 150, 110, 70, (0.35, 0.25, 0.3))
    rect(c, 440, 900, 200, 380, (0.42, 0.3, 0.2))
    for x in (180, 900):
        glow(c, x, 700, 150, (0.95, 0.8, 0.85), 0.5)
    floor(c, 1300, (0.5, 0.42, 0.36))


def L_shipyard(c, v):
    vgrad(c, (0.06, 0.05, 0.06), (0.3, 0.16, 0.08), 0, 1300)
    set_c(c, (0.12, 0.08, 0.06))
    for x, h in ((140, 900), (760, 1100)):  # cranes
        c.set_line_width(26)
        c.move_to(x, 1300)
        c.line_to(x, 1300 - h)
        c.line_to(x + 300, 1300 - h)
        c.stroke()
        c.set_line_width(6)
        c.move_to(x + 260, 1300 - h)
        c.line_to(x + 260, 1300 - h + 300)
        c.stroke()
    for x in (300, 820):
        glow(c, x, 500, 380, (1, 0.55, 0.15), 0.45)
    rect(c, 0, 1300, W, 620, (0.15, 0.1, 0.07))
    set_c(c, (0.35, 0.2, 0.1), 0.8)
    c.set_line_width(5)
    for x in range(0, W, 46):
        c.move_to(x, 1000)
        c.line_to(x, 1320)
        c.stroke()
    for y in (1000, 1160, 1310):
        c.move_to(0, y)
        c.line_to(W, y)
        c.stroke()


def L_yardoffice(c, v):
    vgrad(c, (0.55, 0.36, 0.2), (0.3, 0.18, 0.1))
    rect(c, 80, 260, 560, 400, (0.88, 0.86, 0.78))
    set_c(c, (0.2, 0.3, 0.6), 0.7)
    c.set_line_width(3)
    for i in range(12):
        c.move_to(110 + i * 40, 290)
        c.line_to(110 + i * 40, 630)
        c.move_to(110, 300 + i * 28)
        c.line_to(610, 300 + i * 28)
    c.stroke()
    window(c, 720, 260, 300, 400, (0.05, 0.04, 0.05), (0.3, 0.15, 0.08), (0.4, 0.25, 0.15), (0.1, 0.07, 0.05), 3)
    lamp(c, 540, 900, (1, 0.7, 0.35))
    floor(c, 1250, (0.28, 0.2, 0.14))


def L_court(c, v):
    vgrad(c, (0.4, 0.27, 0.16), (0.25, 0.16, 0.1))
    for x in range(0, W, 150):
        rect(c, x + 10, 80, 130, 1100, (0.45, 0.3, 0.18))
    set_c(c, (0.85, 0.72, 0.4))
    c.set_line_width(8)
    c.move_to(540, 160)
    c.line_to(540, 330)
    c.move_to(440, 200)
    c.line_to(640, 200)
    c.stroke()
    for x in (440, 640):
        c.arc(x, 250, 40, 0, math.pi)
        c.stroke()
    rect(c, 0, 1350, W, 100, (0.5, 0.33, 0.2))
    floor(c, 1450, (0.25, 0.15, 0.1))


def L_yacht(c, v):
    vgrad(c, (0.2, 0.55, 0.9), (0.6, 0.85, 1), 0, 900)
    rect(c, 0, 880, W, 400, (0.0, 0.42, 0.72))
    rnd = random.Random(12)
    for _ in range(40):
        set_c(c, (1, 1, 1), 0.35)
        x, y = rnd.uniform(0, W), rnd.uniform(900, 1270)
        c.rectangle(x, y, rnd.uniform(20, 60), 3)
        c.fill()
    for x in range(0, W, 70):  # Valletta skyline (limestone)
        h = 60 + (x * 37 % 90)
        rect(c, x, 880 - h, 66, h, (0.9, 0.8, 0.6))
    set_c(c, (0.92, 0.75, 0.5))
    c.arc(700, 780, 70, math.pi, 2 * math.pi)
    c.fill()
    rect(c, 0, 1280, W, 640, (0.96, 0.96, 0.95))
    for y in range(1300, H, 40):
        rect(c, 0, y, W, 3, (0.7, 0.6, 0.45), 0.6)
    glow(c, 900, 150, 300, (1, 1, 0.9), 0.6)


def L_terrace(c, v):
    L_yacht(c, v)
    rect(c, 0, 1200, W, 720, (0.9, 0.82, 0.66))
    for x in range(0, W, 120):
        rect(c, x, 1140, 60, 80, (0.88, 0.8, 0.62))
    set_c(c, (0.98, 0.98, 0.97))
    c.save()
    c.translate(540, 1560)
    c.scale(1, 0.3)
    c.arc(0, 0, 400, 0, 2 * math.pi)
    c.restore()
    c.fill()


def L_cemetery(c, v):
    """North London cemetery, overcast and raining."""
    vgrad(c, (0.42, 0.45, 0.5), (0.62, 0.64, 0.66), 0, 1250)
    rnd = random.Random(31)
    for i in range(9):                                   # distant tree line
        x = i * 135 + rnd.uniform(-30, 30)
        set_c(c, (0.27, 0.31, 0.3), 0.9)
        c.arc(x, 1080 + rnd.uniform(-30, 30), rnd.uniform(110, 170), 0, 2 * math.pi)
        c.fill()
    rect(c, 0, 1080, W, 220, (0.27, 0.31, 0.3))
    for x in range(0, W, 28):                            # iron railing
        rect(c, x, 1020, 6, 260, (0.12, 0.13, 0.14))
    rect(c, 0, 1040, W, 8, (0.12, 0.13, 0.14))
    rect(c, 0, 1200, W, 8, (0.12, 0.13, 0.14))
    floor(c, 1280, (0.3, 0.37, 0.3))
    for row, (y, sc_) in enumerate(((1270, 0.45), (1330, 0.7))):
        for k in range(8 if row == 0 else 5):
            x = (60 + k * 140 if row == 0 else 30 + k * 250) + rnd.uniform(-20, 20)
            if row == 1 and 330 < x < 750:
                continue
            w, h = 120 * sc_, 170 * sc_
            set_c(c, (0.55, 0.56, 0.58))
            c.move_to(x - w / 2, y)
            c.line_to(x - w / 2, y - h + w / 2)
            c.arc(x, y - h + w / 2, w / 2, math.pi, 2 * math.pi)
            c.line_to(x + w / 2, y)
            c.close_path()
            c.fill()
            rect(c, x - w / 2, y - 4, w, 8, (0.2, 0.22, 0.2), 0.5)
    # her stone, centre, behind the mourners
    set_c(c, (0.78, 0.78, 0.77))
    c.move_to(450, 1330)
    c.line_to(450, 1110)
    c.arc(540, 1110, 90, math.pi, 2 * math.pi)
    c.line_to(630, 1330)
    c.close_path()
    c.fill()
    text(c, "ELENA WARD", 540, 1150, 24, (0.3, 0.3, 0.32), font="Oswald", bold=False, align="c")
    text(c, "1997 - 2045", 540, 1185, 18, (0.35, 0.35, 0.37), bold=False, align="c")
    for i in range(5):
        glow(c, 470 + i * 35, 1325, 22, (0.95, 0.95, 0.9), 0.5)


def L_garden(c, v):
    """Cork coast: Jason's house by the sea, a bright afternoon."""
    vgrad(c, (0.45, 0.66, 0.9), (0.85, 0.9, 0.95), 0, 1000)
    glow(c, 820, 330, 300, (1, 0.95, 0.75), 0.5)
    rect(c, 0, 900, W, 140, (0.25, 0.48, 0.66))         # sea
    for i in range(12):
        rect(c, 60 + i * 85, 930 + (i * 37 % 80), 50, 4, (0.9, 0.95, 1), 0.5)
    set_c(c, (0.36, 0.55, 0.34))                         # far headland
    c.move_to(600, 920)
    c.curve_to(760, 840, 950, 830, W, 860)
    c.line_to(W, 930)
    c.line_to(600, 930)
    c.close_path()
    c.fill()
    rect(c, 0, 1010, W, 300, (0.42, 0.62, 0.34))         # lawn rising to the cliff
    rect(c, 40, 640, 380, 400, (0.96, 0.95, 0.91))       # white cottage
    set_c(c, (0.32, 0.3, 0.33))
    c.move_to(20, 650)
    c.line_to(230, 500)
    c.line_to(440, 650)
    c.close_path()
    c.fill()
    for wx in (90, 300):
        rect(c, wx, 720, 80, 100, (0.35, 0.5, 0.65))
        rect(c, wx + 37, 720, 6, 100, (0.96, 0.95, 0.91))
    rect(c, 195, 880, 70, 160, (0.55, 0.22, 0.2))         # red door
    for x in range(0, W, 46):                            # low garden wall
        rect(c, x, 1150, 42, 60, (0.7, 0.68, 0.62))
    rnd = random.Random(7)
    for i in range(40):                                  # flowers
        glow(c, rnd.uniform(0, W), rnd.uniform(1215, 1290), 10,
             rnd.choice([(0.95, 0.4, 0.5), (1, 0.85, 0.3), (0.9, 0.9, 1)]), 0.9)
    floor(c, 1300, (0.38, 0.58, 0.32))


LOCS = {
    "hall": (L_hall, (1, 0.85, 0.6), {}), "bridal": (L_bridal, (1, 0.9, 0.8), {}),
    "street": (L_street, (0.7, 0.8, 1), {"rain": True}), "office": (L_office, (0.85, 0.92, 1), {}),
    "lobby": (L_lobby, (0.9, 0.9, 1), {}), "lift": (L_lift, (0.9, 0.95, 1), {}),
    "boardroom": (L_boardroom, (1, 0.75, 0.45), {}), "kitchen": (L_kitchen, (1, 0.88, 0.6), {}),
    "shop": (L_shop, (0.7, 0.8, 1), {"rain": True}), "bank": (L_bank, (0.8, 0.9, 1), {}),
    "pier": (L_pier, (0.85, 0.9, 1), {}), "station": (L_station, (0.75, 0.85, 1), {}),
    "interview": (L_interview, (1, 1, 1), {}), "laundry": (L_laundry, (0.7, 1, 0.75), {}),
    "flat": (L_flat, (1, 0.8, 0.55), {}), "balcony": (L_balcony, (0.6, 0.65, 1), {}),
    "cafe": (L_cafe, (1, 0.8, 0.55), {}), "lockers": (L_lockers, (0.8, 0.9, 1), {}),
    "workers": (L_workers, (1, 0.75, 0.45), {}), "edit": (L_edit, (0.4, 0.7, 1), {}),
    "suite": (L_suite, (0.5, 0.75, 1), {}), "mirror": (L_mirror, (1, 1, 0.95), {}),
    "banquet": (L_banquet, (1, 0.82, 0.55), {}), "registry": (L_registry, (1, 0.9, 0.85), {}),
    "shipyard": (L_shipyard, (1, 0.6, 0.25), {}), "yardoffice": (L_yardoffice, (1, 0.7, 0.35), {}),
    "court": (L_court, (1, 0.8, 0.5), {}), "yacht": (L_yacht, (1, 0.97, 0.9), {}),
    "terrace": (L_terrace, (1, 0.97, 0.9), {}),
    "cemetery": (L_cemetery, (0.8, 0.85, 0.95), {"rain": True}), "garden": (L_garden, (1, 0.95, 0.82), {}),
}

_cache = {}


def background(loc, variant=""):
    key = (loc, variant)
    if key not in _cache:
        sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(sf)
        _painting[0] = loc
        LOCS[loc][0](c, variant)
        _painting[0] = None
        _cache[key] = sf
    return _cache[key]


def loc_light(loc):
    return LOCS[loc][1]


def loc_rain(loc):
    return LOCS[loc][2].get("rain", False)


def floor_y(loc):
    background(loc)
    return FLOOR_Y.get(loc, 1300)


_soft = {}


def background_soft(loc, variant=""):
    """Background with shallow depth of field (for character-focused shots)."""
    key = (loc, variant)
    if key not in _soft:
        import numpy as np
        from PIL import Image, ImageFilter
        sf = background(loc, variant)
        sf.flush()
        a = np.ndarray((H, W, 4), np.uint8, buffer=sf.get_data()).copy()
        im = Image.fromarray(a, "RGBA").filter(ImageFilter.GaussianBlur(7))
        b = bytearray(np.asarray(im).tobytes())
        out = cairo.ImageSurface.create_for_data(b, cairo.FORMAT_ARGB32, W, H)
        _soft[key] = (out, b)
    return _soft[key][0]


# ------------------------------------------------------------------ foreground layers (drawn in front of characters)
def F_banquet(c, v):
    """The reserved table, nearest the camera: characters stand behind it."""
    set_c(c, (0, 0, 0), 0.25)
    c.save()
    c.translate(540, 1440)
    c.scale(1, 0.3)
    c.arc(0, 0, 440, 0, 2 * math.pi)
    c.restore()
    c.fill()
    set_c(c, (0.97, 0.96, 0.93))
    c.save()
    c.translate(540, 1500)
    c.scale(1, 0.28)
    c.arc(0, 0, 420, 0, 2 * math.pi)
    c.restore()
    c.fill()
    rect(c, 120, 1500, 840, 420, (0.93, 0.92, 0.88))
    set_c(c, (0.8, 0.78, 0.74), 0.5)
    for k in range(9):
        c.rectangle(150 + k * 95, 1530, 3, 390)
        c.fill()
    for x in (380, 700):
        glow(c, x, 1380, 70, (1, 0.8, 0.4), 0.8)
        rect(c, x - 6, 1390, 12, 70, (0.97, 0.95, 0.9))
    if v == "dark":
        rect(c, 0, 1300, W, H - 1300, (0, 0, 0), 0.75)


FG = {"banquet": F_banquet}
_fg = {}


def foreground(loc, variant=""):
    if loc not in FG:
        return None
    key = (loc, variant)
    if key not in _fg:
        sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        FG[loc](cairo.Context(sf), variant)
        _fg[key] = sf
    return _fg[key]
