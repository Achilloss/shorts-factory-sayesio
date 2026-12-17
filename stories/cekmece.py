"""Episode 1 — The Drawer My Father Never Opened (stick-figure story, English, ~64 s)."""
import math
import cairo
from engine import stick as S
from engine.stick import W, H, INK, BLUE_INK, RED, GOLD

SLUG = "babamin_cekmecesi"
TITLE = "The Drawer My Father Never Opened"
NARR = dict(voice="en-US-AvaNeural", rate="+4%", pitch="+0Hz")
DAD = dict(voice="en-US-BrianMultilingualNeural", rate="-10%", pitch="-4Hz", fx="memory")
TARGET = 64.0
GROUND = 1330

HASHTAGS = "#story #emotional #father #dad #fatherdaughter #storytime #shorts #stickfigure"


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def ramp(t, t0, d=0.4):
    return ease((t - t0) / d)


def pop(t, t0, d=0.35):
    """0 → 1 with a little overshoot."""
    x = min(max((t - t0) / d, 0.0), 1.0)
    return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2 if x < 1 else 1.0


class mirror:
    def __init__(self, c, x):
        self.c, self.x = c, x

    def __enter__(self):
        self.c.save(); self.c.translate(self.x, 0); self.c.scale(-1, 1); self.c.translate(-self.x, 0)

    def __exit__(self, *a):
        self.c.restore()


def label(c, s, t, y=330, size=64):
    a = ramp(t, 0.15, 0.5)
    S.text(c, s, W / 2, y, size, font="Caveat", col=(0.35, 0.25, 0.15), alpha=a)


def jacket(c, x, y, key=0):
    S.wline(c, [(x - 70, y + 40), (x, y), (x + 70, y + 40)], w=5, key=(key, "hanger"))
    S.wline(c, [(x, y), (x, y - 25)], w=5, key=(key, "hook"))
    S.wline(c, [(x - 80, y + 40), (x + 80, y + 40), (x + 105, y + 330), (x - 105, y + 330)], close=True,
            w=6, fill=(0.3, 0.32, 0.36), key=(key, "coat"))
    S.wline(c, [(x, y + 45), (x, y + 330)], w=4, key=(key, "mid"))
    S.wrect(c, x + 30, y + 200, 55, 45, w=4, fill=(0.25, 0.27, 0.3), key=(key, "pocket"))


def envelope(c, x, y, s, key=0, alpha=1.0):
    S.wrect(c, x - s, y - s * 0.65, s * 2, s * 1.3, w=5, fill=(0.97, 0.94, 0.85), key=(key, "e"), alpha=alpha)
    S.wline(c, [(x - s, y - s * 0.65), (x, y + s * 0.1), (x + s, y - s * 0.65)], w=5, key=(key, "f"), alpha=alpha)
    S.wcircle(c, x, y + s * 0.1, s * 0.22, w=4, fill=RED, key=(key, "seal"), alpha=alpha)


def qmark(c, x, y, size, alpha=1.0):
    S.text(c, "?", x, y, size, font="Caveat", col=(0.75, 0.2, 0.2), alpha=alpha)


def handwrite(c, lines, x, y, size, prog, col=BLUE_INK, lh=1.3, align="center"):
    """Write-on effect: prog in [0, len(lines)] — each unit reveals one line left→right."""
    for i, s in enumerate(lines):
        p = min(max(prog - i, 0.0), 1.0)
        if p <= 0:
            continue
        w = S.text_width(c, s, size, font="Caveat")
        x0 = x - w / 2 if align == "center" else x
        yy = y + i * size * lh
        c.save()
        c.rectangle(x0 - 10, yy - size, (w + 20) * p, size * 1.5)
        c.clip()
        S.text(c, s, x0, yy, size, font="Caveat", col=col, align="left")
        c.restore()


