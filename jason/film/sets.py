"""The locations of the film. Every function returns a Set: primitives in metres (floor y=0, action near the origin,
camera on +z looking to -z), lights and weather. Colours are hex strings or tuples."""
import math, random
import tex

SHIFT = 0
MATTE, WOOD, GLOSS, METAL, GLASS, EMIT, FABRIC, STONE, WATER = range(9)


def rgb(c, k=1.0):
    if isinstance(c, str):
        c = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    return tuple(round(v * k, 1) for v in c)


class Set:
    def __init__(s):
        s.p, s.pl, s.fx, s.dyn = [], [], [], []
        s.bg = ("#0c1642", "#2d4284")
        s.fog = ("#28325f", 7, 30, .45)
        s.sun = ((.35, .9, .55), (.42, .38, .34), (.40, .41, .58), 14)
        s.key = ((-.25, .75, 1.1), (.80, .69, .54), (.25, .21, .34))
        s.rim = ((-.51, .77, -.65), (.41, .611, 1), 1.0)
        s.warm = ((.3, .9, 1.2), (1, .72, .416), .6)
        s.grade = [1, 1, 1, 1.02, 1.06, .62, .24, 0]
        s.single = False
        s.seat = False          # talk sitting down
        s.top = None
        s.gap = .52             # half distance between two speakers
        s.day = False

    def add(s, *a, dyn=False):
        out = []
        for v in a:
            out += [f"{x:.4g}" for x in v] if isinstance(v, (tuple, list)) else [v if isinstance(v, str) else f"{v:.4g}"]
        (s.dyn if dyn else s.p).append(" ".join(out))

    def box(s, m, x, y, z, hx, hy, hz, c, yaw=0, pit=0, rol=0, **k):
        s.add("box", m, (x, y, z, hx, hy, hz), rgb(c), (yaw, pit, rol), **k)

    def rbox(s, m, x, y, z, hx, hy, hz, c, yaw=0, pit=0, rol=0, **k):
        s.add("rbox", m, (x, y, z, hx, hy, hz), rgb(c), (yaw, pit, rol), **k)

    def cyl(s, m, a, b, r, c, r2=None, **k):
        s.add("cyl", m, a, b, (r, r if r2 is None else r2), rgb(c), **k)

    def ball(s, m, x, y, z, r, c, ry=None, rz=None, **k):
        s.add("ball", m, (x, y, z, r, ry or r, rz or r), rgb(c), **k)

    def rock(s, x, y, z, hx, hy, hz, c, yaw=0):
        s.add("rock", STONE, (x, y, z, hx, hy, hz), rgb(c), (yaw,))

    def ring(s, m, x, y, z, yaw, pit, r, w, c, **k):
        s.add("ring", m, (x, y, z, yaw, pit, r, w), rgb(c), **k)

    def tube(s, m, a, mid, b, r, c):
        s.add("tube", m, a, mid, b, (r,), rgb(c))

    def quad(s, t, x, y, z, hw, hh, yaw=0, pit=0, rol=0, tint=(1, 1, 1), emit=False, m=MATTE, **k):
        s.add("quad", EMIT if emit else m, t or "-", (x, y, z, hw, hh, yaw, pit, rol), tint, **k)

    def drape(s, x, y, z, hw, h, c, yaw=0, folds=8):
        s.add("drape", FABRIC, (x, y, z, hw, h, yaw, folds), rgb(c))

    def light(s, x, y, z, c, r=2.0, k=1.0):
        s.pl.append((x, y, z) + tuple(v / 255 * k for v in rgb(c)) + (r,))

    # --- furniture and fittings
    def floor(s, c, m=WOOD, y=0):
        s.box(m, 0, y - .05, -4, 16, .05, 14, c)

    def wall(s, c, z=-3.2, h=3.4, m=MATTE, panel=None, trim=None):
        s.box(m, 0, h / 2, z - .1, 14, h / 2, .1, c)
        if trim:
            s.box(WOOD, 0, .07, z + .02, 14, .07, .02, trim)
            s.box(WOOD, 0, h - .06, z + .03, 14, .06, .04, trim)
        if panel:
            for i in range(-7, 8):
                x = i * 1.15 + .4
                for y, hh in ((.62, .36), (1.95, .78)):
                    for dx in (-.46, .46):
                        s.box(WOOD, x + dx, y, z + .015, .018, hh, .015, panel)
                    for dy in (-hh, hh):
                        s.box(WOOD, x, y + dy, z + .015, .478, .018, .015, panel)

    def lamp(s, x, y, z, c="#ffc060", glow=1.0, r=2.6, shade="#5a3a30", hang=True):
        s.ball(EMIT, x, y, z, .055, rgb(c, 1.5))
        s.cyl(METAL, (x, y - .02, z), (x, y + .13, z), .15, shade, .03)
        if hang:
            s.box(MATTE, x, y + 1.6, z, .006, 1.5, .006, "#1a1626")
        s.light(x, y - .12, z, c, r, 1.35 * glow)

    def sconce(s, x, y, z, c="#ffb858", r=1.7, k=1.1):
        s.cyl(METAL, (x, y - .16, z + .05), (x, y - .02, z + .09), .03, "#a07838", .06)
        s.ball(EMIT, x, y + .04, z + .10, .05, rgb(c, 1.45), ry=.075)
        s.light(x, y + .05, z + .28, c, r, k)

    def window(s, x, y, z, hw, hh, t=None, frame="#2a2140", bars=1, tint=(1, 1, 1)):
        s.quad(t or tex.city(), x, y, z + .012, hw, hh, tint=tint, emit=True)
        for sx in (-1, 1):
            s.box(WOOD, x + sx * hw, y, z + .04, .045, hh + .045, .05, frame)
        for sy in (-1, 1):
            s.box(WOOD, x, y + sy * hh, z + .04, hw + .045, .045, .05, frame)
        for i in range(bars):
            s.box(WOOD, x - hw + 2 * hw * (i + 1) / (bars + 1), y, z + .03, .02, hh, .03, frame)
        s.box(WOOD, x, y - hh - .06, z + .09, hw + .1, .025, .11, frame)

    def table(s, x, y, z, r, c, cloth=None):
        if cloth:
            s.add("drape", FABRIC, (x, y, z + r * .98, r * 1.0, y - .08, 0, 9), rgb(cloth))
            s.cyl(FABRIC, (x, y - .02, z), (x, y, z), r, cloth)
            s.cyl(FABRIC, (x, .05, z), (x, y - .03, z), r * 1.02, rgb(cloth, .9), r * .98)
        else:
            s.cyl(WOOD, (x, y - .035, z), (x, y, z), r, c)
            s.cyl(METAL, (x, .02, z), (x, y - .03, z), .035, "#3a3444")
            s.cyl(METAL, (x, 0, z), (x, .02, z), r * .55, "#3a3444")

    def chair(s, x, z, yaw, c, wood="#4a3030"):
        a, b = math.cos(yaw), math.sin(yaw)
        P = lambda u, v: (x + u * a + v * b, z - u * b + v * a)
        X, Z = P(0, 0)
        s.rbox(FABRIC, X, .46, Z, .22, .04, .22, c, yaw)
        X, Z = P(0, -.21)
        s.rbox(FABRIC, X, .82, Z, .20, .24, .03, c, yaw)
        for u in (-.19, .19):
            for v in (-.19, .19):
                X, Z = P(u, v)
                s.cyl(WOOD, (X, 0, Z), (X, .44 if v > 0 else 1.04, Z), .018, wood)

    def plant(s, x, z, h=1.2, c="#2f6a4a", pot="#8a5a48", y=0):
        s.cyl(STONE, (x, y, z), (x, y + .32, z), .13, pot, .18)
        rnd = random.Random(int(x * 100 + z * 10))
        for i in range(13):
            a, l = rnd.uniform(0, 6.28), rnd.uniform(.5, 1) * h * .62
            tip = (x + math.cos(a) * l * .55, y + .3 + l * rnd.uniform(.75, 1.15), z + math.sin(a) * l * .4)
            mid = (x + math.cos(a) * l * .18, y + .34 + l * 1.0, z + math.sin(a) * l * .14)
            s.tube(FABRIC, (x, y + .3, z), mid, tip, .022, rgb(c, rnd.uniform(.75, 1.25)))
            s.ball(FABRIC, *tip, .085, rgb(c, rnd.uniform(.8, 1.35)), ry=.13, rz=.05)

    def books(s, x, y, z, w, n=14, seed=1, h=.24):
        r = random.Random(seed)
        X = x - w / 2
        cols = ["#7a3040", "#2f4a72", "#86683a", "#3c5a4a", "#58406c", "#a88a5a", "#33384e"]
        while X < x + w / 2:
            t = r.uniform(.018, .042)
            hh = h * r.uniform(.72, 1)
            s.box(FABRIC, X + t, y + hh / 2, z, t * .92, hh / 2, .08, r.choice(cols))
            X += 2 * t

    def shelf(s, x, z, w, levels, c="#3b2a3e", seed=3, base=.4, step=.46):
        for i in range(levels + 1):
            s.box(WOOD, x, base + i * step, z, w / 2, .018, .14, c)
        for sx in (-1, 1):
            s.box(WOOD, x + sx * w / 2, base + levels * step / 2, z, .02, levels * step / 2, .14, c)
        r = random.Random(seed)
        for i in range(levels):
            q = r.uniform(.45, .9)
            s.books(x - w / 2 * (1 - q), base + .018 + i * step, z, w * q * .94, seed=seed * 10 + i, h=step * .78)

    def strip(s, y=3.1, zs=(-2.2, 0.2), c="#cfe4ff", k=.9, xs=(-3, 0, 3)):
        for z in zs:
            for x in xs:
                s.box(EMIT, x, y, z, .62, .02, .07, rgb(c, 1.05))
                s.light(x, y - .25, z, c, 2.6, k)


