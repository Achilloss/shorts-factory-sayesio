"""Episode 2 — The Old Man Who Came at the Same Time Every Day (stick-figure story, English, ~64 s)."""
import math
import cairo
from engine import stick as S
from engine.stick import W, H, INK, RED

SLUG = "ayni_saatte_gelen_adam"
TITLE = "The Old Man Who Ordered Two Coffees"
DESCRIPTION = "For two years, the same old man came into our café at 3:10. Two coffees. He only drank one..."
VOICES = dict(n=dict(voice="en-US-AvaNeural", rate="+4%", pitch="+0Hz"),
              k=dict(voice="en-US-JennyNeural", rate="-4%", pitch="-2Hz"))
CAPTION_SPEAKERS = ("n", "k")
TARGET = 61.5
GROUND = 1330
# warmer major-ish loop: C - G - Am - F
PROG = [(48, [48, 52, 55]), (55, [55, 59, 62]), (57, [57, 60, 64]), (53, [53, 57, 60])]
HASHTAGS = "#story #emotional #love #coffee #storytime #shorts #stickfigure #wholesome"

WALL = (0.94, 0.89, 0.81)
FLOOR = (0.84, 0.76, 0.66)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def ramp(t, t0, d=0.4):
    return ease((t - t0) / d)


def pop(t, t0, d=0.35):
    x = min(max((t - t0) / d, 0.0), 1.0)
    return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2 if x < 1 else 1.0


def label(c, s, t, y=330, size=64):
    S.text(c, s, W / 2, y, size, font="Caveat", col=(0.35, 0.25, 0.15), alpha=ramp(t, 0.15, 0.5))


# ------------------------------------------------------------------ set pieces
def clock(c, x, y, r, minutes, key="clk"):
    """minutes = minutes after midnight (3:10 → 190)."""
    S.wcircle(c, x, y, r, w=7, fill=(1, 0.99, 0.95), key=(key, "f"))
    for i in range(12):
        a = i * math.pi / 6
        S.wline(c, [(x + math.sin(a) * r * 0.78, y - math.cos(a) * r * 0.78),
                    (x + math.sin(a) * r * 0.9, y - math.cos(a) * r * 0.9)], w=4, key=(key, "m", i))
    ha = (minutes / 60 % 12) / 12 * 2 * math.pi
    ma = (minutes % 60) / 60 * 2 * math.pi
    S.wline(c, [(x, y), (x + math.sin(ha) * r * 0.5, y - math.cos(ha) * r * 0.5)], w=8, key=(key, "h"))
    S.wline(c, [(x, y), (x + math.sin(ma) * r * 0.78, y - math.cos(ma) * r * 0.78)], w=5, col=RED, key=(key, "mn"))
    c.set_source_rgb(*INK); c.arc(x, y, 7, 0, 2 * math.pi); c.fill()


def cafe(c, t, minutes=190, rain=False, window=True, clk=True, lamp=True):
    if S.STYLE in ("sketch", "watercolor", "comic"):
        c.set_source_rgba(*S.style_fill(WALL)[:3], 0.85); c.rectangle(0, 400, W, GROUND - 400); c.fill()
        c.set_source_rgba(*S.style_fill(FLOOR)[:3], 0.9); c.rectangle(0, GROUND, W, H - GROUND); c.fill()
    elif S.STYLE == "silhouette":
        c.set_source_rgba(*S.SIL, 1); c.rectangle(0, GROUND, W, H - GROUND); c.fill()
    for i in range(10):            # floor boards
        S.wline(c, [(i * 120 - 40, GROUND + 4), (i * 120 - 160, H)], w=3, col=(0.7, 0.6, 0.5), key=("fb", i))
    S.wline(c, [(0, 400), (W, 402)], w=6, key="ceil")
    S.text(c, "Rose Café", 300, 470, 64, font="Caveat", col=(0.55, 0.3, 0.25))
    if window:
        wx0, wy0, ww, wh = 580, 500, 420, 430
        sky = (0.62, 0.67, 0.72) if rain else (0.82, 0.9, 0.97)
        S.wrect(c, wx0, wy0, ww, wh, w=9, fill=None if S.STYLE == "silhouette" else sky, key="win")
        if rain:
            c.save(); c.rectangle(wx0, wy0, ww, wh); c.clip()
            for i in range(26):
                rx = wx0 + (i * 53) % ww
                ry = wy0 + ((t * 900 + i * 97) % (wh + 80)) - 40
                c.set_source_rgba(0.9, 0.95, 1, 0.7); c.set_line_width(3)
                c.move_to(rx, ry); c.line_to(rx - 8, ry + 40); c.stroke()
            c.restore()
        elif S.STYLE != "silhouette":
            S.wcircle(c, wx0 + ww * 0.75, wy0 + wh * 0.25, 45, w=0, fill=(1, 0.9, 0.5, 0.8), key="sun")
        S.wline(c, [(wx0 + ww / 2, wy0), (wx0 + ww / 2, wy0 + wh)], w=7, key="wm")
        S.wline(c, [(wx0, wy0 + wh / 2), (wx0 + ww, wy0 + wh / 2)], w=7, key="wh")
    if clk:
        clock(c, 170, 600, 72, minutes)
    if lamp:
        S.wline(c, [(780, 402), (780, 760)], w=3, key="cord")
        S.wline(c, [(720, 820), (840, 820), (805, 760), (755, 760)], close=True, w=5, fill=(0.85, 0.55, 0.25), key="shade")
        g = cairo.RadialGradient(780, 900, 10, 780, 900, 320)
        g.add_color_stop_rgba(0, 1, 0.9, 0.6, 0.35); g.add_color_stop_rgba(1, 1, 0.9, 0.6, 0)
        c.set_source(g); c.arc(780, 900, 320, 0, 2 * math.pi); c.fill()