# ------------------------------------------------------------------ scenes
def s_hook(c, t, T, cue):
    S.ground(c, GROUND)
    glow = 0.5 + 0.5 * math.sin(t * 3.0)
    S.dresser(c, 720, GROUND, 380, 430, glow=0.35 + 0.35 * glow, key="dr")
    S.person(c, 330, GROUND - 150, 210, kind="woman", look=1, face="sad", t=t, key="w")
    # dust motes in the light
    for i in range(10):
        px = 600 + (i * 53 % 240) + 12 * math.sin(t * 0.7 + i)
        py = 980 - ((t * 20 + i * 37) % 220)
        c.set_source_rgba(1, 0.9, 0.6, 0.5); c.arc(px, py, 3, 0, 2 * math.pi); c.fill()


def o_hook(c, t, T, cue):
    a = pop(t, 0.05, 0.4)
    c.save(); c.translate(W / 2, 330); c.scale(a, a); c.translate(-W / 2, -330)
    S.text(c, "30 YEARS", W / 2, 300, 150, col=RED, outline=16, outline_col=(1, 0.98, 0.94))
    S.text(c, "ONE LOCKED DRAWER", W / 2, 400, 70, col=INK, outline=12, outline_col=(1, 0.98, 0.94))
    c.restore()


def s_rule(c, t, T, cue):
    label(c, "years ago...", t)
    S.ground(c, GROUND)
    S.dresser(c, 790, GROUND, 330, 400, key="dr")
    turn = t > T * 0.55
    S.person(c, 250, GROUND - 255, 175, kind="father", pose="wag" if t > 0.5 else "stand", face="stern",
             look=1, t=t, key="dad", extra=dict(keychain=True))
    if not turn:
        S.person(c, 600, GROUND - 155, 100, kind="girl", pose="reach_up", look=1, face="neutral", t=t, key="g")
    else:
        S.person(c, 590, GROUND - 155, 100, kind="girl", pose="sad", look=-1, face="sad", t=t, key="g")
    if t > 0.5:
        S.text(c, "DON'T TOUCH!", 300, 690, 60, col=RED, alpha=ramp(t, 0.5, 0.25) * (1 - ramp(t, 2.6, 0.4)),
               outline=10, outline_col=(1, 0.98, 0.94))
    if cue("key") is not None:          # circle the key on his neck
        k = ramp(t, cue("key"), 0.6)
        if k > 0:
            S.wcircle(c, 250, GROUND - 255 - 175 + 175 * 0.4, 62, w=6, col=RED, key="kc",
                      a0=-math.pi / 2, a1=-math.pi / 2 + 2 * math.pi * k)


def s_silent(c, t, T, cue):
    label(c, "years ago...", t)
    S.ground(c, GROUND)
    S.armchair(c, 330, GROUND, 230, key="ch")
    S.person(c, 320, GROUND - 95, 160, kind="father", pose="hold", face="neutral", look=1, sit="chair", t=t, key="dad")
    S.newspaper(c, 420, GROUND - 230, 230, 270, rot=-4, key="np")
    hug = cue("hugged") or T * 0.5
    down = t > hug
    gx = 860 - 170 * ease(t / 1.4)
    if not down:
        r = S.person(c, gx, GROUND - 155, 100, kind="girl", pose="offer", look=-1, face="smile", t=t, key="g")
        hx, hy = r["hands"]["ra"]
        hx2, hy2 = r["hands"]["la"]
        S.child_drawing(c, gx - 95, GROUND - 230, 150, 115, kind="family", rot=6, key="cd")
    else:
        S.person(c, gx, GROUND - 155, 100, kind="girl", pose="sad", look=-1, face="sad", t=t, key="g", tilt=-12)
        S.child_drawing(c, gx + 50, GROUND - 25, 150, 115, kind="family", rot=80, key="cd")
    # the unsaid words
    if cue("love") is not None:
        a = ramp(t, cue("love") - 0.2, 0.3)
        S.wline(c, [(480, 640), (800, 640), (800, 760), (520, 760), (480, 800), (490, 760), (480, 760)], close=True,
                w=5, fill=(1, 1, 1), key="sb", alpha=a)
        S.heart(c, 640, 700, 34, key="sbh", alpha=a)
        S.wline(c, [(470, 630), (810, 800)], w=9, col=RED, key="x1", alpha=a)