def night_street(s, puddles=True, shops=True):
    s.box(GLOSS, 0, -.05, -5, 20, .05, 16, "#3a4066")
    s.box(STONE, 0, -.0, -3.55, 20, .08, 1.0, "#545a80")
    names = ["CAFE ROSA", "PHARMACY", "BOOKS", "TAILOR", "DELI", "FLOWERS"]
    cols = ["#6a3a52", "#34507a", "#4a3a6e", "#7a4a3e", "#38606a", "#5c3c66"]
    for i, x in enumerate(range(-15, 16, 5)):
        i += SHIFT
        c = cols[i % 6]
        h = 6 + (i * 37 % 5) * .7
        s.box(STONE, x, h / 2, -5.1, 2.46, h / 2, .6, c)
        s.box(MATTE, x, 2.95, -4.42, 2.3, .22, .06, rgb(c, .55))
        s.quad(tex.sign(names[i % 6]), x, 2.95, -4.35, 1.5, .19, emit=True, tint=(1, 1, 1))
        if shops:
            s.window(x - .7, 1.45, -4.5, 1.25, .98, tex.shopfront(i), bars=1, frame="#241d3c")
            s.box(WOOD, x + 1.55, 1.15, -4.46, .48, 1.12, .05, rgb(c, .7))
            s.light(x - .6, 1.5, -3.6, "#ffb45c", 1.9, 1.1)
        for k in (-1.3, 0, 1.3):
            for y in (4.1, 5.7):
                lit = (i * 7 + int(k * 3) + int(y)) % 3 == 0
                s.box(EMIT if lit else GLASS, x + k, y, -4.49, .34, .52, .02, rgb("#ffc878", .95) if lit else "#1c2450")
                s.box(MATTE, x + k, y - .57, -4.42, .42, .04, .08, rgb(c, 1.2))
    for x in (-6.2, -1.9, 3.1, 7.6):
        s.cyl(METAL, (x, 0, -2.75), (x, 3.3, -2.75), .045, "#20243e")
        s.rbox(EMIT, x, 3.42, -2.75, .11, .17, .11, (300, 215, 120))
        s.cyl(METAL, (x, 3.58, -2.75), (x, 3.74, -2.75), .17, "#20243e", .02)
        s.light(x, 3.2, -2.6, "#ffb860", 2.7, 1.5)
    s.fx += ["rain 230 1.5 7 120 150 225 .05", "splash 46 120 150 230 -5 5 -3 1.8"]
    s.fog = ("#2c386e", 5, 22, .5)
    s.warm = ((.8, 2.4, -.9), (1, .74, .42), .8)


def cab(s, x, z, yaw=0, c="#15162a"):
    a, b = math.cos(yaw), math.sin(yaw)

    def P(u, y, v):
        return x + u * a + v * b, y, z - u * b + v * a
    s.rbox(GLOSS, *P(0, .78, 0), 2.2, .34, .84, c, yaw)
    s.rbox(GLOSS, *P(-.1, 1.36, 0), 1.18, .36, .74, c, yaw)
    s.rbox(GLASS, *P(-.1, 1.38, .02), 1.08, .24, .745, "#4a5c92", yaw)
    s.rbox(EMIT, *P(.25, 1.80, 0), .27, .075, .10, (320, 210, 90), yaw)
    for u in (-1.38, 1.42):
        for v in (-.76, .76):
            p, q = P(u, .36, v - .08), P(u, .36, v + .08)
            s.cyl(MATTE, p, q, .36, "#15141f")
            s.cyl(METAL, P(u, .36, v - .085), P(u, .36, v + .085), .2, "#8a90a8")
    for v in (-.55, .55):
        s.ball(EMIT, *P(2.17, .82, v), .10, (330, 290, 200))
        s.ball(EMIT, *P(-2.19, .85, v), .07, (300, 40, 40))
    p = P(2.7, .75, 0)
    s.light(*p, "#ffe2a8", 1.8, 1.2)


# ------------------------------------------------------------------------------------------------ locations
def street(var=""):
    s = Set()
    night_street(s)
    if var == "fire":
        s.p = [q for q in s.p]
        s.box(STONE, 0, 1.6, -4.0, 2.7, 1.6, .5, "#241c2a")
        s.quad(tex.sign("RUTH'S TAILORING", "#c79a4a"), 0, 2.75, -3.47, 1.9, .24, emit=False, tint=(.7, .6, .6))
        s.box(MATTE, 0, 1.25, -3.48, 1.7, .95, .02, "#0c0810")
        for i in range(9):
            s.box(WOOD, -1.6 + i * .4, .35 + (i * 13 % 7) * .06, -3.1, .03, .4, .03, "#120c12", 0, .3, (i % 5 - 2) * .35)
        s.fx = ["fire 46 -.9 .25 -3.35 .8 1.5", "fire 40 .9 .5 -3.35 .7 1.7", "fire 20 0 1.9 -3.35 .5 1.1", "smoke 26 40 34 52 0 2.2 -3.4 .3 1.3 3.6 1.1",
                "embers 70 300 150 50 -2.4 .3 -3.2 2.4 3.6 .8 .6", "pulse 230 40 40 50 80 255 .02 .35 1.0 .8", "rain 90 2 8 90 110 170 .06"]
        s.light(0, 1.0, -2.9, "#ff8a30", 3.4, 2.6)
        s.warm = ((0, 1.2, -1.6), (1, .56, .24), 1.5)
        s.rim = ((.1, .35, -1), (1.0, .50, .22), 1.5)
        s.key = ((-.5, .6, 1), (.50, .48, .66), (.22, .18, .32))
        s.fog = ("#5a3040", 4, 18, .5)
    else:
        cab(s, 3.4, -1.9, .04)
        s.fx.append("cars 5 .8 -7.5 -14 14 7")
    return s


def hall(var=""):
    s = Set()
    s.floor("#7a4a3c", GLOSS)
    s.wall("#4a3f72", panel="#8a6a4a", trim="#6a4636", h=3.8)
    s.box(FABRIC, 0, .012, -.2, 1.5, .012, 9, "#7a2040")
    for x in (-5.4, -2.2, 2.2, 5.4):
        s.sconce(x, 2.0, -3.1)
    for x in (-3.8, 3.8):
        s.box(WOOD, x, 1.15, -3.1, .62, 1.15, .06, "#5a3428")
        for y in (.65, 1.65):
            s.box(WOOD, x, y, -3.03, .42, .36, .015, "#6e4434")
        s.ball(METAL, x + .5, 1.05, -2.98, .035, "#e0b860")
    s.quad(tex.painting(1), 0, 1.95, -3.08, .75, .55)
    for x in (-1.35, 1.35):
        s.cyl(STONE, (x, 0, -2.7), (x, .85, -2.7), .16, "#e8dcd0", .13)
        flowers(s, x, .92, -2.7, .26, 24, int(x * 10))
    s.fx.append("motes 60 210 150 70 -4 .4 -2.6 4 2.9 1.4")
    return s


def flowers(s, x, y, z, r, n, seed, cols=("#f6eef4", "#f0b6c4", "#f8dcc0")):
    q = random.Random(seed)
    for i in range(n):
        a, b = q.uniform(0, 6.28), q.uniform(0, 1.35)
        p = (x + r * math.cos(a) * math.sin(b), y + r * math.cos(b) * .9, z + r * math.sin(a) * math.sin(b))
        s.ball(FABRIC, *p, q.uniform(.045, .075), rgb(cols[i % len(cols)], q.uniform(.85, 1.05)), ry=.045)
        if i % 2:
            s.ball(FABRIC, p[0] * 1.0, p[1] - .06, p[2] + .02, .05, "#3e7a56", ry=.02)


def bridal(var=""):
    s = Set()
    s.floor("#8a6050", WOOD)
    s.wall("#6a4a7c", panel="#caa06a", trim="#e2c69a", h=3.6)
    s.box(FABRIC, 0, .015, -.6, 2.6, .015, 1.7, "#c9a0b0")
    s.window(-2.6, 1.85, -3.18, .8, 1.15, tex.garden_night(), frame="#e2c69a", bars=2)
    for x in (-3.65, -1.55):
        s.drape(x, 3.2, -3.0, .34, 3.1, "#e6b8c0", folds=5)
    s.quad(tex.gradient("#5a6ab0", "#c8a0b8"), 1.6, 1.55, -3.1, .55, .95, emit=False)
    s.ring(METAL, 1.6, 1.55, -3.07, 0, 0, .001, .001, "#e0b860")
    for sx in (-1, 1):
        s.box(METAL, 1.6 + sx * .58, 1.55, -3.05, .035, 1.0, .03, "#d8ae5c")
    for sy in (-1, 1):
        s.box(METAL, 1.6, 1.55 + sy * .98, -3.05, .61, .035, .03, "#d8ae5c")
    s.box(WOOD, 1.6, .74, -2.8, .85, .03, .26, "#e8d8c8")
    for x in (.85, 2.35):
        s.cyl(WOOD, (x, 0, -2.75), (x, .72, -2.75), .03, "#e8d8c8")
    flowers(s, 2.15, .92, -2.8, .20, 26, 5)
    s.sconce(.72, 2.0, -3.1)
    s.sconce(2.5, 2.0, -3.1)
    s.cyl(METAL, (3.7, 0, -2.4), (3.7, 1.55, -2.4), .02, "#d8ae5c")
    s.add("cyl", FABRIC, (3.7, 0, -2.4), (3.7, 1.0, -2.4), (.52, .13), rgb("#f6eef4"))
    s.ball(FABRIC, 3.7, 1.18, -2.4, .17, "#f6eef4", ry=.22, rz=.12)
    s.lamp(0, 2.75, -1.6, glow=1.0, shade="#d8ae5c")
    s.fx.append("motes 80 230 170 80 -3.5 .4 -2.6 3.5 2.8 1.2")
    return s


def desk(s, x, z, w=.95, c="#5a3a34", y=.76, stuff=True):
    s.box(WOOD, x, y - .025, z, w, .025, .42, c)
    s.box(WOOD, x, y * .5, z - .02, w * .96, y * .46, .36, rgb(c, .8))
    if stuff:
        s.rbox(GLASS, x + .32, y + .26, z - .12, .30, .19, .015, "#1a2140", -.15)
        s.quad(tex.spreadsheet(), x + .32, y + .26, z - .10, .28, .17, -.15, emit=False, tint=(.9, .95, 1.1))
        s.cyl(METAL, (x + .32, y, z - .14), (x + .32, y + .1, z - .14), .02, "#30344c")
        s.box(MATTE, x - .3, y + .03, z + .02, .15, .03, .2, "#e9e2d6", .2)
        s.box(MATTE, x - .32, y + .07, z + .03, .15, .012, .2, "#d9d0c4", .1)
        s.cyl(STONE, (x - .62, y, z + .1), (x - .62, y + .09, z + .1), .04, "#c86a50")


