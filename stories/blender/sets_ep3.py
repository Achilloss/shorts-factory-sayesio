"""Places and tricks that episode 3 adds: the closed metro line, the roof, the smile gate, the crossing, the shop window."""
import math
import random

import bpy
from mathutils import Vector

import anim
import sets_common as C
import sets_ep1 as E1
import sets_ep2 as E2
from sets_common import *  # noqa: F401,F403
from sets_ep1 import *  # noqa: F401,F403
from sets_ep2 import *  # noqa: F401,F403
from sets_common import BLUE, PI, R, W, chair, drone, empty, expo, frame, glass, lerp, mat_plastic, plant, show, smooth, soft, spin
from sets_ep2 import cast_decal, violin_prop

YEL = (250, 206, 60)


def once(st, key, make):
    if key not in st.props:
        st.props[key] = make()
    return st.props[key]


def hand(st, who, side="r"):
    return anim.hand_world(st.fig[who].rig, "arm_" + side)


def fwd(st, who):
    y = st.fig[who].now["yaw"]
    return Vector((math.sin(y), -math.cos(y), 0))


# ---------------------------------------------------------------- the closed metro line
def set_metro(mode="lamp"):
    dark = mode == "dark"
    W.sky(-10, 0, strength=0.03, sun=False, night=True)
    expo(1.05 if dark else 0.95)
    til = W.mat_paving((206, 214, 206), 1.4)
    W.box("floor", (40, 36, 1), (0, 0, -0.5), W.mat_paving((150, 146, 140), 1.0))
    for x in range(-18, 19, 2):
        W.box(f"edge{x}", (1.4, 0.5, 0.05), (x, 15.0, 0.02), mat_plastic(YEL, rough=0.7, coat=0), 0.01)
    W.box("pit", (40, 5, 1), (0, 18.4, -2.4), W.mat_asphalt()); W.box("back", (40, 1, 18), (0, 21.4, 6), til); W.box("ceil", (40, 40, 1), (0, 2, 14.5), soft((120, 116, 112)))
    W.box("wl", (1, 40, 15), (-19, 2, 7.5), til); W.box("wr", (1, 40, 15), (19, 2, 7.5), til); W.box("wf", (40, 1, 15), (0, -17.5, 7.5), til)
    for s in (-1, 1):
        W.box(f"band{s}", (0.1, 40, 1.0), (s * 18.45, 2, 6.4), mat_plastic((40, 130, 110), rough=0.3))
        for y in (-9, 1, 11):
            W.box(f"col{s}{y}", (1.6, 1.6, 14.5), (s * 14.6, y, 7.2), W.mat_paint((60, 110, 100), 0.4), 0.12)
            W.box(f"colp{s}{y}", (1.8, 1.8, 0.8), (s * 14.6, y, 0.4), soft((70, 74, 78)), 0.08)
    # the old train, warm inside: this is where they live
    red = W.mat_paint((176, 62, 52), 0.35)
    W.box("tr1", (38, 4.6, 3.0), (0, 18.4, 1.7), red, 0.1); W.box("tr2", (38, 4.6, 2.4), (0, 18.4, 9.6), W.mat_paint((236, 226, 206), 0.35), 0.5); W.box("trs", (38, 0.1, 0.4), (0, 16.06, 2.7), mat_plastic((240, 228, 200), rough=0.4))
    W.box("trf", (38, 4.4, 0.2), (0, 18.4, 3.0), W.mat_wood((140, 100, 70))); W.box("trb", (38, 0.3, 5.6), (0, 20.4, 5.8), W.mat_emit((255, 206, 140), 0.16 if dark else 0.7))
    for x in range(-18, 19, 4):
        W.box(f"trp{x}", (0.9 if x % 12 else 1.6, 4.4, 5.4), (x, 18.2, 5.8), W.mat_paint((236, 226, 206), 0.35), 0.06)
    for i, x in enumerate((-16, -8, 0, 8, 16)):
        W.box(f"crt{i}", (3.0, 0.05, 1.5), (x + 0.2 * (i % 2), 16.5, 7.4), W.mat_fabric_soft(((190, 90, 80), (90, 130, 150), (210, 170, 90))[i % 3]), 0.02)
    W.cyl("trr", 0.09, 38, (0, 17.4, 7.9), W.mat_metal((200, 180, 140), 0.3), 10, rot=(0, PI / 2, 0))
    for i, x in enumerate((-13, -5.5, 3, 11)):
        W.sphere(f"trh{i}", 0.45, (x, 19.4, 4.2 + 0.2 * (i % 2)), W.mat_fabric_soft(((230, 150, 90), (120, 160, 190), (220, 200, 120), (160, 110, 150))[i]), 2); plant(x + 2.0, 19.6, 1.8, 60 + i, (170, 100, 70), z=3.1)
    sg = C.pic("line7", (1400, 260), lambda im, d: [d.ellipse([30, 30, 230, 230], fill=(210, 60, 50, 255)), d.text((130, 132), "7", font=C.font(160), fill=(255, 255, 255, 255), anchor="mm"), d.text((280, 130), "LINE SEVEN", font=C.font(110), fill=(30, 40, 50, 255), anchor="lm"),
               d.text((1370, 130), "CLOSED", font=C.font(80), fill=(210, 60, 50, 255), anchor="rm")], bg=(240, 236, 224, 255))
    W.box("sgb", (13.4, 0.2, 2.7), (0, 14.6, 12.4), soft((60, 60, 64)), 0.05); W.plane("sg", 13, 2.42, (0, 14.45, 12.4), C.unlit(sg, 1.0), rot=(PI / 2, 0, 0))
    for x in (-5, 5):
        W.cyl(f"sgc{x}", 0.06, 1.6, (x, 14.6, 13.9), soft((60, 60, 64)), 6)
    # life on the platform
    wd = W.mat_wood((150, 108, 72), planks=False)
    W.box("rug", (12, 9, 0.08), (0, 6.6, 0.04), W.mat_fabric_soft((60, 100, 110)), 0.02); W.box("rugi", (10.4, 7.4, 0.1), (0, 6.6, 0.05), W.mat_fabric_soft((222, 186, 130)), 0.02)
    W.box("ct", (2.6, 2.2, 0.25), (0, 5.8, 2.95), wd, 0.05); W.box("ctb", (1.8, 1.5, 2.8), (0, 5.8, 1.4), W.mat_wood((120, 84, 56), planks=False), 0.05)
    for i, x in enumerate((-2.6, 2.6)):
        W.box(f"sit{i}", (1.8, 1.8, 1.9), (x, 6.5, 0.95), W.mat_cardboard() if i else wd, 0.08)
    # Juno's corner
    W.box("jt", (5.2, 2.2, 0.25), (5.6, 7.2, 2.95), wd, 0.05)
    for sx in (-2.3, 2.3):
        W.box(f"jtl{sx}", (0.3, 1.8, 2.9), (5.6 + sx, 7.2, 1.45), wd, 0.03)
    W.box("jch", (1.9, 1.9, 1.9), (5.6, 9.8, 0.95), W.mat_fabric_soft((110, 80, 150)), 0.2)
    rnd = random.Random(3)
    for i in range(5):
        W.box(f"lb{i}", (1.7, 1.2, 0.3), (3.9 + rnd.uniform(-.1, .1), 7.2, 3.22 + i * 0.31), mat_plastic(rnd.choice([(150, 50, 50), (50, 80, 130), (60, 110, 80), (180, 140, 60)]), rough=0.6), 0.03, rot=(0, 0, rnd.uniform(-.2, .2)))
    W.box("lap", (1.8, 0.12, 1.2), (6.0, 6.7, 3.7), mat_plastic((206, 196, 176), rough=0.5), 0.05, rot=(-0.25, 0, 0)); W.box("lapb", (1.8, 1.1, 0.12), (6.0, 7.3, 3.14), mat_plastic((206, 196, 176), rough=0.5), 0.03)
    for i in range(3):
        W.box(f"lbf{i}", (1.9, 1.3, 0.35), (9.4 - i * 0.1, 8.0, 0.2 + i * 0.36), mat_plastic(((150, 50, 50), (50, 80, 130), (180, 140, 60))[i], rough=0.6), 0.03, rot=(0, 0, 0.2 * i))
    # bench, easel, crates, lamp, bicycle-less corner
    W.box("bn", (5, 1.9, 0.3), (-9.6, 10.4, 1.85), wd, 0.05); W.box("bnb", (5, 0.2, 1.4), (-9.6, 11.5, 3.2), wd, 0.05)
    for sx in (-2, 2):
        W.box(f"bnl{sx}", (0.3, 1.7, 1.8), (-9.6 + sx, 10.5, 0.9), W.mat_metal((70, 74, 78), 0.4))
    frame("ez", 10.4, 13.6, 4.4, 3.4, 2.6, C.art_png(4)); W.box("ezs", (0.2, 0.2, 6.4), (10.4, 14.0, 3.2), wd, 0.03)
    for i, (x, y, s) in enumerate(((-13, 5.4, 2.2), (-12.6, 5.2, 1.6), (12.6, 4.6, 2.4), (-15.8, -3, 2.6), (15.6, -4, 2.2), (-15.4, 12.6, 1.8))):
        W.box(f"crate{i}", (s, s, s), (x, y, s / 2 + (2.2 if i == 1 else 0)), W.mat_wood((150, 112, 74), planks=False), 0.06, rot=(0, 0, 0.25 * i))
    for i, s in enumerate((-1, 1)):
        frame(f"gp{i}", s * 18.3, 5, 9.6, 5, 3.6, C.art_png(7 + i), -s * PI / 2, (150, 110, 76)); frame(f"gq{i}", s * 18.3, -5, 9.6, 5, 3.6, C.art_png(10 + i), -s * PI / 2, (150, 110, 76))
    plant(-6.4, 13.8, 3.6, 51, (170, 100, 70)); plant(12.6, 12.6, 4.4, 52, (170, 100, 70)); plant(-16.4, 7.6, 5, 53, (170, 100, 70))
    if dark:      # most of the bulbs are gone, the rest is saved for later
        C.lamp_string((-9, 12.4, 12.6), (9, 12.0, 12.6), 5, 1.2, light=520, s=14.0)
        W.area((0, 17.0, 6), (R(-90), 0, 0), 120, 30, (1.0, 0.76, 0.48)); W.area((0, -8, 13.5), (R(24), 0, 0), 330, 18, (0.62, 0.72, 1.0))
        return {"alarm": W.point((4, 6, 12.6), 0, (0.3, 0.55, 1.0), 1.0)}
    C.lamp_string((-16, 13.4, 12.6), (16, 13.0, 12.6), 11, 1.5, light=420); C.lamp_string((-16, 2, 12.8), (16, 3, 12.8), 11, 1.6, light=420); C.lamp_string((-16, -9, 12.8), (16, -9, 12.8), 8, 1.4, light=300)
    W.area((0, 17.0, 6), (R(-90), 0, 0), 420, 30, (1.0, 0.76, 0.48)); W.area((0, -8, 13.5), (R(24), 0, 0), 460, 18, (1.0, 0.84, 0.66))
    return {}


