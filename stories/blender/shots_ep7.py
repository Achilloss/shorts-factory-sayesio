"""Episode 7 - The People Who Knew the Day They Would Die: same rules and look as the earlier episodes.

  * fixed cast: HUSBAND (brown cardigan), HIS_WIFE (blue blouse, long dark hair), LITTLE_SON (star pyjamas),
    MOTHER (pink shawl, white hair), OLD_FRIEND (green jacket); a bank CLERK; a couple on a date
  * ID cards carry the owner's face, a birth date and a death date; screens show the same card
  * realistic Cycles sets, Roblox-style figures, wide / medium framing, slow camera moves
"""
import math
import os
import random

import bpy

import anim
import cast
import world as W
from anim import lerp, smooth, yaw_to
from shots_ep1 import chair, expr_at, mug, say, wall_with_window
from shots_ep3 import aeroplane

GRADE = {}
TEX = cast.TEX_DIR
BOLD = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
MED = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"


def _png(name, draw, size, mode="RGB", bg=(0, 0, 0)):
    p = os.path.join(TEX, name)
    if os.path.exists(p):
        return p
    from PIL import Image
    im = Image.new(mode, size, bg if mode == "RGB" else bg + (0,))
    draw(im)
    im.save(p)
    return p


def card_png(who, born, dies, name):
    """An ID card: the owner's face, name, and two dates side by side - the second in red."""
    def draw(im):
        from PIL import Image, ImageDraw, ImageFont
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, 1023, 639], 48, fill=(232, 238, 244))
        d.rectangle([0, 0, 1023, 110], fill=(40, 70, 120))
        d.text((48, 56), "CITIZEN IDENTITY CARD", font=ImageFont.truetype(BOLD, 46), fill=(255, 255, 255), anchor="lm")
        d.rounded_rectangle([48, 150, 348, 520], 20, fill=(200, 210, 222))
        face = Image.open(cast.face_png(who, mouth="neutral", brows="neutral")).convert("RGBA").resize((260, 260))
        skin = Image.new("RGBA", (260, 260), cast.CAST[who]["skin"] + (255,))
        skin.alpha_composite(face)
        im.paste(skin.convert("RGB"), (68, 200))
        f1 = ImageFont.truetype(MED, 38)
        f2 = ImageFont.truetype(BOLD, 58)
        d.text((400, 180), name, font=ImageFont.truetype(BOLD, 52), fill=(30, 34, 44))
        d.text((400, 290), "BORN", font=f1, fill=(90, 100, 116))
        d.text((400, 336), born, font=f2, fill=(30, 34, 44))
        d.text((400, 440), "DIES", font=f1, fill=(170, 40, 44))
        d.text((400, 486), dies, font=f2, fill=(190, 30, 36))
    return _png(f"ep7_card_{who}_{dies.replace('.', '')}.png", draw, (1024, 640), bg=(0, 0, 0))


def notice_png(kind):
    def draw(im):
        from PIL import ImageDraw, ImageFont
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 1024, 576], fill=(18, 22, 32))
        if kind == "loan":
            d.text((512, 120), "REMAINING LIFE", font=ImageFont.truetype(MED, 50), fill=(180, 190, 206), anchor="mm")
            d.text((512, 220), "3 YEARS  2 MONTHS", font=ImageFont.truetype(BOLD, 86), fill=(255, 255, 255), anchor="mm")
            d.rounded_rectangle([212, 330, 812, 470], 30, fill=(190, 34, 40))
            d.text((512, 400), "LOAN DECLINED", font=ImageFont.truetype(BOLD, 72), fill=(255, 255, 255), anchor="mm")
        elif kind == "tomorrow":
            d.text((512, 200), "TIME LEFT", font=ImageFont.truetype(MED, 60), fill=(200, 210, 226), anchor="mm")
            d.text((512, 330), "23 : 59 : 12", font=ImageFont.truetype(BOLD, 130), fill=(255, 110, 100), anchor="mm")
    return _png(f"ep7_notice_{kind}.png", draw, (1024, 576))


def mat_screen(path, strength=1.8):
    m = cast.mat_decal(path)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tex = [n for n in nt.nodes if n.type == "TEX_IMAGE"][0]
    if not b.inputs["Emission Color"].is_linked:
        nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = strength
    return m


def sign_png():
    def draw(im):
        from PIL import ImageDraw, ImageFont
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 1400, 240], fill=(30, 26, 22))
        d.text((700, 120), "MAISON  D'OR", font=ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf", 150),
               fill=(255, 214, 140), anchor="mm")
    return _png("ep7_sign.png", draw, (1400, 240))


# ---------------------------------------------------------------- props
def id_card(name, path, loc, rot=(0, 0, 0), s=1.0, glow=0.0):
    w, h = 1.6 * s, 1.0 * s
    W.box(name + "_back", (w, h, 0.04), (loc[0], loc[1], loc[2] - 0.025), cast.mat_plastic((220, 226, 232), rough=0.3), 0.01, rot=rot)
    return W.plane(name, w, h, loc, mat_screen(path, glow) if glow else cast.mat_decal(path), rot=rot)


