"""Full-screen insert shots: phones, documents, TV, CCTV, close-ups of objects.

Each painter: fn(c, args, t, d, ep, st) - t = seconds into the shot, d = shot length,
st = live state from the renderer (mouth openness per character, blink, etc.).
"""
import math, random
import cairo
import draw
from draw import rgb, mix, dark, light, set_c
from scenes import W, H, text, vgrad, glow, rect, rrect, frosted_panel, background

EMERALD = rgb("#0F8A5F")


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def wrap(c, s, size, maxw, font="Inter", bold=False):
    c.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    out, line = [], ""
    for w in s.split():
        tt = (line + " " + w).strip()
        if c.text_extents(tt).x_advance > maxw and line:
            out.append(line)
            line = w
        else:
            line = tt
    out.append(line)
    return out


def char(c, cid, ep, x, y, s, st, who_state=None, expr="neutral", **kw):
    ws = (who_state or {}).get(cid, {})
    d = dict(expr=ws.get("expr", expr), mouth=ws.get("mouth", 0), blink=ws.get("blink", 0))
    d.update(kw)
    draw.draw_character(c, cid, ep, x, y, s, d)


# ------------------------------------------------------------------ objects
def I_ring(c, a, t, d, ep, st):
    vgrad(c, (0.1, 0.1, 0.12), (0.2, 0.18, 0.17))
    rect(c, 0, 1100, W, 820, (0.12, 0.1, 0.09))              # taxi seat
    for y in range(1150, H, 90):
        rect(c, 0, y, W, 6, (0.08, 0.07, 0.06))
    for i in range(10):                                        # rainy window lights
        glow(c, 100 + i * 100, 500 + (i * 137 % 300), 80, (1, 0.7, 0.35), 0.25)
    if a.get("envelope") == "1":
        c.save()
        c.translate(560, 1180)
        c.rotate(-0.08)
        rect(c, -230, -150, 460, 300, (0.85, 0.78, 0.6))
        set_c(c, (0.7, 0.62, 0.45))
        c.move_to(-230, -150)
        c.line_to(0, 10)
        c.line_to(230, -150)
        c.set_line_width(4)
        c.stroke()
        for k in range(6):
            rect(c, -200 + k * 14, -130 - k * 4, 300, 20, (0.55, 0.65, 0.5))
        c.restore()
    if a.get("hand") == "jason":     # twenty years on, the ring is on Jason's hand
        sk = draw.CHARS["jason"]["look"]["skin"]
        sl = draw.catalog(draw.goodness("jason", ep))["hex"]
    else:
        sk, sl = "#EFCDB4", "#4C6789"
    draw.draw_hand_ring(c, 420 + 20 * ease(t / 1.2), 1000, 1.6, ring=True, skin=sk, sleeve=sl, angle=0.1)
    glow(c, 590, 900, 160, EMERALD, 0.35 + 0.15 * math.sin(t * 3))
    if a.get("caption"):
        rrect(c, 290, 260, 500, 80, 10, (0, 0, 0), 0.6)
        text(c, a["caption"], 540, 315, 40, (1, 1, 1), font="Oswald", bold=False, align="c")


def I_wrist(c, a, t, d, ep, st):
    vgrad(c, (0.6, 0.82, 0.98), (0.95, 0.92, 0.85))
    rect(c, 0, 1000, W, 920, (0.98, 0.98, 0.97))
    c.save()   # Jason's wrist (black sleeve)
    c.translate(-80, 900)
    c.rotate(-0.15)
    rect(c, 0, 40, 520, 230, (0.06, 0.07, 0.09))
    set_c(c, rgb("#E2B996"))
    c.rectangle(500, 60, 260, 190)
    c.fill()
    c.restore()
    k = ease(t / 0.8)
    draw.draw_hand_ring(c, 1100 - 420 * k, 1000, 1.7, ring=True, skin="#EFCDB4", sleeve="#4C6789", angle=3.1)
    if k > 0.95:
        glow(c, 650, 960, 240, EMERALD, 0.5 * (0.6 + 0.4 * math.sin(t * 8)))


def I_thumb(c, a, t, d, ep, st):
    vgrad(c, (0.82, 0.85, 0.88), (0.6, 0.64, 0.68))
    sk = rgb("#E2B996")
    c.save()
    c.translate(540, 1100 - 40 * ease(t / 1.5))
    rrect(c, -170, -420, 340, 800, 160, sk)
    rrect(c, -120, -400, 240, 260, 110, light(sk, 0.25))
    set_c(c, (0.1, 0.25, 0.75), 0.85)
    for i in range(14):
        c.arc(-30 + (i * 37 % 90), -320 + (i * 53 % 140), 14 + (i % 3) * 6, 0, 2 * math.pi)
        c.fill()
    set_c(c, (1, 1, 1), 0.5)
    c.arc(30, -330, 8, 0, 2 * math.pi)
    c.fill()
    c.restore()


def I_doc(c, a, t, d, ep, st):
    vgrad(c, (0.3, 0.32, 0.36), (0.15, 0.16, 0.19))
    c.save()
    s = 1.0 + 0.06 * ease(t / d)
    c.translate(540, 980)
    c.scale(s, s)
    c.rotate(-0.03)
    rect(c, -430, -620, 860, 1240, (0.97, 0.96, 0.93))
    y = -520
    for ln in wrap(c, a.get("title", ""), 40, 760, bold=True):
        text(c, ln, -380, y, 40, (0.1, 0.1, 0.12))
        y += 52
    rect(c, -380, y - 20, 760, 4, (0.1, 0.1, 0.12))
    y += 50
    rows = [r.split("|") for r in a.get("rows", "").split(";") if r]
    for r in rows:
        text(c, r[0], -380, y, 34, (0.15, 0.15, 0.18), bold=False)
        if len(r) > 1:
            text(c, r[1], 380, y, 34, (0.15, 0.15, 0.18), align="r")
        y += 64
    if a.get("total"):
        rect(c, -380, y - 30, 760, 3, (0.2, 0.2, 0.2))
        text(c, "TOTAL", -380, y + 24, 38, (0.1, 0.1, 0.1))
        text(c, a["total"], 380, y + 24, 44, (0.7, 0.1, 0.1), align="r")
        y += 90
    if a.get("sig") == "1":
        set_c(c, (0.1, 0.2, 0.7))
        c.set_line_width(5)
        c.move_to(-300, 430)
        for i in range(30):
            c.line_to(-300 + i * 14, 430 - 30 * math.sin(i * 0.9) - i * 1.5)
        c.stroke()
        set_c(c, (0.1, 0.25, 0.75), 0.6)
        c.arc(-110, 400, 22, 0, 2 * math.pi)
        c.fill()
        text(c, "J. Hale", -300, 500, 28, (0.3, 0.3, 0.3), bold=False)
    c.restore()
    if a.get("stamp") and t > 1.2:
        k = ease((t - 1.2) / 0.3)
        c.save()
        c.translate(540, 1500)
        c.rotate(-0.12)
        c.scale(1.6 - 0.6 * k, 1.6 - 0.6 * k)
        set_c(c, (0.85, 0.1, 0.1), 0.9 * k)
        c.set_line_width(8)
        c.rectangle(-420, -60, 840, 110)
        c.stroke()
        text(c, a["stamp"], 0, 22, 52, (0.85, 0.1, 0.1), font="Oswald", bold=False, align="c", alpha=0.9 * k)
        c.restore()


