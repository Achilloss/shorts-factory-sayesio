"""Living backgrounds: subtle per-location motion drawn over the static plate."""
import math
import random

import cairo

W, H = 1080, 1920

KIND = {
    # warm interiors: dust in the light
    "hall": ["dust"], "bridal": ["dust"], "kitchen": ["dust", "steam"], "flat": ["dust"], "cafe": ["dust", "steam"],
    "suite": ["dust", "windows"], "banquet": ["dust", "candles"], "registry": ["dust"], "mirror": ["dust"],
    "yardoffice": ["dust", "flicker_soft"], "court": ["dust"], "bank": ["dust"],
    # cold/fluorescent spaces
    "lift": ["flicker"], "lockers": ["flicker"], "laundry": ["flicker", "steam"], "station": ["flicker"],
    "workers": ["flicker_soft", "dust"], "edit": ["screens"], "interview": ["flicker_soft"],
    # city at night / windows
    "street": ["sweep", "windows"], "shop": ["sweep"], "office": ["clouds", "windows"],
    "boardroom": ["clouds", "dust"], "lobby": ["sweep_soft", "dust"], "balcony": ["windows", "sweep_soft"],
    # water
    "pier": ["shimmer"], "yacht": ["shimmer", "clouds"], "shipyard": ["shimmer", "sparks"],
    "terrace": ["shimmer", "clouds"], "cemetery": ["clouds"], "garden": ["clouds"],
}


def _rng(*k):
    return random.Random("|".join(map(str, k)))


def dust(c, t, loc, col):
    r = _rng("dust", loc)
    for i in range(46):
        x0, y0 = r.uniform(0, W), r.uniform(0, H * 0.75)
        sp, ph, rad = r.uniform(6, 18), r.uniform(0, 6.28), r.uniform(1.5, 3.6)
        x = (x0 + math.sin(t * 0.25 + ph) * 40 + t * sp * 0.4) % W
        y = (y0 - t * sp) % (H * 0.75)
        a = 0.10 + 0.12 * (0.5 + 0.5 * math.sin(t * 0.8 + ph))
        c.set_source_rgba(col[0], col[1], col[2], a)
        c.arc(x, y, rad, 0, 2 * math.pi)
        c.fill()