def office(var=""):
    s = Set()
    s.floor("#4c5680", FABRIC)
    s.window(0, 1.9, -4.2, 9, 1.35, tex.city(), bars=9, frame="#222a50")
    s.box(MATTE, 0, .27, -4.3, 12, .28, .2, "#3a4272")
    s.box(MATTE, 0, 3.6, -4.3, 12, .35, .2, "#3a4272")
    for x, z in ((-3.2, -2.6), (3.0, -2.7), (-5.8, -3.0), (5.9, -3.0)):
        desk(s, x, z)
        s.cyl(METAL, (x - .55, .76, z - .2), (x - .55, 1.15, z - .2), .012, "#c8a050")
        s.ball(EMIT, x - .5, 1.16, z - .14, .05, (320, 220, 110))
        s.light(x - .45, 1.05, z + .1, "#ffc070", 1.1, 1.2)
    desk(s, .1, -1.2, 1.0)
    s.plant(-1.75, -3.2, 1.3)
    s.plant(4.6, -3.4, 1.5)
    s.strip(3.15, (-1.6,), "#a8c4ff", .55)
    s.fx += ["twinkle 60 -9 1.2 -4.12 9 2.3 -4.12 7 .55", "motes 30 160 140 110 -3 .6 -2 3 2.6 1"]
    return s


def lobby(var=""):
    s = Set()
    s.floor("#6a76a8", GLOSS)
    s.wall("#39427a", -5.2, 5.4, STONE)
    for x in (-6, -3, 3, 6):
        s.box(STONE, x, 2.7, -4.7, .34, 2.7, .34, "#5a66a0")
        s.sconce(x, 2.5, -4.34, r=2.2, k=1.4)
    s.quad(tex.sign("VALE HOLDING", "#f0c878", big=True), 0, 3.35, -5.07, 1.9, .30, emit=True)
    s.box(WOOD, 0, .55, -4.3, 1.5, .55, .35, "#5a3a40")
    s.box(METAL, 0, 1.12, -4.3, 1.56, .025, .42, "#c8a050")
    s.window(-8.6, 2.4, -5.1, 1.7, 2.1, tex.city(), bars=3)
    s.window(8.6, 2.4, -5.1, 1.7, 2.1, tex.city(), bars=3)
    s.plant(-2.05, -4.4, 1.5)
    s.plant(2.05, -4.4, 1.5)
    col = (60, 330, 130) if var == "green" else (340, 60, 50)
    for x in (-2.5, -1.25, 1.25, 2.5):    # turnstiles
        s.rbox(METAL, x, .52, -1.7, .10, .52, .55, "#9aa4c4")
        s.box(EMIT, x, 1.05, -1.32, .06, .012, .10, col)
        s.box(GLASS, x + .33, .70, -1.7, .24, .30, .012, "#7aa0d8")
        s.light(x, 1.15, -1.2, col and ("#40e080" if var == "green" else "#ff4030"), .8, 1.1)
    s.strip(4.9, (-3.2, -.8), "#c8d8ff", .7, (-4, 0, 4))
    s.fx.append("motes 40 150 150 170 -4 .5 -4 4 3.4 1")
    s.fog = ("#38457e", 6, 26, .4)
    return s


def kitchen(var=""):
    s = Set()
    s.floor("#8a5a40", WOOD)
    s.wall("#7a5a4e", -2.7, 3.1, MATTE, trim="#e8d0b0")
    for i in range(24):
        s.box(STONE, -5.4 + i * .47, 1.28, -2.68, .225, .20, .012, "#e8c8a0" if i % 2 else "#d8a88c")
    s.box(WOOD, 0, .45, -2.4, 4.6, .45, .32, "#4a6a72")
    s.box(WOOD, 0, .92, -2.38, 4.65, .025, .36, "#d8b088")
    for i in range(10):
        s.box(WOOD, -4.2 + i * .93, .48, -2.07, .42, .34, .012, "#5a7c84")
        s.ball(METAL, -3.9 + i * .93, .66, -2.045, .02, "#e0b860")
    s.window(-.2, 1.95, -2.68, .72, .52, tex.rainy_window(), frame="#e8d0b0")
    s.drape(-1.1, 2.55, -2.55, .20, 1.15, "#e0a050", folds=4)
    s.drape(.7, 2.55, -2.55, .20, 1.15, "#e0a050", folds=4)
    s.shelf(2.2, -2.56, 1.4, 2, "#8a5a40", 4, 1.6, .40)
    for i, x in enumerate((-2.6, -2.25, -1.9)):
        s.cyl(METAL, (x, 1.75 - .05 * i, -2.55), (x, 1.93 - .05 * i, -2.55), .10, "#c87848")
        s.box(METAL, x, 2.05, -2.6, .012, .12, .012, "#c87848")
    s.cyl(METAL, (-1.6, .95, -2.35), (-1.6, 1.13, -2.35), .12, "#c8d0e0", .09)
    s.tube(METAL, (-1.5, 1.0, -2.3), (-1.38, 1.05, -2.3), (-1.35, 1.14, -2.3), .02, "#c8d0e0")
    s.rbox(WOOD, 0, .74, .62, 1.05, .03, .42, "#a86a44")
    for x in (-.9, .9):
        s.cyl(WOOD, (x, 0, .8), (x, .72, .8), .035, "#8a5236")
    s.cyl(STONE, (.34, .77, .66), (.34, .86, .66), .045, "#e8e0d4")
    s.cyl(STONE, (-.42, .77, .70), (-.42, .86, .70), .045, "#d88a60")
    s.lamp(.0, 2.05, -.4, glow=1.25, shade="#d87a3a")
    s.light(-2.0, 1.4, -1.9, "#ff9a50", 1.8, .9)
    s.warm = ((0, 1.95, .1), (1, .72, .42), .95)
    s.fx += ["smoke 7 40 36 34 .34 .92 .66 .02 .07 .35 .03", "motes 40 220 160 80 -2.4 .8 -2 2.4 2.6 1"]
    return s


def boardroom(var=""):
    s = Set()
    s.floor("#3a3450", GLOSS)
    s.window(0, 1.95, -4.4, 8.6, 1.6, tex.city(1), bars=7, frame="#1c1c38")
    s.box(MATTE, 0, 3.75, -4.4, 12, .25, .2, "#2a2a50")
    s.box(MATTE, 0, .17, -4.4, 12, .18, .2, "#2a2a50")
    s.rbox(GLOSS, 0, .74, -1.9, 3.2, .035, .72, "#5a3432")
    s.box(WOOD, 0, .36, -1.9, 2.2, .36, .3, "#3a2428")
    for i in range(6):
        x = -2.6 + i * 1.04
        s.chair(x, -3.05, 0, "#4a3a6a", "#1c1c30")
        s.box(MATTE, x, .785, -2.1, .11, .004, .15, "#f0e8dc", .1 * (i % 3 - 1))
    for i in (-2, 0, 2):
        s.lamp(i * 1.1, 2.35, -1.9, "#ffc878", .9, 2.2, "#c8a050")
    s.box(METAL, 0, .80, -1.75, .04, .02, .04, "#c0c8e0")
    s.fx += ["twinkle 90 -8.6 .8 -4.3 8.6 2.6 -4.3 7 .6", "motes 20 170 140 90 -3 .8 -3 3 2.4 1"]
    s.key = ((-.45, .8, .9), (.70, .62, .56), (.22, .21, .36))
    return s


def shop(var=""):
    s = Set()
    s.floor("#7a5038", WOOD)
    s.wall("#5a4a6a", -2.9, 3.1, MATTE, trim="#a87a4a")
    s.window(-1.7, 1.75, -2.88, 1.15, .95, tex.rainy_window(1), frame="#a87a4a", bars=2)
    s.quad(tex.sign("RUTH'S TAILORING", "#e8b860"), 1.55, 2.62, -2.85, 1.05, .16, emit=True)
    for k in range(3):
        s.box(WOOD, 1.7, .55 + k * .55, -2.7, 1.1, .02, .18, "#8a5a3c")
        for i in range(8):
            c = ["#a83a4c", "#3a6a9a", "#d8a040", "#4a8a6a", "#8a5aa0", "#d87a50", "#e8dcc8", "#345078"][(i + k * 3) % 8]
            s.cyl(FABRIC, (.78 + i * .26, .65 + k * .55, -2.86), (.78 + i * .26, .65 + k * .55, -2.52), .085, c)
    s.rbox(WOOD, -1.5, .74, -1.7, .75, .03, .34, "#8a5a3c")
    for x in (-2.15, -.85):
        s.box(METAL, x, .36, -1.7, .03, .36, .26, "#22202e")
    s.rbox(GLOSS, -1.5, .84, -1.7, .26, .06, .09, "#15141f")
    s.rbox(GLOSS, -1.32, 1.0, -1.7, .05, .13, .07, "#15141f")
    s.rbox(GLOSS, -1.50, 1.10, -1.7, .22, .045, .06, "#15141f")
    s.rbox(GLOSS, -1.70, 1.0, -1.7, .035, .10, .045, "#15141f")
    s.ring(METAL, -1.24, 1.02, -1.7, 1.57, 0, .09, .012, "#e0b860")
    s.cyl(WOOD, (3.3, 0, -1.9), (3.3, .95, -1.9), .025, "#6a4a38")
    s.ball(FABRIC, 3.3, 1.30, -1.9, .20, "#d8c0a0", ry=.36, rz=.14)
    s.add("cyl", FABRIC, (3.3, .35, -1.9), (3.3, 1.0, -1.9), (.36, .16), rgb("#a83a5c"))
    s.lamp(-1.5, 1.95, -1.6, "#ffbe60", 1.2, 2.0, "#3a7a6a")
    s.lamp(1.4, 2.3, -1.6, "#ffbe60", .9, 2.0, "#3a7a6a")
    s.fx.append("motes 50 220 160 80 -3 .6 -2.2 3 2.6 1")
    return s