def table(c, x, key="tb"):
    top = GROUND - 230
    S.wline(c, [(x - 150, top), (x + 150, top)], w=14, key=(key, "top"))
    S.wline(c, [(x, top), (x, GROUND - 6)], w=10, key=(key, "leg"))
    S.wline(c, [(x - 70, GROUND - 4), (x + 70, GROUND - 4)], w=10, key=(key, "base"))
    return top


def chair(c, x, facing, key="ch", alpha=1.0):
    """facing = +1: sitter faces right (back rest on the left)."""
    seat = GROUND - 150
    bx = x - facing * 55
    S.wline(c, [(x - 60, seat), (x + 60, seat)], w=9, key=(key, "s"), alpha=alpha)
    S.wline(c, [(bx, seat), (bx, seat - 190)], w=9, key=(key, "b"), alpha=alpha)
    for s in (-1, 1):
        S.wline(c, [(x + s * 50, seat), (x + s * 55, GROUND)], w=7, key=(key, "l", s), alpha=alpha)


def cup(c, x, y, steam=1.0, t=0.0, key="cup", alpha=1.0):
    S.wline(c, [(x - 42, y), (x + 42, y)], w=6, key=(key, "saucer"), alpha=alpha)
    S.wline(c, [(x - 28, y - 4), (x + 28, y - 4), (x + 22, y - 50), (x - 22, y - 50)], close=True, w=5,
            fill=(1, 0.99, 0.96), key=(key, "c"), alpha=alpha)
    S.wcircle(c, x + 30, y - 28, 12, w=5, key=(key, "h"), a0=-math.pi / 2, a1=math.pi / 2, alpha=alpha)
    if steam > 0.02:
        for i in (-1, 0, 1):
            pts = []
            for k in range(12):
                f = k / 11
                pts.append((x + i * 14 + 9 * math.sin(f * 6 + t * 3 + i), y - 60 - f * 90))
            c.new_path(); c.move_to(*pts[0])
            for p in pts[1:]:
                c.line_to(*p)
            sc_ = (0.55, 0.5, 0.45) if S.STYLE in ("sketch", "watercolor", "comic") else (0.95, 0.95, 0.95)
            c.set_source_rgba(*sc_, 0.45 * steam * alpha); c.set_line_width(4); c.stroke()


def counter(c, x0=40, x1=420, key="ct"):
    top = GROUND - 280
    S.wrect(c, x0, top, x1 - x0, 280, w=7, fill=(0.6, 0.42, 0.28), key=(key, "f"))
    S.wline(c, [(x0 - 15, top), (x1 + 15, top)], w=12, key=(key, "t"))
    S.wrect(c, x0 + 40, top - 150, 120, 150, w=6, fill=(0.55, 0.57, 0.6), key=(key, "mach"))
    S.wcircle(c, x0 + 100, top - 105, 18, w=4, fill=(0.85, 0.3, 0.2), key=(key, "btn"))
    cup(c, x0 + 260, top - 4, steam=0, key=(key, "cup"))


