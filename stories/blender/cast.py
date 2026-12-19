"""The cast of İnsanlık Deneyi #1, built in Blender as blocky plastic figures.

Every character has a fixed look (colours, clothes, hair, face), so they stay the same
in every shot. Run inside Blender's Python (`import bpy`). Blender is Z-up; a figure faces -Y.
"""
import math
import os

import bpy
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
TEX_DIR = os.path.join(HERE, "..", "..", "cache", "blender_tex")
os.makedirs(TEX_DIR, exist_ok=True)

# ----------------------------------------------------------------- the cast
# colours are sRGB 0-255; every character has its own palette so nobody can be mixed up
CAST = {
    "MAN": dict(label="The honest man", skin=(232, 186, 148), top=(112, 116, 124), top_kind="sweater",
                legs=(38, 50, 92), shoes=(70, 48, 34), hair=(34, 27, 24), hair_style="short"),
    "WIFE": dict(label="His wife", skin=(238, 198, 162), top=(120, 162, 124), top_kind="dress",
                 legs=(120, 162, 124), shoes=(150, 104, 74), hair=(118, 64, 38), hair_style="long",
                 lashes=True, skirt=True),
    "BOSS": dict(label="The boss", skin=(228, 184, 146), top=(32, 32, 38), top_kind="suit",
                 legs=(30, 30, 36), shoes=(18, 18, 20), hair=(156, 156, 158), hair_style="slick"),
    "FRIEND": dict(label="Best friend", skin=(242, 202, 168), top=(232, 176, 36), top_kind="hoodie",
                   legs=(44, 42, 46), shoes=(236, 236, 236), hair=(206, 100, 36), hair_style="curly"),
    "BOY": dict(label="The boy", skin=(236, 192, 154), top=(122, 78, 46), top_kind="jacket",
                legs=(94, 124, 176), shoes=(92, 60, 38), hair=(96, 60, 38), hair_style="cap",
                cap=(46, 70, 156), blush=True, scale=0.64, head_scale=1.22),
    "COWORKER_1": dict(label="Coworker", skin=(222, 176, 136), top=(196, 214, 236), top_kind="shirt",
                       legs=(64, 64, 74), shoes=(30, 30, 30), hair=(84, 52, 34), hair_style="short",
                       glasses=True),
    "COWORKER_2": dict(label="Coworker", skin=(190, 140, 104), top=(156, 124, 178), top_kind="blouse",
                       legs=(64, 64, 74), shoes=(30, 30, 30), hair=(36, 28, 26), hair_style="long", lashes=True),
    # passers-by: muted colours that never match the main cast
    "PASSER_1": dict(label="Passer-by", skin=(214, 168, 128), top=(150, 46, 44), top_kind="blouse",
                     legs=(40, 40, 46), shoes=(30, 24, 22), hair=(70, 44, 30), hair_style="long", lashes=True),
    "PASSER_2": dict(label="Passer-by", skin=(176, 126, 92), top=(62, 84, 62), top_kind="jacket",
                     legs=(96, 88, 74), shoes=(50, 40, 32), hair=(28, 24, 22), hair_style="short"),
    "PASSER_3": dict(label="Passer-by", skin=(236, 196, 164), top=(156, 120, 82), top_kind="sweater",
                     legs=(80, 72, 62), shoes=(40, 32, 28), hair=(208, 206, 200), hair_style="slick"),
}


def lin(c):
    """sRGB 0-255 -> linear 0-1 (Blender colour inputs are linear)."""
    def f(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), 1.0)


# ------------------------------------------------------------- textures (PIL)
S = 1024  # drawn large, downscaled for smooth edges


def _save(im, name):
    p = os.path.join(TEX_DIR, name)
    im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(p)
    return p


