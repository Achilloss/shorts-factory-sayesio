"""Episode 6 - The World Where Everyone Is Equally Rich: same rules and look as the earlier episodes.

  * fixed cast: GARDENER (straw hat, green apron), JOURNALIST (black jacket, copper hair, a camera drone),
    two CITIZENS in the same plain clothes, one INFLUENCER in loud pink who wants to be seen
  * realistic Cycles sets, Roblox-style figures, wide / medium framing, slow camera moves
  * scores float over people's heads in the street; the plaza screen counts followers
"""
import math
import os
import random

import bpy

import anim
import cast
import world as W
from anim import lerp, smooth, yaw_to
from shots_ep1 import expr_at, say
from shots_ep2 import kneel_pose
from shots_ep3 import mat_curtain, phone, tower

GRADE = {}
TEX = cast.TEX_DIR
BOLD = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
MED = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"


def _png(name, draw, size):
    p = os.path.join(TEX, name)
    if os.path.exists(p):
        return p
    from PIL import Image
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    draw(im)
    im.save(p)
    return p


def mat_holo(path, strength=3.0):
    """Emissive picture with transparency (floating tags, screens)."""
    key = ("holo", path, strength)
    if key in cast._MATS:
        return cast._MATS[key]
    m = bpy.data.materials.new("holo_" + os.path.basename(path))
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(tex.outputs["Alpha"], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    cast._MATS[key] = m
    return m


def tag_png(label, value, col):
    """A floating score tag: a rounded glass pill with a label and a big number."""
    def draw(im):
        from PIL import ImageDraw, ImageFont
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([6, 6, 506, 186], 40, fill=(18, 22, 30, 200), outline=col + (255,), width=8)
        d.text((256, 62), label, font=ImageFont.truetype(MED, 40), fill=(226, 232, 240, 255), anchor="mm")
        d.text((256, 128), value, font=ImageFont.truetype(BOLD, 64), fill=col + (255,), anchor="mm")
    return _png(f"ep6_tag_{label}_{value}.png".replace(" ", "_").replace(",", ""), draw, (512, 192))


def screen_png(n):
    """The plaza screen: a pink heart and a follower count that keeps climbing."""
    count = f"{48_203_117 + n * 3_917:,}"

    def draw(im):
        from PIL import ImageDraw, ImageFont
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 1024, 576], fill=(16, 14, 24, 255))
        for i in range(0, 1024, 32):
            d.line([(i, 0), (i - 300, 576)], fill=(36, 26, 48, 255), width=10)
        cx, cy = 512, 210
        d.ellipse([cx - 120, cy - 90, cx + 6, cy + 36], fill=(236, 84, 140, 255))
        d.ellipse([cx - 6, cy - 90, cx + 120, cy + 36], fill=(236, 84, 140, 255))
        d.polygon([(cx - 116, cy - 8), (cx + 116, cy - 8), (cx, cy + 120)], fill=(236, 84, 140, 255))
        d.text((512, 410), count, font=ImageFont.truetype(BOLD, 96), fill=(255, 255, 255, 255), anchor="mm")
        d.text((512, 500), "FOLLOWERS", font=ImageFont.truetype(MED, 46), fill=(250, 200, 220, 255), anchor="mm")
    return _png(f"ep6_screen_{n:02d}.png", draw, (1024, 576))


