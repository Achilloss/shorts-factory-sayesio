"""Blocky toy-figure characters (original design, 'Roblox-like' feel, no official assets).

Same bible as draw.py: shirt/jacket colour = morality catalog of that episode,
accent = identity colour, emerald is reserved. Every block is drawn with a darker
side extrusion so figures read as little 3D toys.

Local coordinates: head centre (0,0). Head 200x190, torso y 105..385, legs to ~665.
"""
import math
import cairo
from draw import CHARS, rgb, mix, dark, light, catalog, goodness, set_c, ep_part

DEPTH = (16, -11)   # extrusion offset (to the upper right)

EXPR = {
    #          brow_in brow_out eye_h  mouth_curve
    "neutral": (0, 0, 1.0, 0.1),
    "smile":   (-2, 2, 0.9, 0.8),
    "grin":    (-4, 4, 0.8, 1.0),
    "smirk":   (4, -4, 0.75, 0.45),
    "sad":     (-12, 8, 0.85, -0.6),
    "cry":     (-14, 10, 0.75, -0.8),
    "angry":   (12, -6, 0.9, -0.5),
    "shock":   (-12, -10, 1.3, -0.1),
    "worry":   (-9, 4, 1.05, -0.3),
    "cold":    (6, -2, 0.6, -0.05),
    "tender":  (-6, 3, 0.85, 0.45),
    "fear":    (-13, -4, 1.25, -0.4),
}


def rrect(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def block(ctx, x, y, w, h, col, r=14, depth=True, outline=True):
    """A toy block: dark extrusion behind, flat front face, thin outline, soft top highlight."""
    if depth:
        set_c(ctx, dark(col, 0.38))
        rrect(ctx, x + DEPTH[0], y + DEPTH[1], w, h, r)
        ctx.fill()
    set_c(ctx, col)
    rrect(ctx, x, y, w, h, r)
    ctx.fill_preserve()
    if outline:
        set_c(ctx, dark(col, 0.55), 0.9)
        ctx.set_line_width(3)
        ctx.stroke()
    else:
        ctx.new_path()
    g = cairo.LinearGradient(0, y, 0, y + h)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.16)
    g.add_color_stop_rgba(0.45, 1, 1, 1, 0.0)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.14)
    ctx.set_source(g)
    rrect(ctx, x, y, w, h, r)
    ctx.fill()


OUTFIT = {"ruth": "cardigan", "elena": "blouse", "celeste": "blouse", "frank": "workwear",
          "leo": "hoodie"}


# ------------------------------------------------------------------ hair / hats
def hair_back(ctx, style, hc):
    if style == "long_wavy":
        block(ctx, -122, -40, 244, 330, hc, r=30)
    elif style in ("bob", "sleek_bob"):
        block(ctx, -118, -60, 236, 150, hc, r=24)
    elif style == "chignon":
        block(ctx, 30, -168, 70, 64, hc, r=30)


def hair_front(ctx, style, hc):
    hl = light(hc, 0.2)
    if style == "side_part":
        block(ctx, -108, -116, 216, 54, hc, r=20)
        block(ctx, -108, -80, 26, 70, hc, r=8, depth=False)
        block(ctx, 82, -80, 26, 70, hc, r=8, depth=False)
        block(ctx, -40, -84, 120, 30, hc, r=12, depth=False)     # swept fringe
        set_c(ctx, hl, 0.6)
        rrect(ctx, -70, -106, 90, 8, 4)
        ctx.fill()
    elif style == "slick_back":
        block(ctx, -106, -112, 212, 42, hc, r=18)
        block(ctx, -106, -84, 20, 64, hc, r=8, depth=False)
        block(ctx, 86, -84, 20, 64, hc, r=8, depth=False)
        set_c(ctx, hl, 0.55)
        for dx in (-50, -10, 30):
            rrect(ctx, dx, -104, 34, 6, 3)
            ctx.fill()
    elif style == "receding":
        block(ctx, -108, -100, 40, 90, hc, r=12)
        block(ctx, 68, -100, 40, 90, hc, r=12)
        block(ctx, -70, -110, 140, 18, hc, r=9, depth=False)
    elif style == "swept":
        block(ctx, -108, -128, 216, 66, hc, r=26)
        block(ctx, -20, -146, 120, 46, hc, r=22)
        block(ctx, -108, -80, 22, 60, hc, r=8, depth=False)
        block(ctx, 86, -80, 22, 60, hc, r=8, depth=False)
        set_c(ctx, hl, 0.6)
        rrect(ctx, 0, -138, 80, 8, 4)
        ctx.fill()
    elif style in ("bob", "sleek_bob"):
        block(ctx, -114, -118, 228, 60, hc, r=24)
        block(ctx, -118, -80, 34, 168, hc, r=12, depth=False)
        block(ctx, 84, -80, 34, 168, hc, r=12, depth=False)
        if style == "bob":
            block(ctx, -80, -78, 110, 26, hc, r=12, depth=False)
    elif style == "long_wavy":
        block(ctx, -114, -120, 228, 62, hc, r=26)
        block(ctx, -120, -80, 32, 200, hc, r=14, depth=False)
        block(ctx, 88, -80, 32, 200, hc, r=14, depth=False)
        block(ctx, 0, -84, 90, 28, hc, r=12, depth=False)
    elif style == "beanie":
        cap = (0.2, 0.22, 0.24)
        block(ctx, -110, -132, 220, 70, cap, r=28)
        block(ctx, -114, -76, 228, 30, light(cap, 0.1), r=10)
        block(ctx, -108, -48, 20, 48, hc, r=6, depth=False)
        block(ctx, 88, -48, 20, 48, hc, r=6, depth=False)
    elif style == "flat_cap":
        cap = (0.34, 0.3, 0.26)
        block(ctx, -106, -60, 18, 60, hc, r=6, depth=False)
        block(ctx, 88, -60, 18, 60, hc, r=6, depth=False)
        block(ctx, -112, -124, 224, 58, cap, r=22)
        block(ctx, -40, -78, 180, 20, dark(cap, 0.15), r=10)
    elif style == "thin_back":
        block(ctx, -108, -70, 26, 74, hc, r=8)
        block(ctx, 82, -70, 26, 74, hc, r=8)
    elif style == "shaved":
        set_c(ctx, hc, 0.5)
        rrect(ctx, -100, -95, 200, 30, 16)
        ctx.fill()
    elif style == "chignon":
        block(ctx, -110, -116, 220, 54, hc, r=24)
        block(ctx, -110, -80, 24, 70, hc, r=8, depth=False)
        block(ctx, 86, -80, 24, 70, hc, r=8, depth=False)