def I_statement(c, a, t, d, ep, st):
    vgrad(c, (0.1, 0.13, 0.2), (0.05, 0.06, 0.1))
    rrect(c, 70, 360, 940, 1200, 30, (0.97, 0.97, 0.98))
    text(c, a.get("title", ""), 120, 450, 36, (0.1, 0.2, 0.4))
    y = 560
    for r in [r.split("|") for r in a.get("rows", "").split(";") if r]:
        text(c, r[0], 120, y, 36, (0.2, 0.2, 0.25), bold=False)
        if len(r) > 1:
            text(c, r[1], 960, y, 36, (0.15, 0.15, 0.2), align="r")
        rect(c, 120, y + 24, 840, 2, (0.85, 0.85, 0.88))
        y += 80
    if a.get("total"):
        k = ease((t - 0.8) / 0.4)
        text(c, "BALANCE" if "£" in a["total"] else "STATUS", 120, 1380, 34, (0.3, 0.3, 0.35))
        col = (0.8, 0.1, 0.1) if (a.get("frozen") or a["total"].startswith("£0")) else (0.05, 0.5, 0.3)
        text(c, a["total"], 960, 1470, 86, col, font="Oswald", bold=False, align="r", alpha=k)
    if a.get("frozen") == "1" and t > 1.2:
        k = ease((t - 1.2) / 0.3)
        rect(c, 0, 0, W, H, (0.4, 0.6, 1), 0.25 * k)
        rrect(c, 140, 820, 800, 220, 20, (0.8, 0.1, 0.1), 0.92 * k)
        text(c, "ACCOUNT FROZEN", 540, 960, 80, (1, 1, 1), font="Oswald", bold=False, align="c", alpha=k)


def phone_frame(c, t):
    vgrad(c, (0.08, 0.08, 0.1), (0.02, 0.02, 0.03))
    rrect(c, 170, 160, 740, 1560, 80, (0.05, 0.05, 0.06))
    rrect(c, 190, 180, 700, 1520, 64, (0.12, 0.13, 0.16))
    rrect(c, 470, 200, 140, 34, 17, (0.02, 0.02, 0.02))


def I_phone(c, a, t, d, ep, st):
    phone_frame(c, t)
    mode = a.get("mode", "msg")
    if mode == "call":
        vgrad(c, (0.15, 0.2, 0.3), (0.05, 0.06, 0.1), 260, 1690)
        set_c(c, (0.3, 0.35, 0.45))
        c.arc(540, 620, 130, 0, 2 * math.pi)
        c.fill()
        ini = "".join(w[0] for w in a.get("caller", "?").split()[:2])
        text(c, ini, 540, 660, 100, (1, 1, 1), align="c")
        text(c, a.get("caller", ""), 540, 860, 54, (1, 1, 1), align="c")
        text(c, a.get("sub", ""), 540, 930, 34, (0.7, 0.75, 0.8), bold=False, align="c")
        p = 0.5 + 0.5 * math.sin(t * 6)
        glow(c, 540, 620, 220 + 30 * p, (0.4, 0.6, 1), 0.25)
        for x, col in ((360, (0.85, 0.2, 0.2)), (720, (0.15, 0.75, 0.35))):
            set_c(c, col)
            c.arc(x, 1450, 70, 0, 2 * math.pi)
            c.fill()
    elif mode == "msg":
        out = a.get("out") == "1"
        text(c, a.get("from", ""), 540, 330, 34, (0.85, 0.88, 0.95), align="c")
        rect(c, 190, 360, 700, 2, (0.3, 0.3, 0.35))
        k = ease((t - 0.3) / 0.35)
        lines = wrap(c, a.get("text", ""), 46, 520, bold=False)
        bh = 40 + 60 * len(lines)
        x0 = 330 if out else 230
        col = (0.15, 0.5, 0.95) if out else (0.25, 0.27, 0.32)
        c.save()
        c.translate(0, 30 * (1 - k))
        rrect(c, x0, 900 - bh / 2, 540, bh, 36, col, k)
        for i, ln in enumerate(lines):
            text(c, ln, x0 + 30, 900 - bh / 2 + 70 + i * 60, 46, (1, 1, 1), bold=False, alpha=k)
        c.restore()
    elif mode == "web":
        rect(c, 190, 260, 700, 120, (0.15, 0.3, 0.5))
        text(c, a.get("title", ""), 540, 340, 40, (1, 1, 1), align="c")
        y = 520
        for i, ln in enumerate(a.get("lines", "").split(";")):
            hl = i >= 2
            if hl and t > 0.9:
                rect(c, 220, y - 44, 640, 60, (1, 0.85, 0.2), 0.8 * ease((t - 0.9) / 0.3))
            text(c, ln, 240, y, 38, (0.95, 0.95, 0.98) if not hl else (1, 1, 1), bold=hl)
            y += 80
    elif mode == "voice":
        text(c, "Voice note -> " + a.get("to", ""), 540, 330, 34, (0.85, 0.88, 0.95), align="c")
        rrect(c, 230, 820, 620, 160, 80, (0.15, 0.5, 0.95))
        set_c(c, (1, 1, 1))
        for i in range(40):
            h = 10 + 50 * abs(math.sin(i * 0.7 + t * 9)) * abs(math.sin(i * 0.23))
            c.rectangle(330 + i * 12, 900 - h / 2, 6, h)
        c.fill()
        c.move_to(270, 870)
        c.line_to(310, 900)
        c.line_to(270, 930)
        c.close_path()
        c.fill()
    elif mode == "video":
        vgrad(c, (0.05, 0.08, 0.12), (0.02, 0.03, 0.05), 260, 1690)
        for i in range(8):
            set_c(c, (0.2, 0.8, 0.4))
            c.arc(320 + i * 64, 700, 22, 0, 2 * math.pi)
            c.fill()
        text(c, a.get("title", ""), 540, 860, 44, (1, 1, 1), align="c")
        k = ease(t / 1.2)
        rect(c, 250, 960, 580 * k, 10, (0.2, 0.8, 0.4))