def face_png(who, mouth="neutral", brows="neutral", eyes="open"):
    sp = CAST[who]
    name = f"face_{who}_{mouth}_{brows}_{eyes}.png"
    p = os.path.join(TEX_DIR, name)
    if os.path.exists(p):
        return p
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S / 256
    dark = (38, 26, 22, 255)
    if sp.get("beard"):
        # short, neatly trimmed beard: thin jawline + small chin + light moustache,
        # drawn on its own layer, softened and semi-transparent (stubble look)
        bl = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bl)
        bc = sp["beard"] + (255,)
        # jawline band: thin sideburns widening gently into a short, rounded chin
        bd.polygon([(4 * k, 150 * k), (16 * k, 150 * k), (24 * k, 204 * k), (62 * k, 236 * k),
                    (194 * k, 236 * k), (232 * k, 204 * k), (240 * k, 150 * k), (252 * k, 150 * k),
                    (252 * k, 220 * k), (210 * k, 256 * k), (46 * k, 256 * k), (4 * k, 220 * k)], fill=bc)
        # small chin patch under the lower lip
        bd.rounded_rectangle([112 * k, 226 * k, 144 * k, 246 * k], int(10 * k), fill=bc)
        # thin moustache, slightly curved ends
        bd.rounded_rectangle([102 * k, 166 * k, 154 * k, 175 * k], int(5 * k), fill=bc)
        bl = bl.filter(ImageFilter.GaussianBlur(0.7 * k))
        a = bl.getchannel("A").point(lambda v: int(v * 0.92))
        bl.putalpha(a)
        im.alpha_composite(bl)
    ey = 104
    for cx in (78, 178):
        if eyes in ("closed", "happy"):
            if eyes == "happy":
                d.arc([(cx - 24) * k, (ey - 8) * k, (cx + 24) * k, (ey + 30) * k], 200, 340, fill=dark, width=int(9 * k))
            else:
                d.line([(cx - 22) * k, (ey + 8) * k, (cx + 22) * k, (ey + 8) * k], fill=dark, width=int(8 * k))
        else:
            d.rounded_rectangle([(cx - 22) * k, (ey - 20) * k, (cx + 22) * k, (ey + 26) * k], int(14 * k),
                                fill=(250, 250, 247, 255))
            d.ellipse([(cx - 15) * k, (ey - 12) * k, (cx + 15) * k, (ey + 24) * k], fill=(96, 62, 36, 255))
            d.ellipse([(cx - 8) * k, (ey - 2) * k, (cx + 8) * k, (ey + 16) * k], fill=(20, 14, 12, 255))
            d.ellipse([(cx - 12) * k, (ey - 9) * k, (cx - 3) * k, (ey + 0) * k], fill=(255, 255, 255, 255))
            if sp.get("lashes"):
                d.line([(cx - 24) * k, (ey - 18) * k, (cx + 24) * k, (ey - 22) * k], fill=dark, width=int(5 * k))
    # brows: (outer dy, inner dy)
    br = {"neutral": (0, 0), "sad": (6, -10), "angry": (-8, 10), "raised": (-10, -10), "soft": (2, -4)}[brows]
    bcol = (sp.get("beard") or sp["hair"]) + (255,)
    for cx, sgn in ((78, 1), (178, -1)):
        d.line([((cx - 24 * sgn) * k, (62 + br[0]) * k), ((cx + 24 * sgn) * k, (62 + br[1]) * k)],
               fill=bcol, width=int(11 * k))
    if sp.get("glasses"):
        for cx in (78, 178):
            d.rounded_rectangle([(cx - 30) * k, (ey - 26) * k, (cx + 30) * k, (ey + 32) * k], int(12 * k),
                                outline=(30, 30, 34, 255), width=int(6 * k))
        d.line([(108 * k, ey * k), (148 * k, ey * k)], fill=(30, 30, 34, 255), width=int(6 * k))
    # small nose shadow
    d.rounded_rectangle([120 * k, 136 * k, 136 * k, 150 * k], int(6 * k), fill=(0, 0, 0, 34))
    my = 196
    mc = (92, 36, 34, 255)
    if mouth == "smile":
        d.arc([96 * k, (my - 34) * k, 160 * k, (my + 10) * k], 20, 160, fill=mc, width=int(8 * k))
    elif mouth == "big_smile":
        d.chord([86 * k, (my - 30) * k, 170 * k, (my + 28) * k], 0, 180, fill=(120, 34, 38, 255))
        d.rectangle([100 * k, (my - 1) * k, 156 * k, (my + 7) * k], fill=(250, 250, 250, 255))
    elif mouth == "frown":
        d.arc([102 * k, (my - 2) * k, 154 * k, (my + 30) * k], 200, 340, fill=mc, width=int(8 * k))
    elif mouth == "open":
        d.ellipse([108 * k, (my - 14) * k, 148 * k, (my + 22) * k], fill=(120, 34, 38, 255))
    elif mouth == "flat":
        d.line([104 * k, (my + 2) * k, 152 * k, (my + 2) * k], fill=mc, width=int(8 * k))
    else:
        d.arc([106 * k, (my - 18) * k, 150 * k, (my + 8) * k], 30, 150, fill=mc, width=int(7 * k))
    if sp.get("blush"):
        for cx in (58, 198):
            d.ellipse([(cx - 18) * k, 146 * k, (cx + 18) * k, 166 * k], fill=(236, 140, 130, 140))
    return _save(im, name)