def bed(name, x, y, w=10.0, L=12.0, col=(220, 226, 236), kid=False):
    """A bed with its head at +Y: frame, mattress (top at z = 2.4), duvet, pillows, headboard."""
    wood = W.mat_wood((120, 86, 60), planks=False)
    z = 1.6 if kid else 2.4
    W.box(f"{name}_frame", (w + 0.4, L + 0.4, z - 0.8), (x, y, (z - 0.8) / 2 + 0.2), wood, 0.06)
    W.box(f"{name}_mat", (w, L, 0.8), (x, y, z - 0.4), W.mat_fabric_soft((236, 236, 232)), 0.2)
    W.box(f"{name}_duvet", (w + 0.2, L * 0.62, 0.35), (x, y - L * 0.19, z + 0.12), W.mat_fabric_soft(col), 0.15)
    for px in ((x,) if kid else (x - w / 4, x + w / 4)):
        W.box(f"{name}_pil{px}", (w / (1.4 if kid else 2.4), 2.0, 0.7), (px, y + L / 2 - 1.4, z + 0.3), W.mat_fabric_soft((246, 246, 244)), 0.3)
    W.box(f"{name}_head", (w + 0.4, 0.5, 4.5), (x, y + L / 2 + 0.25, 2.25 + (0 if kid else 0.8)), wood, 0.08)
    return z


def lie(rig, x, y, z, yaw=0.0):
    """On the back, head toward +Y (for yaw 0), resting at height z."""
    anim.neutral(rig)
    rig["root"].location = (x, y, z + 0.62 * rig["scale"])
    rig["root"].rotation_euler = (-math.pi / 2, 0, yaw)


def nightstand(x, y):
    W.box(f"ns{x}", (2.6, 2.4, 2.6), (x, y, 1.3), W.mat_wood((110, 78, 54), planks=False), 0.05)
    W.cyl(f"ns_lamp{x}", 0.5, 1.6, (x - 0.5, y + 0.3, 3.4), cast.mat_plastic((240, 230, 210), rough=0.6), 16)
    return (x + 0.4, y - 0.3, 2.62)


def book(name, loc, rot=(0, 0, 0), w=1.8, open_=True):
    pages = cast.mat_plastic((248, 244, 232), rough=0.8, coat=0)
    cover = cast.mat_plastic((200, 80, 60), rough=0.6, coat=0)
    W.box(name + "_c", (w + 0.1, w * 0.7 + 0.1, 0.05), loc, cover, 0.01, rot=rot)
    W.box(name + "_p", (w, w * 0.7, 0.12), (loc[0], loc[1], loc[2] + 0.08), pages, 0.01, rot=rot)


# ---------------------------------------------------------------- sets
def office(screen_path):
    """A calm civic office / bank hall: pale stone floor, a long counter, a big wall screen, plants."""
    W.sky(40, 160, strength=0.5, sun=True, sun_energy=2.0)
    bpy.context.scene.view_settings.exposure = -0.2
    W.box("floor", (80, 60, 1.0), (0, 0, -0.5), W.mat_paving((206, 204, 198), 2.0))
    wall = W.mat_plaster((226, 224, 218))
    W.box("back", (80, 1.0, 22), (0, 20, 11), wall)
    W.box("left", (1.0, 60, 22), (-22, 0, 11), wall)
    W.box("right", (1.0, 60, 22), (24, 0, 11), wall)
    W.box("ceil", (80, 60, 1.0), (0, 0, 22.5), wall)
    W.box("scr_frame", (25, 0.5, 14.4), (0, 19.6, 11), W.mat_metal((26, 26, 30), 0.3), 0.1)
    scr = W.plane("screen", 24, 13.5, (0, 19.3, 11), mat_screen(screen_path, 1.6), rot=(math.pi / 2, 0, 0))
    desk = W.mat_wood((160, 120, 84), planks=False)
    W.box("counter", (16, 3.0, 3.0), (0, 8.5, 1.5), desk, 0.06)
    W.box("counter_top", (16.4, 3.4, 0.25), (0, 8.5, 3.12), W.mat_paint((236, 236, 232), 0.2), 0.04)
    W.box("terminal", (2.4, 0.2, 1.6), (4.6, 8.8, 4.0), W.mat_metal((30, 30, 34), 0.3), 0.05, rot=(0.2, 0, 0))
    for x in (-18, 20):
        W.cyl(f"pot{x}", 1.4, 2.4, (x, 16, 1.2), W.mat_plaster((70, 70, 74)), 24)
        W.sphere(f"plant{x}", 2.6, (x, 16, 4.6), W.mat_leaves((60, 110, 56)), 2)
    W.area((0, 2, 21), (0, 0, 0), 4200, 22, (1.0, 0.96, 0.9))
    W.area((-14, -20, 10), (math.radians(70), 0, math.radians(-30)), 1600, 12, (0.9, 0.94, 1.0))
    return scr