def board(st, t, T):
    def mk():
        for i in range(8):
            for j in range(8):
                W.box(f"bq{i}{j}", (0.21, 0.21, 0.05), (-0.74 + i * 0.21, 5.06 + j * 0.21, 3.1), mat_plastic((236, 222, 196) if (i + j) % 2 else (92, 62, 44), rough=0.4), 0.005)
        for n, (i, j, c, h) in enumerate(((0, 1, 1, .24), (1, 2, 1, .24), (3, 3, 1, .3), (5, 1, 1, .24), (4, 0, 1, .42), (2, 0, 1, .34), (7, 6, 0, .24), (6, 5, 0, .24), (4, 4, 0, .3), (4, 7, 0, .42), (1, 6, 0, .24), (5, 6, 0, .34))):
            m = mat_plastic((246, 238, 220) if c else (40, 32, 34), rough=0.3)
            W.cyl(f"bp{n}", 0.075, h, (-0.74 + i * 0.21, 5.06 + j * 0.21, 3.12 + h / 2), m, 12); W.sphere(f"bph{n}", 0.075, (-0.74 + i * 0.21, 5.06 + j * 0.21, 3.14 + h), m, 2)
        return True
    once(st, "board", mk)


def books(st, t, T):
    pass


def two_cups(st, t, T):
    a = once(st, "cups", lambda: (C.cup("teac", (90, 150, 160), (170, 110, 40)), C.cup("cofc", (220, 120, 90))))
    for c, s in zip(a, ("l", "r")):
        c.location = hand(st, "MARA", s) + fwd(st, "MARA") * 0.55 + Vector((0, 0, -0.1))


