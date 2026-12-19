"""Vector character renderer (pycairo) - flat 'noir motion-comic' style.

Every character is drawn from parameters in bible/characters.json, so a character looks
identical in every shot of every episode. Clothing base colour comes from the morality
catalog (goodness score of that episode); accent colour is the character's identity colour.

Local coordinates: head centre (0,0); crown ~ -150, chin ~ +140, shoulders ~ +235.
"""
import json, math, os
import cairo

HERE = os.path.dirname(__file__)
BIBLE = json.load(open(os.path.join(HERE, "..", "bible", "characters.json")))
CHARS = BIBLE["characters"]
SCALE = BIBLE["morality_catalog"]["scale"]


# ------------------------------------------------------------------ colour
def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def dark(c, t):
    return mix(c, (0, 0, 0), t)


def light(c, t):
    return mix(c, (1, 1, 1), t)


def catalog(goodness):
    for s in SCALE:
        if goodness >= s["min"]:
            return s
    return SCALE[-1]


def goodness(cid, ep):
    c = CHARS[cid]
    if "goodness_by_episode" in c:
        g = c["goodness_by_episode"]
        if isinstance(g, list):
            return g[ep - 1]
        return g.get(str(ep), g["default"])
    return c.get("goodness", 50)


def set_c(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


# ------------------------------------------------------------------ expressions
EXPR = {
    #          brow_in brow_out eye_open mouth_curve mouth_w lid_low
    "neutral": (0, 0, 1.0, 0.0, 1.0, 0.0),
    "smile":   (-2, 2, 0.85, 0.7, 1.15, 0.1),
    "grin":    (-3, 3, 0.75, 1.0, 1.3, 0.15),
    "smirk":   (2, -3, 0.8, 0.35, 1.05, 0.25),
    "sad":     (-12, 8, 0.85, -0.5, 0.9, 0.2),
    "cry":     (-14, 10, 0.7, -0.7, 0.95, 0.3),
    "angry":   (12, -6, 0.95, -0.4, 1.0, 0.15),
    "shock":   (-14, -10, 1.25, -0.1, 0.8, 0.0),
    "worry":   (-9, 4, 1.05, -0.25, 0.9, 0.05),
    "cold":    (5, -2, 0.7, -0.05, 1.0, 0.35),
    "tender":  (-6, 3, 0.85, 0.35, 1.0, 0.15),
    "fear":    (-13, -4, 1.2, -0.35, 0.85, 0.0),
}


# ------------------------------------------------------------------ face pieces
def head_path(ctx, w, jaw, chin):
    ctx.new_path()
    ctx.move_to(0, -150)
    ctx.curve_to(w * 0.62, -152, w, -126, w, -78)
    ctx.curve_to(w * 1.02, -30, w * 1.0, 10, w * 0.95, 38)
    ctx.curve_to(w * 0.9 * jaw, 92, chin * w + 18, 138, 0, 142)
    ctx.curve_to(-(chin * w + 18), 138, -w * 0.9 * jaw, 92, -w * 0.95, 38)
    ctx.curve_to(-w * 1.0, 10, -w * 1.02, -30, -w, -78)
    ctx.curve_to(-w, -126, -w * 0.62, -152, 0, -150)
    ctx.close_path()


FACES = {  # half width, jaw roundness, chin width factor
    "oval": (104, 0.78, 0.18), "round": (112, 0.95, 0.30), "broad": (116, 0.95, 0.34),
    "square": (110, 1.0, 0.36), "heart": (104, 0.66, 0.12), "heavy": (118, 1.05, 0.40),
    "narrow": (96, 0.72, 0.16), "gaunt": (100, 0.70, 0.22),
}


def eye(ctx, x, y, iris, openness, lid_low, look, blink, female):
    o = max(0.0, openness * (1 - blink))
    ew, eh = 26, 13 * o
    if eh < 1.2:  # closed lid
        ctx.set_line_width(4.5)
        set_c(ctx, (0.12, 0.08, 0.07))
        ctx.move_to(x - ew, y + 2)
        ctx.curve_to(x - ew / 2, y + 7, x + ew / 2, y + 7, x + ew, y + 2)
        ctx.stroke()
        return
    ctx.save()
    ctx.new_path()
    ctx.move_to(x - ew, y)
    ctx.curve_to(x - ew * 0.5, y - eh * 1.5, x + ew * 0.5, y - eh * 1.5, x + ew, y)
    ctx.curve_to(x + ew * 0.5, y + eh * 1.1, x - ew * 0.5, y + eh * 1.1, x - ew, y)
    ctx.close_path()
    set_c(ctx, (0.96, 0.94, 0.92))
    ctx.fill_preserve()
    ctx.clip()
    ix = x + look * 8
    set_c(ctx, iris)
    ctx.arc(ix, y - 1, 12, 0, 2 * math.pi)
    ctx.fill()
    set_c(ctx, (0.05, 0.04, 0.04))
    ctx.arc(ix, y - 1, 5.5, 0, 2 * math.pi)
    ctx.fill()
    set_c(ctx, (1, 1, 1), 0.9)
    ctx.arc(ix - 4, y - 5, 2.8, 0, 2 * math.pi)
    ctx.fill()
    # heavy lid (cold / sad)
    if lid_low > 0:
        set_c(ctx, (0.1, 0.07, 0.06), 0.55)
        ctx.rectangle(x - ew - 2, y - eh * 1.6, ew * 2 + 4, eh * 1.6 * lid_low * 1.4)
        ctx.fill()
    ctx.restore()
    if female:  # winged liner + lashes
        side = 1 if x > 0 else -1
        set_c(ctx, (0.08, 0.05, 0.05))
        ctx.set_line_width(4)
        ctx.move_to(x + side * ew * 0.9, y - 2)
        ctx.line_to(x + side * (ew + 10), y - 9)
        ctx.stroke()
        for k in (-0.5, 0.0, 0.5):
            lx = x + k * ew
            ctx.move_to(lx, y - eh * 1.15)
            ctx.line_to(lx + side * 3, y - eh * 1.15 - 8)
            ctx.stroke()
    # upper lash line
    ctx.set_line_width(6 if female else 4.5)
    set_c(ctx, (0.1, 0.07, 0.06))
    ctx.move_to(x - ew - (5 if female else 0), y + (-3 if female else 0))
    ctx.curve_to(x - ew * 0.5, y - eh * 1.5, x + ew * 0.5, y - eh * 1.5, x + ew, y)
    ctx.stroke()


def brow(ctx, x, y, side, b_in, b_out, col, thick):
    ctx.set_line_width(thick)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    set_c(ctx, col)
    xi, xo = x - side * 22, x + side * 26
    ctx.move_to(xi, y + b_in * 0.6)
    ctx.curve_to(xi + side * 14, y - 7 + b_in * 0.2, xo - side * 10, y - 8 + b_out * 0.3, xo, y + b_out * 0.6 + 2)
    ctx.stroke()


def mouth(ctx, y, curve, mw, open_, skin, female, lip):
    w = 34 * mw
    lipc = lip if female else dark(skin, 0.38)
    if open_ > 0.06:
        h = 4 + 26 * open_
        ctx.new_path()
        ctx.move_to(-w, y - curve * 6)
        ctx.curve_to(-w * 0.5, y - 5, w * 0.5, y - 5, w, y - curve * 6)
        ctx.curve_to(w * 0.6, y + h, -w * 0.6, y + h, -w, y - curve * 6)
        ctx.close_path()
        set_c(ctx, (0.2, 0.05, 0.06))
        ctx.fill_preserve()
        ctx.save()
        ctx.clip()
        set_c(ctx, (0.93, 0.9, 0.86))  # upper teeth
        ctx.rectangle(-w * 0.7, y - 8, w * 1.4, 8 + h * 0.18)
        ctx.fill()
        set_c(ctx, (0.75, 0.3, 0.32))  # tongue
        ctx.arc(0, y + h + 6, w * 0.5, 0, 2 * math.pi)
        ctx.fill()
        ctx.restore()
        set_c(ctx, lipc)
        ctx.set_line_width(5 if female else 3.5)
        ctx.new_path()
        ctx.move_to(-w, y - curve * 6)
        ctx.curve_to(-w * 0.5, y - 5, w * 0.5, y - 5, w, y - curve * 6)
        ctx.curve_to(w * 0.6, y + h, -w * 0.6, y + h, -w, y - curve * 6)
        ctx.close_path()
        ctx.stroke()
    else:
        ctx.set_line_width(7 if female else 5)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        set_c(ctx, lipc)
        ctx.move_to(-w, y - curve * 9)
        ctx.curve_to(-w * 0.4, y + curve * 7, w * 0.4, y + curve * 7, w, y - curve * 9)
        ctx.stroke()
        if female:
            set_c(ctx, lip, 0.85)
            ctx.move_to(-w * 0.55, y + 4)
            ctx.curve_to(-w * 0.2, y + 13, w * 0.2, y + 13, w * 0.55, y + 4)
            ctx.close_path()
            ctx.fill()
    # lower lip shadow
    set_c(ctx, dark(skin, 0.25), 0.5)
    ctx.arc(0, y + 20 + open_ * 20, 13, 0, math.pi)
    ctx.fill()


# ------------------------------------------------------------------ hair
def hair_back(ctx, style, hc, w):
    set_c(ctx, hc)
    if style == "long_wavy":
        ctx.new_path()
        ctx.move_to(-w - 18, -80)
        ctx.curve_to(-w - 60, 60, -w - 40, 230, -w - 70, 330)
        ctx.curve_to(-w + 10, 360, w - 10, 360, w + 70, 330)
        ctx.curve_to(w + 40, 230, w + 60, 60, w + 18, -80)
        ctx.close_path()
        ctx.fill()
    elif style == "bob":
        ctx.new_path()
        ctx.move_to(-w - 22, -70)
        ctx.curve_to(-w - 34, 30, -w - 28, 95, -w - 6, 120)
        ctx.line_to(w + 6, 120)
        ctx.curve_to(w + 28, 95, w + 34, 30, w + 22, -70)
        ctx.close_path()
        ctx.fill()
    elif style == "sleek_bob":
        ctx.new_path()
        ctx.move_to(-w - 14, -70)
        ctx.curve_to(-w - 22, 40, -w - 20, 105, -w - 2, 128)
        ctx.line_to(w + 2, 128)
        ctx.curve_to(w + 20, 105, w + 22, 40, w + 14, -70)
        ctx.close_path()
        ctx.fill()
    elif style == "chignon":
        ctx.arc(w * 0.55, -150, 46, 0, 2 * math.pi)
        ctx.fill()


def hair_front(ctx, style, hc, w, part):
    hl = light(hc, 0.22)
    set_c(ctx, hc)
    ctx.new_path()
    if style == "side_part":
        ctx.move_to(-w - 4, -40)
        ctx.curve_to(-w - 10, -150, -40, -196, 30, -184)
        ctx.curve_to(90, -176, w + 14, -150, w + 4, -40)
        ctx.curve_to(w - 8, -90, w - 30, -112, 40, -118)
        ctx.curve_to(0, -112, -40, -120, -30, -104)   # parted fringe sweep
        ctx.curve_to(-60, -112, -w + 6, -100, -w - 4, -40)
        ctx.close_path()
        ctx.fill()
        set_c(ctx, hl, 0.5)
        ctx.set_line_width(5)
        ctx.move_to(-28, -170)
        ctx.curve_to(10, -168, 60, -150, 80, -130)
        ctx.stroke()
    elif style == "slick_back":
        ctx.move_to(-w - 2, -50)
        ctx.curve_to(-w - 8, -160, -30, -192, 10, -190)
        ctx.curve_to(70, -190, w + 10, -160, w + 2, -50)
        ctx.curve_to(w - 6, -100, w - 20, -134, 0, -136)
        ctx.curve_to(-w + 20, -134, -w + 6, -100, -w - 2, -50)
        ctx.close_path()
        ctx.fill()
        set_c(ctx, hl, 0.45)
        ctx.set_line_width(4)
        for dx in (-40, 0, 40):
            ctx.move_to(dx * 1.2, -140)
            ctx.curve_to(dx, -170, dx * 0.5, -184, dx * 0.2, -188)
            ctx.stroke()
    elif style == "receding":
        ctx.move_to(-w - 4, -30)
        ctx.curve_to(-w - 8, -130, -w + 30, -170, -30, -172)
        ctx.curve_to(-10, -150, 10, -150, 30, -172)
        ctx.curve_to(w - 30, -170, w + 8, -130, w + 4, -30)
        ctx.curve_to(w - 6, -80, w - 14, -116, w - 30, -128)
        ctx.curve_to(10, -138, -10, -138, -w + 30, -128)
        ctx.curve_to(-w + 14, -116, -w + 6, -80, -w - 4, -30)
        ctx.close_path()
        ctx.fill()
    elif style == "swept":
        ctx.move_to(-w - 4, -40)
        ctx.curve_to(-w - 14, -160, -20, -210, 60, -196)
        ctx.curve_to(130, -186, w + 22, -140, w + 4, -40)
        ctx.curve_to(w - 4, -96, w - 20, -128, 60, -132)
        ctx.curve_to(10, -140, -50, -130, -w + 10, -96)
        ctx.curve_to(-w + 4, -80, -w, -60, -w - 4, -40)
        ctx.close_path()
        ctx.fill()
        set_c(ctx, hl, 0.6)
        ctx.set_line_width(6)
        ctx.move_to(-40, -176)
        ctx.curve_to(10, -192, 70, -186, 110, -150)
        ctx.stroke()
    elif style in ("bob", "sleek_bob"):
        ctx.move_to(-w - 18, 40)
        ctx.curve_to(-w - 26, -150, -40, -196, 10, -192)
        ctx.curve_to(80, -190, w + 26, -150, w + 18, 40)
        ctx.curve_to(w + 2, -40, w - 10, -96, 20, -110)
        ctx.curve_to(-20, -104, -60, -110, -w + 12, -80)
        ctx.curve_to(-w - 2, -40, -w - 6, 0, -w - 18, 40)
        ctx.close_path()
        ctx.fill()
    elif style == "long_wavy":
        ctx.move_to(-w - 22, 80)
        ctx.curve_to(-w - 30, -150, -40, -200, 20, -194)
        ctx.curve_to(90, -190, w + 30, -150, w + 22, 80)
        ctx.curve_to(w + 4, -20, w - 10, -90, 30, -112)
        ctx.curve_to(-10, -100, -50, -96, -w + 10, -70)
        ctx.curve_to(-w - 4, -20, -w - 8, 30, -w - 22, 80)
        ctx.close_path()
        ctx.fill()
        set_c(ctx, hl, 0.45)
        ctx.set_line_width(5)
        ctx.move_to(40, -176)
        ctx.curve_to(90, -160, w + 10, -100, w + 6, -20)
        ctx.stroke()
    elif style == "beanie":
        ctx.move_to(-w - 10, -60)
        ctx.curve_to(-w - 14, -190, w + 14, -190, w + 10, -60)
        ctx.close_path()
        set_c(ctx, (0.17, 0.19, 0.2))
        ctx.fill()
        set_c(ctx, (0.22, 0.24, 0.25))
        ctx.rectangle(-w - 14, -88, 2 * w + 28, 38)
        ctx.fill()
        set_c(ctx, hc)
        ctx.rectangle(-w - 4, -50, 18, 50)
        ctx.rectangle(w - 14, -50, 18, 50)
        ctx.fill()
    elif style == "flat_cap":
        set_c(ctx, hc)
        ctx.rectangle(-w - 2, -70, 16, 60)
        ctx.rectangle(w - 14, -70, 16, 60)
        ctx.fill()
        cap = (0.33, 0.3, 0.26)
        set_c(ctx, cap)
        ctx.move_to(-w - 16, -66)
        ctx.curve_to(-w - 10, -180, w + 30, -184, w + 40, -80)
        ctx.curve_to(w + 70, -70, w + 50, -50, w - 10, -62)
        ctx.line_to(-w - 16, -66)
        ctx.close_path()
        ctx.fill()
        set_c(ctx, dark(cap, 0.3))
        ctx.set_line_width(4)
        ctx.move_to(-w - 6, -78)
        ctx.curve_to(-20, -70, w - 20, -72, w + 50, -66)
        ctx.stroke()
    elif style == "thin_back":
        ctx.move_to(-w - 2, -40)
        ctx.curve_to(-w - 6, -120, -w + 10, -150, -w + 40, -150)
        ctx.curve_to(-w + 20, -120, -w + 10, -80, -w + 6, -40)
        ctx.close_path()
        ctx.move_to(w + 2, -40)
        ctx.curve_to(w + 6, -120, w - 10, -150, w - 40, -150)
        ctx.curve_to(w - 20, -120, w - 10, -80, w - 6, -40)
        ctx.close_path()
        ctx.fill()
        set_c(ctx, hc, 0.45)
        ctx.set_line_width(4)
        for dx in (-30, -10, 10, 30):
            ctx.move_to(dx, -146)
            ctx.curve_to(dx + 10, -152, dx + 20, -150, dx + 30, -140)
            ctx.stroke()
    elif style == "shaved":
        set_c(ctx, hc, 0.55)
        ctx.move_to(-w - 2, -50)
        ctx.curve_to(-w - 4, -150, -30, -160, 0, -158)
        ctx.curve_to(30, -160, w + 4, -150, w + 2, -50)
        ctx.curve_to(w - 4, -100, w - 20, -130, 0, -134)
        ctx.curve_to(-w + 20, -130, -w + 4, -100, -w - 2, -50)
        ctx.close_path()
        ctx.fill()
    elif style == "chignon":
        ctx.move_to(-w - 6, -20)
        ctx.curve_to(-w - 16, -160, -30, -190, 10, -188)
        ctx.curve_to(80, -186, w + 16, -150, w + 6, -20)
        ctx.curve_to(w, -80, w - 16, -110, 30, -124)
        ctx.curve_to(-10, -120, -50, -126, -w + 14, -100)
        ctx.curve_to(-w + 2, -70, -w, -50, -w - 6, -20)
        ctx.close_path()
        ctx.fill()
        set_c(ctx, hl, 0.5)
        ctx.set_line_width(4)
        ctx.move_to(-60, -164)
        ctx.curve_to(-10, -180, 50, -174, 90, -140)
        ctx.stroke()


# ------------------------------------------------------------------ torso
def torso(ctx, base, accent, shirt, kind, skin, female, slim=False):
    jacket = base
    jl = light(jacket, 0.12)
    # neck
    set_c(ctx, dark(skin, 0.12))
    ctx.rectangle(-46, 100, 92, 140)
    ctx.fill()
    set_c(ctx, dark(skin, 0.3), 0.6)  # neck shadow under chin
    ctx.move_to(-46, 120)
    ctx.curve_to(-20, 168, 20, 168, 46, 120)
    ctx.line_to(46, 100)
    ctx.line_to(-46, 100)
    ctx.close_path()
    ctx.fill()
    # body
    ctx.new_path()
    sh = 250 if not female else 215
    if slim:   # separate arms: shoulders, then a tapered waist
        ctx.move_to(-sh + 50, 730)
        ctx.curve_to(-sh + 30, 520, -sh + 6, 300, -sh + 60, 252)
        ctx.curve_to(-120, 226, -60, 214, -44, 206)
        ctx.line_to(44, 206)
        ctx.curve_to(60, 214, 120, 226, sh - 60, 252)
        ctx.curve_to(sh - 6, 300, sh - 30, 520, sh - 50, 730)
    else:
        ctx.move_to(-sh - 40, 720)
        ctx.curve_to(-sh - 34, 380, -sh, 268, -sh + 70, 248)
        ctx.curve_to(-120, 226, -60, 214, -44, 206)
        ctx.line_to(44, 206)
        ctx.curve_to(60, 214, 120, 226, sh - 70, 248)
        ctx.curve_to(sh, 268, sh + 34, 380, sh + 40, 720)
    ctx.close_path()
    set_c(ctx, jacket)
    ctx.fill()
    if kind == "suit":
        # shirt V
        set_c(ctx, shirt)
        ctx.move_to(-62, 206)
        ctx.line_to(62, 206)
        ctx.line_to(22, 470)
        ctx.line_to(-22, 470)
        ctx.close_path()
        ctx.fill()
        # tie
        set_c(ctx, accent)
        ctx.move_to(-16, 222)
        ctx.line_to(16, 222)
        ctx.line_to(10, 250)
        ctx.line_to(26, 470)
        ctx.line_to(-26, 470)
        ctx.line_to(-10, 250)
        ctx.close_path()
        ctx.fill()
        set_c(ctx, dark(accent, 0.25))
        ctx.move_to(-16, 222)
        ctx.line_to(16, 222)
        ctx.line_to(10, 250)
        ctx.line_to(-10, 250)
        ctx.close_path()
        ctx.fill()
        # collar points
        set_c(ctx, light(shirt, 0.3))
        for s in (-1, 1):
            ctx.move_to(s * 14, 210)
            ctx.line_to(s * 66, 206)
            ctx.line_to(s * 40, 258)
            ctx.close_path()
            ctx.fill()
        # lapels
        for s in (-1, 1):
            ctx.move_to(s * 66, 206)
            ctx.line_to(s * 120, 232)
            ctx.line_to(s * 92, 300)
            ctx.line_to(s * 118, 318)
            ctx.line_to(s * 26, 560)
            ctx.line_to(s * 22, 470)
            ctx.close_path()
            set_c(ctx, jl)
            ctx.fill()
            ctx.set_line_width(3)
            set_c(ctx, dark(jacket, 0.35))
            ctx.move_to(s * 66, 206)
            ctx.line_to(s * 120, 232)
            ctx.line_to(s * 92, 300)
            ctx.line_to(s * 118, 318)
            ctx.line_to(s * 26, 560)
            ctx.stroke()
    elif kind == "suit_f":
        # silk blouse in the accent colour, open V neckline, no tie
        set_c(ctx, accent)
        ctx.move_to(-78, 206)
        ctx.line_to(78, 206)
        ctx.line_to(30, 520)
        ctx.line_to(-30, 520)
        ctx.close_path()
        ctx.fill()
        set_c(ctx, dark(skin, 0.06))
        ctx.move_to(-58, 204)
        ctx.line_to(58, 204)
        ctx.line_to(0, 330)
        ctx.close_path()
        ctx.fill()
        set_c(ctx, (0.92, 0.86, 0.66))          # thin gold chain + pendant
        ctx.set_line_width(3)
        ctx.move_to(-44, 206)
        ctx.curve_to(-30, 280, 30, 280, 44, 206)
        ctx.stroke()
        ctx.arc(0, 272, 7, 0, 2 * math.pi)
        ctx.fill()
        for s_ in (-1, 1):                       # fitted blazer lapels
            ctx.move_to(s_ * 78, 206)
            ctx.line_to(s_ * 112, 236)
            ctx.line_to(s_ * 88, 290)
            ctx.line_to(s_ * 110, 306)
            ctx.line_to(s_ * 30, 560)
            ctx.line_to(s_ * 30, 520)
            ctx.close_path()
            set_c(ctx, jl)
            ctx.fill()
            ctx.set_line_width(3)
            set_c(ctx, dark(jacket, 0.35))
            ctx.move_to(s_ * 78, 206)
            ctx.line_to(s_ * 112, 236)
            ctx.line_to(s_ * 88, 290)
            ctx.line_to(s_ * 110, 306)
            ctx.line_to(s_ * 30, 560)
            ctx.stroke()
    elif kind == "blouse":
        set_c(ctx, dark(skin, 0.05))
        ctx.move_to(-92, 206)
        ctx.curve_to(-66, 330, 66, 330, 92, 206)
        ctx.close_path()
        ctx.fill()
        set_c(ctx, (0.92, 0.86, 0.66))
        ctx.set_line_width(3)
        ctx.move_to(-50, 206)
        ctx.curve_to(-36, 290, 36, 290, 50, 206)
        ctx.stroke()
        ctx.arc(0, 282, 8, 0, 2 * math.pi)
        ctx.fill()
        if accent != rgb("#0F8A5F"):          # emerald stays reserved for the ring
            set_c(ctx, accent)
            ctx.set_line_width(12)
            ctx.move_to(-sh + 60, 262)
            ctx.curve_to(-sh + 120, 244, -110, 250, -92, 210)
            ctx.stroke()
    elif kind == "cardigan":
        set_c(ctx, shirt)
        ctx.move_to(-70, 206)
        ctx.curve_to(-50, 290, 50, 290, 70, 206)
        ctx.close_path()
        ctx.fill()
        set_c(ctx, dark(jacket, 0.2))
        ctx.set_line_width(5)
        ctx.move_to(-40, 280)
        ctx.line_to(-30, 720)
        ctx.move_to(40, 280)
        ctx.line_to(30, 720)
        ctx.stroke()
        # tape measure around neck (accent)
        set_c(ctx, accent)
        ctx.set_line_width(13)
        ctx.move_to(-90, 214)
        ctx.curve_to(-70, 300, -60, 420, -54, 600)
        ctx.move_to(90, 214)
        ctx.curve_to(70, 300, 64, 420, 58, 600)
        ctx.stroke()
    elif kind == "workwear":
        set_c(ctx, shirt)
        ctx.move_to(-56, 206)
        ctx.line_to(56, 206)
        ctx.line_to(0, 300)
        ctx.close_path()
        ctx.fill()
        set_c(ctx, accent)  # hi-vis straps
        for s in (-1, 1):
            ctx.move_to(s * 110, 226)
            ctx.line_to(s * 150, 230)
            ctx.line_to(s * 110, 720)
            ctx.line_to(s * 70, 720)
            ctx.close_path()
            ctx.fill()
        set_c(ctx, (0.85, 0.85, 0.8), 0.8)
        ctx.rectangle(-160, 460, 320, 18)
        ctx.fill()
    elif kind == "hoodie":
        set_c(ctx, dark(jacket, 0.25))
        ctx.move_to(-140, 220)
        ctx.curve_to(-120, 330, 120, 330, 140, 220)
        ctx.curve_to(80, 250, -80, 250, -140, 220)
        ctx.fill()
        set_c(ctx, (0.9, 0.9, 0.85))
        ctx.set_line_width(5)
        ctx.move_to(-30, 300)
        ctx.line_to(-34, 420)
        ctx.move_to(30, 300)
        ctx.line_to(34, 420)
        ctx.stroke()
        # camera strap + tally light (accent)
        set_c(ctx, (0.08, 0.08, 0.09))
        ctx.set_line_width(14)
        ctx.move_to(-160, 240)
        ctx.line_to(120, 720)
        ctx.stroke()
        set_c(ctx, accent)
        ctx.arc(150, 400, 11, 0, 2 * math.pi)
        ctx.fill()
    # shoulder shading (form)
    if slim:
        return
    set_c(ctx, (0, 0, 0), 0.18)
    ctx.move_to(sh - 80, 250)
    ctx.curve_to(sh, 268, sh + 34, 380, sh + 40, 720)
    ctx.line_to(sh - 40, 720)
    ctx.curve_to(sh - 50, 420, sh - 60, 300, sh - 80, 250)
    ctx.fill()


# ------------------------------------------------------------------ main
def ep_part(ep):
    return 1 if ep <= 10 else (2 if ep <= 20 else 3)


def outfit(cid):
    if cid in ("planner", "reporter", "anchor", "dispatch"):
        return "suit_f"
    if cid == "clerk":
        return "blouse"
    if cid in ("officer", "auditor"):
        return "workwear"
    return {"ruth": "cardigan", "elena": "blouse", "celeste": "blouse", "frank": "workwear",
            "leo": "hoodie", "nina": "suit_f", "victor": "suit", "mark": "suit", "jason": "suit",
            "ben": "suit", "arthur": "suit", "ellis": "suit"}.get(cid, "suit")


def draw_character(ctx, cid, ep, x, y, s, st=None):
    """Draw character `cid` as they look in episode `ep`, head centre at (x,y), scale s.

    st: expr, mouth(0-1), blink(0-1), look(-1..1), light_dir(-1|1), light_col, rim(0-1),
        flip(bool), lie(0-1: left hand rises to left ear), tie_override(hex)
    """
    st = st or {}
    c = CHARS[cid]
    lk = c["look"]
    female = bool(lk.get("female"))
    face_w, jaw, chin = FACES[lk["face"]]
    skin = rgb(lk["skin"])
    hc = rgb(lk["hair"])
    if ep >= 31 and cid != "cabbie":           # twenty years on: everyone greyer (the young cabbie aside)
        hc = (0.93, 0.93, 0.92) if cid == "ruth" else mix(hc, (0.74, 0.74, 0.76), 0.45)
    iris = rgb(lk["eyes"])
    accent = rgb(st.get("tie_override") or c["accent"])
    g = goodness(cid, ep)
    base = rgb(catalog(g)["hex"])
    style = lk["hair_style"]
    stubble = lk.get("stubble", False)
    if cid == "jason":
        part = ep_part(ep)
        if part == 3 and ep < 31:
            style, stubble = "slick_back", True
        elif ep >= 31:
            stubble = True
    shirt = light(base, 0.75) if g < 50 else (0.97, 0.97, 0.96)
    if cid == "jason" and ep_part(ep) == 3 and ep < 31:
        shirt = (0.1, 0.11, 0.14)  # black shirt in the endgame
    if cid in ("victor", "mark", "nina"):
        shirt = (0.93, 0.93, 0.95)
    e = EXPR[st.get("expr", "neutral")]
    b_in, b_out, eo, mc, mw, lid = e
    mo = st.get("mouth", 0.0)
    ldir = st.get("light_dir", -1)
    lcol = st.get("light_col", (0.75, 0.85, 1.0))

    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s * (-1 if st.get("flip") else 1), s)
    if cid in ("nina", "elena"):
        lip = mix(rgb(c["accent"]), skin, 0.2)
    elif female:
        lip = mix((0.78, 0.32, 0.38), skin, 0.25)
    else:
        lip = mix((0.72, 0.38, 0.4), skin, 0.4)
    full = st.get("full", False)
    pose = st.get("pose") if full else None
    kind = outfit(cid)
    gown = st.get("gown", False)
    if pose:
        ctx.translate(0, 1612)
        ctx.rotate(pose.get("lean", 0.0))
        ctx.translate(0, -1612 + pose.get("bob", 0.0))
    if gown:                                   # wedding dress: ivory bodice, no blazer
        base, accent, kind = (0.97, 0.96, 0.93), (0.97, 0.96, 0.93), "blouse"
        set_c(ctx, (1, 1, 1), 0.35)            # veil behind the head
        ctx.move_to(-60, -190)
        ctx.curve_to(-260, 0, -300, 500, -330, 1000)
        ctx.line_to(330, 1000)
        ctx.curve_to(300, 500, 260, 0, 60, -190)
        ctx.close_path()
        ctx.fill()
    sh = 250 if not female else 215
    if pose and gown:
        draw_gown(ctx, pose)
    elif pose and pose.get("seated"):
        draw_wheelchair(ctx, base, skin, kind)
        ctx.translate(0, SEAT_DROP)
    elif pose:
        draw_legs(ctx, base, skin, kind, female, pose)
    elif full and gown:
        set_c(ctx, (0, 0, 0), 0.3)
        ctx.save()
        ctx.translate(0, 1612)
        ctx.scale(1, 0.16)
        ctx.arc(0, 0, 330, 0, 2 * math.pi)
        ctx.restore()
        ctx.fill()
        set_c(ctx, (0.95, 0.94, 0.9))
        ctx.move_to(-190, 800)
        ctx.line_to(190, 800)
        ctx.curve_to(240, 1100, 300, 1450, 320, 1614)
        ctx.line_to(-320, 1614)
        ctx.curve_to(-300, 1450, -240, 1100, -190, 800)
        ctx.close_path()
        ctx.fill()
        set_c(ctx, (0.8, 0.78, 0.74), 0.6)
        ctx.set_line_width(3)
        for k in (-2, -1, 0, 1, 2):
            ctx.move_to(k * 50, 860)
            ctx.line_to(k * 120, 1600)
            ctx.stroke()
    elif full:
        lower_body(ctx, base, skin, kind, female, cid)
    ctx.save()
    if pose:
        _head_xf(ctx, pose)
    hair_back(ctx, style, hc, face_w)
    ctx.restore()
    if full:
        jacket_hem(ctx, base, skin, kind, female, sh, st.get("lie", 0.0), face_w, slim=bool(pose))
    torso(ctx, base, accent, shirt, kind, skin, female, slim=bool(pose))
    cuff = shirt if kind in ("suit", "suit_f") else dark(base, 0.2)
    if pose:
        hi = {sg: pose["hands"][sg][1] < 230 for sg in (-1, 1)}
        for sg in (-1, 1):
            if not hi[sg]:
                draw_arm(ctx, sg, sh, (sg * pose["hands"][sg][0], pose["hands"][sg][1]), dark(base, 0.12), skin, cuff,
                         pose.get("shoulder_dy", 0.0), "out" if sg in pose.get("phone_out", ()) else sg in pose.get("phone", ()), sg in pose.get("open", ()))
    elif full:
        arms(ctx, base, skin, sh, st.get("lie", 0.0))
    if lk.get("pearls"):
        set_c(ctx, (0.95, 0.93, 0.88))
        for i in range(-6, 7):
            a = i / 6.0
            ctx.arc(a * 70, 214 + 26 * (1 - a * a), 7, 0, 2 * math.pi)
            ctx.fill()
    ctx.save()
    if pose:
        _head_xf(ctx, pose)
    # ears
    for sgn in (-1, 1):
        set_c(ctx, dark(skin, 0.08))
        ctx.save()
        ctx.translate(sgn * (face_w - 2), 4)
        ctx.scale(1, 1.7)
        ctx.arc(0, 0, 20, 0, 2 * math.pi)
        ctx.restore()
        ctx.fill()
        if lk.get("earrings"):
            set_c(ctx, rgb(c["accent"]) if cid != "celeste" else (0.9, 0.86, 0.7))
            ctx.arc(sgn * (face_w - 2), 46, 7, 0, 2 * math.pi)
            ctx.fill()
    # head
    head_path(ctx, face_w, jaw, chin)
    set_c(ctx, skin)
    ctx.fill_preserve()
    ctx.save()
    ctx.clip()
    # shadow side of face
    sc = dark(skin, 0.3)
    gr = cairo.LinearGradient(-ldir * 0, 0, -ldir * 60, 0)
    gr.add_color_stop_rgba(0, sc[0], sc[1], sc[2], 0.0)
    gr.add_color_stop_rgba(1, sc[0], sc[1], sc[2], 0.5)
    ctx.set_source(gr)
    ctx.move_to(-ldir * 10, -200)
    ctx.curve_to(-ldir * 40, -40, -ldir * 30, 80, -ldir * 6, 200)
    ctx.line_to(-ldir * 300, 200)
    ctx.line_to(-ldir * 300, -200)
    ctx.close_path()
    ctx.fill()
    # cheek warmth
    set_c(ctx, (0.85, 0.4, 0.38), 0.12)
    for sgn in (-1, 1):
        ctx.arc(sgn * 58, 46, 26, 0, 2 * math.pi)
        ctx.fill()
    if stubble or lk.get("beard"):
        bd = lk.get("beard")
        set_c(ctx, mix(hc, skin, 0.35) if bd else (0.2, 0.15, 0.13), 0.62 if bd else 0.16)
        ctx.move_to(-face_w, 20)
        ctx.curve_to(-face_w * 0.8, 120 if lk.get("beard") else 100, -40, 168 if lk.get("beard") else 146, 0, 170 if lk.get("beard") else 146)
        ctx.curve_to(40, 168 if lk.get("beard") else 146, face_w * 0.8, 120 if lk.get("beard") else 100, face_w, 20)
        ctx.curve_to(face_w * 0.6, 70, 40, 62, 0, 64)
        ctx.curve_to(-40, 62, -face_w * 0.6, 70, -face_w, 20)
        ctx.close_path()
        ctx.fill()
    ctx.restore()
    # rim light on lit edge
    rim = st.get("rim", 0.6)
    if rim > 0:
        ctx.save()
        head_path(ctx, face_w, jaw, chin)
        ctx.clip()
        head_path(ctx, face_w, jaw, chin)
        ctx.translate(-ldir * 7, 0)
        ctx.set_line_width(14)
        set_c(ctx, lcol, rim * 0.55)
        ctx.restore()
        ctx.save()
        head_path(ctx, face_w, jaw, chin)
        ctx.clip()
        ctx.translate(-ldir * 9, 0)
        head_path(ctx, face_w, jaw, chin)
        ctx.set_operator(cairo.OPERATOR_OVER)
        ctx.restore()
        ctx.save()
        ctx.new_path()
        head_path(ctx, face_w, jaw, chin)
        ctx.set_line_width(7)
        set_c(ctx, lcol, rim * 0.7)
        ctx.clip_preserve()
        ctx.stroke()
        ctx.restore()
    # face features
    bcol = dark(hc, 0.25) if style not in ("shaved",) else (0.12, 0.09, 0.08)
    if cid in ("ruth", "celeste", "victor", "arthur", "frank"):
        bcol = mix(hc, (0.3, 0.28, 0.27), 0.5)
    look = st.get("look", 0.0)
    blink = st.get("blink", 0.0)
    for sgn in (-1, 1):
        brow(ctx, sgn * 44, -44, sgn, b_in, b_out, bcol, 9 if not female else 6)
        eye(ctx, sgn * 44, -6, iris, eo, lid, look, blink, female)
    # nose
    ctx.set_line_width(4.5)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    set_c(ctx, dark(skin, 0.35))
    ctx.move_to(ldir * 4, 0)
    ctx.curve_to(-ldir * 6, 26, -ldir * 18, 44, -ldir * 6, 52)
    ctx.stroke()
    set_c(ctx, dark(skin, 0.4), 0.6)
    ctx.arc(-12, 52, 4.5, 0, 2 * math.pi)
    ctx.arc(12, 52, 4.5, 0, 2 * math.pi)
    ctx.fill()
    # moustache for bearded
    if lk.get("beard"):
        set_c(ctx, dark(hc, 0.05))
        ctx.move_to(-40, 80)
        ctx.curve_to(-30, 62, 30, 62, 40, 80)
        ctx.curve_to(20, 72, -20, 72, -40, 80)
        ctx.fill()
    mouth(ctx, 86, mc, mw, mo, skin, female, lip)
    if lk.get("glasses"):
        ctx.set_line_width(4.5)
        set_c(ctx, (0.12, 0.12, 0.14))
        for sgn in (-1, 1):
            ctx.rectangle(sgn * 44 - 32, -26, 64, 40)
        ctx.move_to(-12, -14)
        ctx.line_to(12, -14)
        ctx.stroke()
        set_c(ctx, (1, 1, 1), 0.12)
        for sgn in (-1, 1):
            ctx.move_to(sgn * 44 - 24, -22)
            ctx.line_to(sgn * 44 - 4, -22)
            ctx.line_to(sgn * 44 - 20, 10)
            ctx.close_path()
            ctx.fill()
    hair_front(ctx, style, hc, face_w, 0)
    ctx.restore()
    if pose:
        for sg in (-1, 1):
            if hi[sg]:
                draw_arm(ctx, sg, sh, (sg * pose["hands"][sg][0], pose["hands"][sg][1]), dark(base, 0.12), skin, cuff,
                         pose.get("shoulder_dy", 0.0), "out" if sg in pose.get("phone_out", ()) else sg in pose.get("phone", ()), sg in pose.get("open", ()))
        ctx.restore()
        return
    # the tell: left hand up to left ear (character's left = viewer's right)
    lie = st.get("lie", 0.0)
    if lie > 0.01:
        hy = 720 - (720 - 30) * lie
        hx = face_w + 34
        set_c(ctx, base if not full else dark(base, 0.12))
        ctx.set_line_width(70 if not full else 92)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        if full:
            hy = 920 - (920 - 30) * lie
            ex_, ey_ = sh + 40 + 30 * lie, 620 - 150 * lie
            ctx.move_to(sh - 10, 300)
            ctx.line_to(ex_, ey_)
            ctx.line_to(hx + 40 + (sh - hx) * (1 - lie), hy + 90)
        else:
            ctx.move_to(hx + 140, 760)
            ctx.line_to(hx + 40, hy + 120)
        ctx.stroke()
        set_c(ctx, skin)
        ctx.save()
        hxx = hx + 12 if not full else hx + 12 + (sh + 4 - hx) * (1 - lie)
        ctx.translate(hxx, hy)
        ctx.rotate(-0.25)
        ctx.scale(1, 1.35)
        ctx.arc(0, 0, 34, 0, 2 * math.pi)
        ctx.restore()
        ctx.fill()
        set_c(ctx, dark(skin, 0.3))
        ctx.set_line_width(3)
        for k in range(3):
            ctx.move_to(hx - 6 + k * 10, hy - 30)
            ctx.line_to(hx - 10 + k * 10, hy + 10)
            ctx.stroke()
    ctx.restore()


