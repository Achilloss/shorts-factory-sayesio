"""Places and effects of the last episode: the barred tunnel, the wall called NOTHING, the plug room, the sea and one little bench."""
import math
import random

import bpy
from mathutils import Vector

import anim
import sets_common as C
from sets_common import *  # noqa: F401,F403
from sets_ep1 import *  # noqa: F401,F403
from sets_ep2 import *  # noqa: F401,F403
from sets_ep3 import *  # noqa: F401,F403
from sets_common import BLUE, PI, R, W, chair, empty, expo, frame, glass, lerp, mat_plastic, plant, show, smooth, soft
from sets_ep2 import cast_decal
from sets_ep3 import _news, coin_prop, face_png, fwd, hand, once, rice_fall, sea_png

GONE = (0, 0, -60)


def helm(st, who, on):
    for o in st.fig[who].rig["helm"]:
        show(o, on)
    for o in st.fig[who].rig["head"].children:      # thick hair does not fit under a helmet
        if "_hair_" in o.name:
            show(o, not on)


def put(o, loc, rot=(0, 0, 0)):
    o.location, o.rotation_euler = loc, rot


# ---------------------------------------------------------------- she has learned
def gate_heart(st, t, T):
    P = st.props
    a = st.T("L0") + 1.3
    P["face"].data.materials[0] = C.unlit(face_png(t < a), 1.4)
    P["scanl"].data.color = (0.4, 1.0, 0.6) if t < a else (1.0, 0.3, 0.25)
    P["scanl"].data.energy = 260 if t < a else 420


def rice_fall4(st, t, T):
    rice_fall(st, t, T)


def hole_png():
    def dr(im, d):
        rnd = random.Random(6)
        q = []
        for i in range(34):
            a = i / 34 * 2 * PI
            k = rnd.uniform(0.86, 1.08)
            q.append((262 + 226 * k * math.cos(a), 545 + 480 * k * math.sin(a)))
        d.polygon(q, fill=(14, 12, 16, 255)); d.line(q + [q[0]], fill=(168, 104, 84, 255), width=9)
        for i in range(34):                       # broken brick ends around the edge
            a = i / 34 * 2 * PI
            x, y = 262 + 222 * math.cos(a), 545 + 470 * math.sin(a)
            c = rnd.randint(-14, 14)
            d.rectangle([x - 26, y - 13, x + 26, y + 13], fill=(140 + c, 92 + c, 80 + c, 255), outline=(60, 38, 34, 255), width=2)
    return C.pic("wall_hole2", (520, 1000), dr, bg=(0, 0, 0, 0))


def _bricks(st, u):
    def mk():
        rnd = random.Random(12)
        ms = [W.mat_paint(c, 0.7) for c in ((132, 78, 66), (112, 62, 52), (54, 122, 96), (150, 92, 78))]
        out = []
        for i in range(30):
            o = W.box(f"brk{i}", (rnd.uniform(.5, .95), rnd.uniform(.35, .5), rnd.uniform(.3, .42)), GONE, ms[i % 4], 0.04)
            out.append((o, Vector((-7.3, 10.2 + rnd.uniform(-1.6, 1.6), rnd.uniform(1.4, 6.6))), Vector((rnd.uniform(2.5, 9.0), rnd.uniform(-3.4, 3.4), rnd.uniform(-1.0, 4.4))), Vector([rnd.uniform(-7, 7) for _ in range(3)])))
        return out
    for o, p, v, w in once(st, "bricks", mk):
        if u <= 0:
            o.location = GONE
            continue
        g = 16.0
        tl = (v.z + math.sqrt(v.z ** 2 + 2 * g * (p.z - 0.2))) / g
        k = min(u, tl)
        s = max(0.0, 1 - max(0, u - tl) / 0.25)
        slide = 0.12 * (1 - s)
        o.location = (p.x + v.x * (k + slide), p.y + v.y * (k + slide), max(0.2, p.z + v.z * k - g / 2 * k * k))
        r = w * k
        o.rotation_euler = r if u < tl else (round(r.x / (PI / 2)) * PI / 2, round(r.y / (PI / 2)) * PI / 2, r.z)


def _dust(st, u, at, n=9, col=(196, 178, 164)):
    def mk():
        m, nt, b = W._new_mat("dustpuff")
        b.inputs["Base Color"].default_value = C.cast.lin(col)
        b.inputs["Roughness"].default_value = 1.0
        lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
        inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
        mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 0.0; mul.name = "amt"
        nt.links.new(lw.outputs["Facing"], inv.inputs[1]); nt.links.new(inv.outputs[0], mul.inputs[0]); nt.links.new(mul.outputs[0], b.inputs["Alpha"])
        return [W.sphere(f"dp{i}", 1.0, GONE, m, 3) for i in range(n)], mul
    puffs, amt = once(st, "puffs", mk)
    amt.inputs[1].default_value = 0.0 if u <= 0 else 0.5 * math.exp(-u / 1.1) * smooth(u / 0.12)
    for i, o in enumerate(puffs):
        if u <= 0 or u > 4:
            o.location = GONE
            continue
        a = i * 2.4
        k = 1 - math.exp(-u * 2.2)
        o.location = (at[0] + (1.2 + 0.4 * (i % 3)) * k * 2.0, at[1] + 2.4 * math.sin(a) * k, at[2] + 2.6 * math.cos(a) * k + 0.4 * u)
        s = 0.8 + 1.7 * k + 0.12 * (i % 4)
        o.scale = (s, s, s)


def wall_break(st, t, T):
    u = t - (st.T("L0e") + 0.62)
    if u > 0:
        st.props["pdoor"].data.materials[0] = cast_decal(hole_png())
    _bricks(st, u); _dust(st, u, (-7.2, 10.2, 3.6))


def wall_broken(st, t, T):
    st.props["pdoor"].data.materials[0] = cast_decal(hole_png())
    _bricks(st, 9.0 + t); _dust(st, 1.4 + t, (-7.2, 10.2, 3.6))


def helm_dax(st, t, T):
    helm(st, "DAX", False)
    k = 0.5 + 0.5 * math.sin(t * 5.4)
    st.props["key"].location = (0, 2, 13)
    st.props["key"].data.color = (1.0, 0.16, 0.1)
    st.props["key"].data.energy = 900 + 5200 * k


def kane_screen(st, t, T):
    def dr(im, d):
        for y in range(720):
            u = y / 720
            d.line([0, y, 1280, y], fill=(int(lerp(26, 10, u)), int(lerp(44, 18, u)), int(lerp(78, 34, u)), 255))
        d.ellipse([860, 60, 1220, 420], outline=(130, 206, 255, 255), width=34); d.ellipse([1016, 216, 1064, 264], fill=(210, 236, 255, 255))
        d.text((1040, 520), "SOLACE", font=C.font(92), fill=(255, 255, 255, 255), anchor="mm"); d.text((1040, 610), "So you never have to.", font=C.font(38, C.MED), fill=(170, 206, 240, 255), anchor="mm")
        d.rounded_rectangle([150, 470, 690, 760], 50, fill=(22, 23, 28, 255)); d.polygon([(360, 470), (480, 470), (420, 640)], fill=(240, 242, 246, 255)); d.polygon([(404, 480), (436, 480), (446, 600), (420, 640), (394, 600)], fill=(96, 176, 246, 255))
        d.rounded_rectangle([240, 130, 600, 480], 60, fill=(234, 198, 172, 255)); d.rounded_rectangle([218, 76, 622, 190], 50, fill=(232, 232, 236, 255)); d.rounded_rectangle([218, 120, 268, 300], 22, fill=(232, 232, 236, 255)); d.rounded_rectangle([572, 120, 622, 300], 22, fill=(232, 232, 236, 255))
        for x in (342, 498):
            d.ellipse([x - 30, 252, x + 30, 324], fill=(255, 255, 255, 255)); d.ellipse([x - 13, 270, x + 13, 310], fill=(30, 40, 56, 255))
        d.line([300, 222, 380, 236], fill=(150, 150, 156, 255), width=15); d.line([460, 236, 540, 222], fill=(150, 150, 156, 255), width=15)
        d.arc([350, 330, 490, 420], 25, 155, fill=(130, 60, 56, 255), width=12)
    C.screen(st, C.pic("kane_live", (1280, 720), dr), 2.2)


