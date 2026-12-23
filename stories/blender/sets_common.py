"""Places and props of "Unplugged" that more than one episode uses. Each set_* builds a full, furnished place
(four walls indoors) and returns the objects that move; everything else is merged for speed.
"""
import math
import os
import random

import bpy
from mathutils import Vector

import anim
import cast
import cast_unplugged as U
import world as W
from anim import lerp, smooth
from cast import mat_plastic
from shots_ep1 import chair, wall_with_window
from shots_ep3 import mat_curtain, tower
from shots_ep6 import _png, drone, flower_bed, mat_holo, spin
from shots_ep7 import bed, mat_screen
from shots_ep8 import crib, orb

PI = math.pi
R = math.radians
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
BOLD = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
MED = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
PINK = (250, 176, 196)
BLUE = (110, 190, 255)


def expo(v):
    bpy.context.scene.view_settings.exposure = v


def empty(name, loc=(0, 0, 0), parent=None):
    return cast.empty(name, loc, parent)


def font(size, f=BOLD):
    from PIL import ImageFont
    return ImageFont.truetype(f, size)


def pic(name, size, draw, bg=(0, 0, 0, 255)):
    """A cached RGBA picture drawn once."""
    def d2(im):
        from PIL import ImageDraw
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, *size], fill=bg)
        draw(im, d)
    return _png("unp_" + name + ".png", d2, size)


def unlit(path, strength=1.0):
    """A screen that shows its picture exactly, whatever the light."""
    key = ("unlit", path, strength)
    if key not in cast._MATS:
        m = mat_holo(path, strength)
        cast._MATS[key] = m
    return cast._MATS[key]