def draw_hand_ring(ctx, x, y, s, ring=True, skin="#EFCDB4", sleeve="#4C6789", angle=0.0):
    """Close-up of an elegant hand (the envelope owner's). Emerald ring = series motif."""
    sk = rgb(skin)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(angle)
    ctx.scale(s, s)
    set_c(ctx, rgb(sleeve))
    ctx.rectangle(-170, 90, 200, 300)
    ctx.fill()
    set_c(ctx, sk)
    ctx.move_to(-150, 120)
    ctx.curve_to(-160, 20, -100, -30, -20, -30)
    ctx.line_to(170, -40)
    ctx.curve_to(195, -38, 195, -10, 170, -8)
    ctx.line_to(60, 0)
    ctx.line_to(180, 10)
    ctx.curve_to(205, 12, 205, 42, 180, 44)
    ctx.line_to(60, 40)
    ctx.line_to(165, 56)
    ctx.curve_to(188, 60, 186, 88, 162, 86)
    ctx.line_to(40, 80)
    ctx.curve_to(0, 120, -60, 140, -150, 120)
    ctx.close_path()
    ctx.fill()
    set_c(ctx, dark(sk, 0.25))
    ctx.set_line_width(3)
    for yy in (2, 42, 80):
        ctx.move_to(60, yy)
        ctx.line_to(110, yy + 2)
        ctx.stroke()
    if ring:
        em = rgb("#0F8A5F")
        set_c(ctx, (0.85, 0.75, 0.45))
        ctx.rectangle(92, -42, 14, 46)
        ctx.fill()
        set_c(ctx, em)
        ctx.move_to(99, -66)
        ctx.line_to(122, -46)
        ctx.line_to(99, -26)
        ctx.line_to(76, -46)
        ctx.close_path()
        ctx.fill()
        set_c(ctx, light(em, 0.6), 0.9)
        ctx.move_to(99, -60)
        ctx.line_to(110, -48)
        ctx.line_to(99, -44)
        ctx.close_path()
        ctx.fill()
    ctx.restore()