def cafe():
    W.sky(18, 200, strength=0.7, sun=True, sun_energy=3.6, sun_angle=1.6, sun_color=(1.0, 0.8, 0.6))
    bpy.context.scene.view_settings.exposure = -0.1
    W.box("floor", (60, 50, 1.0), (0, 0, -0.5), W.mat_wood((140, 100, 66)))
    wall = W.mat_plaster((214, 196, 172))
    wall_with_window(16, -24, 24, 16, -12, 12, 3, 13, wall, "cafe_back")
    W.box("left", (1.0, 40, 16), (-20, -2, 8), wall)
    W.box("street", (300, 100, 1), (0, 80, -0.6), W.mat_paving((170, 166, 158), 1.2))
    for i, x in enumerate((-30, 0, 34)):
        W.tree(x, 46, h=22, r=8, seed=300 + i)
    W.cyl("table_top", 3.0, 0.2, (0, 8, 3.6), W.mat_paint((240, 240, 236), 0.2), 40)
    W.cyl("table_leg", 0.3, 3.5, (0, 8, 1.75), W.mat_metal((40, 40, 44), 0.4), 16)
    W.cyl("table_base", 1.4, 0.15, (0, 8, 0.08), W.mat_metal((40, 40, 44), 0.4), 24)
    chair(-3.4, 8.4, math.pi / 2 - 0.34, "ch_m")
    chair(3.4, 8.4, -math.pi / 2 + 0.34, "ch_w")
    mug(-1.2, 7.4, 3.7, (236, 236, 236), "cup_m")
    mug(1.3, 7.6, 3.7, (236, 236, 236), "cup_w")
    W.box("counter", (16, 3, 4.2), (-8, 14, 2.1), W.mat_wood((90, 60, 40), planks=False), 0.05)
    W.area((0, 30, 9), (math.radians(-90), 0, 0), 1400, 20, (1.0, 0.86, 0.66))
    W.area((6, -18, 10), (math.radians(72), 0, math.radians(15)), 700, 12, (0.9, 0.94, 1.0))


def bedroom(mode="night"):
    """Their bedroom: a double bed (head at +Y), nightstands, a window on the left wall."""
    if mode == "dawn":
        W.sky(2, 250, strength=0.5, sun=True, sun_energy=3.0, sun_angle=1.6, sun_color=(1.0, 0.62, 0.4))
        bpy.context.scene.view_settings.exposure = 0.2
    else:
        W.sky(-6, 200, strength=0.08, sun=False, night=True)
        bpy.context.scene.view_settings.exposure = 1.1
    W.box("floor", (50, 44, 1.0), (0, 4, -0.5), W.mat_wood((132, 96, 66)))
    wall = W.mat_plaster((206, 200, 214) if mode != "dawn" else (222, 212, 200))
    W.box("back", (50, 1.0, 16), (0, 18, 8), wall)
    W.box("right", (1.0, 44, 16), (16, 4, 8), wall)
    # left wall with a window
    W.box("left_a", (1.0, 14, 16), (-16, 13, 8), wall)
    W.box("left_b", (1.0, 16, 16), (-16, -10, 8), wall)
    W.box("left_c", (1.0, 8, 4), (-16, 2, 2), wall)
    W.box("left_d", (1.0, 8, 3), (-16, 2, 14.5), wall)
    W.box("curtain", (0.3, 2.4, 11), (-15.4, 6.6, 7.5), W.mat_fabric_soft((180, 170, 196)))
    z = bed("bed", 0, 8, 10, 12, (196, 206, 226))
    nightstand(-7.4, 12.5)
    nightstand(7.4, 12.5)
    W.box("rug", (16, 8, 0.08), (0, -1, 0.04), W.mat_fabric_soft((150, 120, 110)))
    if mode == "dawn":
        W.area((-22, 2, 8), (0, math.radians(-90), 0), 1600, 8, (1.0, 0.7, 0.45))
        W.area((6, -16, 12), (math.radians(70), 0, math.radians(20)), 300, 12, (0.9, 0.92, 1.0))
    else:
        W.area((-22, 2, 9), (0, math.radians(-90), 0), 2200, 8, (0.55, 0.66, 1.0))
        W.point((7.0, 12.8, 5.0), 220, (1.0, 0.7, 0.42), 0.4)
        W.area((4, -16, 12), (math.radians(70), 0, math.radians(15)), 320, 12, (0.6, 0.7, 1.0))
    return z


def kidroom():
    W.sky(-6, 200, strength=0.08, sun=False, night=True)
    bpy.context.scene.view_settings.exposure = 1.0
    W.box("floor", (40, 40, 1.0), (0, 4, -0.5), W.mat_wood((140, 104, 72)))
    wall = W.mat_plaster((196, 216, 232))
    W.box("back", (40, 1.0, 14), (0, 16, 7), wall)
    W.box("left", (1.0, 40, 14), (-12, 4, 7), wall)
    W.box("right", (1.0, 40, 14), (14, 4, 7), wall)
    z = bed("kbed", -4, 9, 6, 9, (240, 200, 110), kid=True)
    W.box("toybox", (3, 2, 2), (6, 13, 1), cast.mat_plastic((200, 80, 70), rough=0.6), 0.1)
    W.box("door_frame", (5.6, 0.6, 10.4), (8, 15.8, 5.2), W.mat_paint((236, 232, 224), 0.3), 0.05)
    W.box("door_gap", (4.6, 0.8, 9.6), (8, 15.8, 4.8), W.mat_paint((40, 36, 34), 0.6), 0.0)
    W.point((8, 18, 8), 300, (1.0, 0.8, 0.55), 0.5)
    lamp = nightstand(1.4, 13.0)
    W.point((1.0, 13.3, 5.0), 420, (1.0, 0.7, 0.42), 0.4)
    W.area((0, -14, 10), (math.radians(70), 0, 0), 260, 12, (0.6, 0.7, 1.0))
    for i, (x, zz) in enumerate(((-6, 10), (-2, 11.5), (3, 10.5), (7, 11))):
        W.box(f"star{i}", (0.6, 0.1, 0.6), (x, 15.4, zz), W.mat_emit((255, 230, 150), 2.0), 0.1, rot=(0, 0.785, 0))
    return z


