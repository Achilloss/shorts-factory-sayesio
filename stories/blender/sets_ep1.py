"""Places that only episode 1 needs, and its small animations."""
import math
import random

import bpy
from mathutils import Vector

import sets_common as C
from sets_common import *  # noqa: F401,F403
from sets_common import BLUE, PI, R, W, blossom, glass, soft, chair, cup, drone, empty, expo, flower_bed, frame, helper, lerp, mat_plastic, planter, plant, show, smooth, spin


def set_park_pink():
    W.sky(26, 210, strength=0.75, sun=True, sun_energy=4.4, sun_angle=1.8, sun_color=(1.0, 0.86, 0.78), dust=1.6)
    expo(-0.95)
    W.box("lawn", (600, 600, 1), (0, 150, -0.5), W.mat_grass())
    W.box("path", (90, 6, 0.16), (0, 5.4, 0.02), W.mat_paving((244, 226, 216), 0.6)); W.box("path2", (6, 130, 0.18), (10, 70, 0.02), W.mat_paving((244, 226, 216), 0.6))
    for i, (x, y, h) in enumerate(((-28, 26, 20), (-6, 34, 18), (22, 28, 20), (30, 12, 17), (-34, 8, 18), (2, 48, 22), (-20, 52, 22), (24, 56, 24), (40, 40, 22), (-46, 36, 22), (-28, -14, 18), (30, -12, 18))):
        blossom(x, y, h, 7.2, 200 + i, pink=i % 4 != 3)
    # climbing tower with a slide
    red, yel, blu = mat_plastic((240, 110, 130), rough=0.35), mat_plastic((252, 206, 90), rough=0.35), mat_plastic((110, 180, 230), rough=0.35)
    for sx in (-1, 1):
        for sy in (-1, 1):
            W.cyl(f"cp{sx}{sy}", 0.22, 14, (-15 + sx * 2.2, 15.6 + sy * 2.0, 7), red, 14)
    W.box("cpl", (5.0, 4.6, 0.4), (-15, 15.6, 10.95), yel, 0.08); W.box("crf", (6, 5.6, 0.4), (-15, 15.6, 14.6), blu, 0.15, rot=(0.06, 0, 0))
    for i in range(9):
        W.cyl(f"rung{i}", 0.12, 4.4, (-15, 17.6, 1.2 + i * 1.15), yel, 10, rot=(0, PI / 2, 0))
    W.box("rail1", (0.16, 4.2, 0.16), (-17.2, 15.6, 12.6), yel); W.box("rail2", (0.16, 4.2, 0.16), (-12.8, 15.6, 12.6), yel)
    W.box("slide", (2.4, 13.5, 0.3), (-20.4, 15.6, 5.8), blu, 0.1, rot=(0, 0, 0)); bpy.data.objects["slide"].rotation_euler = (0, 0, PI / 2); bpy.data.objects["slide"].rotation_euler.rotate_axis("X", 0.95)
    # swings, sandpit, picnic
    for s in (-1, 1):
        W.cyl(f"sw{s}", 0.2, 9.6, (-30 + s * 4.6, 19, 4.6), red, 12, rot=(0.25 * s, 0, 0))
    W.cyl("swt", 0.2, 10, (-30, 19, 9.2), red, 12, rot=(0, PI / 2, 0))
    for i in (-1, 1):
        W.box(f"sws{i}", (2, 0.8, 0.16), (-30 + i * 2.2, 19, 2.4), yel, 0.04)
        for k in (-1, 1):
            W.cyl(f"swr{i}{k}", 0.03, 6.8, (-30 + i * 2.2 + k * 0.9, 19, 5.8), W.mat_metal((180, 180, 186), 0.4), 6)
    W.box("blk", (7, 5, 0.06), (18, 16, 0.05), W.mat_fabric_soft((250, 160, 176)), 0.02); W.box("bask", (1.8, 1.2, 1.1), (16.6, 17, 0.6), W.mat_wood((206, 150, 96), planks=False), 0.1)
    for i in range(3):
        W.sphere(f"app{i}", 0.3, (18 + i * 0.6, 15.6 + 0.3 * i, 0.35), mat_plastic((230, 70, 70), rough=0.3), 2)
    W.bench(-1.5, 9.6, 0.0, "b1"); W.bench(24, 8.8, 0.0, "b2")
    flower_bed(-12, -5, 9.5, 11.5, 401, step=0.9); flower_bed(9, 17, 9.5, 11.5, 402, step=0.9); flower_bed(-10, 14, 26, 29, 403, step=1.0)
    W.cyl("pond", 8, 0.14, (20, 40, 0.05), W.mat_glass((150, 206, 236), 0.02), 48)
    for i in range(7):
        C.tower(f"pt{i}", -120 + i * 40, 260, 26, 26, 70 + 22 * (i % 3), glass(((250, 206, 216), (214, 224, 246), (252, 232, 214))[i % 3]))
    P = {"dr": [drone(f"kd{i}", 1.3) for i in range(4)], "net": empty("net"), "bot": helper("dbot", (252, 236, 240)), "bird": W.bird("pb", (250, 250, 252))}
    W.box("nets", (5.2, 5.2, 0.14), (0, 0, 0), W.mat_fabric_soft((150, 210, 246)), 0.05, parent=P["net"])
    W.area((0, -30, 26), (R(55), 0, 0), 5200, 26, (1.0, 0.9, 0.88))
    return P