# ------------------------------------------------------------------ full body (wide shots)
def lower_body(ctx, base, skin, kind, female, cid):
    """Legs, skirt/trousers and shoes for full-body shots (figure units, head centre = 0)."""
    trous = dark(base, 0.18) if kind in ("suit", "suit_f") else (0.16, 0.18, 0.24)
    if kind == "cardigan":
        trous = (0.22, 0.2, 0.22)
    shoe = (0.07, 0.07, 0.08)
    # ground shadow
    set_c(ctx, (0, 0, 0), 0.32)
    ctx.save()
    ctx.translate(0, 1612)
    ctx.scale(1, 0.16)
    ctx.arc(0, 0, 260, 0, 2 * math.pi)
    ctx.restore()
    ctx.fill()
    if female and kind != "workwear":
        long_ = kind == "cardigan"
        hem = 1330 if long_ else 1190
        leg = mix(skin, (0.12, 0.1, 0.1), 0.55) if kind == "suit_f" else dark(skin, 0.06)
        for sg in (-1, 1):
            set_c(ctx, leg)
            ctx.move_to(sg * 30, 1100)
            ctx.line_to(sg * 128, 1100)
            ctx.line_to(sg * 104, 1560)
            ctx.line_to(sg * 56, 1560)
            ctx.close_path()
            ctx.fill()
            set_c(ctx, shoe)                     # low heels
            ctx.move_to(sg * 50, 1556)
            ctx.line_to(sg * 112, 1556)
            ctx.curve_to(sg * 130, 1580, sg * 126, 1600, sg * 106, 1604)
            ctx.line_to(sg * 54, 1604)
            ctx.close_path()
            ctx.fill()
            ctx.rectangle(sg * 60 - 6, 1600, 12, 14)
            ctx.fill()
        set_c(ctx, trous if kind != "blouse" else dark(base, 0.1))
        ctx.move_to(-205, 820)
        ctx.line_to(205, 820)
        ctx.line_to(196 if long_ else 178, hem)
        ctx.line_to(-196 if long_ else -178, hem)
        ctx.close_path()
        ctx.fill()
        set_c(ctx, (0, 0, 0), 0.25)
        ctx.rectangle(-4, hem - 120, 8, 120)     # back slit
        ctx.fill()
    else:
        for sg in (-1, 1):
            set_c(ctx, trous)
            ctx.move_to(sg * 6, 860)
            ctx.line_to(sg * 196, 860)
            ctx.line_to(sg * 160, 1570)
            ctx.line_to(sg * 44, 1570)
            ctx.close_path()
            ctx.fill()
            set_c(ctx, dark(trous, 0.35), 0.7)    # crease
            ctx.set_line_width(4)
            ctx.move_to(sg * 104, 900)
            ctx.line_to(sg * 102, 1560)
            ctx.stroke()
            set_c(ctx, shoe)
            ctx.move_to(sg * 36, 1560)
            ctx.line_to(sg * 168, 1560)
            ctx.curve_to(sg * 196, 1572, sg * 200, 1606, sg * 176, 1610)
            ctx.line_to(sg * 36, 1610)
            ctx.close_path()
            ctx.fill()