def kitchen():
    W.sky(30, 230, strength=0.7, sun=True, sun_energy=4.0, sun_angle=1.5, sun_color=(1.0, 0.92, 0.8))
    bpy.context.scene.view_settings.exposure = -0.2
    W.box("floor", (40, 36, 1.0), (0, 4, -0.5), W.mat_paving((200, 180, 156), 1.0))
    wall = W.mat_plaster((240, 230, 206))
    wall_with_window(16, -20, 20, 14, -5, 5, 4, 11, wall, "kback")
    W.box("left", (1.0, 36, 14), (-14, 0, 7), wall)
    W.box("right", (1.0, 36, 14), (14, 0, 7), wall)
    W.box("cabinets", (10, 2.4, 3.6), (-8, 14.4, 1.8), W.mat_paint((150, 176, 160), 0.4), 0.05)
    W.box("worktop", (10.2, 2.6, 0.2), (-8, 14.4, 3.7), W.mat_wood((170, 130, 90), planks=False), 0.03)
    W.box("shelf", (8, 1.2, 0.2), (8, 15.2, 8), W.mat_wood((150, 110, 76), planks=False), 0.03)
    for i in range(4):
        W.cyl(f"jar{i}", 0.4, 0.9, (5.5 + i * 1.6, 15.2, 8.55), W.mat_glass((220, 200, 160)), 12)
    for i, (x, y) in enumerate(((-30, 50), (10, 60), (40, 46))):
        W.tree(x, y, h=20, r=8, seed=200 + i)
    W.box("outside", (200, 100, 1), (0, 70, -1), W.mat_grass())
    W.box("table", (8, 5, 0.3), (0, 6, 3.4), W.mat_wood((160, 120, 80), planks=False), 0.04)
    for lx in (-3.6, 3.6):
        for ly in (4, 8):
            W.box(f"tl{lx}{ly}", (0.3, 0.3, 3.3), (lx, ly, 1.65), W.mat_wood((140, 100, 66), planks=False), 0.02)
    chair(-5.2, 6, math.pi / 2, "ch_h")
    chair(5.2, 6, -math.pi / 2, "ch_m")
    mug(-1.6, 5.4, 3.55, (210, 120, 90), "mug_h")
    mug(1.6, 5.6, 3.55, (110, 150, 190), "mug_m")
    W.sphere("teapot", 0.9, (0, 7.0, 4.3), cast.mat_plastic((236, 236, 232), rough=0.2), 3)
    W.area((0, 26, 9), (math.radians(-90), 0, 0), 1200, 10, (1.0, 0.92, 0.8))
    W.area((-4, -16, 10), (math.radians(70), 0, math.radians(-10)), 500, 12, (0.95, 0.96, 1.0))


def river():
    W.sky(46, 200, strength=0.8, sun=True, sun_energy=4.4, sun_angle=1.6)
    bpy.context.scene.view_settings.exposure = -0.4
    W.box("bank", (400, 600, 1.0), (-190, 200, -0.5), W.mat_grass())
    W.box("path", (5, 500, 0.2), (0, 200, 0.02), W.mat_paving((192, 182, 160), 0.8))
    W.box("water", (60, 600, 0.5), (32, 200, -0.9), W.mat_glass((90, 130, 140), 0.06))
    W.box("riverbed", (60, 600, 0.5), (32, 200, -2.5), W.mat_plaster((60, 70, 60)))
    W.box("far_bank", (300, 600, 1.0), (212, 200, -0.3), W.mat_grass())
    W.box("wall", (1.0, 500, 1.4), (4.0, 200, 0.2), W.mat_plaster((170, 164, 150)))
    rnd = random.Random(17)
    for i in range(8):
        W.tree(rnd.uniform(70, 120), rnd.uniform(0, 300), h=rnd.uniform(22, 30), r=9, seed=100 + i)
    for i in range(6):
        W.tree(-14 - rnd.uniform(0, 20), 20 + i * 34, h=rnd.uniform(20, 26), r=8, seed=150 + i)
    W.bench(-5, 60, math.pi / 2, "rbench")