def tick_park_pink(st, clock):
    P = st.props
    show(P["net"], False)
    for r, ro in P["dr"]:
        show(r, False)
    show(P["bot"], False)
    b, wl, wr = P["bird"]
    b.location = (-40 + (clock * 8 % 90), 44, 20 + math.sin(clock))
    f = 0.7 * math.sin(clock * 16)
    wl.rotation_euler, wr.rotation_euler = (-f, 0, 0), (f, 0, 0)


def catch_kid(st, t, T):
    """The child slips off the edge, falls with real gravity, and a net held by four drones takes the weight."""
    P = st.props
    k = st.fig["KID"].rig["root"]
    t0, g, z0, zc = 1.15, 29.7, 11.15, 5.0
    tf = math.sqrt(2 * (z0 - zc) / g)
    y = 14.0
    if t < t0:
        y, z = lerp(14.0, 12.4, smooth(t / t0)), z0
    elif t < t0 + tf:
        y, z = lerp(12.4, 11.2, (t - t0) / tf), z0 - 0.5 * g * (t - t0) ** 2
    else:
        d = t - t0 - tf
        z = zc - 1.5 * math.sin(min(d * 5.0, PI)) * math.exp(-d) - (zc - 1.2) * smooth((d - 0.8) / 2.2)
        y = 11.2
    k.location = (-15, y, z)
    nz = zc if t < t0 + tf else z
    nz = lerp(9.0, nz, smooth((t - 0.2) / 1.1)) if t < t0 + tf else nz
    nx = lerp(4.0, 0.0, smooth((t - 0.2) / 1.2))
    net = Vector((-15 + nx, 11.2, nz - 0.08))
    show(P["net"], t > 0.15)
    P["net"].location = net
    for i, (r, ro) in enumerate(P["dr"]):
        show(r, t > 0.15)
        r.location = net + Vector(((-1) ** i * 2.7, (1 if i > 1 else -1) * 2.7, 0.5))
        spin(ro, t)


def dance_bot(st, t, T):
    b = st.props["bot"]
    show(b, True)
    b.location = (7.8 + 0.3 * math.sin(t * 2), 19.4, 3.6 + 0.25 * math.sin(t * 4))
    b.rotation_euler = (0, 0.15 * math.sin(t * 4), 0.9 + 0.5 * math.sin(t * 2))