def s_key(c, t, T, cue):
    S.ground(c, GROUND)
    S.wline(c, [(120, 520), (520, 520)], w=5, key="shelf", col=(0.55, 0.45, 0.35))
    jacket(c, 300, 560, key="jk")
    found = cue("key") or T * 0.45
    if t < found:
        with mirror(c, 560):
            S.person(c, 560, GROUND - 165, 200, kind="woman", pose="reach", look=1, face="sad", t=t, key="w")
    else:
        r = S.person(c, 600, GROUND - 165, 200, kind="woman", pose="hold_up", look=1, face="sad", t=t, key="w",
                     tears=0.6)
        hx, hy = r["hands"]["ra"]
        shake = 4 * math.sin(t * 38)
        S.draw_key(c, hx + 10 + shake, hy - 20, 70, rot=-60, key="k", shine=ramp(t, found, 0.5))


def s_expect(c, t, T, cue):
    S.ground(c, GROUND)
    S.person(c, 260, GROUND - 165, 200, kind="woman", look=1, face="neutral", t=t, key="w",
             pose=dict(la=(-15, -6), ra=(35, 175), ll=(-10, -6), rl=(10, 6)))
    a = pop(t, 0.1, 0.4)
    c.save(); c.translate(640, 720); c.scale(a, a); c.translate(-640, -720)
    S.bubble(c, 640, 720, 680, 520, tail=(330, 880), key="bb")
    c.restore()
    t1 = cue("money") or 0.4
    t2 = cue("secret") or T * 0.45
    t3 = cue("life") or T * 0.7
    for i, (dx, dy, r) in enumerate(((-150, -100, -12), (-70, -60, 8), (-175, 20, 15))):
        p = pop(t, t1 + i * 0.12, 0.3)
        if p > 0.02:
            S.banknote(c, 640 + dx, 720 + dy + 6 * math.sin(t * 2 + i), 70 * p, rot=r, key=("bn", i))
    p = pop(t, t2, 0.35)
    if p > 0.02:
        envelope(c, 780, 640, 75 * p, key="env")
        qmark(c, 860, 600, 90 * p)
    p = pop(t, t3, 0.35)
    if p > 0.02:
        c.save(); c.translate(720, 800); c.scale(p, p)
        S.person(c, -40, 60, 60, kind="woman", look=1, face="smile", t=t, key="o1", alpha=0.8)
        S.person(c, 40, 80, 40, kind="girl", look=-1, face="smile", t=t, key="o2", alpha=0.8)
        c.restore()
        qmark(c, 830, 790, 80 * p)


def s_open(c, t, T, cue):
    S.ground(c, GROUND)
    turn = cue("turned") or 0.8
    opn = (cue("out") or T * 0.4) - 0.2
    fly = cue("drawing") or T * 0.7
    lock_open = ramp(t, turn, 0.25)
    lock_alpha = 1 - ramp(t, turn + 0.5, 0.4)
    open_ = ramp(t, opn, 0.9)
    shake = 6 * math.exp(-max(t - turn, 0) * 10) * math.sin(t * 90) if t > turn else 0
    c.save(); c.translate(shake, 0)

    def inner(cc, rect):
        x0, y0, w, h = rect
        for i in range(5):
            S.wrect(cc, x0 + 20 + i * 18, y0 + 10 + i * 6, w - 60, max(h - 30, 4), w=3, fill=(0.98, 0.97, 0.92),
                    key=("st", i))
    S.dresser(c, 540, GROUND, 520, 560, open_=open_, lock=0 if open_ > 0 else lock_alpha, lock_open=lock_open,
              glow=0.6 * ramp(t, opn, 1.0), key="big", inner=inner)
    if t < turn + 0.6 and open_ <= 0:
        rot = -90 * ramp(t, turn, 0.3)
        S.draw_key(c, 585, GROUND - 560 + 560 / 3 * 0.12 + 560 / 3 * 0.76 * 0.55 + 10, 60, rot=rot, key="ik")
    c.restore()
    kinds = ["house", "family", "flower", "tree", "house", "family", "flower", "tree", "family"]
    for i, kd in enumerate(kinds):
        p = ramp(t, fly + i * 0.13, 1.1)
        if p <= 0:
            continue
        ang = -150 + i * 300 / (len(kinds) - 1)
        tx = 540 + 400 * math.sin(math.radians(ang)) * 1.05
        ty = 560 + 170 * abs(math.cos(math.radians(ang))) - 60 * (i % 3)
        sx, sy = 540, GROUND - 560 + 80
        x = sx + (tx - sx) * p
        y = sy + (ty - sy) * p - 260 * math.sin(math.pi * p) * 0.6
        rot = (i * 37 % 40 - 20) + 360 * (1 - p) * (1 if i % 2 else -1) * 0.3
        S.child_drawing(c, x, y, 200 * (0.4 + 0.6 * p), 150 * (0.4 + 0.6 * p), kind=kd, rot=rot, key=("fly", i))