# ---------------------------------------------------------------- props
def drone(name, s=1.0):
    """A small white camera drone: body, four arms with spinning rotors, a camera ball and a green light."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    wht = cast.mat_plastic((236, 238, 240), rough=0.3, coat=0.4)
    dk = cast.mat_plastic((40, 42, 46), rough=0.4)
    W.box(f"{name}_body", (0.9 * s, 0.9 * s, 0.3 * s), (0, 0, 0), wht, 0.1 * s, parent=root)
    rotors = []
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        x, y = math.cos(a) * 0.85 * s, math.sin(a) * 0.85 * s
        W.box(f"{name}_arm{i}", (0.9 * s, 0.12 * s, 0.1 * s), (x / 2, y / 2, 0.05 * s), dk, 0.03 * s, rot=(0, 0, a), parent=root)
        W.cyl(f"{name}_mot{i}", 0.12 * s, 0.2 * s, (x, y, 0.12 * s), dk, 12, parent=root)
        piv = bpy.data.objects.new(f"{name}_rp{i}", None)
        bpy.context.scene.collection.objects.link(piv)
        piv.parent = root
        piv.location = (x, y, 0.24 * s)
        W.box(f"{name}_blade{i}", (0.8 * s, 0.08 * s, 0.02 * s), (0, 0, 0), cast.mat_plastic((60, 62, 66), rough=0.5), 0.01,
              parent=piv)
        rotors.append(piv)
    W.sphere(f"{name}_cam", 0.2 * s, (0, -0.25 * s, -0.22 * s), dk, 2, parent=root)
    W.sphere(f"{name}_led", 0.05 * s, (0, -0.46 * s, 0.05 * s), W.mat_emit((90, 255, 140), 20.0), 1, parent=root)
    return root, rotors


def spin(rotors, t):
    for i, r in enumerate(rotors):
        r.rotation_euler = (0, 0, t * 40.0 * (1 if i % 2 else -1))


def watering_can(name, rig, side="arm_r"):
    """A green metal watering can held by its handle; returns the can and an empty at the spout's tip."""
    sc = rig["scale"]
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    root.parent = rig[side]
    root.location = (0, -0.1 * sc, -2.05 * sc)
    g = W.mat_metal((60, 116, 76), 0.35)
    W.cyl(f"{name}_body", 0.62, 1.1, (0, -0.2, -0.85), g, 24, parent=root)
    W.box(f"{name}_handle", (0.16, 1.2, 0.16), (0, -0.2, -0.12), g, 0.04, parent=root)
    W.cyl(f"{name}_spout", 0.1, 1.7, (0, -1.25, -0.75), g, 12, rot=(math.radians(-60), 0, 0), parent=root)
    W.cyl(f"{name}_rose", 0.2, 0.12, (0, -1.98, -0.33), g, 12, rot=(math.radians(-60), 0, 0), parent=root)
    tip = bpy.data.objects.new(f"{name}_tip", None)
    bpy.context.scene.collection.objects.link(tip)
    tip.parent = root
    tip.location = (0, -2.05, -0.3)
    return root, tip


def water_drops(name, n=26):
    m = W.mat_glass((170, 210, 240), 0.05)
    return [W.sphere(f"{name}{i}", 0.07, (0, 0, -50), m, 1) for i in range(n)]


def pour(drops, tip_world, t, on=True, ground=0.8):
    """Drops leave the spout with a small forward speed and fall; recycled every 0.6 s."""
    rnd = random.Random(5)
    for i, d in enumerate(drops):
        if not on:
            d.location = (0, 0, -50)
            continue
        ph = ((t * 1.7 + i / len(drops)) % 1.0) * 0.6
        vx, vy = rnd.uniform(-0.4, 0.4), rnd.uniform(-2.2, -1.4)
        z = tip_world.z - 0.5 * 30 * ph * ph
        d.location = (tip_world.x + vx * ph, tip_world.y + vy * ph, max(z, ground))


def flower_bed(x0, x1, y0, y1, seed, cols=None, step=1.3):
    """Soil bed with rows of blocky flowers (green stem, coloured head)."""
    rnd = random.Random(seed)
    cols = cols or ((236, 84, 96), (250, 210, 70), (246, 246, 250), (180, 110, 220), (250, 150, 70))
    W.box(f"bed{seed}", (x1 - x0 + 1.0, y1 - y0 + 1.0, 0.5), ((x0 + x1) / 2, (y0 + y1) / 2, 0.25),
          W.mat_plaster((84, 60, 44)))
    stem = cast.mat_plastic((70, 130, 56), rough=0.7, coat=0)
    heads = [cast.mat_plastic(c, rough=0.5, coat=0) for c in cols]
    y = y0 + 0.4
    while y < y1:
        x = x0 + 0.4 + rnd.uniform(0, 0.4)
        while x < x1:
            h = rnd.uniform(0.9, 1.6)
            W.box(f"st{seed}_{x:.1f}_{y:.1f}", (0.12, 0.12, h), (x, y, 0.5 + h / 2), stem)
            W.box(f"fh{seed}_{x:.1f}_{y:.1f}", (0.42, 0.42, 0.36), (x, y, 0.5 + h + 0.12), rnd.choice(heads), 0.05)
            x += step + rnd.uniform(-0.2, 0.2)
        y += step


