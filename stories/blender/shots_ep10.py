"""Episode 10 - The Last Human in the Universe: same rules and look as the earlier episodes.

  * fixed cast: LAST_MAN (worn grey station jumpsuit with an orange patch, short grey hair, clean-shaven)
  * the station AI is a soft blue light that pulses when it speaks; archive people are blue holograms
  * one ring-shaped station alone among the stars; inside, dark metal rooms lit by cool practical lights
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

GRADE = {}
TEX = cast.TEX_DIR
AI_BLUE = (110, 190, 255)
HOLO = (120, 210, 255)

# the observation deck sits on the outer edge of the ring: ring centre and size
RING_C = (0.0, -96.0, 6.0)
RING_R = 70.0
STAR = (-150.0, -700.0, -60.0)     # the unknown star the capsule is sent to


def _png(name, draw, size):
    p = os.path.join(TEX, name)
    if os.path.exists(p):
        return p
    from PIL import Image
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    draw(im)
    im.save(p)
    return p


# ---------------------------------------------------------------- materials
def mat_fade_emit(col, strength=2.0, alpha=0.55):
    """Translucent glowing material for holograms; returns (material, opacity socket)."""
    m = bpy.data.materials.new("holo")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = cast.lin(col)
    em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = alpha
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    return m, mix.inputs["Fac"]


def mat_pic(path, strength=2.0):
    """Emissive picture with its own alpha and an animatable opacity: returns (material, opacity socket)."""
    m = bpy.data.materials.new("pic_" + os.path.basename(path))
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 1.0
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(tex.outputs["Alpha"], mul.inputs[0])
    nt.links.new(mul.outputs[0], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    return m, mul.inputs[1]


def set_emit(obj, strength):
    m = obj.material_slots[0].material
    for n in m.node_tree.nodes:
        if n.type == "EMISSION":
            n.inputs["Strength"].default_value = strength
        elif n.type == "BSDF_PRINCIPLED":
            n.inputs["Emission Strength"].default_value = strength


def own_emit(obj, col, strength):
    obj.material_slots[0].material = W.mat_emit(col, strength).copy()
    return obj


def holo_rig(who, expr, col=HOLO):
    """A cast figure rendered as a blue hologram (the face stays readable). Returns (rig, opacity socket)."""
    r = cast.build(who, expr=expr)
    m, fac = mat_fade_emit(col, 0.9, 0.55)
    for o in r["root"].children_recursive:
        if o.type != "MESH" or o.name.endswith("_face"):
            continue
        for s in o.material_slots:
            s.link = "OBJECT"
            s.material = m
    return r, fac


def set_holo(r, fac, k, base=0.55):
    fac.default_value = base * k
    f = r["face"]
    f.hide_render = k < 0.35


# ---------------------------------------------------------------- pictures
def nebula_png():
    def draw(im):
        from PIL import ImageDraw, ImageFilter
        w, h = im.size
        rnd = random.Random(5)
        layer = im.copy()
        d = ImageDraw.Draw(layer)
        for i in range(70):
            x, y = rnd.uniform(0.15, 0.85) * w, rnd.uniform(0.2, 0.8) * h
            r = rnd.uniform(40, 170)
            c = rnd.choice(((150, 70, 160), (60, 90, 190), (200, 90, 120), (70, 150, 190)))
            d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=c + (rnd.randint(18, 50),))
        layer = layer.filter(ImageFilter.GaussianBlur(40))
        im.alpha_composite(layer)
    return _png("ep10_nebula.png", draw, (1024, 768))


def flat_png():
    def draw(im):
        from PIL import ImageDraw, ImageFont
        d = ImageDraw.Draw(im)
        w, h = im.size
        d.rectangle([0, 0, w, h], fill=(6, 18, 16, 255))
        for x in range(0, w, 64):
            d.line([(x, 0), (x, h)], fill=(20, 50, 44, 255), width=2)
        for y in range(0, h, 64):
            d.line([(0, y), (w, y)], fill=(20, 50, 44, 255), width=2)
        rnd = random.Random(2)
        pts = [(x, h / 2 + rnd.uniform(-3, 3)) for x in range(0, w, 6)]
        d.line(pts, fill=(90, 255, 170, 255), width=5)
    return _png("ep10_flat2.png", draw, (1024, 640))


def wave_png():
    def draw(im):
        from PIL import ImageDraw, ImageFilter
        d = ImageDraw.Draw(im)
        w, h = im.size
        for i in range(5):
            y0 = h * (0.3 + i * 0.13)
            pts = [(x, y0 + 26 * math.sin(x / w * math.tau * 2 + i)) for x in range(0, w + 8, 8)]
            d.line(pts, fill=(150, 230, 255, 220), width=10)
        im2 = im.filter(ImageFilter.GaussianBlur(3))
        im.paste(im2)
    return _png("ep10_wave.png", draw, (1024, 512))


# ---------------------------------------------------------------- props
def ai_orb(name, loc, r=0.7):
    o = W.sphere(name, r, loc, W.mat_emit(AI_BLUE, 4.0), 3)
    own_emit(o, AI_BLUE, 4.0)
    halo = W.sphere(name + "_halo", r * 1.6, loc, mat_fade_emit(AI_BLUE, 0.6, 0.05)[0], 3)
    l = W.point(loc, 80, (0.5, 0.75, 1.0), 0.5)
    return o, l


def pulse_orb(o, l, t, speaking):
    p = 0.5 + 0.5 * math.sin(t * (9.0 if speaking else 2.0))
    k = (0.6 + 0.4 * p) if speaking else (0.35 + 0.15 * p)
    set_emit(o, 2.0 + 8.0 * k)
    l.data.energy = 30 + 160 * k


def headphones(name, rig):
    H = rig["H"]
    m = cast.mat_plastic((40, 42, 46), rough=0.4)
    W.box(name + "_band", (1.18 * H, 0.14 * H, 0.1 * H), (0, 0.04 * H, 1.07 * H), m, 0.03 * H, parent=rig["head"])
    for sx in (-1, 1):
        W.box(f"{name}_up{sx}", (0.1 * H, 0.14 * H, 0.5 * H), (sx * 0.6 * H, 0.04 * H, 0.82 * H), m, 0.03 * H, parent=rig["head"])
        W.box(f"{name}_cup{sx}", (0.18 * H, 0.42 * H, 0.42 * H), (sx * 0.6 * H, 0.04 * H, 0.46 * H), m, 0.08 * H, parent=rig["head"])


def tears(rig, name):
    H = rig["H"]
    m = cast.mat_plastic((190, 226, 250), rough=0.05, coat=1.0)
    out = []
    for sx in (-1, 1):
        t = W.box(f"{name}{sx}", (0.05 * H, 0.03 * H, 0.09 * H), (sx * 0.2 * H, -0.5 * H - 0.02, 0.45 * H), m, 0.02 * H,
                  parent=rig["head"])
        t["sx"] = sx
        out.append(t)
    return out


def set_tears(tl, rig, k, t, only_one=True):
    H = rig["H"]
    for i, d in enumerate(tl):
        if k <= 0.01 or (only_one and i == 0):
            d.scale = (0.0001, 0.0001, 0.0001)
            continue
        ph = (t * 0.22 + i * 0.47) % 1.0
        d.scale = (0.05 * H * k, 0.03 * H, 0.09 * H * k)
        d.location = (d["sx"] * 0.2 * H, -0.5 * H - 0.02, lerp(0.44, 0.14, ph) * H)


def capsule(name, loc, rot=(0, math.pi / 2, 0), s=1.0, glow=False):
    """A sleek message capsule: a polished cylinder, a rounded nose, a ring of lights. Lies along +X by default."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    root.location = loc
    root.rotation_euler = rot
    body = W.mat_metal((196, 200, 206), 0.18)
    W.cyl(name + "_body", 1.1 * s, 4.4 * s, (0, 0, 0), body, 32, parent=root)
    W.sphere(name + "_nose", 1.1 * s, (0, 0, 2.2 * s), body, 3, parent=root).scale = (1, 1, 1.5)
    W.cyl(name + "_tail", 0.8 * s, 0.6 * s, (0, 0, -2.5 * s), W.mat_metal((60, 62, 66), 0.3), 24, parent=root)
    W.cyl(name + "_ring", 1.14 * s, 0.18 * s, (0, 0, 0.8 * s), W.mat_emit((255, 200, 140), 6.0), 32, parent=root)
    if glow:
        W.sphere(name + "_engine", 0.7 * s, (0, 0, -3.0 * s), W.mat_emit((255, 210, 160), 30.0), 2, parent=root)
    return root


