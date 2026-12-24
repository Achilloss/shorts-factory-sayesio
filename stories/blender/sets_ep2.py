"""Places that episode 2 adds: the bakery, Kane's tower, the classroom, the correction room."""
import math
import random

import bpy
from mathutils import Vector

import anim
import sets_common as C
import sets_ep1 as E1
from sets_common import *  # noqa: F401,F403
from sets_ep1 import *  # noqa: F401,F403
from sets_common import BLUE, PI, R, W, chair, drone, empty, expo, frame, glass, lerp, mat_plastic, plant, show, smooth, soft, spin


# ---------------------------------------------------------------- bakery
def set_bakery():
    W.sky(18, 200, strength=0.6, sun=True, sun_energy=3.2, sun_angle=2, sun_color=(1.0, 0.82, 0.7))
    expo(0.1)
    wall = soft((250, 232, 216))
    W.box("floor", (44, 40, 1), (0, 2, -0.5), W.mat_paving((236, 214, 200), 1.6)); W.box("ceil", (44, 40, 1), (0, 2, 15), soft((250, 240, 232)))
    W.box("b", (44, 1, 15), (0, 18, 7.5), wall); W.box("l", (1, 40, 15), (-20, 2, 7.5), wall); W.box("f", (44, 1, 15), (0, -18, 7.5), wall)
    W.box("r1", (1, 14, 15), (20, 12, 7.5), wall); W.box("r2", (1, 12, 15), (20, -12, 7.5), wall); W.box("r3", (1, 14, 5), (20, -1, 12.5), wall)
    W.box("street", (60, 90, 1), (50, 0, -0.5), W.mat_paving((236, 220, 214), 0.8))
    for i, y in enumerate((-14, 8, 26)):
        C.blossom(36, y, 18, 7, 500 + i)
    # brick ovens with a real glow
    W.box("ov", (15, 4, 8), (-5, 16, 4), W.mat_brick((176, 104, 82)), 0.1)
    for x in (-9, -1):
        W.box(f"ovm{x}", (4.4, 0.4, 2.6), (x, 13.95, 4.6), mat_plastic((30, 20, 16), rough=0.9, coat=0), 0.4); W.box(f"ovg{x}", (3.8, 0.3, 1.0), (x, 13.8, 3.9), W.mat_emit((255, 120, 40), 7.0), 0.2)
        W.point((x, 12.4, 4.4), 90, (1.0, 0.5, 0.2), 0.6)
    W.box("hood", (15.6, 4.4, 1), (-5, 16, 8.4), W.mat_metal((206, 170, 140), 0.35), 0.1)
    # the work table
    wd = W.mat_wood((214, 170, 126), planks=False)
    W.box("wt", (9, 3.4, 0.35), (-1.4, 4.7, 3.35), wd, 0.08)
    for sx in (-1, 1):
        for sy in (-1, 1):
            W.box(f"wtl{sx}{sy}", (0.45, 0.45, 3.2), (-1.4 + sx * 4.1, 4.7 + sy * 1.4, 1.6), wd, 0.04)
    W.box("flour", (4.2, 1.9, 0.04), (-1.6, 4.6, 3.55), mat_plastic((252, 250, 246), rough=1, coat=0), 0.02)
    P = {"dough": W.sphere("dgh", 0.75, (-1.5, 4.7, 3.75), W.mat_fabric_soft((240, 214, 170)), 3)}
    P["dough"].scale = (1.15, 0.85, 0.62)
    W.cyl("pin", 0.2, 2.2, (1.2, 4.3, 3.75), wd, 16, rot=(0, PI / 2, 0.4)); W.cyl("bowl", 0.95, 0.8, (-4.4, 4.9, 3.95), mat_plastic((150, 200, 226), rough=0.3), 28); W.cyl("bowl_f", 0.8, 0.1, (-4.4, 4.9, 4.33), mat_plastic((252, 250, 246), rough=1, coat=0), 28)
    for i in range(4):
        W.sphere(f"bun{i}", 0.45, (0.55 + i * 0.72, 5.5, 3.75), W.mat_fabric_soft((226, 160, 92)), 2)
    # the shop side: a counter of glass, bread on every shelf
    W.box("cn", (3, 12, 3.8), (6.2, 11, 1.9), W.mat_paint((250, 240, 234), 0.3), 0.1); W.box("cnt", (3.4, 12.4, 0.25), (6.2, 11, 3.9), wd, 0.05); W.box("cng", (2.6, 11, 1.7), (6.2, 11, 4.9), W.mat_glass((240, 246, 250), 0.02), 0.05)
    rnd = random.Random(4)
    bread = [(226, 160, 92), (200, 128, 66), (240, 190, 120), (170, 100, 56)]
    for i in range(12):
        W.box(f"cnb{i}", (rnd.uniform(.8, 1.3), 0.6, 0.55), (6.2 + rnd.uniform(-.5, .5), 6.2 + i * 0.85, 4.35), W.mat_fabric_soft(rnd.choice(bread)), 0.2)
    for z in (5.0, 7.6, 10.2):
        W.box(f"bs{z}", (13, 1.5, 0.22), (12.6, 17, z), wd, 0.03)
        for i in range(12):
            if rnd.random() < 0.85:
                W.box(f"bsb{z}{i}", (0.8, 0.8, rnd.uniform(.5, 1.3)), (7 + i * 1.04, 16.9, z + 0.6), W.mat_fabric_soft(rnd.choice(bread)), 0.22)
        W.box(f"ls{z}", (1.4, 9, 0.22), (-19, 6, z), wd, 0.03)
        for i in range(8):
            W.cyl(f"lj{z}{i}", 0.4, 1.1, (-19, 2.3 + i * 1.05, z + 0.68), mat_plastic(rnd.choice([(240, 214, 170), (250, 246, 240), (206, 150, 110), (246, 190, 190)]), rough=0.3), 16)
    sg = C.pic("bakery_rules", (700, 460), lambda im, d: [d.text((350, 90), "RECIPE 1", font=C.font(74), fill=(255, 255, 255, 255), anchor="mm"), d.text((350, 215), "flour  water  salt", font=C.font(56, C.MED), fill=(255, 236, 226, 255), anchor="mm"),
               d.text((350, 340), "Nothing else.", font=C.font(66), fill=(255, 214, 120, 255), anchor="mm")], bg=(150, 72, 66, 255))
    frame("rule", -13.6, 17.3, 9.8, 6.6, 4.4, sg, wood=(230, 200, 170))
    for i, (x, y) in enumerate(((-1.4, 4.7), (6.2, 9), (12, 2))):
        W.cyl(f"pl{i}", 0.9, 0.7, (x, y, 11.4), W.mat_emit((255, 226, 190), 3.0), 24); W.cyl(f"plw{i}", 0.03, 3.4, (x, y, 13.4), mat_plastic((90, 80, 80)), 6)
    for i, (x, y) in enumerate(((-15, 11), (-16.4, 12.6), (-14.2, 13))):
        W.box(f"sack{i}", (2.0, 1.6, 2.4), (x, y, 1.2), W.mat_fabric_soft((226, 206, 176)), 0.4, rot=(0, 0, 0.4 * i))
    plant(18, 15.6, 6, 91); C.round_table("bt", 14, -8, 2.0, 3.4); chair(11, -8, PI / 2, "bc1"); chair(17, -8, -PI / 2, "bc2")
    W.area((0, -4, 14.4), (0, 0, 0), 1300, 22, (1.0, 0.92, 0.84)); W.area((19, -1, 6), (0, R(90), 0), 900, 11, (1.0, 0.9, 0.84))
    P["jar"] = empty("jar"); W.cyl("jar1", 0.27, 0.72, (0, 0, 0), mat_plastic((150, 84, 44), rough=0.4), 20, parent=P["jar"]); W.cyl("jar2", 0.29, 0.2, (0, 0, 0.42), W.mat_metal((230, 230, 234), 0.3), 20, parent=P["jar"]); W.box("jar3", (0.4, 0.05, 0.34), (0, -0.26, 0), mat_plastic((250, 246, 236), rough=0.7), 0.01, parent=P["jar"])
    P["dust"] = [W.sphere(f"du{i}", 0.05, (0, 0, -50), mat_plastic((160, 92, 48), rough=1, coat=0), 1) for i in range(14)]
    return P