def I_video(c, a, t, d, ep, st):
    phone_frame(c, t)
    who = a.get("who", "").split(",")
    vgrad(c, (0.25, 0.22, 0.24), (0.12, 0.1, 0.12), 260, 1690)
    c.save()
    rrect(c, 190, 180, 700, 1520, 64, (0, 0, 0), 0)
    c.rectangle(190, 250, 700, 1440)
    c.clip()
    bg = {"mark": (0.3, 0.26, 0.22), "elena": (0.3, 0.26, 0.22), "ben": (0.22, 0.24, 0.18)}
    vgrad(c, bg.get(who[0], (0.2, 0.2, 0.2)), (0.08, 0.08, 0.08), 250, 1690)
    if len(who) == 1:
        char(c, who[0], ep, 540, 820, 1.25, st, st.get("chars"), look=0.0)
    else:
        char(c, who[1], ep, 700, 860, 0.95, st, st.get("chars"), look=-0.5)
        char(c, who[0], ep, 390, 900, 1.05, st, st.get("chars"), look=0.4)
    c.restore()
    rrect(c, 650, 300, 200, 280, 20, (0.08, 0.08, 0.1))
    text(c, "LIVE", 270, 320, 30, (1, 0.3, 0.3))


def I_lift(c, a, t, d, ep, st):
    vgrad(c, (0.45, 0.47, 0.5), (0.3, 0.31, 0.34))
    rrect(c, 120, 380, 840, 1000, 20, (0.05, 0.05, 0.06))
    rect(c, 150, 410, 780, 940, (0.1, 0.12, 0.18))
    rect(c, 150, 410, 780, 90, (0.75, 0.1, 0.1))
    text(c, "BREAKING", 540, 475, 52, (1, 1, 1), font="Oswald", bold=False, align="c")
    c.save()
    c.rectangle(260, 540, 560, 560)
    c.clip()
    vgrad(c, (0.4, 0.42, 0.45), (0.25, 0.26, 0.3), 540, 1100)
    char(c, "jason", ep, 540, 780, 1.15, st, None, expr="worry")
    c.restore()
    k = ease((t - 0.4) / 0.4)
    text(c, a.get("caption", ""), 540, 1210, 52, (1, 0.25, 0.25), font="Oswald", bold=False, align="c", alpha=k)
    text(c, "9", 540, 300, 120, (1, 0.6, 0.2), font="Oswald", bold=False, align="c")


def I_tv(c, a, t, d, ep, st):
    vgrad(c, (0.12, 0.1, 0.09), (0.05, 0.04, 0.04))
    rrect(c, 40, 360, 1000, 1200, 24, (0.03, 0.03, 0.03))
    c.save()
    c.rectangle(70, 390, 940, 1140)
    c.clip()
    vgrad(c, (0.1, 0.2, 0.4), (0.05, 0.08, 0.18), 390, 1530)
    for i in range(10):
        rect(c, 70 + i * 100, 420, 60, 400, (0.15, 0.3, 0.55), 0.5)
    if a.get("smoke") == "1":
        rrect(c, 720, 420, 270, 270, 10, (0.2, 0.2, 0.22))
        for i in range(8):
            glow(c, 830 + 20 * math.sin(t + i), 640 - i * 30 - 20 * t, 70, (0.5, 0.5, 0.5), 0.5)
        glow(c, 850, 660, 60, (1, 0.4, 0.1), 0.8)
        text(c, "LIVE: CABLE ST", 735, 450, 24, (1, 1, 1))
    if a.get("tag") == "LAST YEAR":
        char(c, "jason", 1, 540, 860, 1.1, st, None, expr="smile")
    else:
        char(c, "anchor", ep, 330, 860, 1.05, st, st.get("chars"))
    rect(c, 70, 1250, 940, 150, (0.75, 0.1, 0.1))
    lines = wrap(c, a.get("headline", ""), 44, 880, font="Oswald")
    for i, ln in enumerate(lines[:2]):
        text(c, ln, 100, 1310 + i * 52, 44, (1, 1, 1), font="Oswald", bold=False)
    rect(c, 70, 1400, 940, 70, (0.05, 0.05, 0.08))
    tk = a.get("ticker", "") + "    -    " + a.get("ticker", "")
    c.save()
    c.rectangle(70, 1400, 940, 70)
    c.clip()
    text(c, tk, 1000 - t * 160, 1448, 34, (1, 1, 1), bold=False)
    c.restore()
    if a.get("tag"):
        rrect(c, 100, 420, 240, 60, 8, (0, 0, 0), 0.6)
        text(c, a["tag"], 220, 462, 32, (1, 0.85, 0.3), align="c")
    c.restore()


def I_recorder(c, a, t, d, ep, st):
    vgrad(c, (0.18, 0.18, 0.2), (0.07, 0.07, 0.08))
    rrect(c, 290, 420, 500, 1080, 60, (0.15, 0.15, 0.17))
    rrect(c, 330, 480, 420, 300, 20, (0.6, 0.75, 0.55))
    text(c, a.get("label", ""), 540, 540, 28, (0.1, 0.15, 0.1), align="c")
    lvl = st.get("level", 0.0)
    set_c(c, (0.1, 0.15, 0.1))
    for i in range(28):
        h = 8 + 150 * lvl * abs(math.sin(i * 0.9 + t * 13))
        c.rectangle(350 + i * 14, 680 - h / 2, 8, h)
    c.fill()
    glow(c, 540, 900, 50, (1, 0.1, 0.1), 0.9 if int(t * 2) % 2 == 0 else 0.4)
    for y in range(1000, 1420, 30):
        rect(c, 360, y, 360, 10, (0.08, 0.08, 0.09))