def set_nursery_warm():
    W.sky(22, 200, strength=0.6, sun=True, sun_energy=2.6, sun_color=(1.0, 0.8, 0.7))
    expo(-0.3)
    wall = soft((252, 226, 224))
    W.box("floor", (34, 36, 1), (0, 2, -0.5), W.mat_wood((222, 188, 160)))
    C.wall_with_window(18, -17, 17, 14, -7, 7, 3, 11, wall, "nback")
    W.box("l", (1, 36, 14), (-16.5, 0, 7), wall); W.box("r", (1, 36, 14), (16.5, 0, 7), wall); W.box("c", (34, 36, 1), (0, 2, 14.5), wall)
    W.box("out", (300, 200, 1), (0, 130, -2), W.mat_grass())
    for i, x in enumerate((-18, 0, 16)):
        blossom(x, 48 + 4 * i, 20, 8, 300 + i)
    C.crib("crib", 0, 5.0)
    W.box("rug", (12, 10, 0.1), (0, 4, 0.05), W.mat_fabric_soft((250, 200, 212)), 0.02); W.box("rug2", (9, 7.4, 0.12), (0, 4, 0.06), W.mat_fabric_soft((254, 240, 236)), 0.02)
    C.shelf(-11, 16.2, 7, 8, 0, 21, (240, 220, 204)); plant(13.5, 15, 6, 22)
    ch = W.mat_fabric_soft((170, 196, 226))
    W.box("ar1", (3.8, 3.4, 1.4), (10.4, 9.0, 1.6), ch, 0.4); W.box("ar2", (3.8, 1.0, 3.8), (10.4, 10.9, 3.0), ch, 0.4)
    for i, (x, y, s, c) in enumerate(((-7, 6, 1.3, (240, 140, 150)), (-8.2, 6.6, 1.1, (150, 200, 230)), (-7.4, 6.4, 1.0, (250, 214, 120)), (6.2, 0.4, 1.0, (170, 220, 180)))):
        W.box(f"tb{i}", (s, s, s), (x, y, s / 2 + (1.3 if i == 2 else 0)), mat_plastic(c, rough=0.5), 0.12, rot=(0, 0, 0.3 * i))
    W.sphere("bear", 1.0, (-10.4, 8.0, 1.0), W.mat_fabric_soft((190, 140, 100)), 3); W.sphere("bearh", 0.72, (-10.4, 7.9, 2.4), W.mat_fabric_soft((190, 140, 100)), 3)
    for s in (-1, 1):
        W.sphere(f"beare{s}", 0.26, (-10.4 + s * 0.5, 7.9, 3.0), W.mat_fabric_soft((190, 140, 100)), 2)
    # a mobile of paper stars over the crib
    P = {"mob": empty("mob", (0, 5.4, 10.2))}
    W.cyl("mobw", 0.03, 4, (0, 5.4, 12.2), mat_plastic((200, 190, 186)), 6); W.cyl("mobr", 1.7, 0.08, (0, 0, 0), mat_plastic((252, 250, 248)), 32, parent=P["mob"])
    for i in range(6):
        a = i * PI / 3
        W.cyl(f"mw{i}", 0.015, 1.4, (1.5 * math.cos(a), 1.5 * math.sin(a), -0.7), mat_plastic((200, 190, 186)), 5, parent=P["mob"])
        W.box(f"ms{i}", (0.6, 0.12, 0.6), (1.5 * math.cos(a), 1.5 * math.sin(a), -1.6), mat_plastic(((250, 206, 90), (250, 160, 180), (150, 200, 240))[i % 3], rough=0.5), 0.05, rot=(0, PI / 4, a), parent=P["mob"])
    P["orb"], P["orbl"] = C.orb("orb", (0, 4.6, 8), 0.42)
    frame("na", 11.5, 17.3, 9, 5, 3.8, C.art_png(4), wood=(240, 220, 204))
    W.area((0, 1, 13.8), (0, 0, 0), 900, 14, (1.0, 0.93, 0.9)); W.area((0, 16.6, 7), (R(-90), 0, 0), 700, 11, (1.0, 0.86, 0.8))
    return P