def s_dates(c, t, T, cue):
    S.ground(c, GROUND)
    for i, (x, y, r, kd) in enumerate(((130, 1290, 12, "tree"), (900, 1300, -8, "flower"), (780, 1250, 20, "house"),
                                         (240, 1240, -15, "family"))):
        S.child_drawing(c, x, y, 170, 125, kind=kd, rot=r, key=("fl", i))
    S.person(c, 330, GROUND - 40, 170, kind="woman", look=1, face="neutral", sit="floor", t=t, key="w",
             pose=dict(la=(60, 120), ra=(70, 125), ll=(0, 0), rl=(0, 0)))
    flip_t = cue("back") or T * 0.4
    f = math.cos(math.pi * ramp(t, flip_t, 0.6))
    S.child_drawing(c, 660, 800, 440, 330, kind="family", rot=-3 + 3 * ramp(t, flip_t, 0.6), key="big", flip=f,
                    back=[("Sept 14, 1994", 60, BLUE_INK)])
    if f < 0:
        # extra dated backs pop in around
        for i, (x, y, r, d) in enumerate(((330, 520, -10, "Jan 2, 1995"), (860, 470, 9, "Apr 21, 1995"),
                                           (880, 1080, -6, "Nov 7, 1996"))):
            p = pop(t, flip_t + 0.9 + i * 0.35, 0.3)
            if p > 0.02:
                S.child_drawing(c, x, y, 230 * p, 160 * p, rot=r, key=("db", i), flip=-1,
                                back=[(d, 60, BLUE_INK)])


def s_notes(c, t, T, cue, parts):
    # wooden desk close-up
    c.set_source_rgba(0.55, 0.38, 0.24, 1); c.rectangle(0, 470, W, 1000); c.fill()
    for i in range(9):
        S.wline(c, [(0, 520 + i * 105), (W, 530 + i * 105 + 20 * math.sin(i))], w=3, col=(0.42, 0.28, 0.17),
                key=("grain", i))
    for i, (x, y, r) in enumerate(((240, 620, -12), (820, 600, 10), (200, 1300, 8), (880, 1320, -10))):
        S.child_drawing(c, x, y, 220, 160, rot=r, key=("sm", i), flip=-1,
                        back=[(["Feb 5, 1995", "May 30, 1995", "Oct 1, 1996", "Mar 12, 1997"][i], 60, BLUE_INK)])
    notes = [(parts[1], "March 3, 1995", ["She smiled", "at me today."], -4, 760),
             (parts[2], "June 19, 1996", ["Her eyes lit up when she", "showed me her report card."], 3, 1130)]
    for i, (t0, date, lines, rot, y) in enumerate(notes):
        if t0 is None or t < t0 - 0.35:
            continue
        p = pop(t, t0 - 0.35, 0.35)
        c.save(); c.translate(540, y); c.rotate(math.radians(rot)); c.scale(p, p)
        S.wrect(c, -400 + 8, -170 + 10, 800, 340, w=0, fill=(0, 0, 0, 0.2), key=("ns", i))
        S.wrect(c, -400, -170, 800, 340, w=5, fill=(0.99, 0.97, 0.9), key=("n", i))
        for k in range(4):
            S.wline(c, [(-370, -60 + k * 70), (370, -60 + k * 70)], w=2, col=(0.6, 0.75, 0.9), key=("nl", i, k))
        S.text(c, date, -360, -95, 54, font="Caveat", col=(0.4, 0.4, 0.45), align="left")
        prog = min(max((t - t0) / 1.0, 0), 2)
        handwrite(c, lines, 0, 15, 76 if i else 92, prog, lh=1.05)
        c.restore()
        if i == 0 and prog >= 1.5:
            S.heart(c, 860, 650, 30, key="nh", alpha=ramp(t, t0 + 1.4, 0.3))