def station(var=""):
    s = Set()
    s.floor("#5a6a8c", GLOSS)
    s.wall("#41598a", -3.4, 3.2, MATTE)
    s.box(MATTE, 0, .55, -3.28, 14, .55, .02, "#2f4270")
    s.box(EMIT, 0, 1.12, -3.25, 14, .02, .01, (90, 130, 220))
    s.box(WOOD, -2.4, .56, -2.6, 1.5, .56, .3, "#4a3a4e")
    s.box(WOOD, -2.4, 1.14, -2.6, 1.6, .03, .4, "#8a6a58")
    s.window(-2.4, 1.95, -3.38, 1.4, .66, tex.gradient("#d8c890", "#8aa0d0"), bars=2, frame="#28365e")
    s.quad(tex.sign("POLICE", "#dfe9ff", big=True, back="#23419a"), 1.0, 2.55, -3.26, .75, .18, emit=True)
    s.quad(tex.noticeboard(), 1.3, 1.62, -3.27, .78, .52)
    s.box(WOOD, 3.6, 1.05, -3.3, .52, 1.05, .05, "#3a5a96")
    s.window(3.6, 1.55, -3.24, .26, .28, tex.gradient("#c8d8f0", "#88a0d0"), bars=0, frame="#28365e")
    for x in (.7, 1.3, 1.9):
        s.rbox(MATTE, x, .45, -2.85, .25, .03, .24, "#3a62b0")
        s.rbox(MATTE, x, .78, -3.05, .25, .24, .03, "#3a62b0")
    s.box(METAL, 1.3, .25, -2.95, .9, .02, .02, "#8090b0")
    s.strip(3.0, (-1.8,), "#cfe0ff", 1.0)
    s.fx.append("flick .05 9")
    return s


def bank(var=""):
    s = Set()
    s.floor("#8a8098", GLOSS)
    s.wall("#5a5480", -3.3, 3.4, STONE)
    for r in range(6):
        for i in range(16):
            x, y = -4.7 + i * .6, .45 + r * .42
            s.box(METAL, x, y, -3.24, .275, .185, .03, "#a88c5c" if (i * 5 + r * 3) % 11 else "#c8a860")
            s.ball(METAL, x + .17, y, -3.19, .018, "#e8d8a8")
            s.box(MATTE, x - .1, y + .06, -3.205, .06, .025, .004, "#f0e8d8")
    s.ring(METAL, 3.9, 1.5, -2.9, 0, 0, 1.15, .13, "#c0b8c8")
    s.cyl(METAL, (3.9, 1.5, -3.2), (3.9, 1.5, -2.95), 1.1, "#8a88a0")
    s.ring(METAL, 3.9, 1.5, -2.8, 0, 0, .35, .035, "#e0c080")
    for i in range(3):
        a = i * 1.047
        s.box(METAL, 3.9, 1.5, -2.8, .36, .022, .022, "#e0c080", 0, 0, a)
    s.rbox(GLOSS, 0, .95, -1.5, 1.2, .03, .4, "#5a3a4a")
    s.box(WOOD, 0, .47, -1.5, .9, .47, .28, "#4a3040")
    s.box(METAL, .1, 1.03, -1.5, .32, .05, .18, "#c8a860")
    s.lamp(-1.2, 2.5, -1.5, "#ffd090", .9, 2.2, "#c8a050")
    s.lamp(1.2, 2.5, -1.5, "#ffd090", .9, 2.2, "#c8a050")
    s.strip(3.3, (-2.4,), "#dce4ff", .5)
    s.fx.append("motes 25 190 170 130 -3 .8 -3 3 2.6 1")
    return s


def water_scene(s, far=True):
    s.box(WATER, 0, -.75, -28, 60, .05, 27, "#28407a")


def lighthouse(s, x, z, k=1.0, red=True):
    h = 5.2 * k
    for i in range(5):
        c = ("#c8342e" if i % 2 == 0 else "#f0e6dc") if red else ("#3a6ac0" if i % 2 == 0 else "#f0e6dc")
        r0, r1 = .8 * k * (1 - .09 * i), .8 * k * (1 - .09 * (i + 1))
        s.cyl(STONE, (x, h * i / 5 - .4, z), (x, h * (i + 1) / 5 - .4, z), r0, c, r1)
    s.cyl(METAL, (x, h - .4, z), (x, h - .28, z), .72 * k, "#30344c")
    s.cyl(EMIT, (x, h - .28, z), (x, h + .35, z), .33 * k, (340, 260, 140))
    s.cyl(METAL, (x, h + .35, z), (x, h + .85, z), .5 * k, "#c8342e", .02)


def pier(var=""):
    s = Set()
    demo = var == "demolition"
    s.box(WATER, 0, -.95, -26, 60, .05, 24, "#30508c")
    n = 60
    for i in range(n):
        z = 3.2 - i * .2
        x = .04 * ((i * 7) % 5 - 2)
        if demo and i > 34:
            continue
        s.box(WOOD, x, -.04, z, 1.9, .035, .092, rgb("#8a6a60", .8 + .06 * ((i * 11) % 6)), 0, 0, .004 * ((i * 5) % 7 - 3))
    for z in (2.2, .4, -1.4, -3.2, -5, -6.8, -8.4):
        if demo and z < -3.4:
            continue
        for sx in (-1, 1):
            s.cyl(WOOD, (sx * 1.9, -1.4, z), (sx * 1.9, .95, z), .075, "#5a4048", .07)
            if z > -8:
                s.tube(FABRIC, (sx * 1.9, .85, z), (sx * 1.9, .45, z - .9), (sx * 1.9, .85, z - 1.8), .018, "#c8a880")
    lighthouse(s, 7.5, -17, 1.25)
    for i in range(16):
        x = -26 + i * 3.4
        h = 1.2 + (i * 29 % 7) * .55
        s.box(MATTE, x, h / 2 - .8, -34 - (i % 3), 1.5, h / 2, .5, "#323a72")
    s.rock(5.4, -.9, -12, 2.8, .7, 1.4, "#4a4e78")
    s.rock(-6.5, -1.0, -10, 2.2, .55, 1.2, "#4a4e78")
    s.bg = ("#1a2a66", "#a88aa8")
    s.fog = ("#7a78a8", 9, 40, .55)
    s.sun = ((-.6, .7, -.5), (.62, .52, .54), (.46, .46, .64), 16)
    s.rim = ((-.5, .5, -.8), (.80, .62, .74), 1.2)
    s.warm = ((1.5, 1.0, 1.2), (1, .74, .52), .3)
    s.key = ((.35, .7, 1.1), (.78, .70, .66), (.27, .26, .40))
    s.fx = ["twinkle 40 -20 -.3 -33 24 1.3 -33 5 .7", "glow2 7.5 6.6 -17 1.4 150 110 60 .4 5"]
    if var == "night":
        s.bg = ("#070c2c", "#26346e")
        s.fog = ("#202c5e", 7, 34, .6)
        s.sun = ((-.6, .7, -.3), (.24, .26, .40), (.26, .28, .44), 16)
        s.key = ((.6, .7, 1.0), (.62, .64, .72), (.17, .18, .32))
        s.rim = ((-.4, .5, -.9), (.55, .75, 1.1), 1.6)
        for x, z in ((-3.1, -2.6), (3.1, -3.4)):
            s.cyl(METAL, (x, -1, z), (x, 3.0, z), .05, "#20243e")
            s.rbox(EMIT, x, 3.1, z, .3, .16, .06, (380, 390, 420))
            s.light(x * .8, 2.6, z + .3, "#d0e0ff", 4, 2.0)
        s.fx += ["beam -3.1 3.1 -2.6 -.5 -.1 .4 60 360 34 38 48", "beam 3.1 3.1 -3.4 .6 -.1 .2 60 360 34 38 48"]
    if demo:
        s.rbox(METAL, -2.6, .9, -8.2, 1.2, .45, .8, "#e0a020")
        s.rbox(GLASS, -2.9, 1.75, -8.2, .5, .5, .6, "#38508a")
        s.box(MATTE, -2.6, .1, -8.2, 1.5, .28, .95, "#20202c")
        s.tube(METAL, (-1.9, 1.4, -8.2), (-.6, 4.8, -8.0), (.7, 3.0, -7.4), .15, "#e0a020")
        s.tube(METAL, (.7, 3.0, -7.4), (1.1, 2.2, -7.2), (.7, 1.1, -7.0), .11, "#c88a18")
        s.rbox(METAL, .6, .9, -7.0, .36, .26, .3, "#3a3a4a")
        for i in range(16):
            s.box(WOOD, .4 + 1.6 * math.sin(i * 2.4), -.45 + .1 * (i % 5), -6.2 - .7 * math.cos(i * 1.7), .55, .03, .09, "#5a4048", i * .7, .2, i * .3)
        s.fx += ["smoke 10 20 18 21 .6 -.2 -6.6 .3 1.5 2.2 -.8", "embers 30 150 130 110 -2 -.3 -6.8 2.6 2.6 -5.6 .5"]
    return s


def interview(var=""):
    s = Set()
    s.floor("#3a4468", STONE)
    s.wall("#3f568a", -2.6, 3.0, STONE)
    s.box(MATTE, 0, .6, -2.56, 12, .6, .02, "#2c3e6c")
    s.quad(tex.gradient("#10162e", "#2c3c6c"), 0, 1.72, -2.48, 1.5, .52)
    for sy in (-1, 1):
        s.box(METAL, 0, 1.72 + sy * .54, -2.46, 1.55, .03, .03, "#8a98b8")
    for sx in (-1, 1):
        s.box(METAL, sx * 1.53, 1.72, -2.46, .03, .56, .03, "#8a98b8")
    s.box(METAL, 3.2, 1.05, -2.5, .5, 1.05, .05, "#5a6c98")
    s.box(METAL, 2.85, 1.05, -2.42, .05, .012, .03, "#c8d0e0")
    s.box(MATTE, -3.1, 2.55, -2.45, .12, .07, .10, "#202640")
    s.ball(EMIT, -3.02, 2.55, -2.33, .02, (340, 40, 40))
    s.seat, s.gap = True, .82
    s.top = lambda: (s.rbox(METAL, 0, .74, .10, 1.7 if s.single else .54, .025, .44, "#66708e"), [s.cyl(METAL, (x, 0, .1), (x, .72, .1), .03, "#5a6480") for x in (-.42, .42)],
                       s.rbox(MATTE, -.05, .79, .05, .10, .028, .065, "#1c1c2a", .2), s.ball(EMIT, .0, .822, .08, .008, (360, 40, 40)))
    s.lamp(0, 2.02, .05, "#dfe8ff", 1.5, 2.4, "#28304a")
    s.warm = ((0, 1.9, .3), (.80, .88, 1.0), 1.1)
    s.key = ((-.3, 1.3, .8), (.70, .72, .80), (.17, .19, .32))
    s.fx += ["beam 0 2.0 .05 0 .75 .05 50 330 30 34 44", "smoke 5 12 14 20 .5 1.5 -.6 .2 .7 .5 .1", "flick .06 8"]
    s.fog = ("#202c50", 4, 16, .5)
    return s