def tick_bakery(st, clock):
    for o in st.props["dust"]:
        o.location = (0, 0, -50)


def dough(st, t, T):
    P = st.props
    P["dough"].scale = (1.15 + 0.08 * math.sin(t * 5), 0.85 + 0.05 * math.sin(t * 5 + 1), 0.62 - 0.06 * math.sin(t * 5))
    h = anim.hand_world(st.fig["BAKER"].rig, "arm_r")
    b = st.beat["id"]
    rest = Vector((-3.0, 5.4, 3.9))
    if b == "man":
        t1 = st.T("L1")
        if t > t1 + 0.35:
            P["jar"].location = h + Vector((0, -0.1, -0.05)); P["jar"].rotation_euler = (2.6 + 0.25 * math.sin(t * 16), 0, 0)
            for i, o in enumerate(P["dust"]):
                u = (t * 2.2 + i / 14) % 1
                o.location = (h.x + 0.15 * math.sin(i * 7), h.y - 0.3 + 0.1 * math.cos(i * 5), h.z - 0.4 - u * u * max(0.1, h.z - 4.4))
        else:
            P["jar"].location, P["jar"].rotation_euler = rest, (0, 0, 0)
    else:
        P["jar"].location, P["jar"].rotation_euler = rest, (0, 0, 0)


