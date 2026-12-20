"""Episode 3 - The Man from 1026: same rules and look as episodes 1 and 2.

  * the fixed cast (cast.py): SMITH in his 1026 clothes until the professor takes him in, SMITH_NOW
    (same man, same hair, modern clothes) afterwards; PROF; SON only in the flashback
  * realistic Cycles sets, Roblox-style figures, wide / medium framing, slow camera moves
  * one or two background elements at most (a car, an aeroplane, one passer-by), each on its own
    continuous path; nothing passes between the camera and a face
"""
import math
import os
import random

import bpy
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import anim
import cast
import world as W
from anim import lerp, smooth, yaw_to
from shots_ep1 import chair, expr_at, say, street, wall_with_window

GRADE = {
    # the forge flashback: warm, faded, vignetted
    "f1": "colorbalance=rs=0.07:gs=0.02:bs=-0.09:rm=0.05:bm=-0.06,eq=saturation=0.8:contrast=0.97,vignette=PI/4.2",
}

FONT = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"


# ---------------------------------------------------------------- textures
def sketch_png():
    """A charcoal sketch on rough paper: a woman with long hair and two small children."""
    p = os.path.join(cast.TEX_DIR, "family_sketch.png")
    if os.path.exists(p):
        return p
    rnd = random.Random(5)
    w, h = 600, 450
    im = Image.new("RGB", (w, h), (232, 222, 198))
    d = ImageDraw.Draw(im)
    for _ in range(2500):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        c = rnd.randint(214, 236)
        d.point((x, y), fill=(c, c - 8, c - 26))
    ch = (46, 42, 40)

    def strokes(pts, width=4, n=3):
        for _ in range(n):
            d.line([(x + rnd.uniform(-3, 3), y + rnd.uniform(-3, 3)) for x, y in pts], fill=ch, width=width)

    def person(cx, top, s, long_hair=False):
        r = 34 * s
        strokes([(cx - r, top + r), (cx, top), (cx + r, top + r), (cx, top + 2 * r), (cx - r, top + r)], 4)
        if long_hair:
            for k in range(-3, 4):
                strokes([(cx + k * 9 * s, top + 4), (cx + k * 12 * s, top + r * 3.2)], 3, 1)
        strokes([(cx, top + 2 * r), (cx - 40 * s, top + 6 * r), (cx + 40 * s, top + 6 * r), (cx, top + 2 * r)], 4)
        strokes([(cx - 10 * s, top + 6 * r), (cx - 14 * s, top + 8 * r)], 4, 2)
        strokes([(cx + 10 * s, top + 6 * r), (cx + 14 * s, top + 8 * r)], 4, 2)

    person(300, 40, 1.15, long_hair=True)
    person(170, 170, 0.7)
    person(440, 180, 0.62)
    strokes([(30, 420), (570, 425)], 3, 2)
    for _ in range(30):
        x = rnd.uniform(40, 560)
        strokes([(x, 400), (x + rnd.uniform(-20, 20), 430)], 2, 1)
    im = im.filter(ImageFilter.GaussianBlur(0.8))
    im.save(p)
    return p


def book_png():
    """Open picture book: left page a drawn car with text lines, right page an aeroplane."""
    p = os.path.join(cast.TEX_DIR, "picture_book.png")
    if os.path.exists(p):
        return p
    im = Image.new("RGB", (800, 520), (246, 242, 232))
    d = ImageDraw.Draw(im)
    d.line([(400, 0), (400, 520)], fill=(200, 194, 180), width=6)
    # car
    d.rounded_rectangle([60, 170, 340, 260], 24, fill=(200, 60, 50))
    d.rounded_rectangle([120, 110, 290, 180], 20, fill=(200, 60, 50))
    d.rectangle([140, 122, 200, 170], fill=(170, 210, 236)); d.rectangle([212, 122, 272, 170], fill=(170, 210, 236))
    for x in (110, 290):
        d.ellipse([x - 32, 232, x + 32, 296], fill=(30, 30, 32)); d.ellipse([x - 14, 250, x + 14, 278], fill=(180, 180, 186))
    # plane
    d.polygon([(450, 220), (760, 190), (770, 214), (460, 250)], fill=(220, 224, 230))
    d.polygon([(590, 210), (520, 120), (560, 120), (650, 205)], fill=(150, 170, 200))
    d.polygon([(600, 236), (540, 320), (580, 320), (660, 230)], fill=(150, 170, 200))
    d.polygon([(450, 222), (430, 160), (462, 162), (480, 220)], fill=(150, 170, 200))
    for x0 in (40, 440):
        for i in range(5):
            d.rectangle([x0, 340 + i * 30, x0 + 300 - (i % 2) * 60, 352 + i * 30], fill=(120, 116, 110))
    im.save(p)
    return p


def painting_png():
    p = os.path.join(cast.TEX_DIR, "museum_map.png")
    if os.path.exists(p):
        return p
    rnd = random.Random(9)
    im = Image.new("RGB", (600, 420), (196, 176, 136))
    d = ImageDraw.Draw(im)
    for _ in range(14):
        x, y = rnd.uniform(40, 560), rnd.uniform(40, 380)
        d.ellipse([x - 40, y - 26, x + 40, y + 26], outline=(110, 82, 52), width=3)
    d.line([(30, 300), (200, 220), (380, 260), (570, 140)], fill=(70, 90, 130), width=6)
    for _ in range(40):
        x, y = rnd.uniform(30, 570), rnd.uniform(30, 390)
        d.rectangle([x, y, x + 8, y + 8], fill=(120, 60, 40))
    d.rectangle([0, 0, 599, 419], outline=(90, 66, 40), width=10)
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    im.save(p)
    return p


# --------------------------------------------------------------- props
def mat_dirt():
    return W.mat_plaster((98, 80, 60))


def torch_prop(rig):
    """A burning torch in his right hand: wooden shaft, flame and a flickering warm light."""
    sc = rig["scale"]
    root = bpy.data.objects.new("torch", None)
    bpy.context.scene.collection.objects.link(root)
    root.parent = rig["arm_r"]
    root.location = (0, 0, -1.95 * sc)
    W.cyl("torch_shaft", 0.16, 2.6, (0, 0, 0.6), W.mat_wood((92, 64, 40), planks=False), 10, parent=root)
    W.cyl("torch_wrap", 0.26, 0.6, (0, 0, 1.9), W.mat_plaster((60, 44, 30)), 10, parent=root)
    flame = W.sphere("torch_flame", 0.42, (0, 0, 2.5), W.mat_emit((255, 150, 50), 40.0), 2, parent=root)
    flame.scale = (0.8, 0.8, 1.5)
    lamp = W.point((0, 0, 2.6), 900, (1.0, 0.62, 0.28), 0.4)
    lamp.parent = root
    return root, flame, lamp


def hammer_prop(rig):
    sc = rig["scale"]
    root = bpy.data.objects.new("hammer", None)
    bpy.context.scene.collection.objects.link(root)
    root.parent = rig["arm_r"]
    root.location = (0, 0, -1.95 * sc)
    W.cyl("hammer_handle", 0.13, 1.7, (0, 0, -0.7), W.mat_wood((120, 84, 52), planks=False), 10, parent=root)
    W.box("hammer_head", (0.6, 0.6, 1.3), (0, 0, -1.55), W.mat_metal((50, 50, 54), 0.35), 0.05,
          rot=(math.pi / 2, 0, 0), parent=root)
    return root