def banquet(var=""):
    s = Set()
    s.floor("#6a4a4a", GLOSS)
    s.wall("#4c3c74", -4.8, 4.4, MATTE, panel="#c09a5c", trim="#c09a5c")
    for x in (-5, -2.5, 2.5, 5):
        s.window(x, 2.2, -4.78, .6, 1.4, tex.garden_night(), frame="#c09a5c", bars=1)
        for d in (-.8, .8):
            s.drape(x + d, 3.9, -4.6, .22, 3.8, "#8a2c50", folds=4)
    s.quad(tex.sign("Elena & Jason", "#f8dca0", script=True), 0, 2.7, -4.7, 1.3, .36, emit=True)
    for i, (x, z) in enumerate(((-3.6, -2.6), (3.6, -2.6), (-1.8, -3.6), (1.8, -3.6))):
        s.table(x, .76, z, .62, "#ffffff", "#e8dfe6")
        flowers(s, x, .98, z, .15, 16, i + 3)
        s.ball(EMIT, x + .25, .86, z + .1, .02, (360, 230, 100), ry=.035)
        s.light(x + .1, 1.0, z + .25, "#ffb050", 1.2, 1.0)
        for a in (-.9, .9):
            s.chair(x + math.sin(a) * .95, z - math.cos(a) * .6, -a, "#d8c0cc", "#c09a5c")
    s.seat, s.gap = True, .86
    s.top = lambda: (s.table_(0, .76, .02, .62), None)

    def table_(x, y, z, r):
        Set.table(s, x, y, z, r, "#ffffff", "#f2eaf0")
        flowers(s, x + .02, y + .13, z - .26, .10, 14, 9)
        for sx in (-.2, .24):
            s.cyl(GLASS, (sx, y, z + .16), (sx, y + .10, z + .16), .008, "#c8d4f0")
            s.cyl(GLASS, (sx, y + .10, z + .16), (sx, y + .20, z + .16), .022, "#a03048", .036)
        s.cyl(STONE, (.0, y, z + .02), (.0, y + .12, z + .02), .018, "#f4ead8")
        s.ball(EMIT, .0, y + .15, z + .02, .014, (420, 280, 120), ry=.032)
        s.light(0, y + .25, z + .1, "#ffb050", 1.3, 1.5)
    s.table_ = table_
    for x in (-2.4, 2.4):
        chandelier(s, x, 3.3, -2.9)
    chandelier(s, 0, 3.5, -2.0)
    s.warm = ((0, 1.02, .30), (1, .70, .38), .85)
    s.fx += ["motes 90 240 180 90 -4.5 .8 -4 4.5 3.2 1.2"]
    return s


def chandelier(s, x, y, z):
    s.box(METAL, x, y + .9, z, .01, .8, .01, "#c09a5c")
    for r, h in ((.42, 0), (.24, .18)):
        s.ring(METAL, x, y + h, z, 0, 1.5708, r, .014, "#e0b860")
        for i in range(10 if r > .3 else 6):
            a = i * 6.283 / (10 if r > .3 else 6)
            px, pz = x + r * math.cos(a), z + r * math.sin(a)
            s.ball(EMIT, px, y + h + .07, pz, .018, (380, 270, 130), ry=.04)
            s.ball(GLASS, px, y + h - .06, pz, .018, "#e8eeff", ry=.045)
    s.light(x, y - .1, z, "#ffc878", 3.0, 1.6)


def registry(var=""):
    s = Set()
    s.floor("#6a4a50", WOOD)
    s.wall("#5a4c84", -3.6, 3.8, MATTE, panel="#8a78a8", trim="#b08a58")
    s.window(-2.3, 2.1, -3.58, .7, 1.2, tex.garden_night(), frame="#b08a58", bars=1)
    s.window(2.3, 2.1, -3.58, .7, 1.2, tex.garden_night(), frame="#b08a58", bars=1)
    for x in (-3.2, -1.4, 1.4, 3.2):
        s.drape(x, 3.5, -3.45, .22, 3.3, "#5a3a86", folds=4)
    s.quad(tex.crest(), 0, 2.4, -3.52, .42, .42)
    s.box(WOOD, 0, .52, .55, .42, .52, .22, "#6a3e34")
    s.box(WOOD, 0, 1.06, .52, .48, .025, .28, "#8a5644", 0, .15)
    s.tube(METAL, (.12, 1.08, .55), (.12, 1.25, .60), (.05, 1.31, .42), .009, "#30344c")
    s.ball(METAL, .05, 1.32, .40, .024, "#50546c")
    for r in range(2):
        for i in range(-4, 5):
            if abs(i) > 0:
                s.chair(i * .72, -2.2 - r * .7, 0, "#a08ac0", "#b08a58")
    s.lamp(-1.2, 2.7, -1.4, "#ffd090", 1, 2.4, "#b08a58")
    s.lamp(1.2, 2.7, -1.4, "#ffd090", 1, 2.4, "#b08a58")
    s.fx.append("motes 40 210 170 110 -3 .6 -2.6 3 2.8 1")
    return s


def laundry(var=""):
    s = Set()
    s.floor("#5a6a96", GLOSS)
    s.wall("#3a5a86", -2.5, 3.1, MATTE)
    s.box(MATTE, 0, .97, -2.15, 6, .04, .38, "#c8d4e4")
    for i in range(-4, 5):
        x = i * .82
        s.rbox(METAL, x, .46, -2.12, .385, .46, .36, "#d0d8e8")
        s.ring(METAL, x, .47, -1.74, 0, 0, .235, .032, "#a8b4cc")
        s.ball(GLASS, x, .47, -1.80, .22, "#1c2c56", rz=.07)
        s.box(EMIT, x + .2, .83, -1.755, .05, .02, .004, (90, 330, 200) if i % 3 else (340, 150, 60))
        s.rbox(METAL, x, 1.72, -2.25, .385, .50, .24, "#b8c4da")
        s.ring(METAL, x, 1.74, -2.0, 0, 0, .27, .03, "#8a98b8")
        s.quad(tex.drum(i), x, 1.74, -2.0, .24, .24, emit=False)
    s.quad(tex.sign("LAUNDERETTE  24h", "#7af0ff", big=True), 0, 2.62, -2.42, 1.5, .22, emit=True)
    s.light(0, 2.5, -1.9, "#60e0ff", 2.8, 1.5)
    s.light(-2.6, 1.7, -1.4, "#ff5aa0", 2.0, .9)
    s.rbox(MATTE, 1.9, .43, -.7, .8, .03, .2, "#e06a50")
    for x in (1.3, 2.5):
        s.box(METAL, x, .2, -.7, .02, .2, .15, "#8a98b8")
    s.strip(3.0, (-1.2,), "#d0ecff", .9)
    s.rim = ((.6, .6, -.8), (.30, .85, 1.0), 1.5)
    s.warm = ((-1.2, 1.4, -.6), (1, .40, .62), .7)
    s.key = ((.3, .8, 1.0), (.66, .72, .78), (.18, .22, .36))
    s.dyn_drum = True
    s.fx.append("flick .05 7")
    return s


def flat(var=""):
    s = Set()
    s.floor("#5a4a5a", WOOD)
    s.wall("#4a4a7c", -3.4, 3.2, MATTE)
    s.window(1.8, 1.75, -3.38, 1.9, 1.3, tex.city(), bars=2, frame="#20223e")
    s.drape(-.35, 3.1, -3.2, .30, 3.0, "#50447e", folds=5)
    s.drape(3.95, 3.1, -3.2, .30, 3.0, "#50447e", folds=5)
    s.rbox(FABRIC, -2.0, .34, -2.3, 1.05, .22, .45, "#7a3a56")
    s.rbox(FABRIC, -2.0, .68, -2.66, 1.05, .36, .14, "#7a3a56")
    for x in (-3.0, -1.0):
        s.rbox(FABRIC, x, .52, -2.3, .13, .26, .44, "#6a304a")
    s.rbox(FABRIC, -2.5, .66, -2.42, .2, .16, .07, "#e0b070", .3, -.3)
    s.quad(tex.painting(2), -2.0, 1.85, -3.36, .55, .42)
    s.cyl(METAL, (-.75, 0, -2.6), (-.75, 1.5, -2.6), .016, "#c8a050")
    s.cyl(FABRIC, (-.75, 1.42, -2.6), (-.75, 1.72, -2.6), .2, "#f0d0a0", .12)
    s.light(-.75, 1.5, -2.35, "#ffc070", 2.4, 1.8)
    s.rbox(WOOD, -1.9, .30, -1.2, .6, .025, .3, "#8a6a58")
    s.rbox(FABRIC, 1.0, .5, -2.4, .34, .22, .2, "#a86a3c")
    s.rbox(METAL, 1.0, .74, -2.4, .10, .02, .02, "#c8a050")
    s.box(WOOD, 1.0, .14, -2.4, .5, .14, .3, "#3a3450")
    s.fx += ["twinkle 40 -.1 .7 -3.3 3.7 2.4 -3.3 7 .6", "motes 30 200 150 90 -3 .5 -2.4 3 2.4 1"]
    return s