# ---------------------------------------------------------------- below ground
def metro_alarm(st, t, T):
    P = st.props
    on = smooth((t - 0.1) / 0.3)
    P["alarm"].data.color = (0.35, 0.6, 1.0)
    P["alarm"].data.energy = on * (1500 + 700 * math.sin(t * 3.0))


def set_tunnel():
    W.sky(-10, 0, strength=0.03, sun=False, night=True)
    expo(1.0)
    br, cc = W.mat_brick((118, 92, 84)), soft((108, 106, 110))
    W.box("floor", (15, 70, 1), (0, 0, -0.5), W.mat_paving((120, 118, 122), 1.6))
    for s in (-1, 1):
        W.box(f"w{s}", (1, 70, 9), (s * 7.6, 0, 4.5), br); W.box(f"ch{s}", (5.2, 70, 0.8), (s * 6.0, 0, 9.8), br, rot=(0, s * 0.72, 0)); W.box(f"kerb{s}", (1.4, 70, 0.7), (s * 6.4, 0, 0.35), cc, 0.05)
        for z, r, c in ((6.4, 0.22, (150, 90, 60)), (7.2, 0.14, (90, 110, 120))):
            W.cyl(f"pp{s}{z}", r, 70, (s * 6.75, 0, z), W.mat_metal(c, 0.5), 12, rot=(PI / 2, 0, 0))
        for i in range(5):
            W.box(f"lm{s}{i}", (0.4, 1.4, 0.4), (s * 6.9, -22 + i * 11, 8.1), W.mat_emit((255, 206, 140), 9.0 if (i + (s > 0)) % 2 else 3.0), 0.05)
    W.box("top", (8.4, 70, 0.8), (0, 0, 11.6), br)
    for x in (-1.6, 1.6):
        W.box(f"rail{x}", (0.22, 70, 0.3), (x, 0, 0.18), W.mat_metal((150, 140, 130), 0.4), 0.03)
    for i in range(24):
        W.box(f"slp{i}", (5.0, 0.9, 0.16), (0, -33 + i * 2.9, 0.08), W.mat_wood((92, 70, 54), planks=False), 0.03)
    for i, (x, y, s) in enumerate(((-5.6, -3.4, 1.6), (5.4, 0.8, 1.3), (5.7, 14.6, 1.8), (-5.5, 16, 1.4))):
        W.box(f"cr{i}", (s, s, s), (x, y, s / 2 + 0.3), W.mat_wood((150, 112, 74), planks=False), 0.05, rot=(0, 0, 0.3 * i))
    st7 = C.pic("line7b", (520, 200), lambda im, d: [d.ellipse([20, 20, 180, 180], fill=(210, 60, 50, 255)), d.text((100, 102), "7", font=C.font(120), fill=(255, 255, 255, 255), anchor="mm"), d.text((350, 100), "EXIT", font=C.font(96), fill=(30, 40, 50, 255), anchor="mm")], bg=(240, 236, 224, 255))
    W.plane("ex", 4.0, 1.54, (-7.05, 1.4, 5.4), cast_decal(st7), rot=(PI / 2, 0, PI / 2))
    # the gate: heavy bars that run across, an open gap where two people can still see each other
    ir = W.mat_metal((92, 96, 104), 0.45)
    for s in (-1, 1):
        W.box(f"gpost{s}", (0.8, 0.8, 11), (s * 6.6, 8.0, 5.5), ir, 0.05)
    W.box("gtop", (13.6, 0.8, 1.0), (0, 8.0, 10.6), ir, 0.05)
    g = empty("gate", (6.2, 8.0, 0))
    for z in (0.6, 1.35, 2.1, 2.85, 6.7, 7.5, 8.3, 9.1):
        W.cyl(f"gb{z}", 0.13, 12.2, (-6.1, 0, z), ir, 12, rot=(0, PI / 2, 0), parent=g)
    for x in (-12.1, -8.8, -3.4, -0.1):
        W.box(f"gv{x}", (0.36, 0.36, 9.4), (x, 0, 4.9), ir, 0.04, parent=g)
    W.box("glk", (0.8, 0.6, 1.4), (-11.7, -0.1, 3.4), W.mat_paint((200, 160, 50), 0.4), 0.08, parent=g)
    W.point((-3.0, 1.0, 9.4), 520, (1.0, 0.78, 0.5), 0.8); W.point((3.4, 13.4, 9.4), 460, (1.0, 0.8, 0.56), 0.8); W.area((0, -12, 10), (R(40), 0, 0), 240, 10, (0.6, 0.7, 1.0))
    return {"gate": g, "red": W.point((0, 22, 6), 0, (1.0, 0.25, 0.2), 1.0), "pic": W.plane("photo", 1.5, 1.07, GONE, C.unlit(sea_png(), 0.95))}


def bars_shut(st, t, T):
    P = st.props
    P["gate"].rotation_euler = (0, 0, -1.25 * (1 - smooth((t - 0.12) / 0.36)))
    P["pic"].location = GONE


def bars_open(st, t, T):
    st.props["gate"].rotation_euler = (0, 0, 0)
    st.props["pic"].location = GONE


def bars_photo(st, t, T):
    P = st.props
    P["gate"].rotation_euler = (0, 0, 0)
    a, b = st.T("L1") - 0.2, st.T("L1e") + 0.55
    h = hand(st, "MARA", "r")
    if t < a:
        P["pic"].location = GONE
    else:
        g = Vector((-1.9, 6.4, 3.7))
        P["pic"].location = (h + Vector((0, -0.35, 0.35))).lerp(g, smooth((t - b + 0.5) / 0.5)) if t < b + 1.2 else GONE
        P["pic"].rotation_euler = (PI / 2 - 0.2, 0, -0.2)


def bars_red(st, t, T):
    P = st.props
    P["gate"].rotation_euler = (0, 0, 0)
    P["red"].data.energy = 1500 + 900 * math.sin(t * 5)
    P["pic"].location = hand(st, "NOAH", "l") + Vector((0, 0, 0.1))
    P["pic"].rotation_euler = (PI / 2 - 0.5, 0, st.fig["NOAH"].now["yaw"])


# ---------------------------------------------------------------- on the roof
def bud_seat(st, t, T):
    b = once(st, "bud4", C.bud_prop)
    k = 1.0
    for ln in st.beat["lines"]:
        if ln["who"] == "SOLACE" and ln["t0"] < t < ln["t1"]:
            k = 2.0 + math.sin(t * 17)
    b.scale = (1.5, 1.5, 1.5)
    h = (hand(st, "NOAH", "l") + hand(st, "NOAH", "r")) / 2
    b.location = h + Vector((0, -0.1, 0.35)); b.rotation_euler = (0.3, 0.2, 0.4)
    g = once(st, "budl", lambda: W.point(GONE, 0, (0.4, 0.75, 1.0), 0.2))
    g.location = h + Vector((0, -0.4, 0.8)); g.data.energy = 9 * k


def bud_hand(st, t, T):
    b = once(st, "bud4", C.bud_prop)
    b.scale = (1.4, 1.4, 1.4)
    g = once(st, "budl", lambda: W.point(GONE, 0, (0.4, 0.75, 1.0), 0.2))
    e = st.T("L1")
    h = hand(st, "NOAH", "r") + Vector((0, 0, 0.35))
    if t > e + 0.5:
        h = Vector((4.0, 7.0, 1.85))
    b.location = h; b.rotation_euler = (0.2, 0.3, 0.5)
    g.location = h + Vector((-0.2, -0.4, 0.5)); g.data.energy = 8