def crystal(name, loc, col=(255, 210, 150), s=0.35):
    o = W.sphere(name, s, loc, W.mat_emit(col, 6.0), 1)
    o.scale = (0.7, 0.7, 1.4)
    return o


# ---------------------------------------------------------------- sets
def space(exposure=0.8):
    W.sky(0, 0, strength=0.12, sun=False, night=True, stars=True)
    bpy.context.scene.view_settings.exposure = exposure
    bpy.ops.object.light_add(type="SUN")
    sn = bpy.context.object
    sn.data.energy = 5.0
    sn.data.color = (1.0, 0.95, 0.88)
    sn.rotation_euler = (math.radians(55), 0, math.radians(140))
    m, _ = mat_pic(nebula_png(), 0.9)
    W.plane("nebula", 2400, 1800, (300, -1600, 100), m, rot=(math.pi / 2, 0, 0.25))
    W.sphere("star", 5.0, STAR, W.mat_emit((255, 226, 180), 40.0), 3)


def station(deck=True):
    """The ring station: a thick torus, four spokes to a hub, rows of lit windows, and the observation deck module."""
    cx, cy, cz = RING_C
    hull = cast.mat_plastic((206, 208, 212), rough=0.45, coat=0.3)
    dark = cast.mat_plastic((110, 114, 120), rough=0.5, coat=0.2)
    bpy.ops.mesh.primitive_torus_add(major_radius=RING_R, minor_radius=8.0, major_segments=96, minor_segments=24,
                                     location=RING_C)
    ring = bpy.context.object
    ring.name = "ring"
    ring.data.materials.append(hull)
    bpy.ops.object.shade_smooth()
    W.cyl("hub", 12, 18, RING_C, hull, 48)
    W.cyl("hub_cap", 8, 22, RING_C, dark, 32)
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        W.box(f"spoke{i}", (RING_R - 12, 3.0, 3.0), (cx + math.cos(a) * RING_R / 2, cy + math.sin(a) * RING_R / 2, cz),
              dark, 0.0, rot=(0, 0, a))
    win = W.mat_emit((255, 214, 160), 3.0)
    for i in range(72):
        a = i / 72 * math.tau
        if abs(math.sin(a) - 1) < 0.02:
            continue
        W.box(f"rw{i}", (0.4, 2.2, 1.0), (cx + math.cos(a) * (RING_R + 7.6), cy + math.sin(a) * (RING_R + 7.6), cz + 1.5),
              win, 0.0, rot=(0, 0, a))
    W.sphere("dish_far", 6, (cx - 40, cy - 40, cz + 20), W.mat_paint((220, 222, 226), 0.3), 3).scale = (1, 1, 0.3)
    if deck:
        # the deck module on the ring's outer edge facing +Y: outer shell around the room built in deck_room()
        W.box("deck_neck", (22, 10, 12), (0, -21, 8), hull, 0.3)
        W.box("deck_roof", (36, 32, 1.4), (0, -1, 16.7), hull, 0.3)
        W.box("deck_floor_out", (36, 32, 1.4), (0, -1, -0.7), hull, 0.3)
        for sx in (-1, 1):
            W.box(f"deck_side{sx}", (1.4, 32, 18.8), (sx * 17.3, -1, 8), hull, 0.3)
    return ring