# ---------------------------------------------------------------- pictures on the square's screen
def _headline(name, big, small, col, face=True):
    def dr(im, d):
        for y in range(720):
            u = y / 720
            d.line([0, y, 1280, y], fill=tuple(int(lerp(c, c * 0.55, u)) for c in col) + (255,))
        x = 860 if face else 640
        if face:      # the president, always smiling
            d.rounded_rectangle([90, 430, 450, 720], 30, fill=(28, 44, 96, 255)); d.polygon([(230, 430), (310, 430), (270, 520)], fill=(250, 250, 252, 255)); d.polygon([(258, 440), (282, 440), (290, 560), (270, 590), (250, 560)], fill=(186, 34, 42, 255))
            d.rounded_rectangle([140, 190, 400, 440], 44, fill=(230, 184, 148, 255)); d.rounded_rectangle([130, 150, 410, 236], 30, fill=(116, 82, 54, 255))
            for ex in (212, 328):
                d.ellipse([ex - 24, 278, ex + 24, 336], fill=(255, 255, 255, 255)); d.ellipse([ex - 11, 292, ex + 11, 324], fill=(40, 28, 22, 255))
            d.rounded_rectangle([212, 366, 328, 408], 16, fill=(255, 255, 255, 255), outline=(120, 40, 40, 255), width=6)
        for i, l in enumerate(big):
            d.text((x, 250 + i * 118 - (len(big) - 1) * 40), l, font=C.font(98 if face else 128), fill=(255, 255, 255, 255), anchor="mm")
        d.text((x, 560), small, font=C.font(50, C.MED), fill=(255, 255, 255, 255), anchor="mm")
        d.ellipse([1180, 30, 1240, 90], outline=(255, 255, 255, 255), width=8); d.ellipse([1201, 51, 1219, 69], fill=(255, 255, 255, 255))
    return C.pic("head_" + name, (1280, 720), dr)


HEAD = {1: ("speech", ["BEST SPEECH", "EVER!"], "written with love", (226, 150, 170)), 2: ("advice", ["ALWAYS", "RIGHT."], "Solace advises the president", (120, 150, 210)),
        3: ("law", ["NEW LAW", "No. 48,211"], "written in 4 seconds", (90, 110, 160)), 4: ("vote", ["NO ELECTION", "THIS YEAR"], "We already know who you'd choose.", (190, 90, 110)),
        5: ("tuesday", ["TODAY IS", "TUESDAY"], "", (120, 150, 210), False)}


def _head(i):
    def f(st, t, T):
        flip = 0.28
        C.screen(st, C.ad_png() if t < flip and st.beat["id"] != "today" else _headline(*HEAD[i]), 2.4)
    return f


headline_1, headline_2, headline_3, headline_4, headline_5 = (_head(i) for i in range(1, 6))


# ---------------------------------------------------------------- Kane's tower
def set_tower(mode="on"):
    """The top floor of Solace: glass, dark stone, a model of the city on a table, the ring on the wall."""
    on = mode == "on"
    W.sky(-4, 190, strength=0.7 if on else 0.6, sun=False, night=True)
    expo(0.95 if on else 1.2)
    fl = mat_plastic((26, 30, 40), rough=0.12, coat=1.0)
    W.box("floor", (46, 40, 1), (0, 0, -0.5), fl); W.box("ceil", (46, 40, 1), (0, 0, 18), mat_plastic((36, 40, 52), rough=0.5))
    dk = mat_plastic((44, 50, 66), rough=0.4)
    W.box("wl", (1, 40, 18), (-21, 0, 9), dk); W.box("wr", (1, 40, 18), (21, 0, 9), dk); W.box("wf", (46, 1, 18), (0, -19, 9), dk)
    for x in range(-21, 22, 7):
        W.box(f"mu{x}", (0.35, 0.7, 18), (x, 18, 9), W.mat_metal((150, 160, 180), 0.3))
    W.box("sill", (44, 1.2, 0.5), (0, 18, 0.25), W.mat_metal((150, 160, 180), 0.3))
    rnd = random.Random(9)
    for i in range(64):
        x, y = rnd.uniform(-250, 250), rnd.uniform(90, 420)
        C.tower(f"kt{i}", x, y, rnd.uniform(18, 28), 20, rnd.uniform(150, 262), glass(((84, 100, 134), (106, 104, 150), (74, 96, 142))[i % 3], 0.5 if on else 0.0), z0=-230)
    W.box("gr", (900, 900, 1), (0, 300, -230), W.mat_asphalt())
    # the ring
    for r_, d_, m in ((4.4, 0.4, W.mat_emit(BLUE, 5.0) if on else mat_plastic((50, 60, 80), rough=0.3)), (3.5, 0.46, dk)):
        W.cyl(f"ring{r_}", r_, d_, (20.3, 6, 9), m, 64, rot=(0, PI / 2, 0))
    P = {"core": W.sphere("core", 0.95, (20.2, 6, 9), W.mat_emit((200, 232, 255), 6.0), 3)}
    C.U.set_emit(P["core"], (200, 232, 255), 6.0)
    P["on"] = [on]
    # desk, chair, a city under glass
    W.box("dk", (3.6, 11, 0.4), (-13, 4, 3.7), mat_plastic((20, 22, 28), rough=0.15), 0.08)
    for y in (-0.6, 8.6):
        W.box(f"dkl{y}", (3.0, 0.4, 3.6), (-13, y, 1.8), W.mat_metal((150, 160, 180), 0.3), 0.04)
    W.box("scr", (0.15, 5, 2.8), (-13.6, 4, 5.8), W.mat_glass((190, 220, 250), 0.02)); W.box("dch", (3, 3.2, 0.6), (-17, 4, 2.2), W.mat_fabric_soft((40, 44, 58)), 0.2); W.box("dchb", (0.7, 3.2, 4.4), (-18.4, 4, 4.4), W.mat_fabric_soft((40, 44, 58)), 0.3)
    W.box("mt", (10, 7, 0.4), (10, 3, 2.7), mat_plastic((20, 22, 28), rough=0.15), 0.08); W.box("mtb", (6, 4, 2.6), (10, 3, 1.3), dk, 0.1)
    for i in range(60):
        x, y, h = 10 + rnd.uniform(-4.4, 4.4), 3 + rnd.uniform(-3, 3), rnd.uniform(.3, 1.8)
        if abs(x - 10) < 0.7 and abs(y - 3) < 0.7:
            continue
        W.box(f"mb{i}", (0.55, 0.55, h), (x, y, 2.9 + h / 2), mat_plastic((206, 214, 230), rough=0.4), 0.02)
    W.box("mbs", (0.8, 0.8, 3.8), (10, 3, 4.8), W.mat_emit(BLUE, 2.4) if on else dk, 0.05)
    for i, (x, y) in enumerate(((-18.6, 14.6), (18.4, 15.2), (18.4, -12), (-18.4, -12))):
        plant(x, y, 7, 120 + i, (50, 56, 70))
    W.box("sofa", (9, 3.6, 1.6), (4, -11, 1.3), W.mat_fabric_soft((60, 66, 84)), 0.4); W.box("sofab", (9, 1.0, 3.4), (4, -13, 2.4), W.mat_fabric_soft((60, 66, 84)), 0.4)
    for i in range(3):
        frame(f"kp{i}", -20.4, -14 + i * 5.6, 9, 4, 5.4, C.art_png(6 + i), PI / 2, (150, 160, 180))
    for x in (-10, 0, 10):
        W.box(f"cl{x}", (0.4, 26, 0.12), (x, 0, 17.4), W.mat_emit((220, 232, 255), 3.0) if on else dk)
    if on:
        W.area((0, -2, 17), (0, 0, 0), 1000, 22, (0.85, 0.92, 1.0)); W.point((18, 6, 9), 420, (0.4, 0.7, 1.0), 2.0)
    W.area((0, 17, 9), (R(-90), 0, 0), 500 if on else 900, 18, (0.45, 0.6, 1.0))
    return P