# ---------------------------------------------------------------- the roof
def sea_png(big=False):
    def dr(im, d):
        for y in range(300):
            u = y / 300
            d.line([0, y, 900, y], fill=(int(lerp(250, 255, u)), int(lerp(200, 226, u)), int(lerp(150, 190, u)), 255))
        for y in range(300, 470):
            u = (y - 300) / 170
            d.line([0, y, 900, y], fill=(int(lerp(90, 60, u)), int(lerp(170, 140, u)), int(lerp(180, 170, u)), 255))
        for i in range(16):
            x, y = (i * 137) % 860, 315 + (i * 53) % 140
            d.line([x, y, x + 60, y], fill=(220, 240, 236, 255), width=4)
        d.ellipse([610, 170, 730, 290], fill=(255, 244, 214, 255)); d.rectangle([0, 468, 900, 640], fill=(130, 176, 104, 255))
        w = (150, 96, 60, 255)
        d.rectangle([250, 440, 560, 462], fill=w); d.rectangle([250, 478, 560, 500], fill=w); d.rectangle([240, 516, 570, 540], fill=w); d.rectangle([262, 440, 280, 600], fill=(70, 60, 56, 255)); d.rectangle([530, 440, 548, 600], fill=(70, 60, 56, 255))
        d.rectangle([0, 0, 899, 639], outline=(250, 244, 226, 255), width=34)
    return C.pic("sea_photo", (900, 640), dr)


def _pane(P, col):
    m = glass(col, 0.42)
    if m not in P["lit"]:
        P["lit"].append(m)
    return m


def set_roof(mode="warm"):
    W.sky(-6, 210, strength=0.4, sun=False, night=True)
    expo(0.85)
    P = {"lit": [], "ring": None}
    W.box("deck", (44, 34, 1), (0, 2, -0.5), W.mat_paving((120, 112, 116), 1.4))
    br = W.mat_brick((140, 88, 78))
    W.box("pb", (44, 1.2, 2.6), (0, 16, 1.3), br, 0.05); W.box("pbt", (44, 1.6, 0.3), (0, 16, 2.7), soft((170, 160, 160)), 0.05)
    for s in (-1, 1):
        W.box(f"ps{s}", (1.2, 34, 2.6), (s * 20, 0, 1.3), br, 0.05); W.box(f"pst{s}", (1.6, 34, 0.3), (s * 20, 0, 2.7), soft((170, 160, 160)), 0.05)
    rnd = random.Random(21)
    for i in range(44):
        a = rnd.uniform(-1.05, 1.05)
        d = rnd.uniform(90, 420)
        C.tower(f"rt{i}", d * math.sin(a), 20 + d * math.cos(a), rnd.uniform(18, 30), 22, rnd.uniform(60, 170), _pane(P, ((70, 80, 116), (104, 84, 124), (60, 84, 120), (120, 90, 110), (76, 80, 122), (98, 88, 120), (64, 88, 116), (114, 86, 116))[i % 8]), z0=-90)
    C.tower("sol", 60, 330, 36, 34, 300, _pane(P, (96, 110, 150)), z0=-90); P["ring"] = W.mat_emit((120, 200, 255), 5.0); W.cyl("solr", 16, 3, (57, 311, 150), P["ring"], 48, rot=(PI / 2, 0, -0.18)); W.cyl("solr2", 12, 3.4, (57, 310.8, 150), mat_plastic((20, 30, 50)), 48, rot=(PI / 2, 0, -0.18))
    wd = W.mat_wood((160, 118, 82), planks=False)
    W.box("seat", (7.0, 2.2, 0.35), (0, 7.6, 1.42), wd, 0.06)
    for x in (-2.8, 0, 2.8):
        W.box(f"seatl{x}", (1.0, 1.9, 1.3), (x, 7.6, 0.65), W.mat_brick((150, 100, 84)), 0.05)
    W.box("blk", (3.0, 1.9, 0.12), (2.3, 7.6, 1.66), W.mat_fabric_soft((226, 160, 90)), 0.04)
    # a water tank, a stairwell, vents, herbs in tins, washing on a line
    W.cyl("tank", 3.2, 6, (-14, 11, 6.6), W.mat_wood((130, 92, 64)), 32); W.cyl("tankt", 3.5, 1.4, (-14, 11, 10.2), W.mat_metal((90, 94, 104), 0.5), 32)
    for a in range(4):
        W.box(f"tl{a}", (0.35, 0.35, 3.8), (-14 + 2.1 * math.cos(a * PI / 2 + .8), 11 + 2.1 * math.sin(a * PI / 2 + .8), 1.9), W.mat_metal((90, 94, 104), 0.5))
    W.box("stw", (7, 6, 7), (14.4, 11.6, 3.5), br, 0.05); W.box("stt", (7.6, 6.6, 0.4), (14.4, 11.6, 7.2), soft((150, 146, 150)), 0.05); W.box("std", (2.8, 0.2, 5.6), (13.4, 8.5, 2.8), W.mat_paint((44, 104, 200), 0.4), 0.05); W.box("stl", (1.2, 0.5, 0.35), (13.4, 8.3, 6.2), W.mat_emit((255, 206, 140), 12.0), 0.05)
    W.point((13.4, 7.4, 5.8), 160, (1.0, 0.78, 0.5), 0.5)
    for i, (x, y) in enumerate(((-8.6, 13.4), (7.4, 13.8))):
        W.box(f"vent{i}", (2.4, 2.0, 2.2), (x, y, 1.1), W.mat_metal((130, 134, 144), 0.45), 0.08); W.cyl(f"ventc{i}", 0.5, 1.4, (x, y, 2.8), W.mat_metal((130, 134, 144), 0.45), 18)
    for i, x in enumerate((-6.4, -5.0, 5.4, 6.8, 8.2)):
        plant(x, 8.6 + 0.6 * (i % 2), 1.6 + 0.4 * (i % 3), 160 + i, ((200, 90, 70), (90, 130, 160), (240, 200, 90))[i % 3])
    W.cyl("ln", 0.04, 20, (-1.5, 13.6, 6.8), mat_plastic((40, 40, 44)), 6, rot=(0, PI / 2, 0))
    for i, x in enumerate((-9.4, -7.2, -4.8, 4.2, 6.6)):
        W.box(f"lc{i}", (1.6, 0.08, 2.1), (x, 13.6, 5.7), W.mat_fabric_soft(((206, 110, 100), (230, 224, 210), (110, 140, 170), (226, 186, 110), (150, 120, 160))[i]), 0.02)
    for s in (-1, 1):
        W.cyl(f"lnp{s}", 0.12, 7, (-1.5 + s * 10, 13.6, 3.5), W.mat_metal((90, 94, 104), 0.5), 10)
    C.lamp_string((-11.5, 12.6, 8.0), (10.4, 9.4, 7.4), 12, 1.3, light=300)
    W.area((0, -6, 16), (R(20), 0, 0), 900, 16, (0.62, 0.7, 1.0)); W.point((0, 3.0, 5.4), 220, (1.0, 0.8, 0.58), 1.2); W.area((0, 15, 10), (R(-70), 0, 0), 700, 24, (0.6, 0.62, 1.0))
    return P if mode == "blackout" else {}