def deck_room(lit=0.6):
    """The observation deck: dark floor, panelled walls, a huge window on the stars at y = 14."""
    floor = W.mat_metal((46, 48, 52), 0.5)
    panel = W.mat_metal((84, 88, 94), 0.45)
    W.box("floor", (32, 30, 0.4), (0, -1, -0.2), floor)
    W.box("ceil", (32, 30, 0.4), (0, -1, 16.2), panel)
    W.box("back", (32, 0.6, 16), (0, -16, 8), panel)
    for sx in (-1, 1):
        W.box(f"side{sx}", (0.6, 30, 16), (sx * 16, -1, 8), panel)
        for z in (4, 8, 12):
            W.box(f"strip{sx}{z}", (0.1, 26, 0.12), (sx * 15.65, -1, z), W.mat_emit((150, 200, 255), 2.0 * lit))
    # window wall with a big opening x -12..12, z 2..14
    W.box("ww_l", (4, 0.8, 16), (-14, 14, 8), panel)
    W.box("ww_r", (4, 0.8, 16), (14, 14, 8), panel)
    W.box("ww_b", (24, 0.8, 2), (0, 14, 1), panel)
    W.box("ww_t", (24, 0.8, 2), (0, 14, 15), panel)
    W.box("rail", (24, 0.4, 0.3), (0, 13.2, 3.6), W.mat_metal((150, 154, 160), 0.3))
    W.area((0, -1, 15.6), (0, 0, 0), 1400 * lit, 16, (0.75, 0.85, 1.0))
    W.area((0, 24, 7), (math.radians(90), 0, math.pi), 1600 * lit, 8, (0.8, 0.88, 1.0))


def interior(name="corr", w=20, d=36, h=14, lit=1.0):
    floor = W.mat_metal((46, 48, 52), 0.5)
    panel = W.mat_metal((84, 88, 94), 0.45)
    W.box(name + "_floor", (w, d, 0.4), (0, d / 2 - 12, -0.2), floor)
    W.box(name + "_ceil", (w, d, 0.4), (0, d / 2 - 12, h + 0.2), panel)
    W.box(name + "_back", (w, 0.6, h), (0, d - 12, h / 2), panel)
    for sx in (-1, 1):
        W.box(f"{name}_side{sx}", (0.6, d, h), (sx * w / 2, d / 2 - 12, h / 2), panel)
        for z in (3, h - 2):
            W.box(f"{name}_strip{sx}{z}", (0.1, d - 4, 0.12), (sx * (w / 2 - 0.35), d / 2 - 12, z), W.mat_emit((150, 200, 255), 2.4 * lit))
    W.area((0, d / 2 - 12, h - 0.6), (0, 0, 0), 1400 * lit, min(w, d) * 0.8, (0.8, 0.88, 1.0))
    W.area((0, -11, h * 0.6), (math.radians(80), 0, 0), 500 * lit, w * 0.6, (0.85, 0.9, 1.0))
    for y in range(-8, d - 12, 8):
        W.box(f"{name}_rib{y}", (w, 0.5, 0.8), (0, y, h - 0.2), W.mat_metal((60, 62, 66), 0.4))


def control_room(dark=False):
    """Command room: consoles in front, the big window behind him on the radio dish and the stars."""
    space(1.0 if not dark else 1.2)
    floor = W.mat_metal((46, 48, 52), 0.5)
    panel = W.mat_metal((84, 88, 94), 0.45)
    W.box("floor", (34, 34, 0.4), (0, 0, -0.2), floor)
    W.box("ceil", (34, 34, 0.4), (0, 0, 16.2), panel)
    W.box("front", (34, 0.6, 16), (0, -17, 8), panel)
    for sx in (-1, 1):
        W.box(f"side{sx}", (0.6, 34, 16), (sx * 17, 0, 8), panel)
    W.box("ww_l", (5, 0.8, 16), (-14.5, 16, 8), panel)
    W.box("ww_r", (5, 0.8, 16), (14.5, 16, 8), panel)
    W.box("ww_b", (24, 0.8, 2.4), (0, 16, 1.2), panel)
    W.box("ww_t", (24, 0.8, 2.4), (0, 16, 14.8), panel)
    W.box("glass", (24, 0.1, 11.2), (0, 16.2, 8), W.mat_glass((200, 220, 240), 0.02))
    # the radio dish outside the window
    dish_m = cast.mat_plastic((226, 228, 232), rough=0.4, coat=0.3)
    d = W.sphere("dish", 16, (10, 70, 6), dish_m, 4)
    d.scale = (1, 0.32, 1)
    d.rotation_euler = (math.radians(-20), 0, math.radians(-25))
    W.cyl("dish_mast", 1.0, 30, (10, 78, -10), W.mat_metal((90, 94, 100), 0.4), 16)
    W.cyl("dish_feed", 0.4, 14, (8, 62, 9), W.mat_metal((90, 94, 100), 0.4), 12, rot=(math.radians(70), 0, math.radians(-25)))
    # consoles: a long desk with screens facing him (he stands behind it, facing the camera side)
    W.box("desk", (14, 3, 0.4), (0, 5.4, 3.4), W.mat_metal((60, 64, 70), 0.35), 0.05)
    W.box("desk_base", (13, 2.4, 3.2), (0, 5.6, 1.6), W.mat_metal((50, 52, 56), 0.4), 0.05)
    for i, x in enumerate((-5, 5)):
        W.box(f"btn{i}", (3.4, 1.6, 0.06), (x, 5.2, 3.64), W.mat_emit((90, 200, 255), 1.6), 0.0)
    W.area((0, 0, 15.6), (0, 0, 0), 700 if dark else 1800, 16, (0.75, 0.85, 1.0))
    W.area((0, -12, 9), (math.radians(80), 0, 0), 300 if dark else 800, 12, (0.7, 0.8, 1.0))