def pendant(name, loc, mat, s=1.0, rot=(0, 0, 0)):
    """A small hand-forged horse pendant (body, neck, head, legs, tail) on a leather cord."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    root.location = loc
    root.rotation_euler = rot
    root.scale = (s, s, s)
    W.box(f"{name}_body", (0.9, 0.18, 0.36), (0, 0, 0), mat, 0.05, parent=root)
    W.box(f"{name}_neck", (0.22, 0.18, 0.42), (0.38, 0, 0.26), mat, 0.04, rot=(0, 0.45, 0), parent=root)
    W.box(f"{name}_head", (0.36, 0.18, 0.18), (0.56, 0, 0.46), mat, 0.04, rot=(0, 0.25, 0), parent=root)
    for lx in (-0.32, 0.3):
        W.box(f"{name}_leg{lx}", (0.12, 0.16, 0.36), (lx, 0, -0.32), mat, 0.03, parent=root)
    W.box(f"{name}_tail", (0.12, 0.14, 0.34), (-0.5, 0, -0.04), mat, 0.03, rot=(0, -0.5, 0), parent=root)
    W.cyl(f"{name}_ring", 0.1, 0.06, (0.0, 0, 0.26), mat, 10, rot=(math.pi / 2, 0, 0), parent=root)
    return root


def aeroplane(name):
    """Airliner seen from far below, pointing +X. Returns its root."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    white = cast.mat_plastic((236, 238, 242), rough=0.35, coat=0.2)
    grey = cast.mat_plastic((170, 176, 186), rough=0.4, coat=0.1)
    W.cyl(f"{name}_fus", 1.6, 34, (0, 0, 0), white, 16, rot=(0, math.pi / 2, 0), parent=root)
    W.sphere(f"{name}_nose", 1.6, (17, 0, 0), white, 2, parent=root)
    W.box(f"{name}_wing", (6, 34, 0.4), (1, 0, -0.4), grey, 0.1, parent=root)
    W.box(f"{name}_tail", (4, 12, 0.3), (-15, 0, 0.2), grey, 0.1, parent=root)
    W.box(f"{name}_fin", (4, 0.3, 6), (-15, 0, 3.2), grey, 0.1, parent=root)
    for s in (-1, 1):
        W.cyl(f"{name}_eng{s}", 0.9, 3.2, (2.4, s * 6.5, -1.4), grey, 12, rot=(0, math.pi / 2, 0), parent=root)
    return root


def phone(name, rig, side="arm_r"):
    sc = rig["scale"]
    o = W.box(name, (0.62, 0.1, 1.1), (0, -0.35 * sc, -1.95 * sc), cast.mat_plastic((24, 24, 28), rough=0.2, coat=0.6),
              0.05, rot=(math.pi / 2, 0, 0), parent=rig[side])
    W.box(name + "_scr", (0.54, 0.02, 0.98), (0, -0.06, 0), W.mat_emit((170, 200, 240), 2.0), 0.02, parent=o)
    return o