def photo_in(st, t, T):
    p = once(st, "photo", lambda: W.plane("photo", 2.5, 1.78, (0, 4.7, 3.1), C.unlit(sea_png(), 0.95)))
    a = hand(st, "MARA", "l")
    p.location = (-0.1, 4.9, 3.25 + 0.25 * smooth(t / 0.7) - 0.25)
    d = Vector(st.cam_loc if getattr(st, "cam_loc", None) else (0.1, 1.6, 5.8)) - p.location
    p.rotation_euler = (d.to_track_quat("Z", "Y")).to_euler()


# ---------------------------------------------------------------- the smile gate
def face_png(ok):
    def dr(im, d):
        c = (60, 200, 110, 255) if ok else (240, 90, 90, 255)
        d.ellipse([150, 20, 450, 320], outline=c, width=26); d.ellipse([228, 110, 262, 160], fill=c); d.ellipse([338, 110, 372, 160], fill=c)
        d.arc([215, 130, 385, 270], 15, 165, fill=c, width=22) if ok else d.line([228, 236, 372, 236], fill=c, width=22)
    return C.pic("face_ok" if ok else "face_no", (600, 340), dr, bg=(246, 248, 252, 255))


def set_gate():
    P = E1.set_boulevard("cold")
    wh = mat_plastic((240, 242, 248), rough=0.25)
    for x in (-14.2, -7.8):
        W.box(f"gp{x}", (0.9, 1.6, 9.4), (x, 14, 4.7), wh, 0.2); W.box(f"gl{x}", (0.16, 1.7, 7.0), (x - math.copysign(0.42, x + 11), 14, 4.4), W.mat_emit(BLUE, 4.0), 0.03)
    W.box("gt", (7.4, 1.6, 2.9), (-11, 14, 9.6), wh, 0.25)
    sg = C.pic("smile_gate", (900, 330), lambda im, d: [d.text((450, 110), "SMILE", font=C.font(140), fill=(60, 90, 150, 255), anchor="mm"), d.text((450, 250), "to enter", font=C.font(84, C.MED), fill=(236, 120, 150, 255), anchor="mm")], bg=(246, 248, 252, 255))
    W.plane("gs", 4.4, 1.6, (-12.0, 13.17, 9.7), C.unlit(sg, 1.0), rot=(PI / 2, 0, 0))
    P["face"] = W.plane("gf", 2.0, 1.15, (-8.7, 13.17, 9.7), C.unlit(face_png(True), 1.2), rot=(PI / 2, 0, 0))
    for s in (-1, 1):
        for i in range(3):
            W.cyl(f"gb{s}{i}", 0.12, 2.6, (-11 + s * 3.2, 17 + i * 4, 1.3), W.mat_metal((190, 196, 206), 0.3), 14); W.cyl(f"gbb{s}{i}", 0.4, 0.12, (-11 + s * 3.2, 17 + i * 4, 0.06), W.mat_metal((190, 196, 206), 0.3), 20)
        W.box(f"gr{s}", (0.08, 8, 0.2), (-11 + s * 3.2, 21, 2.3), W.mat_fabric_soft((236, 120, 150)), 0.03)
    P["scanl"] = W.point((-11, 12.0, 7.6), 0, (0.4, 1.0, 0.6), 0.6)
    return P


def tick_gate(st, clock):
    E1.tick_boulevard(st, clock)


def gate(st, t, T):
    P = st.props
    ok = not (st.beat["id"] == "miss" and t < st.T("L0e") + 1.75)
    P["face"].data.materials[0] = C.unlit(face_png(ok), 1.4)
    P["scanl"].data.color = (0.4, 1.0, 0.6) if ok else (1.0, 0.4, 0.35)
    P["scanl"].data.energy = 260 if st.beat["id"] == "miss" else 0


# ---------------------------------------------------------------- the crossing
def set_crossing():
    P = E1.set_boulevard("cold")
    P["bulbs"] = []
    dk = mat_plastic((40, 44, 52), rough=0.35)
    for i, (x, y, a) in enumerate(((-7.0, 24.4, 0), (7.2, 11.2, PI))):
        W.cyl(f"tlp{i}", 0.2, 9.0, (x, y, 4.5), dk, 14)
        r = empty(f"tl{i}", (x, y, 9.4)); r.rotation_euler = (0, 0, a)
        W.box(f"tlb{i}", (1.7, 1.0, 3.6), (0, 0, 0), dk, 0.15, parent=r)
        rd = W.cyl(f"tlr{i}", 0.62, 0.12, (0, -0.52, 0.85), W.mat_emit((255, 50, 40), 6.0).copy(), 28, rot=(PI / 2, 0, 0), parent=r); gr = W.cyl(f"tlg{i}", 0.62, 0.12, (0, -0.52, -0.85), W.mat_emit((60, 230, 110), 6.0).copy(), 28, rot=(PI / 2, 0, 0), parent=r)
        for o in (rd, gr):
            o.data.materials[0] = o.data.materials[0].copy()
        for z in (0.85, -0.85):
            W.box(f"tlh{i}{z}", (1.5, 0.6, 0.1), (0, -0.8, z + 0.68), dk, 0.03, parent=r)
        P["bulbs"].append((rd, gr))
    P["glow"] = W.point((-7.0, 22.6, 9.6), 0, (1.0, 0.3, 0.2), 0.6)
    return P