def s_bottom(c, t, T, cue):
    # inside of the empty drawer, seen from above
    c.set_source_rgba(0.2, 0.13, 0.08, 1); c.rectangle(0, 0, W, H); c.fill()
    S.wline(c, [(120, 470), (960, 470), (1010, 1420), (70, 1420)], close=True, w=8, fill=(0.38, 0.25, 0.15), key="dw")
    for i in range(7):
        S.wline(c, [(130 + i * 2, 560 + i * 125), (950 - i * 2, 570 + i * 125)], w=3, col=(0.3, 0.19, 0.11), key=("g", i))
    glow = 0.6 + 0.4 * math.sin(t * 2.4)
    g = cairo.RadialGradient(540, 980, 0, 540, 980, 420)
    g.add_color_stop_rgba(0, 1, 0.88, 0.55, 0.55 * glow)
    g.add_color_stop_rgba(1, 1, 0.88, 0.55, 0)
    c.set_source(g); c.arc(540, 980, 420, 0, 2 * math.pi); c.fill()
    lift = 30 * ramp(t, cue("father") or T * 0.6, 1.0)
    S.wline(c, [(390, 880 - lift), (690, 860 - lift), (705, 1080 - lift), (380, 1095 - lift)], close=True, w=5,
            fill=(0.99, 0.98, 0.94), key="fold")
    S.wline(c, [(540, 870 - lift), (543, 1088 - lift)], w=3, col=(0.6, 0.6, 0.6), key="crease")
    for k in range(3):
        S.wline(c, [(415, 930 + k * 45 - lift), (510, 928 + k * 45 - lift)], w=3, col=BLUE_INK, key=("sc", k), alpha=0.5)
    # her hand reaching in
    reach = ramp(t, (cue("father") or T * 0.6) - 0.8, 1.2)
    if reach > 0:
        hy = H + 50 - 720 * reach
        S.wline(c, [(720, H + 60), (600, hy)], w=16, key="arm")
        S.wcircle(c, 600, hy, 24, w=8, fill=(1, 0.97, 0.93), key="hand")