def I_key(c, a, t, d, ep, st):
    vgrad(c, (0.35, 0.3, 0.28), (0.15, 0.12, 0.1))
    sk = rgb("#EBC6AA")
    rrect(c, 120, 980, 840, 420, 200, sk)
    c.save()
    c.translate(540, 980 - 60 * ease(t / 0.8))
    c.rotate(-0.4)
    set_c(c, (0.8, 0.7, 0.4))
    c.arc(-180, 0, 90, 0, 2 * math.pi)
    c.fill()
    set_c(c, sk)
    c.arc(-180, 0, 36, 0, 2 * math.pi)
    c.fill()
    rect(c, -100, -22, 340, 44, (0.8, 0.7, 0.4))
    for x in (160, 200):
        rect(c, x, 22, 24, 50, (0.8, 0.7, 0.4))
    c.restore()
    c.save()
    c.translate(400, 760)
    c.rotate(0.15)
    rrect(c, -200, -60, 400, 120, 14, (0.95, 0.9, 0.75))
    text(c, a.get("tag", ""), 0, 14, 38, (0.2, 0.15, 0.1), align="c")
    c.restore()


def I_tickets(c, a, t, d, ep, st):
    vgrad(c, (0.2, 0.25, 0.3), (0.1, 0.12, 0.15))
    for i, nm in enumerate((a.get("a", ""), a.get("b", ""))):
        c.save()
        c.translate(540, 720 + i * 560)
        c.rotate(-0.06 + i * 0.1)
        rrect(c, -460, -220, 920, 440, 24, (0.97, 0.97, 0.95))
        rect(c, -460, -220, 920, 90, (0.15, 0.35, 0.65))
        text(c, "BOARDING PASS  ·  ONE WAY", -420, -160, 34, (1, 1, 1))
        text(c, "LHR", -400, -20, 90, (0.1, 0.1, 0.15), font="Oswald", bold=False)
        text(c, "→", -100, -30, 70, (0.4, 0.4, 0.45), align="c")
        text(c, "MLA", 140, -20, 90, (0.1, 0.1, 0.15), font="Oswald", bold=False)
        text(c, "PASSENGER", -400, 70, 26, (0.4, 0.4, 0.45))
        text(c, nm, -400, 130, 48, (0.1, 0.1, 0.15))
        if i == 1:
            rect(c, -400 + 210, 90, 330, 56, (0.15, 0.15, 0.2))   # name smudged / folded
        c.restore()


def I_photo(c, a, t, d, ep, st):
    vgrad(c, (0.25, 0.22, 0.2), (0.12, 0.1, 0.09))
    sc = a.get("scene", "ribbon")
    c.save()
    zoom = 1 + (0.25 if sc == "banner" else 0.05) * ease(t / d)
    c.translate(540, 900)
    c.scale(zoom, zoom)
    c.rotate(0.03)
    rect(c, -470, -560, 940, 1120, (0.96, 0.95, 0.92))
    c.rectangle(-430, -520, 860, 900)
    c.clip()
    vgrad(c, (0.55, 0.75, 0.95), (0.85, 0.9, 0.95), -520, 0)
    rect(c, -430, -40, 860, 200, (0.2, 0.45, 0.65))
    lx = 300 if sc != "compare" else 300
    rect(c, lx, -200, 30, 160, (0.75, 0.12, 0.1))
    rect(c, -430, 120, 860, 300, (0.85, 0.82, 0.75))
    rect(c, -350, -330, 520, 110, (0.1, 0.3, 0.2))
    text(c, "BELL AUDIT", -90, -255, 60, (1, 1, 1), font="Oswald", bold=False, align="c")
    text(c, "proud sponsor", -90, -232, 18, (0.8, 0.9, 0.85), align="c", bold=False)
    char(c, "mark", 5, -60, -40, 0.7, st, None, expr="grin")
    set_c(c, (0.85, 0.1, 0.15))
    c.set_line_width(12)
    c.move_to(-430, 120)
    c.line_to(430, 120)
    c.stroke()
    c.restore()
    if sc == "compare":
        k = ease((t - 0.6) / 0.4)
        set_c(c, (1, 0.85, 0.1), k)
        c.set_line_width(10)
        c.arc(540 + 315, 900 - 120, 120, 0, 2 * math.pi)
        c.stroke()
        rrect(c, 140, 1560, 800, 120, 16, (0, 0, 0), 0.7 * k)
        text(c, "Lighthouse on the WRONG side", 540, 1640, 44, (1, 0.85, 0.1), align="c", alpha=k)


def I_lens(c, a, t, d, ep, st):
    vgrad(c, (0.15, 0.1, 0.08), (0.05, 0.03, 0.03))
    glow(c, 540, 900, 700, (1, 0.4, 0.1), 0.3)
    s = 1 + 0.1 * ease(t / d)
    c.save()
    c.translate(540, 900)
    c.scale(s, s)
    for r, col in ((380, (0.05, 0.05, 0.06)), (330, (0.12, 0.12, 0.14)), (250, (0.04, 0.05, 0.1)), (150, (0.1, 0.15, 0.35))):
        set_c(c, col)
        c.arc(0, 0, r, 0, 2 * math.pi)
        c.fill()
    glow(c, -60, -60, 90, (1, 1, 1), 0.4)
    c.restore()
    glow(c, 900, 520, 60, (1, 0.15, 0.1), 0.95)
    text(c, "REC", 840, 450, 40, (1, 0.2, 0.2))


def I_envelope(c, a, t, d, ep, st):
    if a.get("mode") == "pass":
        c.set_source_surface(background("station"), 0, 0)
        c.paint()
        frosted_panel(c, 0, 0, W, H, (0.6, 0.7, 0.8), 0.35)
        k = ease(t / d)
        draw.draw_hand_ring(c, 300 + 140 * k, 1000, 1.2, ring=False, skin="#E4BFA3", sleeve="#141A2D")
        c.save()
        c.translate(540 + 120 * k, 960)
        rect(c, -120, -80, 240, 160, (0.92, 0.9, 0.85))
        c.restore()
        draw.draw_hand_ring(c, 980 - 60 * k, 1100, 1.2, ring=False, skin="#DFB28E", sleeve="#BCC1C6", angle=math.pi)
        text(c, "THROUGH THE GLASS", 540, 300, 40, (1, 1, 1), font="Oswald", bold=False, align="c", alpha=0.8)
    else:
        vgrad(c, (0.85, 0.86, 0.86), (0.65, 0.66, 0.66))
        rrect(c, 100, 360, 880, 1180, 10, (0.98, 0.98, 0.97))
        text(c, "ST THOMAS' HOSPITAL", 160, 470, 44, (0.1, 0.3, 0.6))
        for i, (l, r) in enumerate((("Patient", "Ruth Hale"), ("Treatment", "Burns & smoke inhalation"), ("Ward", "8 nights"),
                                    ("Amount due", "£14,860"))):
            text(c, l, 160, 620 + i * 90, 34, (0.3, 0.3, 0.35), bold=False)
            text(c, r, 920, 620 + i * 90, 34, (0.1, 0.1, 0.15), align="r")
        k = ease((t - 0.8) / 0.3)
        c.save()
        c.translate(540, 1200)
        c.rotate(-0.2)
        set_c(c, (0.1, 0.55, 0.3), k)
        c.set_line_width(8)
        c.rectangle(-220, -70, 440, 140)
        c.stroke()
        text(c, "PAID", 0, 32, 96, (0.1, 0.55, 0.3), font="Oswald", bold=False, align="c", alpha=k)
        c.restore()