def tick_tower(st, clock):
    k = 1.0
    t = clock - st.clock
    for ln in st.beat["lines"]:
        if ln["who"] == "SOLACE" and ln["t0"] < t < ln["t1"]:
            k = 1.7 + 0.8 * math.sin(t * 17)
    C.U.set_emit(st.props["core"], (200, 232, 255) if st.props["on"][0] else (40, 48, 64), 6.0 * k if st.props["on"][0] else 0.0)


# ---------------------------------------------------------------- the classroom
def set_class():
    W.sky(24, 100, strength=0.7, sun=True, sun_energy=3.0, sun_angle=2, sun_color=(1.0, 0.9, 0.82))
    expo(0.0)
    wall = soft((236, 232, 222))
    W.box("floor", (40, 44, 1), (0, 2, -0.5), W.mat_wood((214, 178, 140))); W.box("ceil", (40, 44, 1), (0, 2, 14.5), soft((250, 248, 244)))
    W.box("b", (40, 1, 14), (0, 18.6, 7), soft((196, 216, 226))); W.box("r", (1, 44, 14), (16, 2, 7), wall); W.box("f", (40, 1, 14), (0, -18, 7), wall)
    W.box("l1", (1, 44, 3), (-16, 2, 1.5), wall); W.box("l2", (1, 44, 2.4), (-16, 2, 12.8), wall)
    for y in range(-18, 24, 8):
        W.box(f"lm{y}", (0.8, 0.8, 12), (-16, y, 7), soft((250, 248, 244)))
    W.box("lawn", (200, 300, 1), (-120, 0, -1), W.mat_grass())
    for i, y in enumerate((-12, 6, 24)):
        C.blossom(-34, y, 18, 7, 540 + i)
    bd = C.pic("blackboard", (1400, 560), lambda im, d: [d.text((330, 200), "3 + 4 = 7", font=C.font(120, C.MED), fill=(240, 244, 238, 255), anchor="mm"), d.text((330, 350), "Because Solace says so.", font=C.font(48, C.MED), fill=(200, 220, 206, 255), anchor="mm"),
               d.text((1010, 130), "TODAY'S WORDS", font=C.font(54), fill=(250, 214, 120, 255), anchor="mm"), d.text((1010, 230), "yes", font=C.font(60, C.MED), fill=(240, 244, 238, 255), anchor="mm"), d.text((1010, 315), "of course", font=C.font(60, C.MED), fill=(240, 244, 238, 255), anchor="mm"),
               d.text((1010, 400), "thank you", font=C.font(60, C.MED), fill=(240, 244, 238, 255), anchor="mm")], bg=(44, 84, 68, 255))
    frame("bb", 0, 17.9, 8, 17, 6.8, bd, wood=(190, 146, 104)); W.box("bbl", (17, 0.7, 0.2), (0, 17.5, 4.3), W.mat_wood((190, 146, 104), planks=False), 0.03)
    for i, (x, t_, c) in enumerate(((-12, "LISTEN", (236, 132, 160)), (12, "DON'T ASK", (110, 150, 210)))):
        frame(f"po{i}", x, 17.9, 8.4, 4, 5, C.pic("poster_" + t_.replace("'", "").replace(" ", ""), (400, 500), lambda im, d, t_=t_: [d.ellipse([110, 70, 290, 250], outline=(255, 255, 255, 255), width=22), d.ellipse([178, 138, 222, 182], fill=(255, 255, 255, 255)), d.text((200, 380), t_, font=C.font(66), fill=(255, 255, 255, 255), anchor="mm")], bg=c + (255,)), wood=(250, 248, 244))
    wd, ml = W.mat_wood((224, 184, 140), planks=False), W.mat_metal((150, 160, 176), 0.4)
    n = 0
    for y in (3.4, -1.6, -6.6):
        for x in (-9.6, -4.6, 0.6, 5.6, 10.8):
            yy, xx = y, ({0.6: -1.6, -4.6: -5.5}.get(x, x) if y == -1.6 else x)
            W.box(f"de{n}", (3.6, 1.9, 0.2), (xx, yy + 2.2, 2.75), wd, 0.05)
            for s in (-1, 1):
                W.box(f"del{n}{s}", (0.18, 1.5, 2.7), (xx + s * 1.6, yy + 2.2, 1.35), ml)
            W.box(f"cs{n}", (1.9, 1.7, 0.2), (xx, yy, 1.6), mat_plastic(((236, 150, 170), (140, 190, 226), (250, 210, 120))[n % 3], rough=0.4), 0.08); W.box(f"cb{n}", (1.9, 0.18, 1.5), (xx, yy - 0.95, 2.6), mat_plastic(((236, 150, 170), (140, 190, 226), (250, 210, 120))[n % 3], rough=0.4), 0.08)
            W.box(f"csl{n}", (1.3, 1.2, 1.5), (xx, yy, 0.75), ml, 0.05)
            W.box(f"bo{n}", (1.1, 0.8, 0.12), (xx + 0.5, yy + 2.3, 2.92), mat_plastic(((90, 130, 180), (210, 90, 90), (90, 160, 120))[n % 3], rough=0.6), 0.02, rot=(0, 0, 0.2 * (n % 3)))
            n += 1
    W.box("td", (5.6, 2.2, 0.25), (8.6, 14.8, 3.2), wd, 0.05); W.box("tdb", (5.2, 1.8, 3.1), (8.6, 14.8, 1.55), wd, 0.05); W.sphere("apple", 0.34, (7.4, 14.6, 3.65), mat_plastic((214, 50, 50), rough=0.25), 3); W.box("tb", (1.2, 0.9, 0.7), (9.8, 14.8, 3.7), mat_plastic((90, 130, 180), rough=0.6), 0.03)
    C.shelf(-12.6, 16.6, 5, 4.4, 0, 81); plant(14, 16, 6, 82); W.sphere("globe", 0.9, (-13, 16.4, 5.6), mat_plastic((90, 160, 210), rough=0.3), 3)
    for i in range(4):
        W.box(f"cl{i}", (7, 0.5, 0.15), (-6 if i % 2 else 6, -8 + i * 6, 13.9), W.mat_emit((255, 250, 244), 4.0))
    W.area((0, 2, 13.6), (0, 0, 0), 1300, 20, (1.0, 0.97, 0.93)); W.area((-15, 2, 7), (0, R(-90), 0), 900, 18, (1.0, 0.92, 0.86))
    return {}