# ------------------------------------------------------------------ face
def face(ctx, cid, lk, st, female):
    b_in, b_out, eh, mc = EXPR[st.get("expr", "neutral")]
    blink = st.get("blink", 0.0)
    look = st.get("look", 0.0) * 8
    hc = rgb(lk["hair"])
    bcol = dark(hc, 0.3) if lk["hair_style"] not in ("shaved", "beanie") else (0.13, 0.1, 0.09)
    if cid in ("ruth", "celeste", "victor", "arthur", "frank"):
        bcol = mix(hc, (0.25, 0.24, 0.24), 0.55)
    ink = (0.08, 0.07, 0.08)
    for s in (-1, 1):
        ex, ey = s * 42 + look, -14
        h = 24 * eh * (1 - blink)
        if h < 4:
            ctx.set_line_width(6)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            set_c(ctx, ink)
            ctx.move_to(ex - 13, ey + 2)
            ctx.line_to(ex + 13, ey + 2)
            ctx.stroke()
        else:
            set_c(ctx, ink)
            ctx.save()
            ctx.translate(ex, ey)
            ctx.scale(15, h)
            ctx.arc(0, 0, 1, 0, 2 * math.pi)
            ctx.restore()
            ctx.fill()
            set_c(ctx, (1, 1, 1), 0.95)
            ctx.arc(ex - 4, ey - h * 0.45, 4.5, 0, 2 * math.pi)
            ctx.fill()
            if female:
                ctx.set_line_width(5)
                set_c(ctx, ink)
                ctx.move_to(ex + s * 6, ey - h * 0.8)
                ctx.line_to(ex + s * 20, ey - h * 1.05)
                ctx.stroke()
        # brow: a little rounded bar
        ctx.save()
        ctx.translate(s * 42, -56)
        ang = math.atan2((b_out - b_in) * 0.9, 40) * s
        ctx.rotate(ang)
        set_c(ctx, bcol)
        rrect(ctx, -20, -5 + (b_in + b_out) * 0.25, 40, 11, 5)
        ctx.fill()
        ctx.restore()
    if female or cid in ("ruth",):
        set_c(ctx, (0.95, 0.45, 0.45), 0.22)
        for s in (-1, 1):
            ctx.arc(s * 66, 28, 15, 0, 2 * math.pi)
            ctx.fill()
    # beard block
    if lk.get("beard"):
        set_c(ctx, mix(hc, rgb(lk["skin"]), 0.15))
        rrect(ctx, -90, 22, 180, 72, 22)
        ctx.fill()
    elif lk.get("stubble") or st.get("_stubble"):
        set_c(ctx, (0.15, 0.12, 0.1), 0.18)
        rrect(ctx, -92, 22, 184, 72, 24)
        ctx.fill()
    # mouth
    mo = st.get("mouth", 0.0)
    my = 46
    if mo > 0.06:
        w, h = 22 + 6 * mo, 8 + 26 * mo
        set_c(ctx, (0.22, 0.05, 0.07))
        rrect(ctx, -w, my - 6 - mc * 3, 2 * w, h, min(10, h / 2))
        ctx.fill()
        set_c(ctx, (0.96, 0.95, 0.92))
        rrect(ctx, -w + 5, my - 6 - mc * 3, 2 * w - 10, min(7, h * 0.3), 3)
        ctx.fill()
    else:
        ctx.set_line_width(7)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        set_c(ctx, ink if not female else mix(rgb(CHARS[cid]["accent"]), ink, 0.35))
        w = 24
        if mc >= 0:
            ctx.move_to(-w, my - mc * 6)
            ctx.curve_to(-w * 0.4, my + mc * 14, w * 0.4, my + mc * 14, w, my - mc * 6)
        else:
            ctx.move_to(-w, my + 4)
            ctx.curve_to(-w * 0.4, my + mc * 12, w * 0.4, my + mc * 12, w, my + 4)
        ctx.stroke()
        if st.get("expr") == "smirk":
            ctx.move_to(w, my - 3)
            ctx.line_to(w + 8, my - 10)
            ctx.stroke()
    if lk.get("glasses"):
        ctx.set_line_width(6)
        set_c(ctx, (0.1, 0.1, 0.12))
        for s in (-1, 1):
            rrect(ctx, s * 42 - 28, -38, 56, 46, 8)
            ctx.stroke()
        ctx.move_to(-14, -18)
        ctx.line_to(14, -18)
        ctx.stroke()
        set_c(ctx, (1, 1, 1), 0.15)
        for s in (-1, 1):
            rrect(ctx, s * 42 - 22, -34, 20, 38, 4)
            ctx.fill()