def top_png(who):
    sp = CAST[who]
    name = f"top_{who}.png"
    p = os.path.join(TEX_DIR, name)
    if os.path.exists(p):
        return p
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S / 128
    base = sp["top"]
    dk = tuple(int(c * 0.78) for c in base) + (255,)
    kind = sp["top_kind"]
    if kind == "sweater":
        for y in range(0, 128, 6):
            d.line([0, y * k, S, y * k], fill=tuple(int(c * 0.93) for c in base) + (255,), width=int(1.2 * k))
        d.rectangle([0, 0, S, 10 * k], fill=dk); d.rectangle([0, 118 * k, S, S], fill=dk)
        d.polygon([(42 * k, 0), (86 * k, 0), (64 * k, 20 * k)], fill=dk)
    elif kind == "suit":
        d.polygon([(38 * k, 0), (90 * k, 0), (64 * k, 66 * k)], fill=(244, 244, 244, 255))
        d.polygon([(58 * k, 4 * k), (70 * k, 4 * k), (68 * k, 60 * k), (64 * k, 72 * k), (60 * k, 60 * k)], fill=(190, 28, 34, 255))
        d.line([(38 * k, 0), (64 * k, 70 * k), (90 * k, 0)], fill=dk, width=int(3 * k))
        for y in (82, 100):
            d.ellipse([62 * k, y * k, 67 * k, (y + 5) * k], fill=(20, 20, 20, 255))
    elif kind == "hoodie":
        d.polygon([(36 * k, 0), (92 * k, 0), (64 * k, 18 * k)], fill=dk)
        for x in (52, 76):
            d.line([(x * k, 6 * k), (x * k, 44 * k)], fill=(245, 245, 245, 255), width=int(4 * k))
        d.rounded_rectangle([28 * k, 78 * k, 100 * k, 120 * k], int(6 * k), outline=dk, width=int(4 * k))
    elif kind == "jacket":
        d.line([(64 * k, 0), (64 * k, S)], fill=dk, width=int(4 * k))
        d.polygon([(40 * k, 0), (64 * k, 34 * k), (88 * k, 0)], fill=(226, 216, 196, 255))
        d.rectangle([14 * k, 70 * k, 40 * k, 92 * k], fill=(168, 134, 100, 255))
        d.rectangle([88 * k, 30 * k, 108 * k, 46 * k], fill=(168, 134, 100, 255))
    elif kind == "dress":
        d.polygon([(46 * k, 0), (82 * k, 0), (64 * k, 22 * k)], fill=CAST[who]["skin"] + (255,))
        d.rectangle([0, 60 * k, S, 68 * k], fill=dk)
    elif kind == "shirt":
        d.polygon([(46 * k, 0), (64 * k, 16 * k), (82 * k, 0)], fill=dk)
        d.line([(64 * k, 16 * k), (64 * k, S)], fill=dk, width=int(2 * k))
        for y in (40, 70, 100):
            d.ellipse([61 * k, y * k, 67 * k, (y + 6) * k], fill=(250, 250, 250, 255))
    elif kind == "blouse":
        d.ellipse([44 * k, -16 * k, 84 * k, 18 * k], fill=CAST[who]["skin"] + (255,))
    return _save(im, name)