def s_letter(c, t, T, cue, parts, words):
    c.set_source_rgba(0.16, 0.12, 0.09, 1); c.rectangle(0, 0, W, H); c.fill()
    g = cairo.RadialGradient(540, 900, 50, 540, 900, 800)
    g.add_color_stop_rgba(0, 1, 0.9, 0.7, 0.35); g.add_color_stop_rgba(1, 1, 0.9, 0.7, 0)
    c.set_source(g); c.paint()
    unfold = ramp(t, 0, 0.7)
    c.save(); c.translate(540, 900); c.rotate(math.radians(-2)); c.scale(0.3 + 0.7 * unfold, 1)
    S.wrect(c, -420 + 12, -520 + 14, 840, 1040, w=0, fill=(0, 0, 0, 0.35), key="ls")
    S.wrect(c, -420, -520, 840, 1040, w=5, fill=(0.98, 0.96, 0.9), key="lp")
    S.wline(c, [(-420, 0), (420, 4)], w=2, col=(0.8, 0.78, 0.7), key="lc")
    for k in range(11):
        S.wline(c, [(-380, -380 + k * 82), (380, -380 + k * 82)], w=2, col=(0.65, 0.78, 0.9), key=("ll", k))
    c.restore()
    lines = ["I never told her", "I loved her.", "Maybe she'll", "find this."]
    # line i starts with the voice: map each line to the spoken word that opens it
    starts = []
    wl = [w for w in words if w["part"] == 1]
    idx = [0, 4, 7, 9]
    for i in idx:
        starts.append(wl[i]["t"] if i < len(wl) else T)
    ends = starts[1:] + [wl[-1]["t"] + 0.6 if wl else T]
    prog = 0.0
    for i, (a, b) in enumerate(zip(starts, ends)):
        if t >= a:
            prog = i + min((t - a) / max(b - a, 0.3), 1.0)
    shake = 1.5 * math.sin(t * 23)
    c.save(); c.translate(shake * 0.5, 0)
    handwrite(c, lines, 540, 700, 104, prog, lh=1.12)
    c.restore()
    if prog >= len(lines) - 0.05:
        S.text(c, "— Dad", 760, 1250, 70, font="Caveat", col=BLUE_INK, alpha=ramp(t, ends[-1] - 0.3, 0.6))
    # a teardrop lands on the paper at the end
    td = cue("find")
    if td is not None and t > td + 0.9:
        p = ramp(t, td + 0.9, 0.4)
        c.set_source_rgba(0.4, 0.55, 0.75, 0.35 * p)
        c.arc(380, 1150, 26 * p, 0, 2 * math.pi); c.fill()


def s_found(c, t, T, cue):
    S.ground(c, GROUND)
    a = ramp(t, 0.3, 1.5)
    S.child_drawing(c, 540, 640, 620, 460, kind="family", rot=-2, key="ghost", alpha=0.55 * a)
    smile = cue("love")
    face = "cry" if (smile is None or t < smile) else "softsmile"
    r = S.person(c, 460, GROUND - 40, 190, kind="woman", look=1, face=face, sit="floor", t=t, key="w", pose="hug",
                 tears=1.0 if face == "cry" else 0.4)
    hx, hy = r["sh"]
    S.wline(c, [(hx + 10, hy + 20), (hx + 120, hy + 5), (hx + 130, hy + 140), (hx + 20, hy + 150)], close=True,
            w=4, fill=(0.98, 0.96, 0.9), key="paperhug")
    for i in range(6):
        p = ((t * 0.35 + i / 6) % 1.0)
        S.heart(c, 640 + 120 * math.sin(i * 2.1 + t), 1150 - p * 600, 16 + 8 * (i % 2), key=("fh", i),
                alpha=a * math.sin(math.pi * p))


def s_outro(c, t, T, cue):
    S.child_drawing(c, 540, 720, 560, 420, kind="family", rot=-2, key="end")
    a = ramp(t, 0.2, 0.6)
    S.text(c, "Tell the people you love,", W / 2, 1140, 92, font="Caveat", col=INK, alpha=a)
    S.text(c, "before it's too late.", W / 2, 1250, 92, font="Caveat", col=RED, alpha=ramp(t, 0.9, 0.6))
    S.heart(c, W / 2, 1390, 34, alpha=ramp(t, 1.6, 0.4))