def jacket_hem(ctx, base, skin, kind, female, sh, lie, face_w, slim=False):
    """Continue the torso below the bust line and hang the arms (full-body shots)."""
    jacket = base
    w0 = sh + 40 if not slim else sh - 48
    hem = 880 if not female else 840
    set_c(ctx, jacket)
    ctx.move_to(-w0, 700)
    ctx.line_to(w0, 700)
    hw = 210 if not slim else (196 if not female else 200)
    ctx.curve_to(w0 - (30 if not slim else 0), 780, hw + 6, hem - 40, hw, hem)
    ctx.line_to(-hw, hem)
    ctx.curve_to(-hw - 6, hem - 40, -w0 + (30 if not slim else 0), 780, -w0, 700)
    ctx.close_path()
    ctx.fill()
    if kind in ("suit", "suit_f"):
        set_c(ctx, dark(jacket, 0.35))
        ctx.set_line_width(3)
        ctx.move_to(0, 560)
        ctx.line_to(0, hem)
        ctx.stroke()
        set_c(ctx, dark(jacket, 0.4))
        for yy in (620, 720):
            ctx.arc(14, yy, 7, 0, 2 * math.pi)
            ctx.fill()
    elif kind == "workwear":
        set_c(ctx, (0.85, 0.85, 0.8), 0.8)
        ctx.rectangle(-200, 760, 400, 18)
        ctx.fill()