def tick_nursery_warm(st, clock):
    st.props["mob"].rotation_euler = (0, 0, clock * 0.35)


def orb_near(st, t, T):
    near = Vector((-0.9, 7.5, 5.3))
    p = Vector((3.0, 9.5, 9.6)).lerp(Vector((0.6, 8.6, 7.6)), smooth(t / T)) if st.beat["id"] == "crib" else Vector((0.6, 8.6, 7.6)).lerp(near, smooth(t / 2.0))
    p.z += 0.12 * math.sin(t * 2.1)
    st.props["orb"].location = p
    st.props["orbl"].location = p
    k = 1.0
    for ln in st.beat["lines"]:
        if ln["who"] == "SOLACE" and ln["t0"] < t < ln["t1"]:
            k = 1.6 + 1.2 * math.sin(t * 13) * math.sin(t * 5)
    C.U.set_emit(st.props["orb"], BLUE, 7 * k)
    st.props["orbl"].data.energy = 60 * k


def set_cafe_day():
    W.sky(20, 200, strength=0.7, sun=True, sun_energy=3.8, sun_angle=1.6, sun_color=(1.0, 0.84, 0.74))
    expo(-0.1)
    wall = soft((250, 226, 220))
    W.box("floor", (46, 46, 1), (0, 0, -0.5), W.mat_wood((204, 160, 124)))
    C.wall_with_window(18, -22, 22, 16, -12, 16, 3, 13, wall, "cb")
    W.box("l", (1, 46, 16), (-20, 0, 8), soft((236, 200, 200))); W.box("r", (1, 46, 16), (21, 0, 8), wall); W.box("f", (46, 1, 16), (0, -19, 8), wall); W.box("c", (46, 46, 1), (0, 0, 16.5), soft((252, 240, 236)))
    W.box("st", (300, 120, 1), (0, 82, -0.6), W.mat_paving((240, 224, 218), 0.8))
    for i, x in enumerate((-26, -4, 18, 40)):
        blossom(x, 44 + 3 * (i % 2), 20, 7.5, 320 + i)
    for i in range(7):
        C.tower(f"ct{i}", -90 + i * 30, 130, 22, 22, 60 + 14 * (i % 3), glass(((250, 206, 216), (214, 224, 246), (252, 232, 214))[i % 3]))
    C.round_table("t1", 0, 8, 2.8, 3.6); chair(-3.4, 8.4, PI / 2 - 0.34, "c1"); chair(3.4, 8.4, -PI / 2 + 0.34, "c2")
    C.round_table("t2", 10, 11.2, 2.2, 3.6); chair(6.6, 11.2, PI / 2, "c3"); chair(13.6, 11.2, -PI / 2, "c4")
    C.round_table("t3", 12, -2, 2.2, 3.6); chair(8.8, -2, PI / 2, "c5"); chair(15.2, -2, -PI / 2, "c6")
    # counter with pastries, a machine, shelves of cups
    W.box("co", (3, 15, 4), (-15.6, 8.5, 2), W.mat_wood((150, 100, 72), planks=False), 0.08); W.box("cot", (3.5, 15.4, 0.3), (-15.6, 8.5, 4.15), W.mat_paint((250, 244, 240), 0.2), 0.05)
    W.box("mach", (2.2, 3.4, 2.6), (-16, 12.6, 5.6), W.mat_metal((220, 180, 170), 0.25), 0.2)
    W.box("vit", (2.4, 5, 2.0), (-15.6, 5.2, 5.3), W.mat_glass((240, 246, 250), 0.02), 0.05)
    for i in range(8):
        W.sphere(f"pas{i}", 0.42, (-15.9 + 0.7 * (i % 2), 3.4 + 0.55 * i, 4.75), mat_plastic(((224, 160, 90), (246, 170, 190), (120, 74, 50))[i % 3], rough=0.6), 2)
    for z in (8.4, 11):
        W.box(f"she{z}", (1.4, 14, 0.2), (-19, 8.5, z), W.mat_wood((150, 100, 72), planks=False), 0.03)
        for i in range(9):
            W.cyl(f"sc{z}{i}", 0.4, 0.9, (-19, 2.6 + i * 1.5, z + 0.55), mat_plastic(((250, 246, 244), (246, 170, 190), (160, 206, 236))[i % 3], rough=0.3), 16)
    p = C.pic("menu", (500, 640), lambda im, d: [d.text((250, 90), "TODAY", font=C.font(72), fill=(255, 250, 244, 255), anchor="mm"),
              d.text((250, 250), "whatever", font=C.font(66, C.MED), fill=(250, 200, 210, 255), anchor="mm"), d.text((250, 340), "you were", font=C.font(66, C.MED), fill=(250, 200, 210, 255), anchor="mm"),
              d.text((250, 430), "going to", font=C.font(66, C.MED), fill=(250, 200, 210, 255), anchor="mm"), d.text((250, 520), "order", font=C.font(66, C.MED), fill=(250, 200, 210, 255), anchor="mm")], bg=(60, 48, 52, 255))
    frame("menu", -19.3, -4.5, 8.6, 5, 6.4, p, PI / 2)
    for i, (x, y) in enumerate(((0, 8), (10, 11), (12, -2), (-9, 2))):
        W.cyl(f"pl{i}", 0.9, 0.8, (x, y, 11.6), W.mat_emit((255, 224, 190), 3.0), 24); W.cyl(f"plw{i}", 0.03, 4.4, (x, y, 14.2), mat_plastic((90, 80, 80)), 6)
    plant(18.6, 15.6, 7, 31); plant(-10.5, 15.8, 6, 32); plant(18.8, -8, 6, 33); C.shelf(6, -18, 9, 9, PI, 41, (190, 140, 106))
    frame("a1", 20.4, 4, 9, 6, 4.4, C.art_png(2), -PI / 2); frame("a2", -6, -18.4, 9, 7, 5, C.art_png(5), PI)
    P = {"bot": helper("cbot"), "cup": cup("ccup"), "steam": None}
    for i, (x, y) in enumerate(((9.2, 10.6), (11.0, 11.6))):
        cup(f"xc{i}", (246, 170, 190)).location = (x, y, 3.72)
    W.area((2, 16.5, 8), (R(-90), 0, 0), 1300, 15, (1.0, 0.88, 0.8)); W.area((2, -4, 15.8), (0, 0, 0), 1500, 22, (1.0, 0.93, 0.9))
    return P