def dream_street():
    """Dusk: the front of a grand restaurant (gold light, awning, a red carpet); a private jet crosses the sky."""
    W.sky(1, 240, strength=0.5, sun=True, sun_energy=2.0, sun_angle=1.5, sun_color=(1.0, 0.5, 0.3), air=1.4, dust=2.0)
    bpy.context.scene.view_settings.exposure = 0.1
    W.box("street", (300, 300, 1.0), (0, 100, -0.5), W.mat_paving((120, 116, 112), 1.0))
    stone = W.mat_plaster((214, 198, 170))
    W.box("facade", (40, 2, 28), (0, 22, 14), stone)
    gold = W.mat_window(True, (255, 196, 120), 6.0)
    for x in (-13, 13):
        W.box(f"win{x}", (8, 0.3, 9), (x, 20.9, 6.5), gold, 0.05)
    W.box("door", (6, 0.3, 9), (0, 20.9, 4.5), gold, 0.05)
    W.box("awning", (12, 5, 0.4), (0, 18.6, 10), W.mat_fabric_soft((130, 30, 36)), 0.1, rot=(-0.2, 0, 0))
    W.box("carpet", (5, 14, 0.06), (0, 13, 0.04), W.mat_fabric_soft((160, 30, 36)))
    for x in (-3.5, 3.5):
        W.cyl(f"post{x}", 0.18, 2.6, (x, 8, 1.3), W.mat_metal((200, 170, 90), 0.2), 12)
    W.box("sign_back", (15, 0.4, 3.0), (0, 20.95, 16), W.mat_metal((30, 26, 22), 0.3), 0.1)
    W.plane("sign", 14, 2.4, (0, 20.7, 16), mat_screen(sign_png(), 3.0), rot=(math.pi / 2, 0, 0))
    for x in (-26, 26):
        W.street_lamp(x, 6, h=14, lit=True, d=(0, -1), energy=700)
    jet = aeroplane("jet")
    jet.scale = (0.5, 0.5, 0.5)
    return jet


# ---------------------------------------------------------------- shots
CARD_H = card_png("HUSBAND", "12.03.1986", "21.11.2032", "DANIEL MORROW")
CARD_D = card_png("DATE_M", "04.07.1998", "19.08.2029", "LUCAS GRAY")


