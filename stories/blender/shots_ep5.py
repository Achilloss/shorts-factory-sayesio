"""Episode 5 - The World Where No One Dies: same rules and look as the earlier episodes.

  * fixed cast: ELDER (looks 30, is 700; the same white clothes in every shot), his old golden retriever,
    the SCIENTIST at the lab, two LEADERS who never leave their chairs, two young people in the park
  * realistic Cycles sets, Roblox-style figures, wide / medium framing, slow camera moves
  * the boardroom portraits are renders of the leaders themselves (prep_ep5.py makes them)
"""
import math
import os
import random

import bpy

import anim
import cast
import world as W
from anim import lerp, smooth, yaw_to
from shots_ep1 import chair, expr_at, say, wall_with_window
from shots_ep3 import mat_curtain, phone, tower
from shots_ep2 import park_set, kneel_pose

GRADE = {}
TEX = cast.TEX_DIR
HAND = "/usr/share/fonts/truetype/freefont/FreeSerifItalic.ttf"
BOLD = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
MED = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"


def _png(name, fn, size):
    from PIL import Image
    path = os.path.join(TEX, name)
    if not os.path.exists(path):
        im = Image.new("RGB", size, (0, 0, 0))
        fn(im)
        im.save(path)
    return path


# ---------------------------------------------------------------- textures
def lab_screen_png():
    """The result on the lab's big screen: the ageing curve falls to zero."""
    from PIL import ImageDraw, ImageFont

    def draw(im):
        d = ImageDraw.Draw(im)
        w, h = im.size
        d.rectangle([0, 0, w, h], fill=(10, 22, 34))
        for x in range(60, w, 60):
            d.line([(x, 90), (x, h - 60)], fill=(24, 46, 64), width=1)
        for y in range(90, h - 50, 50):
            d.line([(40, y), (w - 30, y)], fill=(24, 46, 64), width=1)
        fb = ImageFont.truetype(BOLD, 46)
        fm = ImageFont.truetype(MED, 26)
        d.text((40, 22), "CELLULAR AGEING", font=fb, fill=(220, 236, 248))
        pts = []
        for i in range(0, 101):
            x = 40 + i * (w - 80) / 100
            k = i / 100
            v = 0.9 - 0.25 * k if k < 0.6 else max(0.0, 0.75 - (k - 0.6) * 2.6)
            pts.append((x, 100 + (h - 190) * (1 - v)))
        d.line(pts, fill=(80, 220, 170), width=6)
        d.ellipse([pts[-1][0] - 12, pts[-1][1] - 12, pts[-1][0] + 12, pts[-1][1] + 12], fill=(120, 255, 200))
        d.text((w - 310, h - 52), "0.00 %   STOPPED", font=fm, fill=(120, 255, 200))
    return _png("ep5_lab_screen.png", draw, (1024, 576))