def seated(c, x, facing, kind, t, face="softsmile", key="p", alpha=1.0, talk=False, arm=None, lean=6):
    hip = (x, GROUND - 150)
    reach = (70, 100) if facing > 0 else (-70, -100)
    rest = (-15, -5) if facing > 0 else (15, 5)
    pose = dict(la=rest if facing > 0 else reach, ra=reach if facing > 0 else rest, ll=(0, 0), rl=(0, 0))
    if arm:
        pose.update(arm)
    mo = 0.0
    if talk:
        mo = max(0.0, math.sin(t * 11)) * 0.8 * (0.5 + 0.5 * math.sin(t * 2.3))
    return S.person(c, hip[0], hip[1], 150, kind=kind, pose=pose, face=face, look=facing, sit="chair", t=t,
                    key=key, alpha=alpha, lean=lean * facing, mouth_open=mo)


def walk(c, x, kind, t, u=180, face="neutral", key="wk", look=1, lean=0, extra=None):
    ph = math.sin(t * 6)
    pose = dict(la=(-20 * ph, -10 * ph), ra=(20 * ph, 10 * ph), ll=(22 * ph, 10 * ph), rl=(-22 * ph, -10 * ph))
    if extra:
        pose.update(extra)
    return S.person(c, x, GROUND - u * 0.85 - 30 + 4 * abs(ph), u, kind=kind, pose=pose, face=face, look=look, t=t,
                    key=key, lean=lean)


def photo(c, x, y, w, h, t, alpha=1.0, rot=-3):
    """Old sepia photo: a young couple at the same café table."""
    c.save(); c.translate(x, y); c.rotate(math.radians(rot))
    S.wrect(c, -w / 2 - 18, -h / 2 - 18, w + 36, h + 60, w=6, fill=(0.99, 0.98, 0.94), key="phf", alpha=alpha)
    S.wrect(c, -w / 2, -h / 2, w, h, w=4, fill=(0.86, 0.74, 0.56), key="php", alpha=alpha)
    s = w / 760
    c.save(); c.scale(s, s)
    gy = h / 2 / s - 20
    S.wline(c, [(-90, gy - 230), (90, gy - 230)], w=14, key="pt", alpha=alpha)
    S.wline(c, [(0, gy - 230), (0, gy)], w=10, key="ptl", alpha=alpha)
    S.person(c, -190, gy - 150, 150, kind="father", pose=dict(la=(-15, -5), ra=(70, 100), ll=(0, 0), rl=(0, 0)),
             face="smile", look=1, sit="chair", t=t, key="py1", alpha=alpha)
    S.person(c, 190, gy - 150, 150, kind="woman", pose=dict(la=(-70, -100), ra=(15, 5), ll=(0, 0), rl=(0, 0)),
             face="smile", look=-1, sit="chair", t=t, key="py2", alpha=alpha)
    S.heart(c, 0, gy - 420, 40, key="phh", alpha=alpha)
    c.restore()
    S.text(c, "1971", w / 2 - 30, h / 2 + 32, 44, font="Caveat", col=(0.3, 0.3, 0.4), align="right", alpha=alpha)
    c.restore()


# ------------------------------------------------------------------ scenes
def s_hook(c, t, T, cue):
    cafe(c, t)
    table(c, 780)
    chair(c, 640, 1, key="c1"); chair(c, 920, -1, key="c2")
    x = 60 + 330 * ease(t / (T * 0.8))
    walk(c, x, "oldman", t, u=175, face="softsmile", key="om", lean=8)


def o_hook(c, t, T, cue):
    a = pop(t, 0.05, 0.4)
    c.save(); c.translate(W / 2, 250); c.scale(a, a); c.translate(-W / 2, -250)
    S.text(c, "3:10 PM", W / 2, 175, 140, col=RED, outline=16, outline_col=(1, 0.98, 0.94))
    S.text(c, "TWO COFFEES. ONE MAN.", W / 2, 262, 62, col=INK, outline=12, outline_col=(1, 0.98, 0.94))
    c.restore()