def arms(ctx, base, skin, sh, lie):
    sides = [-1] if lie > 0.01 else [-1, 1]
    for sg in sides:
        set_c(ctx, dark(base, 0.12))
        ctx.set_line_width(92)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(sg * (sh - 10), 300)
        ctx.curve_to(sg * (sh + 30), 520, sg * (sh + 34), 700, sg * (sh + 18), 860)
        ctx.stroke()
        set_c(ctx, (0, 0, 0), 0.2)
        ctx.set_line_width(4)
        ctx.move_to(sg * (sh - 30), 420)
        ctx.curve_to(sg * (sh - 14), 600, sg * (sh - 12), 760, sg * (sh - 22), 860)
        ctx.stroke()
        set_c(ctx, skin)
        ctx.save()
        ctx.translate(sg * (sh + 16), 920)
        ctx.scale(1, 1.3)
        ctx.arc(0, 0, 40, 0, 2 * math.pi)
        ctx.restore()
        ctx.fill()


# ------------------------------------------------------------------ articulated rig (animated wide shots)
def ik(sx, sy, tx, ty, l1, l2, side, down=0.0):
    """Two-bone IK. Returns (elbow, hand). The elbow bends toward `side` (x sign)."""
    dx, dy = tx - sx, ty - sy
    d = math.hypot(dx, dy)
    d = max(abs(l1 - l2) + 1, min(l1 + l2 - 0.5, d))
    a = math.atan2(dy, dx)
    b = math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    best = None
    for sg in (1, -1):
        ex, ey = sx + l1 * math.cos(a + sg * b), sy + l1 * math.sin(a + sg * b)
        score = ex * side + down * ey
        if best is None or score > best[0]:
            best = (score, ex, ey)
    _, ex, ey = best
    hx, hy = sx + (l1 + l2) * 0 + (ex - sx), 0
    # hand = elbow + l2 along (target - elbow)
    vx, vy = tx - ex, ty - ey
    n = math.hypot(vx, vy) or 1
    return (ex, ey), (ex + vx / n * l2, ey + vy / n * l2)