def journal_png():
    """Two open pages of his old journals: plans for each century, every one of them crossed 'later'."""
    from PIL import ImageDraw, ImageFont

    def draw(im):
        d = ImageDraw.Draw(im)
        w, h = im.size
        d.rectangle([0, 0, w, h], fill=(232, 220, 190))
        d.rectangle([w // 2 - 6, 0, w // 2 + 6, h], fill=(196, 180, 146))
        for y in range(120, h - 30, 46):
            d.line([(40, y), (w // 2 - 30, y)], fill=(178, 196, 214), width=2)
            d.line([(w // 2 + 30, y), (w - 40, y)], fill=(178, 196, 214), width=2)
        f = ImageFont.truetype(HAND, 44)
        fs = ImageFont.truetype(HAND, 34)
        ink = (34, 42, 84)
        red = (160, 40, 36)
        left = [("Year 100", "See the whole world."), ("Year 230", "Write my book.")]
        right = [("Year 410", "More time with family."), ("Year 650", "Start. Really start.")]
        for col, items in ((60, left), (w // 2 + 50, right)):
            y = 70
            for head, line in items:
                d.text((col, y), head, font=fs, fill=ink)
                d.text((col + 10, y + 46), line, font=f, fill=ink)
                tw = d.textlength(line, font=f)
                d.line([(col + 10, y + 72), (col + 20 + tw, y + 66)], fill=red, width=3)
                d.text((col + 30 + tw * 0.4, y + 104), "later", font=fs, fill=red)
                y += 220
    return _png("ep5_journal.png", draw, (1400, 1000))


def plaque_png(text):
    from PIL import ImageDraw, ImageFont
    name = "ep5_plaque_" + text.replace(" ", "_") + ".png"

    def draw(im):
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, im.width, im.height], fill=(176, 140, 70))
        d.rectangle([6, 6, im.width - 7, im.height - 7], outline=(120, 92, 40), width=3)
        f = ImageFont.truetype(BOLD, 52)
        tw = d.textlength(text, font=f)
        d.text(((im.width - tw) / 2, 16), text, font=f, fill=(52, 36, 16))
    return _png(name, draw, (300, 96))


def portrait_path(who):
    return os.path.join(TEX, f"ep5_portrait_{who}.png")


# ---------------------------------------------------------------- props
def text3d(name, body, loc, size, mat, rot=(math.pi / 2, 0, 0), extrude=0.08):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.body = body
    o.data.size = size
    o.data.extrude = extrude
    o.data.align_x = "CENTER"
    o.data.materials.append(mat)
    return o


def cake(x, y, z, lit=True):
    """A small two-tier cake on a plate with '700' candles; the flames are tiny emissive drops."""
    W.cyl("plate", 1.9, 0.08, (x, y, z + 0.04), cast.mat_plastic((240, 240, 236), rough=0.2), 40)
    W.cyl("cake1", 1.55, 0.9, (x, y, z + 0.53), cast.mat_plastic((244, 232, 214), rough=0.6, coat=0), 40)
    W.cyl("cake2", 1.1, 0.6, (x, y, z + 1.28), cast.mat_plastic((244, 232, 214), rough=0.6, coat=0), 40)
    W.cyl("icing", 1.58, 0.12, (x, y, z + 0.96), cast.mat_plastic((214, 120, 132), rough=0.5, coat=0), 40)
    for i in range(10):
        a = i * math.tau / 10
        W.sphere(f"berry{i}", 0.13, (x + 1.0 * math.cos(a), y + 1.0 * math.sin(a), z + 1.62),
                 cast.mat_plastic((170, 30, 40), rough=0.3), 1)
    wax = cast.mat_plastic((120, 170, 220), rough=0.4)
    t = text3d("candles", "700", (x, y - 0.1, z + 1.58), 0.9, wax, extrude=0.1)
    flames = []
    if lit:
        for i, dx in enumerate((-0.42, 0.0, 0.42)):
            f = W.sphere(f"flame{i}", 0.07, (x + dx, y - 0.1, z + 2.42), W.mat_emit((255, 180, 90), 40.0), 1)
            f.scale = (1, 1, 1.8)
            flames.append(f)
        W.point((x, y - 0.6, z + 2.6), 60, (1.0, 0.7, 0.4), 0.2)
    return t, flames


def journals(x, y, z, n=5, seed=2):
    rnd = random.Random(seed)
    cols = ((92, 60, 40), (60, 70, 92), (120, 40, 40), (70, 90, 60), (140, 110, 70), (50, 50, 56))
    for i in range(n):
        W.box(f"journal{i}", (1.5, 2.0, 0.32), (x + rnd.uniform(-0.15, 0.15), y + rnd.uniform(-0.1, 0.1), z + 0.17 + i * 0.34),
              cast.mat_plastic(cols[i % len(cols)], rough=0.7, coat=0), 0.04, rot=(0, 0, rnd.uniform(-0.2, 0.2)))


def open_journal(name, loc, rot=(0, 0, 0), w=3.2):
    h = w * 1000 / 1400
    W.box(name + "_cover", (w + 0.2, h + 0.16, 0.06), (loc[0], loc[1], loc[2] - 0.04), cast.mat_plastic((92, 60, 40), rough=0.7), 0.02,
          rot=rot)
    return W.plane(name, w, h, loc, cast.mat_decal(journal_png()), rot=rot)


# ---------------------------------------------------------------- sets
def lab_set():
    W.sky(40, 120, strength=0.3, sun=False)
    bpy.context.scene.view_settings.exposure = 0.1
    W.box("floor", (80, 60, 1.0), (0, 10, -0.5), W.mat_paint((206, 210, 214), 0.3))
    wall = W.mat_paint((232, 236, 238), 0.5)
    W.box("back", (80, 1.0, 22), (0, 22, 11), wall)
    W.box("side_l", (1.0, 60, 22), (-26, 0, 11), wall)
    W.box("side_r", (1.0, 60, 22), (26, 0, 11), wall)
    for x in (-14, 0, 14):
        W.box(f"panel{x}", (10, 1.2, 0.3), (x, 6, 20), W.mat_emit((240, 248, 255), 9.0))
    W.area((0, 4, 19), (0, 0, 0), 5000, 26, (0.95, 0.98, 1.0))
    W.area((-12, -24, 10), (math.radians(72), 0, math.radians(-22)), 1600, 14, (1.0, 0.96, 0.9))
    # the big result screen on the back wall
    W.box("screen_frame", (17, 0.5, 9.8), (0, 21.3, 10.5), W.mat_metal((40, 42, 46), 0.4))
    W.plane("screen", 16, 9, (0, 21.0, 10.5), W.mat_emit((255, 255, 255), 0.0), rot=(math.pi / 2, 0, 0))
    scr = bpy.data.objects["screen"]
    scr.data.materials.clear()
    scr.data.materials.append(cast.mat_decal(lab_screen_png()))
    W.box("screen_glow", (16, 0.05, 9), (0, 21.05, 10.5), W.mat_emit((80, 200, 180), 0.0))
    W.area((0, 18, 10), (math.radians(-90), 0, 0), 500, 14, (0.5, 0.9, 0.85))
    # benches with equipment
    top = cast.mat_plastic((40, 44, 50), rough=0.3)
    leg = W.mat_metal((180, 184, 190), 0.3)
    for i, (x, y) in enumerate(((-12, 12), (12, 12))):
        W.box(f"bench{i}", (12, 4, 0.3), (x, y, 3.6), top, 0.03)
        W.box(f"bench{i}_b", (11.6, 3.6, 3.4), (x, y, 1.7), cast.mat_plastic((226, 230, 234), rough=0.5, coat=0), 0.04)
        for j in range(3):
            W.cyl(f"flask{i}{j}", 0.35, 1.2, (x - 3 + j * 1.6, y - 0.5, 4.35), W.mat_glass((200, 230, 220)), 16)
            W.cyl(f"liq{i}{j}", 0.3, 0.6, (x - 3 + j * 1.6, y - 0.5, 4.05),
                  W.mat_emit(((80, 220, 170), (120, 170, 255), (240, 200, 90))[j], 1.5), 16)
        W.box(f"micro{i}", (1.2, 1.4, 2.0), (x + 3.5, y, 4.75), cast.mat_plastic((236, 236, 236), rough=0.4))
        W.box(f"monitor{i}", (3.2, 0.2, 2.0), (x + 0.5, y + 1.3, 5.2), W.mat_emit((140, 200, 230), 1.2), 0.04)


def city_night(lit_share=0.35):
    """Skyline for the fireworks: glass towers with glowing panes, low blocks, a river of lamps."""
    W.sky(-8, 200, strength=0.05, sun=False, stars=True, night=True)
    bpy.context.scene.view_settings.exposure = 0.6
    W.box("ground", (1600, 1600, 1.0), (0, 400, -0.5), W.mat_asphalt())
    rnd = random.Random(9)
    cols = ((60, 70, 84), (70, 78, 90), (54, 60, 72))
    for i in range(16):
        x = -260 + i * 34 + rnd.uniform(-8, 8)
        y = 260 + rnd.uniform(0, 160)
        h = rnd.uniform(60, 170)
        tower(f"tw{i}", x, y, rnd.uniform(18, 26), rnd.uniform(18, 26), h, mat_curtain(rnd.choice(cols), lit=lit_share))


def balcony(y=0):
    W.box("balcony", (40, 20, 1.0), (0, y, -0.5), W.mat_paving((150, 146, 140), 1.2))
    glass = W.mat_glass((200, 220, 230))
    W.box("rail_glass", (40, 0.2, 3.2), (0, y + 9.6, 1.6), glass)
    W.box("rail_top", (40, 0.5, 0.25), (0, y + 9.6, 3.3), W.mat_metal((170, 174, 180), 0.3))


def boardroom():
    W.sky(30, 140, strength=0.4, sun=True, sun_energy=2.5, sun_angle=3.0)
    bpy.context.scene.view_settings.exposure = 0.0
    W.box("floor", (80, 60, 1.0), (0, 0, -0.5), W.mat_wood((96, 64, 42)))
    panel = W.mat_wood((112, 74, 46), planks=False)
    W.box("back", (80, 1.0, 18), (0, 24, 9), panel)
    W.box("side_l", (1.0, 60, 18), (-24, 0, 9), panel)
    W.box("rug", (34, 20, 0.1), (0, 6, 0.05), cast.mat_plastic((80, 30, 34), rough=0.9, coat=0))
    W.area((0, 6, 17), (0, 0, 0), 3600, 22, (1.0, 0.9, 0.78))
    W.area((-20, -26, 10), (math.radians(72), 0, math.radians(-30)), 1500, 14, (0.9, 0.94, 1.0))
    # long table, the two chairs that never empty
    desk = W.mat_wood((70, 44, 30), planks=False)
    W.box("table", (28, 7, 0.45), (0, 8, 3.6), desk, 0.06)
    W.box("table_base", (22, 3, 3.3), (0, 8, 1.7), desk, 0.04)
    chair(-5.0, 13.0, 0.0, "ch_a")
    chair(5.0, 13.0, 0.0, "ch_b")
    for i, x in enumerate((-10, 10)):
        chair(x, 3.4, 0.0, f"ch_e{i}")
    W.box("papers", (2.2, 3.0, 0.06), (-5, 9.2, 3.86), cast.mat_plastic((240, 238, 230), rough=0.8, coat=0))
    W.box("papers2", (2.2, 3.0, 0.06), (5, 9.2, 3.86), cast.mat_plastic((240, 238, 230), rough=0.8, coat=0))
    # the portraits along the back wall: the same two faces, century after century
    frame = W.mat_metal((170, 132, 60), 0.35)
    years = [("LEADER_1", "2150"), ("LEADER_2", "2290"), ("LEADER_1", "2430"), ("LEADER_2", "2570"),
             ("LEADER_1", "2710")]
    for i, (who, yr) in enumerate(years):
        x = -18 + i * 9
        W.box(f"pframe{i}", (5.6, 0.4, 7.0), (x, 23.3, 11.2), frame, 0.08)
        W.plane(f"portrait{i}", 5.0, 6.25, (x, 23.05, 11.2), cast.mat_decal(portrait_path(who)), rot=(math.pi / 2, 0, 0))
        W.plane(f"plaque{i}", 2.2, 0.7, (x, 23.05, 6.9), cast.mat_decal(plaque_png(yr)), rot=(math.pi / 2, 0, 0))
        W.spot((x, 19, 16.5), (math.radians(28), 0, 0), 260, (1.0, 0.85, 0.66), 50, 0.6, 0.2)


def flat(night=False, morning=False):
    """His flat: a wooden floor, a big window on the back wall, a table, a rug by the window for the dog."""
    if night:
        W.sky(-6, 200, strength=0.04, sun=False, night=True)
        bpy.context.scene.view_settings.exposure = 0.4
    elif morning:
        W.sky(10, 160, strength=0.8, sun=True, sun_energy=4.0, sun_angle=1.5, sun_color=(1.0, 0.8, 0.6))
        bpy.context.scene.view_settings.exposure = 0.0
    else:
        W.sky(4, 210, strength=0.5, sun=True, sun_energy=3.0, sun_angle=2.0, sun_color=(1.0, 0.6, 0.36))
        bpy.context.scene.view_settings.exposure = 0.2
    W.box("floor", (60, 50, 1.0), (0, 0, -0.5), W.mat_wood((150, 112, 76)))
    wallm = W.mat_plaster((228, 222, 210))
    wall_with_window(20, -26, 26, 16, -10, 10, 3, 13, wallm, "back")
    W.box("side_l", (1.0, 44, 16), (-22, -2, 8), wallm)
    W.box("side_r", (1.0, 44, 16), (22, -2, 8), wallm)
    # a view of trees and a low skyline through the window
    for i, (x, y, h) in enumerate(((-30, 70, 26), (-6, 90, 30), (20, 76, 24), (44, 96, 30))):
        W.tree(x, y, h=h, r=10, seed=60 + i)
    W.box("outside_ground", (300, 200, 1), (0, 140, -6), W.mat_grass())
    # the dog's rug and bowl by the window
    W.box("dog_rug", (9, 6, 0.1), (13, 14, 0.05), cast.mat_plastic((150, 60, 52), rough=0.95, coat=0))
    W.cyl("bowl", 0.9, 0.5, (17.5, 11.5, 0.25), W.mat_metal((180, 184, 190), 0.3), 24)
    # the table with the cake and the journals
    desk = W.mat_wood((112, 76, 48))
    W.box("table", (12, 6, 0.35), (-5, 2, 3.4), desk, 0.04)
    for lx in (-10.5, 0.5):
        for ly in (-0.5, 4.5):
            W.box(f"tleg{lx}{ly}", (0.4, 0.4, 3.3), (lx, ly, 1.65), desk, 0.03)
    chair(-5, 4.9, 0.0, "ch_elder")
    W.box("shelf", (8, 2, 10), (-18, 14, 5), W.mat_wood((96, 66, 44), planks=False), 0.03)
    journals(-18, 13.8, 10.0, 4, 7)
    if night:
        W.point((-5, -1, 10), 300, (1.0, 0.76, 0.5), 1.0)
        W.box("lamp_shade", (2.0, 2.0, 1.2), (-5, 2, 11.5), cast.mat_plastic((230, 210, 170), rough=0.8, coat=0))
    else:
        W.area((0, 30, 9), (math.radians(-90), 0, 0), 1800, 18, (1.0, 0.86, 0.66))
        W.area((-6, -22, 10), (math.radians(72), 0, math.radians(-10)), 900, 14, (0.9, 0.94, 1.0))


def meadow(golden=True):
    if golden:
        W.sky(3, 180, strength=0.8, sun=True, sun_energy=4.0, sun_angle=1.6, sun_color=(1.0, 0.56, 0.3), air=1.6, dust=3.0)
        bpy.context.scene.view_settings.exposure = -0.1
    else:
        W.sky(16, 140, strength=0.8, sun=True, sun_energy=4.6, sun_angle=1.5, sun_color=(1.0, 0.9, 0.8))
        bpy.context.scene.view_settings.exposure = -0.35
    W.box("field", (1200, 1200, 1.0), (0, 300, -0.5), W.mat_grass())
    W.box("path", (5, 400, 0.12), (-14, 150, 0.03), W.mat_paving((170, 150, 116), 1.2))
    rnd = random.Random(14)
    for i in range(10):
        side = -1 if i % 2 else 1
        W.tree(side * rnd.uniform(60, 160), rnd.uniform(80, 360), h=rnd.uniform(24, 34), r=rnd.uniform(9, 13), seed=80 + i)
    W.box("hill", (900, 60, 30), (0, 520, -8), W.mat_leaves((70, 96, 46)))
    flowers = [cast.mat_plastic(c, rough=0.6, coat=0) for c in ((240, 220, 90), (236, 236, 240), (210, 110, 160))]
    for i in range(70):
        W.box(f"fl{i}", (0.35, 0.35, 0.35), (rnd.uniform(-40, 40), rnd.uniform(-10, 70), 0.3), rnd.choice(flowers))


# ---------------------------------------------------------------- shots
def shot_lab(total):
    """The lab, the day ageing stopped: the scientist throws her arms up; he smiles at the screen."""
    lab_set()
    sci = cast.build("SCIENTIST", expr=dict(mouth="open", brows="raised"))
    eld = cast.build("ELDER", expr=dict(mouth="neutral", brows="neutral"))
    cam = W.camera((-6, -22, 7.0), (0, 14, 7.5), lens=30, fstop=6.0)
    W.freeze_static([sci["root"], eld["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.stand_pose(sci, t)
        cheer = smooth((u - 0.32) / 0.08)
        bounce = 0.12 * abs(math.sin(t * 6.0)) * cheer * (1 - smooth((u - 0.7) / 0.1))
        sci["hip"].location.z += bounce
        sci["arm_l"].rotation_euler = (lerp(0, -2.9, cheer), lerp(0, -0.25, cheer), 0)
        sci["arm_r"].rotation_euler = (lerp(0, -2.9, cheer), lerp(0, 0.25, cheer), 0)
        turn = smooth((u - 0.5) / 0.14)
        sci["head"].rotation_euler = (lerp(-0.2, 0.05, turn), 0, lerp(0.0, -0.3, turn))
        anim.place(sci, -3.2, 6.0, yaw_to(lerp(0.1, 0.75, turn), lerp(1, -1, turn)))
        anim.place(eld, 3.0, 5.2, yaw_to(lerp(-0.15, -0.75, turn), lerp(1, -1, turn)))
        anim.stand_pose(eld, t)
        eld["head"].rotation_euler = (lerp(-0.15, 0.0, turn), 0, lerp(0.0, 0.3, turn))
        expr_at(sci, "SCIENTIST", t, [(0, dict(mouth="open", brows="raised")),
                                      (0.32 * total, dict(mouth="big_smile", brows="raised"))], st)
        expr_at(eld, "ELDER", t, [(0, dict(mouth="neutral", brows="raised")),
                                  (0.4 * total, dict(mouth="big_smile", brows="raised"))], st)
        W.aim(cam, (lerp(-6, 2, smooth(u)), lerp(-22, -15, smooth(u)), lerp(7.0, 6.4, u)), (lerp(-1, 0, u), lerp(10, 5.6, smooth(u)), lerp(8.0, 5.6, smooth(u))))
    return update


def _burst(name, n, seed, col):
    rnd = random.Random(seed)
    mat = W.mat_emit(col, 60.0)
    parts = []
    for i in range(n):
        th = rnd.uniform(0, math.tau)
        ph = math.acos(rnd.uniform(-1, 1))
        v = (math.sin(ph) * math.cos(th), math.sin(ph) * math.sin(th), math.cos(ph))
        o = W.sphere(f"{name}_{i}", 0.9, (0, 0, -500), mat, 1)
        parts.append((o, v, rnd.uniform(0.8, 1.0)))
    return parts


def _place_burst(parts, centre, t, t0, R=26.0, life=2.6):
    k = (t - t0) / life
    for o, v, sp in parts:
        if k < 0 or k > 1:
            o.location = (0, 0, -500)
            continue
        r = R * sp * (1 - (1 - k) ** 2.2)
        sag = 9.0 * k * k
        o.location = (centre[0] + v[0] * r, centre[1] + v[1] * r, centre[2] + v[2] * r - sag)
        s = max(0.05, 1.0 - k)
        o.scale = (s, s, s)


def shot_party(total):
    """That night: fireworks over the city. He and the scientist watch from a balcony, then turn to each other."""
    city_night()
    balcony()
    sci = cast.build("SCIENTIST", expr=dict(mouth="big_smile", brows="raised"))
    eld = cast.build("ELDER", expr=dict(mouth="big_smile", brows="raised"))
    W.point((0, -6, 12), 900, (1.0, 0.8, 0.6), 2.0)
    bursts = [(_burst("fwA", 60, 1, (255, 140, 90)), (-60, 300, 150), 0.2),
              (_burst("fwB", 60, 2, (120, 200, 255)), (50, 340, 180), 1.4),
              (_burst("fwC", 60, 3, (255, 220, 120)), (-10, 380, 200), 2.6),
              (_burst("fwD", 60, 4, (200, 120, 255)), (80, 300, 140), 4.0)]
    flash = W.point((0, 200, 160), 0, (1.0, 0.85, 0.7), 40.0)
    cam = W.camera((-10, -12, 4.4), (0, 300, 120), lens=24)
    dyn = [sci["root"], eld["root"], flash] + [o for b in bursts for o, _, _ in b[0]]
    W.freeze_static(dyn)
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(sci, -3.0, 4.0, yaw_to(0.1, 1))
        anim.stand_pose(sci, t)
        anim.place(eld, 3.0, 4.0, yaw_to(-0.1, 1))
        anim.stand_pose(eld, t)
        sci["arm_l"].rotation_euler = (-0.4, 0, 0)
        sci["head"].rotation_euler = (-0.45, 0, lerp(0, 0.6, smooth((u - 0.7) / 0.1)))
        eld["head"].rotation_euler = (-0.45, 0, lerp(0, -0.6, smooth((u - 0.72) / 0.1)))
        glow = 0.0
        for parts, c, t0 in bursts:
            tt = t % 5.2
            _place_burst(parts, c, tt, t0)
            k = (tt - t0) / 2.6
            if 0 <= k <= 1:
                glow += (1 - k) ** 2
        flash.data.energy = 4.0e6 * glow
        # behind them at the sky first, then round in front so the bursts light their faces
        k = smooth((u - 0.3) / 0.6)
        cp = (lerp(-10, 13, k), lerp(-12, 11, k), lerp(4.4, 5.2, k))
        d0 = (10.0, 312.0, 115.6)
        d1 = (0.0 - cp[0], 4.0 - cp[1], 5.6 - cp[2])
        n0 = math.sqrt(sum(c * c for c in d0)); n1 = math.sqrt(sum(c * c for c in d1))
        d = tuple(lerp(a / n0, b / n1, k) for a, b in zip(d0, d1))
        W.aim(cam, cp, tuple(c + 5.0 * e for c, e in zip(cp, d)))
    return update


def shot_board(total):
    """The boardroom: the camera passes the portraits, all the same two faces, then finds them in their chairs."""
    boardroom()
    a = cast.build("LEADER_1", expr=dict(mouth="flat", brows="neutral"))
    b = cast.build("LEADER_2", expr=dict(mouth="flat", brows="neutral"))
    cam = W.camera((-20, 6, 10), (-20, 24, 11), lens=30, fstop=5.0)
    W.freeze_static([a["root"], b["root"]])

    def update(t):
        u = t / max(total, 0.1)
        anim.place(a, -5.0, 13.0, 0.0)
        anim.sit_pose(a, 1.95, t)
        anim.place(b, 5.0, 13.0, 0.0)
        anim.sit_pose(b, 1.95, t)
        for r in (a, b):
            r["arm_l"].rotation_euler = (-1.2, 0, 0.1)
            r["arm_r"].rotation_euler = (-1.2, 0, -0.1)
        a["head"].rotation_euler = (0.05, 0, -0.15)
        b["head"].rotation_euler = (0.05, 0, 0.15)
        k = smooth(u / 0.6)
        m = smooth((u - 0.55) / 0.45)
        px = lerp(-20, 18, k)
        cam_loc = (lerp(px, 0.0, m), lerp(6, -9, m), lerp(10, 10.0, m))
        look = (lerp(px + 1.5, 0.0, m), lerp(24, 12.5, m), lerp(11, 5.6, m))
        W.aim(cam, cam_loc, look)
    return update


def shot_park(total):
    """A park: two young people on a bench, each lost in a screen, no hurry at all. He walks past."""
    park_set(sun_elev=30, sun_rot=220, cart=False)
    y1 = cast.build("YOUNG_1", expr=dict(mouth="flat", brows="neutral"))
    y2 = cast.build("YOUNG_2", expr=dict(mouth="flat", brows="neutral"))
    eld = cast.build("ELDER", expr=dict(mouth="flat", brows="soft"))
    phone("ph1", y1, "arm_r")
    phone("ph2", y2, "arm_l")
    cam = W.camera((-10, -12, 5.4), (-21, 9, 3.6), lens=30, fstop=4.0)
    W.freeze_static([y1["root"], y2["root"], eld["root"]])

    def update(t):
        u = t / max(total, 0.1)
        for r, x in ((y1, -23.2), (y2, -18.8)):
            anim.place(r, x, 9.8, 0.0)
            anim.sit_pose(r, 1.95, t)
            r["head"].rotation_euler = (0.42, 0, 0)
            r["torso"].rotation_euler = (0.1, 0, 0)
        y1["arm_r"].rotation_euler = (-1.25, 0, 0.35)
        y1["arm_l"].rotation_euler = (-0.9, 0, -0.1)
        y2["arm_l"].rotation_euler = (-1.25, 0, -0.35)
        y2["arm_r"].rotation_euler = (-0.9, 0, 0.1)
        # he walks along the path in front of them, glances at them, keeps going
        anim.walk_path(eld, [(4, 3.4), (-44, 3.4)], 2.0, t)
        eld["head"].rotation_euler = (0, 0, -0.6 * smooth((u - 0.35) / 0.15) * (1 - smooth((u - 0.7) / 0.15)))
        W.aim(cam, (lerp(-8, -26, smooth(u)), lerp(-13, -11, u), 5.4), (lerp(-16, -24, smooth(u)), 7, 3.6))
    return update


def shot_cake(total):
    """His 700th birthday, alone at the table: a cake, a stack of old journals. He opens one, later closes it."""
    flat()
    cake(-8.6, 2.0, 3.58)
    journals(-1.4, 2.4, 3.58, 5, 3)
    eld = cast.build("ELDER", expr=dict(mouth="neutral", brows="soft"))
    dog = cast.build_dog("DOG", (13, 14, 0), yaw_to(-1, -0.6))
    cam = W.camera((2, -16, 7.6), (-5, 4, 5.2), lens=32, fstop=4.0)
    W.freeze_static([eld["root"], dog["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(eld, -5, 4.9, 0.0)
        anim.sit_pose(eld, 1.95, t)
        # first half: he looks at the cake, then reaches for the journals; second half: hands still, head down
        first = u < 0.38
        reach = smooth((u - 0.14) / 0.14) * (1 - smooth((u - 0.34) / 0.05))
        eld["arm_l"].rotation_euler = (lerp(-1.1, -1.4, reach), 0, lerp(0.05, 0.45, reach))
        eld["arm_r"].rotation_euler = (-1.1, 0, -0.05)
        if first:
            eld["head"].rotation_euler = (0.25, 0, lerp(-0.25, 0.4, smooth((u - 0.12) / 0.12)))
        else:
            eld["head"].rotation_euler = (lerp(0.25, 0.35, smooth((u - 0.4) / 0.2)), 0, -0.05)
            say(eld, t, 0.72 * total, 0.97 * total, 0.4)
        expr_at(eld, "ELDER", t, [(0, dict(mouth="smile", brows="soft")), (0.2 * total, dict(mouth="neutral", brows="soft")),
                                  (0.45 * total, dict(mouth="frown", brows="sad"))], st)
        # the dog naps by the window, breathing
        dog["body"].location.z = 0.82 * dog["scale"] + 0.03 * math.sin(t * 1.4)
        for k in ("leg_fl", "leg_fr"):
            dog[k].rotation_euler = (-1.4, 0, 0)
        for k in ("leg_bl", "leg_br"):
            dog[k].rotation_euler = (-1.45, 0, 0)
        dog["head"].rotation_euler = (0.25, 0, 0)
        W.aim(cam, (lerp(2, -1, smooth(u)), lerp(-16, -12.5, smooth(u)), lerp(7.6, 7.0, u)), (-5, 4, lerp(5.4, 5.0, u)))
    return update


def shot_diary(total):
    """Over his shoulder: the open journal in his hands. Century after century of plans, each one crossed 'later'."""
    flat()
    eld = cast.build("ELDER", expr=dict(mouth="neutral", brows="soft"))
    book = open_journal("journal_open", (0, 0, 0), w=3.4)
    cover = bpy.data.objects["journal_open_cover"]
    cover.parent = book
    cover.location = (0, 0, -0.04)
    cover.rotation_euler = (0, 0, 0)
    cake(-8.6, 2.0, 3.58, lit=True)
    cam = W.camera((-1.2, 6.2, 9.4), (-5.0, 3.0, 4.1), lens=30, fstop=4.0)
    W.freeze_static([eld["root"], book])

    def update(t):
        u = t / max(total, 0.1)
        anim.place(eld, -5, 4.9, 0.0)
        anim.sit_pose(eld, 1.95, t)
        eld["arm_l"].rotation_euler = (-1.25, 0, -0.32)
        eld["arm_r"].rotation_euler = (-1.25, 0, 0.32)
        eld["head"].rotation_euler = (0.45, 0, 0.05 * math.sin(t * 0.6))
        book.location = (-5.0, 3.0, 4.05)
        book.rotation_euler = (0.5, 0, math.pi)
        k = smooth((u - 0.45) / 0.5)
        W.aim(cam, (lerp(-1.2, 3.5, k), lerp(6.2, -0.5, k), lerp(9.4, 8.6, k)), (-5.0, lerp(3.0, 3.6, k), lerp(4.1, 4.8, k)))
    return update


def shot_dog(total):
    """Evening light by the window: the old dog lifts its grey muzzle; he turns from the table to look at it."""
    flat()
    eld = cast.build("ELDER", expr=dict(mouth="frown", brows="sad"))
    dog = cast.build_dog("DOG", (13, 14, 0), yaw_to(-1, -0.6))
    cake(-8.6, 2.0, 3.58)
    cam = W.camera((19.5, -6, 3.2), (12, 13, 2.2), lens=26, fstop=3.5)
    W.freeze_static([eld["root"], dog["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(eld, -5, 4.9, lerp(0.0, 0.45, smooth((u - 0.1) / 0.3)))
        anim.sit_pose(eld, 1.95, t)
        eld["head"].rotation_euler = (0.0, 0, lerp(0.0, 0.5, smooth((u - 0.2) / 0.3)))
        expr_at(eld, "ELDER", t, [(0, dict(mouth="frown", brows="sad")), (0.55 * total, dict(mouth="smile", brows="sad"))], st)
        lie = 0.82 * dog["scale"]
        dog["body"].location.z = lie + 0.03 * math.sin(t * 1.4)
        for k in ("leg_fl", "leg_fr"):
            dog[k].rotation_euler = (-1.4, 0, 0)
        for k in ("leg_bl", "leg_br"):
            dog[k].rotation_euler = (-1.45, 0, 0)
        lift = smooth((u - 0.25) / 0.25)
        dog["head"].rotation_euler = (lerp(0.25, -0.15, lift), 0, lerp(0.0, -0.5, lift))
        dog["tail"].rotation_euler = (-1.3, 0.3 * math.sin(t * 3.0) * lift, 0)
        W.aim(cam, (lerp(19.5, 19.5, smooth(u)), lerp(-6, -13, smooth(u)), lerp(3.2, 5.6, u)),
              (lerp(12, 3, smooth(u)), lerp(13, 8, smooth(u)), lerp(2.2, 4.0, smooth(u))))
    return update


def shot_run(total):
    """Morning in the meadow: the old dog runs ahead with the same joy as ever, greets a passer-by, runs back."""
    meadow(golden=False)
    eld = cast.build("ELDER", expr=dict(mouth="smile", brows="soft"))
    dog = cast.build_dog("DOG")
    pas = cast.build("YOUNG_1", expr=dict(mouth="big_smile", brows="raised"))
    cam = W.camera((10, -18, 5.0), (0, 10, 2.5), lens=30, fstop=5.0)
    W.freeze_static([eld["root"], dog["root"], pas["root"]])
    st = {}
    path = [(-14, 60), (-14, 30), (-4, 16), (6, 4)]

    def update(t):
        u = t / max(total, 0.1)
        # the dog: runs down the path toward the passer-by, stops by her, then trots on
        L = sum(math.dist(a, b) for a, b in zip(path, path[1:]))
        d = min(L, t * L / (0.62 * total))
        acc = 0.0
        x, y, yaw = path[0][0], path[0][1], 0.0
        for a, b in zip(path, path[1:]):
            seg = math.dist(a, b)
            if d <= acc + seg:
                k = (d - acc) / seg
                x, y = lerp(a[0], b[0], k), lerp(a[1], b[1], k)
                yaw = yaw_to(b[0] - a[0], b[1] - a[1])
                break
            acc += seg
        else:
            x, y = path[-1]
            yaw = yaw_to(2.5, 4)
        anim.place(dog, x, y, yaw)
        if d < L:
            cast.dog_trot(dog, t, 1.3, 0.6)
        else:
            cast.dog_trot(dog, t, 0.0, 0.0)
            dog["tail"].rotation_euler = (-0.6, 0.7 * math.sin(t * 9), 0)
            dog["head"].rotation_euler = (-0.25, 0, 0.3)
            dog["jaw"].rotation_euler = (0.25, 0, 0)
        # the passer-by stops and bends down to it
        anim.place(pas, 8.6, 8.2, yaw_to(-0.5, -1))
        anim.stand_pose(pas, t)
        bend = smooth((d - L + 3) / 3)
        pas["torso"].rotation_euler = (lerp(0, 0.45, bend), 0, 0)
        pas["arm_r"].rotation_euler = (lerp(0, -1.3, bend), 0, 0)
        pas["head"].rotation_euler = (lerp(0, 0.3, bend), 0, 0)
        # he follows along the path, unhurried
        anim.walk_path(eld, [(-14, 80), (-14, 40), (-8, 28)], 2.4, t)
        expr_at(eld, "ELDER", t, [(0, dict(mouth="smile", brows="soft"))], st)
        W.aim(cam, (lerp(10, 14, smooth(u)), lerp(-18, -8, smooth(u)), lerp(5.0, 4.4, u)),
              (lerp(-8, 6, smooth(u / 0.7)), lerp(30, 6, smooth(u / 0.7)), 2.6))
    return update


def shot_end(total):
    """Sunset in the meadow: he sits in the grass beside the old dog, his hand on its back. The camera drifts round."""
    meadow(golden=True)
    eld = cast.build("ELDER", expr=dict(mouth="smile", brows="sad"))
    dog = cast.build_dog("DOG")
    cam = W.camera((-6, -12, 3.6), (0.5, 0, 2.6), lens=32, fstop=3.5)
    W.freeze_static([eld["root"], dog["root"]])

    def update(t):
        u = t / max(total, 0.1)
        anim.place(eld, -1.6, 0.0, 0.0)
        anim.sit_pose(eld, 0.0, t)
        eld["arm_r"].rotation_euler = (-0.3, 0, -0.1)
        eld["arm_l"].rotation_euler = (-0.55, 0, 0.6)
        eld["head"].rotation_euler = (lerp(-0.1, 0.05, smooth(u)), 0, lerp(0.0, 0.55, smooth((u - 0.35) / 0.3)))
        anim.place(dog, 2.2, 0.4, 0.0)
        lie = 0.82 * dog["scale"]
        dog["body"].location.z = lie + 0.03 * math.sin(t * 1.4)
        for k in ("leg_fl", "leg_fr"):
            dog[k].rotation_euler = (-1.4, 0, 0)
        for k in ("leg_bl", "leg_br"):
            dog[k].rotation_euler = (-1.45, 0, 0)
        dog["head"].rotation_euler = (-0.1, 0, lerp(0.0, -0.5, smooth((u - 0.4) / 0.3)))
        dog["tail"].rotation_euler = (-1.3, 0.25 * math.sin(t * 2.4), 0)
        ang = lerp(-0.55, 0.45, smooth(u))
        R = lerp(13, 17, u)
        W.aim(cam, (0.3 + R * math.sin(ang), -R * math.cos(ang), lerp(3.8, 5.5, u)), (0.3, 0.2, lerp(2.6, 3.2, u)))
    return update


SHOTS = {"lab": shot_lab, "party": shot_party, "board": shot_board, "park": shot_park, "cake": shot_cake,
         "diary": shot_diary, "dog": shot_dog, "run": shot_run, "end": shot_end}