def house(name, x, y, yaw=0.0, col=(240, 238, 232)):
    """A plain white house, all of them alike: body, gable roof, door, two windows, a hedge and a path."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    root.location = (x, y, 0)
    root.rotation_euler = (0, 0, yaw)
    wall = W.mat_plaster(col)
    roof = W.mat_paint((70, 74, 80), 0.6)
    W.box(f"{name}_b", (14, 11, 9), (0, 0, 4.5), wall, 0.05, parent=root)
    for s in (-1, 1):
        W.box(f"{name}_r{s}", (15, 0.4, 7.4), (0, s * 2.9, 11.2), roof, 0.03, rot=(s * math.radians(48), 0, 0), parent=root)
    W.box(f"{name}_ridge", (15, 0.6, 0.5), (0, 0, 13.6), roof, 0.03, parent=root)
    for s in (-1, 1):
        W.box(f"{name}_g{s}", (0.2, 7.6, 4.0), (s * 7.0, 0, 10.6), wall, 0.0, parent=root)
    W.box(f"{name}_door", (2.2, 0.2, 4.2), (0, -5.55, 2.1), W.mat_paint((60, 92, 120), 0.4), 0.03, parent=root)
    for s in (-1, 1):
        W.box(f"{name}_w{s}", (2.6, 0.2, 2.4), (s * 4.0, -5.55, 5.0), W.mat_window(False), 0.03, parent=root)
    for s in (-1, 1):
        W.box(f"{name}_hedge{s}", (5.4, 1.4, 1.6), (s * 4.3, -9.6, 0.8), W.mat_leaves((66, 108, 48)), 0.2, parent=root)
    W.box(f"{name}_walk", (2.4, 4.6, 0.12), (0, -8.0, 0.06), W.mat_paving((200, 196, 186), 0.6), parent=root)
    return root


def bot(name):
    """A little white delivery robot on four wheels with a blue light strip; root at the ground."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    W.box(f"{name}_b", (2.0, 2.6, 1.6), (0, 0, 1.3), cast.mat_plastic((240, 242, 244), rough=0.3, coat=0.4), 0.3, parent=root)
    W.box(f"{name}_strip", (2.04, 0.2, 0.12), (0, -1.3, 1.7), W.mat_emit((80, 170, 255), 8.0), 0.03, parent=root)
    for sx in (-0.9, 0.9):
        for sy in (-0.9, 0.9):
            W.cyl(f"{name}_wh{sx}{sy}", 0.35, 0.3, (sx, sy, 0.35), cast.mat_plastic((30, 30, 32), rough=0.8, coat=0), 16,
                  rot=(0, math.pi / 2, 0), parent=root)
    return root


def parcel(name):
    return W.box(name, (1.4, 1.2, 0.9), (0, 0, -50), W.mat_cardboard(), 0.04)


# ---------------------------------------------------------------- sets
STREET_X = 0.0   # the suburb street runs along +Y at x = 0


def suburb(seed=3):
    """Two rows of identical white houses on a straight street, identical trees, a sidewalk each side."""
    W.sky(32, 210, strength=0.8, sun=True, sun_energy=4.2, sun_angle=1.6)
    bpy.context.scene.view_settings.exposure = -0.4
    W.box("lawn", (900, 900, 1.0), (0, 200, -0.5), W.mat_grass())
    W.box("road", (12, 700, 0.2), (STREET_X, 200, 0.02), W.mat_asphalt())
    for s in (-1, 1):
        W.box(f"walk{s}", (4, 700, 0.3), (STREET_X + s * 8, 200, 0.1), W.mat_paving((188, 184, 176), 0.6))
    for i in range(14):
        y = -30 + i * 22
        for s in (-1, 1):
            house(f"h{s}_{i}", STREET_X + s * 22, y, yaw=-s * math.pi / 2)
            W.tree(STREET_X + s * 11.5, y + 11, h=13, r=4.0, seed=900 + i, col=(74, 116, 50))