def slice_prop(name):
    import bmesh
    r = empty(name)
    for n, z, k, c in (("cr", 0.0, 1.0, (222, 160, 84)), ("ch", 0.07, 0.86, (250, 206, 92))):
        bm = bmesh.new()
        v = [bm.verts.new((x * k, y * k + (0.02 if k < 1 else 0), z + h)) for h in (0, 0.1) for x, y in ((0, -0.75), (0.52, 0.55), (-0.52, 0.55))]
        for f in ((2, 1, 0), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)):
            bm.faces.new([v[i] for i in f])
        me = bpy.data.meshes.new(name + n); bm.to_mesh(me); bm.free(); me.materials.append(mat_plastic(c, rough=0.5))
        o = bpy.data.objects.new(name + n, me); bpy.context.scene.collection.objects.link(o); o.parent = r
    for i, (x, y) in enumerate(((0.0, -0.2), (0.2, 0.22), (-0.2, 0.18))):
        W.cyl(f"{name}s{i}", 0.13, 0.05, (x, y, 0.19), mat_plastic((196, 60, 44), rough=0.5), 14, parent=r)
    W.cyl(name + "e", 0.13, 1.05, (0, 0.58, 0.08), mat_plastic((206, 138, 66), rough=0.6), 12, rot=(0, PI / 2, 0), parent=r)
    return r


def pizza_box(st, t, T):
    def mk():
        W.box("pzb", (2.6, 2.4, 0.3), (2.6, 7.3, 1.78), W.mat_cardboard(), 0.03); W.box("pzl", (2.6, 0.12, 2.3), (2.6, 8.45, 2.9), W.mat_cardboard(), 0.03, rot=(-0.25, 0, 0))
        for i in range(3):
            s = slice_prop(f"ps{i}"); s.location = (2.6 + 0.55 * math.sin(i * 2.1), 7.3 + 0.45 * math.cos(i * 2.1), 1.95); s.rotation_euler = (0, 0, -i * 2.1)
        return slice_prop("psh")
    s = once(st, "slice", mk)
    s.location = hand(st, "SEVEN", "r") + Vector((0, -0.45, 0.35)); s.rotation_euler = (0.5, 0, 0.1)


def city_off(st, t, T):
    P = st.props

    def mk():
        import bmesh
        rnd = random.Random(77)
        bm = bmesh.new()
        for i in range(520):
            a, e = rnd.uniform(-1.0, 1.0), math.asin(rnd.uniform(0.10, 0.93))
            s = rnd.choice((0.8, 0.9, 1.0, 1.3, 1.9))
            c = Vector((900 * math.cos(e) * math.sin(a), 900 * math.cos(e) * math.cos(a), 900 * math.sin(e)))
            q = c.to_track_quat("Z", "Y")
            bm.faces.new([bm.verts.new(c + q @ Vector((s * math.cos(k * PI / 3), s * math.sin(k * PI / 3), 0))) for k in range(6)])
        me = bpy.data.meshes.new("stars"); bm.to_mesh(me); bm.free()
        m = W.mat_emit((236, 240, 255), 1.0).copy(); me.materials.append(m)
        o = bpy.data.objects.new("stars", me); bpy.context.scene.collection.objects.link(o)
        lit = []
        for x in P["lit"]:
            lit.append([n for n in x.node_tree.nodes if n.type == "MATH" and n.operation == "MULTIPLY" and abs(n.inputs[1].default_value - 0.55) < 1e-6])
        return o, lit
    o, lit = once(st, "sky4", mk)
    a = st.T("L0") + 0.1
    for i, ns in enumerate(lit):
        off = t > a + 0.35 * i + (0.4 if i == len(lit) - 1 else 0)
        for n in ns:
            n.inputs[1].default_value = 0.0 if off else 0.55
    ring = P["ring"].node_tree.nodes["Principled BSDF"]
    ring.inputs["Emission Strength"].default_value = 0.0 if t > a + 0.35 * len(lit) else 5.0
    k = smooth((t - st.T("L0e") + 0.6) / 2.4)
    o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 7.0 * k + 0.02


# ---------------------------------------------------------------- the last game
def _ecg(i, flat=False):
    def dr(im, d):
        d.rounded_rectangle([4, 4, 715, 235], 30, fill=(10, 22, 40, 255), outline=(90, 180, 255, 255), width=6)
        pts = []
        for x in range(30, 690, 4):
            u = ((x + i * 24) % 220) / 220
            y = 0
            for c, w, h in ((.30, .03, -12), (.42, .012, 14), (.46, .014, -86), (.50, .014, 34), (.68, .05, -18)):
                y += h * math.exp(-((u - c) / w) ** 2)
            pts.append((x, 124 + y))
        d.line(pts, fill=(120, 236, 170, 255), width=7, joint="curve")
        d.text((40, 24), "HEART", font=C.font(28, C.MED), fill=(150, 200, 240, 255)); d.text((680, 24), "58", font=C.font(44), fill=(120, 236, 170, 255), anchor="ra")
    return C.pic(f"ecg{i}", (720, 240), dr)


def tower_chess(st, t, T):
    def mk():
        W.box("tcs", (2.0, 2.0, 2.1), (2.6, 5.7, 1.05), W.mat_fabric_soft((60, 66, 84)), 0.25)
        W.cyl("tct", 1.9, 0.16, (0, 5.0, 2.5), mat_plastic((20, 22, 28), rough=0.12), 40); W.cyl("tcl", 0.35, 2.5, (0, 5.0, 1.25), W.mat_metal((150, 160, 180), 0.3), 20); W.cyl("tcb", 1.2, 0.12, (0, 5.0, 0.06), W.mat_metal((150, 160, 180), 0.3), 32)
        for i in range(8):
            for j in range(8):
                W.box(f"tq{i}{j}", (0.28, 0.28, 0.05), (-0.98 + i * 0.28, 4.02 + j * 0.28, 2.62), mat_plastic((206, 224, 246) if (i + j) % 2 else (46, 74, 116), rough=0.25), 0.005)
        pc = []
        for n, (i, j, c, h) in enumerate(((0, 1, 1, .32), (1, 2, 1, .32), (3, 3, 1, .4), (5, 1, 1, .32), (4, 0, 1, .56), (2, 0, 1, .46), (7, 6, 0, .32), (6, 5, 0, .32), (4, 4, 0, .4), (4, 7, 0, .56), (1, 6, 0, .32), (5, 6, 0, .46), (2, 5, 0, .4))):
            r = empty(f"tp{n}", (-0.98 + i * 0.28, 4.02 + j * 0.28, 2.64))
            m = W.mat_emit((130, 200, 255), 1.6) if c else mat_plastic((240, 236, 226), rough=0.3)
            W.cyl(f"tpc{n}", 0.1, h, (0, 0, h / 2), m, 14, parent=r); W.sphere(f"tps{n}", 0.1, (0, 0, h), m, 2, parent=r)
            pc.append(r)
        W.point((0, 5.0, 4.4), 60, (0.6, 0.8, 1.0), 0.4)
        return pc
    once(st, "tchess", mk)


def tower_heart(st, t, T):
    tower_chess(st, t, T)
    p = once(st, "ecg", lambda: W.plane("ecg", 4.8, 1.6, GONE, C.unlit(_ecg(0), 1.6)))
    p.data.materials[0] = C.unlit(_ecg(int(t * 12) % 55 % 55), 1.6)
    p.location = (3.4, 9.4, 8.0)
    d = st.cam_loc - p.location
    p.rotation_euler = d.to_track_quat("Z", "Y").to_euler()


def _hood(st, on):
    for o in st.fig["HOOD"].rig["hood"]:
        show(o, on)


def hood_down(st, t, T):
    tower_chess(st, t, T)
    _hood(st, t < st.T("L0e") + 0.62)


def hood_off(st, t, T):
    tower_chess(st, t, T)
    _hood(st, False)