def draw_arm(ctx, side, sh, target, sleeve, skin, cuff, shoulder_dy=0.0, phone=False, open_=False):
    sx, sy = side * (sh - 30), 292 + shoulder_dy
    (ex, ey), (hx, hy) = ik(sx, sy, target[0], target[1], 322, 306, side, 0.8)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    set_c(ctx, sleeve)
    ctx.set_line_width(94)
    ctx.move_to(sx, sy)
    ctx.line_to(ex, ey)
    ctx.stroke()
    ctx.set_line_width(82)
    ctx.move_to(ex, ey)
    ctx.line_to(hx - (hx - ex) * 0.12, hy - (hy - ey) * 0.12)
    ctx.stroke()
    set_c(ctx, (0, 0, 0), 0.18)                      # elbow crease
    ctx.arc(ex, ey, 18, 0, 2 * math.pi)
    ctx.fill()
    ang = math.atan2(hy - ey, hx - ex)
    # cuff
    set_c(ctx, cuff)
    ctx.set_line_width(84)
    ctx.set_line_cap(cairo.LINE_CAP_BUTT)
    cx_, cy_ = hx - math.cos(ang) * 44, hy - math.sin(ang) * 44
    ctx.move_to(cx_ - math.cos(ang) * 8, cy_ - math.sin(ang) * 8)
    ctx.line_to(cx_ + math.cos(ang) * 6, cy_ + math.sin(ang) * 6)
    ctx.stroke()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if phone == "out":                               # phone held out, screen to camera: incoming call
        ctx.save()
        ctx.translate(hx, hy - 95)
        ctx.rotate(-side * 0.06)
        rr = 18
        ctx.new_path()
        ctx.arc(-62 + rr, -120 + rr, rr, math.pi, 1.5 * math.pi)
        ctx.arc(62 - rr, -120 + rr, rr, 1.5 * math.pi, 2 * math.pi)
        ctx.arc(62 - rr, 120 - rr, rr, 0, 0.5 * math.pi)
        ctx.arc(-62 + rr, 120 - rr, rr, 0.5 * math.pi, math.pi)
        ctx.close_path()
        set_c(ctx, (0.05, 0.05, 0.06))
        ctx.fill()
        set_c(ctx, (0.1, 0.13, 0.2))
        ctx.rectangle(-54, -110, 108, 220)
        ctx.fill()
        ctx.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(30)
        e = ctx.text_extents("MUM")
        set_c(ctx, (1, 1, 1))
        ctx.move_to(-e.x_advance / 2, -50)
        ctx.show_text("MUM")
        for bx, col in ((-28, (0.85, 0.2, 0.2)), (28, (0.2, 0.75, 0.35))):
            set_c(ctx, col)
            ctx.arc(bx, 72, 16, 0, 2 * math.pi)
            ctx.fill()
        ctx.restore()
        phone = False
    # hand
    ctx.save()
    ctx.translate(hx, hy)
    ctx.rotate(ang - math.pi / 2)
    set_c(ctx, skin)
    ctx.save()
    ctx.scale(1, 1.25 if not open_ else 1.4)
    ctx.arc(0, 4, 38, 0, 2 * math.pi)
    ctx.restore()
    ctx.fill()
    set_c(ctx, dark(skin, 0.12))                     # thumb
    ctx.save()
    ctx.translate(-side * 30, -6)
    ctx.rotate(side * (0.9 if open_ else 0.4))
    ctx.scale(1, 1.9)
    ctx.arc(0, 0, 12, 0, 2 * math.pi)
    ctx.restore()
    ctx.fill()
    if open_:
        set_c(ctx, dark(skin, 0.25), 0.7)
        ctx.set_line_width(3)
        for k in (-1, 0, 1):
            ctx.move_to(k * 13, 30)
            ctx.line_to(k * 15, 56)
            ctx.stroke()
    if phone:
        set_c(ctx, (0.06, 0.06, 0.07))
        ctx.rectangle(-26, -30, 52, 96)
        ctx.fill()
        set_c(ctx, (0.35, 0.5, 0.75), 0.8)
        ctx.rectangle(-20, -24, 40, 80)
        ctx.fill()
    ctx.restore()