def s_coffees(c, t, T, cue):
    cafe(c, t)
    top = table(c, 780)
    chair(c, 920, -1, key="c2")
    chair(c, 640, 1, key="c1")
    seated(c, 630, 1, "oldman", t, face="softsmile", key="om")
    cold = cue("cold") or T * 0.8
    cup(c, 720, top - 8, steam=1, t=t, key="cA")
    cup(c, 850, top - 8, steam=1 - ramp(t, cold - 1.0, 1.5), t=t, key="cB")
    other = cue("other")
    if other is not None:
        k = ramp(t, other, 0.6)
        if k > 0:
            S.wcircle(c, 850, top - 60, 85, w=6, col=RED, key="circ", a0=-math.pi / 2, a1=-math.pi / 2 + 2 * math.pi * k)


def s_counter(c, t, T, cue):
    cafe(c, t)
    S.person(c, 230, GROUND - 230, 175, kind="barista", look=1, face="neutral", t=t, key="ba",
             pose=dict(la=(20, 80), ra=(30, 90), ll=(-8, -4), rl=(8, 4)))
    counter(c)
    top = table(c, 780)
    chair(c, 920, -1, key="c2")
    chair(c, 640, 1, key="c1")
    seated(c, 630, 1, "oldman", t, face="softsmile", key="om", talk=t < (cue("tip") or T * 0.6))
    cup(c, 720, top - 8, steam=0.6, t=t, key="cA")
    cup(c, 850, top - 8, steam=0, t=t, key="cB")
    tp = cue("tip")
    if tp is not None and t > tp:
        p = pop(t, tp, 0.3)
        for i in range(3):
            S.wcircle(c, 770 + i * 22, top - 12, 12 * p, w=3, fill=(0.95, 0.75, 0.25), key=("coin", i))
    if cue("never") is not None:
        S.text(c, "?", 330, 760, 110, font="Caveat", col=RED, alpha=ramp(t, cue("never"), 0.3))


def s_empty(c, t, T, cue):
    cafe(c, t, rain=True)
    S.text(c, "Tuesday", 170, 740, 64, font="Caveat", col=(0.35, 0.25, 0.15), alpha=ramp(t, 0.15, 0.5))
    S.person(c, 230, GROUND - 230, 175, kind="barista", look=1, face="sad", t=t, key="ba")
    counter(c)
    table(c, 780)
    chair(c, 920, -1, key="c2")
    chair(c, 640, 1, key="c1")


def s_wait(c, t, T, cue):
    spin = 190 + 60 * 26 * ramp(t, 0.2, T * 0.9)          # a whole day passes on the clock
    cafe(c, t, minutes=spin, rain=True)
    top = table(c, 780)
    chair(c, 920, -1, key="c2")
    chair(c, 640, 1, key="c1")
    made = cue("made") or T * 0.4
    if t > made - 0.3:
        cool = 1 - ramp(t, made + 1.0, 2.0)
        cup(c, 720, top - 8, steam=cool, t=t, key="cA", alpha=ramp(t, made - 0.3, 0.3))
        cup(c, 850, top - 8, steam=cool, t=t, key="cB", alpha=ramp(t, made - 0.1, 0.3))
    S.person(c, 380, GROUND - 165, 185, kind="barista", look=1, face="sad", t=t, key="ba",
             pose="offer" if t < made + 0.5 else "sad")


def door(c, x0, open_, key="door"):
    S.wrect(c, x0, GROUND - 520, 230, 520, w=8, fill=(0.95, 0.95, 0.9), key=(key, "fr"))
    w = 230 * (1 - 0.75 * open_)
    S.wrect(c, x0, GROUND - 515, w, 512, w=7, fill=(0.45, 0.6, 0.55), key=(key, "d"))
    if open_ < 0.6:
        S.wcircle(c, x0 + w - 30, GROUND - 260, 11, w=4, fill=(0.95, 0.75, 0.25), key=(key, "kn"))