def I_bagphone(c, a, t, d, ep, st):
    vgrad(c, (0.3, 0.2, 0.18), (0.12, 0.08, 0.07))
    rrect(c, 120, 700, 840, 900, 120, (0.55, 0.35, 0.35))
    rrect(c, 160, 740, 760, 200, 80, (0.45, 0.28, 0.28))
    c.save()
    c.translate(540, 820)
    c.rotate(0.1)
    rrect(c, -150, -300, 300, 560, 40, (0.03, 0.03, 0.04))
    glow(c, 0, -230, 30, (1, 0.1, 0.1), 0.9 if int(t * 2) % 2 == 0 else 0.5)
    text(c, "● REC  " + f"{int(4 + t):02d}:{int(t * 30) % 60:02d}", 0, -180, 30, (1, 0.25, 0.25), align="c")
    c.restore()


def I_usb(c, a, t, d, ep, st):
    vgrad(c, (0.2, 0.22, 0.26), (0.08, 0.09, 0.1))
    rain(c, t)
    c.save()
    c.translate(540, 900)
    c.rotate(-0.05)
    rect(c, -360, -460, 720, 920, (0.25, 0.2, 0.16))
    rect(c, -330, -430, 660, 860, (0.12, 0.12, 0.14))
    k = ease(t / 0.9)
    set_c(c, (0.15, 0.3, 0.2))
    c.move_to(-330, -430)
    c.line_to(330 - 500 * k, -430)
    c.line_to(330 - 600 * k, 430)
    c.line_to(-330, 430)
    c.close_path()
    c.fill()
    if k > 0.6:
        rrect(c, 120, 100, 160, 64, 10, (0.75, 0.76, 0.8))
        rect(c, 280, 115, 40, 34, (0.85, 0.85, 0.88))
        text(c, "AWARD NIGHT", 200, 144, 18, (0.1, 0.1, 0.1), align="c")
    c.restore()


def I_laptop(c, a, t, d, ep, st):
    vgrad(c, (0.1, 0.1, 0.12), (0.03, 0.03, 0.04))
    rrect(c, 60, 560, 960, 640, 20, (0.2, 0.2, 0.22))
    rect(c, 80, 580, 920, 600, (0.05, 0.05, 0.06))
    c.save()
    c.rectangle(80, 580, 920, 600)
    c.clip()
    vgrad(c, (0.3, 0.2, 0.25), (0.1, 0.06, 0.08), 580, 1180)
    glow(c, 540, 600, 300, (1, 0.85, 0.6), 0.3)
    char(c, a.get("who", "mark"), 8, 540, 860, 0.9, st, st.get("chars"), expr="smirk")
    c.restore()
    text(c, a.get("title", ""), 100, 630, 30, (1, 1, 1))
    rect(c, 100, 1140, 880, 8, (0.3, 0.3, 0.3))
    rect(c, 100, 1140, 880 * min(1, 0.6 + t / d * 0.4), 8, (1, 0.2, 0.2))
    rect(c, 20, 1200, 1040, 60, (0.25, 0.25, 0.27))
    glow(c, 860, 700, 30, (1, 0.1, 0.1), 0.9)
    text(c, "MIC LIVE", 820, 660, 26, (1, 0.3, 0.3))


def I_toy(c, a, t, d, ep, st):
    vgrad(c, (0.55, 0.38, 0.25), (0.3, 0.2, 0.12))
    rrect(c, 190, 820, 700, 460, 40, (0.85, 0.2, 0.2))
    rrect(c, 240, 870, 600, 120, 20, (0.95, 0.85, 0.3))
    text(c, "TRUTH-O-METER", 540, 950, 50, (0.4, 0.1, 0.05), font="Oswald", bold=False, align="c")
    rrect(c, 300, 1050, 480, 180, 20, (0.75, 0.75, 0.78))
    for x in (310, 760):
        set_c(c, (0.3, 0.3, 0.32))
        c.arc(x + 10, 1250, 26, 0, 2 * math.pi)
        c.fill()
    glow(c, 540, 820, 50, (1, 0.9, 0.3), 0.8)
    for x in (380, 700):  # coffees
        set_c(c, (0.95, 0.95, 0.93))
        c.arc(x, 1550, 90, 0, 2 * math.pi)
        c.fill()
        set_c(c, (0.35, 0.2, 0.1))
        c.arc(x, 1550, 70, 0, 2 * math.pi)
        c.fill()


def I_bin(c, a, t, d, ep, st):
    vgrad(c, (0.2, 0.18, 0.18), (0.08, 0.07, 0.07))
    rect(c, 280, 1100, 520, 700, (0.35, 0.37, 0.4))
    rect(c, 260, 1080, 560, 50, (0.45, 0.47, 0.5))
    k = min(1, t / 1.0)
    for i in range(2):
        y = 600 + 520 * ease(k - i * 0.15)
        c.save()
        c.translate(480 + i * 120, y)
        c.rotate(0.4 * k + i)
        rrect(c, -30, -70, 60, 140, 10, (0.15, 0.15, 0.15))
        rect(c, -30, -70, 60, 40, (0.85, 0.65, 0.1))
        c.restore()
    sk = rgb("#E2B996")
    rrect(c, 360, 300, 360, 260, 120, sk)