def draw_legs(ctx, base, skin, kind, female, pose):
    trous = dark(base, 0.18) if kind in ("suit", "suit_f") else (0.16, 0.18, 0.24)
    if kind == "cardigan":
        trous = (0.22, 0.2, 0.22)
    shoe = (0.07, 0.07, 0.08)
    wd = pose.get("walk_dir", 0)
    feet = pose.get("feet", {})
    set_c(ctx, (0, 0, 0), 0.32)
    ctx.save()
    ctx.translate(0, 1612)
    ctx.scale(1, 0.16)
    ctx.arc(0, 0, 260, 0, 2 * math.pi)
    ctx.restore()
    ctx.fill()
    skirt = female and kind != "workwear"
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    hipx = 70 if skirt else 92
    order = (-1, 1) if wd <= 0 else (1, -1)
    if wd:
        order = sorted((-1, 1), key=lambda sg: feet.get(sg, (0, 1590))[1])   # lifted (swing) leg behind
    for sg in order:
        fx, fy = feet.get(sg, (sg * (hipx + 10), 1588))
        hx, hy = sg * hipx, 905
        bend = wd if wd else sg
        (kx, ky), (ax, ay) = ik(hx, hy, fx, fy, 345, 330, bend)
        if skirt:
            leg = mix(skin, (0.12, 0.1, 0.1), 0.55) if kind == "suit_f" else dark(skin, 0.06)
            set_c(ctx, leg)
            ctx.set_line_width(74)
            ctx.move_to(hx, hy)
            ctx.line_to(kx, ky)
            ctx.stroke()
            ctx.set_line_width(56)
            ctx.move_to(kx, ky)
            ctx.line_to(ax, ay - 10)
            ctx.stroke()
            set_c(ctx, shoe)
            ctx.save()
            ctx.translate(ax + (wd * 18 if wd else sg * 6), ay + 8)
            ctx.scale(1.5 if wd else 1.0, 0.55)
            ctx.arc(0, 0, 34, 0, 2 * math.pi)
            ctx.restore()
            ctx.fill()
            ctx.rectangle(ax - wd * 24 - 5, ay + 6, 10, 18)
            ctx.fill()
        else:
            set_c(ctx, trous)
            ctx.set_line_width(160)
            ctx.move_to(hx, hy)
            ctx.line_to(kx, ky)
            ctx.stroke()
            ctx.set_line_width(132)
            ctx.move_to(kx, ky)
            ctx.line_to(ax, ay - 30)
            ctx.stroke()
            set_c(ctx, shoe)
            ctx.save()
            ctx.translate(ax + (wd * 34 if wd else sg * 12), ay + 8)
            ctx.scale(1.45 if wd else 1.05, 0.42)
            ctx.arc(0, 0, 72, 0, 2 * math.pi)
            ctx.restore()
            ctx.fill()
    if skirt:
        long_ = kind == "cardigan"
        hem = 1330 if long_ else 1190
        sw = pose.get("hem_sway", 0.0)
        set_c(ctx, trous if kind != "blouse" else dark(base, 0.1))
        hw = 196 if long_ else 178
        ctx.move_to(-205, 820)
        ctx.line_to(205, 820)
        ctx.line_to(hw + sw, hem)
        ctx.line_to(-hw + sw, hem)
        ctx.close_path()
        ctx.fill()
        set_c(ctx, (0, 0, 0), 0.25)
        ctx.rectangle(-4 + sw * 0.6, hem - 120, 8, 120)
        ctx.fill()
    else:
        set_c(ctx, trous)                                # pelvis
        ctx.rectangle(-190, 850, 380, 110)
        ctx.fill()