def chalk(st, t, T):
    pass


# ---------------------------------------------------------------- the correction room
def set_center(mode="day"):
    on = mode == "day"
    """White, quiet, friendly. Chairs with a ring of light; a shelf with everything that was taken from people."""
    W.sky(20, 0, strength=0.2 if on else 0.05, sun=False)
    expo(0.0 if on else 0.9)
    wh = soft((232, 238, 246))
    W.box("floor", (46, 44, 1), (0, 2, -0.5), mat_plastic((214, 222, 234), rough=0.15, coat=1.0)); W.box("ceil", (46, 44, 1), (0, 2, 15.5), wh)
    W.box("b", (46, 1, 15), (0, 20, 7.5), wh); W.box("l", (1, 44, 15), (-20, 2, 7.5), wh); W.box("r", (1, 44, 15), (20, 2, 7.5), wh); W.box("f", (46, 1, 15), (0, -19, 7.5), wh)
    for y in (4.6, 11.4):
        W.box(f"st{y}", (40, 0.12, 0.2), (0, 19.4, y), W.mat_emit(BLUE, 4.0) if on else soft((120, 130, 150)))
    sg = C.pic("better", (1500, 260), lambda im, d: d.text((750, 130), "YOU ARE GETTING BETTER", font=C.font(104), fill=(70, 120, 190, 255), anchor="mm"), bg=(238, 244, 252, 255))
    W.plane("sg", 19, 3.3, (0, 19.35, 8), cast_decal(sg), rot=(PI / 2, 0, 0))
    P = {"halo": []}
    wc = W.mat_fabric_soft((236, 242, 250))
    for i, (x, y, a) in enumerate(((0, 7.0, 0), (-9.0, 11.6, 0.2), (9.4, 11.6, -0.2), (-15.4, 5.0, 0.5), (15.6, 5.0, -0.5))):
        r = empty(f"rc{i}", (x, y, 0)); r.rotation_euler = (0, 0, a)
        W.box(f"rs{i}", (3.2, 3.0, 0.6), (0, 0.1, 2.0), wc, 0.25, parent=r); W.box(f"rb{i}", (3.2, 0.7, 4.6), (0, 1.55, 4.2), wc, 0.3, parent=r, rot=(-0.08, 0, 0))
        for s in (-1, 1):
            W.box(f"ra{i}{s}", (0.6, 2.6, 0.4), (s * 1.95, 0, 3.1), wc, 0.15, parent=r)
        W.cyl(f"rp{i}", 0.5, 1.8, (0, 0.1, 0.9), W.mat_metal((180, 190, 206), 0.3), 20, parent=r); W.cyl(f"rq{i}", 1.5, 0.15, (0, 0.1, 0.08), W.mat_metal((180, 190, 206), 0.3), 32, parent=r)
        h = empty(f"halo{i}", (x, y, 8.6)); h.rotation_euler = (0, 0, a)
        bpy.ops.mesh.primitive_torus_add(major_radius=1.35, minor_radius=0.13, major_segments=48, minor_segments=10)
        t = bpy.context.object; t.name = f"tor{i}"; t.data.materials.append(W.mat_emit(BLUE, 5.0) if on else soft((120, 130, 150))); t.parent = h
        W.cyl(f"hp{i}", 0.09, 7, (0, 1.35, 3.5), W.mat_metal((180, 190, 206), 0.3), 10, parent=h)
        P["halo"].append((h, t))
    # the shelf of lost things
    W.box("lsb", (0.2, 14, 9), (-19.4, 13, 5), wh)
    for z in (2.2, 5.0, 7.8):
        W.box(f"ls{z}", (1.6, 13, 0.2), (-18.6, 13, z), W.mat_metal((190, 200, 214), 0.3), 0.03)
    for i, (y, z, c, s) in enumerate(((8, 2.8, (150, 84, 44), .6), (10, 2.9, (200, 60, 60), .8), (12.4, 2.8, (90, 140, 90), .7), (15, 2.9, (240, 200, 80), .8), (18, 2.8, (120, 90, 160), .6), (8.6, 5.6, (240, 160, 90), .7), (11.4, 5.7, (70, 110, 170), .9), (14.4, 5.6, (220, 210, 190), .7), (17.4, 5.6, (190, 90, 110), .7), (9.4, 8.4, (100, 70, 50), .8), (13, 8.4, (230, 120, 60), .7), (16.6, 8.4, (90, 150, 160), .8))):
        (W.box if i % 2 else (lambda n, sz, l, m, b: W.sphere(n, sz[0] / 2, l, m, 2)))(f"lo{i}", (s, s, s), (-18.6, y, z), mat_plastic(c, rough=0.5), 0.08)
    v = violin_prop("lv"); v.location = (-18.5, 11, 8.5); v.rotation_euler = (0, 0, 1.3)
    for i, (x, y) in enumerate(((17.6, 17), (-17, -6), (17.6, -8))):
        plant(x, y, 6, 140 + i, (226, 232, 240))
    W.box("desk", (2.4, 7, 3.4), (16.6, 11.6, 1.7), wh, 0.1); W.box("mon", (0.2, 3, 1.9), (16.6, 11.6, 5.0), W.mat_emit((120, 190, 250), 1.6) if on else soft((40, 44, 52)), 0.05)
    for x in (-10, 0, 10):
        W.box(f"cl{x}", (3, 22, 0.12), (x, 3, 14.9), W.mat_emit((240, 246, 255), 3.4) if on else soft((150, 156, 168)))
    if on:
        W.area((0, 1, 14.6), (0, 0, 0), 1700, 24, (0.94, 0.97, 1.0))
    else:       # the power is gone, the doors are open and the first light comes in
        W.box("open", (0.2, 7, 11), (19.4, -7, 5.6), W.mat_emit((255, 206, 150), 3.0)); W.area((18.6, -7, 6), (0, R(90), 0), 1500, 9, (1.0, 0.78, 0.52)); W.area((0, 1, 14.6), (0, 0, 0), 150, 24, (0.6, 0.7, 1.0))
    P["key"] = W.point((0, 5.6, 8.2), 0, (0.5, 0.78, 1.0), 0.8)
    return P