def I_locker(c, a, t, d, ep, st):
    vgrad(c, (0.3, 0.38, 0.5), (0.15, 0.18, 0.24))
    rect(c, 120, 260, 840, 1400, (0.08, 0.08, 0.1))
    rnd = random.Random(37)
    tones = ["#6B4430", "#E2B996", "#B98263", "#EBC6AA", "#8A5A3C", "#D9A57E"]
    for i in range(37):
        k = ease((t - i * 0.03) / 0.3)
        x, y = 150 + (i % 6) * 135, 300 + (i // 6) * 190
        rect(c, x, y, 120, 160, (0.95, 0.95, 0.92), k)
        set_c(c, rgb(tones[rnd.randint(0, 5)]), k)
        c.arc(x + 60, y + 70, 32, 0, 2 * math.pi)
        c.fill()
        rect(c, x + 22, y + 108, 76, 52, (0.3, 0.35, 0.45), k)


def I_cctv(c, a, t, d, ep, st):
    who = [w for w in a.get("who", "").split(",") if w]
    vgrad(c, (0.25, 0.27, 0.25), (0.12, 0.13, 0.12))
    if "FRANK" in a.get("label", ""):
        L = ["pier", ""]
    elif "BRIDAL" in a.get("label", ""):
        L = ["bridal", ""]
    else:
        L = ["cafe", ""]
    c.set_source_surface(background(*L), 0, 0)
    c.paint()
    if a.get("kiss") == "1" or a.get("camera") == "1":
        frosted_panel(c, 0, 0, W, H, (0.9, 0.92, 0.95), 0.45)
    xs = {1: [540], 2: [330, 760]}[min(2, max(1, len(who)))]
    for cid, x in zip(who, xs):
        kw = {}
        if a.get("camera") == "1":
            kw["look"] = 0.0
        if "BRIDAL" in a.get("label", ""):          # wedding-day footage: match ep01's bridal suite
            if cid == "elena":
                kw["gown"] = True
            elif cid == "mark":
                kw["tie_override"] = draw.CHARS["jason"]["accent"]
        char(c, cid, 10, x, 880, 0.95, st, st.get("chars"), expr="smirk" if cid in ("mark", "elena") else "neutral", **kw)
    if a.get("money") == "1":
        for i in range(5):
            rect(c, 470 + i * 30, 1400 - i * 8, 160, 70, (0.55, 0.65, 0.5))
    if a.get("batteries") == "1":
        rrect(c, 300, 1350, 300, 160, 20, (0.85, 0.2, 0.2))
        for i in range(2):
            rect(c, 620 + i * 60, 1330 - 50 * ease(t / d), 30, 80, (0.85, 0.65, 0.1))
    if a.get("camera") == "1":
        rrect(c, 640, 1000, 220, 150, 20, (0.05, 0.05, 0.06))
        set_c(c, (0.1, 0.15, 0.35))
        c.arc(700, 1075, 50, 0, 2 * math.pi)
        c.fill()
        glow(c, 840, 1020, 30, (1, 0.15, 0.1), 0.9)
    # CCTV look: green-grey tint, scanlines, timestamp
    rect(c, 0, 0, W, H, (0.35, 0.5, 0.4), 0.28)
    for y in range(0, H, 6):
        rect(c, 0, y, W, 2, (0, 0, 0), 0.12)
    text(c, a.get("label", ""), 50, 110, 34, (1, 1, 1), font="Inter")
    ts = a.get("date", "") or "CAM 02"
    text(c, ts, 50, 160, 34, (1, 1, 0.6) if a.get("date") else (1, 1, 1))
    glow(c, 1000, 100, 24, (1, 0.1, 0.1), 0.9 if int(t * 2) % 2 == 0 else 0.3)
    if a.get("date") and t > 0.6:
        k = ease((t - 0.6) / 0.3)
        set_c(c, (1, 0.85, 0.1), k)
        c.set_line_width(6)
        c.rectangle(40, 120, 300, 56)
        c.stroke()


def I_frosted(c, a, t, d, ep, st):
    c.set_source_surface(background("hall" if a.get("pair") == "kiss" else "interview"), 0, 0)
    c.paint()
    rect(c, 0, 0, W, H, (0.92, 0.9, 0.86), 0.7)
    set_c(c, (0.2, 0.18, 0.2), 0.55)
    if a.get("pair") == "kiss":
        k = ease(t / 1.2)
        for sx, lean in ((-1, 1), (1, -1)):
            c.save()
            c.translate(540 + sx * (200 - 110 * k), 760)
            c.arc(0, 0, 110, 0, 2 * math.pi)
            c.fill()
            c.rectangle(-170, 140, 340, 1100)
            c.fill()
            c.restore()
    else:
        c.arc(540, 760, 110, 0, 2 * math.pi)
        c.fill()
        c.rectangle(370, 900, 340, 1100)
        c.fill()
        c.rectangle(680, 1020, 60, 40)
        c.fill()
    frosted_panel(c, 0, 0, W, H, (1, 1, 1), 0.25)


def I_banner(c, a, t, d, ep, st):
    vgrad(c, (0.85, 0.75, 0.55), (0.6, 0.5, 0.35))
    c.save()
    c.translate(540, 950)
    c.rotate(-0.03)
    rect(c, -480, -620, 960, 1240, (0.96, 0.94, 0.88))
    text(c, "PAY THE 37", 0, -470, 110, (0.75, 0.15, 0.1), font="Anton", bold=False, align="c")
    rnd = random.Random(3)
    first = ["Ade", "Tom", "Marta", "Kofi", "Sean", "Priya", "Lech", "Dee", "Ola", "Ray", "Femi", "Jo", "Ali"]
    for i in range(37):
        x, y = -420 + (i % 4) * 230, -330 + (i // 4) * 92
        text(c, first[i % len(first)] + " " + chr(65 + rnd.randint(0, 25)) + ".", x, y, 34, (0.2, 0.2, 0.25), bold=False)
    c.restore()
    set_c(c, rgb("#D9A441"))
    c.set_line_width(16)
    c.move_to(0, 1700)
    c.line_to(W, 1640)
    c.stroke()


def I_waves(c, a, t, d, ep, st):
    vgrad(c, (0.08, 0.1, 0.07), (0.03, 0.04, 0.03))
    for k, (y, col, lab) in enumerate(((650, (0.4, 0.9, 0.5), "TAKE 1 - AWARD NIGHT (cut)"),
                                       (1200, (0.95, 0.75, 0.3), "TAKE 2 - AWARD NIGHT (original)"))):
        text(c, lab, 80, y - 220, 36, col)
        set_c(c, col)
        for i in range(150):
            h = 160 * abs(math.sin(i * 0.17 + k)) * abs(math.sin(i * 0.043 + 0.5))
            if k == 0 and 70 < i < 80:
                h = 2
            c.rectangle(80 + i * 6, y - h, 4, 2 * h)
        c.fill()
    x = 80 + (t / d) * 900
    rect(c, x, 380, 4, 1100, (1, 1, 1), 0.8)


def I_recbutton(c, a, t, d, ep, st):
    vgrad(c, (0.15, 0.16, 0.12), (0.05, 0.05, 0.04))
    rect(c, 0, 700, W, 900, (0.12, 0.12, 0.1))
    for i in range(8):
        rect(c, 80 + i * 120, 820, 60, 300, (0.2, 0.2, 0.18))
        rrect(c, 80 + i * 120, 900 + (i * 37 % 150), 60, 40, 6, (0.7, 0.7, 0.68))
    pressed = t > 0.7
    rrect(c, 420, 1250, 240, 160, 30, (0.25, 0.25, 0.24))
    set_c(c, (0.9, 0.12, 0.1) if pressed else (0.45, 0.1, 0.1))
    c.arc(540, 1330, 55, 0, 2 * math.pi)
    c.fill()
    if pressed:
        glow(c, 540, 1330, 160, (1, 0.1, 0.1), 0.6)
    sk = rgb("#DFB28E")
    k = ease(t / 0.7)
    rrect(c, 480, 1500 - 160 * k, 130, 360, 60, sk)


def I_coin(c, a, t, d, ep, st):
    vgrad(c, (0.36, 0.22, 0.13), (0.2, 0.12, 0.07))
    k = ease(t / 0.8)
    c.save()
    c.translate(540, 1300 - 300 * k)
    c.scale(math.cos(t * 7) if t < 0.8 else 1, 1)
    set_c(c, (0.85, 0.72, 0.35))
    c.arc(0, 0, 200, 0, 2 * math.pi)
    c.fill()
    set_c(c, (0.7, 0.58, 0.25))
    c.arc(0, 0, 170, 0, 2 * math.pi)
    c.set_line_width(10)
    c.stroke()
    text(c, "£1", 0, 50, 150, (0.55, 0.42, 0.15), font="Anton", bold=False, align="c")
    c.restore()


def I_clock(c, a, t, d, ep, st):
    vgrad(c, (0.06, 0.05, 0.06), (0.2, 0.1, 0.05))
    rrect(c, 140, 700, 800, 400, 30, (0.02, 0.02, 0.02))
    hh, mm = a.get("time", "23:50").split(":")
    s = int(t) % 60
    col = (1, 0.3, 0.2)
    text(c, f"{hh}:{mm}:{s:02d}", 540, 960, 170, col, font="Oswald", bold=False, align="c")
    glow(c, 540, 900, 500, col, 0.12)


def I_counter(c, a, t, d, ep, st):
    vgrad(c, (0.05, 0.04, 0.05), (0.25, 0.12, 0.06))
    rrect(c, 140, 520, 800, 820, 30, (0.03, 0.03, 0.03))
    text(c, "LICENSED WORKERS ON SITE", 540, 640, 38, (1, 0.7, 0.3), align="c")
    n = int(a.get("n", 36))
    text(c, f"{n}/37", 540, 960, 230, (1, 0.25, 0.2), font="Oswald", bold=False, align="c")
    hh, mm, ss = a.get("time", "23:58:30").split(":")
    sec = int(ss) + int(t)
    m2 = int(mm) + sec // 60
    text(c, f"{hh}:{m2:02d}:{sec % 60:02d}", 540, 1200, 90, (1, 0.85, 0.5), font="Oswald", bold=False, align="c")


def I_card(c, a, t, d, ep, st):
    vgrad(c, (0.25, 0.14, 0.07), (0.1, 0.06, 0.04))
    c.save()
    c.translate(540, 900)
    flip = min(1, t / 0.6)
    c.scale(abs(math.cos(flip * math.pi)) + 0.02, 1)
    rrect(c, -380, -240, 760, 480, 30, (0.95, 0.95, 0.92))
    if flip > 0.5:
        for i in range(24):
            if (i * 7) % 3:
                rect(c, -320 + i * 26, -80, 16, 160, (0.05, 0.05, 0.05))
        set_c(c, (0.6, 0.1, 0.1))
        c.set_line_width(4)
        c.move_to(-50, -200)
        c.line_to(30, 0)
        c.line_to(-20, 200)
        c.stroke()
    else:
        text(c, "LICENSED WORKER", 0, -150, 44, (0.1, 0.1, 0.1), align="c")
        text(c, "ARTHUR WARD", 0, 40, 64, (0.1, 0.1, 0.1), font="Oswald", bold=False, align="c")
    c.restore()
    if t > 0.9:
        k = ease((t - 0.9) / 0.5)
        rrect(c, 400, 1300 - 120 * k, 280, 200, 100, rgb("#E0B697"))


def I_black(c, a, t, d, ep, st):
    rect(c, 0, 0, W, H, (0, 0, 0))
    for i in range(6):
        if t > 0.8 + i * 0.12:
            glow(c, 150 + i * 160, 1100 + (i * 97 % 300), 60, (0.6, 0.75, 1), 0.7)


def I_offer(c, a, t, d, ep, st):
    vgrad(c, (0.7, 0.72, 0.75), (0.45, 0.47, 0.5))
    c.save()
    c.translate(540, 1000 - 80 * ease(t / 0.8))
    c.rotate(0.05)
    rect(c, -380, -520, 760, 1040, (0.98, 0.98, 0.97))
    text(c, "OFFER TO PURCHASE", 0, -420, 48, (0.1, 0.1, 0.15), align="c")
    text(c, "EASTGATE SHIPYARD", 0, -350, 38, (0.3, 0.3, 0.35), align="c", bold=False)
    for i in range(7):
        rect(c, -320, -260 + i * 60, 640 - (i % 3) * 80, 14, (0.75, 0.75, 0.78))
    text(c, "Buyer: C. M.", -320, 260, 36, (0.1, 0.1, 0.15))
    c.restore()
    draw.draw_hand_ring(c, 180, 1450, 1.4, ring=True, skin="#EFCDB4", sleeve="#4C6789", angle=-0.25)
    glow(c, 340, 1330, 140, EMERALD, 0.4)


def I_grave(c, a, t, d, ep, st):
    """Elena's headstone, close, in the rain. tie=1: Jason lays the wedding tie on it."""
    vgrad(c, (0.4, 0.43, 0.48), (0.25, 0.3, 0.26))
    rect(c, 0, 1350, W, 570, (0.24, 0.3, 0.24))
    set_c(c, (0.74, 0.74, 0.73))
    c.move_to(200, 1420)
    c.line_to(200, 700)
    c.arc(540, 700, 340, math.pi, 2 * math.pi)
    c.line_to(880, 1420)
    c.close_path()
    c.fill()
    set_c(c, (0, 0, 0), 0.12)
    c.rectangle(820, 600, 60, 820)
    c.fill()
    text(c, "IN MEMORY OF", 540, 640, 40, (0.32, 0.32, 0.34), bold=False, align="c")
    text(c, "ELENA WARD", 540, 790, 96, (0.22, 0.22, 0.24), font="Oswald", bold=False, align="c")
    text(c, "1997  -  2045", 540, 890, 48, (0.3, 0.3, 0.32), bold=False, align="c")
    rect(c, 140, 1400, 800, 70, (0.62, 0.62, 0.61))
    for i in range(7):                                   # white lilies at the foot
        glow(c, 300 + i * 80, 1380 - (i % 2) * 30, 34, (0.97, 0.97, 0.94), 0.9)
    if a.get("tie") == "1":
        # the champagne wedding tie, laid across the foot of the stone
        k = ease((t - 0.3) / 1.4)
        tie = rgb(draw.CHARS["jason"]["accent"])
        cx, cy = 600 - 60 * k, 1060 + 320 * k
        c.save()
        c.translate(cx, cy)
        c.rotate(-0.5 - 1.0 * k)
        set_c(c, (0, 0, 0), 0.25 * k)                    # its shadow on the plinth
        c.move_to(-26 + 10, -200 + 14)
        c.line_to(26 + 10, -200 + 14)
        c.line_to(50 + 10, 170 + 14)
        c.line_to(10, 220 + 14)
        c.line_to(-50 + 10, 170 + 14)
        c.close_path()
        c.fill()
        c.move_to(-26, -200)                             # blade
        c.line_to(26, -200)
        c.line_to(50, 170)
        c.line_to(0, 220)
        c.line_to(-50, 170)
        c.close_path()
        set_c(c, tie)
        c.fill_preserve()
        c.save()
        c.clip()
        for kk in range(-8, 9):                          # woven diagonal stripes
            set_c(c, dark(tie, 0.2), 0.6)
            c.move_to(-80, kk * 44)
            c.line_to(80, kk * 44 - 60)
            c.line_to(80, kk * 44 - 46)
            c.line_to(-80, kk * 44 + 14)
            c.close_path()
            c.fill()
        c.restore()
        set_c(c, dark(tie, 0.3))                         # knot
        c.move_to(-34, -260)
        c.line_to(34, -260)
        c.line_to(24, -200)
        c.line_to(-24, -200)
        c.close_path()
        c.fill()
        set_c(c, dark(tie, 0.12))                        # loose neck loop
        c.set_line_width(14)
        c.move_to(-30, -258)
        c.curve_to(-120, -330, -90, -420, 0, -430)
        c.curve_to(90, -420, 120, -330, 30, -258)
        c.stroke()
        c.restore()
        if k < 0.97:
            sk = draw.CHARS["jason"]["look"]["skin"]
            sl = draw.catalog(draw.goodness("jason", ep))["hex"]
            draw.draw_hand_ring(c, cx + 80, cy - 150, 1.2, ring=True, skin=sk, sleeve=sl, angle=1.4)
    if a.get("caption"):                                 # below the series title box
        rrect(c, 290, 330, 500, 80, 10, (0, 0, 0), 0.6)
        text(c, a["caption"], 540, 385, 40, (1, 1, 1), font="Oswald", bold=False, align="c")
    rain(c, t)


def I_fates(c, a, t, d, ep, st):
    """Where they are now: one row per character, revealed in turn. rows=cid|NAME|line|dead"""
    vgrad(c, (0.1, 0.11, 0.14), (0.04, 0.04, 0.06))
    if a.get("title"):
        text(c, a["title"], 540, 300, 54, (0.85, 0.85, 0.9), font="Oswald", bold=False, align="c")
    rows = [r.split("|") for r in a.get("rows", "").split(";") if r]
    n = len(rows)
    step = max(0.6, (d - 1.0) / max(n, 1))
    y0 = 380
    rh = min(230, (1560 - y0) / max(n, 1))
    for i, r in enumerate(rows):
        cid, name, line, dead = (r + ["0"])[:4]
        k = ease((t - 0.2 - i * step) / 0.4)
        if k <= 0:
            continue
        y = y0 + i * rh
        c.save()
        c.translate(60 * (1 - k), 0)
        c.push_group()
        rrect(c, 70, y, 940, rh - 20, 18, (1, 1, 1), 0.06)
        c.save()
        rrect(c, 90, y + 14, rh - 48, rh - 48, 14, (0.2, 0.21, 0.24))
        c.new_path()
        c.rectangle(90, y + 14, rh - 48, rh - 48)
        c.clip()
        draw.draw_character(c, cid, ep, 90 + (rh - 48) / 2, y + 14 + (rh - 48) * 0.42, (rh - 48) / 420,
                            dict(expr="neutral", blink=0, look=0.0))
        if dead == "1":                                   # the dead are shown in black and white
            c.set_operator(cairo.OPERATOR_HSL_SATURATION)
            set_c(c, (0.5, 0.5, 0.5))
            c.paint()
            c.set_operator(cairo.OPERATOR_OVER)
        c.restore()
        tx = 90 + rh - 20
        text(c, name + ("   †" if dead == "1" else ""), tx, y + 70, 44, (1, 1, 1), font="Oswald", bold=False)
        yy = y + 120
        for ln in wrap(c, line, 32, 1000 - tx - 10):
            text(c, ln, tx, yy, 32, (0.78, 0.8, 0.85), bold=False)
            yy += 40
        c.pop_group_to_source()
        c.paint_with_alpha(k)
        c.restore()


def rain(c, t):
    rnd = random.Random(int(t * 12))
    c.set_line_width(2)
    for _ in range(90):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        set_c(c, (0.85, 0.9, 1), 0.25)
        c.move_to(x, y)
        c.line_to(x - 10, y + 70)
        c.stroke()


INSERTS = {k[2:]: v for k, v in globals().items() if k.startswith("I_")}