# ---------------------------------------------------------------- forty of them
def army(st, who, places):
    """Copies of one Warden that move exactly as it does. places: (x, y, turn) of each copy's origin."""
    def mk():
        col = bpy.data.collections.new("army")
        r = st.fig[who].rig["root"]
        for o in [r, *r.children_recursive]:
            col.objects.link(o)
        out = []
        for i in range(len(places)):
            e = bpy.data.objects.new(f"copy{i}", None)
            e.instance_type, e.instance_collection = "COLLECTION", col
            bpy.context.scene.collection.objects.link(e); out.append(e)
        return out
    for e, (x, y, a) in zip(once(st, "army", mk), places):
        e.location, e.rotation_euler = (x, y, 0), (0, 0, a)


def army_run(st, t, T):
    army(st, "WARDEN_1", [((i % 4 - 1.5) * 3.7, 3.9 * (i // 4) + 1.2 * (i % 2), 0) for i in range(40) if i not in (1,)])
    st.fig["WARDEN_1"].rig["root"].location.x = -1.85


def _ring(st, hide=0.0):
    pl = []
    for k in range(1, 16):
        pl.append((0, 0, k * PI / 8))
    for k in range(24):
        a = (k + 0.5) * PI / 12
        pl.append((-3.2 * math.sin(a), 3.2 * math.cos(a), a))
    army(st, "WARDEN_1", pl)
    for e, (x, y, a) in zip(st.props["army"], pl):
        front = abs((a - PI + PI) % (2 * PI) - PI)     # 0 = right in front of the lens
        e.hide_render = front < hide
        if front < hide:
            e.location = (0, 0, -80)


def ring_of_wardens(st, t, T):
    _ring(st)


def ring_close(st, t, T):
    _ring(st, 0.95)


# ---------------------------------------------------------------- the wall called NOTHING
def _night_sea(day=False):
    m, nt, b = W._new_mat("sea")
    b.inputs["Base Color"].default_value = C.cast.lin((40, 132, 150) if day else (14, 34, 60)); b.inputs["Roughness"].default_value = 0.1
    b.inputs["IOR"].default_value = 1.33
    mp = nt.nodes.new("ShaderNodeMapping"); mp.name = "drift"
    co = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(co.outputs["Object"], mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = (0.55, 1.0, 1.0)
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 0.22; n1.inputs["Detail"].default_value = 3.0
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 0.9; n2.inputs["Detail"].default_value = 2.0
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 0.35
    nt.links.new(mp.outputs[0], n1.inputs["Vector"]); nt.links.new(mp.outputs[0], n2.inputs["Vector"])
    nt.links.new(n2.outputs[0], ad.inputs[0]); nt.links.new(n1.outputs[0], ad.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.55; bp.inputs["Distance"].default_value = 1.1
    nt.links.new(ad.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    if day:       # lighter where a wave stands up
        r = W._ramp(nt, ad.outputs[0], [(0.42, (26, 104, 132)), (0.66, (60, 158, 168)), (0.86, (170, 220, 214))])
        nt.links.new(r, b.inputs["Base Color"])
    return m, mp


def _drift(mp, clock):
    mp.inputs["Location"].default_value = (0.35 * clock, -0.9 * clock, 0.22 * clock)


def set_seawall():
    W.sky(-5, 180, strength=0.5, sun=False, night=True)
    expo(0.75)
    W.box("ground", (260, 60, 1), (0, -8, -0.5), wet())
    gr = soft((126, 132, 144))
    for s in (-1, 1):
        W.box(f"side{s}", (110, 4, 30), (s * 77, 22, 15), gr)
        W.box(f"butt{s}", (4, 6, 31), (s * 23.4, 21, 15.5), soft((104, 110, 122)), 0.2)
        for i in range(3):
            W.box(f"fl{s}{i}", (1.4, 0.8, 0.5), (s * (4 + i * 7), 12.5, 0.3), W.mat_metal((60, 64, 72), 0.4), 0.06); W.box(f"fle{s}{i}", (1.1, 0.1, 0.3), (s * (4 + i * 7), 12.95, 0.45), W.mat_emit((226, 236, 255), 10.0))
            W.spot((s * (4 + i * 7), 12.6, 0.8), (0, 0, 0), 2600, (0.8, 0.88, 1.0), 74, 0.9, 0.3).rotation_euler = (Vector((s * (3 + i * 6), 20, 13)) - Vector((s * (4 + i * 7), 12.6, 0.8))).to_track_quat("-Z", "Y").to_euler()
        W.cyl(f"lpp{s}", 0.2, 13, (s * 13, -8, 6.5), W.mat_metal((40, 42, 50), 0.4), 12); W.box(f"lph{s}", (1.6, 0.8, 0.24), (s * 12.4, -8, 13), W.mat_emit((255, 214, 160), 18.0)); W.spot((s * 12.4, -8, 12.8), (0, 0, 0), 2200, (1.0, 0.82, 0.6), 110, 0.9, 0.5)
        W.box(f"bin{s}", (1.6, 1.6, 2.6), (s * 16.6, -3, 1.3), W.mat_paint((60, 74, 84), 0.4), 0.15)
    W.box("top", (52, 5, 3), (0, 21.6, 31.6), soft((104, 110, 122)), 0.2)
    P = {"door": []}
    word = C.pic("nothing", (2400, 420), lambda im, d: d.text((1200, 215), "NOTHING", font=C.font(380), fill=(40, 46, 58, 255), anchor="mm"), bg=(0, 0, 0, 0))
    for s in (-1, 1):
        r = empty(f"sd{s}", (s * 11, 22, 0))
        W.box(f"sdb{s}", (22, 3, 30), (0, 0, 15), gr, 0.05, parent=r)
        for z in (3, 27):
            W.box(f"sdl{s}{z}", (21.6, 0.2, 0.3), (0, -1.55, z), soft((104, 110, 122)), parent=r)
        half = C.pic(f"nothing{s}", (1200, 420), lambda im, d, s=s: im.paste(_crop(word, s), (0, 0)), bg=(0, 0, 0, 0))
        q = W.plane(f"wd{s}", 20.0, 7.0, (-s * 1.0, -1.56, 14), cast_decal(half), rot=(PI / 2, 0, 0)); q.parent = r
        P["door"].append((r, s))
    m, mp = _night_sea()
    W.box("sea", (900, 900, 1), (0, 478, -1.2), m); P["mp"] = [mp]
    W.box("pier", (9, 60, 0.6), (0, 54, 0.1), W.mat_wood((120, 98, 80))); W.box("ph", (18, 14, 11), (0, 90, 5), soft((150, 156, 168)), 0.2); W.box("phd", (4, 0.3, 6), (0, 82.9, 3), W.mat_emit((130, 200, 255), 4.0)); W.box("phr", (20, 16, 1), (0, 90, 11), soft((96, 102, 116)), 0.1)
    for s in (-1, 1):
        for i in range(5):
            W.cyl(f"pl{s}{i}", 0.14, 3.4, (s * 4.1, 30 + i * 12, 2), W.mat_metal((90, 94, 104), 0.4), 10); W.sphere(f"plb{s}{i}", 0.34, (s * 4.1, 30 + i * 12, 3.9), W.mat_emit((255, 214, 150), 12.0), 2)
    W.sphere("moon", 26, (60, 800, 250), W.mat_emit((255, 246, 224), 4.0), 4)
    W.area((60, 300, 120), (R(-68), 0, 0), 90000, 60, (0.8, 0.88, 1.0)); W.area((0, -34, 26), (R(52), 0, 0), 2600, 30, (0.55, 0.66, 1.0))
    P["glow"] = W.area((0, 30, 14), (R(-90), 0, 0), 0, 26, (0.8, 0.9, 1.0))
    return P


def _crop(word, s):
    from PIL import Image
    im = Image.open(word).convert("RGBA")
    return im.crop((0, 0, 1200, 420) if s < 0 else (1200, 0, 2400, 420))


def tick_seawall(st, clock):
    _drift(st.props["mp"][0], clock)


def sea_shut(st, t, T):
    for r, s in st.props["door"]:
        r.location.x = s * 11


def sea_open(st, t, T):
    k = smooth((t - 0.2) / 3.2)
    for r, s in st.props["door"]:
        r.location.x = s * (11 + 19.0 * k)
        r.location.y = 23.6
    st.props["glow"].data.energy = 2600 * k


# ---------------------------------------------------------------- the plug room
def plug_prop(name):
    """One big, very ordinary plug. The pins point along +Y."""
    r = empty(name)
    wh, dk = mat_plastic((240, 236, 226), rough=0.3), mat_plastic((46, 48, 56), rough=0.5)
    W.box(name + "b", (2.3, 1.7, 2.3), (0, 0, 0), wh, 0.32, parent=r); W.box(name + "c", (1.5, 0.9, 1.5), (0, -1.1, 0), wh, 0.24, parent=r)
    for i in range(4):
        W.cyl(f"{name}r{i}", 0.42 - 0.03 * i, 0.16, (0, -1.6 - 0.24 * i, 0), dk, 24, rot=(PI / 2, 0, 0), parent=r)
    for x in (-0.55, 0.55):
        W.cyl(f"{name}p{x}", 0.16, 1.2, (x, 1.35, 0), W.mat_metal((226, 196, 120), 0.2), 18, rot=(PI / 2, 0, 0), parent=r)
    return r


def tube(name, pts, r, mat):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 5; c.resolution_u = 10
    sp = c.splines.new("BEZIER"); sp.bezier_points.add(len(pts) - 1)
    for b, p in zip(sp.bezier_points, pts):
        b.co = p; b.handle_left_type = b.handle_right_type = "AUTO"
    o = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(o); c.materials.append(mat)
    return o


def set_plugroom():
    W.sky(-5, 180, strength=0.3, sun=False, night=True)
    expo(0.55)
    cc, dk = soft((150, 154, 162)), soft((92, 98, 110))
    W.box("floor", (44, 40, 1), (0, 0, -0.5), W.mat_paving((128, 132, 140), 2.0)); W.box("ceil", (44, 40, 1), (0, 0, 18.5), dk)
    W.cyl("disc", 6.4, 0.08, (0, 0.6, 0.04), mat_plastic((70, 78, 92), rough=0.4), 64); W.cyl("disc2", 6.0, 0.1, (0, 0.6, 0.045), W.mat_paving((140, 144, 152), 1.2), 64)
    W.box("wb", (44, 1, 19), (0, 15.5, 9), cc); W.box("wf", (44, 1, 19), (0, -22, 9), cc)
    for s in (-1, 1):
        W.box(f"ws{s}", (1, 40, 19), (s * 18, 0, 9), cc)
        for y in (-7, 7):       # round windows, the sea outside
            W.cyl(f"wo{s}{y}", 2.6, 0.6, (s * 17.4, y, 9), W.mat_metal((120, 126, 138), 0.35), 48, rot=(0, PI / 2, 0)); W.cyl(f"wg{s}{y}", 2.2, 0.7, (s * 17.4, y, 9), W.mat_emit((60, 104, 170), 1.3), 48, rot=(0, PI / 2, 0))
            W.box(f"wx{s}{y}", (0.8, 0.2, 4.6), (s * 17.3, y, 9), W.mat_metal((120, 126, 138), 0.35))
        for z, r, c in ((14.4, 0.4, (150, 96, 70)), (15.6, 0.28, (90, 120, 130)), (1.0, 0.3, (110, 116, 126))):
            W.cyl(f"pi{s}{z}", r, 40, (s * 16.9, 0, z), W.mat_metal(c, 0.45), 14, rot=(PI / 2, 0, 0))
    P = {"lamps": [], "em": []}
    for x in (-9, 9):
        m = W.mat_emit((226, 236, 255), 7.0).copy()
        W.box(f"tl{x}", (1.0, 26, 0.2), (x, -2, 17.8), m); P["em"].append((m, 7.0))
    # the socket: a block of old concrete with one brass plate
    W.box("sk", (7.4, 3.0, 8.4), (0, 4.6, 4.2), soft((116, 122, 134)), 0.2); W.box("skp", (4.4, 0.3, 4.4), (0, 3.0, 3.6), W.mat_metal((206, 176, 110), 0.3), 0.15); W.box("skd", (3.2, 0.34, 3.2), (0, 2.96, 3.6), mat_plastic((232, 228, 218), rough=0.35), 0.4)
    for x in (-0.55, 0.55):
        W.cyl(f"skh{x}", 0.24, 0.1, (x, 2.77, 3.6), mat_plastic((16, 16, 18)), 20, rot=(PI / 2, 0, 0))
    m = W.mat_emit(BLUE, 6.0).copy(); W.cyl("skr", 0.7, 0.2, (0, 3.02, 6.9), m, 32, rot=(PI / 2, 0, 0)); P["em"].append((m, 6.0))
    note = C.pic("note", (420, 340), lambda im, d: [d.text((210, 90), "please do", font=C.font(62, C.MED), fill=(50, 60, 120, 255), anchor="mm"), d.text((210, 170), "NOT unplug", font=C.font(66), fill=(50, 60, 120, 255), anchor="mm"), d.text((330, 270), "- E.", font=C.font(56, C.MED), fill=(50, 60, 120, 255), anchor="mm")], bg=(250, 226, 120, 255))
    q = W.plane("note", 1.5, 1.22, (2.75, 3.07, 5.9), cast_decal(note), rot=(PI / 2, 0.08, 0))
    P["plug"] = plug_prop("plug"); P["plug"].location = (0, 1.86, 3.6)
    P["cab"] = [tube("cab", [(0, 0.1, 3.6), (-0.3, -1.5, 2.6), (-2.0, -2.6, 0.5), (-5.5, -1.6, 0.4), (-9.0, 1.0, 0.4), (-13, 5.0, 0.4), (-17.6, 7.0, 0.4)], 0.33, mat_plastic((46, 48, 56), rough=0.5))]
    P["cab2"] = [tube("cab2", [(1.0, -4.4, 0.5), (-0.4, -4.9, 0.42), (-2.0, -3.4, 0.4), (-5.5, -1.6, 0.4), (-9.0, 1.0, 0.4), (-13, 5.0, 0.4), (-17.6, 7.0, 0.4)], 0.33, mat_plastic((46, 48, 56), rough=0.5))]
    # racks with small lights, a screen, somebody's old chair
    rnd = random.Random(3)
    m2 = [W.mat_emit(c, 5.0).copy() for c in ((90, 200, 255), (90, 230, 150), (255, 190, 90))]
    P["em"] += [(x, 5.0) for x in m2]
    for i, x in enumerate((-14.4, -11.4, 12.6, 15.4)):
        W.box(f"rk{i}", (2.6, 2.4, 9), (x, 13.6, 4.5), mat_plastic((40, 44, 54), rough=0.35), 0.08)
        for k in range(26):
            W.box(f"rl{i}{k}", (0.22, 0.06, 0.12), (x - 1.0 + 0.4 * rnd.randrange(6), 12.36, 0.9 + 0.32 * k), m2[rnd.randrange(3)])
    W.box("scb", (11.4, 0.5, 6.8), (3.4, 14.8, 11.4), mat_plastic((26, 30, 38), rough=0.3), 0.1)
    P["scr"] = W.plane("scr", 10.8, 6.1, (3.4, 14.5, 11.4), C.unlit(C.ring_png(), 1.2), rot=(PI / 2, 0, 0))
    chair(-6.8, 11.4, 0.5, "och"); W.box("tbx", (2.2, 1.2, 1.1), (-9.6, 11.6, 0.55), W.mat_paint((190, 60, 50), 0.4), 0.08); W.box("tbh", (1.4, 0.2, 0.2), (-9.6, 11.6, 1.3), W.mat_metal((160, 160, 166), 0.3), 0.04)
    for i in range(3):
        W.cyl(f"vl{i}", 0.7, 0.16, (-17.2, -14 + i * 2.4, 5.0), W.mat_paint((190, 60, 50), 0.4), 24, rot=(0, PI / 2, 0))
    P["lamps"] = [W.area((0, -2, 17.4), (0, 0, 0), 1100, 20, (0.84, 0.92, 1.0)), W.spot((0, -6, 16.5), (R(-28), 0, 0), 3200, (1.0, 0.94, 0.84), 46, 0.8, 0.8)]
    P["moonl"] = [W.area((16.4, -4, 11), (0, R(62), 0), 0, 10, (0.55, 0.7, 1.0)), W.area((0, -18, 14), (R(48), 0, 0), 0, 14, (0.6, 0.72, 1.0))]
    P["ped"] = empty("ped", GONE)
    W.cyl("pd1", 0.75, 3.0, (0, 0, 1.5), mat_plastic((232, 236, 244), rough=0.25), 32, parent=P["ped"]); W.cyl("pd2", 1.05, 0.25, (0, 0, 3.05), W.mat_metal((190, 196, 206), 0.3), 32, parent=P["ped"])
    m3 = W.mat_emit((70, 226, 120), 2.6).copy(); P["em"].append((m3, 2.6))
    dm = W.sphere("pd3", 0.72, (0, 0, 3.15), m3, 3, parent=P["ped"]); dm.scale = (1, 1, 0.5)
    yes = C.pic("yes", (300, 140), lambda im, d: d.text((150, 70), "YES", font=C.font(110), fill=(40, 60, 90, 255), anchor="mm"), bg=(232, 236, 244, 255))
    y = W.plane("pd4", 1.0, 0.46, (0, -0.77, 2.4), cast_decal(yes), rot=(PI / 2, 0, 0)); y.parent = P["ped"]
    P["coin"] = coin_prop(); P["coin"].location = GONE
    P["hm"] = empty("hm", GONE)
    W.box("hm1", (2.2, 2.2, 2.1), (0, 0, 0), mat_plastic((236, 240, 246), rough=0.22), 0.36, parent=P["hm"]); W.box("hm2", (1.8, 0.2, 1.1), (0, -1.05, 0), mat_plastic((26, 30, 38), rough=0.12), 0.08, parent=P["hm"])
    return P


def _heads_png():
    def dr(im, d):
        d.ellipse([6, 6, 593, 593], fill=(226, 184, 84, 255)); d.ellipse([34, 34, 565, 565], outline=(178, 134, 50, 255), width=10)
        d.rounded_rectangle([200, 190, 400, 400], 36, fill=(196, 150, 60, 255)); d.rounded_rectangle([180, 150, 420, 232], 34, fill=(166, 122, 42, 255))
        for x in (258, 342):
            d.ellipse([x - 16, 270, x + 16, 310], fill=(120, 84, 26, 255))
        d.arc([250, 300, 350, 366], 20, 160, fill=(120, 84, 26, 255), width=11)
        d.text((300, 470), "HEADS", font=C.font(80), fill=(140, 100, 34, 255), anchor="mm")
    return C.pic("heads", (600, 600), dr, bg=(0, 0, 0, 0))


def tick_plugroom(st, clock):
    P = st.props
    b = st.beat["id"]
    off = b == "unplug" and (clock - st.clock) > st.T("L0e") - 0.45
    u = clock - st.clock - (st.T("L0e") - 0.45) if off else 0.0
    fl = 0.0 if u > 0.75 else (1.0 if not off else float(int(u * 22) % 3 != 0) * (1 - u))
    for m, s in P["em"]:
        m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = s * fl
    P["lamps"][0].data.energy, P["lamps"][1].data.energy = 1100 * fl, 3200 * fl
    dk = smooth((u - 0.8) / 1.2)
    P["moonl"][0].data.energy, P["moonl"][1].data.energy = 900 * dk, 420 * dk
    if "NOAH" in st.fig and b != "helm":
        helm(st, "NOAH", False)
    if "NOAH" in st.fig and b != "helm":
        put(P["hm"], (-3.4, -5.6, 1.05), (0, 0, 0.7))
    P["ped"].location = (4.0, -4.4, 0) if st.scene["id"] == "toss" else (GONE if b != "mara" else (4.0, -4.4, 0))
    P["coin"].location = GONE
    P["scr"].data.materials[0] = C.unlit(C.ring_png(), 1.2 * fl if fl else 0.0) if fl in (0.0, 1.0) else P["scr"].data.materials[0]
    show(P["cab"][0], not off); show(P["cab2"][0], off)
    if off:
        q = smooth((u - 1.25) / 0.45)       # first behind him, then he holds it up and looks at it
        h = hand(st, "NOAH", "r") + fwd(st, "NOAH") * lerp(-1.45, 0.75, q) + Vector((0, 0, 0.55 * q))
        P["plug"].location = Vector((0, 1.86, 3.6)).lerp(h, smooth(u / 0.16))
        ya = st.fig["NOAH"].now["yaw"] * smooth(u / 0.3) - 1.9 * q
        P["plug"].rotation_euler = (0, 0, ya); P["plug"].scale = (lerp(1, 0.66, q),) * 3
        e = P["plug"].location + Vector((math.sin(ya), -math.cos(ya), 0)) * 1.9     # the cable hangs from the plug
        bp = P["cab2"][0].data.splines[0].bezier_points
        bp[0].co = e; bp[1].co = Vector((e.x * 0.5 - 0.9, e.y - 0.2, 0.5))
    else:
        put(P["plug"], (0, 1.86, 3.6))
    if st.scene["id"] == "toss":
        _ring(st, 0.95)


def helm_noah(st, t, T):
    _ring(st, 0.95)
    P = st.props
    a = 1.95
    helm(st, "NOAH", t < a)
    if t < a:
        P["hm"].location = GONE
    else:
        h = (hand(st, "NOAH", "l") + hand(st, "NOAH", "r")) / 2
        u = t - a
        g = Vector((-3.4, -5.6, 1.05))
        top = P.setdefault("hm0", h.copy()) if u < 0.05 else P.get("hm0", h)
        k = smooth(u / 0.6)
        P["hm"].location = Vector(top).lerp(g, k) + Vector((0, -0.6 * math.sin(k * PI), 0.4 * math.sin(k * PI)))
        P["hm"].rotation_euler = (0.9 * math.sin(k * PI), 0, 0.7 * k)


def yes_button(st, t, T):
    _ring(st, 0.95)
    k = smooth((t - st.T("L1") + 0.1) / 1.0)
    st.props["ped"].location = (4.0, -4.4, -3.6 * (1 - k))


def mara_png():
    def dr(im, d):
        for y in range(720):
            d.line([0, y, 1280, y], fill=(int(lerp(206, 150, y / 720)), int(lerp(216, 166, y / 720)), int(lerp(232, 190, y / 720)), 255))
        d.rounded_rectangle([420, 120, 1180, 760], 90, fill=(236, 242, 250, 255)); d.ellipse([470, 10, 810, 90], outline=(120, 200, 255, 255), width=22)
        im.alpha_composite(_mara_face(), (330, 60))
        d.rectangle([0, 0, 1279, 719], outline=(40, 50, 66, 255), width=14); d.ellipse([60, 50, 100, 90], fill=(230, 60, 50, 255)); d.text((120, 70), "LIVE  -  ROOM 3", font=C.font(44), fill=(50, 60, 80, 255), anchor="lm")
    return C.pic("mara_live", (1280, 720), dr)


def _mara_face():
    """Drawn from her cast colours, so the picture on the wall is unmistakably her."""
    from PIL import Image, ImageDraw
    c = C.cast.CAST["MARA"]
    im = Image.new("RGBA", (620, 660)); d = ImageDraw.Draw(im)
    a = lambda t: tuple(t) + (255,)  # noqa: E731
    h, s = a(c["hair"]), a(c["skin"])
    d.rounded_rectangle([96, 60, 524, 500], 60, fill=h); d.rounded_rectangle([60, 440, 560, 660], 60, fill=a(c["top"]))
    d.rounded_rectangle([140, 120, 480, 450], 56, fill=s); d.rounded_rectangle([120, 70, 500, 176], 44, fill=h)
    for x in (236, 384):
        d.ellipse([x - 34, 236, x + 34, 318], fill=(255, 255, 255, 255)); d.ellipse([x - 14, 260, x + 14, 304], fill=(50, 34, 26, 255))
    d.line([196, 222, 262, 200], fill=a(tuple(int(v * .7) for v in c["hair"])), width=13); d.line([358, 200, 424, 222], fill=a(tuple(int(v * .7) for v in c["hair"])), width=13)
    d.ellipse([276, 350, 344, 416], fill=(120, 36, 40, 255))
    return im


def mara_wall(st, t, T):
    _ring(st, 0.95)
    k = smooth(t / 0.4)
    st.props["scr"].data.materials[0] = C.unlit(mara_png(), 1.3) if k > 0.3 else C.unlit(C.ring_png(), 1.2)


def coin_hand(st, t, T):
    st.props["coin"].location = hand(st, "NOAH", "r") + Vector((0, -0.1, 0.5)); st.props["coin"].rotation_euler = (1.1, 0, 0)


def coin_air(st, t, T):
    c = st.props["coin"]
    h = hand(st, "NOAH", "r") + Vector((0, 0, 0.45))
    a, b = 0.55, 2.75
    if t < a:
        put(c, h, (0.2, 0, 0)); st.props["coin0"] = h.copy()
    elif t < b:
        u = (t - a) / (b - a)
        c.location = Vector(st.props.get("coin0", h)).lerp(h, u) + Vector((0, 0, 4 * 3.4 * u * (1 - u)))
        c.rotation_euler = (t * 13, 0.3, 0)
    else:
        put(c, h, (0.35, 0, 0))


def coin_heads(st, t, T):
    c = st.props["coin"]
    h = hand(st, "NOAH", "r") + Vector((0, 0, 0.5))
    put(c, h, (0.55, 0, 0)); c.scale = (2.3, 2.3, 2.3)

    def mk():
        p = W.plane("hd", 0.66, 0.66, (0, 0, 0.05), cast_decal(_heads_png())); p.parent = c
        return p
    once(st, "headp", mk)


def plug_out(st, t, T):
    u = t - (st.T("L0e") - 0.45)

    def mk():
        rnd = random.Random(4)
        return [(W.box(f"spk{i}", (0.09, 0.09, 0.3), GONE, W.mat_emit((255, 226, 150), 40.0), 0), Vector((rnd.uniform(-4, 4), rnd.uniform(-7, -2), rnd.uniform(1, 7)))) for i in range(16)], W.point(GONE, 0, (0.7, 0.85, 1.0), 0.5)
    sp, fl = once(st, "sparks", mk)
    for o, v in sp:
        if 0 < u < 0.55:
            o.location = Vector((0, 2.5, 3.6)) + v * u + Vector((0, 0, -8 * u * u)); o.rotation_euler = v.to_track_quat("Z", "Y").to_euler()
        else:
            o.location = GONE
    fl.location = (0, 1.6, 3.8); fl.data.energy = 4200 * math.exp(-u / 0.12) if u > 0 else 0
    f = st.fig["WARDEN_1"].rig
    if f["visor"]:
        C.U.set_emit(f["visor"], strength=9.0 if u < 0.3 else 0.0)


# ---------------------------------------------------------------- the sea and one little bench
def set_seaside(mode="day"):
    day = mode == "day"
    if day:
        W.sky(32, 205, strength=0.75, sun=True, sun_energy=4.6, sun_angle=1.2, sun_color=(1.0, 0.93, 0.82), dust=0.8)
        expo(-1.25)
    else:
        W.sky(7, 212, strength=0.8, sun=True, sun_energy=3.6, sun_angle=2.0, sun_color=(1.0, 0.72, 0.5), dust=2.2)
        expo(-0.85)
    m, mp = _night_sea(True)
    W.box("sea", (900, 700, 1), (0, -358, -1.1), m)
    sand = soft((238, 214, 168)) if day else soft((226, 190, 150))
    W.box("beach", (900, 16, 1.4), (0, -3.6, -0.92), sand, rot=(0.05, 0, 0))
    W.box("prom", (900, 15, 0.5), (0, 11.2, -0.12), W.mat_paving((226, 210, 190), 1.0)); W.box("promk", (900, 0.7, 0.8), (0, 3.7, 0.0), soft((214, 200, 184)), 0.06)
    W.box("lawn", (900, 300, 1), (0, 168, -0.42), W.mat_grass())
    P = {"mp": [mp], "foam": [], "bird": [], "kite": None}
    for i in range(2):
        P["foam"].append(_foam(i))
    W.bench(0, 7.8, 0.0, "bench")
    for i, (x, y) in enumerate(((-30, 8.4), (31, 8.4))):
        W.bench(x, y, 0.0, f"bench{i}")
    for s in (-1, 1):
        for x in (14, 40, 70):
            W.cyl(f"lp{s}{x}", 0.18, 9, (s * x, 17.4, 4.5), W.mat_metal((52, 66, 74), 0.4), 12); W.sphere(f"lb{s}{x}", 0.62, (s * x, 17.4, 9.2), W.mat_emit((255, 236, 206), 1.4), 2)
    trees = ((-24, 34, 17), (-9, 44, 19), (19, 38, 18), (33, 30, 16), (-40, 28, 18), (4, 56, 21), (-28, 58, 20), (46, 48, 20), (-56, 44, 19), (62, 34, 18), (24, 62, 21), (-74, 34, 18), (80, 46, 20))
    for i, (x, y, h) in enumerate(trees):
        if i % 4 == 1:
            C.blossom(x, y, h, 6.6, 300 + i, True)
        else:
            W.tree(x, y, h, 6.4, 300 + i, ((86, 128, 52), (104, 140, 58), (74, 116, 56))[i % 3])
    flower_bed(-26, -7.5, 19.4, 21.2, 611, step=0.9); flower_bed(7.5, 26, 19.4, 21.2, 612, step=0.9)
    W.box("blk", (7, 4.6, 0.08), (-11.2, 24.4, 0.13), W.mat_fabric_soft((226, 90, 90)), 0.02); W.box("blk2", (7, 4.6, 0.08), (10.7, 24.4, 0.13), W.mat_fabric_soft((90, 150, 200)), 0.02); W.box("bask", (1.6, 1.1, 1.0), (-8.6, 25.6, 0.6), W.mat_wood((206, 150, 96), planks=False), 0.1)
    # an ice-cream cart, a slide, a small jetty with a boat, the town without the glow
    W.box("ice", (4.4, 2.4, 2.8), (22, 14.6, 1.9), W.mat_paint((250, 250, 252), 0.3), 0.3); W.cyl("icep", 0.1, 7, (22, 14.6, 3.6), W.mat_metal((220, 220, 226), 0.3), 10); W.cyl("iceu", 3.0, 0.5, (22, 14.6, 7.2), W.mat_fabric_soft((236, 130, 120)), 8)
    red, yel, blu = mat_plastic((226, 90, 90), rough=0.35), mat_plastic((250, 204, 90), rough=0.35), mat_plastic((90, 160, 214), rough=0.35)
    for sx in (-1, 1):
        W.cyl(f"sl{sx}", 0.2, 8, (-22 + sx * 1.8, 40, 4), red, 12)
    W.box("slp", (4.2, 3.6, 0.3), (-22, 40, 6.4), yel, 0.06); W.box("slr", (4.8, 4.4, 0.3), (-22, 40, 9.4), blu, 0.1); W.box("sls", (2.0, 9, 0.25), (-22, 34.4, 3.4), blu, 0.08, rot=(0.72, 0, 0))
    wd = W.mat_wood((150, 120, 92))
    W.box("jet", (4, 26, 0.4), (30, -14, 0.5), wd, 0.03)
    for i in range(5):
        for s in (-1, 1):
            W.cyl(f"jl{s}{i}", 0.22, 4, (30 + s * 1.8, -4 - i * 5.4, -0.4), W.mat_wood((120, 92, 70), planks=False), 10)
    P["boat"] = empty("boat", (36, -20, -0.3)); W.sphere("bo1", 1.0, (0, 0, 0), mat_plastic((240, 240, 236), rough=0.3), 3, parent=P["boat"]).scale = (1.7, 4.0, 1.0); W.cyl("bo2", 0.1, 8, (0, 0.4, 4), wd, 10, parent=P["boat"]); W.box("bo3", (0.06, 3.0, 5.4), (0, -1.3, 4.6), W.mat_fabric_soft((250, 246, 236)), 0.02, parent=P["boat"])
    cols = ((226, 190, 170), (206, 212, 222), (232, 214, 184), (196, 184, 206), (214, 200, 190))
    for i in range(20):
        x = -210 + i * 22 + (i * 37) % 9
        C.tower(f"tn{i}", x, 210 + (i * 53) % 70, 18, 18, 34 + (i * 29) % 58, glass(cols[i % 5]))
    W.box("ph", (12, 9, 7), (-46, 2, 3.4), soft((166, 170, 178)), 0.15); W.box("phd", (3, 0.2, 5), (-46, -2.6, 2.5), soft((60, 70, 90)), 0.05); W.box("phr", (13, 10, 0.7), (-46, 2, 7.1), soft((120, 126, 138)), 0.1)
    for i in range(3):
        P["bird"].append(W.bird(f"gull{i}", (250, 250, 252)))
    k = P["kite"] = empty("kite"); W.box("kt", (2.4, 0.08, 2.4), (0, 0, 0), W.mat_fabric_soft((240, 90, 80)), 0.02, rot=(0, PI / 4, 0), parent=k)
    for i in range(5):
        W.box(f"ktt{i}", (0.6, 0.05, 0.3), (0.3 * math.sin(i), 0.2 * i, -2.3 - 0.9 * i), W.mat_fabric_soft(((250, 210, 90), (110, 170, 220))[i % 2]), 0.01, parent=k)
    W.area((0, -36, 24), (R(58), 0, 0), 5200 if day else 3400, 26, (1.0, 0.94, 0.86) if day else (1.0, 0.8, 0.64))
    P["cups"] = [C.cup("cf", (220, 120, 90)), C.cup("te", (90, 150, 160), (170, 110, 40))]
    for c in P["cups"]:
        c.location = GONE
    P["pl"] = plug_prop("pl"); P["pl"].location = GONE
    W.cyl("plc", 0.33, 1.6, (0, -2.9, 0), mat_plastic((46, 48, 56), rough=0.5), 18, rot=(PI / 2, 0, 0), parent=P["pl"])
    return P


def _foam(i):
    import bmesh
    bm = bmesh.new()
    rnd = random.Random(i + 2)
    ph = [rnd.uniform(0, 6) for _ in range(4)]
    pv = None
    for k in range(400):
        x = -200 + k
        y = 0.7 * math.sin(x * 0.11 + ph[0]) + 0.35 * math.sin(x * 0.31 + ph[1]) + 0.15 * math.sin(x * 0.9 + ph[2])
        w = 0.28 + 0.16 * math.sin(x * 0.5 + ph[3])
        v = (bm.verts.new((x, y - w, 0)), bm.verts.new((x, y + w, 0)))
        if pv:
            bm.faces.new((pv[0], v[0], v[1], pv[1]))
        pv = v
    me = bpy.data.meshes.new(f"foam{i}"); bm.to_mesh(me); bm.free(); me.materials.append(mat_plastic((250, 252, 250), rough=0.8, coat=0))
    o = bpy.data.objects.new(f"foam{i}", me); bpy.context.scene.collection.objects.link(o)
    return o


def tick_seaside(st, clock):
    P = st.props
    _drift(P["mp"][0], clock)
    for i, o in enumerate(P["foam"]):
        y = -9.6 - 3.4 * i + (1.1 - 0.3 * i) * math.sin(clock * 0.7 + i * 2.2)
        o.location = (3 * i, y, -0.52 + 0.006 * i if y < -9 else -0.46)
        o.location.z = max(-0.57, -0.92 + 0.7 + (y + 3.6) * 0.05 + 0.03)
    for i, (r, a, b) in enumerate(P["bird"]):
        q = clock * 0.16 + i * 2.1
        r.location = (34 * math.cos(q) - 6, 30 + 22 * math.sin(q), 24 + 3 * i + 1.5 * math.sin(clock * 0.5 + i)); r.rotation_euler = (0, 0, q + PI / 2)
        r.scale = (1.6, 1.6, 1.6)
        f = 0.5 * math.sin(clock * 6 + i) * (0.5 + 0.5 * math.sin(clock * 0.6 + i))
        a.rotation_euler, b.rotation_euler = (-f, 0, 0), (f, 0, 0)
    P["kite"].location = (16 + 2.4 * math.sin(clock * 0.6), 46, 27 + 1.6 * math.sin(clock * 0.9)); P["kite"].rotation_euler = (0.2, 0.2 * math.sin(clock * 0.8), 0.1)
    P["boat"].rotation_euler = (0.03 * math.sin(clock * 0.8), 0.05 * math.sin(clock * 0.6), 0.3)
    if "NOAH" in st.fig and st.fig["NOAH"].rig["helm"]:
        helm(st, "NOAH", False)


def helm_gone(st, t, T):
    helm(st, "NOAH", False)
    put(st.props["pl"], (3.6, 3.4, 1.2), (0, 0, 0.7))


def plug_hands(st, t, T):
    p = st.props["pl"]
    a = (hand(st, "NOAH", "l") + hand(st, "NOAH", "r")) / 2
    yaw = st.fig["NOAH"].now["yaw"]
    p.location = a + fwd(st, "NOAH") * 0.55 + Vector((0, 0, 0.25)); p.scale = (0.72, 0.72, 0.72)
    p.rotation_euler = (0, 0.12, yaw + PI / 2 + 0.25)


def two_cups4(st, t, T):
    c, d = st.props["cups"]
    b = st.beat["id"]
    if b == "cups":
        for o, s in ((c, "l"), (d, "r")):
            o.location = hand(st, "MARA", s) + fwd(st, "MARA") * 0.55 + Vector((0, 0, -0.1))
    elif b == "quiet":
        o = hand(st, "NOAH", "r") + fwd(st, "NOAH") * 0.5 + Vector((0, 0, -0.1))
        c.location = o; d.location = (-3.3, 7.2, 2.42)
    else:
        c.location, d.location = (3.3, 7.2, 2.42), (-3.3, 7.2, 2.42)


def cups_down(st, t, T):
    c, d = st.props["cups"]
    c.location, d.location = (3.3, 7.2, 2.42), (-3.3, 7.2, 2.42)


def plug_low(st, t, T):
    """Close on his face: the plug hangs lower, nothing in front of the smile."""
    plug_hands(st, t, T)
    p = st.props["pl"]
    p.location.z -= 0.7; p.scale = (0.55, 0.55, 0.55)


def burnt_loaf(st, t, T):
    o = once(st, "loaf", lambda: W.box("loaf", (1.25, 0.8, 0.7), GONE, mat_plastic((30, 22, 20), rough=0.95, coat=0), 0.3))
    a = st.T("L0") + 0.2
    o.location = hand(st, "BAKER", "r") + fwd(st, "BAKER") * 0.45 + Vector((0.1, 0, 1.0)) if t > a else GONE
    _dust(st, 0.0, GONE, 5, (150, 146, 146))
    puffs, amt = st.props["puffs"]
    amt.inputs[1].default_value = 0.34
    for i, q in enumerate(puffs):       # a thin curl of smoke over the loaf, away from her face
        u = (t * 0.55 + i / len(puffs)) % 1.0
        q.location = o.location + Vector((-0.35 - 0.5 * u + 0.16 * math.sin(6 * u + i), -0.1, 0.45 + 2.0 * u)) if t > a else GONE
        q.scale = (0.16 + 0.3 * u,) * 3