def city_block():
    """A clean future street: pale towers, a wide paved walk, a line of young trees."""
    W.sky(40, 150, strength=0.8, sun=True, sun_energy=4.0, sun_angle=1.8)
    bpy.context.scene.view_settings.exposure = -0.4
    W.box("ground", (900, 900, 1.0), (0, 200, -0.5), W.mat_paving((206, 202, 194), 1.2))
    rnd = random.Random(31)
    for i in range(8):
        x = -70 + i * 22
        tower(f"tw{i}", x, 60 + rnd.uniform(0, 30), 16, 16, rnd.uniform(50, 110),
              mat_curtain(rnd.choice(((150, 170, 180), (170, 180, 186), (140, 160, 170)))))
    for i in range(6):
        W.tree(-30 + i * 14, 46, h=12, r=3.6, seed=700 + i, col=(80, 124, 54))
        W.cyl(f"planter{i}", 1.8, 1.0, (-30 + i * 14, 46, 0.5), W.mat_plaster((180, 176, 168)), 24)


def plaza():
    """A square with a huge screen on a tower front: the follower counter."""
    W.sky(30, 120, strength=0.8, sun=True, sun_energy=4.0, sun_angle=1.6)
    bpy.context.scene.view_settings.exposure = -0.35
    W.box("ground", (900, 900, 1.0), (0, 200, -0.5), W.mat_paving((198, 194, 188), 1.6))
    tower("tw_screen", 0, 70, 70, 20, 90, mat_curtain((140, 160, 170)))
    W.box("screen_frame", (58, 1.0, 33), (0, 59.4, 34), W.mat_metal((24, 24, 28), 0.3), 0.2)
    scr = W.plane("screen", 56, 31.5, (0, 58.8, 34), mat_holo(screen_png(0), 2.4), rot=(math.pi / 2, 0, 0))
    rnd = random.Random(8)
    for i, x in enumerate((-80, -50, 50, 80)):
        tower(f"tw_side{i}", x, 80 + rnd.uniform(0, 20), 22, 22, rnd.uniform(60, 120), mat_curtain((150, 170, 180)))
    W.cyl("fountain", 7, 1.2, (-24, 20, 0.6), W.mat_plaster((214, 210, 202)), 48)
    W.cyl("fountain_w", 6.4, 0.2, (-24, 20, 1.15), W.mat_glass((150, 200, 230), 0.02), 48)
    return scr


def garden(golden=False):
    """The park garden he looks after: flower beds along a path, low hedges, a few trees, a tool cart."""
    if golden:
        W.sky(8, 230, strength=0.8, sun=True, sun_energy=4.0, sun_angle=1.4, sun_color=(1.0, 0.66, 0.4), air=1.4, dust=2.4)
        bpy.context.scene.view_settings.exposure = -0.15
    else:
        W.sky(28, 220, strength=0.8, sun=True, sun_energy=4.4, sun_angle=1.6)
        bpy.context.scene.view_settings.exposure = -0.4
    W.box("lawn", (600, 600, 1.0), (0, 150, -0.5), W.mat_grass())
    W.box("path", (6, 300, 0.2), (-9, 100, 0.02), W.mat_paving((196, 186, 162), 0.8))
    flower_bed(-4, 10, 3, 9, 1)
    flower_bed(-4, 10, 14, 19, 2, cols=((250, 210, 70), (250, 150, 70), (236, 84, 96)))
    flower_bed(-24, -14, 4, 20, 3, cols=((246, 246, 250), (180, 110, 220), (236, 120, 170)))
    W.box("hedge_b", (60, 3, 3.2), (6, 32, 1.6), W.mat_leaves((54, 92, 38)), 0.3)
    for i, (x, y, h) in enumerate(((20, 40, 24), (-30, 48, 28), (36, 70, 30), (-4, 80, 26), (-56, 30, 26))):
        W.tree(x, y, h=h, r=8, seed=500 + i, col=(66, 110, 46))
    W.bench(22, 12, -math.pi / 2, "bench_g")
    # his little cart with tools
    W.box("cart", (3.2, 2.0, 1.4), (14.5, 6.5, 1.5), W.mat_wood((126, 90, 58), planks=False), 0.05)
    for sx in (-1, 1):
        W.cyl(f"cart_wh{sx}", 0.7, 0.2, (14.5 + sx * 1.0, 5.4, 0.7), cast.mat_plastic((30, 30, 30), rough=0.8, coat=0), 16,
              rot=(math.pi / 2, 0, 0))
    W.box("rake", (0.12, 0.12, 5.0), (15.6, 7.2, 3.2), W.mat_wood((150, 110, 70), planks=False), 0.02, rot=(0.25, 0, 0))