def soft(col):
    """Smooth painted wall / stone: only a hint of unevenness."""
    def mk():
        m, nt, b = W._new_mat("soft")
        c = W._ramp(nt, W._noise(nt, W._coord(nt, 1.0), 0.35, 3, 0.5), [(0.3, tuple(int(x * 0.955) for x in col)), (0.7, col)])
        nt.links.new(c, b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.85
        return m
    return W._cached(("soft", col), mk)


def glass(col, lit=0.0):
    """Curtain wall whose mullions are only a little lighter than its panes, so far towers stay calm."""
    deep = tuple(int(255 * (c / 255) ** 1.7) for c in col)
    m = mat_curtain(deep, frame=tuple(int(lerp(d, 255, 0.22)) for d in deep), lit=lit)
    for n in m.node_tree.nodes:            # lit panes: warm, not blinding
        if n.type == "MATH" and n.operation == "MULTIPLY" and abs(n.inputs[1].default_value - 3.0) < 1e-6:
            n.inputs[1].default_value = 0.55
    return m


def show(obj, on):
    obj.hide_render = not on
    for c in obj.children_recursive:
        c.hide_render = not on


# ---------------------------------------------------------------- props
def helper(name, col=(248, 246, 248)):
    """The house robot: a rounded floating body, a dark face with two bright eyes, two arms and a tray."""
    r = empty(name)
    w, d = mat_plastic(col, rough=0.25), mat_plastic((30, 34, 44), rough=0.15)
    W.box(f"{name}_b", (1.7, 1.4, 1.9), (0, 0, 0), w, 0.55, parent=r)
    W.box(f"{name}_f", (1.3, 0.2, 0.8), (0, -0.66, 0.25), d, 0.2, parent=r)
    for s in (-1, 1):
        W.sphere(f"{name}_e{s}", 0.12, (s * 0.3, -0.78, 0.28), W.mat_emit(BLUE, 8.0), 2, parent=r)
        W.box(f"{name}_a{s}", (0.24, 1.3, 0.24), (s * 1.0, -0.75, -0.45), w, 0.08, parent=r)
    W.cyl(f"{name}_ring", 0.62, 0.12, (0, 0, -1.05), W.mat_emit(BLUE, 4.0), 24, parent=r)
    W.box(f"{name}_tray", (2.1, 1.3, 0.1), (0, -1.6, -0.36), W.mat_metal((214, 218, 224), 0.25), 0.03, parent=r)
    return r


def pod(name, col):
    """A smooth self-driving pod, length along Y, nose to -Y, no wheels: it floats over a strip of light."""
    r = empty(name)
    W.box(f"{name}_b", (5.4, 10.5, 2.4), (0, 0, 2.0), W.mat_paint(col, 0.2), 1.1, parent=r)
    W.box(f"{name}_g", (4.7, 6.6, 2.0), (0, 0.4, 3.6), W.mat_window(False), 0.9, parent=r)
    W.box(f"{name}_l", (3.6, 0.2, 0.22), (0, -5.25, 2.2), W.mat_emit((255, 250, 240), 9.0), 0.05, parent=r)
    W.box(f"{name}_t", (3.6, 0.2, 0.22), (0, 5.25, 2.2), W.mat_emit((255, 60, 60), 5.0), 0.05, parent=r)
    W.box(f"{name}_u", (3.8, 8.6, 0.14), (0, 0, 0.7), W.mat_emit(BLUE, 3.0), 0.05, parent=r)
    return r


def blossom(x, y, h=17, r=6.5, seed=0, pink=True):
    W.tree(x, y, h=h, r=r, seed=seed, col=((226, 104, 142) if seed % 3 else (238, 138, 168)) if pink else (74, 124, 52))


def planter(x, y, w=5, d=2, seed=0):
    W.box(f"plb{x}{y}", (w, d, 1.3), (x, y, 0.65), soft((240, 232, 230)), 0.1)
    flower_bed(x - w / 2 + 0.6, x + w / 2 - 0.5, y - d / 2 + 0.55, y + d / 2 - 0.4, 7000 + seed,
               cols=((250, 130, 160), (255, 214, 120), (255, 250, 250), (196, 150, 230)), step=0.8)
    # lift the bed onto the planter
    for o in [o for o in bpy.context.scene.objects if o.name.startswith((f"bed{7000 + seed}", f"st{7000 + seed}_", f"fh{7000 + seed}_"))]:
        o.location.z += 0.9


def plant(x, y, h=5.0, seed=1, pot=(236, 226, 220), z=0.0, leaf=(74, 128, 70)):
    W.cyl(f"pot{x}{y}", 0.9, 1.7, (x, y, z + 0.85), soft(pot), 20)
    rnd = random.Random(seed)
    m = W.mat_leaves(leaf)
    for i in range(6):
        a = i * PI / 3 + rnd.uniform(-.3, .3)
        W.box(f"lf{x}{y}{i}", (0.7, 0.16, h * 0.62), (x + math.cos(a) * 0.62, y + math.sin(a) * 0.62, z + 1.6 + h * 0.3), m, 0.05,
              rot=(0.42 * math.sin(-a), 0.42 * math.cos(a), a))


def shelf(x, y, w=7, h=9, yaw=0.0, seed=0, wood=(196, 160, 130)):
    """A bookcase with books and small things, front to -Y."""
    r = empty(f"shelf{x}{y}", (x, y, 0))
    r.rotation_euler = (0, 0, yaw)
    m = W.mat_wood(wood, planks=False)
    rnd = random.Random(seed)
    W.box(f"sh{x}{y}b", (w, 0.15, h), (0, 0.8, h / 2), m, parent=r)
    for s in (-1, 1):
        W.box(f"sh{x}{y}s{s}", (0.25, 1.7, h), (s * w / 2, 0, h / 2), m, 0.03, parent=r)
    n = int(h // 2.1)
    for i in range(n + 1):
        z = 0.15 + i * (h - 0.3) / n
        W.box(f"sh{x}{y}p{i}", (w, 1.7, 0.2), (0, 0, z), m, 0.03, parent=r)
        if i == n:
            break
        xx = -w / 2 + 0.3
        while xx < w / 2 - 0.6:
            bw, bh = rnd.uniform(0.2, 0.42), rnd.uniform(1.0, 1.55)
            if rnd.random() < 0.14:
                xx += 0.9
                continue
            c = rnd.choice([(196, 90, 84), (90, 130, 160), (230, 190, 110), (120, 150, 110), (232, 226, 216), (150, 110, 160), (70, 80, 100)])
            W.box(f"bk{x}{y}{i}{xx:.1f}", (bw, 1.1, bh), (xx + bw / 2, -0.1, z + 0.1 + bh / 2), mat_plastic(c, rough=0.7, coat=0), 0.02, parent=r)
            xx += bw + 0.03


def frame(name, x, y, z, w, h, path, yaw=0.0, wood=(120, 90, 66)):
    r = empty(name, (x, y, z))
    r.rotation_euler = (0, 0, yaw)
    W.box(name + "_f", (w + 0.4, 0.16, h + 0.4), (0, 0.06, 0), W.mat_wood(wood, planks=False), 0.04, parent=r)
    o = W.plane(name + "_p", w, h, (0, -0.04, 0), cast.mat_decal(path), rot=(PI / 2, 0, 0))
    o.parent = r
    return r


def art_png(i):
    """Bright abstract paintings (Mara's)."""
    def dr(im, d):
        rnd = random.Random(40 + i)
        cols = [(244, 196, 60), (222, 84, 74), (70, 120, 180), (90, 160, 110), (240, 140, 70), (240, 236, 226), (70, 60, 90)]
        d.rectangle([0, 0, 600, 440], fill=rnd.choice(cols[5:]) + (255,))
        for _ in range(26):
            c = rnd.choice(cols)
            x, y = rnd.randint(-60, 560), rnd.randint(-60, 400)
            a, b = rnd.randint(40, 240), rnd.randint(20, 150)
            (d.ellipse if rnd.random() < .5 else d.rectangle)([x, y, x + a, y + b], fill=c + (255,))
        if i % 3 == 0:
            d.ellipse([210, 130, 390, 310], fill=(250, 206, 60, 255))
    return pic(f"art{i}", (600, 440), dr)


def round_table(name, x, y, r=2.2, z=3.6, col=(244, 238, 236)):
    W.cyl(name + "t", r, 0.2, (x, y, z), W.mat_paint(col, 0.25), 40)
    W.cyl(name + "l", 0.22, z, (x, y, z / 2), W.mat_metal((190, 190, 196), 0.35), 14)
    W.cyl(name + "b", r * 0.5, 0.14, (x, y, 0.07), W.mat_metal((190, 190, 196), 0.35), 24)


def stool(name, x, y, z=2.2, col=(236, 170, 184)):
    W.cyl(name + "s", 1.05, 0.4, (x, y, z - 0.2), W.mat_fabric_soft(col), 28)
    W.cyl(name + "l", 0.16, z, (x, y, z / 2 - 0.1), W.mat_metal((190, 190, 196), 0.35), 12)
    W.cyl(name + "b", 0.8, 0.12, (x, y, 0.06), W.mat_metal((190, 190, 196), 0.35), 20)


def dim_windows(k):
    """Lit rooms keep their warm colour instead of burning out to white."""
    for m in bpy.data.materials:
        if m.name.startswith("window") and m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED" and n.inputs["Emission Strength"].default_value > 0:
                    n.inputs["Emission Strength"].default_value *= k


def shop_png(i):
    """What one sees through a lit shop window at night: shelves, goods, lamps, a counter."""
    def dr(im, d):
        rnd = random.Random(90 + i)
        base = ((92, 58, 38), (60, 66, 92), (104, 66, 40), (62, 78, 66), (100, 50, 40), (76, 58, 92))[i]
        for y in range(300):
            u = 1.25 - 0.6 * y / 300
            d.line([0, y, 1000, y], fill=tuple(min(255, int(c * u * 1.3)) for c in base) + (255,))
        goods = [(224, 170, 96), (206, 92, 80), (110, 150, 180), (230, 214, 180), (140, 170, 110), (190, 120, 170)]
        for z in (92, 152, 212):
            d.rectangle([30, z, 970, z + 7], fill=(58, 38, 28, 255))
            x = 40
            while x < 950:
                w, h = rnd.randint(12, 40), rnd.randint(18, 46)
                if rnd.random() < 0.82:
                    c = rnd.choice(goods)
                    (d.ellipse if i in (0, 2, 4) and rnd.random() < .5 else d.rectangle)([x, z - h, x + w, z - 1], fill=c + (255,))
                x += w + rnd.randint(4, 14)
        d.rectangle([60, 236, 640, 300], fill=(70, 44, 32, 255)); d.rectangle([50, 230, 650, 240], fill=(150, 104, 70, 255))
        for x in (160, 400, 640, 880):
            d.line([x, 0, x, 26], fill=(30, 24, 24, 255), width=3); d.ellipse([x - 22, 22, x + 22, 54], fill=(255, 232, 180, 255))
    return pic(f"shopin{i}", (1000, 300), dr)


class Rain:
    """All drops in one mesh that slides down and wraps, so it costs almost nothing."""

    def __init__(self, box=(-22, 22, -26, 34), n=420, seed=3, H=20.0, col=(196, 212, 240), s=1.1):
        import bmesh
        rnd = random.Random(seed)
        bm = bmesh.new()
        for _ in range(n):
            x, y, z = rnd.uniform(box[0], box[1]), rnd.uniform(box[2], box[3]), rnd.uniform(0, H)
            for k in (0, 1):
                a, w = z + k * H, 0.012
                v = [bm.verts.new(p) for p in ((x - w, y, a), (x + w, y, a), (x + w, y + 0.05, a + 1.5), (x - w, y + 0.05, a + 1.5))]
                bm.faces.new(v)
        me = bpy.data.meshes.new("rain")
        bm.to_mesh(me)
        bm.free()
        m, nt, b = W._new_mat("rain")
        e, tr, mx = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeMixShader")
        e.inputs[0].default_value, e.inputs[1].default_value = W.lin(col), s
        # drops right in front of the lens would become thick white bars
        lp, gt, mu = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMath")
        gt.operation, mu.operation = "GREATER_THAN", "MULTIPLY"
        gt.inputs[1].default_value, mu.inputs[1].default_value = 8.0, 0.42
        nt.links.new(lp.outputs["Ray Length"], gt.inputs[0]); nt.links.new(gt.outputs[0], mu.inputs[0]); nt.links.new(mu.outputs[0], mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL").inputs[0])
        me.materials.append(m)
        self.o = bpy.data.objects.new("rain", me)
        self.o.visible_shadow = self.o.visible_diffuse = self.o.visible_glossy = False
        bpy.context.scene.collection.objects.link(self.o)
        self.H = H

    def tick(self, t, y=0.0):
        self.o.location = (0, y, -((t * 30.0) % self.H))


def lamp_string(p, q, n=8, sag=1.2, col=(255, 204, 130), s=22.0, light=60):
    for i in range(n):
        u = i / (n - 1)
        x, y, z = lerp(p[0], q[0], u), lerp(p[1], q[1], u), lerp(p[2], q[2], u) - sag * 4 * u * (1 - u)
        W.sphere(f"bulb{p}{i}", 0.2, (x, y, z), W.mat_emit(col, s), 2)
    a, b = Vector(p), Vector(q)
    for i in range(n - 1):
        u, v = i / (n - 1), (i + 1) / (n - 1)
        pa, pb = a.lerp(b, u) - Vector((0, 0, sag * 4 * u * (1 - u) - 0.2)), a.lerp(b, v) - Vector((0, 0, sag * 4 * v * (1 - v) - 0.2))
        mid, dd = (pa + pb) / 2, pb - pa
        o = W.cyl(f"wire{p}{i}", 0.03, dd.length, mid, mat_plastic((20, 20, 20), rough=0.8, coat=0), 6)
        o.rotation_euler = dd.to_track_quat("Z", "Y").to_euler()
    m = a.lerp(b, 0.5)
    W.point((m.x, m.y, m.z - sag - 0.6), light, tuple(c / 255 for c in col), 1.2)


# ---------------------------------------------------------------- screens
def ad_png():
    def dr(im, d):
        for y in range(720):
            u = y / 720
            d.line([0, y, 1280, y], fill=(int(lerp(250, 150, u)), int(lerp(196, 190, u)), int(lerp(216, 250, u)), 255))
        d.ellipse([560, 110, 720, 270], outline=(255, 255, 255, 255), width=18)
        d.ellipse([616, 166, 664, 214], fill=(255, 255, 255, 255))
        d.text((640, 400), "SOLACE", font=font(150), fill=(255, 255, 255, 255), anchor="mm")
        d.text((640, 550), "So you never have to.", font=font(64, MED), fill=(255, 255, 255, 255), anchor="mm")
    return pic("ad", (1280, 720), dr)


def hack_png(i):
    def dr(im, d):
        rnd = random.Random(i)
        for _ in range(1500):
            x, y = rnd.randint(0, 1280), rnd.randint(0, 720)
            g = rnd.randint(20, 90)
            d.rectangle([x, y, x + rnd.randint(4, 60), y + 3], fill=(g, g, g + 6, 255))
        ox = (0, 22, -26, 8)[i % 4]
        # a hooded figure without a face, one hand-painted yellow sun behind it
        d.ellipse([400 + ox, 40, 880 + ox, 520], fill=(248, 200, 50, 255))
        d.polygon([(430 + ox, 720), (470 + ox, 520), (560 + ox, 440), (720 + ox, 440), (810 + ox, 520), (850 + ox, 720)], fill=(26, 26, 32, 255))
        d.rounded_rectangle([520 + ox, 170, 760 + ox, 460], 70, fill=(26, 26, 32, 255))
        d.rounded_rectangle([556 + ox, 220, 724 + ox, 430], 40, fill=(60, 60, 70, 255))
        for k in range(5):
            y = rnd.randint(0, 700)
            d.rectangle([0, y, 1280, y + rnd.randint(4, 22)], fill=(200, 60, 70, 120) if k % 2 else (70, 190, 220, 120))
        d.text((640 + ox, 640), "WAKE UP", font=font(120), fill=(255, 255, 255, 255), anchor="mm")
    return pic(f"hack{i}", (1280, 720), dr)


def news_png():
    def dr(im, d):
        d.rectangle([0, 0, 1280, 720], fill=(116, 140, 186, 255))
        d.rectangle([0, 0, 1280, 96], fill=(250, 150, 176, 255))
        d.text((40, 48), "GOOD NEWS TONIGHT", font=font(56), fill=(255, 255, 255, 255), anchor="lm")
        for i, (x, w) in enumerate(((250, 1), (640, 0), (1030, 1))):   # two Wardens lead a smiling man
            c = (214, 222, 232) if w else (200, 150, 110)
            d.rounded_rectangle([x - 110, 330, x + 110, 640], 20, fill=c + (255,))
            d.rounded_rectangle([x - 74, 170, x + 74, 320], 26, fill=((240, 244, 250) if w else (236, 196, 160)) + (255,))
            if w:
                d.rounded_rectangle([x - 56, 206, x + 56, 276], 12, fill=(30, 36, 46, 255)); d.rectangle([x - 46, 226, x + 46, 242], fill=(110, 190, 255, 255))
            else:
                d.ellipse([x - 42, 222, x - 18, 252], fill=(40, 30, 26, 255)); d.ellipse([x + 18, 222, x + 42, 252], fill=(40, 30, 26, 255))
                d.arc([x - 44, 238, x + 44, 300], 20, 160, fill=(120, 40, 40, 255), width=8)
        d.rectangle([0, 630, 1280, 720], fill=(60, 90, 150, 255))
        d.text((640, 675), "THREE MORE UNPLUGGED ACCEPT HELP", font=font(50), fill=(255, 255, 255, 255), anchor="mm")
    return pic("news", (1280, 720), dr)


def note_png():
    def dr(im, d):
        rnd = random.Random(2)
        for i in range(4):
            d.line([40, 130 + i * 92, 760, 128 + i * 92], fill=(196, 206, 222, 255), width=2)
        f = "/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf"
        ff = lambda s: font(s, f)  # noqa: E731
        d.text((400, 92), "Come alone.", font=ff(86), fill=(30, 40, 90, 255), anchor="mm")
        d.text((400, 190), "REALLY alone.", font=ff(92), fill=(30, 40, 90, 255), anchor="mm")
        d.line([196, 238, 612, 230], fill=(30, 40, 90, 255), width=6)
        d.text((400, 316), "Blue door. Fifth Street.", font=ff(62), fill=(30, 40, 90, 255), anchor="mm")
        d.text((400, 400), "Midnight.", font=ff(66), fill=(30, 40, 90, 255), anchor="mm")
        d.ellipse([664, 376, 742, 454], fill=(248, 200, 50, 255))
    return pic("note", (800, 480), dr, bg=(250, 245, 230, 255))


# ---------------------------------------------------------------- Noah's flat
def set_flat(mode="morning"):
    """36 x 35 room. Bed left, sofa and floating screen in the middle, kitchen right, chess corner front left, exit door right."""
    P = {}
    night = mode in ("evening", "night")
    if mode == "morning":
        W.sky(14, 190, strength=0.55, sun=True, sun_energy=4.2, sun_angle=2.0, sun_color=(1.0, 0.72, 0.62), air=1.4, dust=2.0)
        expo(0.0)
    elif mode == "evening":
        W.sky(-1.5, 200, strength=0.5, sun=False)
        expo(0.45)
    else:
        W.sky(-10, 200, strength=0.10, sun=False, night=True, stars=True)
        expo(0.1)
    wall = soft((250, 226, 226)); trim = mat_plastic((252, 248, 246), rough=0.4, coat=0)
    W.box("floor", (38, 38, 1.0), (0, 0, -0.5), W.mat_wood((214, 178, 150)))
    W.box("ceil", (38, 38, 1.0), (0, 0, 15.5), soft((252, 244, 242)))
    W.box("wl", (1, 38, 16), (-18.5, 0, 7.5), wall)
    W.box("wr1", (1, 9, 16), (18.5, -14.5, 7.5), wall); W.box("wr2", (1, 22, 16), (18.5, 8, 7.5), wall)
    W.box("wr3", (1, 7, 7), (18.5, -6.5, 12.0), wall)
    W.box("wf", (38, 1, 16), (0, -18.5, 7.5), wall)
    # window wall
    W.box("wb1", (13, 1, 16), (-12.5, 18, 7.5), wall); W.box("wb2", (10, 1, 16), (14, 18, 7.5), wall)
    W.box("wb3", (15, 1, 1.2), (1.5, 18, 0.6), wall); W.box("wb4", (15, 1, 2.0), (1.5, 18, 14.6), wall)
    for x in (-6, -1, 4, 9):
        W.box(f"mu{x}", (0.3, 0.7, 13), (x, 18, 7.4), trim)
    # the city outside
    rnd = random.Random(12)
    cols = ((250, 200, 214), (206, 220, 246), (252, 226, 206), (226, 210, 244))
    for i in range(20):
        h = rnd.uniform(60, 190)
        tower(f"ct{i}", -170 + i * 18 + rnd.uniform(-5, 5), 190 + rnd.uniform(0, 160), rnd.uniform(16, 26), 20, h, glass(rnd.choice(cols), lit=0.45 if night else 0), z0=-60)
    W.box("cground", (900, 900, 1), (0, 460, -60), W.mat_grass() if not night else W.mat_asphalt())
    # curtains
    cm = W.mat_fabric_soft((252, 214, 222))
    P["cur"] = [W.box(f"cur{s}", (7.6, 0.35, 13.4), (1.5 + s * 3.8, 16.9, 7.4), cm, 0.1) for s in (-1, 1)]
    W.cyl("rail", 0.12, 17, (1.5, 16.9, 14.3), W.mat_metal((220, 200, 180), 0.3), 12, rot=(0, PI / 2, 0))
    # bed corner
    P["bedz"] = bed("bed", -9.5, 9.5, 9, 13, (246, 190, 204))
    for x in (-15.8, -3.4):
        W.box(f"ns{x}", (2.2, 2.2, 2.4), (x, 14.6, 1.2), W.mat_wood((224, 190, 160), planks=False), 0.08)
        W.cyl(f"nl{x}", 0.6, 1.3, (x, 14.6, 3.6), W.mat_emit((255, 214, 170), 5.0 if night else 1.2), 20)
    W.box("rug1", (13, 9, 0.08), (-8, 2.6, 0.04), W.mat_fabric_soft((252, 236, 232)), 0.02)
    frame("art1", -9.5, 17.4, 9.6, 6, 4.2, art_png(1), wood=(236, 214, 196))
    # living corner: the sofa looks at the window, where screens float
    so = W.mat_fabric_soft((236, 160, 178))
    W.box("so1", (9, 3.8, 1.5), (1.0, 2.2, 1.4), so, 0.35); W.box("so2", (9, 1.0, 3.2), (1.0, 0.0, 2.5), so, 0.35)
    for s in (-1, 1):
        W.box(f"so3{s}", (1.1, 4.4, 2.5), (1.0 + s * 4.6, 1.9, 1.6), so, 0.35)
    for x, c in ((-1.8, (255, 236, 214)), (3.6, (206, 220, 246))):
        W.box(f"cush{x}", (1.7, 0.7, 1.7), (x, 0.95, 2.9), W.mat_fabric_soft(c), 0.3, rot=(-0.2, 0, 0.1))
    W.box("ct1", (5.4, 2.6, 0.25), (1.0, 6.8, 1.7), W.mat_paint((252, 246, 244), 0.2), 0.08); W.box("ct2", (3.4, 1.6, 1.6), (1.0, 6.8, 0.8), W.mat_wood((224, 190, 160), planks=False), 0.05)
    W.box("ctb", (1.3, 0.9, 0.18), (2.2, 6.6, 1.92), mat_plastic((120, 170, 200), rough=0.6), 0.02, rot=(0, 0, 0.3))
    W.box("rug2", (14, 11, 0.08), (1.0, 5.0, 0.03), W.mat_fabric_soft((230, 222, 246)), 0.02)
    # kitchen
    w2 = W.mat_paint((252, 244, 242), 0.3)
    W.box("kb", (7.4, 2.2, 3.4), (12.6, 4.6, 1.7), w2, 0.1); W.box("kbt", (8.0, 2.8, 0.25), (12.6, 4.6, 3.55), W.mat_wood((214, 172, 138), planks=False), 0.06)
    W.box("kc", (8.6, 2.4, 3.6), (13.6, 16.2, 1.8), w2, 0.08); W.box("kct", (8.8, 2.6, 0.2), (13.6, 16.2, 3.7), soft((236, 214, 210)), 0.03)
    W.box("ku", (8.6, 1.5, 3.0), (13.6, 16.8, 9.4), w2, 0.08)
    for i in range(3):
        W.box(f"kh{i}", (0.12, 0.12, 1.0), (10.8 + i * 2.8, 15.95, 8.5), W.mat_metal((220, 190, 160), 0.3), 0.02)
        W.sphere(f"jar{i}", 0.4, (11 + i * 1.3, 16.2, 4.2), mat_plastic(((240, 200, 120), (240, 140, 150), (150, 200, 180))[i], rough=0.2), 2)
        W.cyl(f"pend{i}", 0.55, 0.7, (10.4 + i * 2.2, 4.6, 10.0), W.mat_emit((255, 226, 190), 6.0 if night else 2.0), 20)
        W.cyl(f"pendw{i}", 0.03, 5, (10.4 + i * 2.2, 4.6, 12.8), mat_plastic((90, 80, 80)), 6)
    stool("ks", 12.0, 7.4, 2.75); stool("ks2", 15.0, 7.6, 2.75)
    # chess corner
    round_table("ch", -8.9, -7.2, 2.1, 3.3)
    stool("cs", -12.0, -7.0, 2.2, (150, 170, 210)); stool("cs2", -5.6, -7.6, 2.2, (150, 170, 210))
    shelf(-17.3, -7.5, 8, 9.6, PI / 2, 3, (224, 190, 160)); shelf(-7, -17.4, 9, 9.6, PI, 5, (224, 190, 160))
    plant(-16.4, 0.6, 6, 2); plant(9.0, 15.4, 6, 3); plant(16.6, -12.5, 6, 4); plant(-15.8, -14.5, 5, 6)
    frame("art2", -17.9, 1.8, 9.0, 5.4, 4, art_png(2), PI / 2, (236, 214, 196)); frame("art3", 4, -17.9, 8.6, 7, 5, art_png(4), PI, (236, 214, 196))
    W.box("cons", (6, 1.6, 2.8), (4, -16.9, 1.4), W.mat_wood((224, 190, 160), planks=False), 0.06)
    # exit: a sliding door in the right wall
    P["door"] = W.box("door", (0.35, 6.4, 8.4), (18.2, -6.5, 4.2), W.mat_paint((244, 238, 240), 0.3), 0.05)
    P["dlight"] = W.box("dlight", (0.2, 6.2, 0.25), (17.9, -6.5, 8.75), W.mat_emit(BLUE, 8.0).copy())
    P["dlight"].material_slots[0].material = W.mat_emit(BLUE, 8.0).copy()
    W.box("corr", (10, 14, 1), (24, -6.5, -0.5), soft((210, 214, 226))); W.box("corrb", (1, 14, 14), (28, -6.5, 7), soft((210, 214, 226)))
    # ceiling strip that can turn red
    P["strips"] = []
    for i, (l, s) in enumerate((((0, -8, 14.85), (24, 0.3, 0.15)), ((0, 8, 14.85), (24, 0.3, 0.15)))):
        o = W.box(f"strip{i}", s, l, W.mat_emit((255, 236, 224), 5.0))
        o.material_slots[0].material = W.mat_emit((255, 236, 224), 5.0).copy()
        P["strips"].append(o)
    if mode == "morning":
        W.area((1.5, 16, 8), (R(-90), 0, 0), 1500, 13, (1.0, 0.86, 0.82)); W.area((0, -6, 14.5), (0, 0, 0), 1300, 22, (1.0, 0.93, 0.92))
        W.area((12, -2, 13), (R(10), 0, 0), 500, 8, (1.0, 0.94, 0.9))
    elif mode == "evening":
        W.area((1.5, 16, 8), (R(-90), 0, 0), 420, 13, (0.72, 0.62, 1.0)); W.area((0, -2, 14.5), (0, 0, 0), 700, 20, (1.0, 0.82, 0.68))
        W.point((-14, -12, 8), 220, (1.0, 0.72, 0.46), 0.8); W.point((14, 6, 9), 160, (1.0, 0.8, 0.6), 0.6)
    else:
        W.area((1.5, 16, 9), (R(-80), 0, 0), 900, 13, (0.5, 0.62, 1.0)); W.point((-3.4, 13.6, 5.0), 130, (1.0, 0.7, 0.42), 0.5)
        W.area((0, -4, 14.5), (0, 0, 0), 180, 22, (0.6, 0.7, 1.0))
    P["red"] = W.area((2, -2, 14.2), (0, 0, 0), 0.0, 24, (1.0, 0.08, 0.05))
    # things that come and go
    P["blanket"] = W.box("blanket", (3.6, 5.2, 1.5), (-9.5, 6.8, 3.4), W.mat_fabric_soft((252, 206, 216)), 0.45)
    P["bot"] = helper("hbot"); P["plate"] = empty("plate")
    W.cyl("pl1", 0.75, 0.08, (0, 0, 0), mat_plastic((252, 250, 248), rough=0.2), 28, parent=P["plate"])
    for i, dx in enumerate((-0.28, 0.24)):
        W.box(f"toa{i}", (0.62, 0.72, 0.16), (dx, 0, 0.16 + 0.1 * i), W.mat_fabric_soft((226, 168, 96)), 0.05, rot=(0, 0.1 * i, 0.2 * i), parent=P["plate"])
        W.box(f"toc{i}", (0.46, 0.56, 0.05), (dx, 0, 0.26 + 0.1 * i), mat_plastic((250, 214, 130), rough=0.5), 0.02, rot=(0, 0.1 * i, 0.2 * i), parent=P["plate"])
    P["cup"] = cup("fcup")
    P["news"] = W.plane("news", 12.8, 7.2, (2.0, 14.6, 7.6), unlit(news_png(), 1.0), rot=(PI / 2, 0, 0))
    P["news2"] = W.plane("newsad", 12.8, 7.2, (2.0, 14.6, 7.6), unlit(ad_png(), 1.0), rot=(PI / 2, 0, 0))
    P["chess"] = chess_holo_prop((-8.9, -7.2, 3.45))
    P["note"] = note_prop()
    P["bud"] = bud_prop()
    P["water"] = Rain((-12, 14, 20, 26), 170, 5, col=(200, 214, 246), s=1.6) if mode == "night" else None
    P["o_water"] = P["water"].o if P["water"] else None
    return P


def cup(name, col=(250, 246, 244), liquid=(74, 44, 28)):
    r = empty(name)
    W.cyl(name + "c", 0.42, 0.85, (0, 0, 0.42), mat_plastic(col, rough=0.2, coat=0.6), 24, parent=r)
    W.cyl(name + "l", 0.36, 0.05, (0, 0, 0.82), soft(liquid), 24, parent=r)
    W.box(name + "h", (0.32, 0.12, 0.44), (0.52, 0, 0.44), mat_plastic(col, rough=0.2, coat=0.6), 0.05, parent=r)
    return r


def bud_prop():
    r = empty("bud")
    W.box("bud_b", (0.2, 0.4, 0.46), (0, 0, 0), mat_plastic((240, 242, 246), rough=0.25), 0.06, parent=r)
    m = W.mat_emit(BLUE, 12.0).copy()
    g = W.box("bud_g", (0.08, 0.28, 0.32), (0.11, 0, 0), m, 0.03, parent=r)
    g.material_slots[0].material = m
    r["glow"] = 1
    return r


def note_prop():
    r = empty("note")
    W.plane("note_p", 1.9, 1.14, (0, 0, 0.02), cast.mat_decal(note_png()), rot=(0, 0, 0)).parent = r
    W.box("note_b", (1.9, 1.14, 0.02), (0, 0, 0), mat_plastic((248, 244, 232), rough=0.9, coat=0), 0, parent=r)
    h = empty("note_hands", parent=r)
    for s in (-1, 1):
        W.box(f"note_h{s}", (0.96, 0.9, 0.55), (s * 1.18, -0.3, -0.2), mat_plastic(cast.CAST["NOAH"]["skin"]), 0.08, parent=h)
    return r


def chess_holo_prop(at):
    """A chess board of light: a plain board and glowing blocky pieces."""
    r = empty("chess", at)
    W.box("cb0", (3.0, 3.0, 0.14), (0, 0, 0.05), mat_plastic((44, 48, 66), rough=0.3), 0.04, parent=r)
    a, b = mat_plastic((236, 232, 244), rough=0.4), mat_plastic((118, 126, 168), rough=0.4)
    s = 0.34
    for i in range(8):
        for j in range(8):
            W.box(f"cb{i}{j}", (s, s, 0.04), ((i - 3.5) * s, (j - 3.5) * s, 0.14), a if (i + j) % 2 else b, 0, parent=r)
    lt, dk = W.mat_emit((255, 214, 150), 2.2), W.mat_emit((96, 176, 255), 3.0)

    def piece(n, x, y, h, m):
        p = empty(n, ((x - 3.5) * s, (y - 3.5) * s, 0.16), r)
        W.cyl(n + "a", 0.12, 0.06, (0, 0, 0.03), m, 12, parent=p)
        W.box(n + "b", (0.11, 0.11, h), (0, 0, h / 2), m, 0.03, parent=p)
        W.sphere(n + "c", 0.09, (0, 0, h + 0.04), m, 2, parent=p)
        return p
    P = {"root": r}
    for k, (x, y, h) in enumerate(((1, 1, .3), (0, 3, .3), (1, 6, .3), (0, 4, .55), (2, 2, .4), (2, 5, .3))):
        P[f"w{k}"] = piece(f"cw{k}", x, y, h, lt)
    for k, (x, y, h) in enumerate(((6, 1, .3), (6, 2, .3), (5, 4, .3), (6, 6, .3), (7, 4, .55), (4, 3, .5), (4, 5, .4), (6, 7, .45), (5, 1, .4))):
        P[f"b{k}"] = piece(f"cb_{k}", x, y, h, dk)
    return P


def tick_flat(st, clock):
    P = st.props
    mode = st.scene["args"].get("mode", "morning")
    for s, c in zip((-1, 1), P["cur"]):
        c.scale.x = 0.24
        c.location.x = 1.5 + s * 6.7
    for k in ("bot", "plate", "cup", "news", "news2", "note", "bud", "blanket"):
        show(P[k], False)
    for o in P["strips"]:
        U.set_emit(o, (255, 236, 224), 5.0 if mode == "morning" else 2.0 if mode == "evening" else 0.0)
    U.set_emit(P["dlight"], BLUE, 6.0)
    P["red"].data.energy = 0.0
    P["door"].location.y = -6.5
    if P["water"]:
        P["water"].tick(clock)


def curtains_open(st, t, T):
    show(st.props["blanket"], True)
    u = smooth((t - 0.35) / 2.4)
    for s, c in zip((-1, 1), st.props["cur"]):
        c.scale.x = lerp(1.0, 0.24, u)
        c.location.x = 1.5 + s * lerp(3.8, 6.7, u)


def kitchen_bot(st, t, T):
    P = st.props
    show(P["bot"], True); show(P["plate"], True); show(P["cup"], True)
    P["cup"].location = (10.6, 5.0, 3.68)
    go = st.T("L1") + 0.3
    a, b, c = Vector((17.0, 9.0, 6.2)), Vector((13.6, 6.4, 5.2)), Vector((16.4, 9.6, 6.4))
    u = smooth(t / max(go - 0.2, 1))
    p = a.lerp(b, u) if t < go + 0.6 else b.lerp(c, smooth((t - go - 0.6) / 1.6))
    p.z += 0.12 * math.sin(t * 2.6)
    P["bot"].location = p
    P["bot"].rotation_euler = (0, 0, lerp(-0.9, -0.15, u))
    yaw = P["bot"].rotation_euler.z
    held = p + Vector((math.sin(yaw) * 1.6, -math.cos(yaw) * 1.6, -0.27))
    rest = Vector((12.5, 4.7, 3.72))
    v = smooth((t - go) / 0.5)
    q = held.lerp(rest, v)
    q.z += 0.4 * math.sin(PI * v)
    P["plate"].location = q


def ear_talk(st, t, T):
    if "bot" in st.props and st.beat["id"] == "chosen":
        P = st.props
        show(P["plate"], True); show(P["cup"], True)
        P["plate"].location = (12.5, 4.7, 3.72)
        h = st.fig["NOAH"]
        hw = anim.hand_world(h.rig, "arm_r")
        t1 = 3.2
        if t1 + 0.1 < t < t1 + 1.35:
            P["cup"].location = hw + Vector((0, -0.15, -0.1))
        else:
            P["cup"].location = (10.6, 5.0, 3.68)


def news_screen(st, t, T):
    ad = t < 0.5
    show(st.props["news"], not ad); show(st.props["news2"], ad)


def chess_holo(st, t, T):
    c = st.props["chess"]
    if st.beat["id"] == "chess":
        t1, t2 = 2.6, st.T("L1e")
        s = 0.34
        u = smooth((t - t1) / 0.5)
        c["w5"].location = ((lerp(2, 3, u) - 3.5) * s, (5 - 3.5) * s, 0.16 + 0.35 * math.sin(PI * u))
        v = smooth((t - t2) / 0.5)
        c["b5"].location = ((lerp(4, 2, v) - 3.5) * s, (lerp(3, 4, v) - 3.5) * s, 0.16 + 0.45 * math.sin(PI * v))


def paper_hand(st, t, T):
    n = st.props["note"]
    k = 2.85
    show(n, t > k)
    show(bpy.data.objects["note_hands"], False)
    if t > k:
        r = st.fig["NOAH"].rig
        a, b = anim.hand_world(r, "arm_l"), anim.hand_world(r, "arm_r")
        s = st.fig["NOAH"].now
        n.location = (a + b) / 2 + Vector((0, 0, 0.12))
        n.rotation_euler = (0.7, 0, s["yaw"])


def paper_insert(st, t, T):
    n = st.props["note"]
    show(n, True)
    w = 0.02 * math.sin(t * 2.2)
    n.location = (-9.2, -7.6, 5.0 + 0.03 * math.sin(t * 1.3))
    n.rotation_euler = (0.62 + w, 0, PI / 2 - 0.25 + PI + w)
    q = n.rotation_euler.to_matrix() @ Vector((0, 0, 1))
    c = n.location + Vector((0, 0, -0.05))
    st.cam_over = (c + q * lerp(3.3, 2.9, t / T) + Vector((0, 0, 0.1)), c)


def ears(st, who, on):
    for o in st.fig[who].rig.get("ear_parts", ()):
        o.hide_render = not on


def ear_glow(st, t, T):
    ears(st, "NOAH", True)


def ear_out(st, t, T):
    """The hand comes down from the ear with the small thing in it; its light fades and goes out."""
    ears(st, "NOAH", False)
    b = st.props["bud"]
    show(b, True)
    hw = anim.hand_world(st.fig["NOAH"].rig, "arm_r")
    b.location = hw + Vector((0.15, -0.25, 0.45))
    b.rotation_euler = (0, 0, 0.5 + t * 0.1)
    U.set_emit(bpy.data.objects["bud_g"], BLUE, 14.0 * (1 - smooth((t - 0.7) / 1.4)))


def red_room(st, t, T):
    P = st.props
    ears(st, "NOAH", False)
    p = 0.5 + 0.5 * math.sin(t * 7.5)
    for o in P["strips"]:
        U.set_emit(o, (255, 30, 24), 6 + 10 * p)
    U.set_emit(P["dlight"], (255, 30, 24), 6 + 8 * p)
    P["red"].data.energy = 700 + 900 * p
    # the door starts to close; he slips through
    t0 = st.T("L1") + 0.7
    P["door"].location.y = lerp(-0.2, -4.3, smooth((t - t0) / 2.0))
    if t > st.T("L1") + 2.3:
        P["door"].location.y = lerp(-4.3, -6.5, smooth((t - st.T("L1") - 2.3) / 0.25))


# ---------------------------------------------------------------- the pink boulevard
def set_boulevard(mode="day", pink=True):
    if mode == "night":
        W.sky(-6, 150, strength=0.34, sun=False, night=True)
        expo(0.55)
    elif mode == "cold":
        W.sky(34, 150, strength=0.8, sun=True, sun_energy=2.4, sun_angle=6, sun_color=(0.9, 0.95, 1.0), dust=3.0)
        expo(-0.8)
    else:
        W.sky(24, 150, strength=0.7, sun=True, sun_energy=4.4, sun_angle=1.6, sun_color=(1.0, 0.86, 0.8), dust=1.6)
        expo(-0.95)
    W.box("ground", (900, 900, 1), (0, 300, -0.6), W.mat_paving((236, 220, 214), 0.8))
    W.box("road", (11, 700, 0.3), (0, 250, -0.12), W.mat_paint((224, 226, 236), 0.5))
    for s in (-1, 1):
        W.box(f"glow{s}", (0.3, 700, 0.12), (s * 5.4, 250, 0.03), W.mat_emit(BLUE, 1.6))
    for y in range(12, 24, 3):
        W.box(f"zebra{y}", (10.4, 1.4, 0.06), (0, y + 1.5, 0.06), mat_plastic((255, 250, 250), rough=0.6, coat=0))
    rnd = random.Random(4)
    cols = ((250, 206, 216), (214, 224, 246), (252, 232, 214), (228, 214, 244), (236, 240, 246))
    for s in (-1, 1):
        for i in range(12):
            w, h = rnd.uniform(22, 30), rnd.uniform(46, 130)
            y = -10 + i * 32
            tower(f"bt{s}{i}", s * (38 + rnd.uniform(0, 6)), y, w, 26, h, glass(cols[(i + (s > 0)) % 5]))
            # shop at street level: window, awning, sign
            fx = s * 23.6
            W.box(f"shop{s}{i}", (3.4, 24, 9), (s * 24.6, y, 4.5), soft(cols[(i + 2) % 5]), 0.1)
            W.box(f"shw{s}{i}", (0.3, 17, 5.0), (s * 22.85, y, 3.9), W.mat_window(True, (255, 226, 200), 0.7))
            W.box(f"awn{s}{i}", (3.4, 19, 0.3), (s * 21.6, y, 7.3), W.mat_fabric_soft(((246, 150, 176), (150, 196, 230), (250, 206, 130))[i % 3]), 0.05, rot=(0, s * 0.28, 0))
        for i in range(12):
            blossom(s * 15.6, 4 + i * 24, 16 + (i % 3) * 2, 6.2, 20 + i + (40 if s > 0 else 0), pink)
            W.cyl(f"tp{s}{i}", 2.0, 0.7, (s * 15.6, 4 + i * 24, 0.35), soft((250, 238, 236)), 24)
            if i % 2 == 0:
                planter(s * 17.4, 16 + i * 24, 5, 2, i + (20 if s > 0 else 0))
            else:
                b = W.bench(s * 18.6, 16 + i * 24, -s * PI / 2, f"bbench{s}{i}")
        for i in range(8):
            x, y = s * 7.2, 0 + i * 36
            W.cyl(f"lp{s}{i}", 0.16, 11, (x, y, 5.5), mat_plastic((250, 246, 248), rough=0.3), 12)
            W.sphere(f"lb{s}{i}", 0.75, (x, y, 11.4), W.mat_emit((255, 236, 226), 1.6), 2)
            W.box(f"bn{s}{i}", (0.1, 1.9, 3.8), (x, y + 1.15, 8.2), W.mat_fabric_soft((248, 160, 184) if i % 2 else (150, 200, 240)), 0.02)
    # a skybridge and far towers
    W.box("sky1", (80, 7, 5), (0, 150, 42), W.mat_glass((220, 230, 246), 0.05)); W.box("sky1b", (80, 8, 1), (0, 150, 39), soft((250, 240, 240)))
    for i in range(9):
        tower(f"far{i}", -110 + i * 28, 420 + rnd.uniform(0, 60), 24, 24, rnd.uniform(120, 260), glass(cols[i % 5]))
    tower("solace_t", 0, 520, 40, 40, 330, glass((250, 250, 255)))
    W.cyl("solace_r", 30, 8, (0, 498, 250), W.mat_emit((150, 206, 255), 2.5), 48, rot=(PI / 2, 0, 0))
    if mode == "night":
        for y in (6, 42, 78):
            for s in (-1, 1):
                W.point((s * 7.2, y, 10.4), 900, (1.0, 0.86, 0.7), 0.8)
        W.area((0, -20, 30), (R(50), 0, 0), 2600, 30, (0.55, 0.66, 1.0))
    P = {"pods": [pod(f"pod{i}", c) for i, c in enumerate(((250, 180, 200), (250, 250, 252), (160, 206, 240), (252, 220, 170)))],
         "fly": [pod(f"fly{i}", c) for i, c in enumerate(((250, 250, 252), (250, 190, 206), (170, 210, 244)))],
         "dr": [drone("dr0", 1.6), drone("dr1", 1.6)], "bird": W.bird("bi", (250, 250, 252))}
    for i, (r, _) in enumerate(P["dr"]):
        W.box(f"bask{i}", (1.5, 1.5, 0.9), (0, 0, -1.2), W.mat_wood((214, 170, 120), planks=False), 0.1, parent=r)
        for k in range(6):
            W.sphere(f"bf{i}{k}", 0.32, (math.cos(k) * 0.5, math.sin(k) * 0.5, -0.65), mat_plastic(((250, 130, 160), (255, 214, 120), (255, 250, 250))[k % 3], rough=0.6), 2, parent=r)
    if mode != "night":
        W.area((0, -40, 40), (R(60), 0, 0), 9000, 40, (1.0, 0.9, 0.9))
    return P


def traffic(st, clock, stop=None):
    P = st.props
    for i, p in enumerate(P["pods"]):
        s = -1 if i % 2 else 1
        y = ((i * 71 + clock * 17) % 290) - 30
        y = 260 - y if s < 0 else y
        if stop is not None:
            y = {0: 27.5 + 30 * (1 - smooth(stop / 0.9)), 1: 6.0 - 26 * (1 - smooth(stop / 0.9))}.get(i, 90 + 40 * i)
            s = 1 if i == 0 else -1
        p.location = (-s * 2.7 if s > 0 else 2.7, y, 0.05 * math.sin(clock * 3 + i))
        p.rotation_euler = (0, 0, 0 if s > 0 and stop is None or stop is not None and i == 0 else PI)
    for i, p in enumerate(P["fly"]):
        p.location = (-60 + ((i * 47 + clock * 9) % 130), 110 + i * 55, 52 + i * 16)
        p.rotation_euler = (0, 0, PI / 2)
    for i, (r, ro) in enumerate(P["dr"]):
        r.location = ((-1) ** i * (5 + 2 * math.sin(clock * 0.4 + i)), 26 + i * 22 - (clock * 3 % 30), 13 + i * 3 + 0.4 * math.sin(clock * 1.7 + i))
        spin(ro, clock)
    b, wl, wr = P["bird"]
    b.location = (-30 + (clock * 7 % 70), 60, 26)
    f = 0.7 * math.sin(clock * 16)
    wl.rotation_euler, wr.rotation_euler = (-f, 0, 0), (f, 0, 0)


def tick_boulevard(st, clock):
    traffic(st, clock)


def cars_stop(st, t, T):
    traffic(st, st.clock + t, stop=max(0.0, t - (st.T("L1") - 0.75)))


def bird_pass(st, t, T):
    b, wl, wr = st.props["bird"]
    t0 = st.T("L1")
    b.location = (16 - (t - t0) * 9, 6, 17 + 0.5 * math.sin(t * 2))
    b.rotation_euler = (0, 0, PI)


# ---------------------------------------------------------------- the square
def set_plaza(mode="day", pink=True):
    if mode == "news":
        W.sky(34, 130, strength=0.8, sun=True, sun_energy=2.4, sun_angle=6, sun_color=(0.9, 0.95, 1.0), dust=3.0)
        expo(-0.8)
    else:
        W.sky(30, 130, strength=0.75, sun=True, sun_energy=4.0, sun_angle=1.6, sun_color=(1.0, 0.9, 0.84))
        expo(-0.95)
    W.box("ground", (900, 900, 1.0), (0, 200, -0.5), W.mat_paving((234, 220, 214), 0.8))
    for i in range(5):
        W.cyl(f"ring{i}", 10 + i * 7, 0.06, (0, 18, 0.01 + 0.012 * (5 - i)), W.mat_paving(((246, 206, 214), (238, 226, 222))[i % 2], 0.8), 64)
    cols = ((250, 206, 216), (214, 224, 246), (252, 232, 214), (228, 214, 244))
    tower("tw", 0, 72, 74, 22, 96, glass((226, 226, 244)))
    W.box("sf", (59, 1.0, 34), (0, 60.4, 30), W.mat_metal((30, 30, 36), 0.3), 0.2)
    P = {"screen": W.plane("screen", 56, 31.5, (0, 59.7, 30), unlit(ad_png(), 2.6), rot=(PI / 2, 0, 0))}
    rnd = random.Random(8)
    for i, (x, y) in enumerate(((-88, 84), (-62, 76), (62, 76), (88, 84), (-104, 40), (104, 40), (-108, 0), (108, 0), (-104, -40), (104, -40), (-60, -90), (-20, -96), (24, -92), (64, -90))):
        tower(f"ts{i}", x, y, 24, 24, rnd.uniform(56, 130), glass(cols[i % 4]))
    for i, (x, y) in enumerate(((-26, 40), (26, 40), (-34, 20), (34, 20), (-32, 0), (32, 0), (-26, -24), (26, -24), (0, -36), (-12, -36), (13, -37))):
        blossom(x, y, 15 + i % 3 * 2, 6, 60 + i, pink)
        W.cyl(f"pt{i}", 2.6, 1.2, (x, y, 0.6), soft((250, 240, 236)), 28)
    W.cyl("fo1", 6.4, 1.4, (-17, 27, 0.7), soft((250, 240, 236)), 48); W.cyl("fo2", 5.8, 0.2, (-17, 27, 1.35), W.mat_glass((150, 206, 236), 0.02), 48)
    W.cyl("fo3", 0.6, 3.4, (-17, 27, 2.0), soft((250, 240, 236)), 20); W.sphere("fo4", 1.1, (-17, 27, 4.4), W.mat_emit((190, 226, 255), 1.0), 3)
    for i, (x, y, a) in enumerate(((-20, 12, 1.2), (20, 14, -1.3), (22, 30, -1.8), (17, -14, -2.4), (-18, -12, 2.4))):
        W.bench(x, y, a, f"pb{i}")
    for i, (x, y) in enumerate(((13, 40), (-9, 44), (24, 4), (-24, -4))):
        planter(x, y, 7, 2.4, 60 + i)
    # a flower kiosk and an ice-cream cart
    W.box("kio", (7, 5, 6), (27, 12, 3), soft((252, 232, 236)), 0.1); W.box("kioa", (8.4, 7, 0.4), (27, 11, 6.4), W.mat_fabric_soft((246, 150, 176)), 0.1, rot=(0.12, 0, 0))
    flower_bed(24, 30, 7.2, 8.6, 900, step=0.8)
    W.box("ice", (4.4, 2.4, 2.8), (-25, 7, 1.9), W.mat_paint((250, 250, 252), 0.3), 0.3); W.cyl("icep", 0.1, 8, (-25, 7, 4), W.mat_metal((220, 220, 226), 0.3), 10)
    W.cyl("iceu", 3.2, 0.5, (-25, 7, 8), W.mat_fabric_soft((150, 206, 236)), 8)
    for s in (-1, 1):
        for y in (-18, 6, 30):
            W.cyl(f"pl{s}{y}", 0.18, 12, (s * 14.5, y, 6), mat_plastic((250, 246, 248), rough=0.3), 12); W.sphere(f"plb{s}{y}", 0.8, (s * 14.5, y, 12.4), W.mat_emit((255, 236, 226), 1.4), 2)
            W.box(f"pbn{s}{y}", (2.0, 0.1, 4.2), (s * 14.5 + s * 1.2, y, 9), W.mat_fabric_soft((248, 160, 184) if y % 4 else (150, 200, 240)), 0.02)
    P["dr"] = [drone("pd0", 1.4), drone("pd1", 1.4)]
    P["bird"] = W.bird("pbi", (250, 250, 252))
    P["mats"] = None
    W.area((0, -40, 40), (R(60), 0, 0), 9000, 40, (1.0, 0.92, 0.9))
    return P


def tick_plaza(st, clock):
    P = st.props
    for i, (r, ro) in enumerate(P["dr"]):
        # beside the big screen, never in front of a face on it
        r.location = ((-1 if i % 2 else 1) * (37 + 3 * math.sin(clock * 0.3 + i * 2.4)), 40 + 7 * math.cos(clock * 0.3 + i * 2.4), 15 + 4 * i + 0.4 * math.sin(clock * 1.5))
        spin(ro, clock)
    b, wl, wr = P["bird"]
    b.location = (-34 + (clock * 8 % 80), 48, 51 + math.sin(clock))
    f = 0.7 * math.sin(clock * 16)
    wl.rotation_euler, wr.rotation_euler = (-f, 0, 0), (f, 0, 0)
    screen(st, ad_png(), 2.6)


def screen(st, path, s=2.6, obj="screen"):
    m = unlit(path, s)
    o = st.props[obj]
    if o.data.materials[0] is not m:
        o.data.materials[0] = m


def screen_ad(st, t, T):
    pass


def screen_hack(st, t, T):
    flick = t < 0.35 or T - t < 0.35
    f = int(t * 12)
    if flick and f % 2:
        screen(st, ad_png())
    else:
        screen(st, hack_png(f % 4 if random.Random(f // 2).random() < 0.45 or flick else 0), 2.8)


# ---------------------------------------------------------------- night street
def wet():
    return mat_plastic((30, 34, 44), rough=0.1, coat=1.0)


def set_street_night(mode="rain", ears=1, lamps=True):
    """A long street in the rain, running along Y. Road x -7..7, pavements to 13, shops and flats on both sides."""
    W.sky(-10, 200, strength=0.14, sun=False, night=True)
    expo(0.75)
    W.box("road", (15, 260, 0.6), (0, 40, -0.3), wet())
    for s in (-1, 1):
        W.box(f"walk{s}", (8, 260, 0.9), (s * 11.4, 40, -0.2), W.mat_paving((120, 124, 136), 0.7))
        W.box(f"gut{s}", (0.4, 260, 1.0), (s * 7.4, 40, -0.2), soft((150, 152, 160)))
    for y in range(-80, 160, 12):
        W.box(f"dash{y}", (0.35, 5, 0.03), (0, y, 0.02), soft((210, 210, 214)))
    rnd = random.Random(5)
    walls = [W.mat_brick((120, 70, 64)), soft((110, 116, 140)), soft((140, 118, 120)), W.mat_brick((96, 74, 84))]
    signs = [((255, 110, 150), "CAFE"), ((110, 200, 255), "24H"), ((255, 200, 110), "BAKERY"), ((160, 255, 200), "BOOKS"), ((255, 130, 90), "NOODLES"), ((200, 160, 255), "MUSIC")]
    for s in (-1, 1):
        root = empty(f"nb{s}", (s * 15.4, 0, 0))
        root.rotation_euler = (0, 0, -s * PI / 2)
        y = -90
        k = 0
        while y < 170:
            w = rnd.uniform(20, 30)
            a, b = (-(y + w), -y) if s > 0 else (y, y + w)
            W.building(a + 0.2, b - 0.2, 0.0, 22, rnd.choice([2, 3, 3, 4]), walls[k % 4], night=True, seed=700 + k + (50 if s > 0 else 0),
                       ground_shop=k % 3 != 2, parent=root, lit_ratio=0.5, floor_h=9.5)
            c, txt = signs[(k + (3 if s > 0 else 0)) % 6]
            if k % 3 != 2:
                sw = (b - a) - 3.0
                o = W.plane(f"shopin{s}{k}", sw, 5.4, (s * 15.12, y + w / 2, 3.5), unlit(shop_png((k + (3 if s > 0 else 0)) % 6), 0.42), rot=(PI / 2, 0, -s * PI / 2))
                W.box(f"shopsill{s}{k}", (0.5, sw + 0.6, 0.8), (s * 15.0, y + w / 2, 0.5), soft((70, 60, 64)))
                for q in range(4):
                    W.box(f"shopm{s}{k}{q}", (0.14, 0.16, 5.4), (s * 15.0, y + w / 2 - sw / 2 + q * sw / 3, 3.5), mat_plastic((40, 38, 44), rough=0.5))
            p = pic("sign_" + txt, (420, 120), lambda im, d, txt=txt, c=c: d.text((210, 60), txt, font=font(92), fill=c + (255,), anchor="mm"), bg=(16, 16, 22, 255))
            o = W.plane(f"neon{s}{k}", 6.4, 1.8, (s * 14.6, y + w / 2, 9.1), unlit(p, 2.2), rot=(PI / 2, 0, -s * PI / 2))
            if k % 2 == 0:
                W.point((s * 12.8, y + w / 2, 8.2), 90, tuple(v / 255 for v in c), 1.0)
            y += w
            k += 1
        for i, y in enumerate(range(-66, 150, 24)):
            if lamps:
                W.cyl(f"nl{s}{y}", 0.2, 13, (s * 8.6, y + (12 if s > 0 else 0), 6.5), W.mat_metal((40, 42, 50), 0.4), 12)
                W.box(f"nla{s}{y}", (2.6, 0.24, 0.24), (s * 7.4, y + (12 if s > 0 else 0), 12.9), W.mat_metal((40, 42, 50), 0.4))
                W.box(f"nlb{s}{y}", (1.3, 0.8, 0.16), (s * 6.4, y + (12 if s > 0 else 0), 12.75), W.mat_emit((255, 222, 176), 26.0))
                if -42 <= y <= 110:
                    W.spot((s * 6.4, y + (12 if s > 0 else 0), 12.5), (0, 0, 0), 900, (1.0, 0.82, 0.6), 125, 0.9, 0.6)
    # street furniture, all on the pavement
    for i, (x, y) in enumerate(((12.6, 6), (-12.4, 22), (12.6, 42), (-12.6, 60), (12.4, -20), (-12.6, -14))):
        W.box(f"bin{i}", (1.6, 1.6, 2.8), (x, y, 1.6), W.mat_paint((60, 74, 84), 0.4), 0.15)
        W.box(f"box{i}", (2.0, 1.6, 1.5), (x + 0.2, y + 2.6, 1.0), W.mat_cardboard(), 0.05, rot=(0, 0, 0.3 * i))
    for i, y in enumerate((14, 52, -34)):
        c = W.car(f"ncar{i}", ((150, 170, 200), (200, 90, 100), (230, 230, 236))[i])
        c.location = ((-5.3, 104, 0), (5.3, 124, 0), (5.3, -66, 0))[i]     # parked clear of every run
        c.rotation_euler = (0, 0, PI / 2)
    dim_windows(0.34)
    rain = Rain((-14, 14, -30, 30), 460, 3)
    P = {"rain": rain, "o": rain.o, "dr": [drone("nd0", 2.0), drone("nd1", 2.0)], "sp": []}
    for i, (r, _) in enumerate(P["dr"]):
        l = W.spot((0, 0, -0.4), (0, 0, 0), 2600, (1.0, 0.24, 0.2) if i else (0.8, 0.9, 1.0), 26, 0.3, 0.2)
        l.parent = r
        P["sp"].append(l)
    W.area((0, 30, 34), (0, 0, 0), 2200, 60, (0.5, 0.62, 1.0))
    return P


def follow_rain(st, clock):
    y = st.cam.location.y
    st.props["rain"].tick(clock, round(y / 10) * 10 + 14 * (1 if st.cam.rotation_euler.z == 0 else 1) - 8)


def tick_street_night(st, clock):
    follow_rain(st, clock)
    for r, ro in st.props["dr"]:
        r.location = (0, 0, -300)


def drone_hunt(st, t, T):
    """Two drones over the runner, their light cones on the road around him."""
    s = st.fig["NOAH"].now
    for i, (r, ro) in enumerate(st.props["dr"]):
        r.location = (s["x"] + (-3.6 if i else 3.8) + 1.2 * math.sin(t * 1.3 + i * 2), s["y"] + 7 + i * 5 + math.sin(t * 0.9 + i), 12.5 + i * 1.6 + 0.4 * math.sin(t * 2.4 + i))
        r.rotation_euler = (0.16, 0.06 * math.sin(t * 2 + i), 0)
        spin(ro, t)
        aim = Vector((s["x"], s["y"], 1.5)) - r.location
        st.props["sp"][i].rotation_euler = aim.to_track_quat("-Z", "Y").to_euler()


# ---------------------------------------------------------------- the alley with three doors
def set_alley(mode="rain"):
    W.sky(-10, 200, strength=0.14, sun=False, night=True)
    expo(0.8)
    W.box("floor", (18, 90, 0.6), (0, -20, -0.3), wet())
    b1, b2 = W.mat_brick((132, 78, 66)), W.mat_brick((104, 76, 80))
    W.box("wl", (2, 90, 30), (-8.6, -20, 15), b1); W.box("wr", (2, 90, 30), (8.6, -20, 15), b2)
    # end wall with an opening for the blue door
    W.box("we1", (6.8, 1.4, 30), (-5.4, 18.5, 15), b2); W.box("we2", (6.8, 1.4, 30), (5.4, 18.5, 15), b2); W.box("we3", (4.2, 1.4, 22.6), (0, 18.5, 18.7), b2)
    fr = soft((70, 76, 90))
    for s in (-1, 1):
        W.box(f"df{s}", (0.4, 1.7, 7.6), (s * 2.1, 18.4, 3.8), fr)
    W.box("dft", (4.6, 1.7, 0.4), (0, 18.4, 7.5), fr); W.box("dstep", (4.8, 1.6, 0.3), (0, 17.0, 0.15), soft((130, 130, 140)), 0.03)
    for x, c in ((-5.4, (150, 52, 52)), (5.4, (110, 112, 118))):
        W.box(f"fd{x}", (3.0, 0.4, 6.6), (x, 17.7, 3.3), W.mat_paint(c, 0.5), 0.05); W.sphere(f"fk{x}", 0.14, (x + 1.1, 17.4, 3.2), W.mat_metal((200, 190, 160), 0.3), 2)
    hinge = empty("bdoor", (-1.85, 18.0, 0))
    W.box("bd", (3.7, 0.34, 7.2), (1.85, 0, 3.65), W.mat_paint((44, 104, 200), 0.4), 0.05, parent=hinge)
    for z in (2.0, 5.2):
        W.box(f"bdp{z}", (2.7, 0.1, 2.2), (1.85, -0.2, z), W.mat_paint((36, 88, 176), 0.4), 0.04, parent=hinge)
    W.sphere("bdk", 0.17, (3.3, -0.3, 3.5), W.mat_metal((236, 200, 110), 0.25), 2, parent=hinge)
    # the small room behind it
    W.box("rf", (12, 14, 0.6), (0, 26, -0.3), W.mat_wood((110, 78, 54))); W.box("rb", (12, 1, 12), (0, 32, 6), W.mat_brick((150, 92, 70)))
    W.box("rl", (1, 14, 12), (-5.5, 26, 6), b1); W.box("rr", (1, 14, 12), (5.5, 26, 6), b1); W.box("rc", (12, 14, 0.6), (0, 26, 12), soft((60, 56, 60)))
    frame("ra", 1.5, 31.4, 5.4, 4.2, 3.1, art_png(3)); lamp_string((-4, 24, 9), (4, 30, 9), 5, 0.8, light=160)
    # clutter
    for i, (x, y, w, d, h, c) in enumerate(((-6.0, 6, 3.4, 5, 3.6, (52, 96, 80)), (6.0, -3, 3.4, 5, 3.6, (60, 76, 110)))):
        W.box(f"dump{i}", (w, d, h), (x, y, h / 2 + 0.2), W.mat_paint(c, 0.5), 0.15); W.box(f"dumpl{i}", (w + 0.3, d + 0.3, 0.3), (x, y, h + 0.35), mat_plastic((36, 40, 46), rough=0.6), 0.1)
    for i, (x, y, s) in enumerate(((6.2, 9, 1.9), (5.4, 11.4, 1.5), (6.5, 11, 1.4), (-6.4, -6, 1.8), (-5.8, -8.4, 1.4), (6.4, -12, 1.7), (-6.6, 11.2, 1.4))):
        W.box(f"crt{i}", (s, s, s), (x, y, s / 2), W.mat_cardboard() if i % 2 else W.mat_wood((130, 96, 66), planks=False), 0.05, rot=(0, 0, 0.35 * i))
    W.box("crtop", (1.3, 1.3, 1.3), (6.0, 9.2, 2.55), W.mat_cardboard(), 0.04, rot=(0, 0, 0.5))
    for i, (x, y) in enumerate(((-7.3, 0), (7.3, 5), (-7.3, -18), (7.3, -20))):
        W.cyl(f"pipe{i}", 0.24, 26, (x, y, 13), W.mat_metal((110, 104, 100), 0.5), 12)
        W.box(f"ac{i}", (1.5, 3, 2.2), (x * 0.94, y + 5, 10 + i), W.mat_paint((170, 174, 180), 0.5), 0.1)
    for s in (-1, 1):
        for y in (-30, -12, 6):
            for z in (12, 20):
                W.box(f"aw{s}{y}{z}", (0.3, 3, 4), (s * 7.6, y, z), W.mat_window((y + z) % 4 == 0, (255, 200, 130), 2.0), 0.03)
    for i, (y, z) in enumerate(((4, 15), (-10, 17), (-24, 16))):
        W.cyl(f"cl{i}", 0.04, 16, (0, y, z), mat_plastic((30, 30, 34)), 6, rot=(0, PI / 2, 0))
        for k in range(4):
            W.box(f"clo{i}{k}", (1.5, 0.08, 2.0), (-4.5 + k * 2.9, y, z - 1.1), W.mat_fabric_soft(((190, 90, 90), (220, 214, 200), (90, 120, 150), (210, 170, 90))[(k + i) % 4]), 0.02)
    # one warm lamp above the blue door, a cold one behind
    W.box("bl", (1.4, 0.7, 0.4), (0, 17.2, 8.9), W.mat_emit((255, 214, 150), 26.0), 0.05); W.spot((0, 15.0, 9.4), (R(12), 0, 0), 2600, (1.0, 0.8, 0.55), 110, 0.8, 0.4)
    W.spot((0, -44, 18), (R(62), 0, 0), 26000, (0.55, 0.68, 1.0), 60, 0.7, 1.2); W.area((0, -2, 24), (0, 0, 0), 5200, 14, (0.5, 0.62, 1.0))
    for i, (x, y) in enumerate(((-7.0, -8), (7.0, -22))):
        W.box(f"wl{i}", (0.6, 1.2, 0.5), (x, y, 9.4), W.mat_emit((255, 200, 130), 16.0), 0.05)
        W.point((x * 0.86, y, 8.6), 420, (1.0, 0.76, 0.5), 0.6)
    rain = Rain((-7, 7, -30, 17), 300, 3)
    return {"rain": rain, "o": rain.o, "door": hinge}


def tick_alley(st, clock):
    st.props["rain"].tick(clock)
    st.props["door"].rotation_euler = (0, 0, 0)


def door_open(st, t, T):
    u = smooth(t / 0.45) if st.beat["id"] == "late" else 1.0
    st.props["door"].rotation_euler = (0, 0, 1.75 * u)


def door_shut(st, t, T):
    st.props["door"].rotation_euler = (0, 0, 1.75 * (1 - smooth(t / 0.3)))


# ---------------------------------------------------------------- the hideout
def map_png():
    def dr(im, d):
        rnd = random.Random(4)
        for x in range(0, 900, 60):
            d.line([x, 0, x + rnd.randint(-20, 20), 600], fill=(120, 140, 160, 255), width=6)
        for y in range(0, 600, 54):
            d.line([0, y, 900, y + rnd.randint(-16, 16)], fill=(120, 140, 160, 255), width=6)
        for _ in range(10):
            x, y = rnd.randint(60, 840), rnd.randint(60, 540)
            d.ellipse([x - 16, y - 16, x + 16, y + 16], outline=(200, 40, 40, 255), width=6)
        d.line([120, 480, 300, 330, 520, 360, 760, 130], fill=(200, 40, 40, 255), width=8)
        d.ellipse([720, 90, 800, 170], fill=(250, 200, 50, 255))
    return pic("map", (900, 600), dr, bg=(236, 226, 200, 255))


def crt_png(i):
    def dr(im, d):
        rnd = random.Random(i)
        for y in range(16, 230, 18):
            x = 16
            for _ in range(rnd.randint(2, 5)):
                w = rnd.randint(16, 70)
                d.rectangle([x, y, x + w, y + 8], fill=(110, 240, 160, 255))
                x += w + 12
    return pic(f"crt{i}", (320, 240), dr, bg=(8, 26, 18, 255))


def set_base(mode="lamp"):
    """The Unplugged live here: a brick cellar with string lights, books, paintings, old computers. 34 x 34."""
    W.sky(-10, 0, strength=0.03, sun=False, night=True)
    expo(1.2)
    br, br2 = W.mat_brick((156, 92, 70)), W.mat_brick((128, 78, 64))
    W.box("floor", (36, 36, 1), (0, 0, -0.5), W.mat_wood((120, 86, 60)))
    W.box("wb", (36, 1, 15), (0, 17.5, 7.5), br); W.box("wf", (36, 1, 15), (0, -17.5, 7.5), br); W.box("wl", (1, 36, 15), (-17.5, 0, 7.5), br2); W.box("wr", (1, 36, 15), (17.5, 0, 7.5), br2)
    W.box("ceil", (36, 36, 1), (0, 0, 14.6), soft((90, 78, 74)))
    for y in (-10, 0, 10):
        W.box(f"beam{y}", (36, 1.0, 1.2), (0, y, 13.6), W.mat_wood((90, 62, 44), planks=False), 0.05)
    for s in (-1, 1):
        for y in (-10, 10):
            W.box(f"col{s}{y}", (1.6, 1.6, 14), (s * 15.6, y, 7), br, 0.05)
    for i, z in enumerate((11.8, 12.5)):
        W.cyl(f"pp{i}", 0.26, 36, (0, 16.6 - i * 0.2, z), W.mat_metal((150, 96, 64), 0.4), 12, rot=(0, PI / 2, 0))
    lamp_string((-15, 14, 12.4), (15, 13, 12.4), 10, 1.4, light=420); lamp_string((-15, -3, 12.4), (15, 3, 12.4), 10, 1.4, light=420); lamp_string((-15, -14, 12.4), (15, -13, 12.4), 10, 1.4, light=300)
    # map table
    W.box("mt", (8, 4.4, 0.3), (-8.5, 11.6, 3.3), W.mat_wood((140, 98, 64), planks=False), 0.06)
    for sx in (-3.6, 3.6):
        for sy in (-1.8, 1.8):
            W.box(f"mtl{sx}{sy}", (0.35, 0.35, 3.2), (-8.5 + sx, 11.6 + sy, 1.6), W.mat_wood((110, 76, 50), planks=False), 0.03)
    W.plane("map", 6, 3.8, (-8.6, 11.6, 3.47), cast.mat_decal(map_png()))
    for i, (x, y) in enumerate(((-5.6, 12.6), (-11.6, 10.4))):
        W.cyl(f"can{i}", 0.2, 0.9, (x, y, 3.9), mat_plastic((250, 244, 226), rough=0.6), 12); W.sphere(f"fl{i}", 0.12, (x, y, 4.5), W.mat_emit((255, 190, 90), 30.0), 2)
    # Juno's desk: a wall of old monitors
    W.box("jd", (9, 2.8, 0.3), (12.0, 14.6, 3.3), W.mat_wood((140, 98, 64), planks=False), 0.05); W.box("jdl", (0.4, 2.4, 3.2), (7.9, 14.6, 1.6), W.mat_wood((110, 76, 50), planks=False)); W.box("jdr", (0.4, 2.4, 3.2), (16.1, 14.6, 1.6), W.mat_wood((110, 76, 50), planks=False))
    for i, (x, z, w) in enumerate(((9.6, 4.8, 2.6), (12.4, 4.9, 2.8), (15.1, 4.7, 2.4), (10.8, 7.5, 2.4), (13.6, 7.6, 2.5))):
        W.box(f"crtb{i}", (w, 1.8, w * 0.8), (x, 15.2, z), mat_plastic((206, 196, 176), rough=0.5), 0.15)
        W.plane(f"crts{i}", w * 0.78, w * 0.58, (x, 14.27, z + 0.05), unlit(crt_png(i), 1.6), rot=(PI / 2, 0, 0))
    W.box("jkb", (2.4, 0.9, 0.2), (12.2, 13.6, 3.55), mat_plastic((206, 196, 176), rough=0.6), 0.05)
    chair(11.6, 9.4, -1.0, "jch"); W.point((12, 12.6, 6.4), 60, (0.5, 1.0, 0.7), 0.6)
    # Mara's wall
    for i, (x, z, w, h) in enumerate(((-3.0, 8.8, 5.2, 3.8), (2.4, 9.0, 4.4, 3.2), (6.4, 9.6, 2.8, 2.2))):
        frame(f"mp{i}", x, 16.85, z, w, h, art_png(i * 3), wood=(150, 110, 76))
    for i, (y, z, w, h) in enumerate(((-6, 7.4, 5.6, 4.2), (2, 8.4, 4.4, 3.4))):
        frame(f"mpl{i}", -16.9, y, z, w, h, art_png(i + 5), PI / 2, (150, 110, 76))
    W.box("eas", (0.2, 0.2, 7), (-13.6, 4.4, 3.5), W.mat_wood((150, 110, 76), planks=False), 0.03, rot=(0.15, 0, 0)); frame("easp", -13.6, 3.7, 4.6, 3.6, 2.7, art_png(0), 0.5)
    shelf(16.5, 1.0, 9, 9, -PI / 2, 11, (130, 92, 62)); shelf(16.5, -8.5, 7, 9, -PI / 2, 12, (130, 92, 62)); shelf(4, -16.6, 10, 9, PI, 13, (130, 92, 62))
    so = W.mat_fabric_soft((96, 116, 96))
    W.box("s1", (3.8, 9, 1.5), (-14.4, -8, 1.3), so, 0.35); W.box("s2", (1.0, 9, 3.2), (-16.3, -8, 2.4), so, 0.35)
    for s in (-1, 1):
        W.box(f"s3{s}", (4.2, 1.0, 2.4), (-14.5, -8 + s * 4.7, 1.5), so, 0.3)
    W.box("bl", (1.4, 3, 0.5), (-14, -6, 2.2), W.mat_fabric_soft((222, 170, 80)), 0.15, rot=(0.1, 0, 0.3))
    W.box("rug", (15, 11, 0.08), (0, 3, 0.04), W.mat_fabric_soft((150, 60, 54)), 0.02); W.box("rug_i", (13, 9, 0.1), (0, 3, 0.05), W.mat_fabric_soft((206, 160, 110)), 0.02)
    for i, (x, y, s) in enumerate(((8.6, -14, 2.4), (11.2, -14.4, 2.0), (9.2, -13.8, 1.6), (14.6, -14.2, 2.6), (3.9, 14.9, 2.2))):
        W.box(f"crate{i}", (s, s, s), (x, y, s / 2 + (2.4 if i == 2 else 0)), W.mat_wood((150, 112, 74), planks=False), 0.06, rot=(0, 0, 0.2 * i))
    plant(-15.2, 14.8, 5, 8, (170, 100, 70)); plant(7.0, 15.4, 4, 9, (170, 100, 70))
    W.box("way", (0.4, 5.0, 8.2), (-16.95, -1.6, 4.1), mat_plastic((36, 28, 26), rough=0.9, coat=0)); W.box("wayf", (0.7, 5.8, 0.5), (-16.9, -1.6, 8.4), W.mat_wood((90, 62, 44), planks=False))
    W.area((0, -9, 13), (R(26), 0, 0), 420, 16, (1.0, 0.82, 0.62))
    W.box("lt", (5.0, 3.0, 0.3), (0.6, 3.6, 1.9), W.mat_wood((140, 98, 64), planks=False), 0.06)
    for sx in (-2.1, 2.1):
        for sy in (-1.1, 1.1):
            W.box(f"ltl{sx}{sy}", (0.3, 0.3, 1.8), (0.6 + sx, 3.6 + sy, 0.9), W.mat_wood((110, 76, 50), planks=False))
    for i, (x, y) in enumerate(((-0.8, 3.2), (1.0, 4.3), (2.2, 3.0))):
        W.cyl(f"mug{i}", 0.3, 0.6, (x, y, 2.35), mat_plastic(((200, 90, 70), (240, 200, 90), (90, 140, 160))[i], rough=0.4), 18)
    W.box("rad", (1.8, 0.8, 1.1), (0.4, 3.9, 2.6), mat_plastic((120, 60, 46), rough=0.4), 0.12); W.cyl("radk", 0.2, 0.1, (0.9, 3.46, 2.6), W.mat_metal((220, 190, 120), 0.3), 16, rot=(PI / 2, 0, 0))
    P = {"crt": [bpy.data.objects[f"crts{i}"] for i in range(5)], "dot": W.cyl("dot", 0.2, 0.05, (0, 0, -50), mat_plastic((252, 206, 40), rough=0.4), 24),
         "brush": empty("brush", (0, 0, -50)), "alarm": W.area((0, 0, 13.4), (0, 0, 0), 0.0, 20, (1.0, 0.1, 0.06))}
    return P


def tick_base(st, clock):
    P = st.props
    P["dot"].location = (0, 0, -50)
    P["brush"].location = (0, 0, -50)
    P["alarm"].data.energy = 0.0
    for i, o in enumerate(P["crt"]):
        o.data.materials[0] = unlit(crt_png(i), 1.6)


def lamps(st, t, T):
    pass


def ring_png():
    def dr(im, d):
        d.ellipse([90, 50, 230, 190], outline=(120, 200, 255, 255), width=20)
        d.ellipse([142, 102, 178, 138], fill=(230, 246, 255, 255))
    return pic("ring", (320, 240), dr, bg=(6, 14, 30, 255))


def board_png():
    """The chess game that is still waiting."""
    def dr(im, d):
        s = 28
        for i in range(8):
            for j in range(8):
                d.rectangle([48 + i * s, 8 + j * s, 48 + i * s + s - 1, 8 + j * s + s - 1], fill=(150, 206, 246, 255) if (i + j) % 2 == 0 else (30, 60, 110, 255))
        for i, j, c in ((0, 6, 1), (1, 6, 1), (3, 4, 1), (4, 7, 1), (6, 6, 1), (2, 1, 0), (5, 2, 0), (4, 0, 0), (3, 3, 0), (7, 1, 0)):
            x, y = 48 + i * s + s // 2, 8 + j * s + s // 2
            col = (255, 250, 240, 255) if c else (8, 12, 24, 255)
            d.ellipse([x - 8, y - 11, x + 8, y + 1], fill=col); d.rectangle([x - 8, y, x + 8, y + 9], fill=col)
    return pic("board", (320, 240), dr, bg=(6, 14, 30, 255))


def screens_on(st, t, T):
    """Every old screen in the room wakes up at once."""
    P = st.props
    on = st.T("L0") - 0.35
    mv = st.T("L2") - 0.1
    for i, o in enumerate(P["crt"]):
        if t < 0.2:
            continue
        o.data.materials[0] = unlit(crt_png((i + int(t * 14)) % 5), 2.6 if int(t * 22 + i) % 2 else 0.4) if t < on else unlit(board_png() if t > mv else ring_png(), 2.4)
    P["alarm"].data.color = (0.2, 0.5, 1.0)
    P["alarm"].data.energy = 900 * smooth((t - on) / 0.2)


def dot(st, t, T):
    """The brush touches his open hand and leaves one yellow dot."""
    P = st.props
    a, b = st.fig["MARA"], st.fig["NOAH"]
    hm, hn = anim.hand_world(a.rig, "arm_r"), anim.hand_world(b.rig, "arm_l")
    hit = 1.1
    if not P["brush"].children:
        W.cyl("br1", 0.06, 1.5, (0, 0, 0.6), W.mat_wood((190, 140, 90), planks=False), 10, parent=P["brush"])
        W.cyl("br2", 0.1, 0.34, (0, 0, -0.26), mat_plastic((252, 206, 40), rough=0.5), 12, parent=P["brush"])
    tip = hn + Vector((0, 0, 0.55))
    P["brush"].location = hm.lerp(tip, 0.75) + Vector((0, 0, 0.35 - 0.3 * math.exp(-((t - hit) / 0.18) ** 2)))
    P["brush"].rotation_euler = (0.2, -0.5, 0)
    if t > hit:
        P["dot"].location = hn + Vector((0, 0, 0.46))
        P["dot"].rotation_euler = (0.1, 0, 0)
    if t > st.T("L0e"):
        P["brush"].location = hm + Vector((0, 0, 0.5))


# ---------------------------------------------------------------- the president's office
def set_office_president(mode="night"):
    W.sky(-3, 190, strength=0.35, sun=False)
    expo(0.45)
    wood, wall = W.mat_wood((104, 66, 46), planks=False), soft((60, 74, 104))
    W.box("floor", (46, 40, 1), (0, 0, -0.5), W.mat_wood((112, 74, 52))); W.box("rug", (28, 20, 0.1), (0, 3, 0.04), W.mat_fabric_soft((34, 52, 104)), 0.02); W.box("rugi", (25, 17, 0.12), (0, 3, 0.05), W.mat_fabric_soft((60, 80, 134)), 0.02)
    W.box("wl", (1, 40, 20), (-20, 0, 10), wall); W.box("wr", (1, 40, 20), (20, 0, 10), wall); W.box("ceil", (46, 40, 1), (0, 0, 20), soft((210, 206, 200)))
    W.box("wb1", (11, 1, 20), (-15, 19, 10), wall); W.box("wb2", (11, 1, 20), (15, 19, 10), wall); W.box("wb3", (20, 1, 2.4), (0, 19, 1.2), wall); W.box("wb4", (20, 1, 3), (0, 19, 18.4), wall)
    for x in (-9.6, -3.2, 3.2, 9.6):
        W.box(f"m{x}", (0.4, 0.8, 15), (x, 19, 9.6), mat_plastic((236, 234, 228), rough=0.4))
    for x in (-10.6, 10.6):
        W.box(f"cu{x}", (3.0, 0.7, 17), (x, 17.8, 8.8), W.mat_fabric_soft((150, 40, 48)), 0.25)
    # outside: the company's tower, taller than everything
    tower("sol", 0, 190, 34, 30, 240, glass((90, 110, 150), lit=0.42), z0=-70); W.cyl("solr", 15, 3, (0, 173, 70), W.mat_emit((120, 200, 255), 7.0), 48, rot=(PI / 2, 0, 0)); W.cyl("solr2", 11.5, 3.3, (0, 172.8, 70), mat_plastic((20, 30, 50)), 48, rot=(PI / 2, 0, 0))
    W.sphere("sold", 4, (0, 171, 70), W.mat_emit((190, 230, 255), 9.0), 3)
    rnd = random.Random(3)
    for i in range(12):
        x = -150 + i * 26
        if abs(x) > 24:
            tower(f"o{i}", x, 210 + rnd.uniform(0, 60), 22, 22, rnd.uniform(60, 130), glass((70, 84, 110), lit=0.28), z0=-70)
    W.box("dk", (13, 4.4, 0.4), (0, 7.4, 3.7), wood, 0.08); W.box("dkf", (12.2, 0.4, 3.4), (0, 5.8, 1.8), wood, 0.05); W.box("dks1", (0.5, 3.6, 3.4), (-6, 7.4, 1.8), wood); W.box("dks2", (0.5, 3.6, 3.4), (6, 7.4, 1.8), wood)
    for i, x in enumerate((-3.6, 0, 3.6)):
        W.box(f"dkp{i}", (2.8, 0.2, 2.2), (x, 5.55, 1.8), W.mat_wood((126, 82, 56), planks=False), 0.05)
    W.cyl("seal", 1.0, 0.16, (0, 5.4, 1.9), W.mat_metal((220, 180, 90), 0.3), 32, rot=(PI / 2, 0, 0))
    W.box("pap", (1.8, 1.3, 0.12), (-2.6, 7.0, 3.95), mat_plastic((248, 246, 240), rough=0.8), 0.01, rot=(0, 0, 0.12)); W.box("fold", (1.9, 1.4, 0.16), (2.8, 7.0, 3.98), mat_plastic((150, 40, 46), rough=0.6), 0.02, rot=(0, 0, -0.15))
    W.cyl("lampb", 0.14, 1.7, (-5.2, 7.8, 4.7), W.mat_metal((220, 180, 90), 0.3), 12); W.box("lamph", (1.7, 0.8, 0.5), (-5.2, 7.6, 5.7), W.mat_emit((190, 240, 200), 3.0), 0.1)
    ch = W.mat_fabric_soft((110, 34, 40))
    W.box("chs", (3.4, 3, 0.7), (0, 10.6, 2.25), ch, 0.2); W.box("chb", (3.6, 0.8, 5.0), (0, 12.2, 4.4), ch, 0.35)
    for s in (-1, 1):
        r = empty(f"flag{s}", (s * 8.2, 14.6, 0))
        W.cyl(f"fp{s}", 0.12, 12, (0, 0, 6), W.mat_metal((220, 180, 90), 0.3), 12, parent=r); W.box(f"ff{s}", (0.7, 1.4, 6.4), (s * 0.4, -0.3, 8.0), W.mat_fabric_soft((40, 60, 130) if s < 0 else (120, 190, 250)), 0.25, parent=r)
        shelf(s * 19.0, 6, 11, 12, -s * PI / 2, 30 + s, (104, 66, 46)); frame(f"por{s}", s * 14.6, 18.3, 10.5, 5, 6.4, art_png(7 + s), wood=(200, 160, 80))
        W.box(f"arm{s}", (3.6, 3.6, 1.6), (s * 9, 0, 1.2), W.mat_fabric_soft((60, 80, 120)), 0.4); W.box(f"armb{s}", (1.0, 3.6, 3.6), (s * 10.6, 0, 2.6), W.mat_fabric_soft((60, 80, 120)), 0.4)
    W.point((-5.2, 7.0, 6.6), 120, (0.85, 1.0, 0.8), 0.5); W.area((0, 16.5, 10), (R(-80), 0, 0), 700, 16, (0.55, 0.7, 1.0)); W.area((0, -8, 19), (R(12), 0, 0), 900, 18, (1.0, 0.86, 0.7))
    return {}