def draw_gown(ctx, pose):
    sw = pose.get("hem_sway", 0.0)
    set_c(ctx, (0, 0, 0), 0.3)
    ctx.save()
    ctx.translate(sw * 0.5, 1612)
    ctx.scale(1, 0.16)
    ctx.arc(0, 0, 330, 0, 2 * math.pi)
    ctx.restore()
    ctx.fill()
    set_c(ctx, (0.95, 0.94, 0.9))
    ctx.move_to(-190, 800)
    ctx.line_to(190, 800)
    ctx.curve_to(240, 1100, 300 + sw, 1450, 320 + sw, 1614)
    ctx.line_to(-320 + sw, 1614)
    ctx.curve_to(-300 + sw, 1450, -240, 1100, -190, 800)
    ctx.close_path()
    ctx.fill()
    set_c(ctx, (0.8, 0.78, 0.74), 0.6)
    ctx.set_line_width(3)
    for k in (-2, -1, 0, 1, 2):
        ctx.move_to(k * 50, 860)
        ctx.line_to(k * 120 + sw, 1600)
        ctx.stroke()


def _head_xf(ctx, pose):
    ctx.translate(pose.get("head_dx", 0.0), pose.get("head_dy", 0.0))
    ctx.translate(0, 150)
    ctx.rotate(pose.get("tilt", 0.0))
    ctx.translate(0, -150)


SEAT_DROP = 250   # a seated figure's upper body sits this much lower


def draw_wheelchair(ctx, base, skin, kind):
    """Front view: wheels edge-on at the sides, tartan blanket over the lap, shins and shoes below."""
    metal, tyre = (0.62, 0.64, 0.68), (0.08, 0.08, 0.09)
    set_c(ctx, (0, 0, 0), 0.32)
    ctx.save()
    ctx.translate(0, 1612)
    ctx.scale(1, 0.16)
    ctx.arc(0, 0, 380, 0, 2 * math.pi)
    ctx.restore()
    ctx.fill()
    for sg in (-1, 1):
        # push handle and back post, rising behind the shoulder
        set_c(ctx, metal)
        ctx.rectangle(sg * 205 - 9, 520, 18, 640)
        ctx.fill()
        set_c(ctx, tyre)
        ctx.save()
        ctx.translate(sg * 205, 520)
        ctx.rotate(sg * 0.25)
        ctx.rectangle(-14, -40, 28, 60)
        ctx.restore()
        ctx.fill()
        # big wheel, seen edge-on
        set_c(ctx, tyre)
        ctx.save()
        ctx.translate(sg * 300, 1260)
        ctx.scale(0.16, 1)
        ctx.arc(0, 0, 320, 0, 2 * math.pi)
        ctx.restore()
        ctx.fill()
        set_c(ctx, metal)
        ctx.save()
        ctx.translate(sg * 288, 1260)
        ctx.scale(0.1, 1)
        ctx.arc(0, 0, 280, 0, 2 * math.pi)
        ctx.restore()
        ctx.set_line_width(6)
        ctx.stroke()
        # armrest and front frame down to the castor
        set_c(ctx, (0.15, 0.15, 0.17))
        ctx.rectangle(sg * 330 - (60 if sg > 0 else 0), 1080, 60, 26)
        ctx.fill()
        set_c(ctx, metal)
        ctx.rectangle(sg * 240 - 7, 1100, 14, 470)
        ctx.fill()
        set_c(ctx, tyre)
        ctx.arc(sg * 240, 1578, 26, 0, 2 * math.pi)
        ctx.fill()
    # seat
    set_c(ctx, (0.12, 0.12, 0.14))
    ctx.rectangle(-250, 1150, 500, 40)
    ctx.fill()
    # shins and shoes under the blanket
    trous = dark(base, 0.18) if kind in ("suit", "suit_f") else (0.16, 0.18, 0.24)
    for sg in (-1, 1):
        set_c(ctx, trous)
        ctx.rectangle(sg * 75 - 48, 1380, 96, 190)
        ctx.fill()
        set_c(ctx, (0.07, 0.07, 0.08))
        ctx.save()
        ctx.translate(sg * 78, 1590)
        ctx.scale(1, 0.45)
        ctx.arc(0, 0, 62, 0, 2 * math.pi)
        ctx.restore()
        ctx.fill()
    set_c(ctx, metal)
    ctx.rectangle(-180, 1608, 360, 12)
    ctx.fill()
    # tartan blanket over the knees
    ctx.save()
    ctx.move_to(-235, 1060)
    ctx.line_to(235, 1060)
    ctx.curve_to(250, 1200, 255, 1330, 240, 1420)
    ctx.curve_to(80, 1445, -80, 1445, -240, 1420)
    ctx.curve_to(-255, 1330, -250, 1200, -235, 1060)
    ctx.close_path()
    set_c(ctx, (0.36, 0.2, 0.2))
    ctx.fill_preserve()
    ctx.clip()
    for i in range(-6, 7):
        set_c(ctx, (0.18, 0.24, 0.2), 0.55)
        ctx.rectangle(i * 70 - 14, 1040, 28, 420)
        ctx.fill()
    for j in range(7):
        set_c(ctx, (0.18, 0.24, 0.2), 0.45)
        ctx.rectangle(-260, 1070 + j * 60, 520, 22)
        ctx.fill()
        set_c(ctx, (0.85, 0.75, 0.45), 0.35)
        ctx.rectangle(-260, 1098 + j * 60, 520, 4)
        ctx.fill()
    ctx.restore()