# ---------------------------------------------------------------- shots
def shot_rows(total):
    """Morning over identical houses: everyone with the same house and life; a delivery robot rolls along."""
    suburb()
    rb = bot("bot")
    cam = W.camera((-14, -60, 46), (0, 60, 0), lens=26, fstop=None)
    W.freeze_static([rb])

    def update(t):
        u = t / max(total, 0.1)
        anim_y = lerp(-10, 90, u)
        rb.location = (STREET_X + 8, anim_y, 0.3)
        rb.rotation_euler = (0, 0, math.pi)
        k = smooth(u)
        W.aim(cam, (lerp(-14, -1.5, k), lerp(-60, -10, k), lerp(46, 14, k)), (lerp(0, 3, k), lerp(60, anim_y + 24, k), lerp(0, 2.5, k)))
    return update


def shot_table(total):
    """At one of the doors: the robot brings a parcel; the citizen takes it with a smile. Nobody goes without."""
    suburb()
    rb = bot("bot")
    box_ = parcel("parcel")
    cit = cast.build("CITIZEN_A", expr=dict(mouth="smile", brows="soft"))
    cam = W.camera((-4, -24, 6.2), (16, -30, 3.0), lens=30, fstop=5.0)
    W.freeze_static([rb, box_, cit["root"]])
    st = {}
    door = (22 - 9.0, -30.0)   # in front of house h1_0 (it faces -x toward the street)

    def update(t):
        u = t / max(total, 0.1)
        # robot rolls up the sidewalk and turns onto the walk; parcel rides on top
        ry = lerp(-50, door[1], smooth(min(1.0, u / 0.45)))
        rx = lerp(STREET_X + 8, door[0] - 1.2, smooth((u - 0.4) / 0.15))
        rb.location = (rx, ry, 0.3)
        rb.rotation_euler = (0, 0, math.pi if u < 0.42 else lerp(math.pi, math.pi / 2, smooth((u - 0.42) / 0.1)))
        anim.place(cit, door[0] + 1.2, door[1], yaw_to(-1, -0.3))
        anim.stand_pose(cit, t)
        take = smooth((u - 0.6) / 0.15)
        cit["torso"].rotation_euler = (lerp(0, 0.3, take) * (1 - smooth((u - 0.78) / 0.1)), 0, 0)
        cit["arm_l"].rotation_euler = (lerp(0, -0.9, take), 0, 0)
        cit["arm_r"].rotation_euler = (lerp(0, -0.9, take), 0, 0)
        on_bot = (rx, ry, 2.55)
        held = (door[0] + 1.2 - 1.6, door[1] + 0.5, 3.4)
        box_.location = tuple(lerp(a, b, smooth((u - 0.68) / 0.12)) for a, b in zip(on_bot, held))
        expr_at(cit, "CITIZEN_A", t, [(0, dict(mouth="neutral", brows="soft")), (0.55 * total, dict(mouth="big_smile", brows="raised"))], st)
        W.aim(cam, (lerp(-4, 2, smooth(u)), lerp(-24, -20, smooth(u)), lerp(6.2, 5.6, u)), (lerp(9, door[0], smooth(u / 0.6)), lerp(-38, door[1], smooth(u / 0.6)), 3.2))
    return update


TAGS = [  # (label, value for A, value for B, colour)
    ("BEAUTY", "8.1", "6.4", (250, 140, 180)),
    ("IQ", "128", "141", (120, 200, 255)),
    ("TALENT", "74", "92", (250, 210, 90)),
    ("LOVED BY", "12,480", "3,105", (240, 90, 110)),
]