def tick_crossing(st, clock):
    E1.tick_boulevard(st, clock)
    # no car drives through while the light is being argued about: they wait far down the road
    for i, p in enumerate(st.props["pods"]):
        s = 1 if i % 2 == 0 else -1
        p.location = (-2.7 * s, (64, -44, 92, -70)[i], 0.05 * math.sin(clock * 3 + i)); p.rotation_euler = (0, 0, 0 if s > 0 else PI)


def light(st, t, T):
    P = st.props
    red = not (st.beat["id"] == "run" and t < st.T("L1e") - 0.35)
    for rd, gr in P["bulbs"]:
        C.U.set_emit(rd, (255, 50, 40) if red else (70, 26, 24), 7.0 if red else 0.1); C.U.set_emit(gr, (24, 70, 36) if red else (60, 230, 110), 0.1 if red else 7.0)
    P["glow"].data.energy = 380 if red else 0
    if st.beat["id"] in ("nine", "good"):
        def mk():
            r = empty("nest"); m = W.mat_wood((150, 116, 70), planks=False)
            bpy.ops.mesh.primitive_torus_add(major_radius=0.62, minor_radius=0.2, major_segments=20, minor_segments=8)
            o = bpy.context.object; o.data.materials.append(m); o.parent = r
            b, wl, wr = W.bird("pg", (150, 156, 172)); b.parent = r; b.location = (0, 0, 0.42); b.rotation_euler = (0, 0, -1.0)
            for w, s in ((wl, 1), (wr, -1)):
                w.rotation_euler = (s * 1.35, 0, 0)
            return r, b
        r, b = once(st, "nest", mk)
        f = st.fig["WARDEN_2"]
        x, y, z = f.head_pos(f.now)
        r.location = (x, y, z + 0.95)
        b.rotation_euler = (0.1 * math.sin(t * 3), 0.12 * max(0, math.sin(t * 6.0)), -1.0 + 0.3 * math.sin(t * 0.9))
    elif "nest" in P:
        P["nest"][0].location = (0, 0, -60)


