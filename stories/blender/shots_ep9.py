"""Episode 9 - The Man Who Sold His Memories: same rules and look as the earlier episodes.

  * fixed cast: SELLER (worn navy overcoat, dark short hair, clean-shaven), MEM_CLERK (all-white suit, platinum
    slicked hair, a pale blue tie), OLD_MUM (mustard cardigan, grey bun), BUYER (plum blouse, long dark hair)
  * a memory is a small glowing vial; a memory being shown or erased is a soft warm picture that fades to nothing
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
from shots_ep1 import chair, expr_at, say, wall_with_window
from shots_ep3 import mat_curtain, tower
from shots_ep5 import city_night

GRADE = {}
TEX = cast.TEX_DIR
WARM = [(255, 186, 110), (255, 150, 140), (140, 220, 210), (250, 214, 120), (200, 170, 255)]


# ---------------------------------------------------------------- pictures
def _png(name, draw, size):
    p = os.path.join(TEX, name)
    if os.path.exists(p):
        return p
    from PIL import Image
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    draw(im)
    im.save(p)
    return p


def _soft_edges(im, r=40):
    """Rounded, feathered alpha so a picture floats like a memory."""
    from PIL import Image, ImageDraw, ImageFilter
    w, h = im.size
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([r, r, w - r, h - r], r, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(r * 0.6))
    im.putalpha(m)
    return im


def _figure(im, who, x, y, s, mouth="smile", brows="soft"):
    """Paste a small Roblox-style figure (face from the cast, plain torso) into a picture."""
    from PIL import Image, ImageDraw
    sp = cast.CAST[who]
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x - 0.75 * s, y + 0.95 * s, x + 0.75 * s, y + 2.4 * s], int(0.12 * s), fill=sp["top"] + (255,))
    d.rounded_rectangle([x - 1.15 * s, y + 0.98 * s, x - 0.78 * s, y + 2.1 * s], int(0.1 * s), fill=sp["top"] + (255,))
    d.rounded_rectangle([x + 0.78 * s, y + 0.98 * s, x + 1.15 * s, y + 2.1 * s], int(0.1 * s), fill=sp["top"] + (255,))
    face = Image.open(cast.face_png(who, mouth=mouth, brows=brows)).convert("RGBA").resize((int(s), int(s)))
    head = Image.new("RGBA", (int(s), int(s)), sp["skin"] + (255,))
    head.alpha_composite(face)
    im.alpha_composite(head, (int(x - s / 2), int(y - 0.05 * s)))
    hc = sp["hair"] + (255,)
    d.rectangle([x - s / 2, y - 0.16 * s, x + s / 2, y + 0.04 * s], fill=hc)
    if sp.get("hair_style") == "bun":
        d.ellipse([x - 0.22 * s, y - 0.42 * s, x + 0.22 * s, y - 0.06 * s], fill=hc)


def memory_png(kind):
    def draw(im):
        from PIL import ImageDraw
        d = ImageDraw.Draw(im)
        w, h = im.size
        if kind == "beach":
            for y in range(h):
                u = y / h
                c = (int(255 - 40 * u), int(170 + 40 * u), int(120 + 90 * u)) if u < 0.55 else \
                    ((60, 130, 170) if u < 0.72 else (236, 214, 170))
                d.line([(0, y), (w, y)], fill=c + (255,))
            d.ellipse([w * 0.6, h * 0.32, w * 0.76, h * 0.48], fill=(255, 236, 170, 255))
            d.rectangle([w * 0.16, h * 0.6, w * 0.19, h * 0.84], fill=(120, 80, 50, 255))
            d.pieslice([w * 0.06, h * 0.52, w * 0.3, h * 0.7], 180, 360, fill=(230, 80, 70, 255))
        elif kind == "school":
            d.rectangle([0, 0, w, h * 0.6], fill=(150, 196, 236, 255))
            d.rectangle([0, h * 0.6, w, h], fill=(170, 160, 150, 255))
            d.rectangle([w * 0.12, h * 0.24, w * 0.88, h * 0.66], fill=(176, 84, 62, 255))
            for i in range(6):
                for j in range(2):
                    x = w * (0.17 + i * 0.12)
                    y = h * (0.3 + j * 0.16)
                    d.rectangle([x, y, x + w * 0.07, y + h * 0.1], fill=(236, 240, 246, 255))
            d.rectangle([w * 0.46, h * 0.5, w * 0.54, h * 0.66], fill=(90, 60, 40, 255))
            _figure(im, "KID_A", w * 0.3, h * 0.62, h * 0.14, "big_smile", "raised")
        elif kind == "summer":
            d.rectangle([0, 0, w, h * 0.55], fill=(140, 200, 246, 255))
            d.rectangle([0, h * 0.55, w, h], fill=(110, 170, 80, 255))
            d.ellipse([w * 0.08, h * 0.08, w * 0.22, h * 0.24], fill=(255, 240, 170, 255))
            _figure(im, "KID_A", w * 0.32, h * 0.4, h * 0.18, "big_smile", "raised")
            _figure(im, "KID_B", w * 0.62, h * 0.42, h * 0.18, "big_smile", "soft")
        elif kind == "mother":
            for y in range(h):
                u = y / h
                d.line([(0, y), (w, y)], fill=(int(250 - 30 * u), int(220 - 40 * u), int(180 - 50 * u), 255))
            d.rectangle([w * 0.1, h * 0.7, w * 0.9, h * 0.76], fill=(150, 104, 70, 255))
            d.rectangle([w * 0.1, h * 0.58, w * 0.9, h * 0.62], fill=(150, 104, 70, 255))
            for x in (0.16, 0.84):
                d.rectangle([w * (x - 0.02), h * 0.76, w * (x + 0.02), h * 0.92], fill=(70, 60, 56, 255))
            _figure(im, "OLD_MUM", w * 0.36, h * 0.28, h * 0.2, "big_smile", "soft")
            _figure(im, "SELLER", w * 0.64, h * 0.28, h * 0.2, "big_smile", "soft")
        _soft_edges(im, 36)
    return _png(f"ep9_mem_{kind}.png", draw, (720, 540))


def mat_fade(path, strength=2.4):
    """Emissive picture whose opacity can be animated: returns (material, value socket)."""
    m = bpy.data.materials.new("fade_" + os.path.basename(path))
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


def memory_panel(name, kind, loc, w=7.2, rot=(math.pi / 2, 0, 0)):
    m, fade = mat_fade(memory_png(kind))
    p = W.plane(name, w, w * 0.75, loc, m, rot=rot)
    return p, fade


def framed_photo(name, who, loc, rot, size=2.4, mouth="smile", brows="soft", single=True):
    """A picture frame with a portrait of one cast member (or a stranger)."""
    def draw(im):
        from PIL import ImageDraw
        d = ImageDraw.Draw(im)
        w, h = im.size
        for y in range(h):
            u = y / h
            d.line([(0, y), (w, y)], fill=(int(214 - 30 * u), int(206 - 30 * u), int(190 - 30 * u), 255))
        _figure(im, who, w / 2, h * 0.24, h * 0.36, mouth, brows)
    path = _png(f"ep9_photo_{who}_{mouth}.png", draw, (360, 450))
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    root.location = loc
    root.rotation_euler = rot
    W.box(name + "_fr", (size + 0.4, 0.2, size * 1.25 + 0.4), (0, 0.05, 0), W.mat_wood((60, 44, 34), planks=False), 0.04,
          parent=root)
    W.plane(name + "_pic", size, size * 1.25, (0, -0.07, 0), cast.mat_decal(path), rot=(math.pi / 2, 0, 0)).parent = root
    return root


def vial(name, loc, col, parent=None, r=0.28, h=1.0):
    W.cyl(name, r, h, loc, W.mat_emit(col, 3.2), 16, parent=parent)
    W.cyl(name + "_cap", r * 1.05, 0.18, (loc[0], loc[1], loc[2] + h / 2 + 0.09), W.mat_metal((200, 200, 204), 0.2), 16,
          parent=parent)


def tears(rig, name):
    """Two tear drops on the face decal; returns them (move them with set_tears)."""
    H = rig["H"]
    m = cast.mat_plastic((190, 226, 250), rough=0.05, coat=1.0)
    out = []
    for sx in (-1, 1):
        t = W.box(f"{name}{sx}", (0.05 * H, 0.03 * H, 0.09 * H), (sx * 0.2 * H, -0.5 * H - 0.02, 0.45 * H), m, 0.02 * H,
                  parent=rig["head"])
        t["sx"] = sx
        out.append(t)
    return out


def set_tears(tl, rig, k, t):
    """k: 0 no tears .. 1 flowing; drops slide down the cheeks and loop."""
    H = rig["H"]
    for i, d in enumerate(tl):
        if k <= 0.01:
            d.scale = (0.0001, 0.0001, 0.0001)
            continue
        ph = ((t * 0.35 + i * 0.47) % 1.0)
        d.scale = (0.05 * H * k, 0.03 * H, 0.09 * H * k)
        d.location = (d["sx"] * 0.2 * H, -0.5 * H - 0.02, lerp(0.44, 0.12, ph) * H)


def paper(name, loc, rot=(0, 0, 0)):
    W.box(name, (2.0, 2.6, 0.04), loc, cast.mat_plastic((246, 244, 238), rough=0.8, coat=0), 0.0, rot=rot)
    for i in range(6):
        W.box(f"{name}_l{i}", (1.4, 0.06, 0.01), (loc[0], loc[1] + 0.9 - i * 0.3, loc[2] + 0.03),
              cast.mat_plastic((150, 150, 156), rough=0.8, coat=0), 0.0, rot=rot)


def pen(name, rig):
    """A slim pen in his right hand."""
    sc = rig["scale"]
    p = W.cyl(name, 0.08, 1.1, (0, -0.35 * sc, -2.0 * sc), W.mat_metal((30, 30, 34), 0.25), 12, rot=(0.9, 0, 0),
              parent=rig["arm_r"])
    return p


# ---------------------------------------------------------------- sets
def store():
    """The memory company: a bright white hall, walls of glowing vials, a glass counter running front to back."""
    W.sky(30, 160, strength=0.3, sun=False)
    bpy.context.scene.view_settings.exposure = -0.3
    W.box("floor", (70, 60, 1.0), (0, 4, -0.5), cast.mat_plastic((236, 236, 234), rough=0.12, coat=0.8))
    wall = W.mat_plaster((242, 242, 240))
    W.box("back", (70, 1.0, 18), (0, 18, 9), wall)
    W.box("left", (1.0, 60, 18), (-20, 4, 9), wall)
    W.box("right", (1.0, 60, 18), (20, 4, 9), wall)
    W.box("ceil", (70, 60, 1.0), (0, 4, 18.5), wall)
    rnd = random.Random(9)
    for row, z in enumerate((3.2, 6.4, 9.6, 12.8)):
        W.box(f"shelf{row}", (34, 1.6, 0.2), (0, 17.0, z - 0.1), cast.mat_plastic((250, 250, 250), rough=0.2), 0.03)
        for i in range(22):
            x = -16 + i * 1.52 + rnd.uniform(-0.1, 0.1)
            vial(f"v{row}_{i}", (x, 16.9, z + 0.5), rnd.choice(WARM))
    for side in (-1, 1):
        for row, z in enumerate((3.2, 6.4, 9.6, 12.8)):
            W.box(f"sshelf{side}{row}", (1.6, 20, 0.2), (side * 19.0, 6, z - 0.1), cast.mat_plastic((250, 250, 250), rough=0.2), 0.03)
            for i in range(12):
                vial(f"sv{side}{row}_{i}", (side * 18.9, -2.5 + i * 1.5, z + 0.5), rnd.choice(WARM))
    # the glass counter, running front to back (customer on the left, clerk on the right)
    W.box("counter_base", (2.4, 9, 0.4), (0, 6, 0.2), cast.mat_plastic((250, 250, 250), rough=0.2), 0.05)
    W.box("counter_glass", (2.4, 9, 3.0), (0, 6, 1.9), W.mat_glass((220, 236, 244), 0.02), 0.05)
    W.box("counter_top", (2.6, 9.2, 0.2), (0, 6, 3.5), cast.mat_plastic((252, 252, 252), rough=0.15, coat=0.6), 0.05)
    for i in range(4):
        vial(f"cv{i}", (0, 3.2 + i * 1.9, 1.1), WARM[i % len(WARM)])
    W.area((0, 6, 17.8), (0, 0, 0), 2600, 22, (1.0, 0.98, 0.96))
    W.area((0, -22, 10), (math.radians(75), 0, 0), 900, 16, (0.94, 0.96, 1.0))


def house(morning=False):
    """His new house: a big modern living room, a long sideboard with photos, a wall picture."""
    if morning:
        W.sky(8, 120, strength=0.6, sun=True, sun_energy=3.0, sun_angle=1.6, sun_color=(1.0, 0.78, 0.6))
        bpy.context.scene.view_settings.exposure = -0.1
    else:
        W.sky(32, 140, strength=0.7, sun=True, sun_energy=3.6, sun_angle=1.6)
        bpy.context.scene.view_settings.exposure = -0.3
    W.box("floor", (60, 50, 1.0), (0, 4, -0.5), W.mat_wood((176, 150, 120)))
    wall = W.mat_plaster((236, 232, 226))
    wall_with_window(18, -30, 30, 16, -2, 26, 2, 14, wall, "hback")
    W.box("left", (1.0, 50, 16), (-12, 4, 8), wall)
    W.box("garden", (300, 100, 1), (0, 80, -0.6), W.mat_grass())
    for i, (x, y) in enumerate(((10, 50), (32, 64), (-6, 70))):
        W.tree(x, y, h=24, r=8, seed=900 + i)
    sofa = W.mat_fabric_soft((200, 196, 188))
    W.box("sofa_seat", (11, 3.8, 1.6), (10, 4, 1.1), sofa, 0.3)
    W.box("sofa_back", (11, 1.0, 3.0), (10, 6.4, 2.6), sofa, 0.3)
    W.box("rug", (18, 10, 0.08), (8, 0, 0.04), W.mat_fabric_soft((120, 110, 100)))
    # sideboard against the left wall with framed photos of people he no longer knows
    W.box("sideboard", (2.4, 12, 3.0), (-10.6, 4, 1.5), W.mat_wood((80, 58, 42), planks=False), 0.05)
    W.area((10, 30, 10), (math.radians(-90), 0, 0), 1400 if not morning else 1800, 16,
           (1.0, 0.95, 0.9) if not morning else (1.0, 0.8, 0.62))
    W.area((6, -20, 10), (math.radians(72), 0, math.radians(10)), 500, 14, (0.95, 0.96, 1.0))


def street_rain():
    """A cold city street at night, wet asphalt, one lamp, rain."""
    city_night(0.3)
    bpy.context.scene.view_settings.exposure = 0.9
    W.box("road", (200, 30, 0.2), (0, 26, 0.0), cast.mat_plastic((26, 28, 32), rough=0.08, coat=1.0))
    W.box("walk", (200, 16, 0.6), (0, 4, 0.0), W.mat_paving((96, 96, 100), 1.0))
    W.box("kerb", (200, 0.6, 0.7), (0, 12.2, 0.05), W.mat_plaster((130, 130, 132)))
    W.street_lamp(6, 11, lit=True, d=(-1, 0), energy=1300)
    W.area((2, -12, 9), (math.radians(70), 0, 0), 520, 10, (0.6, 0.7, 1.0))
    W.area((-8, 6, 10), (0, math.radians(-30), 0), 220, 6, (1.0, 0.8, 0.55))
    rnd = random.Random(3)
    drops = []
    m = W.mat_emit((200, 214, 236), 0.6)
    for i in range(170):
        x, y, z = rnd.uniform(-14, 14), rnd.uniform(-8, 22), rnd.uniform(0, 22)
        d = W.box(f"rain{i}", (0.035, 0.035, 1.3), (x, y, z), m, rot=(0.06, 0.04, 0))
        d["z0"] = z
        drops.append(d)
    return drops


def set_rain(drops, t, amount=1.0):
    for d in drops:
        z = (d["z0"] - t * 26.0) % 22.0
        d.location.z = z if amount > 0 else -50


# ---------------------------------------------------------------- shots
def shot_vault(total):
    """The memory store: walls of glowing vials. A buyer walks the shelves; the white-suited clerk waits."""
    store()
    cl = cast.build("MEM_CLERK", expr=dict(mouth="smile", brows="neutral"))
    by = cast.build("BUYER", expr=dict(mouth="smile", brows="raised"))
    cam = W.camera((-14, -18, 9), (0, 10, 6), lens=26, fstop=6.0)
    W.freeze_static([cl["root"], by["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(cl, 3.0, 7.0, yaw_to(-0.5, -1))
        anim.stand_pose(cl, t)
        anim.walk_path(by, [(-14, 12.0), (-3, 12.0), (-3, 12.0)], 1.3, t, face_end=yaw_to(0.2, 1))
        if not (by["root"].location.x < -3.05):
            by["head"].rotation_euler = (-0.2, 0, 0)
        expr_at(by, "BUYER", t, [(0, dict(mouth="smile", brows="raised"))], st)
        expr_at(cl, "MEM_CLERK", t, [(0, dict(mouth="smile", brows="neutral"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(-14, -2, k), lerp(-18, -16, k), lerp(9, 8, k)), (lerp(-4, 1, k), 10, lerp(6.5, 5.8, k)))
    return update


def shot_scan(total):
    """He lies back in a white chair under a blue scanner ring; above him a warm beach memory breaks into dust."""
    store()
    s = cast.build("SELLER", expr=dict(mouth="neutral", brows="soft", eyes="closed"))
    # reclining chair
    wht = cast.mat_plastic((248, 248, 248), rough=0.25, coat=0.6)
    W.box("rc_base", (2.4, 2.4, 1.6), (-8, -2, 0.8), wht, 0.2)
    W.box("rc_seat", (2.8, 4.0, 0.6), (-8, -2.4, 1.9), wht, 0.25)
    W.box("rc_back", (2.8, 4.2, 0.6), (-8, 1.0, 3.2), wht, 0.25, rot=(math.radians(-40), 0, 0))
    ring = W.cyl("ring", 2.4, 0.3, (-8, 1.2, 7.2), W.mat_emit((120, 190, 255), 6.0), 48)
    W.cyl("ring_in", 2.0, 0.34, (-8, 1.2, 7.2), cast.mat_plastic((240, 240, 244), rough=0.2), 48)
    W.point((-8, 1.2, 6.6), 120, (0.5, 0.7, 1.0), 0.6)
    pic, fade = memory_panel("mem", "beach", (-8, 3.6, 10.8), w=6.0)
    rnd = random.Random(4)
    dust = []
    dm = W.mat_emit((255, 210, 150), 4.0)
    for i in range(60):
        d = W.box(f"dust{i}", (0.12, 0.12, 0.12), (0, 0, -50), dm)
        d["p"] = (rnd.uniform(-3, 3), rnd.uniform(-2.2, 2.2), rnd.uniform(0, 1), rnd.uniform(0.6, 1.4))
        dust.append(d)
    cam = W.camera((-1, -12, 7.5), (-8, 2, 6.5), lens=28, fstop=5.0)
    W.freeze_static([s["root"], pic] + dust)
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        # lying back on the tilted chair: rotate the whole figure back a little, legs forward
        anim.place(s, -8, -0.9, 0.0, z=0.0)
        anim.sit_pose(s, 2.15, t)
        s["torso"].rotation_euler = (math.radians(-36), 0, 0)
        s["arm_l"].rotation_euler = (-0.2, 0, 0.12)
        s["arm_r"].rotation_euler = (-0.2, 0, -0.12)
        dis = smooth((u - 0.2) / 0.65)
        fade.default_value = 1.0 - dis
        for d in dust:
            px, pz, ph, sp = d["p"]
            a = max(0.0, dis * 1.4 - ph * 0.4)
            if a <= 0 or dis >= 0.999:
                d.location = (0, 0, -50)
                continue
            d.location = (-8 + px * (1 + 0.6 * a), 3.5 - 0.3 * a, 10.8 + pz + sp * 4.0 * a)
            sc = max(0.05, 1.0 - a)
            d.scale = (0.12 * sc, 0.12 * sc, 0.12 * sc)
        expr_at(s, "SELLER", t, [(0, dict(mouth="neutral", brows="soft", eyes="closed"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(-1, -3, k), lerp(-12, -11, k), lerp(7.5, 8.5, k)), (-8, 2, lerp(6.5, 7.6, k)))
    return update


def _desk_pair(seller_x=-3.2, clerk_x=3.2):
    """A small white desk between them (customer on the left, clerk on the right)."""
    W.box("desk", (5.4, 3.4, 0.25), (0, 2, 3.4), cast.mat_plastic((250, 250, 250), rough=0.15, coat=0.6), 0.05)
    W.box("desk_leg", (4.6, 0.4, 3.2), (0, 3.4, 1.6), cast.mat_plastic((240, 240, 240), rough=0.2), 0.05)
    chair(seller_x, 2, math.pi / 2, "ch_s")
    chair(clerk_x, 2, -math.pi / 2, "ch_c")


def shot_sign(total):
    """He signs, one form after another, while behind them his memories light up and fade: beach, school, summer."""
    store()
    _desk_pair()
    s = cast.build("SELLER", expr=dict(mouth="flat", brows="soft"))
    cl = cast.build("MEM_CLERK", expr=dict(mouth="smile", brows="neutral"))
    pen(f"pen", s)
    paper("form", (-0.9, 1.8, 3.55), (0, 0, 0.1))
    mems = [memory_panel(f"m{i}", k, (lerp(-7.5, 7.5, i / 2), 12.0, 9.6), w=7.0) for i, k in enumerate(("beach", "school", "summer"))]
    cam = W.camera((-2, -14, 7.2), (0, 6, 6.2), lens=28, fstop=5.0)
    W.freeze_static([s["root"], cl["root"]] + [p for p, _ in mems])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(s, -3.2, 2, yaw_to(1, -0.15))
        anim.sit_pose(s, 1.95, t)
        anim.place(cl, 3.2, 2, yaw_to(-1, -0.15))
        anim.sit_pose(cl, 1.95, t)
        # writing: right forearm on the desk, a small scribble motion
        s["arm_r"].rotation_euler = (-1.25, 0, -0.35 + 0.06 * math.sin(t * 9.0))
        s["arm_l"].rotation_euler = (-1.1, 0, 0.2)
        s["head"].rotation_euler = (0.35, 0, -0.2)
        cl["arm_l"].rotation_euler = (-1.0, 0, 0.05)
        cl["arm_r"].rotation_euler = (-1.0, 0, -0.05)
        for i, (p, f) in enumerate(mems):
            a = (i + 0.3) / 3.4
            on = smooth((u - (a - 0.22)) / 0.08)
            off = smooth((u - (a + 0.02)) / 0.12)
            f.default_value = on * (1 - off)
        expr_at(s, "SELLER", t, [(0, dict(mouth="flat", brows="soft"))], st)
        expr_at(cl, "MEM_CLERK", t, [(0, dict(mouth="smile", brows="neutral"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(-2, 2, k), lerp(-14, -12.5, k), lerp(7.2, 7.0, k)), (0, 6, 6.2))
    return update


def shot_house(total):
    """His beautiful new house. He stops at the sideboard, picks up a photo of strangers and frowns at it."""
    house()
    s = cast.build("SELLER", expr=dict(mouth="neutral", brows="neutral"))
    for i, (who, y) in enumerate((("OLD_FRIEND", 0.2), ("KID_B", 3.2), ("YOUNG_2", 7.2))):
        framed_photo(f"ph{i}", who, (-10.6, y, 4.3), (0, 0.0, math.pi / 2 - 0.25), size=1.5)
    held = framed_photo("held", "KID_A", (0, 0, 0), (0, 0, 0), size=1.3)
    cam = W.camera((6, -14, 7.0), (-2, 1, 5.2), lens=28, fstop=4.0)
    W.freeze_static([s["root"], held])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        path = [(1.0, -1.0), (-6.8, 4.6)]
        anim.walk_path(s, path, 1.5, t, face_end=yaw_to(-0.6, -1))
        te = math.dist(*path) / 1.5
        pick = smooth((t - te - 0.4) / 0.8)
        if pick > 0:
            s["arm_l"].rotation_euler = (lerp(0, -1.0, pick), 0, lerp(0.05, -0.35, pick))
            s["arm_r"].rotation_euler = (lerp(0, -1.0, pick), 0, lerp(-0.05, 0.35, pick))
            s["head"].rotation_euler = (lerp(0, 0.42, pick), 0, 0)
        # the picture: on the sideboard, then in his hands
        rx, ry, rz = s["root"].location
        yaw = s["root"].rotation_euler.z
        fx, fy = -math.sin(yaw), -math.cos(yaw)
        if pick < 0.5:
            held.location = (-10.0, 5.4, 3.75)
            held.rotation_euler = (0, 0, math.pi / 2 - 0.25)
        else:
            held.location = (rx + fx * 2.0, ry + fy * 2.0, 3.0)
            held.rotation_euler = (math.radians(-35), 0, yaw + math.pi)
        expr_at(s, "SELLER", t, [(0, dict(mouth="neutral", brows="neutral")), (0.66 * total, dict(mouth="frown", brows="sad"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(6, -3, k), lerp(-14, -9.5, k), lerp(7.0, 6.4, k)), (lerp(-2, -6.6, k), lerp(1, 4.2, k), 5.2))
    return update


def shot_offer(total):
    """Back at the counter. The clerk lifts one glowing vial; over it hangs the memory: him and his mother on a bench."""
    store()
    s = cast.build("SELLER", expr=dict(mouth="neutral", brows="soft"))
    cl = cast.build("MEM_CLERK", expr=dict(mouth="smile", brows="neutral"))
    v = bpy.data.objects.new("held_vial", None)
    bpy.context.scene.collection.objects.link(v)
    vial("hv", (0, 0, 0), (255, 200, 130), parent=v, r=0.34, h=1.2)
    W.point((0, 0, 0), 60, (1.0, 0.75, 0.5), 0.3).parent = v
    pic, fade = memory_panel("mem", "mother", (0, 5.0, 9.4), w=6.4, rot=(math.pi / 2, 0, 0))
    cam = W.camera((-2, -12, 7.0), (0, 6, 6.6), lens=28, fstop=5.0)
    W.freeze_static([s["root"], cl["root"], v, pic])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(s, -2.6, 4.6, yaw_to(1, -0.3))
        anim.stand_pose(s, t)
        anim.place(cl, 2.6, 6.6, yaw_to(-0.6, -1))
        anim.stand_pose(cl, t)
        lift = smooth((u - 0.25) / 0.15)
        cl["arm_l"].rotation_euler = (lerp(0, -2.3, lift), 0, lerp(0.05, -0.2, lift))
        hx, hy, hz = anim.hand_world(cl, "arm_l")
        v.location = (hx, hy, hz + 0.6)
        fade.default_value = smooth((u - 0.5) / 0.12)
        say(cl, t, 0.3 * total, 0.55 * total, 0.5)
        s["head"].rotation_euler = (lerp(0, -0.25, smooth((u - 0.5) / 0.1)), 0, 0)
        expr_at(s, "SELLER", t, [(0, dict(mouth="neutral", brows="soft")), (0.58 * total, dict(mouth="open", brows="sad"))], st)
        expr_at(cl, "MEM_CLERK", t, [(0, dict(mouth="smile", brows="neutral"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(-2, 1.5, k), lerp(-12, -10, k), lerp(7.0, 7.6, k)), (0, 6, lerp(6.6, 7.6, k)))
    return update


def shot_pen(total):
    """At the desk: his pen hovers over the contract. He hesitates... then signs."""
    store()
    _desk_pair()
    s = cast.build("SELLER", expr=dict(mouth="frown", brows="sad"))
    cl = cast.build("MEM_CLERK", expr=dict(mouth="smile", brows="neutral"))
    pen("pen", s)
    paper("contract", (-0.9, 1.8, 3.55), (0, 0, 0.1))
    vial("cvial", (0.9, 1.0, 4.15), (255, 200, 130), r=0.3, h=1.0)
    cam = W.camera((6, -9, 7.0), (-1.5, 2.2, 4.8), lens=30, fstop=3.5)
    W.freeze_static([s["root"], cl["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(s, -3.2, 2, yaw_to(1, -0.15))
        anim.sit_pose(s, 1.95, t)
        anim.place(cl, 3.2, 2, yaw_to(-1, -0.15))
        anim.sit_pose(cl, 1.95, t)
        sign = smooth((u - 0.62) / 0.08)
        hover = 0.08 * math.sin(t * 3.0) * (1 - sign)
        s["arm_r"].rotation_euler = (lerp(-1.45, -1.25, sign) + hover, 0, -0.35 + 0.08 * math.sin(t * 10.0) * sign)
        s["arm_l"].rotation_euler = (-1.1, 0, 0.2)
        s["head"].rotation_euler = (lerp(0.15, 0.4, sign), 0, lerp(-0.25, -0.2, sign))
        cl["arm_l"].rotation_euler = (-1.0, 0, 0.05)
        cl["arm_r"].rotation_euler = (-1.0, 0, -0.05)
        expr_at(s, "SELLER", t, [(0, dict(mouth="frown", brows="sad")), (0.62 * total, dict(mouth="flat", brows="sad"))], st)
        expr_at(cl, "MEM_CLERK", t, [(0, dict(mouth="smile", brows="neutral"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(6, 4.5, k), lerp(-9, -7.5, k), lerp(7.0, 6.6, k)), (lerp(-1.5, -2.2, k), 2.2, lerp(4.8, 5.0, k)))
    return update


def shot_photo(total):
    """Morning in the house. On the wall, a photo of a smiling grey-haired woman. He doesn't know her - and he cries."""
    house(morning=True)
    s = cast.build("SELLER", expr=dict(mouth="neutral", brows="neutral"))
    framed_photo("mum", "OLD_MUM", (-11.4, -1.0, 7.0), (0, 0, math.pi / 2), size=2.6, mouth="big_smile")
    tl = tears(s, "tear")
    cam = W.camera((-9.8, -8.5, 7.2), (-11.2, -1.0, 7.0), lens=28, fstop=3.5)
    W.freeze_static([s["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(s, -5.0, 2.5, yaw_to(-1, -0.6))
        anim.stand_pose(s, t)
        s["head"].rotation_euler = (-0.18, 0, lerp(0.0, -0.25, smooth((u - 0.5) / 0.2)))
        cry = smooth((u - 0.5) / 0.15)
        set_tears(tl, s, cry, t)
        s["arm_l"].rotation_euler = (0, 0, 0.05)
        expr_at(s, "SELLER", t, [(0, dict(mouth="neutral", brows="neutral")), (0.25 * total, dict(mouth="flat", brows="raised")),
                                 (0.5 * total, dict(mouth="frown", brows="sad"))], st)
        k = smooth(u)
        p = smooth((u - 0.12) / 0.3)
        W.aim(cam, (lerp(-9.8, -9.2, k), lerp(-8.5, -6.0, k), lerp(7.2, 6.6, k)),
              (lerp(-11.2, -5.0, p), lerp(-1.0, 2.5, p), lerp(7.0, 5.6, p)))
    return update


def shot_counter(total):
    """He slams his hands on the glass counter. The clerk, perfectly calm, shakes her head."""
    store()
    s = cast.build("SELLER", expr=dict(mouth="open", brows="angry"))
    cl = cast.build("MEM_CLERK", expr=dict(mouth="flat", brows="neutral"))
    cam = W.camera((-4, -11, 6.6), (0, 5.2, 5.6), lens=28, fstop=4.0)
    W.freeze_static([s["root"], cl["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.walk_path(s, [(-7, -3), (-2.3, 4.0)], 2.6, t, run=True, face_end=yaw_to(1, -0.25))
        lean = smooth((t - 3.0) / 0.4)
        if t > 3.0:
            s["arm_l"].rotation_euler = (lerp(0, -1.2, lean), 0, 0.15)
            s["arm_r"].rotation_euler = (lerp(0, -1.2, lean), 0, -0.15)
            s["torso"].rotation_euler = (lerp(0, 0.18, lean), 0, 0)
        anim.place(cl, 2.4, 5.4, yaw_to(-0.7, -1))
        anim.stand_pose(cl, t)
        shake = smooth((u - 0.7) / 0.06) * (1 - smooth((u - 0.86) / 0.06))
        cl["head"].rotation_euler = (0, 0, 0.3 * math.sin(t * 7.0) * shake)
        say(s, t, 0.3 * total, 0.5 * total, 0.8)
        expr_at(s, "SELLER", t, [(0, dict(mouth="open", brows="angry")), (0.75 * total, dict(mouth="frown", brows="sad"))], st)
        expr_at(cl, "MEM_CLERK", t, [(0, dict(mouth="flat", brows="neutral")), (0.86 * total, dict(mouth="smile", brows="neutral"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(-4, -1, k), lerp(-11, -9.5, k), lerp(6.6, 6.4, k)), (0, 5.0, 5.6))
    return update


def shot_rain(total):
    """Night, rain. He stands alone on the pavement with a thick envelope of money, then the camera rises away."""
    drops = street_rain()
    s = cast.build("SELLER", expr=dict(mouth="frown", brows="sad"))
    env = W.box("envelope", (1.0, 0.25, 1.5), (0, 0, 0), cast.mat_plastic((216, 196, 150), rough=0.7, coat=0), 0.05)
    cam = W.camera((2, -8, 6.0), (0, 4, 5.4), lens=30, fstop=3.5)
    W.freeze_static([s["root"], env] + drops)
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        set_rain(drops, t)
        anim.place(s, 0, 4, yaw_to(0.1, -1))
        anim.stand_pose(s, t)
        s["arm_r"].rotation_euler = (-0.55, 0, -0.05)
        s["head"].rotation_euler = (lerp(0.35, 0.05, smooth((u - 0.45) / 0.2)), 0, 0)
        hx, hy, hz = anim.hand_world(s, "arm_r")
        env.location = (hx, hy - 0.5, hz + 0.1)
        env.rotation_euler = (math.radians(30), 0, 0)
        expr_at(s, "SELLER", t, [(0, dict(mouth="frown", brows="sad"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(2, 5, k), lerp(-8, -20, k), lerp(6.0, 14, k)), (0, lerp(4, 6, k), lerp(5.4, 5.0, k)))
    return update


SHOTS = {"vault": shot_vault, "scan": shot_scan, "sign": shot_sign, "house": shot_house, "offer": shot_offer,
         "pen": shot_pen, "photo": shot_photo, "counter": shot_counter, "rain": shot_rain}