def archive_hall():
    """The archive: an enormous dark hall of glowing data columns rising into blackness."""
    W.sky(0, 0, strength=0.02, sun=False, night=True)
    bpy.context.scene.view_settings.exposure = 1.0
    W.area((0, -6, 9), (math.radians(70), 0, 0), 900, 10, (0.8, 0.88, 1.0))
    W.box("floor", (120, 160, 0.4), (0, 40, -0.2), cast.mat_plastic((20, 22, 26), rough=0.15, coat=0.8))
    rnd = random.Random(7)
    col_m = W.mat_metal((40, 44, 50), 0.35)
    for i in range(-3, 4):
        for j in range(0, 9):
            x = i * 12 + (6 if j % 2 else 0)
            y = 8 + j * 12
            if abs(x) < 7 and y < 30:
                continue
            h = rnd.uniform(40, 80)
            W.box(f"col{i}_{j}", (3.2, 3.2, h), (x, y, h / 2), col_m)
            for k in range(int(h // 3)):
                if rnd.random() < 0.55:
                    c = rnd.choice(((110, 190, 255), (140, 220, 255), (255, 200, 140)))
                    W.box(f"cl{i}_{j}_{k}", (3.3, 3.3, 0.18), (x, y, 1.5 + k * 3), W.mat_emit(c, rnd.uniform(1.5, 4.0)))
    W.area((0, 10, 30), (0, 0, 0), 600, 30, (0.6, 0.75, 1.0))
    W.area((0, -20, 8), (math.radians(80), 0, 0), 120, 16, (0.7, 0.8, 1.0))


# ---------------------------------------------------------------- shots
def shot_station(total):
    """Deep space. The ring station drifts alone in an endless starfield, tiny against a distant nebula."""
    space()
    ring = station()
    cam = W.camera((260, 320, 120), RING_C, lens=30)
    W.freeze_static([])
    cx, cy, cz = RING_C

    def update(t):
        u = t / max(total, 0.1)
        k = smooth(u)
        a = lerp(0.85, 1.15, k)
        R = lerp(250, 200, k)
        W.aim(cam, (cx + R * math.cos(a), cy + R * math.sin(a), lerp(150, 110, k)), (cx, cy - 10, cz))
    return update


def shot_pod(total):
    """A dim corridor of sleep pods. One opens in a breath of cold mist; he steps out toward us."""
    space(1.0)
    interior("corr", 22, 36, 14, 1.0)
    pods = []
    glassm = cast.mat_plastic((210, 230, 240), rough=0.35, coat=0.6)
    for i, x in enumerate((-7, 0, 7)):
        W.cyl(f"pod{i}", 2.4, 0.6, (x, 12, 0.3), W.mat_metal((140, 146, 152), 0.3), 32)
        W.cyl(f"podt{i}", 2.4, 0.6, (x, 12, 10.0), W.mat_metal((140, 146, 152), 0.3), 32)
        W.box(f"podbk{i}", (4.4, 0.6, 9.4), (x, 14.2, 5.0), W.mat_metal((120, 124, 130), 0.35), 0.3)
        W.box(f"podl{i}", (4.0, 0.2, 0.2), (x, 12, 9.4), W.mat_emit((150, 210, 255), 4.0))
        if i != 1:
            W.cyl(f"podg{i}", 2.2, 9.2, (x, 12, 5.0), glassm, 32)
    door = W.box("door", (4.0, 0.3, 9.0), (0, 9.8, 5.0), glassm, 0.3)
    m = W.sphere("mist0", 1.0, (0, 0, -50), mat_fade_emit((220, 236, 255), 0.25, 0.07)[0], 2)
    mists = [m] + [W.sphere(f"mist{i}", 1.0, (0, 0, -50), m.material_slots[0].material, 2) for i in range(1, 8)]
    rnd = random.Random(3)
    for mm in mists:
        mm["p"] = (rnd.uniform(-1.5, 1.5), rnd.uniform(-1, 1), rnd.uniform(0.5, 4), rnd.uniform(0.0, 0.5))
    lm = cast.build("LAST_MAN", expr=dict(mouth="neutral", brows="soft", eyes="closed"))
    cam = W.camera((6, -10, 6.4), (0, 10, 5.2), lens=28, fstop=4.0)
    W.freeze_static([lm["root"], door] + mists)
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        op = smooth((u - 0.08) / 0.15)
        door.location = (lerp(0, 4.2, op), 9.8, 5.0)
        t0 = 0.28 * total
        anim.walk_path(lm, [(0, 12), (0, 3.5)], 1.2, t, t_start=t0)
        for mm in mists:
            px, py, pz, ph = mm["p"]
            a = max(0.0, (u - 0.1 - ph * 0.2) / 0.6)
            if a <= 0 or a >= 1:
                mm.location = (0, 0, -50)
                continue
            mm.location = (px * (1 + a), 10.6 - 3 * a + py, pz + 1.5 * a)
            sc = 0.6 + 1.4 * a
            mm.scale = (sc, sc, sc)
        expr_at(lm, "LAST_MAN", t, [(0, dict(mouth="neutral", brows="soft", eyes="closed")),
                                    (0.24 * total, dict(mouth="neutral", brows="soft"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(6, 3, k), lerp(-10, -8, k), lerp(6.4, 6.0, k)), (lerp(0, 0, k), lerp(10, 4, k), 5.2))
    return update


def shot_archive(total):
    """The archive hall: columns of light rise into the dark; the AI glows high above; he walks among them, looking up."""
    archive_hall()
    lm = cast.build("LAST_MAN", expr=dict(mouth="neutral", brows="raised"))
    o, l = ai_orb("ai", (0, 26, 14), 1.4)
    fill = W.point((2, 6, 7), 400, (0.7, 0.82, 1.0), 1.5)
    cam = W.camera((10, -16, 5.0), (0, 20, 12), lens=24, fstop=8.0)
    W.freeze_static([lm["root"], o, l, fill])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.walk_path(lm, [(-1, 14), (-1, 4)], 1.0, t)
        lm["head"].rotation_euler = (-0.35, 0, 0)
        fill.location = (2, lm["root"].location.y - 5, 7)
        pulse_orb(o, l, t, False)
        expr_at(lm, "LAST_MAN", t, [(0, dict(mouth="neutral", brows="raised"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(10, 4, k), lerp(-16, -12, k), lerp(5.0, 3.6, k)), (lerp(0, -1, k), lerp(20, 8, k), lerp(14, 7, k)))
    return update


def _stand_console(lm, t):
    anim.place(lm, 0, 8.2, 0.0)
    anim.stand_pose(lm, t)
    lm["arm_l"].rotation_euler = (-1.25, 0, 0.12)
    lm["arm_r"].rotation_euler = (-1.25, 0, -0.12)


def shot_dish(total):
    """At the consoles: behind him, through the window, the great dish sends pulse after pulse into space."""
    control_room()
    lm = cast.build("LAST_MAN", expr=dict(mouth="neutral", brows="raised"))
    beam_m, beam_f = mat_fade_emit((140, 210, 255), 6.0, 0.0)
    beams = []
    for i in range(3):
        b = W.cyl(f"beam{i}", 0.5, 8, (0, 0, -100), beam_m, 12)
        beams.append(b)
    cam = W.camera((-6, -10, 7.2), (2, 20, 8), lens=26, fstop=6.0)
    W.freeze_static([lm["root"]] + beams)
    st = {}
    d0 = (8.0, 62.0, 9.0)
    dirv = (0.1, 1.0, 0.35)
    n = math.sqrt(sum(c * c for c in dirv))
    dirv = tuple(c / n for c in dirv)

    def update(t):
        u = t / max(total, 0.1)
        _stand_console(lm, t)
        lm["arm_r"].rotation_euler = (-1.25 + 0.08 * math.sin(t * 6.0), 0, -0.12)
        lm["head"].rotation_euler = (0.25, 0, 0)
        beam_f.default_value = 0.85
        for i, b in enumerate(beams):
            ph = (t * 0.5 + i / 3) % 1.0
            dist = 10 + ph * 220
            b.location = tuple(d0[j] + dirv[j] * dist for j in range(3))
            b.rotation_euler = (math.acos(dirv[2]) * -1, 0, -math.atan2(dirv[0], dirv[1]))
            s = 1.0 + 2.0 * ph
            b.scale = (s, s, 1.0)
        expr_at(lm, "LAST_MAN", t, [(0, dict(mouth="neutral", brows="raised")), (0.55 * total, dict(mouth="flat", brows="soft"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(-6, 4, k), lerp(-10, -9, k), lerp(7.2, 6.6, k)), (lerp(2, 1, k), lerp(20, 14, k), lerp(8, 6.2, k)))
    return update


def shot_flat(total):
    """The receiver screen: a flat green line. His face, lit by it, waits... nothing."""
    control_room(dark=True)
    lm = cast.build("LAST_MAN", expr=dict(mouth="flat", brows="sad"))
    m, _ = mat_pic(flat_png(), 2.2)
    scr = W.plane("screen", 3.6, 2.2, (0, 5.4, 4.7), m, rot=(math.radians(80), 0, math.pi))
    W.box("screen_back", (3.8, 0.2, 2.4), (0, 5.2, 4.7), W.mat_metal((30, 30, 34), 0.4), 0.05, rot=(math.radians(-10), 0, 0))
    W.point((0, 6.6, 5.4), 160, (0.4, 1.0, 0.7), 0.6)
    cam = W.camera((-3, -3, 7.4), (0, 8.2, 5.8), lens=30, fstop=3.5)
    W.freeze_static([lm["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        _stand_console(lm, t)
        lm["head"].rotation_euler = (0.22, 0, 0)
        expr_at(lm, "LAST_MAN", t, [(0, dict(mouth="flat", brows="sad"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(-3, -1.5, k), lerp(-3, -1, k), lerp(7.4, 7.2, k)), (0, 8.2, lerp(5.6, 6.0, k)))
    return update


def shot_ask(total):
    """The dark command room. He sits; the AI's blue light hangs before him and pulses as it speaks."""
    control_room(dark=True)
    W.box("seat", (3, 3, 0.4), (0, 9.4, 1.9), W.mat_metal((60, 62, 66), 0.4), 0.1)
    W.box("seat_b", (3, 0.4, 3.4), (0, 10.9, 3.6), W.mat_metal((60, 62, 66), 0.4), 0.1)
    W.cyl("seat_p", 0.4, 1.8, (0, 9.4, 0.9), W.mat_metal((40, 42, 46), 0.4), 12)
    lm = cast.build("LAST_MAN", expr=dict(mouth="neutral", brows="soft"))
    o, l = ai_orb("ai", (-3.2, 4.6, 7.4), 0.5)
    cam = W.camera((4, -6, 7.0), (-1.2, 7.5, 5.8), lens=28, fstop=4.0)
    W.freeze_static([lm["root"], o, l])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(lm, 0, 9.4, yaw_to(-0.5, -1))
        anim.sit_pose(lm, 2.1, t)
        lm["head"].rotation_euler = (-0.15, 0, 0.2)
        ai_talk = (0.18 < u < 0.52) or (0.74 < u < 0.97)
        pulse_orb(o, l, t, ai_talk)
        if 0.56 < u < 0.72:
            anim.talk(lm, t, 0.4)
        expr_at(lm, "LAST_MAN", t, [(0, dict(mouth="neutral", brows="soft")), (0.85 * total, dict(mouth="flat", brows="sad"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(4, 2.5, k), lerp(-6, -4, k), lerp(7.0, 6.8, k)), (lerp(-1.2, -0.8, k), 7.5, lerp(5.8, 6.0, k)))
    return update


def _deck(lm_pos=(0, 10.2), lit=0.6, deck=True):
    space(1.0)
    station(deck)
    deck_room(lit)


def shot_gaze(total):
    """Silence. He stands at the great window; we look back at him from outside, stars reflected in the glass."""
    _deck()
    lm = cast.build("LAST_MAN", expr=dict(mouth="flat", brows="sad"))
    W.area((0, 22, 8), (math.radians(90), 0, math.pi), 120, 10, (0.75, 0.85, 1.0))
    cam = W.camera((3, 30, 7.0), (0, 10.4, 5.6), lens=32, fstop=4.0)
    W.freeze_static([lm["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(lm, 0.5, 11.2, math.pi)
        anim.stand_pose(lm, t)
        lm["head"].rotation_euler = (-0.12, 0, 0.05 * math.sin(t * 0.3))
        expr_at(lm, "LAST_MAN", t, [(0, dict(mouth="flat", brows="sad"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(3, 1.5, k), lerp(30, 24, k), lerp(7.0, 6.4, k)), (0.5, 10.4, 5.6))
    return update


def shot_lullaby(total):
    """In the archive: a hologram mother rocks her baby and sings; he sits on the floor with headphones, listening."""
    archive_hall()
    lm = cast.build("LAST_MAN", expr=dict(mouth="smile", brows="soft"))
    headphones("hp", lm)
    mum, fm = holo_rig("HIS_WIFE", dict(mouth="smile", brows="soft", eyes="closed"))
    baby, fb = holo_rig("BABY", dict(mouth="smile", brows="soft", eyes="closed"))
    W.box("holo_pad", (5, 5, 0.2), (2.5, 12, 0.1), W.mat_emit((110, 190, 255), 2.0), 0.1)
    W.point((2.5, 12, 3.0), 160, (0.5, 0.75, 1.0), 1.0)
    cam = W.camera((0, -10, 6.6), (0.0, 10.4, 4.2), lens=28, fstop=4.0)
    W.freeze_static([lm["root"], mum["root"], baby["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(lm, -3.4, 8.6, yaw_to(1, 0.2))
        anim.sit_pose(lm, 0.0, t)
        lm["arm_l"].rotation_euler = (-0.7, 0, 0.3)
        lm["arm_r"].rotation_euler = (-0.7, 0, -0.3)
        anim.place(mum, 2.5, 12, yaw_to(-1, -0.6))
        anim.stand_pose(mum, t)
        rock = 0.08 * math.sin(t * 1.4)
        mum["torso"].rotation_euler = (0, 0, rock)
        mum["arm_l"].rotation_euler = (-1.3, 0, -0.5)
        mum["arm_r"].rotation_euler = (-1.3, 0, 0.5)
        hx, hy, hz = anim.hand_world(mum, "arm_l")
        ax, ay, az = anim.hand_world(mum, "arm_r")
        baby["root"].location = ((hx + ax) / 2, (hy + ay) / 2, (hz + az) / 2 + 0.1)
        baby["root"].rotation_euler = (math.pi / 2 - 0.3, 0, mum["root"].rotation_euler.z + math.pi / 2 + rock)
        anim.neutral(baby)
        k = smooth(u / 0.15)
        set_holo(mum, fm, k)
        set_holo(baby, fb, k)
        expr_at(lm, "LAST_MAN", t, [(0, dict(mouth="smile", brows="soft"))], st)
        kk = smooth(u)
        W.aim(cam, (lerp(0, 2, kk), lerp(-10, -7, kk), lerp(6.6, 6.2, kk)), (lerp(0.0, -0.2, kk), 10.4, 4.2))
    return update


def shot_wedding(total):
    """Holograms: a couple dancing at an old wedding; then a child runs into glowing waves. Their light on his face."""
    archive_hall()
    lm = cast.build("LAST_MAN", expr=dict(mouth="smile", brows="soft"))
    a, fa = holo_rig("DATE_M", dict(mouth="big_smile", brows="raised"))
    b, fb = holo_rig("DATE_W", dict(mouth="big_smile", brows="raised"))
    kid, fk = holo_rig("LITTLE_SON", dict(mouth="big_smile", brows="raised"))
    wm, wf = mat_pic(wave_png(), 2.0)
    wave = W.plane("wave", 12, 6, (2, 20, 3.0), wm, rot=(math.pi / 2, 0, 0))
    W.box("holo_pad", (10, 8, 0.2), (2, 14, 0.1), W.mat_emit((110, 190, 255), 1.6), 0.1)
    W.point((2, 14, 4.0), 200, (0.5, 0.75, 1.0), 1.0)
    cam = W.camera((-2, -8, 6.6), (-0.6, 12, 4.4), lens=26, fstop=4.0)
    W.freeze_static([lm["root"], a["root"], b["root"], kid["root"], wave])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(lm, -4.6, 8.0, yaw_to(1, 0.6))
        anim.stand_pose(lm, t)
        lm["head"].rotation_euler = (-0.05, 0, 0)
        first = 1 - smooth((u - 0.45) / 0.1)
        second = smooth((u - 0.5) / 0.1)
        ang = t * 0.9
        for i, (r, f) in enumerate(((a, fa), (b, fb))):
            ph = ang + i * math.pi
            anim.place(r, 2 + 1.3 * math.cos(ph), 14 + 1.3 * math.sin(ph), yaw_to(-math.cos(ph), -math.sin(ph)))
            anim.stand_pose(r, t)
            r["arm_l"].rotation_euler = (-1.3, 0, 0.4)
            r["arm_r"].rotation_euler = (-1.3, 0, -0.4)
            set_holo(r, f, first * smooth(u / 0.08))
        anim.walk_path(kid, [(2, 9), (2, 17.5)], 2.8, t, t_start=0.52 * total, run=True)
        set_holo(kid, fk, second)
        wf.default_value = second
        expr_at(lm, "LAST_MAN", t, [(0, dict(mouth="smile", brows="soft")), (0.55 * total, dict(mouth="big_smile", brows="raised"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(-2, -4, k), lerp(-8, -6, k), lerp(6.6, 6.2, k)), (lerp(-0.6, -0.4, k), lerp(12, 12.5, k), 4.4))
    return update


def workshop():
    space(1.0)
    interior("ws", 26, 34, 14, 1.0)
    W.box("bench", (8, 3.2, 0.3), (-6, 6, 3.4), W.mat_metal((90, 94, 100), 0.35), 0.05)
    W.box("bench_b", (7.4, 2.6, 3.2), (-6, 6.2, 1.6), W.mat_metal((60, 62, 66), 0.4), 0.05)
    W.box("cradle", (7, 2.4, 2.6), (3.4, 6, 1.3), W.mat_metal((60, 62, 66), 0.4), 0.1)
    W.area((0, 4, 13.6), (0, 0, 0), 1800, 14, (0.95, 0.95, 1.0))
    W.area((-2, -8, 8), (math.radians(75), 0, 0), 600, 10, (1.0, 0.92, 0.84))


def shot_capsule(total):
    """The workshop: he takes glowing memory crystals from the bench, one by one, and lays them in the capsule."""
    workshop()
    cap = capsule("cap", (3.4, 6, 4.0), rot=(0, math.pi / 2, 0), s=1.0)
    W.box("hatch", (2.4, 1.6, 0.1), (3.4, 6, 5.15), W.mat_emit((255, 200, 140), 1.2), 0.05)
    rnd = random.Random(1)
    on_bench = [crystal(f"cr{i}", (-8.4 + i * 1.0, 5.6 + rnd.uniform(-0.4, 0.4), 4.0),
                        rnd.choice(((255, 210, 150), (150, 220, 255), (255, 160, 180)))) for i in range(5)]
    moving = crystal("cr_m", (0, 0, -50), (255, 210, 150))
    lm = cast.build("LAST_MAN", expr=dict(mouth="smile", brows="soft"))
    cam = W.camera((-2, -12, 7.0), (-1, 6, 4.6), lens=28, fstop=4.0)
    W.freeze_static([lm["root"], moving] + on_bench)
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        cyc = 2.6
        n = int(t // cyc)
        ph = (t % cyc) / cyc
        # stands between bench and capsule, turning from one to the other
        turn = smooth((ph - 0.2) / 0.25) * (1 - smooth((ph - 0.8) / 0.15))
        anim.place(lm, -1.6, 9.2, lerp(yaw_to(-0.8, -1), yaw_to(0.8, -1), turn))
        anim.stand_pose(lm, t)
        lm["arm_r"].rotation_euler = (-1.0, 0, -0.1)
        lm["arm_l"].rotation_euler = (-1.0, 0, 0.1)
        lm["head"].rotation_euler = (0.3, 0, 0)
        for i, c in enumerate(on_bench):
            c.hide_render = i < min(n, 5) or (i == n and ph > 0.15)
        if n < 5 and 0.15 < ph < 0.62:
            hx, hy, hz = anim.hand_world(lm, "arm_r")
            moving.location = (hx, hy, hz + 0.3)
        elif n < 5 and 0.62 <= ph < 0.75:
            moving.location = (3.4, 6, lerp(5.6, 4.6, (ph - 0.62) / 0.13))
        else:
            moving.location = (0, 0, -50)
        expr_at(lm, "LAST_MAN", t, [(0, dict(mouth="smile", brows="soft"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(-2, 1, k), lerp(-12, -10, k), lerp(7.0, 6.6, k)), (lerp(-1, 0, k), 6.5, 4.6))
    return update


def shot_record(total):
    """In front of the finished capsule he lifts a small recorder and speaks, steady."""
    workshop()
    capsule("cap", (3.4, 6, 4.0), rot=(0, math.pi / 2, 0), s=1.0)
    lm = cast.build("LAST_MAN", expr=dict(mouth="neutral", brows="soft"))
    rec = W.box("rec", (0.5, 0.3, 0.9), (0, 0, 0), cast.mat_plastic((40, 42, 46), rough=0.3), 0.08)
    led = W.box("rec_led", (0.12, 0.05, 0.12), (0, 0, 0), W.mat_emit((255, 60, 50), 6.0), 0.02)
    cam = W.camera((-3, -9, 6.6), (0, 7.4, 5.4), lens=30, fstop=3.5)
    W.freeze_static([lm["root"], rec, led])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(lm, -0.6, 8.6, yaw_to(-0.25, -1))
        anim.stand_pose(lm, t)
        lift = smooth(u / 0.25)
        lm["arm_r"].rotation_euler = (lerp(0, -1.9, lift), 0, lerp(-0.05, 0.42, lift))
        hx, hy, hz = anim.hand_world(lm, "arm_r")
        rec.location = (hx, hy - 0.1, hz + 0.45)
        led.location = (hx, hy - 0.27, hz + 0.75)
        say(lm, t, 0.4 * total, 0.95 * total, 0.5)
        expr_at(lm, "LAST_MAN", t, [(0, dict(mouth="neutral", brows="soft")), (0.45 * total, dict(mouth="smile", brows="soft"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(-3, -2, k), lerp(-9, -7, k), lerp(6.6, 6.4, k)), (lerp(0, -0.4, k), 7.4, lerp(5.4, 5.8, k)))
    return update


def shot_montage(total):
    """As he speaks, holograms rise around him one after another: lovers, a quarrel, children playing, a star-gazer."""
    archive_hall()
    lm = cast.build("LAST_MAN", expr=dict(mouth="neutral", brows="soft"))
    groups = []
    spec = [
        [("YOUNG_1", (-5.5, 14), yaw_to(0.6, -1), dict(mouth="big_smile", brows="soft")),
         ("YOUNG_2", (-3.6, 14), yaw_to(-0.6, -1), dict(mouth="big_smile", brows="soft"))],
        [("CITIZEN_A", (4.0, 14), yaw_to(1, -0.2), dict(mouth="frown", brows="angry")),
         ("CITIZEN_B", (6.6, 14), yaw_to(-1, -0.2), dict(mouth="open", brows="angry"))],
        [("KID_A", (-5.0, 18), yaw_to(0.4, -1), dict(mouth="big_smile", brows="raised")),
         ("KID_B", (-2.6, 18.6), yaw_to(-0.4, -1), dict(mouth="big_smile", brows="raised"))],
        [("PROF", (4.6, 19), yaw_to(0.4, 1), dict(mouth="smile", brows="raised"))],
    ]
    for gi, g in enumerate(spec):
        rigs = []
        m, fac = mat_fade_emit(HOLO, 0.9, 0.55)
        for who, (x, y), yaw, ex in g:
            r = cast.build(who, expr=ex)
            for o in r["root"].children_recursive:
                if o.type == "MESH" and not o.name.endswith("_face"):
                    for s in o.material_slots:
                        s.link = "OBJECT"
                        s.material = m
            rigs.append((r, x, y, yaw))
        groups.append((rigs, fac))
    tele_m, tele_f = mat_fade_emit(HOLO, 0.9, 0.55)
    tele = W.cyl("telescope", 0.4, 4.0, (5.6, 21.0, 5.0), tele_m, 16, rot=(math.radians(-50), 0, 0))
    W.cyl("tripod", 0.12, 3.6, (5.6, 20.4, 1.8), tele_m, 8)
    cam = W.camera((0, -6, 7.0), (0, 14, 5.0), lens=24, fstop=6.0)
    W.freeze_static([lm["root"]] + [r["root"] for g, _ in groups for r, *_ in g])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(lm, 0, 9.6, yaw_to(0, -1))
        anim.stand_pose(lm, t)
        lm["head"].rotation_euler = (0.0, 0, 0.25 * math.sin(u * math.tau))
        say(lm, t, 0.0, total, 0.4)
        for gi, (rigs, fac) in enumerate(groups):
            a = gi * 0.22
            k = smooth((u - a) / 0.08) * (1 - smooth((u - a - 0.3) / 0.1)) if gi < 3 else smooth((u - a) / 0.08)
            fac.default_value = 0.55 * k
            for r, x, y, yaw in rigs:
                anim.place(r, x, y, yaw)
                anim.stand_pose(r, t)
                r["face"].hide_render = k < 0.35
                if gi == 0:
                    r["arm_l" if x < -4 else "arm_r"].rotation_euler = (0, 0, 0.0)
                if gi == 2:
                    r["arm_l"].rotation_euler = (-2.6, 0, 0.2 * math.sin(t * 5))
            if gi == 3:
                tele_f.default_value = 0.55 * k
        expr_at(lm, "LAST_MAN", t, [(0, dict(mouth="neutral", brows="soft")), (0.25 * total, dict(mouth="frown", brows="sad")),
                                    (0.66 * total, dict(mouth="smile", brows="raised"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(0, 2, k), lerp(-6, -3, k), lerp(7.0, 6.6, k)), (lerp(0, 0.4, k), lerp(14, 12, k), 5.0))
    return update


def shot_eyes(total):
    """Close on his face in the window light: one tear, and a faint smile."""
    _deck()
    lm = cast.build("LAST_MAN", expr=dict(mouth="flat", brows="sad"))
    tl = tears(lm, "tear")
    W.area((0, 22, 8), (math.radians(90), 0, math.pi), 160, 10, (0.75, 0.85, 1.0))
    cam = W.camera((1.6, 19.5, 6.4), (0.5, 11.2, 6.2), lens=34, fstop=3.0)
    W.freeze_static([lm["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(lm, 0.5, 11.2, math.pi)
        anim.stand_pose(lm, t)
        lm["head"].rotation_euler = (-0.08, 0, 0.0)
        set_tears(tl, lm, smooth((u - 0.15) / 0.2), t)
        expr_at(lm, "LAST_MAN", t, [(0, dict(mouth="flat", brows="sad")), (0.55 * total, dict(mouth="smile", brows="soft"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(1.6, 1.0, k), lerp(19.5, 18.0, k), lerp(6.4, 6.3, k)), (0.5, 11.2, 6.2))
    return update


def shot_launch(total):
    """The capsule slips from the ring, its engine a tiny warm spark, and dwindles toward an unknown star."""
    space()
    station(True)
    cap = capsule("cap", (0, 0, 0), rot=(0, 0, 0), s=1.4, glow=True)
    trail = W.point((0, 0, 0), 2000, (1.0, 0.85, 0.65), 1.0)
    cam = W.camera((60, 90, 40), (0, -40, 10), lens=30)
    W.freeze_static([cap, trail])
    p0 = (0.0, 16.0, 18.0)
    d = [STAR[i] - p0[i] for i in range(3)]
    n = math.sqrt(sum(c * c for c in d))
    d = [c / n for c in d]

    def update(t):
        u = t / max(total, 0.1)
        s = (smooth(u / 0.5) * 0.25 + max(0.0, u - 0.2) ** 1.6) * n * 0.9
        pos = tuple(p0[i] + d[i] * s for i in range(3))
        cap.location = pos
        cap.rotation_euler = (-math.acos(d[2]), 0, -math.atan2(d[0], d[1]))
        trail.location = pos
        trail.data.energy = lerp(2000, 600, u)
        k = smooth(u)
        W.aim(cam, (lerp(60, 50, k), lerp(90, 110, k), lerp(40, 46, k)), (lerp(0, pos[0] * 0.5, k), lerp(-40, pos[1] * 0.5, k), lerp(10, pos[2] * 0.5, k)))
    return update


def shot_last(total):
    """He stands at the window; the capsule's spark fades among the stars; we pull far back until the station is tiny."""
    _deck()
    lm = cast.build("LAST_MAN", expr=dict(mouth="smile", brows="soft"))
    W.area((0, 22, 8), (math.radians(90), 0, math.pi), 120, 10, (0.75, 0.85, 1.0))
    spark = W.sphere("spark", 1.2, (-60, -400, 20), W.mat_emit((255, 220, 170), 40.0), 2)
    own_emit(spark, (255, 220, 170), 40.0)
    cam = W.camera((2, 26, 6.6), (0.5, 10.4, 5.6), lens=32)
    W.freeze_static([lm["root"], spark])
    st = {}
    cx, cy, cz = RING_C

    def update(t):
        u = t / max(total, 0.1)
        anim.place(lm, 0.5, 11.2, math.pi)
        anim.stand_pose(lm, t)
        lm["head"].rotation_euler = (-0.05, 0, 0)
        set_emit(spark, lerp(40.0, 0.0, smooth((u - 0.3) / 0.5)))
        expr_at(lm, "LAST_MAN", t, [(0, dict(mouth="smile", brows="soft"))], st)
        k = smooth((u - 0.12) / 0.85)
        R = lerp(16, 520, k ** 1.6)
        pos = (lerp(2, 160, k), 10 + R, lerp(6.6, 200, k))
        tgt = (lerp(0.5, cx, k), lerp(10.4, cy, k), lerp(5.6, cz, k))
        W.aim(cam, pos, tgt)
    return update


SHOTS = {"station": shot_station, "pod": shot_pod, "archive": shot_archive, "dish": shot_dish, "flat": shot_flat,
         "ask": shot_ask, "gaze": shot_gaze, "lullaby": shot_lullaby, "wedding": shot_wedding, "capsule": shot_capsule,
         "record": shot_record, "montage": shot_montage, "eyes": shot_eyes, "launch": shot_launch, "last": shot_last}