# ------------------------------------------------------------------ body
def torso(ctx, cid, base, accent, shirt, skin):
    kind = OUTFIT.get(cid, "suit")
    block(ctx, -130, 104, 260, 282, base, r=18)
    if kind == "suit":
        set_c(ctx, shirt)
        ctx.move_to(-58, 106)
        ctx.line_to(58, 106)
        ctx.line_to(16, 300)
        ctx.line_to(-16, 300)
        ctx.close_path()
        ctx.fill()
        set_c(ctx, accent)
        ctx.move_to(-15, 112)
        ctx.line_to(15, 112)
        ctx.line_to(10, 136)
        ctx.line_to(22, 290)
        ctx.line_to(0, 312)
        ctx.line_to(-22, 290)
        ctx.line_to(-10, 136)
        ctx.close_path()
        ctx.fill()
        set_c(ctx, dark(base, 0.35))
        ctx.set_line_width(4)
        for s in (-1, 1):
            ctx.move_to(s * 58, 106)
            ctx.line_to(s * 82, 170)
            ctx.line_to(s * 60, 184)
            ctx.line_to(s * 16, 300)
            ctx.stroke()
        set_c(ctx, dark(base, 0.4))
        for yy in (330, 362):
            ctx.arc(-4, yy, 6, 0, 2 * math.pi)
            ctx.fill()
    elif kind == "blouse":
        set_c(ctx, skin)
        ctx.move_to(-46, 106)
        ctx.curve_to(-36, 160, 36, 160, 46, 106)
        ctx.close_path()
        ctx.fill()
        set_c(ctx, accent if cid != "celeste" else (0.9, 0.88, 0.84))  # emerald stays reserved for the ring
        rrect(ctx, -130, 104, 260, 22, 10)
        ctx.fill()
    elif kind == "cardigan":
        set_c(ctx, shirt)
        rrect(ctx, -40, 106, 80, 278, 8)
        ctx.fill()
        set_c(ctx, accent)
        for s in (-1, 1):
            rrect(ctx, s * 58 - 8, 106, 16, 270, 6)
            ctx.fill()
        set_c(ctx, dark(accent, 0.3))
        for s in (-1, 1):
            for yy in range(124, 370, 26):
                ctx.rectangle(s * 58 - 8, yy, 16, 3)
            ctx.fill()
    elif kind == "workwear":
        set_c(ctx, accent)
        for s in (-1, 1):
            rrect(ctx, s * 70 - 20, 104, 40, 282, 8)
            ctx.fill()
        set_c(ctx, (0.9, 0.9, 0.85))
        rrect(ctx, -130, 250, 260, 18, 4)
        ctx.fill()
    elif kind == "hoodie":
        set_c(ctx, dark(base, 0.2))
        rrect(ctx, -90, 104, 180, 46, 20)
        ctx.fill()
        set_c(ctx, (0.92, 0.92, 0.88))
        rrect(ctx, -30, 140, 7, 80, 3)
        rrect(ctx, 23, 140, 7, 80, 3)
        ctx.fill()
        set_c(ctx, dark(base, 0.15))
        rrect(ctx, -80, 290, 160, 70, 14)
        ctx.fill()
        set_c(ctx, (0.08, 0.08, 0.09))
        ctx.set_line_width(16)
        ctx.move_to(-120, 110)
        ctx.line_to(120, 380)
        ctx.stroke()
        set_c(ctx, accent)
        ctx.arc(60, 250, 11, 0, 2 * math.pi)
        ctx.fill()