def mat_curtain(col, frame=(206, 210, 214), lit=0.0):
    """Glass curtain wall drawn by a procedural grid (one material, no window objects): dark reflective
    panes between light mullions; lit > 0 makes a share of panes glow (evening)."""
    key = ("curtain", col, frame, lit)
    if key in W._M:
        return W._M[key]
    m, nt, b = W._new_mat(f"curtain_{col}_{lit}")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"
    nt.links.new(sep.outputs[0], add.inputs[0]); nt.links.new(sep.outputs[1], add.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add.outputs[0], comb.inputs[0]); nt.links.new(sep.outputs[2], comb.inputs[1])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = 3.0
    br.inputs["Row Height"].default_value = 4.5
    br.inputs["Mortar Size"].default_value = 0.35
    br.inputs["Color1"].default_value = cast.lin(col)
    br.inputs["Color2"].default_value = cast.lin(tuple(int(c * 0.8) for c in col))
    br.inputs["Mortar"].default_value = cast.lin(frame)
    nt.links.new(comb.outputs[0], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(br.outputs["Fac"], inv.inputs[1])
    b.inputs["Metallic"].default_value = 0.6
    rr = nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(br.outputs["Fac"], rr.inputs["Value"])
    rr.inputs["To Min"].default_value = 0.08
    rr.inputs["To Max"].default_value = 0.5
    nt.links.new(rr.outputs[0], b.inputs["Roughness"])
    if lit > 0:
        # glow in a random share of panes: cell noise per pane, thresholded, masked by the pane
        vo = nt.nodes.new("ShaderNodeTexWhiteNoise"); vo.noise_dimensions = "3D"
        sn = nt.nodes.new("ShaderNodeVectorMath"); sn.operation = "SNAP"
        sn.inputs[1].default_value = (3.0, 4.5, 100.0)
        nt.links.new(comb.outputs[0], sn.inputs[0])
        nt.links.new(sn.outputs[0], vo.inputs["Vector"])
        th = nt.nodes.new("ShaderNodeMath"); th.operation = "LESS_THAN"
        th.inputs[1].default_value = lit
        nt.links.new(vo.outputs["Value"], th.inputs[0])
        mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
        nt.links.new(th.outputs[0], mul.inputs[0]); nt.links.new(inv.outputs[0], mul.inputs[1])
        b.inputs["Emission Color"].default_value = (1.0, 0.72, 0.42, 1)
        em = nt.nodes.new("ShaderNodeMath"); em.operation = "MULTIPLY"
        em.inputs[1].default_value = 3.0
        nt.links.new(mul.outputs[0], em.inputs[0])
        nt.links.new(em.outputs[0], b.inputs["Emission Strength"])
    W._M[key] = m
    return m


def tower(name, x, y, w, d, h, mat, z0=0.0):
    """A glass tower: one box with a curtain-wall material, a roof slab and a plant room on top."""
    W.box(name, (w, d, h), (x, y, z0 + h / 2), mat)
    W.box(name + "_roof", (w + 0.6, d + 0.6, 0.8), (x, y, z0 + h + 0.4), W.mat_plaster((180, 182, 186)))
    W.box(name + "_pr", (w * 0.4, d * 0.4, 3.0), (x + w * 0.1, y, z0 + h + 2.3), W.mat_plaster((150, 152, 156)))


# ------------------------------------------------------------------ forest
def forest(mode="night", seed=3, clear_x=8.0, y0=-60, y1=160, bushes=True):
    """A mixed woodland with a dirt track running along +Y at x=0. Trees keep clear of |x| < clear_x
    so a camera on the track never has a trunk between it and someone walking on it."""
    W.box("floor", (500, 500, 1.0), (0, 50, -0.5), W.mat_grass())
    W.box("track", (5.0, y1 - y0, 0.2), (0, (y0 + y1) / 2, 0.02), mat_dirt())
    rnd = random.Random(seed)
    cols = [(46, 74, 34), (54, 84, 38), (40, 66, 32), (60, 90, 44)]
    n = 0
    y = y0
    while y < y1:
        for side in (-1, 1):
            for _ in range(2):
                x = side * rnd.uniform(clear_x + 1.5, 60)
                W.tree(x, y + rnd.uniform(-6, 6), h=rnd.uniform(24, 36), r=rnd.uniform(6, 9), seed=200 + seed * 50 + n,
                       col=rnd.choice(cols))
                n += 1
        y += 14
    # undergrowth and a few fallen branches along the track
    bush = W.mat_leaves((44, 70, 32))
    for i in range(26 if bushes else 0):
        side = rnd.choice((-1, 1))
        W.sphere(f"bush{i}", rnd.uniform(1.2, 2.2), (side * rnd.uniform(4.5, 12), rnd.uniform(y0, y1), 0.6), bush, 2)
    for i in range(6):
        side = rnd.choice((-1, 1))
        W.cyl(f"branch{i}", 0.18, rnd.uniform(3, 5), (side * rnd.uniform(3.5, 6), rnd.uniform(y0, y1), 0.2),
              W.mat_bark(), 8, rot=(math.pi / 2, 0, rnd.uniform(0, math.pi)))
    if mode == "night":
        W.sky(0, 0, strength=0.9, sun=False, night=True, stars=True)
        bpy.ops.object.light_add(type="SUN")
        m = bpy.context.object
        m.data.energy = 0.35
        m.data.color = (0.55, 0.66, 1.0)
        m.data.angle = math.radians(1.5)
        m.rotation_euler = (math.radians(40), 0, math.radians(-30))
        bpy.context.scene.view_settings.exposure = 0.6
    else:
        # cool early morning, sun low through the trees
        W.sky(6, 160, strength=0.6, sun=True, sun_energy=3.0, sun_angle=2.0, sun_color=(1.0, 0.8, 0.6),
              air=1.6, dust=6.0)
        bpy.context.scene.view_settings.exposure = -0.1


# ------------------------------------------------------------------- shots
def shot_h1(total):
    """1026: a blacksmith walks home through a dark forest at night, a torch in his hand."""
    forest("night")
    smith = cast.build("SMITH", expr=dict(mouth="neutral", brows="soft"))
    torch, flame, lamp = torch_prop(smith)
    cam = W.camera((3, -40, 5.5), (0, 0, 4.5), lens=30, fstop=4.0)
    W.freeze_static([smith["root"], torch])
    speed = 2.6
    y0 = 40.0

    def update(t):
        u = t / max(total, 0.1)
        y = y0 - speed * t
        anim.place(smith, -0.6, y, 0.0)
        anim.walk_pose(smith, speed * t)
        smith["arm_r"].rotation_euler = (-0.9, 0, -0.08)
        torch.rotation_euler = (0.9, 0, 0)
        f = 1 + 0.12 * math.sin(t * 23) + 0.08 * math.sin(t * 37 + 1)
        flame.scale = (0.8 * f, 0.8 * f, 1.5 * (2 - f))
        lamp.data.energy = 900 * f
        smith["head"].rotation_euler = (0.0, 0, 0.35 * math.sin(t * 0.6))
        # camera walks backward ahead of him, slowly coming round to his side
        W.aim(cam, (lerp(4.0, 6.5, smooth(u)), y - lerp(17, 13, smooth(u)), lerp(6.0, 5.2, u)), (-0.6, y + 0.5, 4.5))
    return update


def shot_c1(total):
    """He stops: ahead of him on the track a white light opens and grows until it fills everything."""
    forest("night", clear_x=22.0, bushes=False)
    smith = cast.build("SMITH", expr=dict(mouth="neutral", brows="neutral"))
    torch, flame, lamp = torch_prop(smith)
    glow = W.sphere("glow", 1.0, (0.0, 4.0, 4.5), W.mat_emit((255, 255, 255), 60.0), 3)
    glight = W.point((0.0, 4.0, 4.5), 10, (0.92, 0.96, 1.0), 1.0)
    cam = W.camera((17, 4, 5.2), (-0.6, 10, 4.6), lens=28, fstop=5.0)
    W.freeze_static([smith["root"], torch, glow])
    st = {}
    speed = 2.6
    t_stop = 0.25 * total
    stop_y = 12.0
    start_y = stop_y + speed * t_stop
    ex0 = bpy.context.scene.view_settings.exposure

    def update(t):
        u = t / max(total, 0.1)
        y = max(stop_y, start_y - speed * t)
        anim.place(smith, -0.6, y, 0.0)
        if t < t_stop:
            anim.walk_pose(smith, speed * t)
        else:
            anim.stand_pose(smith, t)
            # he leans back from the light
            smith["torso"].rotation_euler = (-0.1 * smooth((t - t_stop) / 0.6), 0, 0)
        smith["arm_r"].rotation_euler = (-0.9, 0, -0.08)
        torch.rotation_euler = (0.9, 0, 0)
        f = 1 + 0.12 * math.sin(t * 23) + 0.08 * math.sin(t * 37 + 1)
        flame.scale = (0.8 * f, 0.8 * f, 1.5 * (2 - f))
        lamp.data.energy = 900 * f
        # left hand comes up as the light grows (kept below his face)
        smith["arm_l"].rotation_euler = (lerp(0.0, -1.3, smooth((t - t_stop) / 0.8)), 0, 0.2)
        smith["head"].rotation_euler = (lerp(0.0, -0.12, smooth((t - t_stop) / 1.0)), 0, 0)
        expr_at(smith, "SMITH", t, [(0, dict(mouth="neutral", brows="neutral")),
                                    (t_stop + 0.2, dict(mouth="open", brows="raised"))], st)
        # the light: a point that opens in front of him and swells, then whites out the frame
        g = smooth((t - t_stop * 0.6) / (total - t_stop * 0.6))
        r = lerp(0.05, 9.0, g ** 2.2)
        glow.scale = (r, r, r)
        glow.location = (-1.0, stop_y - 6.0 - r * 0.9, 4.5)
        glight.location = glow.location
        glight.data.energy = lerp(0, 60000, g ** 2)
        bpy.context.scene.view_settings.exposure = ex0 + 7.0 * smooth((u - 0.78) / 0.22)
        W.aim(cam, (lerp(18, 15, smooth(u)), lerp(6, 3, smooth(u)), lerp(5.2, 5.6, u)), (-0.6, lerp(y, stop_y - 2.5, smooth(u)), 4.6))
    return update


def city_day():
    street("dusk", seed=4, lamp_ys=[(30, 60), (110, None)])
    W.sky(38, 200, strength=0.8, sun=True, sun_energy=4.4, sun_angle=1.5)
    bpy.context.scene.view_settings.exposure = -0.5


def shot_c2(total):
    """2026, morning. He wakes on a city sidewalk, gets up, stares: an aeroplane crosses the sky, a car
    goes by with no horse, a woman walks past talking to a phone."""
    city_day()
    smith = cast.build("SMITH", expr=dict(mouth="open", brows="raised"))
    woman = cast.build("PASSER_1", expr=dict(mouth="open", brows="neutral"))
    ph = phone("phone", woman)
    car = W.car("car1", (176, 34, 40), lights=False)
    plane = aeroplane("plane")
    cam = W.camera((12, -14, 5.5), (12, 20, 6), lens=28, fstop=6.0)
    W.freeze_static([smith["root"], woman["root"], car, plane])
    st = {}
    t_up = 0.2 * total
    pos = (14.6, 0.0)
    face = yaw_to(-0.7, -1)

    def update(t):
        u = t / max(total, 0.1)
        anim.place(smith, pos[0], pos[1], face)
        k = smooth((t - t_up) / 1.1)
        sc = smith["scale"]
        if k <= 0:
            anim.sit_pose(smith, -0.1, t)
            smith["arm_l"].rotation_euler = (0.25, 0, 0.3)
            smith["arm_r"].rotation_euler = (0.25, 0, -0.3)
        else:
            anim.stand_pose(smith, t)
            smith["hip"].location = (0, 0, lerp(0.4 * sc, 2.0 * sc, k))
            smith["leg_l"].rotation_euler = (lerp(-math.pi / 2 + 0.05, 0, k), 0, 0)
            smith["leg_r"].rotation_euler = (lerp(-math.pi / 2 + 0.05, 0, k), 0, 0)
            smith["torso"].rotation_euler = (0.35 * math.sin(k * math.pi), 0, 0)
        # looks up at the plane, then at the car, then at the woman
        look_up = smooth((u - 0.32) / 0.12) * (1 - smooth((u - 0.6) / 0.1))
        look_car = smooth((u - 0.6) / 0.1) * (1 - smooth((u - 0.8) / 0.1))
        smith["head"].rotation_euler = (lerp(0.0, -0.45, look_up), 0, lerp(0.0, -0.5, look_car) + 0.35 * smooth((u - 0.8) / 0.1))
        expr_at(smith, "SMITH", t, [(0, dict(mouth="neutral", brows="sad")), (t_up, dict(mouth="open", brows="raised"))], st)
        # aeroplane: high in the sky far up the street, crossing from left to right
        plane.location = (lerp(-150, 150, u), 520, 230)
        plane.rotation_euler = (0, 0, 0)
        # one car on the far lane coming toward the camera (never between the camera and him)
        cy = 230 - 28.0 * t
        car.location = (-4.5, cy, -0.5)
        car.rotation_euler = (0, 0, -math.pi / 2)
        # the woman on the far sidewalk walks up the street, phone held up in front of her, talking
        anim.walk_path(woman, [(-15.0, -30.0), (-15.0, 400.0)], 3.0, t, -4.0, arms=False)
        woman["arm_r"].rotation_euler = (-1.45, 0, -0.18)
        woman["arm_l"].rotation_euler = (0.1 * math.sin(t * 3), 0, 0.05)
        woman["head"].rotation_euler = (0.05, 0, 0)
        anim.talk(woman, t, 1.2)
        W.aim(cam, (lerp(11.0, 10.0, u), lerp(-15, -12, smooth(u)), lerp(5.2, 5.6, u)), (lerp(13.0, 11.0, u), 20, lerp(5.0, 7.0, u)))
    return update


def shot_c3(total):
    """An office lobby. The steel doors of a lift slide open on a bright box; he jumps back from it."""
    W.sky(30, 120, strength=0.4, sun=False)
    bpy.context.scene.view_settings.exposure = 0.2
    W.box("floor", (60, 60, 1.0), (0, 0, -0.5), W.mat_paving((206, 200, 190), 1.4))
    wallm = W.mat_plaster((222, 218, 210))
    W.box("ceil", (60, 60, 1.0), (0, 0, 12.5), W.mat_plaster((236, 236, 234)))
    # back wall with the lift opening (x -2.6..2.6, z 0..8)
    W.box("wall_l", (25, 1.0, 12), (-15.1, 8, 6), wallm)
    W.box("wall_r", (25, 1.0, 12), (15.1, 8, 6), wallm)
    W.box("wall_t", (5.2, 1.0, 4), (0, 8, 10), wallm)
    W.box("wall_side", (1.0, 40, 12), (-20, -10, 6), wallm)
    steel = W.mat_metal((176, 178, 182), 0.22)
    W.box("lift_frame_t", (6.4, 1.3, 0.6), (0, 7.5, 8.2), steel, 0.04)
    for sx in (-1, 1):
        W.box(f"lift_frame{sx}", (0.6, 1.3, 8.4), (sx * 2.9, 7.5, 4.1), steel, 0.04)
    W.box("lift_btn", (0.5, 0.2, 0.9), (4.0, 7.45, 4.4), steel, 0.04)
    W.box("lift_btn_l", (0.24, 0.1, 0.24), (4.0, 7.35, 4.6), W.mat_emit((255, 200, 120), 6.0))
    # cab behind the doors: brushed walls, a bright ceiling
    W.box("cab_floor", (5.4, 6, 0.3), (0, 11.5, 0.1), W.mat_paving((120, 118, 114), 0.8))
    W.box("cab_back", (5.4, 0.4, 9), (0, 14.4, 4.5), steel)
    for sx in (-1, 1):
        W.box(f"cab_side{sx}", (0.4, 6, 9), (sx * 2.8, 11.5, 4.5), steel)
    W.box("cab_ceil", (5.4, 6, 0.3), (0, 11.5, 8.6), W.mat_emit((255, 252, 246), 8.0))
    W.area((0, 11.5, 8.2), (0, 0, 0), 900, 4.5, (1.0, 0.98, 0.94))
    door_l = W.box("door_l", (2.6, 0.3, 8.0), (-1.3, 8.0, 4.0), steel, 0.02)
    door_r = W.box("door_r", (2.6, 0.3, 8.0), (1.3, 8.0, 4.0), steel, 0.02)
    # lobby: a plant by the far wall, a bench, ceiling panels
    W.cyl("pot", 1.2, 2.2, (-12, 5.5, 1.1), cast.mat_plastic((60, 60, 64), rough=0.5), 20)
    for i in range(5):
        W.sphere(f"plant{i}", 1.3, (-12 + math.cos(i) * 0.6, 5.5 + math.sin(i) * 0.6, 3.2 + i * 0.5), W.mat_leaves((60, 100, 44)), 2)
    for x, y in ((-8, -4), (8, -4), (-8, 4), (8, 4)):
        W.box(f"panel{x}{y}", (5, 2.4, 0.1), (x, y, 11.95), W.mat_emit((255, 252, 246), 5.0))
    W.area((0, -8, 11.5), (0, 0, 0), 2400, 18, (1.0, 0.97, 0.92))
    W.area((10, -20, 8), (math.radians(70), 0, math.radians(30)), 900, 10, (0.95, 0.97, 1.0))
    smith = cast.build("SMITH", expr=dict(mouth="neutral", brows="neutral"))
    cam = W.camera((8, -18, 6.5), (-2, 3, 4.4), lens=30, fstop=5.0)
    W.freeze_static([smith["root"], door_l, door_r])
    st = {}
    t_open = 0.3 * total
    p0 = (-4.0, 2.4)
    p1 = (-6.8, 0.8)
    face = yaw_to(1, -0.25)

    def update(t):
        u = t / max(total, 0.1)
        o = smooth((t - t_open) / 1.2)
        door_l.location = (-1.3 - 2.5 * o, 8.0, 4.0)
        door_r.location = (1.3 + 2.5 * o, 8.0, 4.0)
        k = smooth((t - t_open - 0.25) / 0.6)
        x, y = lerp(p0[0], p1[0], k), lerp(p0[1], p1[1], k)
        anim.place(smith, x, y, face)
        if 0 < k < 1:
            anim.walk_pose(smith, -2.6 * k, arms=False)
        else:
            anim.stand_pose(smith, t)
        smith["arm_l"].rotation_euler = (lerp(0.0, -1.1, k), 0, 0.25)
        smith["arm_r"].rotation_euler = (lerp(0.0, -0.9, k), 0, -0.25)
        smith["torso"].rotation_euler = (lerp(0.0, -0.12, k), 0, 0)
        smith["head"].rotation_euler = (0.0, 0, lerp(0.75, 0.55, k) * (1 - 0.4 * smooth((u - 0.8) / 0.2)))
        expr_at(smith, "SMITH", t, [(0, dict(mouth="neutral", brows="neutral")),
                                    (t_open + 0.2, dict(mouth="open", brows="raised")),
                                    (t_open + 1.6, dict(mouth="frown", brows="angry"))], st)
        W.aim(cam, (lerp(8, 6, u), lerp(-18, -15, smooth(u)), lerp(6.5, 6.0, u)), (lerp(-2.0, -3.0, u), 3.0, 4.4))
    return update


def shot_c4(total):
    """A library. The professor sits beside him with a picture book; he follows her finger, learning."""
    W.sky(30, 140, strength=0.5, sun=True, sun_energy=3.0, sun_angle=3.0)
    bpy.context.scene.view_settings.exposure = 0.0
    W.box("floor", (60, 50, 1.0), (0, 0, -0.5), W.mat_wood((150, 110, 74)))
    wallm = W.mat_plaster((214, 204, 186))
    W.box("back", (60, 1.0, 14), (0, 12, 7), wallm)
    W.box("side_l", (1.0, 40, 14), (-22, -6, 7), wallm)
    # bookshelves along the back wall: rows of spines in a handful of colours
    wood = W.mat_wood((110, 74, 46), planks=False)
    rnd = random.Random(4)
    spines = [cast.mat_plastic(c, rough=0.6, coat=0) for c in
              ((120, 40, 36), (40, 70, 110), (60, 96, 60), (180, 150, 90), (90, 60, 40), (150, 140, 128))]
    for sx in (-14, 0, 14):
        W.box(f"shelf_frame{sx}", (12, 1.8, 12.5), (sx, 11.0, 6.25), wood, 0.03)
        for row in range(5):
            z = 1.0 + row * 2.4
            W.box(f"shelf{sx}_{row}", (11.4, 1.9, 0.2), (sx, 10.2, z), wood)
            x = sx - 5.4
            while x < sx + 5.2:
                w = rnd.uniform(0.25, 0.5)
                h = rnd.uniform(1.4, 2.0)
                W.box(f"bk{sx}_{row}_{x:.2f}", (w, 1.3, h), (x + w / 2, 10.3, z + 0.1 + h / 2), rnd.choice(spines))
                x += w + 0.03
    # window light from the right
    W.area((24, -2, 9), (0, math.radians(-80), 0), 3500, 14, (1.0, 0.92, 0.8))
    W.area((-6, -24, 9), (math.radians(75), 0, math.radians(-10)), 1400, 14, (0.9, 0.94, 1.0))
    # the table and two chairs on its far side
    desk = W.mat_wood((126, 86, 54), planks=True)
    W.box("table", (12, 5, 0.35), (0, 1.0, 3.4), desk, 0.04)
    for lx in (-5.5, 5.5):
        for ly in (-1.2, 3.2):
            W.box(f"tleg{lx}{ly}", (0.4, 0.4, 3.3), (lx, ly, 1.65), desk, 0.03)
    chair(-2.2, 3.0, math.pi, "ch_prof")
    chair(2.2, 3.0, math.pi, "ch_smith")
    # open picture book between them, a stack of books, a lamp
    bk = W.plane("book", 3.4, 2.2, (0.0, 0.6, 3.6), cast.mat_decal(book_png()), rot=(0.0, 0, 0.0))
    W.box("book_cover", (3.6, 2.4, 0.1), (0.0, 0.6, 3.56), cast.mat_plastic((120, 40, 36), rough=0.5), 0.02)
    for i in range(2):
        W.box(f"stack{i}", (2.2, 1.6, 0.4), (6.6, 0.6, 3.8 + i * 0.42), spines[i], 0.03, rot=(0, 0, 0.1 * i))
    prof = cast.build("PROF", expr=dict(mouth="smile", brows="soft"))
    smith = cast.build("SMITH_NOW", expr=dict(mouth="neutral", brows="neutral"))
    cam = W.camera((-2, -18, 6.6), (0, 2, 5.0), lens=34, fstop=4.0)
    W.freeze_static([prof["root"], smith["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(prof, -2.2, 3.4, 0.0)
        anim.sit_pose(prof, 1.95, t)
        anim.place(smith, 2.2, 3.4, 0.0)
        anim.sit_pose(smith, 1.95, t)
        # she points at the pictures; he leans in, looks, then looks up at her and nods
        point = 0.5 + 0.5 * math.sin(t * 1.1)
        prof["arm_l"].rotation_euler = (-1.35 - 0.1 * point, 0, -0.45)
        prof["arm_r"].rotation_euler = (-1.1, 0, -0.05)
        prof["head"].rotation_euler = (0.16, 0, lerp(0.0, -0.35, smooth((u - 0.55) / 0.15)))
        say(prof, t, 0.05 * total, 0.5 * total, 0.6)
        smith["arm_l"].rotation_euler = (-1.1, 0, 0.05)
        smith["arm_r"].rotation_euler = (-1.1, 0, -0.05)
        smith["torso"].rotation_euler = (lerp(0.25, 0.05, smooth((u - 0.55) / 0.15)), 0, 0)
        nod = 0.15 * math.sin(max(0.0, t - 0.75 * total) * 5) * smooth((u - 0.75) / 0.05) * (1 - smooth((u - 0.92) / 0.06))
        smith["head"].rotation_euler = (lerp(0.2, 0.02, smooth((u - 0.55) / 0.15)) + nod, 0,
                                        lerp(0.3, 0.45, smooth((u - 0.55) / 0.15)))
        say(smith, t, 0.6 * total, 0.72 * total, 0.5)
        expr_at(smith, "SMITH_NOW", t, [(0, dict(mouth="neutral", brows="neutral")),
                                        (0.55 * total, dict(mouth="smile", brows="soft"))], st)
        W.aim(cam, (lerp(-2.5, 1.0, u), lerp(-18, -15.5, smooth(u)), lerp(6.8, 6.4, u)), (0.0, 2.4, lerp(5.2, 5.4, u)))
    return update


def shot_c5(total):
    """Night. Alone by the window of a small flat, he holds a charcoal sketch of his wife and children."""
    W.sky(0, 0, strength=0.5, sun=False, night=True, stars=False)
    bpy.context.scene.view_settings.exposure = 0.7
    wallm = W.mat_plaster((150, 158, 170))
    W.box("floor", (50, 40, 1.0), (0, 0, -0.5), W.mat_wood((112, 82, 58)))
    wall_with_window(8.0, -25, 25, 13, -5, 7, 2.5, 11.5, wallm, name="win")
    W.box("ceil", (50, 40, 1.0), (0, 0, 13.5), wallm)
    W.box("side", (1.0, 40, 13), (-18, -10, 6.5), wallm)
    # night city outside the window
    rnd = random.Random(12)
    for i in range(7):
        x = -90 + i * 28 + rnd.uniform(-4, 4)
        W.building(x, x + 22, 70 + rnd.uniform(0, 50), 30, int(rnd.uniform(5, 14)), W.mat_plaster((80, 86, 98)),
                   night=True, seed=500 + i, floor_h=10, win_w=2.4, gap=1.6, lit_ratio=0.35)
    W.box("street_far", (400, 300, 1.0), (0, 200, -40), W.mat_asphalt())
    # a small lamp on a side table: warm key light; cool spill from the window
    W.box("side_table", (3, 3, 3.6), (-9, 3, 1.8), W.mat_wood((90, 62, 40), planks=False), 0.05)
    W.cyl("lamp_base", 0.4, 2.2, (-9, 3, 4.7), W.mat_metal((40, 40, 42)), 12)
    W.cyl("lamp_shade", 1.1, 1.4, (-9, 3, 6.3), W.mat_emit((255, 214, 160), 4.0), 20)
    W.point((-9, 3, 6.0), 1600, (1.0, 0.74, 0.48), 0.8)
    W.area((1, 12, 8), (math.radians(-90), 0, 0), 600, 10, (0.6, 0.72, 1.0))
    W.area((-4, -14, 8), (math.radians(72), 0, math.radians(-14)), 2600, 10, (1.0, 0.85, 0.7))
    smith = cast.build("SMITH_NOW", expr=dict(mouth="flat", brows="sad"))
    sk = W.plane("sketch", 2.4, 1.8, (0, 0, 0), cast.mat_decal(sketch_png()), rot=(0, 0, 0))
    sk.parent = smith["torso"]
    sk.location = (0, -1.55, 0.9)
    cam = W.camera((-5, -16, 6.4), (1, 4, 4.6), lens=34, fstop=3.5)
    W.freeze_static([smith["root"], sk])
    st = {}
    yaw = yaw_to(0.75, -1)

    def update(t):
        u = t / max(total, 0.1)
        anim.place(smith, 1.0, 4.4, yaw)
        anim.stand_pose(smith, t)
        smith["arm_l"].rotation_euler = (-0.95, 0, 0.1)
        smith["arm_r"].rotation_euler = (-0.95, 0, -0.1)
        sk.rotation_euler = (0.95, 0, 0)
        # looks out at the city lights, then down at the sketch
        down = smooth((u - 0.35) / 0.2)
        smith["head"].rotation_euler = (lerp(-0.05, 0.42, down), 0, lerp(1.0, 0.0, down))
        expr_at(smith, "SMITH_NOW", t, [(0, dict(mouth="flat", brows="sad")),
                                        (0.6 * total, dict(mouth="frown", brows="sad"))], st)
        W.aim(cam, (lerp(-5.5, -3.5, u), lerp(-16, -13, smooth(u)), lerp(6.6, 6.2, u)), (1.0, 4.4, lerp(4.8, 4.5, u)))
    return update


def shot_c6(total):
    """Dawn, months later. He searches the woods where he vanished: stops at a tree, touches it, looks around."""
    forest("dawn", seed=3)
    smith = cast.build("SMITH_NOW", expr=dict(mouth="flat", brows="sad"))
    cam = W.camera((6, -30, 5.5), (0, 0, 4.4), lens=30, fstop=4.5)
    tree_xy = (-10.4, 8.0)
    W.tree(tree_xy[0], tree_xy[1], h=30, r=8, seed=999, col=(54, 84, 38))
    W.freeze_static([smith["root"]])
    st = {}
    route = [(1.0, 34.0), (-0.5, 14.0), (-7.4, 8.4)]
    sp = 2.8
    L = math.dist(route[0], route[1]) + math.dist(route[1], route[2])
    t_there = 0.15 * total + L / sp
    face = yaw_to(-1, 0.1)

    def update(t):
        u = t / max(total, 0.1)
        moving = anim.walk_path(smith, route, sp, t, 0.15 * total, face_end=face)
        if t > t_there:
            k = smooth((t - t_there) / 0.6) * (1 - smooth((t - t_there - 2.4) / 0.6))
            smith["arm_r"].rotation_euler = (lerp(0, -1.45, k), 0, -0.05)
            smith["head"].rotation_euler = (lerp(0, -0.2, k), 0, lerp(0, -0.9, smooth((t - t_there - 2.4) / 0.8)))
        else:
            smith["head"].rotation_euler = (0.0, 0, 0.45 * math.sin(t * 0.8))
        expr_at(smith, "SMITH_NOW", t, [(0, dict(mouth="flat", brows="sad")),
                                        (t_there + 2.6, dict(mouth="frown", brows="sad"))], st)
        sx, sy = smith["root"].location.x, smith["root"].location.y
        W.aim(cam, (lerp(6, 3, u), sy - lerp(22, 16, smooth(u)), lerp(5.6, 5.0, u)), (sx - 1.2, sy + 1, 4.6))
    return update


def shot_c7(total):
    """On a hilltop where his village once stood: below them, a city of glass towers."""
    W.sky(24, 20, strength=0.8, sun=True, sun_energy=4.2, sun_angle=1.5, air=1.4, dust=2.0)
    bpy.context.scene.view_settings.exposure = -0.4
    W.box("hill", (400, 120, 1.0), (0, -40, -0.5), W.mat_grass())
    # the hill drops away past y=20 toward the city on the plain far below
    W.box("slope", (400, 60, 1.0), (0, 46, -14), W.mat_grass(), rot=(math.radians(-28), 0, 0))
    W.box("plain", (1400, 1200, 1.0), (0, 600, -30), W.mat_grass())
    rnd = random.Random(21)
    mats = [mat_curtain((60, 90, 120)), mat_curtain((90, 110, 128)), mat_curtain((70, 96, 104), frame=(180, 186, 190))]
    i = 0
    for yb in (300, 360, 430, 520):
        x = -300 + rnd.uniform(-10, 10)
        while x < 300:
            w = rnd.uniform(16, 30)
            h = rnd.uniform(60, 190) * (1.35 if abs(x) < 100 else 0.8)
            tower(f"twr{i}", x + w / 2, yb + rnd.uniform(-12, 12), w, w * rnd.uniform(0.7, 1.0), h, rnd.choice(mats), z0=-30)
            x += w + rnd.uniform(8, 20)
            i += 1
    W.tree(-24, -6, h=24, r=8, seed=81)
    W.tree(30, 2, h=26, r=9, seed=82)
    prof = cast.build("PROF", expr=dict(mouth="flat", brows="sad"))
    smith = cast.build("SMITH_NOW", expr=dict(mouth="neutral", brows="neutral"))
    cam = W.camera((1, -20, 7.5), (0, 60, 0), lens=30, fstop=8.0)
    W.freeze_static([prof["root"], smith["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(smith, 1.6, 12.0, yaw_to(0, 1))
        anim.stand_pose(smith, t)
        anim.place(prof, -2.6, 11.0, yaw_to(0.3, 1) if u < 0.6 else lerp(yaw_to(0.3, 1), yaw_to(1, 0.2), smooth((u - 0.6) / 0.15)))
        anim.stand_pose(prof, t)
        smith["head"].rotation_euler = (lerp(0.08, 0.18, smooth((u - 0.7) / 0.2)), 0, 0)
        prof["head"].rotation_euler = (0.1, 0, 0)
        expr_at(smith, "SMITH_NOW", t, [(0, dict(mouth="open", brows="raised")),
                                        (0.62 * total, dict(mouth="frown", brows="sad"))], st)
        # camera: behind them looking at the city, then round to the side so we see his face
        a = lerp(-math.pi / 2, math.pi / 2 - 0.25, smooth((u - 0.35) / 0.55))
        r = lerp(30, 15, smooth((u - 0.35) / 0.55))
        cx, cy = -0.5 + r * math.cos(a), 11.5 + r * math.sin(a)
        k = smooth((u - 0.35) / 0.55)
        look = (-0.5, 11.5, lerp(3.0, 4.6, k))
        W.aim(cam, (cx, cy, lerp(9.0, 6.0, smooth(u))), look)
    return update


def museum_set():
    W.sky(30, 120, strength=0.3, sun=False)
    bpy.context.scene.view_settings.exposure = 0.1
    W.box("floor", (80, 60, 1.0), (0, 0, -0.5), W.mat_paint((196, 190, 180), 0.18))
    wallm = W.mat_plaster((232, 228, 220))
    W.box("back", (80, 1.0, 16), (0, 16, 8), wallm)
    W.box("side_l", (1.0, 60, 16), (-30, 0, 8), wallm)
    W.box("side_r", (1.0, 60, 16), (30, 0, 8), wallm)
    W.box("ceil", (80, 60, 1.0), (0, 0, 16.5), W.mat_plaster((240, 240, 238)))
    # framed maps on the back wall with their own spots
    for i, x in enumerate((-18, 18)):
        W.box(f"frame{i}", (9.4, 0.3, 6.6), (x, 15.4, 8.0), W.mat_wood((70, 50, 34), planks=False), 0.05)
        W.plane(f"map{i}", 8.6, 5.8, (x, 15.2, 8.0), cast.mat_decal(painting_png()), rot=(math.pi / 2, 0, 0))
        W.spot((x, 8, 15.5), (math.radians(40), 0, 0), 900, (1.0, 0.92, 0.8), 40, 0.6)
    # the display case on its plinth
    plinth = W.mat_plaster((244, 242, 238))
    W.box("plinth", (5.0, 3.0, 2.8), (2.0, 0.0, 1.4), plinth, 0.03)
    glass = W.mat_glass((238, 244, 246), 0.02)
    gz, gh = 2.8, 1.5
    W.box("case_top", (5.0, 3.0, 0.06), (2.0, 0.0, gz + gh), glass)
    for sy in (-1, 1):
        W.box(f"case_f{sy}", (5.0, 0.06, gh), (2.0, sy * 1.5, gz + gh / 2), glass)
    for sx in (-1, 1):
        W.box(f"case_s{sx}", (0.06, 3.0, gh), (2.0 + sx * 2.5, 0.0, gz + gh / 2), glass)
    W.box("case_bed", (4.8, 2.8, 0.12), (2.0, 0.0, gz + 0.06), cast.mat_plastic((40, 40, 44), rough=0.8, coat=0))
    rust = cast.mat_plastic((92, 56, 40), rough=0.85, coat=0)
    clay = cast.mat_plastic((166, 104, 70), rough=0.9, coat=0)
    pendant("pendant", (2.3, -0.2, gz + 0.5), rust, 0.75, rot=(0, 0, 0.15))
    W.cyl("pot", 0.45, 0.9, (0.6, 0.4, gz + 0.57), clay, 14)
    W.box("blade", (1.6, 0.2, 0.05), (3.6, 0.3, gz + 0.16), rust, 0.02, rot=(0, 0, -0.3))
    for i in range(3):
        W.cyl(f"coin{i}", 0.16, 0.04, (1.2 + i * 0.35, -0.6, gz + 0.14), cast.mat_plastic((150, 120, 70), rough=0.6), 12)
    W.box("label", (1.2, 0.05, 0.6), (2.0, -1.56, 1.9), cast.mat_plastic((30, 30, 32), rough=0.6), 0.01)
    W.spot((2.0, -3.0, 15.5), (math.radians(12), 0, 0), 1400, (1.0, 0.94, 0.84), 30, 0.7)
    W.area((0, -10, 15), (0, 0, 0), 2200, 24, (1.0, 0.97, 0.92))
    W.area((-12, -26, 9), (math.radians(75), 0, math.radians(-25)), 900, 12, (0.95, 0.97, 1.0))
    return gz, gh


def shot_c8(total):
    """A quiet museum hall. He walks past the cases, then stops dead in front of one."""
    museum_set()
    smith = cast.build("SMITH_NOW", expr=dict(mouth="neutral", brows="neutral"))
    prof = cast.build("PROF", expr=dict(mouth="neutral", brows="soft"))
    visitor = cast.build("PASSER_3", expr=dict(mouth="neutral"))
    cam = W.camera((-10, -22, 7.5), (0, 2, 4.4), lens=30, fstop=5.6)
    W.freeze_static([smith["root"], prof["root"], visitor["root"]])
    st = {}
    sp = 2.6
    route = [(-22.0, 3.4), (2.0, 3.4)]
    t_stop = 0.1 * total + math.dist(*route) / sp
    face = yaw_to(0, -1)

    def update(t):
        u = t / max(total, 0.1)
        anim.walk_path(smith, route, sp, t, 0.1 * total, face_end=None)
        if t > t_stop:
            k = smooth((t - t_stop) / 0.5)
            anim.place(smith, route[1][0], route[1][1], lerp(yaw_to(1, 0), face, k))
            anim.stand_pose(smith, t)
            smith["head"].rotation_euler = (lerp(0.0, 0.35, k), 0, 0)
        else:
            smith["head"].rotation_euler = (0.0, 0, -0.35 if u > 0.4 else 0.0)
        expr_at(smith, "SMITH_NOW", t, [(0, dict(mouth="neutral", brows="neutral")),
                                        (t_stop + 0.3, dict(mouth="open", brows="raised"))], st)
        # she follows a few steps behind and stops beside him
        anim.walk_path(prof, [(-27.0, 4.6), (-2.2, 4.6)], sp, t, 0.1 * total + 0.6, face_end=yaw_to(1, -0.4))
        # one visitor at the far wall, studying a map, drifting along it
        anim.place(visitor, 19.0, 11.6, yaw_to(0, 1))
        anim.stand_pose(visitor, t)
        visitor["head"].rotation_euler = (-0.1, 0, 0.25 * math.sin(t * 0.4))
        sx = smith["root"].location.x
        W.aim(cam, (lerp(-14, -6, smooth(u)), lerp(-22, -19, smooth(u)), lerp(7.5, 7.0, u)), (lerp(sx, 1.0, smooth((u - 0.7) / 0.3)), 2.0, 4.4))
    return update


def shot_f1(total):
    """Flashback, 1026: firelight in his smithy. He hammers a little iron horse; his son watches, grinning."""
    W.sky(0, 0, strength=0.4, sun=False, night=True, stars=False)
    bpy.context.scene.view_settings.exposure = 1.1
    W.box("floor", (60, 50, 1.0), (0, 0, -0.5), mat_dirt())
    stone = W.mat_plaster((120, 112, 100))
    W.box("back", (60, 1.0, 14), (0, 10, 7), stone)
    W.box("side", (1.0, 40, 14), (-18, -5, 7), stone)
    beams = W.mat_wood((80, 56, 36), planks=False)
    for x in (-12, -4, 4, 12):
        W.box(f"post{x}", (0.9, 0.9, 13), (x, 9.0, 6.5), beams)
    W.box("lintel", (60, 1.0, 1.0), (0, 9.0, 12.5), beams)
    # the forge: a stone hearth with glowing coals, flickering light
    W.box("hearth", (6, 4, 3.2), (-9, 6.0, 1.6), W.mat_plaster((92, 84, 76)), 0.1)
    coals = W.box("coals", (4.6, 2.8, 0.5), (-9, 6.0, 3.3), W.mat_emit((255, 110, 30), 12.0), 0.1)
    W.box("hood", (6.4, 4.4, 3.0), (-9, 6.4, 10.0), W.mat_plaster((70, 64, 58)), 0.1)
    fire = W.point((-9, 5.6, 4.6), 2600, (1.0, 0.5, 0.18), 1.2)
    W.area((6, -18, 9), (math.radians(70), 0, math.radians(20)), 1400, 12, (1.0, 0.72, 0.48))
    # tools on the wall, a water tub, the anvil on its stump
    iron = W.mat_metal((44, 44, 48), 0.4)
    for i in range(4):
        W.box(f"tool{i}", (0.2, 0.2, 3.0), (2 + i * 1.2, 9.4, 7.5), iron, 0.02, rot=(0, 0.1 * (i - 1.5), 0))
    W.cyl("tub", 1.6, 2.2, (8, 6, 1.1), W.mat_wood((96, 66, 42)), 20)
    W.cyl("stump", 1.3, 2.4, (-1.5, -0.5, 1.2), W.mat_bark(), 16)
    W.box("anvil", (2.6, 1.2, 0.8), (-1.5, -0.5, 2.8), iron, 0.08)
    W.box("anvil_horn", (1.2, 0.6, 0.5), (-3.2, -0.5, 2.95), iron, 0.1)
    hot = cast.mat_plastic((255, 120, 40), rough=0.5, coat=0)
    hot_m = bpy.data.materials.new("hot_iron")
    b = hot_m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.2, 0.06, 0.02, 1)
    b.inputs["Emission Color"].default_value = (1.0, 0.32, 0.06, 1)
    b.inputs["Emission Strength"].default_value = 6.0
    pend = pendant("pendant", (-1.4, -0.5, 3.42), hot_m, 0.8, rot=(math.pi / 2, 0, 0.1))
    del hot
    smith = cast.build("SMITH", expr=dict(mouth="smile", brows="soft"))
    son = cast.build("SON", expr=dict(mouth="big_smile", brows="raised"))
    hammer = hammer_prop(smith)
    cam = W.camera((2, -19, 5.4), (-2, 0, 3.6), lens=30, fstop=4.0)
    W.freeze_static([smith["root"], son["root"], coals, pend])
    st = {}
    t_stop = 0.62 * total

    def update(t):
        u = t / max(total, 0.1)
        anim.place(smith, 0.0, 3.0, 0.0)
        anim.stand_pose(smith, t)
        if t < t_stop:
            ph = (t * 1.6) % 1.0
            th = lerp(2.5, 1.37, smooth(ph / 0.35)) if ph < 0.35 else lerp(1.37, 2.5, smooth((ph - 0.35) / 0.65))
        else:
            th = lerp(2.0, 0.6, smooth((t - t_stop) / 0.6))
        smith["arm_r"].rotation_euler = (-th, 0, 0.0)
        smith["arm_l"].rotation_euler = (-0.7, 0, 0.1)
        smith["torso"].rotation_euler = (0.12, 0, 0)
        look_son = smooth((t - t_stop - 0.2) / 0.6)
        smith["head"].rotation_euler = (lerp(0.4, 0.05, look_son), 0, lerp(0.0, -0.75, look_son))
        expr_at(smith, "SMITH", t, [(0, dict(mouth="flat", brows="neutral")),
                                    (t_stop + 0.5, dict(mouth="big_smile", brows="soft"))], st)
        g = 1 + 0.15 * math.sin(t * 9) + 0.1 * math.sin(t * 23 + 2)
        fire.data.energy = 2600 * g
        anim.place(son, -5.6, -3.4, yaw_to(1, 0.5))
        anim.stand_pose(son, t)
        son["head"].rotation_euler = (0.15, 0, 0.0 if t < t_stop else 0.35 * smooth((t - t_stop) / 0.6))
        son["arm_l"].rotation_euler = (-0.4, 0, 0.1)
        son["arm_r"].rotation_euler = (-0.4, 0, -0.1)
        hop = max(0.0, math.sin((t - t_stop - 0.6) * 9)) * 0.25 if t_stop + 0.6 < t < t_stop + 1.3 else 0.0
        son["root"].location.z = hop
        W.aim(cam, (lerp(2.5, 0.5, u), lerp(-19, -16, smooth(u)), lerp(5.6, 5.2, u)), (lerp(-1.6, -2.6, u), -0.2, 3.8))
    return update


def _case_shot(total, cam_from, cam_to, look, lens, smith_plan, prof_plan, smith_talk=(), prof_talk=(),
               touch=True, prof_bow=None):
    museum_set()
    smith = cast.build("SMITH_NOW", expr=smith_plan[0][1])
    prof = cast.build("PROF", expr=prof_plan[0][1])
    cam = W.camera(cam_from, look(0), lens=lens, fstop=3.2)
    W.freeze_static([smith["root"], prof["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(smith, 2.0, 3.4, yaw_to(0, -1))
        anim.stand_pose(smith, t)
        k = smooth(u / 0.25) if touch else 1.0
        tremble = 0.025 * math.sin(t * 17) + 0.015 * math.sin(t * 29)
        smith["arm_r"].rotation_euler = (lerp(0.0, -1.42, k) + tremble * k, 0, -0.05)
        smith["torso"].rotation_euler = (0.1 * k, 0, 0)
        smith["head"].rotation_euler = (0.38, 0, 0)
        anim.place(prof, -2.2, 4.6, yaw_to(1, -0.4))
        anim.stand_pose(prof, t)
        prof["head"].rotation_euler = prof_bow(u) if prof_bow else (0.1, 0, 0.1)
        for a, b in smith_talk:
            say(smith, t, a * total, b * total, 0.5)
        for a, b in prof_talk:
            say(prof, t, a * total, b * total, 0.5)
        expr_at(smith, "SMITH_NOW", t, [(p * total, e) for p, e in smith_plan], st)
        expr_at(prof, "PROF", t, [(p * total, e) for p, e in prof_plan], st)
        W.aim(cam, tuple(lerp(a, b, smooth(u)) for a, b in zip(cam_from, cam_to)), look(u))
    return update


def shot_c9(total):
    """At the case: his hand on the glass, shaking. 'Did my boy... grow up?'"""
    return _case_shot(total, (-3.0, -15.0, 6.6), (-1.0, -13.0, 6.2), lambda u: (0.6, 2.8, lerp(4.4, 4.8, u)), 32,
                      smith_plan=[(0, dict(mouth="open", brows="sad")), (0.3, dict(mouth="frown", brows="sad"))],
                      prof_plan=[(0, dict(mouth="flat", brows="sad"))],
                      smith_talk=[(0.5, 0.95)])


def shot_c10(total):
    """The professor lowers her head and answers him gently."""
    return _case_shot(total, (7.5, -11.0, 6.4), (6.0, -9.5, 6.0), lambda u: (lerp(0.2, -1.0, u), 4.0, 4.6), 34,
                      smith_plan=[(0, dict(mouth="frown", brows="sad"))],
                      prof_plan=[(0, dict(mouth="flat", brows="sad")), (0.3, dict(mouth="neutral", brows="sad"))],
                      prof_talk=[(0.35, 0.95)], touch=False,
                      prof_bow=lambda u: (lerp(0.1, 0.4, smooth(u / 0.3)) - 0.15 * smooth((u - 0.35) / 0.1), 0,
                                          lerp(0.0, -0.2, smooth((u - 0.3) / 0.1))))


def shot_c11(total):
    """Dusk at a fork in a dirt road: left into a dark forest, right toward the lit towers of the city.
    He stands between them, looks at one, then the other; the camera rises and pulls back."""
    W.sky(2.5, 140, strength=0.8, sun=True, sun_energy=3.2, sun_angle=1.2, sun_color=(1.0, 0.52, 0.28),
          air=2.0, dust=4.0)
    bpy.context.scene.view_settings.exposure = 0.1
    W.box("ground", (800, 800, 1.0), (0, 200, -0.5), W.mat_grass())
    dirt = mat_dirt()
    W.box("road", (5.0, 30, 0.2), (0, -12, 0.02), dirt)
    FA = 0.36
    for side in (-1, 1):
        L = 300
        W.box(f"fork{side}", (5.0, L, 0.2), (side * math.sin(FA) * L / 2, 3 + math.cos(FA) * L / 2, 0.03), dirt,
              rot=(0, 0, -side * FA))
    rnd = random.Random(31)
    # left road runs into a dark forest: trees close on both sides of it
    dl = (-math.sin(FA), math.cos(FA))
    nl = (dl[1], -dl[0])
    for i in range(60):
        dist = rnd.uniform(34, 260)
        off = rnd.choice((-1, 1)) * rnd.uniform(7, 50)
        x, y = dl[0] * dist + nl[0] * off, 3 + dl[1] * dist + nl[1] * off
        if x > -6 + 0.2 * dist:      # keep the right-hand road and the gap between the roads open
            continue
        W.tree(x, y, h=rnd.uniform(26, 40), r=rnd.uniform(7, 10), seed=900 + i, col=(34, 54, 28))
    # right road leads to the city on the horizon, windows lighting up
    dr = (math.sin(FA), math.cos(FA))
    nr = (dr[1], -dr[0])
    for i in range(10):
        dist = rnd.uniform(300, 360)
        off = -70 + i * 15 + rnd.uniform(-4, 4)
        x, y = dr[0] * dist + nr[0] * off, dr[1] * dist + nr[1] * off
        tower(f"ctw{i}", x, y, 13, 13, rnd.uniform(70, 200), mat_curtain((50, 66, 84), lit=0.45))
    W.street_lamp(5.5, -2.0, h=13, lit=True, d=(-1, 0), energy=500)
    W.box("sign_post", (0.4, 0.4, 6), (-4.0, 2.0, 3), W.mat_wood((96, 70, 46), planks=False))
    W.box("sign_a", (3.2, 0.2, 0.9), (-5.2, 2.0, 5.2), W.mat_wood((140, 104, 66), planks=True), 0.04, rot=(0, 0, 0.35))
    W.box("sign_b", (3.2, 0.2, 0.9), (-2.8, 2.0, 4.2), W.mat_wood((140, 104, 66), planks=True), 0.04, rot=(0, 0, -0.35))
    smith = cast.build("SMITH_NOW", expr=dict(mouth="flat", brows="neutral"))
    cam = W.camera((3, -18, 5.0), (0, 2, 4.4), lens=32, fstop=5.0)
    W.freeze_static([smith["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(smith, 0.0, 1.0, yaw_to(0, -1))
        anim.stand_pose(smith, t)
        # looks toward the forest (his right), then toward the city (his left), then ahead
        a = smooth((u - 0.1) / 0.12) * (1 - smooth((u - 0.32) / 0.12))
        b = smooth((u - 0.38) / 0.12) * (1 - smooth((u - 0.6) / 0.12))
        smith["head"].rotation_euler = (0.0, 0, -1.0 * a + 1.0 * b)
        expr_at(smith, "SMITH_NOW", t, [(0, dict(mouth="flat", brows="sad")), (0.4 * total, dict(mouth="flat", brows="neutral")),
                                        (0.66 * total, dict(mouth="neutral", brows="soft"))], st)
        # camera: medium on him, then rises and pulls back to show both roads
        k = smooth((u - 0.45) / 0.55)
        W.aim(cam, (lerp(3, 0.0, k), lerp(-18, -50, k), lerp(5.0, 22.0, k)), (lerp(0, 0, k), lerp(2, 60, k), lerp(4.4, 8.0, k)))
    return update


SHOTS = {"h1": shot_h1, "c1": shot_c1, "c2": shot_c2, "c3": shot_c3, "c4": shot_c4, "c5": shot_c5, "c6": shot_c6,
         "c7": shot_c7, "c8": shot_c8, "f1": shot_f1, "c9": shot_c9, "c10": shot_c10, "c11": shot_c11}