# ------------------------------------------------------------------ script
# each part: (speaker, [(english voice, turkish caption), ...], pause). caption=False hides captions.
SCENES = [
    dict(id="hook", parts=[("n", [("After my father died,", "Babam öldükten sonra,"), ("I opened the drawer he kept locked for thirty years.", "otuz yıl boyunca kilitli tuttuğu çekmeceyi açtım.")], 0.25)],
         draw=s_hook, overlay=o_hook, cam=(720, 1050, 1.0, 1.12), tail=0.4, sfx=["boom"]),
    dict(id="rule", parts=[("n", [("As a child, I wasn't even allowed to touch it.", "Çocukken o çekmeceye dokunmak bile yasaktı."), ("He always wore the key around his neck.", "Anahtarı hep boynunda taşırdı.")], 0.3)],
         draw=s_rule, flash=True, cam=(540, 1000, 1.04, 1.0), tail=0.3, sfx=["whoosh"]),
    dict(id="silent", parts=[("n", [("My father was a man of few words.", "Babam az konuşan bir adamdı."), ("He never hugged me, and he never said I love you.", "Ne sarılırdı, ne de seni seviyorum derdi.")], 0.25)],
         draw=s_silent, flash=True, cam=(560, 1050, 1.0, 1.06), tail=0.4),
    dict(id="key", parts=[("n", [("After the funeral, I found the key in his coat pocket.", "Cenazeden sonra, anahtarı ceketinin cebinde buldum.")], 0.35)],
         draw=s_key, cam=(560, 950, 1.0, 1.08), tail=0.3, sfx=["whoosh", "jingle@key"]),
    dict(id="expect", parts=[("n", [("I expected money.", "İçinde para bekliyordum."), ("Maybe a secret. Maybe a whole other life.", "Belki bir sır, belki başka bir hayat.")], 0.25)],
         draw=s_expect, cam=(540, 900, 1.0, 1.04), tail=0.3, sfx=["pop@money", "pop@secret", "pop@life"]),
    dict(id="open", parts=[("n", [("I turned the lock.", "Kilidi çevirdim."), ("And out came every drawing I made in primary school.", "Ve çekmeceden, ilkokulda yaptığım bütün resimler çıktı.")], 0.3)],
         draw=s_open, cam=(540, 950, 1.0, 1.0), tail=0.5,
         sfx=["click@turned", "drawer@out", "papers@drawing"]),
    dict(id="dates", parts=[("n", [("He kept them all.", "Hepsini saklamış."), ("And on the back of each one, he wrote the date.", "Arkalarına tek tek, tarih yazmış.")], 0.2)],
         draw=s_dates, cam=(600, 900, 1.0, 1.05), tail=0.4, sfx=["flip@back"]),
    dict(id="notes", parts=[("n", [("On some of them, he left little notes.", "Bazılarına da küçük notlar düşmüş.")], 0.2),
                            ("d", [("She smiled at me today.", "Bugün bana gülümsedi.")], 0.35),
                            ("d", [("Her eyes lit up when she showed me her report card.", "Karnesini gösterirken, gözleri parladı.")], 0.4)],
         draw=s_notes, cam=(540, 950, 1.0, 1.04), tail=0.5, needs_parts=True, sfx=["rustle@p1", "rustle@p2"]),
    dict(id="bottom", parts=[("n", [("At the very bottom, there was a single folded page.", "En altta, katlanmış tek bir kâğıt vardı."), ("In my father's shaky handwriting.", "Babamın titrek el yazısıyla.")], 0.3)],
         draw=s_bottom, cam=(540, 980, 1.0, 1.12), tail=0.5),
    dict(id="letter", parts=[("n", [], 0.0), ("d", [("I never told her I loved her. Maybe she'll find this.", "Ona sevdiğimi hiç söyleyemedim. Belki bunu bulur.")], 0.45)],
         draw=s_letter, cam=(540, 900, 1.0, 1.06), tail=1.0, needs_words=True, caption=False, quiet=True,
         sfx=["unfold"]),
    dict(id="found", parts=[("n", [("I found it, Dad.", "Buldum baba."), ("I love you too.", "Ben de seni çok seviyorum.")], 0.3)],
         draw=s_found, cam=(520, 1000, 1.02, 1.0), tail=0.6),
    dict(id="outro", parts=[("n", [("Tell the people you love, before it's too late.", "Sevdiklerine, geç olmadan söyle.")], 0.3)],
         draw=s_outro, cam=(540, 1000, 1.0, 1.04), tail=1.2, caption=False),
]