# --------------------------------------------------------------- materials
_MATS = {}


def mat_plastic(col, rough=0.38, name=None, coat=0.25):
    key = ("p", col, rough, coat)
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(name or f"plastic_{col}")
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(col)
    b.inputs["Roughness"].default_value = rough
    if "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.2
    _MATS[key] = m
    return m


def mat_fabric(col):
    return mat_plastic(col, rough=0.72, coat=0.0)


def mat_decal(path):
    key = ("d", path)
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(os.path.basename(path))
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.4
    try:
        m.surface_render_method = "DITHERED"
    except Exception:
        pass
    _MATS[key] = m
    return m


# ------------------------------------------------------------------- meshes
def _bevel(obj, w=0.06, seg=3):
    mod = obj.modifiers.new("bev", "BEVEL")
    mod.width = w
    mod.segments = seg
    mod.limit_method = "NONE"
    obj.modifiers.new("ws", "WEIGHTED_NORMAL")
    return obj


def block(name, size, loc, mat, parent=None, bevel=0.06):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        _bevel(o, min(bevel, min(size) * 0.3))
    o.data.materials.append(mat)
    for poly in o.data.polygons:
        poly.use_smooth = True
    if parent is not None:
        o.parent = parent
    return o


def decal(name, w, h, loc, path, parent, rot=(math.pi / 2, 0, 0)):
    """Flat textured plane (faces -Y by default) used for faces and clothes prints."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = (w, h, 1)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(mat_decal(path))
    o.parent = parent
    return o


def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if parent is not None:
        o.parent = parent
    return o


def build(who, loc=(0, 0, 0), yaw=0.0, expr=None):
    """Create a figure. Returns a dict of its pivots (root, hip, torso, head, arm_l, arm_r, leg_l, leg_r)
    so a shot can pose and keyframe it."""
    sp = CAST[who]
    sc = sp.get("scale", 1.0)
    hs = sp.get("head_scale", 1.0)
    e = dict(mouth="neutral", brows="neutral", eyes="open")
    e.update(expr or {})
    root = empty(f"{who}_root", loc)
    root.rotation_euler = (0, 0, yaw)
    hip = empty(f"{who}_hip", (0, 0, 2.0 * sc), root)
    torso = empty(f"{who}_torso", (0, 0, 0), hip)
    block(f"{who}_body", (2.0 * sc, 1.0 * sc, 2.0 * sc), (0, 0, 1.0 * sc), mat_fabric(sp["top"]), torso, 0.08 * sc)
    decal(f"{who}_print", 1.92 * sc, 1.92 * sc, (0, -0.505 * sc, 1.0 * sc), top_png(who), torso)
    # legs
    legs = {}
    for side, key in ((1, "leg_l"), (-1, "leg_r")):
        piv = empty(f"{who}_{key}", (side * 0.5 * sc, 0, 0), hip)
        top = sp["top"] if sp.get("skirt") else sp["legs"]
        block(f"{who}_{key}_a", (0.98 * sc, 0.98 * sc, 1.62 * sc), (0, 0, -0.81 * sc), mat_fabric(top), piv, 0.06 * sc)
        block(f"{who}_{key}_b", (1.0 * sc, 1.06 * sc, 0.38 * sc), (0, -0.03 * sc, -1.81 * sc), mat_plastic(sp["shoes"]), piv, 0.06 * sc)
        legs[key] = piv
    if sp.get("skirt"):
        block(f"{who}_skirt", (2.14 * sc, 1.14 * sc, 0.95 * sc), (0, 0, -0.42 * sc), mat_fabric(sp["top"]), hip, 0.08 * sc)
    # arms
    arms = {}
    for side, key in ((1, "arm_l"), (-1, "arm_r")):
        piv = empty(f"{who}_{key}", (side * 1.5 * sc, 0, 2.0 * sc), torso)
        block(f"{who}_{key}_a", (0.98 * sc, 0.98 * sc, 1.45 * sc), (0, 0, -0.72 * sc), mat_fabric(sp["top"]), piv, 0.06 * sc)
        block(f"{who}_{key}_b", (0.96 * sc, 0.96 * sc, 0.55 * sc), (0, 0, -1.72 * sc), mat_plastic(sp["skin"]), piv, 0.08 * sc)
        arms[key] = piv
    # head
    H = 1.32 * sc * hs
    head = empty(f"{who}_head", (0, 0, 2.0 * sc + 0.02), torso)
    block(f"{who}_skull", (H, H, H), (0, 0, H / 2), mat_plastic(sp["skin"]), head, 0.12 * H)
    face = decal(f"{who}_face", H * 0.94, H * 0.94, (0, -H / 2 - 0.004, H / 2), face_png(who, **e), head)
    hm = mat_plastic(sp["hair"], rough=0.55, coat=0.1)
    st = sp["hair_style"]

    def hb(n, c, s, m=hm):
        block(f"{who}_hair_{n}", tuple(v * H for v in s), (c[0] * H, c[1] * H, H / 2 + c[2] * H), m, head, 0.04 * H)

    if st == "short":
        hb("top", (0, 0.02, 0.56), (1.08, 1.1, 0.16)); hb("back", (0, 0.53, 0.12), (1.08, 0.1, 0.9))
        hb("l", (0.53, 0.1, 0.26), (0.08, 0.9, 0.5)); hb("r", (-0.53, 0.1, 0.26), (0.08, 0.9, 0.5))
        hb("fringe", (0, -0.52, 0.45), (1.08, 0.08, 0.14))
    elif st == "slick":
        hb("top", (0, 0.04, 0.56), (1.08, 1.1, 0.2)); hb("back", (0, 0.53, 0.14), (1.08, 0.1, 0.86))
        hb("l", (0.53, 0.12, 0.3), (0.08, 0.86, 0.42)); hb("r", (-0.53, 0.12, 0.3), (0.08, 0.86, 0.42))
    elif st == "long":
        hb("top", (0, 0.02, 0.56), (1.1, 1.12, 0.16)); hb("back", (0, 0.56, -0.2), (1.12, 0.16, 1.6))
        hb("l", (0.56, 0.05, -0.15), (0.12, 1.0, 1.5)); hb("r", (-0.56, 0.05, -0.15), (0.12, 1.0, 1.5))
        hb("fringe", (0.2, -0.53, 0.44), (0.66, 0.08, 0.16))
    elif st == "curly":
        for i, (x, y) in enumerate([(-0.33, 0.3), (0.33, 0.3), (0, -0.12), (-0.33, -0.3), (0.33, -0.3), (0, 0.35)]):
            hb(f"c{i}", (x, y, 0.6 + 0.05 * (i % 2)), (0.52, 0.52, 0.32))
        hb("back", (0, 0.54, 0.15), (1.12, 0.12, 0.9))
        hb("l", (0.54, 0, 0.3), (0.12, 0.9, 0.5)); hb("r", (-0.54, 0, 0.3), (0.12, 0.9, 0.5))
    elif st == "cap":
        cm = mat_plastic(sp["cap"], rough=0.6, coat=0.0)
        hb("cap", (0, 0.02, 0.6), (1.1, 1.12, 0.26), cm); hb("brim", (0, -0.7, 0.5), (1.0, 0.44, 0.07), cm)
        hb("back", (0, 0.54, 0.18), (1.08, 0.1, 0.5)); hb("l", (0.53, -0.2, 0.3), (0.08, 0.4, 0.35))
        hb("r", (-0.53, -0.2, 0.3), (0.08, 0.4, 0.35))
    return dict(root=root, hip=hip, torso=torso, head=head, face=face, scale=sc, H=H, **arms, **legs)


def set_face(rig, who, **expr):
    """Swap the face texture (for expression changes between shots)."""
    rig["face"].data.materials[0] = mat_decal(face_png(who, **expr))