def shot_street(total):
    """Two citizens pass on the walk; numbers float over their heads and they size each other up."""
    city_block()
    a = cast.build("CITIZEN_A", expr=dict(mouth="neutral", brows="neutral"))
    b = cast.build("CITIZEN_B", expr=dict(mouth="neutral", brows="neutral"))
    tags = {}
    for who in ("A", "B"):
        for i, (lab, va, vb, col) in enumerate(TAGS):
            p = W.plane(f"tag{who}{i}", 4.4, 1.65, (0, 0, -50), mat_holo(tag_png(lab, va if who == "A" else vb, col), 2.6),
                        rot=(math.pi / 2, 0, 0))
            tags[(who, i)] = p
    cam = W.camera((3, -17, 5.6), (0, 5, 6.4), lens=24, fstop=5.0)
    W.freeze_static([a["root"], b["root"]] + list(tags.values()))
    st = {}
    switch = [0.28, 0.48, 0.64, 0.8]

    def update(t):
        u = t / max(total, 0.1)
        sp = 1.4
        # they walk up to each other, stop face to face and size each other up, then walk on
        if u < 0.84:
            anim.walk_path(a, [(-11, 5), (-2.4, 5)], sp, t, face_end=yaw_to(1, -0.55))
            anim.walk_path(b, [(11, 5), (2.4, 5)], sp, t, face_end=yaw_to(-1, -0.55))
        else:
            anim.walk_path(a, [(-2.4, 5), (2.0, 7.2), (14, 7.2)], sp, t, 0.84 * total)
            anim.walk_path(b, [(2.4, 5), (-2.0, 2.8), (-14, 2.8)], sp, t, 0.84 * total)
        ax, bx = a["root"].location.x, b["root"].location.x
        a["head"].rotation_euler = (0.05, 0, 0)
        b["head"].rotation_euler = (0.05, 0, 0)
        cur = -1
        for i, s in enumerate(switch):
            if u >= s:
                cur = i
        for (who, i), p in tags.items():
            rig = a if who == "A" else b
            if i == cur:
                x, y = rig["root"].location.x, rig["root"].location.y
                p.location = (x, y - 0.4, 8.6 + 0.08 * math.sin(t * 2.0 + (0 if who == "A" else 1.4)))
                p.rotation_euler = (math.pi / 2, 0, 0.0)
            else:
                p.location = (0, 0, -50)
        exA = [(0, dict(mouth="neutral", brows="neutral")), (0.5 * total, dict(mouth="smile", brows="raised")),
               (0.66 * total, dict(mouth="frown", brows="sad")), (0.82 * total, dict(mouth="smile", brows="raised"))]
        exB = [(0, dict(mouth="neutral", brows="neutral")), (0.5 * total, dict(mouth="frown", brows="sad")),
               (0.66 * total, dict(mouth="smile", brows="raised")), (0.82 * total, dict(mouth="frown", brows="sad"))]
        expr_at(a, "CITIZEN_A", t, exA, st)
        expr_at(b, "CITIZEN_B", t, exB, st)
        mx = (ax + bx) / 2
        W.aim(cam, (lerp(3, -2, smooth(u)) + mx * 0.3, lerp(-17, -14, smooth(u)), lerp(5.6, 6.2, u)), (mx * 0.5, 5, lerp(6.4, 6.8, u)))
    return update


def shot_plaza(total):
    """The plaza: the follower counter climbs on a giant screen; someone in pink poses for a hovering drone."""
    scr = plaza()
    inf = cast.build("INFLUENCER", expr=dict(mouth="big_smile", brows="raised"))
    pas = cast.build("CITIZEN_B", expr=dict(mouth="neutral", brows="neutral"))
    phone("ph_b", pas)
    dr, rot = drone("drone", 1.0)
    frames = [screen_png(i) for i in range(12)]
    mats = [mat_holo(f, 2.4) for f in frames]
    cam = W.camera((16, -22, 4.0), (0, 40, 22), lens=24, fstop=None)
    W.freeze_static([inf["root"], pas["root"], dr, scr])

    def update(t):
        u = t / max(total, 0.1)
        scr.data.materials[0] = mats[min(len(mats) - 1, int(u * len(mats)))]
        anim.place(inf, 2.0, 8.0, yaw_to(0.25, -1))
        anim.stand_pose(inf, t)
        pose = 0.5 + 0.5 * math.sin(t * 1.6)
        inf["arm_r"].rotation_euler = (lerp(-2.6, -2.2, pose), 0, -0.2)
        inf["arm_l"].rotation_euler = (0, 0, lerp(0.2, 0.5, pose))
        inf["head"].rotation_euler = (lerp(-0.1, 0.1, pose), 0, lerp(-0.15, 0.15, pose))
        dr.location = (3.4 + 0.3 * math.sin(t * 0.9), 0.6 + 0.2 * math.sin(t * 1.3), 7.2 + 0.25 * math.sin(t * 2.1))
        dr.rotation_euler = (0, 0, math.pi + 0.15 * math.sin(t * 0.8))
        spin(rot, t)
        anim.walk_path(pas, [(-22, 2), (24, 2)], 2.0, t, arms=False)
        pas["arm_r"].rotation_euler = (-1.1, 0, -0.2)
        pas["head"].rotation_euler = (0.4, 0, 0)
        k = smooth(u)
        W.aim(cam, (lerp(16, 9, k), lerp(-22, -14, k), lerp(4.0, 5.2, k)), (lerp(0, 2, k), lerp(40, 8, k), lerp(22, 5.6, k)))
    return update