def cast_decal(p):
    import cast
    return cast.mat_decal(p)


def tick_center(st, clock):
    for i, (h, t) in enumerate(st.props["halo"]):
        h.location.z = 7.4 if i in (1, 2) else 9.4
        h.rotation_euler.z += 0.0
    st.props["key"].data.energy = 0


def halo(st, t, T):
    """The ring comes down and lights up the moment the voice asks again."""
    h, tor = st.props["halo"][0]
    if st.beat["id"] == "feel":
        h.location.z = lerp(9.6, 8.2, smooth(t / T))
        st.props["key"].data.energy = 120
    else:
        a, e = st.T("L0"), st.T("L0e")
        h.location.z = lerp(8.2, 7.55, smooth((t - a) / 1.0))
        k = math.exp(-((t - e - 0.35) / 0.4) ** 2)
        st.props["key"].data.energy = 160 + 1500 * k


# ---------------------------------------------------------------- the violin
def violin_prop(name):
    """Body along +X (neck end), strings up."""
    r = empty(name)
    m, dk = mat_plastic((168, 84, 40), rough=0.18, coat=1.0), mat_plastic((28, 20, 18), rough=0.4)
    for i, (x, s) in enumerate(((-0.62, 0.52), (0.12, 0.42))):
        o = W.sphere(f"{name}b{i}", s, (x, 0, 0), m, 3, parent=r); o.scale = (1.0, 1.0, 0.32)
    W.box(f"{name}n", (1.5, 0.14, 0.12), (0.95, 0, 0.12), dk, 0.03, parent=r); W.box(f"{name}s", (2.0, 0.08, 0.03), (0.45, 0, 0.2), W.mat_metal((230, 230, 230), 0.2), 0, parent=r); W.sphere(f"{name}h", 0.13, (1.75, 0, 0.12), m, 2, parent=r)
    return r