def sweep(c, t, loc, strength=1.0):
    """Car headlights passing outside: a soft light band crossing the frame."""
    period = 7.5
    k = int(t // period)
    r = _rng("sweep", loc, k)
    u = (t % period) / 2.6
    if u > 1:
        return
    d = 1 if r.random() < 0.5 else -1
    x = (-300 + u * (W + 600)) if d > 0 else (W + 300 - u * (W + 600))
    g = cairo.LinearGradient(x - 260, 0, x + 260, 0)
    a = 0.10 * strength * math.sin(math.pi * u)
    g.add_color_stop_rgba(0, 1, 0.95, 0.8, 0)
    g.add_color_stop_rgba(0.5, 1, 0.95, 0.8, a)
    g.add_color_stop_rgba(1, 1, 0.95, 0.8, 0)
    c.set_source(g)
    c.rectangle(0, 0, W, H * 0.8)
    c.fill()


def windows(c, t, loc):
    """Distant window lights switching on/off and twinkling."""
    r = _rng("win", loc)
    for i in range(28):
        x, y = r.uniform(30, W - 30), r.uniform(120, H * 0.6)
        per, ph = r.uniform(5, 14), r.uniform(0, 14)
        on = ((t + ph) % per) < per * 0.55
        tw = 0.5 + 0.5 * math.sin(t * r.uniform(1, 3) + ph)
        if on:
            c.set_source_rgba(1, 0.85, 0.5, 0.10 + 0.10 * tw)
            c.rectangle(x, y, 8, 12)
            c.fill()


def flicker(c, t, loc, strength=1.0):
    """Fluorescent tubes: rare short dips plus a faint hum pulse."""
    r = _rng("flick", loc, int(t / 3.0))
    a = 0.015 * strength * (0.5 + 0.5 * math.sin(t * 50))
    if r.random() < 0.35:
        st = r.uniform(0, 2.6)
        if st <= t % 3.0 < st + 0.18:
            a += 0.10 * strength * (1 if int((t % 3.0 - st) * 30) % 2 else 0.4)
    if a > 0.002:
        c.set_source_rgba(0, 0, 0.02, a)
        c.paint()


def shimmer(c, t, loc, floor):
    """Light glints on water: short horizontal strokes drifting sideways."""
    r = _rng("shim", loc)
    c.set_line_width(3)
    top = max(H * 0.42, floor - 360)
    for i in range(60):
        x0, y = r.uniform(0, W), r.uniform(top, floor + 20)
        sp, ph, ln = r.uniform(8, 25), r.uniform(0, 6.28), r.uniform(18, 60)
        x = (x0 + t * sp) % (W + 80) - 40
        a = max(0.0, math.sin(t * 1.7 + ph)) * 0.22
        c.set_source_rgba(1, 0.97, 0.88, a)
        c.move_to(x, y)
        c.line_to(x + ln, y)
        c.stroke()


def clouds(c, t, loc):
    r = _rng("cloud", loc)
    for i in range(4):
        x0, y = r.uniform(0, W), r.uniform(80, 520)
        w = r.uniform(260, 480)
        x = (x0 + t * r.uniform(4, 9)) % (W + w) - w
        g = cairo.RadialGradient(x + w / 2, y, 10, x + w / 2, y, w / 2)
        g.add_color_stop_rgba(0, 1, 1, 1, 0.07)
        g.add_color_stop_rgba(1, 1, 1, 1, 0)
        c.set_source(g)
        c.save()
        c.translate(x + w / 2, y)
        c.scale(1, 0.35)
        c.translate(-(x + w / 2), -y)
        c.arc(x + w / 2, y, w / 2, 0, 2 * math.pi)
        c.restore()
        c.fill()


def steam(c, t, loc):
    r = _rng("steam", loc)
    for i in range(10):
        x0 = r.uniform(80, W - 80)
        ph = r.uniform(0, 6)
        for j in range(5):
            u = ((t * 0.18 + ph + j * 0.2) % 1.0)
            y = H * 0.62 - u * 420
            x = x0 + math.sin(u * 6 + ph) * 30
            c.set_source_rgba(1, 1, 1, 0.05 * math.sin(math.pi * u))
            c.arc(x, y, 30 + u * 50, 0, 2 * math.pi)
            c.fill()


def candles(c, t, loc):
    a = 0.03 + 0.02 * math.sin(t * 9) * math.sin(t * 5.3)
    c.set_source_rgba(1, 0.7, 0.3, max(0, a))
    c.paint()


def screens(c, t, loc):
    a = 0.03 + 0.025 * math.sin(t * 3.1) + 0.02 * math.sin(t * 11.7)
    c.set_source_rgba(0.3, 0.6, 1, max(0, a))
    c.paint()


def sparks(c, t, loc, floor):
    r = _rng("spark", loc, int(t / 2.0))
    if r.random() < 0.6:
        x0, y0 = r.uniform(100, W - 100), floor - r.uniform(200, 500)
        u = (t % 2.0) / 0.8
        if u < 1:
            for i in range(14):
                ang = r.uniform(-2.6, -0.5)
                d = u * r.uniform(60, 160)
                x, y = x0 + math.cos(ang) * d, y0 + math.sin(ang) * d + 120 * u * u
                c.set_source_rgba(1, 0.75, 0.3, 0.8 * (1 - u))
                c.arc(x, y, 3, 0, 2 * math.pi)
                c.fill()


def draw(c, t, loc, light, floor):
    for k in KIND.get(loc, []):
        if k == "dust":
            dust(c, t, loc, light)
        elif k == "sweep":
            sweep(c, t, loc)
        elif k == "sweep_soft":
            sweep(c, t, loc, 0.55)
        elif k == "windows":
            windows(c, t, loc)
        elif k == "flicker":
            flicker(c, t, loc)
        elif k == "flicker_soft":
            flicker(c, t, loc, 0.45)
        elif k == "shimmer":
            shimmer(c, t, loc, floor)
        elif k == "clouds":
            clouds(c, t, loc)
        elif k == "steam":
            steam(c, t, loc)
        elif k == "candles":
            candles(c, t, loc)
        elif k == "screens":
            screens(c, t, loc)
        elif k == "sparks":
            sparks(c, t, loc, floor)