def balcony(var=""):
    s = Set()
    s.floor("#6a6a8c", STONE)
    for i in range(-22, 23):
        x = i * .22
        s.cyl(METAL, (x, .05, -1.15), (x, 1.0, -1.15), .012, "#20243e")
    s.box(METAL, 0, 1.03, -1.15, 5, .03, .04, "#30365a")
    s.quad(tex.city(2), 0, 3.0, -16, 18, 6.5, emit=True, tint=(1.05, 1.05, 1.1))
    s.box(MATTE, 0, -4, -9, 20, 2, 3, "#1a2350")
    s.plant(-1.9, -.7, 1.1)
    s.plant(2.1, -.75, .9, "#4a7a4a")
    for i in range(16):
        x = -3.4 + i * .45
        s.ball(EMIT, x, 2.55 + .16 * math.cos(i * .8), -.9, .028, (380, 270, 130))
    s.light(0, 2.4, -.5, "#ffc070", 2.6, 1.2)
    s.bg = ("#0a1238", "#4a4a90")
    s.fog = ("#20306a", 10, 60, .2)
    s.fx += ["twinkle 160 -15 -1 -15.5 15 5 -15.5 8 .8", "cars 7 -1.6 -14 -16 16 6", "smoke 6 10 13 26 0 2 -8 .8 3 .3 1.2"]
    s.rim = ((-.4, .5, -.9), (.62, .60, 1.05), 1.5)
    return s


def cafe(var=""):
    s = Set()
    s.floor("#8a5c46", WOOD)
    s.wall("#7a4a50", -3.3, 3.2, STONE, trim="#d8a878")
    s.window(-1.6, 1.75, -3.28, 1.7, 1.05, tex.day_street(), frame="#e8c89a", bars=2)
    s.quad(tex.menu(), 1.75, 1.95, -3.24, .8, .62)
    s.box(WOOD, 3.6, .52, -2.4, 1.0, .52, .4, "#5a3a3e")
    s.box(WOOD, 3.6, 1.07, -2.4, 1.06, .03, .48, "#c89a6c")
    s.rbox(METAL, 3.6, 1.36, -2.5, .42, .25, .24, "#d0a868")
    for i in range(5):
        s.cyl(STONE, (2.9 + i * .1, 1.10, -2.12), (2.9 + i * .1, 1.18, -2.12), .036, "#f0e6da")
    for x, z in ((-3.4, -2.3), (1.6, -2.5)):
        s.table(x, .74, z, .38, "#a86a48")
        s.chair(x - .55, z, 1.57, "#4a7a72")
        s.chair(x + .55, z, -1.57, "#4a7a72")
    for x in (-2.6, -.4, 1.8):
        s.lamp(x, 2.35, -1.9, "#ffc478", .95, 2.2, "#d87a50")
    s.plant(-.0, -3.0, 1.1)
    s.seat, s.gap = True, .74

    def tb():
        s.table(0, .74, .04, .46, "#b0744e")
        for x in (-.2, .2):
            s.cyl(STONE, (x, .745, .10), (x, .75, .10), .075, "#f0e6da")
            s.cyl(STONE, (x, .75, .10), (x, .82, .10), .032, "#f0e6da", .042)
            s.cyl(MATTE, (x, .81, .10), (x, .815, .10), .038, "#4a2a1c")
    s.top = tb
    s.day = True
    s.key = ((-.5, .7, 1.0), (.88, .76, .60), (.32, .27, .33))
    s.rim = ((-.6, .6, -.7), (.95, .78, .58), 1.0)
    s.sun = ((-.6, .8, .1), (.55, .46, .36), (.52, .47, .52), 12)
    s.fx += ["smoke 5 34 30 28 -.2 .86 .1 .015 .06 .3 .03", "smoke 5 34 30 28 .2 .86 .1 .015 .06 .3 .03", "motes 50 230 180 110 -3 .7 -2.8 3 2.5 1"]
    return s


def lockers(var=""):
    s = Set()
    s.floor("#5a6488", GLOSS)
    s.wall("#3c4a7c", -2.8, 3.2, STONE)
    for i in range(18):
        for r in range(3):
            x, y = -4.6 + i * .52, .42 + r * .66
            op = i == 9 and r == 1
            s.box(METAL, x, y, -2.55, .248, .315, .2, "#1a1c34" if op else "#4a78a8" if (i + r) % 7 else "#5a8cc0")
            if op:
                s.box(METAL, x + .30, y, -2.13, .012, .31, .24, "#5a8cc0", .5)
                continue
            s.box(MATTE, x - .08, y + .18, -2.345, .07, .04, .004, "#f0e8d8")
            s.box(METAL, x + .17, y - .02, -2.33, .015, .05, .02, "#e0c080")
            for k in range(3):
                s.box(MATTE, x + .05, y - .16 - k * .035, -2.346, .1, .008, .003, "#28406a")
    s.quad(tex.sign("LEFT LUGGAGE", "#ffe0a0", big=True, back="#1c2650"), 0, 2.72, -2.66, 1.2, .2, emit=True)
    s.rbox(WOOD, 0, .44, -1.3, 1.6, .03, .2, "#a8704c")
    for x in (-1.3, 1.3):
        s.box(METAL, x, .21, -1.3, .03, .21, .14, "#40486c")
    s.strip(3.0, (-1.4,), "#cfe0ff", .95)
    s.fx.append("flick .09 9")
    return s


def workers(var=""):
    s = Set()
    s.floor("#6a5448", WOOD)
    s.wall("#5a6078", -2.9, 3.0, MATTE)
    for i in range(30):
        s.box(METAL, -6 + i * .42, 1.5, -2.88, .03, 1.5, .02, "#6c7490")
    s.window(-2.0, 1.7, -2.86, 1.0, .62, tex.shipyard_view(), bars=1, frame="#d8a040")
    s.quad(tex.noticeboard(1), .9, 1.75, -2.84, .75, .5)
    for i in range(6):
        c = "#f0a020" if i % 2 else "#d8e030"
        s.ball(MATTE, 2.6 + i * .3, 1.95, -2.7, .12, c, ry=.09)
        s.ball(FABRIC, 2.6 + i * .3, 1.42, -2.75, .12, ["#e07020", "#30508a"][i % 2], ry=.36, rz=.05)
    s.box(WOOD, 3.4, 2.1, -2.8, 1.1, .02, .05, "#8a6a4a")
    s.seat, s.gap = True, .78

    def tb():
        s.rbox(WOOD, 0, .74, .05, 1.5 if s.single else .52, .03, .40, "#b08050")
        s.cyl(METAL, (0, .77, -.1), (0, .98, -.1), .10, "#c0483a", .075)
        s.tube(METAL, (.09, .84, -.1), (.2, .88, -.1), (.2, .97, -.1), .014, "#c0483a")
        for x, c in ((-.28, "#e8e0d0"), (.30, "#4a80b0")):
            s.cyl(STONE, (x, .77, .14), (x, .87, .14), .042, c)
        s.box(MATTE, .06, .772, .2, .10, .002, .14, "#f6f0e4", .3)
        for x in (-.44, .44):
            s.box(METAL, x, .37, .05, .03, .37, .3, "#404864")
    s.top = tb
    s.cyl(METAL, (-3.6, 0, -2.2), (-3.6, .8, -2.2), .3, "#3a3444")
    s.box(EMIT, -3.6, .4, -1.91, .13, .09, .01, (380, 170, 50))
    s.light(-3.5, .5, -1.6, "#ff8030", 1.6, 1.5)
    s.lamp(0, 2.15, -.5, "#ffc878", 1.25, 2.6, "#4a7a6a")
    s.fx += ["smoke 6 34 32 32 0 1.05 -.1 .02 .09 .45 .05", "motes 40 200 160 100 -3 .6 -2.4 3 2.5 1"]
    s.warm = ((0, 2.0, .2), (1, .74, .44), 1.0)
    return s


def mirror(var=""):
    s = Set()
    s.floor("#4a5a7c", GLOSS)
    s.wall("#3a5a7a", -1.9, 3.0, STONE)
    for i in range(20):
        for j in range(5):
            s.box(GLOSS, -4 + i * .42, .2 + j * .29, -1.88, .2, .135, .015, "#6a98a8" if (i + j) % 5 else "#5a8498")
    s.quad(tex.gradient("#5a7aa8", "#b8c8e0"), 0, 1.95, -1.85, .85, .48)
    for sx in (-1, 1):
        s.box(EMIT, sx * .93, 1.95, -1.82, .025, .48, .02, (320, 330, 370))
    s.light(0, 1.95, -1.4, "#d8e8ff", 1.8, 1.5)
    s.rbox(STONE, 0, .86, -1.65, .7, .06, .25, "#dfe6ee")
    s.tube(METAL, (0, .92, -1.8), (0, 1.14, -1.74), (0, 1.02, -1.58), .014, "#c8d4e8")
    s.key = ((.2, .4, 1.2), (.72, .76, .86), (.20, .23, .36))
    s.rim = ((0, .4, -1), (.7, .85, 1.1), 1.7)
    s.fx.append("flick .07 9")
    return s