def violin(st, t, T):
    P = st.props
    if "violin" not in P:
        P["violin"] = violin_prop("vio"); b = P["bow"] = empty("bow")
        W.cyl("bowb", 0.04, 2.7, (0, 0, 0), W.mat_wood((150, 90, 50), planks=False), 8, rot=(0, PI / 2, 0), parent=b); W.box("bowh", (2.4, 0.03, 0.03), (0, 0, -0.12), mat_plastic((244, 240, 230)), 0, parent=b)
    f = st.fig["VIOLIN"]
    hl, hr = anim.hand_world(f.rig, "arm_l"), anim.hand_world(f.rig, "arm_r")
    x, y, z = f.head_pos(f.now)
    yaw = f.now["yaw"]
    fw, lf = Vector((math.sin(yaw), -math.cos(yaw), 0)), Vector((math.cos(yaw), math.sin(yaw), 0))
    v = P["violin"]
    take = st.beat["id"] == "take"
    if not take:
        chin = Vector((x, y, z - 0.85)) + fw * 0.75 + lf * 0.35
        d = (hl + Vector((0, 0, 0.3))) - chin
        v.location = chin + d.normalized() * 0.75
        v.rotation_euler = d.to_track_quat("X", "Z").to_euler()
        n = d.cross(Vector((0, 0, 1))).normalized()
        P["bow"].location = v.location + d.normalized() * 0.1 + Vector((0, 0, 0.24)) + n * (0.5 * math.sin(t * 5))
        P["bow"].rotation_euler = n.to_track_quat("X", "Z").to_euler()
    else:
        g = st.T("L0") + 2.0
        w = anim.hand_world(st.fig["WARDEN_1"].rig, "arm_r")
        hold = Vector((x, y, z - 1.7)) + fw * 1.25
        u = smooth((t - g) / 0.7)
        v.location = hold.lerp(w + Vector((0, 0, 0.2)), u)
        v.rotation_euler = (0.2, -0.9 + 0.5 * u, yaw + 0.4 + u)
        P["bow"].location = (x + 1.6, y - 1.2, 0.95)
        P["bow"].rotation_euler = (0, 0, 0.7)


def scan(st, t, T):
    """A drone stops in front of the two and reads them with a thin line of light."""
    r, ro = st.props["dr"][0]
    r.location = (-9.2 + 0.2 * math.sin(t * 1.7), 5.2, lerp(12.5, 8.4, smooth(t / 1.0)) if st.beat["id"] == "drone" else 8.4 + 0.1 * math.sin(t * 2.3))
    r.rotation_euler = (0.1 * math.sin(t * 1.3), 0, PI)
    spin(ro, t)
    P = st.props
    if "beam" not in P:
        P["beam"] = W.spot((0, 0, 0), (0, 0, 0), 2600, (1.0, 0.3, 0.26), 24, 0.35, 0.1)
        for c in r.children_recursive:
            if c.name.startswith(("bask", "bf")):
                c.hide_render = True
    P["beam"].location = r.location + Vector((0, 0.2, -0.6))
    aim = Vector((-10.4 + 1.6 * math.sin(t * 2.0), 11.6, 4.0)) - P["beam"].location
    P["beam"].rotation_euler = aim.to_track_quat("-Z", "Y").to_euler()