def shot_garden(total):
    """The same park, every day: the gardener kneels at a flower bed, working. A jogger passes far behind."""
    garden()
    g = cast.build("GARDENER", expr=dict(mouth="smile", brows="soft"))
    jog = cast.build("CITIZEN_A", expr=dict(mouth="neutral", brows="neutral"))
    cam = W.camera((-14, -12, 7.5), (3, 10, 2.8), lens=30, fstop=5.0)
    W.freeze_static([g["root"], jog["root"]])

    def update(t):
        u = t / max(total, 0.1)
        anim.place(g, 3.0, 11.2, yaw_to(-0.2, -1))
        kneel_pose(g, t, reach=0.5 + 0.5 * math.sin(t * 1.3))
        g["head"].rotation_euler = (0.3, 0, 0.1)
        anim.walk_path(jog, [(-9, 120), (-9, 20)], 5.0, t, run=True)
        k = smooth(u)
        W.aim(cam, (lerp(-14, 12, k), lerp(-12, -13, k), lerp(7.5, 6.6, k)), (lerp(3, 3.4, k), lerp(10, 10.5, k), lerp(2.8, 3.2, k)))
    return update


def _two(golden=False):
    garden(golden)
    g = cast.build("GARDENER", expr=dict(mouth="smile", brows="soft"))
    j = cast.build("JOURNALIST", expr=dict(mouth="smile", brows="raised"))
    can, tip = watering_can("can", g)
    dr, rot = drone("drone", 0.9)
    drops = water_drops("drop")
    return g, j, can, tip, dr, rot, drops


G_POS = (2.6, 0.6)   # the gardener stands at the front edge of the first bed, facing it (+Y)
J_END = (-3.4, -1.4)