def s_door(c, t, T, cue):
    cafe(c, t, rain=False, clk=False)
    clock(c, 470, 600, 64, 190)
    bell = cue("bell") or T * 0.3
    op = ramp(t, bell - 0.1, 0.5)
    door(c, 40, op)
    sw = math.sin((t - bell) * 18) * math.exp(-max(t - bell, 0) * 2.5) * 30 if t > bell else 0
    c.save(); c.translate(155, GROUND - 540); c.rotate(math.radians(sw))
    S.wline(c, [(0, 0), (0, 30)], w=3, key="bstr")
    S.wline(c, [(-22, 70), (-14, 32), (14, 32), (22, 70)], close=True, w=4, fill=(0.95, 0.75, 0.25), key="bell")
    c.restore()
    top = table(c, 780)
    chair(c, 920, -1, key="c2")
    chair(c, 640, 1, key="c1")
    cup(c, 720, top - 8, steam=0, t=t, key="cA")
    cup(c, 850, top - 8, steam=0, t=t, key="cB")
    who = cue("woman") or T * 0.7
    if t > bell + 0.2:
        x = 150 + 260 * ease((t - bell - 0.2) / 1.6)
        r = walk(c, x, "daughter", t if t < bell + 1.8 else 0, u=170, face="sad", key="dg",
                 extra=dict(ra=(60, 100)) if t > bell + 1.8 else None)
    if t > bell + 0.4:
        S.text(c, "!", 360, 760, 100, font="Caveat", col=RED, alpha=ramp(t, who - 0.3, 0.3) * (1 - ramp(t, who + 1.2, 0.3)))


def s_photo(c, t, T, cue):
    cafe(c, t, clk=False)
    top = table(c, 780)
    chair(c, 640, 1, key="c1")
    chair(c, 920, -1, key="c2")
    seated(c, 930, -1, "daughter", t, face="softsmile", key="dg")
    cup(c, 720, top - 8, steam=0, t=t, key="cA")
    cup(c, 850, top - 8, steam=0, t=t, key="cB")
    tb = cue("table") or T * 0.5
    p = pop(t, tb - 1.2, 0.45)
    if p > 0.02:
        c.save(); c.translate(400, 760); c.scale(p, p); c.translate(-400, -760)
        photo(c, 400, 760, 500, 380, t)
        c.restore()


def s_ghost(c, t, T, cue):
    cafe(c, t, clk=False)
    top = table(c, 780)
    chair(c, 920, -1, key="c2")
    chair(c, 640, 1, key="c1")
    seated(c, 630, 1, "oldman", t, face="softsmile", key="om", talk=True)
    cup(c, 720, top - 8, steam=1, t=t, key="cA")
    cup(c, 850, top - 8, steam=1, t=t, key="cB")
    a = 0.45 * ramp(t, (cue("coffee") or T * 0.6) - 0.6, 1.0)
    if a > 0:
        seated(c, 930, -1, "woman", t, face="smile", key="gw", alpha=a)


def s_twist(c, t, T, cue):
    cafe(c, t, clk=False)
    top = table(c, 780)
    chair(c, 920, -1, key="c2")
    chair(c, 640, 1, key="c1")
    put = cue("today") or T * 0.6
    S.person(c, 400, GROUND - 160, 175, kind="daughter", look=1, face="sad", t=t, key="dg", tears=0.6,
             pose="offer" if put - 0.5 < t < put + 1.2 else "sad")
    if t > put:
        cup(c, 720, top - 8, steam=1, t=t, key="cA", alpha=ramp(t, put, 0.3))
        cup(c, 850, top - 8, steam=1, t=t, key="cB", alpha=ramp(t, put + 0.25, 0.3))
    both = cue("both") or T * 0.85
    a = 0.42 * ramp(t, both - 0.2, 1.2)
    if a > 0:
        seated(c, 630, 1, "oldman", t, face="smile", key="g1", alpha=a)
        seated(c, 930, -1, "woman", t, face="smile", key="g2", alpha=a)
        for i in range(4):
            p = ((t - both) * 0.3 + i / 4) % 1.0
            S.heart(c, 780 + 60 * math.sin(i * 2 + t), top - 120 - p * 380, 18, key=("gh", i),
                    alpha=a * 1.8 * math.sin(math.pi * p))


def s_end(c, t, T, cue):
    cafe(c, t, minutes=190)
    top = table(c, 780)
    chair(c, 920, -1, key="c2")
    chair(c, 640, 1, key="c1")
    pour = cue("pour") or T * 0.4
    if t > pour:
        cup(c, 720, top - 8, steam=1, t=t, key="cA", alpha=ramp(t, pour, 0.3))
        cup(c, 850, top - 8, steam=1, t=t, key="cB", alpha=ramp(t, pour + 0.3, 0.3))
    S.person(c, 420, GROUND - 165, 185, kind="barista", look=1, face="softsmile", t=t, key="ba",
             pose="offer" if pour - 0.4 < t < pour + 1.4 else "stand")