def draw_character(ctx, cid, ep, x, y, s, st=None):
    """Blocky figure of `cid` in episode `ep`; head centre at (x, y), scale s.

    st: expr, mouth 0-1, blink 0-1, look -1..1, flip, lie 0-1 (left hand to left ear),
        legs (bool, default True), wave 0-1, tie_override (hex)
    """
    st = dict(st or {})
    c = CHARS[cid]
    lk = dict(c["look"])
    female = cid in ("ruth", "elena", "nina", "celeste")
    skin = rgb(lk["skin"])
    hc = rgb(lk["hair"])
    g = goodness(cid, ep)
    base = rgb(catalog(g)["hex"])
    accent = rgb(st.get("tie_override") or c["accent"])
    if cid == "jason" and ep_part(ep) == 3:
        lk["hair_style"] = "slick_back"
        st["_stubble"] = True
    shirt = (0.96, 0.96, 0.95)
    if g < 50 and cid not in ("victor", "mark", "nina"):
        shirt = light(base, 0.72)
    if cid == "jason" and ep_part(ep) == 3:
        shirt = (0.1, 0.11, 0.14)
    pants = dark(base, 0.35) if g > 55 else mix(base, (0.05, 0.05, 0.07), 0.5)
    lie = st.get("lie", 0.0)

    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s * (-1 if st.get("flip") else 1), s)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    hair_back(ctx, lk["hair_style"], hc)
    # legs
    if st.get("legs", True):
        block(ctx, -128, 380, 124, 270, pants, r=12)
        block(ctx, 4, 380, 124, 270, pants, r=12)
        shoe = (0.1, 0.09, 0.09)
        block(ctx, -132, 626, 132, 40, shoe, r=12)
        block(ctx, 0, 626, 132, 40, shoe, r=12)
    # right arm (viewer's left) - always down
    block(ctx, -204, 110, 72, 252, base, r=16)
    block(ctx, -200, 350, 64, 64, skin, r=18)
    # left arm down unless lying
    if lie < 0.02:
        block(ctx, 132, 110, 72, 252, base, r=16)
        block(ctx, 136, 350, 64, 64, skin, r=18)
    torso(ctx, cid, base, accent, shirt, skin)
    if lk.get("pearls"):
        set_c(ctx, (0.97, 0.95, 0.9))
        for i in range(-5, 6):
            a = i / 5
            ctx.arc(a * 60, 120 + 22 * (1 - a * a), 8, 0, 2 * math.pi)
            ctx.fill()
    # head
    block(ctx, -100, -98, 200, 196, skin, r=46)
    if lk.get("earrings"):
        set_c(ctx, (0.9, 0.85, 0.65) if cid == "celeste" else rgb(c["accent"]))
        for sx in (-104, 104):
            ctx.arc(sx, 40, 9, 0, 2 * math.pi)
            ctx.fill()
    face(ctx, cid, lk, st, female)
    hair_front(ctx, lk["hair_style"], hc)
    # the tell: left arm swings up so the hand covers the left ear
    if lie >= 0.02:
        ctx.save()
        ctx.translate(168, 122)
        ctx.rotate(math.radians(170 * lie))
        L = 252 * (1 - 0.42 * lie)
        block(ctx, -36, -10, 72, L, base, r=16)
        block(ctx, -32, L - 12, 64, 64, skin, r=18)
        ctx.restore()
    ctx.restore()


def draw_hand_ring(ctx, x, y, s, ring=True, skin="#EFCDB4", sleeve="#4C6789", angle=0.0):
    """Blocky hand holding out an envelope / showing the emerald ring (series motif)."""
    sk = rgb(skin)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(angle)
    ctx.scale(s, s)
    block(ctx, -260, -60, 200, 130, rgb(sleeve), r=18)
    block(ctx, -70, -70, 150, 150, sk, r=40)
    for i in range(4):
        block(ctx, 70, -66 + i * 36, 60, 30, sk, r=14, depth=False)
    if ring:
        em = rgb("#0F8A5F")
        set_c(ctx, (0.86, 0.75, 0.42))
        rrect(ctx, 80, -34, 14, 34, 4)
        ctx.fill()
        block(ctx, 70, -58, 36, 30, em, r=6)
        set_c(ctx, light(em, 0.65), 0.9)
        rrect(ctx, 76, -54, 12, 8, 3)
        ctx.fill()
    ctx.restore()