def tick_cafe_day(st, clock):
    st.props["cup"].location = (-0.9, 7.3, 3.72)
    show(st.props["bot"], False)


def coffee_lands(st, t, T):
    """The robot arrives while he is still speaking and sets the cup down before the word is out."""
    P = st.props
    show(P["bot"], True)
    a, b, c = Vector((-13, 3.0, 5.6)), Vector((-0.6, 4.9, 5.0)), Vector((-12, 1.5, 5.8))
    land = st.T("L1") - 0.12
    u = smooth((t + 0.6) / (land + 0.3))
    p = a.lerp(b, u) if t < land + 0.45 else b.lerp(c, smooth((t - land - 0.45) / 2.0))
    p.z += 0.1 * math.sin(t * 3)
    yaw = lerp(PI / 2, PI - 0.1, smooth((t - land + 0.9) / 0.8)) if t < land + 0.45 else lerp(PI - 0.1, 3 * PI / 2, smooth((t - land - 0.45) / 0.8))
    P["bot"].location = p
    P["bot"].rotation_euler = (0, 0, yaw)
    held = p + Vector((math.sin(yaw) * 1.6, -math.cos(yaw) * 1.6, -0.28))
    rest = Vector((-0.9, 7.3, 3.72))
    v = smooth((t - land + 0.4) / 0.4)
    q = held.lerp(rest, v)
    q.z += 0.25 * math.sin(PI * v)
    P["cup"].location = q