def shot_card(total):
    """The office: a clerk hands him his card; the wall screen shows it - born, and dies."""
    office(CARD_H)
    clerk = cast.build("CLERK", expr=dict(mouth="smile", brows="soft"))
    man = cast.build("HUSBAND", expr=dict(mouth="neutral", brows="neutral"))
    card = id_card("card", CARD_H, (0, 0, -50), s=0.9)
    cam = W.camera((12, -8, 6.5), (0, 14, 9), lens=28, fstop=5.0)
    W.freeze_static([clerk["root"], man["root"], card])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(clerk, 0.5, 11.0, yaw_to(-0.4, -1))
        anim.stand_pose(clerk, t)
        anim.place(man, -2.6, 4.4, yaw_to(0.55, 1))
        anim.stand_pose(man, t)
        give = smooth((u - 0.2) / 0.2)
        take = smooth((u - 0.38) / 0.12)
        clerk["arm_r"].rotation_euler = (lerp(0, -1.2, give) * (1 - take), 0, 0)
        man["arm_r"].rotation_euler = (lerp(0, -1.0, take), 0, 0)
        man["head"].rotation_euler = (lerp(0.0, 0.15, take), 0, 0)
        bpy.context.view_layer.update()
        hand = anim.hand_world(clerk if take < 0.5 else man, "arm_r")
        card.location = (hand.x, hand.y, hand.z + 0.3)
        card.rotation_euler = (0.9, 0, math.pi * 0.85 if take >= 0.5 else 0.3)
        expr_at(man, "HUSBAND", t, [(0, dict(mouth="neutral", brows="neutral")), (0.55 * total, dict(mouth="flat", brows="sad"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(12, 10, k), lerp(-8, -5, k), lerp(6.5, 6.2, k)), (lerp(-0.5, -2.0, k), lerp(14, 8, k), lerp(9, 6.0, k)))
    return update


def shot_bank(total):
    """Same hall, another customer: the screen reads his remaining life - and LOAN DECLINED."""
    office(notice_png("loan"))
    clerk = cast.build("CLERK", expr=dict(mouth="flat", brows="neutral"))
    cus = cast.build("DATE_M", expr=dict(mouth="neutral", brows="neutral"))
    card = id_card("card", CARD_D, (2.2, 8.6, 3.28), rot=(0, 0, 0.3), s=0.9)
    cam = W.camera((-12, -8, 6.5), (0, 14, 8), lens=28, fstop=5.0)
    W.freeze_static([clerk["root"], cus["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(clerk, 1.0, 11.0, yaw_to(0.2, -1))
        anim.stand_pose(clerk, t)
        clerk["head"].rotation_euler = (0, 0, 0.5 * math.sin(t * 3.0) * smooth((u - 0.5) / 0.1) * (1 - smooth((u - 0.7) / 0.1)))
        anim.place(cus, 3.0, 4.4, yaw_to(-1, 0.6))
        anim.stand_pose(cus, t)
        drop = smooth((u - 0.55) / 0.2)
        cus["head"].rotation_euler = (lerp(-0.05, 0.2, drop), 0, 0)
        expr_at(cus, "DATE_M", t, [(0, dict(mouth="neutral", brows="neutral")), (0.55 * total, dict(mouth="frown", brows="sad"))], st)
        expr_at(clerk, "CLERK", t, [(0, dict(mouth="flat", brows="neutral"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(-12, -9, k), lerp(-8, -5, k), lerp(6.5, 6.2, k)), (lerp(0, 1.4, k), lerp(14, 8, k), lerp(8.5, 6.0, k)))
    return update


def shot_date(total):
    """A cafe date: her hand moves toward his on the table - then she sees the date on his card and pulls back."""
    cafe()
    m = cast.build("DATE_M", expr=dict(mouth="smile", brows="soft"))
    w = cast.build("DATE_W", expr=dict(mouth="smile", brows="soft"))
    id_card("card", CARD_D, (-0.6, 6.6, 3.73), rot=(0, 0, 0.2), s=0.8, glow=0.8)
    cam = W.camera((-2.4, -6.5, 6.2), (0, 8, 4.6), lens=30, fstop=3.5)
    W.freeze_static([m["root"], w["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(m, -3.4, 8.4, yaw_to(1, -0.35))
        anim.sit_pose(m, 1.95, t)
        m["arm_l"].rotation_euler = (-1.2, 0, 0.1)
        m["arm_r"].rotation_euler = (-1.0, 0, 0)
        anim.place(w, 3.4, 8.4, yaw_to(-1, -0.35))
        anim.sit_pose(w, 1.95, t)
        reach = smooth((u - 0.1) / 0.25) * (1 - smooth((u - 0.5) / 0.12))
        w["arm_r"].rotation_euler = (lerp(-0.9, -1.35, reach), 0, lerp(0, -0.35, reach))
        w["arm_l"].rotation_euler = (lerp(-0.6, -0.2, smooth((u - 0.5) / 0.12)), 0, 0)
        look = smooth((u - 0.36) / 0.1)
        w["head"].rotation_euler = (lerp(0.0, 0.4, look) * (1 - smooth((u - 0.6) / 0.15)), 0, lerp(0, -0.3, look))
        w["torso"].rotation_euler = (lerp(0, -0.1, smooth((u - 0.5) / 0.12)), 0, 0)
        expr_at(w, "DATE_W", t, [(0, dict(mouth="smile", brows="soft")), (0.42 * total, dict(mouth="open", brows="raised")),
                                 (0.6 * total, dict(mouth="flat", brows="sad"))], st)
        expr_at(m, "DATE_M", t, [(0, dict(mouth="smile", brows="soft")), (0.65 * total, dict(mouth="frown", brows="sad"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(-2.4, 1.6, k), lerp(-6.5, -5.5, k), lerp(6.2, 5.8, k)), (0, lerp(8, 7.6, k), lerp(4.6, 4.4, k)))
    return update


def shot_wake(total):
    """Dawn. He wakes and sits up; she still sleeps. On the nightstand his card glows: time left."""
    z = bedroom("dawn")
    man = cast.build("HUSBAND", expr=dict(mouth="neutral", brows="neutral"))
    wife = cast.build("HIS_WIFE", expr=dict(mouth="neutral", brows="soft", eyes="closed"))
    W.plane("ns_holo", 2.6, 1.46, (-7.0, 12.0, 4.6), mat_screen(notice_png("tomorrow"), 2.4), rot=(math.pi / 2, 0, 0.5))
    id_card("card", CARD_H, (-7.0, 11.9, 2.65), rot=(0, 0, 0.4), s=0.8)
    cam = W.camera((-13, -8, 8), (-2, 9, 4), lens=28, fstop=4.0)
    W.freeze_static([man["root"], wife["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        lie(wife, 2.6, 7.0, z)
        wife["head"].rotation_euler = (0, 0, 0.3)
        # he is already sitting up against the pillows; he turns to the glowing card on the nightstand
        anim.place(man, -2.6, 10.4, 0.0)
        anim.sit_pose(man, z, t)
        man["arm_l"].rotation_euler = (-0.4, 0, 0.1)
        man["arm_r"].rotation_euler = (-0.4, 0, -0.1)
        look = smooth((u - 0.3) / 0.2)
        man["head"].rotation_euler = (lerp(0.0, -0.05, look), 0, lerp(0.0, -0.75, look))
        expr_at(man, "HUSBAND", t, [(0, dict(mouth="neutral", brows="neutral")), (0.55 * total, dict(mouth="flat", brows="sad"))], st)
        expr_at(wife, "HIS_WIFE", t, [(0, dict(mouth="neutral", brows="soft", eyes="closed"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(-13, -11, k), lerp(-8, -5, k), lerp(8, 7.4, k)), (lerp(-2, -3.6, k), lerp(9, 10, k), lerp(4, 4.4, k)))
    return update


def shot_dream(total):
    """What he could have done: the grand restaurant, a private jet overhead. He looks - and turns away."""
    jet = dream_street()
    man = cast.build("HUSBAND", expr=dict(mouth="neutral", brows="raised"))
    cam = W.camera((6, -14, 5), (0, 20, 8), lens=30, fstop=2.2)
    W.freeze_static([man["root"], jet])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        jet.location = (lerp(-160, 160, u), 120, 70)
        turn = smooth((u - 0.62) / 0.15)
        anim.place(man, -1.0, 4.0, yaw_to(lerp(0.3, -0.3, turn), lerp(1, -1, turn)))
        anim.stand_pose(man, t)
        man["head"].rotation_euler = (lerp(-0.25, 0.0, turn), 0, 0)
        expr_at(man, "HUSBAND", t, [(0, dict(mouth="neutral", brows="raised")), (0.7 * total, dict(mouth="smile", brows="soft"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(6, 3, k), lerp(-14, -11, k), lerp(5, 5.4, k)), (lerp(0, -1, k), lerp(20, 4, k), lerp(9, 5.4, k)))
    return update


def shot_mother(total):
    """Morning tea in his mother's sunny kitchen. She talks; he listens and smiles."""
    kitchen()
    man = cast.build("HUSBAND", expr=dict(mouth="smile", brows="soft"))
    mom = cast.build("MOTHER", expr=dict(mouth="smile", brows="soft"))
    cam = W.camera((-4, -12, 6.6), (0, 6, 4.4), lens=30, fstop=4.0)
    W.freeze_static([man["root"], mom["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(man, -5.2, 6.0, yaw_to(1, -0.45))
        anim.sit_pose(man, 1.95, t)
        man["arm_l"].rotation_euler = (-1.15, 0, 0.05)
        man["arm_r"].rotation_euler = (-1.0, 0, 0)
        anim.place(mom, 5.2, 6.0, yaw_to(-1, -0.45))
        anim.sit_pose(mom, 1.95, t)
        mom["arm_r"].rotation_euler = (-1.2, 0, -0.1)
        mom["arm_l"].rotation_euler = (-1.1, 0, 0)
        say(mom, t, 0.15 * total, 0.85 * total, 0.5)
        expr_at(mom, "MOTHER", t, [(0, dict(mouth="smile", brows="soft"))], st)
        expr_at(man, "HUSBAND", t, [(0, dict(mouth="smile", brows="soft"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(-4, 3, k), lerp(-12, -11, k), lerp(6.6, 6.2, k)), (0, 6, lerp(4.4, 4.6, k)))
    return update


def shot_river(total):
    """Noon by the river: he and his childhood friend walk toward us, talking, laughing."""
    river()
    man = cast.build("HUSBAND", expr=dict(mouth="smile", brows="soft"))
    fr = cast.build("OLD_FRIEND", expr=dict(mouth="big_smile", brows="raised"))
    cam = W.camera((3, 14, 5.6), (0, 40, 4.4), lens=30, fstop=5.0)
    W.freeze_static([man["root"], fr["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        sp = 1.6
        anim.walk_path(man, [(-1.3, 46), (-1.3, 10)], sp, t, arms=True)
        anim.walk_path(fr, [(1.3, 46.4), (1.3, 10.4)], sp, t, arms=True)
        man["head"].rotation_euler = (0, 0, 0.45 + 0.1 * math.sin(t * 0.7))
        fr["head"].rotation_euler = (0, 0, -0.35)
        say(fr, t, 0.1 * total, 0.5 * total, 0.5)
        say(man, t, 0.55 * total, 0.9 * total, 0.5)
        expr_at(fr, "OLD_FRIEND", t, [(0, dict(mouth="big_smile", brows="raised"))], st)
        expr_at(man, "HUSBAND", t, [(0, dict(mouth="smile", brows="soft")), (0.5 * total, dict(mouth="big_smile", brows="raised"))], st)
        y = man["root"].location.y
        W.aim(cam, (lerp(3, 5, u), y - 13, lerp(5.6, 6.0, u)), (0, y, 4.6))
    return update


def shot_story(total):
    """Evening: he sits on his son's bed with a storybook, strokes his hair. His wife smiles in the doorway."""
    z = kidroom()
    man = cast.build("HUSBAND", expr=dict(mouth="smile", brows="soft"))
    kid = cast.build("LITTLE_SON", expr=dict(mouth="smile", brows="soft"))
    wife = cast.build("HIS_WIFE", expr=dict(mouth="smile", brows="soft"))
    book("story_book", (0, 0, -50))
    bk = bpy.data.objects["story_book_c"]
    bp = bpy.data.objects["story_book_p"]
    bp.parent = bk
    bp.location = (0, 0, 0.08)
    bp.rotation_euler = (0, 0, 0)
    cam = W.camera((-10, -1, 6.8), (-1, 9, 3.6), lens=28, fstop=3.5)
    W.freeze_static([man["root"], kid["root"], wife["root"], bk])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        lie(kid, -4.0, 8.4, z)
        kid["head"].rotation_euler = (0, 0, -0.5)
        anim.place(man, -0.3, 8.0, yaw_to(-1, -0.35))
        anim.sit_pose(man, z, t)
        man["leg_l"].rotation_euler = (-0.3, 0, 0)
        man["leg_r"].rotation_euler = (-0.3, 0, 0)
        stroke = smooth((u - 0.55) / 0.1)
        man["arm_r"].rotation_euler = (-0.9, 0, -0.2)
        man["arm_l"].rotation_euler = (lerp(-0.9, -1.4, stroke), 0, lerp(0.2, 0.35 + 0.1 * math.sin(t * 2.5), stroke))
        man["head"].rotation_euler = (0.35, 0, 0)
        bpy.context.view_layer.update()
        h = anim.hand_world(man, "arm_r")
        bk.location = (h.x - 0.4 * (1 - stroke), h.y - 0.2, h.z + 0.3)
        bk.rotation_euler = (0.7, 0, yaw_to(-1, -0.35) + math.pi)
        anim.place(wife, 8.0, 14.8, yaw_to(-0.7, -1))
        anim.stand_pose(wife, t)
        wife["arm_l"].rotation_euler = (0, 0, 0.12)
        expr_at(kid, "LITTLE_SON", t, [(0, dict(mouth="big_smile", brows="raised")), (0.7 * total, dict(mouth="smile", brows="soft", eyes="closed"))], st)
        expr_at(man, "HUSBAND", t, [(0, dict(mouth="smile", brows="soft"))], st)
        expr_at(wife, "HIS_WIFE", t, [(0, dict(mouth="smile", brows="soft"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(-10, -9, k), lerp(-1, 1.5, k), lerp(6.8, 6.2, k)), (lerp(0, -1.6, k), lerp(9, 9.5, k), lerp(4.2, 3.6, k)))
    return update


def _night_two(man_expr, wife_expr):
    z = bedroom("night")
    man = cast.build("HUSBAND", expr=man_expr)
    wife = cast.build("HIS_WIFE", expr=wife_expr)
    return z, man, wife


def _seat_pair(man, wife, z, t):
    # on the foot of the bed, facing the room, cheated toward each other
    anim.place(man, -1.7, 2.9, yaw_to(0.35, -1))
    anim.sit_pose(man, z, t)
    anim.place(wife, 1.7, 2.9, yaw_to(-0.35, -1))
    anim.sit_pose(wife, z, t)
    for r in (man, wife):
        r["leg_l"].rotation_euler = (-0.25, 0, 0)
        r["leg_r"].rotation_euler = (-0.25, 0, 0)


def shot_ask(total):
    """Night. She sits on the edge of the bed, in tears, and asks him."""
    z, man, wife = _night_two(dict(mouth="flat", brows="soft"), dict(mouth="frown", brows="sad"))
    cam = W.camera((4, -14, 6.4), (0, 3, 4.6), lens=30, fstop=3.5)
    W.freeze_static([man["root"], wife["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        _seat_pair(man, wife, z, t)
        wife["head"].rotation_euler = (lerp(0.3, 0.0, smooth((u - 0.3) / 0.2)), 0, lerp(0.0, 0.5, smooth((u - 0.3) / 0.2)))
        wife["arm_r"].rotation_euler = (-0.5, 0, 0.1)
        wife["arm_l"].rotation_euler = (-0.5, 0, -0.1)
        man["head"].rotation_euler = (0.05, 0, -0.45)
        say(wife, t, 0.38 * total, 0.96 * total, 0.45)
        expr_at(wife, "HIS_WIFE", t, [(0, dict(mouth="frown", brows="sad"))], st)
        expr_at(man, "HUSBAND", t, [(0, dict(mouth="flat", brows="soft"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(4, 1.5, k), lerp(-14, -11, k), lerp(6.4, 6.0, k)), (lerp(0.5, 0.8, k), 3, lerp(4.8, 5.0, k)))
    return update


def shot_hand(total):
    """He takes her hand and answers, calm, almost smiling."""
    z, man, wife = _night_two(dict(mouth="smile", brows="soft"), dict(mouth="frown", brows="sad"))
    cam = W.camera((-4, -11, 6.0), (0, 3, 4.8), lens=32, fstop=3.2)
    W.freeze_static([man["root"], wife["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        _seat_pair(man, wife, z, t)
        hold = smooth((u - 0.05) / 0.15)
        man["arm_l"].rotation_euler = (lerp(-0.5, -0.75, hold), 0, lerp(0.0, 0.5, hold))
        wife["arm_r"].rotation_euler = (lerp(-0.5, -0.75, hold), 0, lerp(0.0, -0.5, hold))
        man["head"].rotation_euler = (0.0, 0, -0.5)
        wife["head"].rotation_euler = (0.0, 0, 0.5)
        say(man, t, 0.22 * total, 0.97 * total, 0.4)
        expr_at(man, "HUSBAND", t, [(0, dict(mouth="smile", brows="soft"))], st)
        expr_at(wife, "HIS_WIFE", t, [(0, dict(mouth="frown", brows="sad")), (0.8 * total, dict(mouth="smile", brows="sad"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(-4, -2, k), lerp(-11, -9.5, k), lerp(6.0, 5.8, k)), (lerp(-0.6, 0, k), 3, 5.0))
    return update


def shot_sleep(total):
    """The three of them asleep on one bed, moonlight through the window. The camera rises slowly away."""
    z = bedroom("night")
    man = cast.build("HUSBAND", expr=dict(mouth="smile", brows="soft", eyes="closed"))
    wife = cast.build("HIS_WIFE", expr=dict(mouth="smile", brows="soft", eyes="closed"))
    kid = cast.build("LITTLE_SON", expr=dict(mouth="smile", brows="soft", eyes="closed"))
    cam = W.camera((9, 4, 14), (0, 11, 2.6), lens=30, fstop=4.0)
    W.freeze_static([man["root"], wife["root"], kid["root"]])

    def update(t):
        u = t / max(total, 0.1)
        lie(man, -3.0, 7.0, z)
        lie(wife, 3.0, 7.0, z)
        lie(kid, 0.0, 9.2, z)
        man["head"].rotation_euler = (0, 0, -0.35)
        wife["head"].rotation_euler = (0, 0, 0.35)
        man["arm_l"].rotation_euler = (0, 0, 0.6)
        wife["arm_r"].rotation_euler = (0, 0, -0.6)
        k = smooth(u)
        W.aim(cam, (lerp(9, 13, k), lerp(4, -3, k), lerp(14, 20, k)), (0, lerp(11, 10, k), lerp(2.6, 2.6, k)))
    return update


SHOTS = {"card": shot_card, "bank": shot_bank, "date": shot_date, "wake": shot_wake, "dream": shot_dream,
         "mother": shot_mother, "river": shot_river, "story": shot_story, "ask": shot_ask, "hand": shot_hand,
         "sleep": shot_sleep}