# ---------------------------------------------------------------- dinner, one metre apart
def set_dining():
    W.sky(-3, 190, strength=0.4, sun=False, night=True)
    expo(0.35)
    wall = soft((232, 206, 196))
    W.box("floor", (34, 36, 1), (0, 2, -0.5), W.mat_wood((190, 146, 108))); W.box("ceil", (34, 36, 1), (0, 2, 14.5), soft((246, 236, 230)))
    W.box("l", (1, 36, 14), (-15.5, 2, 7), wall); W.box("r", (1, 36, 14), (15.5, 2, 7), wall); W.box("f", (34, 1, 14), (0, -16, 7), wall)
    W.box("b1", (34, 1, 3.4), (0, 17, 1.7), wall); W.box("b2", (34, 1, 3), (0, 17, 12.6), wall); W.box("b3", (9, 1, 14), (-12.6, 17, 7), wall); W.box("b4", (9, 1, 14), (12.6, 17, 7), wall)
    for x in (-8, 0, 8):
        W.box(f"wm{x}", (0.3, 0.4, 8), (x, 17, 7.2), soft((250, 246, 242)))
    rnd = random.Random(12)
    for i in range(16):
        C.tower(f"dt{i}", rnd.uniform(-90, 90), rnd.uniform(60, 150), rnd.uniform(12, 20), 14, rnd.uniform(40, 90), glass(((120, 120, 170), (150, 110, 150), (100, 130, 180))[i % 3], 0.5), z0=-40)
    wd = W.mat_wood((206, 160, 116), planks=False)
    W.box("tt", (7.0, 5.2, 0.3), (0, 7.6, 3.3), wd, 0.08)
    for sx in (-1, 1):
        for sy in (-1, 1):
            W.box(f"tl{sx}{sy}", (0.35, 0.35, 3.2), (sx * 3.1, 7.6 + sy * 2.2, 1.6), wd, 0.04)
    W.box("rn", (7.1, 1.3, 0.03), (0, 7.6, 3.47), W.mat_fabric_soft((236, 150, 160)), 0.01)
    for i, (x, y, a) in enumerate(((-4.6, 7.4, 1.0), (4.6, 7.4, -1.0), (-1.6, 11.3, 0.1), (1.8, 11.3, -0.1))):
        chair(x, y, a, f"dc{i}")
    pl = mat_plastic((250, 250, 252), rough=0.15, coat=1.0)
    for i, (x, y) in enumerate(((-2.5, 7.3), (2.5, 7.3), (-1.4, 9.2), (1.5, 9.2))):
        W.cyl(f"pl{i}", 0.72, 0.07, (x, y, 3.5), pl, 28)
        W.sphere(f"fd{i}", 0.34, (x - 0.1, y, 3.6), W.mat_fabric_soft((226, 150, 84)), 2); W.sphere(f"fg{i}", 0.2, (x + 0.3, y + 0.1, 3.6), W.mat_fabric_soft((110, 170, 80)), 2)
        W.cyl(f"gl{i}", 0.22, 0.6, (x + 0.8, y + 0.45, 3.78), W.mat_glass((200, 226, 250), 0.02), 16)
    for i, a in enumerate((0, 2.1, 4.2)):
        W.sphere(f"fl{i}", 0.3, (0.24 * math.cos(a), 6.2 + 0.24 * math.sin(a), 4.3), mat_plastic(((250, 170, 190), (250, 220, 120), (240, 130, 150))[i], rough=0.6), 2)
    W.cyl("vase", 0.24, 0.8, (0, 6.2, 3.85), mat_plastic((150, 190, 226), rough=0.2), 20)
    W.cyl("lsh", 1.5, 1.0, (0, 7.8, 10.2), W.mat_emit((255, 214, 160), 2.6), 32); W.cyl("lco", 0.04, 4, (0, 7.8, 12.5), mat_plastic((60, 50, 50)), 6)
    for i, (x, z) in enumerate(((-12.6, 8), (12.6, 8))):
        frame(f"df{i}", x, 16.4, z, 4.2, 5.2, C.art_png(3 + i))
    frame("dfl", -14.9, 4, 8, 5.4, 4.2, C.art_png(8), PI / 2); C.shelf(14.0, 4, 8, 6, -PI / 2, 33)
    plant(-12.6, 13.6, 6.5, 71); plant(12.8, 13.4, 5.6, 72)
    W.box("side", (6, 2, 3), (-11, -9, 1.5), wd, 0.08)
    W.point((0, 7.4, 9.2), 700, (1.0, 0.78, 0.54), 0.8); W.area((0, -5, 13.6), (0, 0, 0), 460, 16, (1.0, 0.84, 0.7)); W.area((0, 16.4, 7), (R(-90), 0, 0), 260, 14, (0.6, 0.7, 1.0))
    return {}


def blue_horse(st, t, T):
    """The boy holds up his drawing."""
    P = st.props
    if "horse" not in P:
        def dr(im, d):
            b, k = (60, 110, 226, 255), (30, 60, 150, 255)
            d.rounded_rectangle([150, 170, 380, 290], 40, fill=b); d.polygon([(340, 200), (410, 80), (470, 100), (420, 250)], fill=b); d.rounded_rectangle([400, 70, 530, 130], 24, fill=b)
            for x in (165, 215, 300, 345):
                d.rounded_rectangle([x, 270, x + 32, 400], 10, fill=b)
            d.line([(150, 190), (90, 230), (80, 310)], fill=k, width=20); d.line([(400, 90), (350, 200)], fill=k, width=18); d.ellipse([446, 84, 460, 98], fill=(255, 255, 255, 255))
            d.ellipse([40, 30, 120, 110], fill=(250, 200, 60, 255)); d.line([(20, 408), (580, 408)], fill=(90, 170, 90, 255), width=14)
        P["horse"] = W.plane("horse", 2.1, 1.5, (0, 0, -50), C.unlit(C.pic("horse", (600, 430), dr, bg=(250, 248, 240, 255)), 0.75), rot=(PI / 2 - 0.15, 0, 0))
    f = st.fig["X_k"]
    hl, hr = anim.hand_world(f.rig, "arm_l"), anim.hand_world(f.rig, "arm_r")
    m = (hl + hr) / 2
    yaw = f.now["yaw"]
    P["horse"].location = m + Vector((math.sin(yaw) * 0.55, -math.cos(yaw) * 0.55, -0.55)); P["horse"].scale = (0.85, 0.85, 0.85)
    P["horse"].rotation_euler = (PI / 2 - 0.15, 0, yaw)