def shot_ask(total):
    """She walks up with her drone, stops beside him and asks her question. He listens, can in hand."""
    g, j, can, tip, dr, rot, drops = _two()
    cam = W.camera((-3, -19, 6.0), (-2, 0, 5.0), lens=30, fstop=4.0)
    W.freeze_static([g["root"], j["root"], dr] + drops)
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        tt = smooth((u - 0.3) / 0.15)
        anim.place(g, G_POS[0], G_POS[1], yaw_to(lerp(-0.3, -1.0, tt), lerp(1, -0.6, tt)))
        anim.stand_pose(g, t)
        g["arm_r"].rotation_euler = (-0.15, 0, 0)
        g["head"].rotation_euler = (0.05, 0, 0)
        moving = anim.walk_path(j, [(-14, -10), J_END], 2.4, t, 0.0, face_end=yaw_to(1, -0.4))
        if not moving:
            j["arm_l"].rotation_euler = (-0.6, 0, 0.2)
        say(j, t, 0.42 * total, 0.97 * total, 0.6)
        jx, jy = j["root"].location.x, j["root"].location.y
        dr.location = (jx - 1.6 + 0.2 * math.sin(t), jy - 0.6, 7.4 + 0.2 * math.sin(t * 2.0))
        dr.rotation_euler = (0, 0, yaw_to(G_POS[0] - jx, G_POS[1] - jy))
        spin(rot, t)
        pour(drops, tip.matrix_world.translation, t, on=False)
        expr_at(j, "JOURNALIST", t, [(0, dict(mouth="smile", brows="raised")), (0.42 * total, dict(mouth="open", brows="raised"))], st)
        expr_at(g, "GARDENER", t, [(0, dict(mouth="smile", brows="soft"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(-3, -0.4, k), lerp(-19, -15, k), lerp(6.0, 5.8, k)), (lerp(-3, -0.4, k), lerp(-3, -0.4, k), 5.0))
    return update


def shot_water(total):
    """He turns back to the flowers and waters them while he answers. She lowers her microphone hand."""
    g, j, can, tip, dr, rot, drops = _two()
    cam = W.camera((13, -2, 5.4), (0, -0.2, 4.4), lens=30, fstop=4.0)
    W.freeze_static([g["root"], j["root"], dr] + drops)
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(g, G_POS[0], G_POS[1], yaw_to(0.8, 1))
        anim.stand_pose(g, t)
        tilt = smooth((u - 0.08) / 0.12)
        g["arm_r"].rotation_euler = (lerp(-0.15, -0.75, tilt), 0, 0)
        can.rotation_euler = (lerp(0, 0.55, tilt), 0, 0)
        g["head"].rotation_euler = (0.2, 0, lerp(0.0, 0.75, smooth((u - 0.45) / 0.15)))
        say(g, t, 0.3 * total, 0.95 * total, 0.4)
        anim.place(j, J_END[0], J_END[1], yaw_to(1, -0.4))
        anim.stand_pose(j, t)
        j["arm_l"].rotation_euler = (lerp(-0.6, -0.1, smooth(u / 0.3)), 0, 0.2)
        dr.location = (J_END[0] - 1.6 + 0.2 * math.sin(t), J_END[1] - 0.6, 7.4 + 0.2 * math.sin(t * 2.0))
        dr.rotation_euler = (0, 0, yaw_to(G_POS[0] - J_END[0], G_POS[1] - J_END[1]))
        spin(rot, t)
        bpy.context.view_layer.update()
        pour(drops, tip.matrix_world.translation, t, on=tilt > 0.6)
        expr_at(g, "GARDENER", t, [(0, dict(mouth="smile", brows="soft"))], st)
        expr_at(j, "JOURNALIST", t, [(0, dict(mouth="neutral", brows="raised")), (0.6 * total, dict(mouth="flat", brows="soft"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(13, 12, k), lerp(-2, -3, k), lerp(5.4, 5.8, k)), (lerp(0.6, -0.2, k), lerp(0.0, -0.4, k), lerp(4.2, 4.6, k)))
    return update


def shot_quiet(total):
    """She says nothing. The drone sinks into her hand; she looks at the flowers. The camera rises away."""
    g, j, can, tip, dr, rot, drops = _two(golden=True)
    cam = W.camera((2, 22, 6.0), (0, 0, 4.4), lens=30, fstop=4.0)
    W.freeze_static([g["root"], j["root"], dr] + drops)
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(g, G_POS[0], G_POS[1], yaw_to(0.35, 1))
        anim.stand_pose(g, t)
        g["arm_r"].rotation_euler = (-0.75, 0, 0)
        can.rotation_euler = (0.55, 0, 0)
        g["head"].rotation_euler = (0.25, 0, 0)
        anim.place(j, J_END[0], J_END[1], yaw_to(lerp(1, 0.6, smooth(u / 0.4)), lerp(0.5, 1, smooth(u / 0.4))))
        anim.stand_pose(j, t)
        land = smooth(u / 0.35)
        j["arm_r"].rotation_euler = (lerp(0, -1.0, land), 0, -0.1)
        j["head"].rotation_euler = (lerp(0.0, 0.3, smooth(u / 0.4)), 0, 0)
        bpy.context.view_layer.update()
        hand = anim.hand_world(j, "arm_r")
        hover = (J_END[0] - 1.6, J_END[1] - 0.6, 7.4 + 0.2 * math.sin(t * 2.0))
        dr.location = tuple(lerp(a, b, land) for a, b in zip(hover, (hand.x, hand.y - 0.3, hand.z + 0.25)))
        dr.rotation_euler = (0, 0, 0)
        if land < 0.95:
            spin(rot, t)
        pour(drops, tip.matrix_world.translation, t, on=True)
        expr_at(j, "JOURNALIST", t, [(0, dict(mouth="flat", brows="soft")), (0.5 * total, dict(mouth="smile", brows="soft"))], st)
        expr_at(g, "GARDENER", t, [(0, dict(mouth="smile", brows="soft"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(2, 8, k), lerp(22, 29, k), lerp(6.0, 17, k)), (lerp(0, 0, k), lerp(0, 4, k), lerp(4.4, 3.0, k)))
    return update


SHOTS = {"rows": shot_rows, "table": shot_table, "street": shot_street, "plaza": shot_plaza, "garden": shot_garden,
         "ask": shot_ask, "water": shot_water, "quiet": shot_quiet}