def edit(var=""):
    s = Set()
    s.floor("#2c2c48", FABRIC)
    s.wall("#2a2c54", -2.6, 3.0, FABRIC)
    for i, x in enumerate((-1.9, -.65, .65, 1.9)):
        s.rbox(GLASS, x, 1.42, -2.2, .56, .33, .03, "#10142c", -.12 * x)
        s.quad(tex.editor(i), x, 1.42, -2.16, .53, .30, -.12 * x, emit=True)
        s.light(x, 1.4, -1.7, ["#5a90ff", "#ff6a5a", "#70e0c0", "#b080ff"][i], 1.5, .9)
    s.rbox(WOOD, 0, .76, -1.9, 2.7, .03, .45, "#4a3a4e")
    for i in range(24):
        s.box(MATTE, -.7 + i * .06, .80, -1.62, .02, .012, .05, ["#e05040", "#50a0e0", "#e0c050"][i % 3])
    s.rbox(METAL, -1.4, .92, -1.75, .10, .12, .16, "#20202e", .4)
    for i in range(12):
        s.box(FABRIC, -4.2 + (i % 4) * .42, 1.0 + (i // 4) * .45, -2.55, .18, .20, .04, "#3c3466" if i % 2 else "#46407a")
    s.rim = ((.5, .4, -.9), (.45, .55, 1.15), 1.7)
    s.warm = ((-1.2, 1.2, -.6), (1, .42, .34), .75)
    s.key = ((-.3, .6, 1.0), (.58, .56, .68), (.16, .16, .30))
    s.fx.append("flick .08 7")
    return s


def suite(var=""):
    s = Set()
    s.floor("#3c3048", FABRIC)
    s.wall("#3c2c58", -2.7, 3.0, FABRIC)
    for i in range(9):
        for j in range(4):
            s.rbox(FABRIC, -4.0 + i * 1.0, .42 + j * .68, -2.62, .46, .30, .07, "#5a3a72" if (i + j) % 2 else "#4c3266")
    s.rbox(WOOD, 0, .78, -1.75, 1.9, .04, .5, "#6a4038")
    for i in range(18):
        s.box(METAL, -1.0 + i * .118, .835, -1.62, .010, .012, .04, "#e8dcc8")
        s.ball(METAL, -1.0 + i * .118, .84, -1.85, .018, ["#e06a4a", "#e8c060", "#70b0d8"][i % 3])
    for x in (-1.6, 1.6):
        s.rbox(WOOD, x, 1.22, -2.1, .2, .32, .18, "#2c2230")
        s.cyl(MATTE, (x, 1.12, -1.93), (x, 1.12, -1.91), .13, "#d8b060")
        s.cyl(MATTE, (x, 1.40, -1.93), (x, 1.40, -1.91), .06, "#d8b060")
    s.quad(tex.waves(), 0, 1.45, -2.2, .75, .36, emit=True)
    s.box(METAL, 0, 1.45, -2.23, .8, .41, .02, "#15141f")
    s.light(0, 1.5, -1.6, "#60d0ff", 1.7, 1.0)
    s.quad(tex.sign("RECORDING", "#ff5a4a", big=True), 2.7, 2.35, -2.5, .42, .09, emit=True)
    s.lamp(-2.7, 2.1, -1.8, "#ffb060", 1.1, 2.0, "#a85a3a")
    s.lamp(2.7, 2.0, -1.6, "#ffb060", .9, 2.0, "#a85a3a")
    s.fx.append("motes 30 200 140 90 -3 .5 -2 3 2.4 1")
    return s


def shipyard(var=""):
    s = Set()
    s.box(GLOSS, 0, -.05, -8, 30, .05, 14, "#343c62")
    s.box(METAL, -7.5, 3.2, -11, 3.6, 3.2, 1.6, "#6a3a40")
    s.box(METAL, -7.5, .8, -9.3, 3.7, .9, .4, "#8a2c30")
    for i in range(9):
        s.box(EMIT, -10.4 + i * .72, 4.6, -9.37, .13, .13, .01, (330, 240, 130))
    for x in (2.8, 9.2):
        c = "#d8902c"
        for dx in (-.9, .9):
            s.box(METAL, x + dx, 3.6, -12, .11, 3.6, .11, c)
        s.box(METAL, x + 1.2, 7.2, -12, 3.4, .16, .16, c)
        s.box(METAL, x, 7.8, -12, .5, .5, .4, c)
        for k in range(6):
            s.box(METAL, x, .8 + k * 1.15, -12, 1.05, .04, .05, c, 0, 0, .75 if k % 2 else -.75)
        s.box(METAL, x + 3.4, 5.6, -12, .012, 1.5, .012, "#c0c8d8")
        s.ball(EMIT, x, 8.45, -12, .10, (400, 50, 40))
    for i in range(7):
        s.box(METAL, -3.6 + (i % 4) * 2.5, .62 + (i // 4) * 1.25, -7.4 - (i % 2) * .4, 1.2, .6, .6, ["#2f6a8a", "#a84a3a", "#c8963a", "#4a7a5a"][i % 4])
    for x in (-3.4, 3.4):
        s.box(METAL, x, 1.3, -3.2, .09, 1.3, .09, "#50587c")
    for i in range(26):
        s.box(METAL, -3.2 + i * .256, 1.15, -3.2, .012, 1.05, .012, "#5a648c")
    s.box(METAL, 0, 2.2, -3.2, 3.4, .03, .03, "#5a648c")
    s.quad(tex.sign("EASTGATE SHIPYARD", "#ffe0a0", big=True, back="#1c2650"), 0, 2.72, -3.2, 1.8, .26, emit=True)
    for x in (-3.4, 3.4):
        s.cyl(METAL, (x, 2.6, -3.2), (x, 4.4, -3.2), .04, "#50587c")
        s.rbox(EMIT, x, 4.4, -3.1, .2, .10, .12, (380, 300, 180))
        s.light(x, 4.0, -2.7, "#ffc878", 4.0, 2.0)
    s.light(0, 2.4, -2.6, "#ffd8a0", 2.4, .9)
    s.bg = ("#080e30", "#2c3a78")
    s.fog = ("#2a3870", 6, 28, .6)
    s.fx += ["beam -3.4 4.4 -3.1 -1.6 0 .4 40 300 26 21 13", "beam 3.4 4.4 -3.1 1.6 0 .4 40 300 26 21 13", "rain 110 2 8 95 115 175 .07",
             "smoke 5 9 11 18 -2 .2 -6 .8 2.6 1.0 2.0", "embers 26 330 190 80 5 .3 -9 7 2.6 -8.5 .4", "twinkle 30 -12 1 -14 12 4 -14 6 .7"]
    s.warm = ((1.6, 2.8, -.8), (1, .78, .50), .8)
    s.rim = ((-.4, .6, -.8), (.75, .70, .80), 1.5)
    return s


def yardoffice(var=""):
    s = Set()
    s.floor("#5a4640", WOOD)
    s.wall("#4a4a5e", -2.7, 2.9, MATTE)
    s.window(-1.5, 1.65, -2.68, 1.25, .72, tex.shipyard_view(), bars=2, frame="#7a5a42")
    for i in range(12):
        s.box(MATTE, -1.5, 2.32 - i * .055, -2.6, 1.25, .012, .02, "#c0a888", 0, .5)
    s.quad(tex.blueprint(), 1.5, 1.75, -2.66, .9, .55)
    s.shelf(3.6, -2.55, 1.2, 4, "#6a4a3a", 8, .3, .5)
    desk(s, .1, -1.35, 1.1, "#6a4636", stuff=False)
    s.cyl(METAL, (-.6, .76, -1.4), (-.6, 1.12, -1.35), .014, "#3a7a5a")
    s.rbox(EMIT, -.52, 1.14, -1.28, .14, .02, .06, (330, 250, 140))
    s.cyl(METAL, (-.52, 1.15, -1.28), (-.52, 1.24, -1.28), .16, "#2a7a5a", .06)
    s.light(-.5, 1.02, -1.15, "#ffc870", 1.8, 2.0)
    s.cyl(GLASS, (.5, .76, -1.2), (.5, 1.0, -1.2), .045, "#a8682c", .03)
    s.cyl(GLASS, (.7, .76, -1.1), (.7, .85, -1.1), .035, "#c89050")
    s.rbox(METAL, -3.4, .65, -2.35, .42, .65, .3, "#4e6a62")
    for k in range(3):
        s.box(METAL, -3.4, .32 + k * .38, -2.04, .1, .012, .01, "#c8d0c8")
    s.fx += ["smoke 10 24 22 24 .2 1.2 -1 .12 .55 .8 .4", "motes 40 220 160 80 -3 .5 -2.2 3 2.4 1"]
    s.warm = ((-.5, 1.15, -.3), (1, .70, .36), 1.1)
    s.key = ((-.5, .5, 1.0), (.66, .58, .50), (.19, .17, .28))
    return s


def court(var=""):
    s = Set()
    s.floor("#5a3a38", WOOD)
    s.wall("#5a3a3c", -3.9, 4.4, WOOD, panel="#8a5c44", trim="#8a5c44")
    s.box(WOOD, 0, 1.0, -3.2, 2.2, 1.0, .5, "#6a4034")
    s.box(WOOD, 0, 2.03, -3.15, 2.35, .04, .6, "#8a5644")
    s.rbox(FABRIC, 0, 2.7, -3.65, .42, .75, .1, "#7a1c30")
    s.quad(tex.crest(), 0, 3.6, -3.8, .42, .42)
    for i in range(-14, 15):
        s.cyl(WOOD, (i * .24, 0, .52), (i * .24, .92, .52), .022, "#8a5644")
    s.box(WOOD, 0, .96, .52, 3.6, .035, .06, "#a86a50")
    s.box(WOOD, 0, .06, .52, 3.6, .06, .05, "#6a4034")
    for x in (-3.4, 3.4):
        s.window(x, 2.6, -3.88, .55, 1.2, tex.gradient("#7a90d0", "#e8d0b0"), frame="#5a3830", bars=1)
        s.light(x, 2.5, -3.2, "#c8d4ff", 2.4, 1.2)
    s.lamp(-1.6, 3.0, -1.8, "#ffd090", 1.1, 2.6, "#b08a58")
    s.lamp(1.6, 3.0, -1.8, "#ffd090", 1.1, 2.6, "#b08a58")
    s.fx += ["beam -3.4 3.8 -3.6 -1.4 0 -.4 60 240 20 23 34", "beam 3.4 3.8 -3.6 1.8 0 -.4 60 240 20 23 34", "motes 60 200 180 150 -3.4 .6 -3 3.4 3.2 .8"]
    return s


def day_sea(s):
    s.day = True
    s.bg = ("#2a78d0", "#f2d8b8")
    s.fog = ("#a8c8e8", 12, 60, .55)
    s.sun = ((.5, .9, .55), (.85, .74, .58), (.58, .62, .76), 14)
    s.key = ((.4, .8, 1.0), (.98, .86, .68), (.36, .35, .44))
    s.rim = ((-.5, .6, -.8), (1.0, .88, .70), .9)
    s.warm = ((1.2, .6, 1.0), (1, .82, .6), .25)
    s.grade = [1, 1, 1, 1.0, 1.05, .42, .20, 0]


def valletta(s, z=-30):
    r = random.Random(4)
    for i in range(46):
        x = -30 + i * 1.35
        h = 2.0 + 2.6 * math.exp(-((i - 24) / 11) ** 2) + r.uniform(0, 1.4)
        c = r.choice(["#e8c890", "#d8b078", "#f0d8a8", "#dcb888", "#e0c0a0"])
        s.box(STONE, x, h / 2 - .7, z - r.uniform(0, 3), .78, h / 2, .8, c)
        for k in range(int(h * 1.6)):
            if r.random() < .8:
                s.box(MATTE, x + r.uniform(-.5, .5), -.3 + k * .55, z + .83 - 0, .09, .15, .02, "#7a6a78")
    s.ball(STONE, 1.6, 4.6, z - 2, 1.5, "#c88a68", ry=1.7)
    s.cyl(STONE, (1.6, 2.5, z - 2), (1.6, 4.7, z - 2), 1.45, "#e8c890")
    s.cyl(STONE, (5.4, 2, z - 2), (5.4, 6.4, z - 2), .5, "#e8c890", .4)
    s.cyl(STONE, (5.4, 6.4, z - 2), (5.4, 8.2, z - 2), .42, "#c88a68", .02)


def yacht(var=""):
    s = Set()
    day_sea(s)
    s.box(WATER, 0, -1.8, -40, 80, .05, 38, "#1c6ab0")
    valletta(s)
    for i in range(38):
        s.box(WOOD, -4.6 + i * .25, -.03, -1.0, .118, .03, 4.2, "#d8a878" if i % 2 else "#cc9a6a")
    for i in range(-9, 10):
        x = i * .55
        s.cyl(METAL, (x, 0, -3.6), (x, .9, -3.6), .016, "#f0f4fa")
    for y in (.5, .9):
        s.box(METAL, 0, y, -3.6, 5.2, .016, .016, "#f0f4fa")
    s.rbox(MATTE, -2.9, .30, -2.6, .85, .24, .55, "#fbf6ee")
    s.rbox(FABRIC, -2.9, .60, -2.6, .85, .09, .55, "#3a78b8")
    s.rbox(MATTE, 3.2, .75, -2.4, .5, .75, .5, "#fbf6ee")
    s.quad(tex.sign("HONEYMOON", "#2a5a98", back="#fbf6ee", big=True), 3.2, 1.0, -1.88, .42, .10)
    s.cyl(METAL, (1.6, 0, -3.0), (1.6, 3.6, -3.0), .03, "#f0f4fa")
    s.quad(tex.gradient("#f8f0e0", "#f0e0c8"), 0, 3.3, -1.6, 4.6, 1.6, 0, 1.45)
    s.fx += ["twinkle 90 -26 -1.7 -26 26 -1.6 -9 5 .7", "motes 20 220 220 200 -4 .5 -3 4 2.5 1"]
    return s


def terrace(var=""):
    s = Set()
    day_sea(s)
    s.box(WATER, 0, -6, -50, 80, .05, 40, "#1c6ab0")
    valletta(s, -34)
    s.floor("#e0b488", STONE)
    s.box(STONE, 0, .42, -2.6, 9, .42, .14, "#f2dcb8")
    s.box(STONE, 0, .87, -2.6, 9, .05, .2, "#fbeace")
    for x in (-3.1, 3.1):
        s.cyl(WOOD, (x, 0, -2.2), (x, 2.9, -2.2), .06, "#f0e4d0")
    s.box(WOOD, 0, 2.92, -2.2, 3.6, .06, .06, "#f0e4d0")
    flowers(s, -3.1, 2.7, -2.15, .7, 70, 3, ("#d83a8a", "#e85aa0", "#c02c74"))
    flowers(s, 3.0, 2.8, -2.15, .6, 60, 8, ("#d83a8a", "#e85aa0", "#c02c74"))
    s.plant(-2.2, -2.1, 1.0, "#4a8a4a", "#c8683c")
    s.plant(2.3, -2.1, 1.2, "#4a8a4a", "#c8683c")
    s.seat, s.gap = True, .82

    def tb():
        Set.table(s, 0, .74, .04, .5, "#ffffff", "#fbf4ea")
        for x in (-.2, .2):
            s.cyl(STONE, (x, .745, .12), (x, .82, .12), .035, "#f6f2ea", .044)
            s.cyl(GLASS, (x * 1.7, .745, -.04), (x * 1.7, .87, -.04), .028, "#f0a040")
        flowers(s, 0, .86, -.16, .07, 12, 4, ("#f8d060", "#fff6e0"))
    s.top = tb
    s.fx += ["twinkle 70 -30 -5.9 -36 30 -5.8 -14 5 .7", "embers 14 240 110 170 -3.4 .4 -2 3.4 2.8 .8 -.3"]
    return s


def cemetery(var=""):
    s = Set()
    s.box(STONE, 0, -.05, -8, 26, .05, 14, "#3e5a56")
    s.box(GLOSS, 0, .0, -4, .8, .012, 9, "#5a6484")
    r = random.Random(7)
    for i in range(26):
        x, z = r.choice([-1, 1]) * r.uniform(1.6, 9), r.uniform(-9.5, -1.2)
        h = r.uniform(.35, .6)
        c = r.choice(["#7a80a0", "#8a8fa8", "#6a7294"])
        s.rbox(STONE, x, h, z, .27, h, .07, c, r.uniform(-.15, .15), 0, r.uniform(-.05, .05))
        s.ball(STONE, x, 2 * h - .06, z, .26, c, ry=.17, rz=.068)
    for i, x in enumerate((-7, -4.4, 4.2, 7.6, 11)):
        z = -10 - (i % 2)
        s.cyl(WOOD, (x, 0, z), (x, 3.4, z), .16, "#2a2438", .10)
        for k in range(9):
            a = k * 2.4
            s.tube(WOOD, (x, 2 + .16 * k, z), (x + .7 * math.cos(a), 3 + .16 * k, z), (x + 1.5 * math.cos(a), 3.3 + .28 * k, z + .5 * math.sin(a)), .035, "#2a2438")
    s.box(STONE, 0, 1.7, -14, 1.3, 1.7, .8, "#46507c")
    s.cyl(STONE, (0, 3.4, -14), (0, 5.8, -14), 1.1, "#38416c", .02)
    s.box(EMIT, 0, 1.6, -13.18, .28, .55, .01, (300, 200, 100))
    s.light(0, 1.5, -12.4, "#ffb050", 2.6, 1.6)
    for x in (-1.25, 1.25):
        s.cyl(METAL, (x, 0, -2.6), (x, 2.3, -2.6), .035, "#20243e")
        s.rbox(EMIT, x, 2.42, -2.6, .08, .12, .08, (320, 230, 130))
        s.light(x, 2.2, -2.4, "#ffc070", 2.2, 1.5)
    s.bg = ("#1a2452", "#6a78a8")
    s.fog = ("#5a689a", 4, 17, .7)
    s.fx += ["rain 230 1.5 8 120 145 200 .05", "smoke 7 9 11 16 -3 .15 -5 1.0 2.8 .3 2.4", "splash 30 120 150 220 -3 3 -3 1.5"]
    return s


def garden(var=""):
    s = Set()
    s.day = True
    s.box(STONE, 0, -.05, -8, 26, .05, 14, "#6a9a50")
    s.box(STONE, 0, .0, -1.5, .9, .012, 5, "#d8b890")
    s.box(STONE, 2.6, 1.5, -5.4, 2.4, 1.5, .5, "#f6ead8")
    s.box(STONE, 2.6, 3.3, -5.4, 2.7, .7, .9, "#8a5a48", 0, .0)
    s.window(1.5, 1.6, -4.88, .42, .42, tex.gradient("#f8d890", "#e8b060"), frame="#4a7a6a")
    s.window(3.8, 1.6, -4.88, .42, .42, tex.gradient("#f8d890", "#e8b060"), frame="#4a7a6a")
    s.box(WOOD, 2.6, 1.0, -4.88, .4, 1.0, .03, "#4a7a6a")
    r = random.Random(3)
    for i in range(34):
        x = -5.4 + i * .33
        flowers(s, x, .18 + r.uniform(0, .25), -3.4 - r.uniform(0, .5), .17, 9, i, r.choice([("#f0607a", "#f89ab0"), ("#f8d050", "#fff0b0"), ("#a878d8", "#c8a8f0"), ("#fff4ec", "#f8dcd0")]))
    for i in range(-15, 16):
        s.box(WOOD, i * .4, .42, -4.2, .05, .42, .02, "#fbf4e8")
    for y in (.3, .62):
        s.box(WOOD, 0, y, -4.22, 6.2, .035, .015, "#fbf4e8")
    s.cyl(WOOD, (-3.6, 0, -5.4), (-3.6, 2.4, -5.4), .2, "#6a4a3c", .13)
    for i in range(40):
        a, b = r.uniform(0, 6.28), r.uniform(0, 1.6)
        s.rock(-3.6 + 1.5 * math.cos(a) * math.sin(b), 2.9 + 1.2 * math.cos(b), -5.4 + 1.1 * math.sin(a) * math.sin(b), .5, .4, .45, rgb("#5a9a4c", r.uniform(.8, 1.25)))
    s.rock(-8, 0, -17, 7, 2.6, 3, "#6a9a78")
    s.rock(7, 0, -19, 9, 3.4, 3, "#7aa890")
    s.bg = ("#5aa0e0", "#fbe2c0")
    s.fog = ("#d8d8d0", 8, 34, .55)
    s.sun = ((.6, .8, .4), (.92, .78, .54), (.56, .58, .66), 13)
    s.key = ((.45, .7, 1.0), (1.0, .85, .62), (.36, .34, .40))
    s.rim = ((-.5, .5, -.8), (1.0, .82, .56), 1.2)
    s.warm = ((1.2, .8, 1.0), (1, .8, .55), .25)
    s.grade = [1, 1, 1, 1.0, 1.06, .40, .22, 0]
    s.fx += ["motes 60 250 230 150 -4 .3 -4 4 2.4 1.4 1.4", "embers 16 250 200 210 -4 .5 -4.5 4 3.4 .5 -.4"]
    return s


ALL = {k: v for k, v in globals().items() if k in (
    "street hall bridal office lobby kitchen boardroom shop station bank pier interview banquet registry laundry flat balcony cafe lockers "
    "workers mirror edit suite shipyard yardoffice court yacht terrace cemetery garden").split()}