# ---------------------------------------------------------------- rice, dolls, painted doors
def rice_fall(st, t, T):
    P = st.props
    who = "DAX" if "DAX" in st.fig else "BAKER"

    def mk():
        rnd = random.Random(5)
        import bmesh
        out = []
        for k in range(3):
            bm = bmesh.new()
            for _ in range(420):
                a, r = rnd.uniform(0, 2 * PI), abs(rnd.gauss(0, 0.9 + 0.45 * k))
                x, y, c, s = r * math.cos(a), r * math.sin(a) * 0.8, rnd.uniform(.05, .08), rnd.uniform(.02, .035)
                z = 0.05 + max(0, 0.34 - r * 0.32) * rnd.random()
                q = rnd.uniform(0, PI)
                v = [bm.verts.new((x + c * math.cos(q) * i - s * math.sin(q) * j, y + c * math.sin(q) * i + s * math.cos(q) * j, z + h)) for h in (0, 0.04) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                    bm.faces.new([v[i] for i in f])
            me = bpy.data.meshes.new(f"rice{k}"); bm.to_mesh(me); bm.free(); me.materials.append(mat_plastic((252, 248, 236), rough=0.5, coat=0))
            o = bpy.data.objects.new(f"rice{k}", me); bpy.context.scene.collection.objects.link(o); o.location = (-10.2, 9.6, 0); out.append(o)
        bag = W.box("rbag", (1.3, 0.8, 1.7), (0, 0, 0), W.mat_fabric_soft((222, 200, 160)), 0.25)
        W.plane("rlab", 0.9, 0.7, (0, -0.42, 0), cast_decal(C.pic("rice", (300, 230), lambda im, d: d.text((150, 115), "RICE", font=C.font(110), fill=(190, 60, 60, 255), anchor="mm"), bg=(222, 200, 160, 255))), rot=(PI / 2, 0, 0)).parent = bag
        return out, bag, W.box("grain", (0.14, 0.06, 0.06), (0, 0, -60), mat_plastic((252, 248, 236), rough=0.5, coat=0), 0.01)
    rice, bag, grain = once(st, "rice", mk)
    if st.beat["id"] == "oops":
        t0 = st.T("L0")
        h = hand(st, who, "r") + fwd(st, who) * 0.5
        u = max(0.0, t - t0)
        g = Vector((-11.0, 9.9, 0.5))
        k = min(1, u / 0.42)
        if u <= 0:
            bag.location, bag.rotation_euler = h, (0, 0, st.fig[who].now["yaw"]); st.props["bag0"] = h.copy()
        else:
            p0 = st.props.get("bag0", h)
            bag.location = (lerp(p0.x, g.x, k), lerp(p0.y, g.y, k), lerp(p0.z, g.z, k * k)); bag.rotation_euler = (0.2 * k, 1.35 * k, 0.9 + 0.3 * k)
        for i, o in enumerate(rice):
            q = smooth((u - 0.36 - i * 0.09) / 0.55)
            o.scale = (max(1e-3, q), max(1e-3, q), max(1e-3, min(1, q * 1.6)))
            o.location.z = 0 if q > 0 else -60
        grain.location = (0, 0, -60)
    else:
        bag.location, bag.rotation_euler = (-11.0, 9.9, 0.5), (0.2, 1.35, 1.2)
        for o in rice:
            o.scale, o.location.z = (1, 1, 1), 0
        grain.location = hand(st, "WARDEN_1", "r") + Vector((0, -0.1, -0.42))


def queue_sign(st, t, T):
    def mk():
        sg = C.pic("queue", (700, 460), lambda im, d: [d.text((350, 140), "PLEASE", font=C.font(110), fill=(255, 255, 255, 255), anchor="mm"), d.text((350, 300), "WAIT HERE", font=C.font(110), fill=(255, 226, 120, 255), anchor="mm")], bg=(190, 60, 80, 255))
        W.cyl("qp", 0.12, 4.6, (-3.2, 13.0, 2.3), W.mat_metal((190, 196, 206), 0.3), 14); W.cyl("qb", 0.9, 0.16, (-3.2, 13.0, 0.08), W.mat_metal((190, 196, 206), 0.3), 28)
        W.box("qs", (2.9, 0.16, 1.95), (-3.2, 12.9, 5.2), soft((250, 250, 252)), 0.05); W.plane("qsp", 2.7, 1.77, (-3.2, 12.8, 5.2), C.unlit(sg, 1.0), rot=(PI / 2, 0, 0))
        for i in range(5):
            W.cyl(f"qr{i}", 0.1, 2.4, (-2.4 + i * 3.4, 15.6, 1.2), W.mat_metal((220, 190, 110), 0.25), 12); W.cyl(f"qrb{i}", 0.4, 0.1, (-2.4 + i * 3.4, 15.6, 0.05), W.mat_metal((220, 190, 110), 0.25), 20); W.sphere(f"qrs{i}", 0.17, (-2.4 + i * 3.4, 15.6, 2.45), W.mat_metal((220, 190, 110), 0.25), 2)
            if i < 4:
                W.cyl(f"qrr{i}", 0.09, 3.4, (-0.7 + i * 3.4, 15.6, 2.0), W.mat_fabric_soft((170, 40, 60)), 10, rot=(0, PI / 2, 0))
        return True
    once(st, "queue", mk)
    for k in ("X_a", "X_b", "X_c"):   # shop dolls stand on little round feet
        f = st.fig[k]
        o = once(st, "foot" + k, lambda: W.cyl("ft" + k, 1.0, 0.1, (0, 0, 0.05), W.mat_metal((200, 204, 212), 0.25), 28))
        o.location = (f.now["x"], f.now["y"], 0.05)


def door_picture():
    def dr(im, d):
        b, k = (54, 122, 96, 255), (34, 84, 66, 255)
        d.rectangle([0, 0, 520, 1000], fill=(214, 190, 150, 255)); d.rectangle([40, 40, 480, 1000], fill=(30, 26, 30, 255))
        for i in range(7):       # a corridor that is not there
            u = i / 7
            q = [lerp(40, 190, u), lerp(40, 330, u), lerp(480, 330, u), lerp(1000, 700, u)]
            d.rectangle(q, fill=(int(lerp(96, 226, u)), int(lerp(74, 186, u)), int(lerp(66, 120, u)), 255))
        d.polygon([(40, 40), (190, 130), (190, 900), (40, 1000)], fill=b); d.line([(40, 40), (190, 130), (190, 900), (40, 1000)], fill=k, width=8)
        d.polygon([(66, 130), (166, 190), (166, 460), (66, 480)], outline=k, width=8); d.polygon([(66, 560), (166, 540), (166, 820), (66, 890)], outline=k, width=8)
        d.ellipse([150, 500, 184, 540], fill=(240, 206, 110, 255))
        rnd = random.Random(2)
        for _ in range(9):
            x = rnd.randint(10, 500); d.line([x, 960, x, 960 + rnd.randint(10, 40)], fill=b, width=7)
    return C.pic("painted_door", (520, 1000), dr)


def set_alley_paint():
    P = C.set_alley()
    for o in list(bpy.data.objects):
        n = o.name
        if n.startswith(("bd", "fd", "fk", "crt6", "dstep", "df-", "df1", "dft", "bl")) or n in ("bdoor",):
            o.hide_render = True
        elif n in ("dump0", "dumpl0"):      # out of the way of the painted door
            o.location.x, o.location.y = 6.0, 14.0
    W.box("plug", (4.4, 1.4, 7.8), (0, 18.4, 3.9), W.mat_brick((104, 76, 80)))
    P["pdoor"] = W.plane("pdoor", 3.9, 7.5, (-7.56, 10.2, 3.76), C.unlit(door_picture(), 0.55), rot=(PI / 2, 0, PI / 2))
    W.spot((-1.0, 7.6, 12), (0, 0, 0), 1500, (1.0, 0.84, 0.62), 70, 0.8, 0.5).rotation_euler = (Vector((-7.4, 10.2, 3.6)) - Vector((-1.0, 7.6, 12))).to_track_quat("-Z", "Y").to_euler()
    for i, (x, y, c) in enumerate(((-5.2, 13.2, (54, 122, 96)), (-4.2, 13.7, (240, 206, 110)), (-5.6, 14.3, (190, 80, 70)))):
        W.cyl(f"pot{i}", 0.42, 0.8, (x, y, 0.42), W.mat_metal((190, 194, 200), 0.35), 20); W.cyl(f"potp{i}", 0.37, 0.05, (x, y, 0.81), mat_plastic(c, rough=0.3), 20)
    P["brush2"] = empty("brush2")
    W.cyl("b2h", 0.06, 1.3, (0, 0, 0.4), W.mat_wood((190, 140, 90), planks=False), 10, parent=P["brush2"]); W.box("b2t", (0.34, 0.16, 0.4), (0, 0, -0.4), mat_plastic((54, 122, 96), rough=0.5), 0.03, parent=P["brush2"])
    return P


def tick_alley_paint(st, clock):
    C.tick_alley(st, clock)
    st.props["brush2"].location = (0, 0, -60)


def paint_door(st, t, T):
    if st.beat["id"] == "dead":
        b = st.props["brush2"]
        b.location = hand(st, "MARA", "r") + fwd(st, "MARA") * 0.4
        b.rotation_euler = (0, 0.9, 0)


# ---------------------------------------------------------------- the shop window with the dolls
def set_window():
    W.sky(-8, 200, strength=0.2, sun=False, night=True)
    expo(0.6)
    W.box("walk", (70, 16, 0.6), (0, -4, -0.3), wet()); W.box("road", (70, 30, 0.6), (0, -27, -0.4), wet())
    br = W.mat_brick((96, 76, 96))
    W.box("bl", (24, 2, 26), (-21.5, 5, 13), br); W.box("brr", (24, 2, 26), (21.5, 5, 13), br); W.box("btop", (20, 2, 14), (0, 5, 19), br)
    fr = W.mat_paint((40, 74, 84), 0.35)
    W.box("sill", (20, 1.8, 1.3), (0, 4.6, 0.65), fr, 0.05); W.box("lin", (20, 1.4, 1.2), (0, 4.4, 11.4), fr, 0.05)
    for x in (-9.7, 9.7):
        W.box(f"fj{x}", (0.7, 1.4, 11), (x, 4.4, 6), fr, 0.05)
    W.box("plat", (19, 7, 1.3), (0, 8.4, 0.62), W.mat_wood((214, 178, 140))); W.box("bk", (19, 0.6, 11), (0, 11.6, 6.4), soft((236, 170, 180)))
    for s in (-1, 1):
        W.box(f"bs{s}", (0.6, 7, 11), (s * 9.6, 8.4, 6.4), soft((226, 156, 170)))
    W.box("cl", (19, 7, 0.4), (0, 8.4, 11.9), soft((250, 240, 236)))
    sg = C.pic("shop_new", (1500, 220), lambda im, d: d.text((750, 110), "APPROVED FASHION", font=C.font(130), fill=(255, 238, 214, 255), anchor="mm"), bg=(40, 74, 84, 255))
    W.plane("sg", 14, 2.05, (0, 3.6, 13.6), C.unlit(sg, 1.6), rot=(PI / 2, 0, 0)); W.box("sgb", (14.6, 0.4, 2.6), (0, 3.9, 13.6), fr, 0.08)
    st_ = C.pic("spring", (700, 420), lambda im, d: [d.text((350, 140), "LOOK LIKE", font=C.font(96), fill=(255, 255, 255, 255), anchor="mm"), d.text((350, 280), "EVERYONE", font=C.font(110), fill=(255, 255, 255, 255), anchor="mm")], bg=(214, 90, 120, 255))
    frame("pst", 0, 11.2, 8.6, 5.6, 3.4, st_, wood=(250, 246, 240))
    for i, (x, c) in enumerate(((-7.6, (246, 206, 110)), (7.6, (130, 180, 210)), (-3.6, (150, 200, 170)), (3.6, (246, 206, 110)))):
        W.box(f"cube{i}", (1.5, 1.5, 1.2 + 0.8 * (i < 2)), (x, 9.8, 1.9 + 0.4 * (i < 2)), soft(c), 0.08); W.sphere(f"ball{i}", 0.6, (x, 9.8, 3.1 + 0.8 * (i < 2)), mat_plastic(c, rough=0.25), 3)
    for i, x in enumerate((-6, -2, 2, 6)):
        W.cyl(f"spc{i}", 0.35, 0.8, (x, 5.8, 11.3), mat_plastic((40, 44, 50), rough=0.3), 18)
        W.spot((x, 5.4, 11.2), (R(-14), 0, 0), 900, (1.0, 0.9, 0.78), 60, 0.6, 0.3)
    W.area((0, 7.4, 11.4), (0, 0, 0), 520, 14, (1.0, 0.92, 0.86)); W.area((0, -16, 14), (R(48), 0, 0), 1500, 20, (0.55, 0.66, 1.0))
    W.cyl("lmp", 0.2, 13, (-12.4, -6.4, 6.5), W.mat_metal((40, 42, 50), 0.4), 12); W.box("lmpb", (1.3, 0.8, 0.2), (-12.4, -5.6, 13), W.mat_emit((255, 222, 176), 20.0)); W.spot((-12.4, -5.6, 12.8), (0, 0, 0), 900, (1.0, 0.82, 0.6), 120, 0.9, 0.5)
    W.box("bin", (1.6, 1.6, 2.8), (12.6, 1.0, 1.4), W.mat_paint((60, 74, 84), 0.4), 0.15); W.bench(-14, 1.6, 0, "wb")
    rain = C.Rain((-20, 20, -14, 2.6), 300, 5)
    return {"rain": rain, "o": rain.o}


def tick_window(st, clock):
    st.props["rain"].tick(clock)


# ---------------------------------------------------------------- small shared tricks
def screens_ring(st, t, T):
    P = st.props
    k = 0.6 + 0.4 * abs(math.sin(t * 2.2))
    for o in P["crt"]:
        o.data.materials[0] = C.unlit(C.ring_png(), 2.4)
    for ln in st.beat["lines"]:
        if ln["who"] == "SOLACE" and ln["t0"] < t < ln["t1"]:
            k = 1.2
    P["alarm"].data.color = (0.2, 0.5, 1.0)
    P["alarm"].data.energy = 620 * k


def door_stay(st, t, T):
    st.props["door"].rotation_euler = (0, 0, 1.75)


def _dr(st, t, places):
    for i, (r, ro) in enumerate(st.props["dr"]):
        x, y, z, a = places[i]
        r.location = (x + 0.4 * math.sin(t * 1.4 + i * 2), y + 0.3 * math.sin(t * 1.1 + i), z + 0.3 * math.sin(t * 2.2 + i))
        r.rotation_euler = (0.16, 0, a)
        spin(ro, t)
        if "sp" in st.props:
            st.props["sp"][i].rotation_euler = (0.25 * math.sin(t * 0.8 + i), 0.3 * math.sin(t * 0.6 + i), 0)


def drones_far(st, t, T):
    _dr(st, t, ((-3.6, 78 - t * 3, 14, 0), (4.4, 90 - t * 3, 15.4, 0)))


def drones_right(st, t, T):
    u = max(0, t - 0.4)
    _dr(st, t, ((-1 + 1.8 * u * u, 34 - 4 * min(u, 2.5), 12, 0.8), (2.4 + 1.7 * u * u, 42 - 4 * min(u, 2.5), 13.4, 0.8)))


def coin_prop():
    r = empty("coin")
    m = W.mat_metal((236, 196, 90), 0.2)
    W.cyl("coin1", 0.34, 0.07, (0, 0, 0), m, 32, parent=r); W.cyl("coin2", 0.24, 0.09, (0, 0, 0), W.mat_metal((250, 220, 130), 0.25), 32, parent=r)
    return r


def coin_flip(st, t, T):
    drones_far(st, t, T)
    c = once(st, "coin", coin_prop)
    h = hand(st, "NOAH", "r") + Vector((0, 0, 0.45))
    a, b = 0.4, 1.8
    if t < a:
        c.location, c.rotation_euler = h, (0.2, 0, 0)
    elif t < b:
        u = (t - a) / (b - a)
        q = st.props.setdefault("coin0", h.copy())
        c.location = q.lerp(h, u) + Vector((0, 0, 4 * 2.6 * u * (1 - u)))
        c.rotation_euler = (t * 26, 0.3, 0)
    else:
        c.location, c.rotation_euler = h, (0.35, 0, 0)


def _news(name, big, small, col, anchor=False, hood=False):
    def dr(im, d):
        for y in range(720):
            d.line([0, y, 1280, y], fill=tuple(int(lerp(c, c * 0.5, y / 720)) for c in col) + (255,))
        x = 860
        if anchor:
            d.rounded_rectangle([110, 440, 430, 720], 30, fill=(236, 120, 150, 255)); d.rounded_rectangle([150, 200, 390, 450], 44, fill=(232, 190, 156, 255)); d.rounded_rectangle([128, 160, 412, 250], 40, fill=(90, 56, 40, 255)); d.rounded_rectangle([128, 200, 172, 470], 18, fill=(90, 56, 40, 255)); d.rounded_rectangle([368, 200, 412, 470], 18, fill=(90, 56, 40, 255))
        else:
            d.rounded_rectangle([90, 430, 450, 720], 30, fill=(46, 84, 74, 255)); d.rounded_rectangle([140, 190, 400, 440], 44, fill=(224, 178, 140, 255)); d.rounded_rectangle([120, 140, 420, 230], 40, fill=(150, 104, 52, 255) if not hood else (40, 74, 66, 255))
            if hood:
                d.rounded_rectangle([104, 150, 150, 470], 20, fill=(40, 74, 66, 255)); d.rounded_rectangle([390, 150, 436, 470], 20, fill=(40, 74, 66, 255))
        for ex in (214, 326):
            d.ellipse([ex - 22, 284, ex + 22, 336], fill=(255, 255, 255, 255)); d.ellipse([ex - 10, 296, ex + 10, 326], fill=(40, 28, 22, 255))
        d.arc([210, 330, 330, 410], 20, 160, fill=(130, 50, 50, 255), width=9) if anchor else d.line([240, 384, 300, 384], fill=(130, 50, 50, 255), width=9)
        for i, l in enumerate(big):
            d.text((x, 250 + i * 120 - (len(big) - 1) * 40), l, font=C.font(100), fill=(255, 255, 255, 255), anchor="mm")
        d.text((x, 560), small, font=C.font(46, C.MED), fill=(255, 255, 255, 255), anchor="mm")
        if not anchor:
            d.rectangle([10, 10, 1269, 709], outline=(255, 70, 60, 255), width=16)
    return C.pic("news_" + name, (1280, 720), dr)


def found_noah(st, t, T):
    C.screen(st, C.ad_png() if t < 0.9 else _news("found", ["NOAH", "FOUND"], "please stay where you are", (150, 40, 50), hood=True), 2.4)


def no_resistance(st, t, T):
    C.screen(st, _news("none", ["NO", "RESISTANCE"], "good news tonight", (226, 150, 176), anchor=True), 2.4)


def pigeon(st, t, T):
    def mk():
        b, wl, wr = W.bird("pgn", (150, 156, 172)); b.scale = (1.7, 1.7, 1.7)
        W.box("pge", (0.12, 0.08, 0.16), (0.52, -0.19, 0.2), W.mat_emit((150, 210, 255), 10.0), 0.02, parent=b)
        return b, wl, wr, [drone("pd0", 1.7), drone("pd1", 1.7)]
    b, wl, wr, dr = once(st, "pgn", mk)

    def path(u):
        return Vector((-9 + u * 5.2, 13 + 2.0 * math.sin(u * 1.5), 10.6 + 1.6 * math.sin(u * 2.2)))
    p, q = path(t), path(t + 0.05)
    b.location = p
    d = q - p
    b.rotation_euler = (0, -math.atan2(d.z, Vector((d.x, d.y)).length), math.atan2(d.y, d.x))
    f = 0.75 * math.sin(t * 24)
    wl.rotation_euler, wr.rotation_euler = (-f, 0, 0), (f, 0, 0)
    for i, (r, ro) in enumerate(dr):
        k = path(t - 0.62 - 0.45 * i)
        r.location = k + Vector((0, 0.6 * i, 0.5 + 0.5 * i)); r.rotation_euler = (0, 0.25, PI / 2)
        spin(ro, t)
        r.scale = (0.75, 0.75, 0.75)


def helm_off(st, t, T):
    for o in st.fig["NOAH"].rig["helm"]:
        show(o, False)
    for o in st.fig["NOAH"].rig["head"].children:
        if "_hair_" in o.name:
            show(o, True)


def jar_gift(st, t, T):
    helm_off(st, t, T)

    def mk():
        j = empty("gjar"); W.cyl("gj1", 0.34, 0.85, (0, 0, 0), mat_plastic((150, 84, 44), rough=0.4), 20, parent=j); W.box("gj3", (0.5, 0.05, 0.36), (0, -0.33, 0), mat_plastic((250, 246, 236), rough=0.7), 0.01, parent=j); W.cyl("gj2", 0.36, 0.16, (0, 0, 0.46), W.mat_metal((230, 230, 234), 0.3), 20, parent=j)
        return j
    j = once(st, "gjar", mk)
    j.location = hand(st, "NOAH", "r") + fwd(st, "NOAH") * 0.45 + Vector((0, 0, 0.25))
    j.rotation_euler = (0, 0, st.fig["NOAH"].now["yaw"])


def alarm_red(st, t, T):
    helm_off(st, t, T)
    k = 0.5 + 0.5 * math.sin(t * 5.4)
    st.props["key"].location = (0, 2, 13)
    st.props["key"].data.color = (1.0, 0.16, 0.1)
    st.props["key"].data.energy = 1200 + 6500 * k


def teen_out(st, t, T):
    """The boy takes it out of his ear and lays it beside his plate."""
    f = st.fig["TEEN"]
    b = once(st, "tbud", C.bud_prop)
    out = t > 0.75
    for o in f.rig.get("ear_parts", []):
        show(o, not out)
    b.location = (0, 0, -60) if not out else (hand(st, "TEEN", "l") + Vector((0, -0.1, 0.42)) if t < 1.5 else Vector((3.2, 6.6, 3.6)))