def o_end(c, t, T, cue):
    a = ramp(t, T - 2.6, 0.7)
    if a > 0:
        S.text(c, "Some tables are", W / 2, 160, 90, font="Caveat", col=INK, alpha=a, outline=12,
               outline_col=(1, 0.98, 0.94))
        S.text(c, "never really empty.", W / 2, 255, 90, font="Caveat", col=RED, alpha=ramp(t, T - 2.0, 0.7),
               outline=12, outline_col=(1, 0.98, 0.94))


# ------------------------------------------------------------------ script
# parts: (speaker, [(english voice + caption, turkish note), ...], pause). n = barista, k = daughter
SCENES = [
    dict(id="hook", parts=[("n", [("For two years, the same old man came into our café,", "İki yıl boyunca aynı yaşlı adam kafemize geldi,"),
                                  ("every day at exactly three ten.", "her gün tam 15:10'da.")], 0.25)],
         draw=s_hook, overlay=o_hook, cam=(420, 1120, 1.15, 1.25), tail=0.3, sfx=["boom", "tick"]),
    dict(id="coffees", parts=[("n", [("He always ordered two coffees.", "Hep iki kahve söylerdi."),
                                     ("He drank one. The other just sat there until it went cold.", "Birini içer, diğeri soğuyana kadar öylece dururdu.")], 0.2)],
         draw=s_coffees, cam=(780, 1080, 1.3, 1.45), tail=0.3, sfx=["clink@two", "clink@other"]),
    dict(id="counter", parts=[("n", [("I never asked why.", "Hiç nedenini sormadım."),
                                     ("He'd talk softly to the empty chair, leave a tip, and go.", "Boş sandalyeyle sessizce konuşur, bahşiş bırakıp giderdi.")], 0.2)],
         draw=s_counter, cam=(520, 1020, 1.15, 1.2), tail=0.3, sfx=["clink@tip"]),
    dict(id="empty", parts=[("n", [("Then one rainy Tuesday, three ten came, and he didn't.", "Sonra yağmurlu bir salı, saat 15:10 oldu ve o gelmedi.")], 0.3)],
         draw=s_empty, cam=(520, 1000, 1.15, 1.22), tail=0.6, sfx=["rain", "tick@ten"]),
    dict(id="wait", parts=[("n", [("Or the next day. I even made his two coffees, just in case.", "Ertesi gün de. Her ihtimale karşı iki kahvesini bile hazırladım.")], 0.2)],
         draw=s_wait, cam=(600, 1020, 1.18, 1.25), tail=0.3, sfx=["rain", "pour@made"]),
    dict(id="door", parts=[("n", [("Then, at three ten, the bell rang.", "Sonra saat 15:10'da kapının zili çaldı."),
                                  ("But it wasn't him. It was a young woman.", "Ama gelen o değildi. Genç bir kadındı.")], 0.25)],
         draw=s_door, cam=(420, 1020, 1.15, 1.22), tail=0.3, sfx=["jingle@bell"]),
    dict(id="photo", parts=[("k", [("My dad came here every day.", "Babam her gün buraya gelirdi."),
                                   ("This is the table where he met my mom.", "Annemle tanıştığı masa bu.")], 0.25)],
         draw=s_photo, cam=(620, 960, 1.12, 1.18), tail=0.3),
    dict(id="ghost", parts=[("k", [("She died two years ago.", "Annem iki yıl önce öldü."),
                                   ("He never stopped having coffee with her.", "Babam onunla kahve içmeyi hiç bırakmadı.")], 0.25)],
         draw=s_ghost, flash=True, cam=(780, 1080, 1.3, 1.45), tail=0.4),
    dict(id="twist", parts=[("k", [("He passed away last week.", "Babam geçen hafta vefat etti."),
                                   ("So today, I came to buy a coffee for both of them.", "Bugün ikisi için de bir kahve ısmarlamaya geldim.")], 0.35)],
         draw=s_twist, cam=(680, 1060, 1.2, 1.32), tail=1.2, quiet=True, sfx=["clink@today"]),
    dict(id="end", parts=[("n", [("Now, every day at three ten, I still pour two coffees,", "Artık her gün 15:10'da hâlâ iki kahve dolduruyorum"),
                                 ("and leave them on that table.", "ve o masaya bırakıyorum.")], 0.3)],
         draw=s_end, overlay=o_end, cam=(640, 1110, 1.15, 1.2), tail=2.4, sfx=["pour@pour"]),
]
