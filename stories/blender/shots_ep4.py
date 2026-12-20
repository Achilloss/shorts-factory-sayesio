"""Episode 4 - The Man Who Went 1,000 Light-Years Away: same rules and look as the earlier episodes.

  * fixed cast: ASTRONAUT (same suit in every shot), DAUGHTER (6) in the hangar and on the museum footage,
    her older selves only as portraits; GUIDE and two citizens of the far future
  * realistic Cycles sets, Roblox-style figures, wide / medium framing, slow camera moves
  * the museum screen shows a frame of the hangar shot itself, and the portraits are renders of the cast,
    so what he sees is exactly what we saw (prep_ep4.py makes both before the episode renders)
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

GRADE = {}
TEX = cast.TEX_DIR
FOOTAGE = os.path.join(TEX, "ep4_footage.png")
PORTRAITS = ["DAUGHTER", "DAUGHTER_TEEN", "DAUGHTER_ADULT", "DAUGHTER_OLD"]


def portrait_path(who):
    return os.path.join(TEX, f"ep4_portrait_{who}.png")


def cone(name, r1, r2, h, loc, mat, verts=32, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=h, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def white_mat(rough=0.3):
    return W.mat_paint((236, 236, 232), rough)


# ---------------------------------------------------------------- props
def starship(name, s=1.0, glow=False):
    """A tall white starship: body, grey bands, a nose cone, four fins and engine bells. Root at its base."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    wht = white_mat(0.35)
    grey = W.mat_metal((90, 94, 100), 0.4)
    dark = W.mat_metal((40, 42, 46), 0.5)
    W.cyl(f"{name}_body", 9 * s, 110 * s, (0, 0, 64 * s), wht, 48, parent=root)
    for z in (30, 70, 104):
        W.cyl(f"{name}_band{z}", 9.15 * s, 2.4 * s, (0, 0, z * s), grey, 48, parent=root)
    nose = cone(f"{name}_nose", 9 * s, 0.6 * s, 30 * s, (0, 0, 134 * s), wht, 48)
    nose.parent = root
    for i in range(4):
        a = i * math.pi / 2
        W.box(f"{name}_fin{i}", (1.2 * s, 10 * s, 22 * s), (math.cos(a) * 12 * s, math.sin(a) * 12 * s, 16 * s), grey,
              0.2 * s, rot=(0, 0, a + math.pi / 2), parent=root)
    for i in range(3):
        a = i * math.tau / 3
        b = cone(f"{name}_bell{i}", 3.0 * s, 1.6 * s, 8 * s, (math.cos(a) * 4 * s, math.sin(a) * 4 * s, 5 * s), dark, 24)
        b.parent = root
    W.box(f"{name}_win", (0.4 * s, 6 * s, 2.2 * s), (9.0 * s, 0, 120 * s), W.mat_window(False), 0.1 * s, parent=root)
    if glow:
        g = W.sphere(f"{name}_glow", 5 * s, (0, 0, -2 * s), W.mat_emit((150, 190, 255), 30.0), 2, parent=root)
        g.scale = (1, 1, 2.2)
    return root


def launch_tower(x, y, h=160):
    steel = W.mat_metal((150, 60, 40), 0.5)
    for dx in (-5, 5):
        for dy in (-5, 5):
            W.box(f"tw_leg{dx}{dy}", (1.0, 1.0, h), (x + dx, y + dy, h / 2), steel)
    z = 8
    while z < h:
        for dy in (-5, 5):
            W.box(f"tw_bx{z}{dy}", (11, 0.6, 0.6), (x, y + dy, z), steel)
        for dx in (-5, 5):
            W.box(f"tw_by{z}{dx}", (0.6, 11, 0.6), (x + dx, y, z), steel)
        z += 12
    for z in (60, 112):
        W.box(f"tw_arm{z}", (18, 3, 2), (x - 13, y, z), steel)


def suit_replica(x, y, z, yaw):
    """His spacesuit on a stand: the ASTRONAUT figure with the head and hands hidden, a glass helmet on top."""
    rig = cast.build("ASTRONAUT", expr=dict(mouth="neutral"))
    for ob in rig["head"].children_recursive:
        ob.hide_render = True
    for side in ("arm_l", "arm_r"):
        for ob in rig[side].children:
            if ob.name.endswith("_b"):
                ob.hide_render = True
    anim.place(rig, x, y, yaw, z)
    anim.stand_pose(rig, 0.0, breathe=False)
    rig["arm_l"].rotation_euler = (0, 0, 0.12)
    rig["arm_r"].rotation_euler = (0, 0, -0.12)
    hz = z + 4.0 + 0.85
    W.sphere("helmet", 1.05, (x, y, hz), W.mat_glass((235, 240, 246), 0.02), 3)
    W.cyl("collar", 1.1, 0.3, (x, y, z + 4.1), W.mat_metal((150, 156, 164), 0.3), 32)
    return rig


# ---------------------------------------------------------------- earth
def mat_earth(sun_dir):
    """Oceans, continents (noise), cloud wisps and city lights on the night side only."""
    m, nt, b = W._new_mat("earth")
    geo = nt.nodes.new("ShaderNodeTexCoord")
    sc = nt.nodes.new("ShaderNodeVectorMath"); sc.operation = "SCALE"
    sc.inputs["Scale"].default_value = 1.0 / 300.0
    nt.links.new(geo.outputs["Object"], sc.inputs[0])
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 1.6; n.inputs["Detail"].default_value = 8.0
    nt.links.new(sc.outputs[0], n.inputs["Vector"])
    land = nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(n.outputs["Fac"], land.inputs["Value"])
    land.inputs["From Min"].default_value = 0.49; land.inputs["From Max"].default_value = 0.51
    col = W._ramp(nt, n.outputs["Fac"], [(0.0, (10, 34, 80)), (0.48, (20, 60, 120)), (0.5, (88, 110, 60)),
                                         (0.6, (120, 104, 70)), (1.0, (200, 196, 190))])
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.55
    # night side mask from the normal against the sun direction
    dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = sun_dir
    nt.links.new(geo.outputs["Normal"], dot.inputs[0])
    night = nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(dot.outputs["Value"], night.inputs["Value"])
    night.inputs["From Min"].default_value = 0.05; night.inputs["From Max"].default_value = -0.15
    cities = nt.nodes.new("ShaderNodeTexNoise")
    cities.inputs["Scale"].default_value = 60.0; cities.inputs["Detail"].default_value = 2.0
    nt.links.new(sc.outputs[0], cities.inputs["Vector"])
    cm = nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(cities.outputs["Fac"], cm.inputs["Value"])
    cm.inputs["From Min"].default_value = 0.6; cm.inputs["From Max"].default_value = 0.75
    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"
    nt.links.new(cm.outputs[0], m1.inputs[0]); nt.links.new(land.outputs[0], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"
    nt.links.new(m1.outputs[0], m2.inputs[0]); nt.links.new(night.outputs[0], m2.inputs[1])
    m3 = nt.nodes.new("ShaderNodeMath"); m3.operation = "MULTIPLY"; m3.inputs[1].default_value = 6.0
    nt.links.new(m2.outputs[0], m3.inputs[0])
    b.inputs["Emission Color"].default_value = (1.0, 0.7, 0.35, 1)
    nt.links.new(m3.outputs[0], b.inputs["Emission Strength"])
    return m


# ---------------------------------------------------------------- shots
def shot_l1(total):
    """Dawn on the launch pad: the astronaut walks toward us, the starship behind him; he stops and looks back."""
    W.sky(4, 180, strength=0.8, sun=True, sun_energy=4.0, sun_angle=1.2, sun_color=(1.0, 0.6, 0.34), air=1.8, dust=3.0)
    bpy.context.scene.view_settings.exposure = -0.2
    W.box("ground", (1200, 1200, 1.0), (0, 300, -0.5), W.mat_plaster((150, 146, 138)))
    W.box("pad", (90, 90, 3.0), (0, 140, 1.5), W.mat_plaster((176, 172, 164)))
    W.box("walkway", (8, 120, 0.3), (0, 40, 0.1), W.mat_paving((170, 166, 158), 1.0))
    for i in range(14):
        W.box(f"wl{i}", (0.4, 0.4, 0.2), (-4.2, -10 + i * 9, 0.3), W.mat_emit((255, 200, 120), 6.0))
        W.box(f"wr{i}", (0.4, 0.4, 0.2), (4.2, -10 + i * 9, 0.3), W.mat_emit((255, 200, 120), 6.0))
    ship = starship("ship")
    ship.location = (0, 140, 3.0)
    launch_tower(-24, 140)
    for i, (x, y) in enumerate(((-60, 60), (70, 80), (90, 220), (-110, 200))):
        W.box(f"bldg{i}", (24, 18, 14), (x, y, 7), W.mat_plaster((196, 192, 184)))
    W.street_lamp(10, 20, h=16, lit=True, d=(-1, 0), energy=400)
    astro = cast.build("ASTRONAUT", expr=dict(mouth="neutral", brows="neutral"))
    cam = W.camera((3, -20, 3.4), (0, 40, 14), lens=26, fstop=8.0)
    W.freeze_static([astro["root"], ship])
    st = {}
    sp = 2.6
    t_stop = 0.55 * total
    y_stop = 6.0
    y0 = y_stop + sp * t_stop

    def update(t):
        u = t / max(total, 0.1)
        y = max(y_stop, y0 - sp * t)
        anim.place(astro, 0.4, y, 0.0)
        if t < t_stop:
            anim.walk_pose(astro, sp * t)
        else:
            anim.stand_pose(astro, t)
        look_back = smooth((t - t_stop - 0.3) / 1.2)
        astro["torso"].rotation_euler = (0, 0, 0.35 * look_back)
        astro["head"].rotation_euler = (lerp(0.0, -0.35, look_back), 0, lerp(0.0, 1.4, look_back))
        expr_at(astro, "ASTRONAUT", t, [(0, dict(mouth="neutral", brows="neutral")),
                                        (t_stop + 0.5, dict(mouth="flat", brows="soft"))], st)
        W.aim(cam, (lerp(3, 5, smooth(u)), lerp(-20, -8, smooth(u)), lerp(3.4, 4.6, u)),
              (lerp(0, 0.6, u), lerp(40, 8, smooth(u)), lerp(16, 5.5, smooth(u))))
    return update


def shot_sp(total):
    """Deep space: the ship races on at nearly light speed; the stars smear into lines as we keep pace."""
    W.sky(0, 0, strength=0.25, sun=False, night=True, stars=True)
    bpy.context.scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.15
    bpy.context.scene.view_settings.exposure = 0.3
    bpy.ops.object.light_add(type="SUN")
    sun = bpy.context.object
    sun.data.energy = 3.0
    sun.data.color = (1.0, 0.95, 0.9)
    sun.rotation_euler = (math.radians(60), 0, math.radians(40))
    ship = starship("ship", s=0.25, glow=True)
    ship.rotation_euler = (0, math.pi / 2, 0)
    V = 260.0
    L = V * (total + 2) + 600
    rnd = random.Random(4)
    star_m = [W.mat_emit((230, 236, 255), 18.0), W.mat_emit((255, 230, 200), 14.0), W.mat_emit((200, 214, 255), 22.0)]
    for i in range(1100):
        x = rnd.uniform(-200, L)
        a = rnd.uniform(0, math.tau)
        r = rnd.uniform(14, 140)
        W.box(f"st{i}", (rnd.uniform(24, 60), 0.5, 0.5), (x, math.cos(a) * r, math.sin(a) * r), rnd.choice(star_m))
    cam = W.camera((0, -30, 6), (0, 0, 0), lens=28, fstop=None)
    W.freeze_static([ship])

    def update(t):
        u = t / max(total, 0.1)
        x = V * t
        ship.location = (x, 0, 0)
        ship.rotation_euler = (0.04 * math.sin(t * 0.7), math.pi / 2, 0)
        a = lerp(-1.9, -1.2, smooth(u))
        r = lerp(36, 30, u)
        W.aim(cam, (x + 14 + r * math.cos(a) * 0.6, r * math.sin(a), lerp(8, 4, u)), (x + 10, 0, 0))
    return update


def hangar_set():
    W.sky(20, 120, strength=0.3, sun=False)
    bpy.context.scene.view_settings.exposure = 0.2
    W.box("floor", (120, 100, 1.0), (0, 10, -0.5), W.mat_paint((120, 124, 128), 0.35))
    for i in range(-5, 6):
        W.box(f"stripe{i}", (0.4, 100, 0.04), (i * 8, 10, 0.02), W.mat_plaster((220, 190, 60)))
    wallm = W.mat_metal((150, 156, 162), 0.5)
    W.box("back", (120, 1.0, 40), (0, 40, 20), wallm)
    W.box("side", (1.0, 100, 40), (-40, 0, 20), wallm)
    for x in range(-36, 40, 12):
        W.box(f"rib{x}", (1.2, 1.2, 40), (x, 39, 20), W.mat_metal((90, 94, 100), 0.4))
    W.box("door_gap", (40, 0.5, 30), (20, 39.4, 15), W.mat_emit((255, 226, 180), 2.5))
    for x in (-20, 0, 20):
        W.box(f"lightbar{x}", (10, 1.2, 0.3), (x, 10, 30), W.mat_emit((255, 250, 240), 10.0))
    W.area((0, 6, 28), (0, 0, 0), 6000, 30, (1.0, 0.97, 0.92))
    W.area((-14, -24, 10), (math.radians(70), 0, math.radians(-25)), 1500, 14, (0.9, 0.94, 1.0))
    for i, (x, y) in enumerate(((-24, 24), (-20, 26), (24, 22))):
        W.box(f"crate{i}", (4, 4, 4), (x, y, 2), W.mat_wood((150, 120, 80)), 0.1)
    W.cyl("tank", 3, 12, (30, 30, 6), W.mat_metal((200, 202, 206), 0.3), 24)


def shot_hug(total):
    """The hangar before launch: he kneels and holds his little girl."""
    hangar_set()
    astro = cast.build("ASTRONAUT", expr=dict(mouth="flat", brows="sad", eyes="closed"))
    girl = cast.build("DAUGHTER", expr=dict(mouth="frown", brows="sad", eyes="closed"))
    # she is held on his left arm: her root rides on his torso, so she moves with him
    girl["root"].parent = astro["torso"]
    girl["root"].location = (1.6, -1.0, -0.6)
    girl["root"].rotation_euler = (0, 0, math.pi * 0.75)
    cam = W.camera((-3, -15, 5.0), (0.6, 0, 4.4), lens=34, fstop=3.2)
    W.freeze_static([astro["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        sway = 0.06 * math.sin(t * 0.9)
        anim.place(astro, 0.0, 0.0, 0.35 + sway)
        anim.stand_pose(astro, t)
        astro["arm_l"].rotation_euler = (-1.0, 0.15, 0)
        astro["arm_r"].rotation_euler = (-1.25, -0.75, 0)
        astro["head"].rotation_euler = (0.05, 0, 0.35)
        anim.stand_pose(girl, t)
        sc = girl["scale"]
        girl["leg_l"].rotation_euler = (-0.5, 0, 0)
        girl["leg_r"].rotation_euler = (-0.4, 0, 0)
        girl["arm_l"].rotation_euler = (-2.1, 0.3, 0)
        girl["arm_r"].rotation_euler = (-1.6, -0.2, 0)
        girl["head"].rotation_euler = (0.0, 0, -0.9)
        expr_at(astro, "ASTRONAUT", t, [(0, dict(mouth="flat", brows="sad", eyes="closed")),
                                        (0.6 * total, dict(mouth="frown", brows="sad", eyes="open"))], st)
        W.aim(cam, (lerp(-3.5, -1.5, u), lerp(-15, -12.5, smooth(u)), lerp(5.2, 4.8, u)), (0.6, 0, 4.6))
    return update


def shot_orb(total):
    """Years later: he stands at the big front window of the ship. Beyond it, the night side of Earth;
    the city lights are all in the wrong places. Over his shoulder first, then round to his face."""
    W.sky(0, 0, strength=0.15, sun=False, night=True, stars=True)
    bpy.context.scene.view_settings.exposure = 0.6
    sun_dir = (0.95, 0.25, 0.2)
    bpy.ops.object.light_add(type="SUN")
    sn = bpy.context.object
    sn.data.energy = 4.0
    sn.rotation_euler = (math.radians(78.5), 0, math.radians(104.8))
    earth = W.sphere("earth", 300, (60, 330, -280), mat_earth(sun_dir), 5)
    for p in earth.data.polygons:
        p.use_smooth = True
    # a narrow observation bay: floor, roof, side walls and a floor-to-ceiling window frame at y = 6.6
    shell = W.mat_metal((70, 74, 80), 0.45)
    W.box("c_floor", (14, 16, 0.4), (0, -1, -0.2), W.mat_metal((44, 46, 50), 0.5))
    W.box("c_left", (0.4, 16, 11), (-6.5, -1, 5.5), shell)
    W.box("c_right", (0.4, 16, 11), (6.5, -1, 5.5), shell)
    W.box("c_roof", (14, 16, 0.4), (0, -1, 11), shell)
    W.box("c_back", (14, 0.4, 11), (0, -9, 5.5), shell)
    W.box("c_sill", (14, 0.8, 0.6), (0, 6.6, 0.3), shell)
    W.box("c_head", (14, 0.8, 1.0), (0, 6.6, 10.5), shell)
    for x in (-6.0, 6.0):
        W.box(f"c_post{x}", (1.0, 0.8, 11), (x, 6.6, 5.5), shell)
    W.box("rail", (11, 0.2, 0.2), (0, 6.0, 3.6), W.mat_metal((150, 154, 160), 0.3))
    for x in (-5.4, 5.4):
        W.box(f"strip{x}", (0.15, 12, 0.15), (x, -1, 10.6), W.mat_emit((150, 190, 255), 3.0))
    # earthlight through the glass, and a low fill so his face reads when he turns
    W.area((0, 6.2, 5.5), (math.radians(-90), 0, 0), 500, 11, (0.55, 0.7, 1.0))
    W.area((4.0, 0.0, 4.0), (math.radians(-80), 0, math.radians(-120)), 60, 3, (1.0, 0.92, 0.85))
    astro = cast.build("ASTRONAUT", expr=dict(mouth="neutral", brows="neutral"))
    cam = W.camera((1.5, -3.0, 6.6), (0, 60, 2.0), lens=26, fstop=None)
    W.freeze_static([astro["root"], earth])
    st = {}
    HX, HY = 0.0, 3.4

    def update(t):
        u = t / max(total, 0.1)
        anim.place(astro, HX, HY, yaw_to(0.15, 1))
        anim.stand_pose(astro, t)
        astro["head"].rotation_euler = (lerp(0.0, 0.12, smooth((u - 0.5) / 0.3)), 0, lerp(0.0, 0.35, smooth((u - 0.6) / 0.3)))
        expr_at(astro, "ASTRONAUT", t, [(0, dict(mouth="open", brows="raised")),
                                        (0.62 * total, dict(mouth="flat", brows="sad"))], st)
        earth.rotation_euler = (0, 0, 0.02 * t)
        k = smooth((u - 0.35) / 0.55)
        th = lerp(-1.2, 0.85, k)
        R = lerp(6.5, 4.6, k)
        cp = (HX + R * math.cos(th), HY + R * math.sin(th), lerp(6.6, 5.4, k))
        d0 = (-0.22, 1.0, -0.1)
        d1 = (HX - cp[0], HY - cp[1], 4.9 - cp[2])
        n1 = math.sqrt(sum(c * c for c in d1))
        d1 = tuple(c / n1 for c in d1)
        kk = smooth((u - 0.4) / 0.45)
        d = tuple(lerp(a, b, kk) for a, b in zip(d0, d1))
        W.aim(cam, cp, tuple(c + 5.0 * e for c, e in zip(cp, d)))
    return update


def future_buildings(rnd, n=24, area=(-200, 200, 60, 420), white=None, skip=None):
    white = white or white_mat(0.32)
    glass = W.mat_metal((40, 60, 70), 0.15)
    leaf = W.mat_leaves((70, 120, 56))
    for i in range(n):
        x = rnd.uniform(area[0], area[1])
        y = rnd.uniform(area[2], area[3])
        if skip and skip(x, y):
            continue
        kind = rnd.random()
        if kind < 0.45:
            r = rnd.uniform(6, 12)
            h = rnd.uniform(40, 140)
            W.cyl(f"ft{i}", r, h, (x, y, h / 2), white, 40)
            W.sphere(f"ft{i}_cap", r, (x, y, h), white, 3)
            for z in range(10, int(h), 14):
                W.cyl(f"ft{i}_band{z}", r + 0.1, 2.2, (x, y, z), glass, 40)
            for z in range(18, int(h), 28):
                W.cyl(f"ft{i}_gd{z}", r + 2.4, 1.0, (x, y, z), leaf, 24)
        else:
            o = W.sphere(f"fp{i}", 1.0, (x, y, 0), white, 3)
            o.scale = (rnd.uniform(14, 26), rnd.uniform(12, 20), rnd.uniform(10, 22))
            W.cyl(f"fp{i}_gl", o.scale[0] * 0.95, 2.2, (x, y, o.scale[2] * 0.4), glass, 40)


def future_ground(size=900):
    W.box("lawn", (size, size, 1.0), (0, 150, -0.5), W.mat_grass())


def shot_city(total):
    """The far future: white rounded towers wrapped in gardens. He stands small in a plaza, looking around."""
    W.sky(30, 230, strength=0.8, sun=True, sun_energy=4.4, sun_angle=1.5, air=0.9, dust=1.0)
    bpy.context.scene.view_settings.exposure = -0.5
    future_ground()
    W.cyl("plaza", 26, 0.3, (0, 30, 0.1), W.mat_paving((226, 222, 214), 1.4), 64)
    W.box("canal", (900, 10, 0.4), (0, 70, 0.0), W.mat_glass((120, 160, 180), 0.05))
    rnd = random.Random(44)
    future_buildings(rnd, n=40, area=(-260, 260, 80, 520))
    for i in range(1, 8):
        a = i / 16 * math.tau
        W.tree(math.cos(a) * 40, 30 + math.sin(a) * 40, h=rnd.uniform(18, 26), r=rnd.uniform(6, 8), seed=400 + i,
               col=(70, 120, 56))
    astro = cast.build("ASTRONAUT", expr=dict(mouth="open", brows="raised"))
    f1 = cast.build("FUTURE_1", expr=dict(mouth="neutral"))
    f2 = cast.build("FUTURE_2", expr=dict(mouth="neutral"))
    cam = W.camera((10, -40, 30), (0, 60, 20), lens=24, fstop=None)
    W.freeze_static([astro["root"], f1["root"], f2["root"]])

    def update(t):
        u = t / max(total, 0.1)
        anim.place(astro, 0, 26, yaw_to(0.2, -1))
        anim.stand_pose(astro, t)
        astro["head"].rotation_euler = (-0.25, 0, 0.6 * math.sin(t * 0.6))
        anim.walk_path(f1, [(-60, 50), (60, 50)], 3.0, t, -2.0)
        anim.walk_path(f2, [(40, 10), (-60, 14)], 2.8, t, -1.0)
        W.aim(cam, (lerp(14, -4, smooth(u)), lerp(-44, -24, smooth(u)), lerp(34, 14, smooth(u))),
              (0, lerp(80, 30, smooth(u)), lerp(24, 4, smooth(u))))
    return update


def shot_walk(total):
    """Down a garden path in the new city: the guide leads him; two citizens stop and stare as he passes."""
    W.sky(34, 210, strength=0.8, sun=True, sun_energy=4.4, sun_angle=1.5, air=0.9, dust=1.0)
    bpy.context.scene.view_settings.exposure = -0.5
    future_ground()
    W.box("path", (8, 400, 0.25), (0, 100, 0.05), W.mat_paving((230, 226, 218), 1.4))
    rnd = random.Random(45)
    future_buildings(rnd, n=30, area=(-220, 220, 30, 480), skip=lambda x, y: abs(x) < 40)
    for i in range(18):
        side = 1 if i % 2 else -1
        W.tree(side * rnd.uniform(14, 22), -30 + i * 14, h=rnd.uniform(16, 22), r=rnd.uniform(5, 7), seed=500 + i,
               col=(74, 124, 58))
    for i in range(10):
        side = 1 if i % 2 else -1
        W.sphere(f"flw{i}", 1.4, (side * 7.0, -20 + i * 12, 0.6), W.mat_leaves(rnd.choice(((200, 90, 120), (230, 200, 80), (150, 110, 200)))), 2)
    astro = cast.build("ASTRONAUT", expr=dict(mouth="flat", brows="neutral"))
    guide = cast.build("GUIDE", expr=dict(mouth="smile", brows="soft"))
    f1 = cast.build("FUTURE_1", expr=dict(mouth="open", brows="raised"))
    f2 = cast.build("FUTURE_2", expr=dict(mouth="open", brows="raised"))
    cam = W.camera((3, -20, 5.4), (0, 10, 4.4), lens=30, fstop=5.0)
    W.freeze_static([astro["root"], guide["root"], f1["root"], f2["root"]])
    sp = 2.4
    y0 = 40.0

    def update(t):
        u = t / max(total, 0.1)
        y = y0 - sp * t
        anim.place(astro, 1.4, y, 0.0)
        anim.walk_pose(astro, sp * t)
        anim.place(guide, -2.0, y - 1.2, 0.0)
        anim.walk_pose(guide, sp * t + 1.0, arms=False)
        guide["arm_l"].rotation_euler = (-0.3, 0, 0.1)
        guide["head"].rotation_euler = (0, 0, -0.5 * (0.5 + 0.5 * math.sin(t * 0.8)))
        astro["head"].rotation_euler = (0, 0, 0.6 * math.sin(t * 0.5))
        for rig, (x, yy) in ((f1, (6.5, 24.0)), (f2, (-6.0, 14.0))):
            dx, dy = 1.4 - x if x > 0 else -2.0 - x, y - yy
            anim.place(rig, x, yy, yaw_to(dx, dy))
            anim.stand_pose(rig, t)
        W.aim(cam, (lerp(3, 1, u), y - lerp(17, 14, smooth(u)), lerp(5.4, 5.0, u)), (0, y + 1, 4.6))
    return update


# ------------------------------------------------------------ museum
SCREEN = (0.0, 30.0, 11.0)   # centre of the wall screen (wall at y = 31)


def museum4():
    """A bright, curved white hall of the far future: the replica of his suit on a plinth, a huge screen
    playing the launch footage with a plaque under it, a row of four portraits, a tall window at the end."""
    W.sky(32, 200, strength=0.8, sun=True, sun_energy=3.5, sun_angle=2.0, air=0.9, dust=1.0)
    bpy.context.scene.view_settings.exposure = -0.2
    W.box("floor", (120, 90, 1.0), (0, 0, -0.5), W.mat_paint((230, 228, 222), 0.12))
    wallm = white_mat(0.5)
    W.box("back", (120, 1.0, 28), (0, 31, 14), wallm)
    W.box("left", (1.0, 90, 28), (-36, 0, 14), wallm)
    W.box("ceil", (120, 90, 1.0), (0, 0, 28.5), wallm)
    # right wall: a tall window onto the future city
    W.box("right_lo", (1.0, 90, 2.0), (36, 0, 1.0), wallm)
    W.box("right_hi", (1.0, 90, 4.0), (36, 0, 26), wallm)
    for y in range(-40, 45, 12):
        W.box(f"mull{y}", (1.2, 1.0, 22), (36, y, 13), W.mat_metal((200, 200, 196), 0.3))
    rnd = random.Random(71)
    W.box("out_lawn", (600, 600, 1.0), (330, 0, -20), W.mat_grass())
    future_buildings(rnd, n=16, area=(120, 380, -200, 200))
    for i in range(10):
        W.tree(rnd.uniform(60, 140), rnd.uniform(-120, 120), h=rnd.uniform(20, 30), r=8, seed=600 + i, col=(70, 120, 56))
    # screen + plaque
    W.box("screen_frame", (30, 0.6, 17.4), (SCREEN[0], 30.6, SCREEN[2]), W.mat_metal((30, 30, 34), 0.3), 0.1)
    scr = W.plane("screen", 28.4, 16.0, (SCREEN[0], 30.2, SCREEN[2]), cast.mat_decal(FOOTAGE), rot=(math.pi / 2, 0, 0))
    nt = scr.data.materials[0].node_tree
    nt.links.new(nt.nodes["Image Texture"].outputs["Color"], nt.nodes["Principled BSDF"].inputs["Emission Color"])
    nt.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.6
    W.plane("plaque", 14, 2.0, (SCREEN[0], 30.25, 1.9), cast.mat_decal(plaque_png()), rot=(math.pi / 2, 0, 0))
    # suit replica on its plinth, centre of the hall
    W.cyl("plinth", 3.2, 1.6, (0, 12, 0.8), white_mat(0.4), 48)
    suit_replica(0, 12, 1.6, 0.0)
    W.spot((0, 4, 27), (math.radians(30), 0, 0), 2500, (1.0, 0.97, 0.92), 30, 0.6)
    # portraits along the left wall
    for i, who in enumerate(PORTRAITS):
        y = -24 + i * 10
        W.box(f"pf{i}", (0.4, 7.4, 9.0), (-35.6, y, 10), W.mat_wood((120, 90, 60), planks=False), 0.05)
        W.plane(f"pp{i}", 6.4, 8.0, (-35.35, y, 10), cast.mat_decal(portrait_path(who)), rot=(math.pi / 2, 0, -math.pi / 2))
        W.spot((-28, y, 26), (math.radians(40), 0, math.radians(90)), 600, (1.0, 0.95, 0.88), 30, 0.6)
    W.area((0, -10, 27), (0, 0, 0), 5000, 40, (1.0, 0.98, 0.95))
    W.area((30, 0, 14), (0, math.radians(-90), 0), 3000, 30, (0.9, 0.95, 1.0))


def plaque_png():
    p = os.path.join(TEX, "ep4_plaque.png")
    if os.path.exists(p):
        return p
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (1400, 200), (36, 38, 42))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Medium.otf", 44)
    f2 = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", 30)
    d.text((700, 70), "ONE OF THE FIRST EXPLORERS HUMANITY SENT TO THE STARS", font=f, fill=(236, 230, 214), anchor="mm")
    d.text((700, 140), "LAUNCH  ·  2026", font=f2, fill=(190, 170, 120), anchor="mm")
    im.save(p)
    return p


def _museum_people(expr_a, expr_g):
    astro = cast.build("ASTRONAUT", expr=expr_a)
    guide = cast.build("GUIDE", expr=expr_g)
    return astro, guide


def shot_hall(total):
    """He follows the guide into the hall, stops at the suit, then turns to the screen above."""
    museum4()
    astro, guide = _museum_people(dict(mouth="neutral", brows="neutral"), dict(mouth="smile", brows="soft"))
    cam = W.camera((22, -34, 9), (0, 14, 6), lens=26, fstop=6.0)
    W.freeze_static([astro["root"], guide["root"]])
    st = {}
    sp = 2.4
    route = [(10.0, -30.0), (3.6, 6.0)]
    t_stop = 0.05 * total + math.dist(*route) / sp

    def update(t):
        u = t / max(total, 0.1)
        anim.walk_path(astro, route, sp, t, 0.05 * total, face_end=yaw_to(-0.5, 1))
        anim.walk_path(guide, [(5.0, -32.0), (-4.2, 5.0)], sp, t, 0.05 * total - 0.6, face_end=yaw_to(0.6, 0.5))
        up = smooth((t - t_stop - 1.5) / 1.2)
        astro["head"].rotation_euler = (lerp(0.0, -0.35, up), 0, lerp(0.2, 0.4, up))
        expr_at(astro, "ASTRONAUT", t, [(0, dict(mouth="neutral", brows="neutral")),
                                        (t_stop, dict(mouth="open", brows="raised")),
                                        (t_stop + 3.0, dict(mouth="flat", brows="sad"))], st)
        ax, ay = astro["root"].location.x, astro["root"].location.y
        k = smooth((t - t_stop) / 3.0)
        W.aim(cam, (lerp(22, 14, smooth(u)), lerp(-34, -18, smooth(u)), lerp(9, 8, u)),
              (lerp(ax, SCREEN[0], k), lerp(ay + 4, SCREEN[1], k), lerp(5, 9.5, k)))
    return update


def shot_face(total):
    """From beside the screen: his face in its light, looking up at the little girl."""
    museum4()
    astro, guide = _museum_people(dict(mouth="flat", brows="sad"), dict(mouth="flat", brows="soft"))
    bpy.context.scene.view_settings.exposure = -0.7
    cam = W.camera((14, 16, 6.6), (3.6, 6, 6.2), lens=30, fstop=4.0)
    W.area((8, 14, 9), (math.radians(-90 + 15), 0, math.radians(200)), 500, 8, (0.85, 0.92, 1.0))
    W.freeze_static([astro["root"], guide["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(astro, 3.6, 6.0, yaw_to(-0.2, 1))
        anim.stand_pose(astro, t)
        astro["head"].rotation_euler = (-0.3, 0, 0)
        anim.place(guide, -4.2, 5.0, yaw_to(0.6, 0.5))
        anim.stand_pose(guide, t)
        expr_at(astro, "ASTRONAUT", t, [(0, dict(mouth="flat", brows="sad")),
                                        (0.55 * total, dict(mouth="smile", brows="sad"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(14, 11.5, k), lerp(16, 13.5, k), lerp(6.6, 6.2, k)), (3.6, 6.0, lerp(6.2, 6.0, k)))
    return update


def shot_port(total):
    """Along the wall of portraits: the girl, the teenager, the woman, the old woman. He walks slowly beside them."""
    museum4()
    astro, guide = _museum_people(dict(mouth="flat", brows="sad"), dict(mouth="flat", brows="sad"))
    cam = W.camera((-24, -36, 9), (-34, -24, 9), lens=30, fstop=4.0)
    W.freeze_static([astro["root"], guide["root"]])
    sp = 1.5

    def update(t):
        u = t / max(total, 0.1)
        # the camera glides along the portraits; he walks a few steps behind it, on the room side
        cy = lerp(-36, 0, smooth(u / 0.8))
        moving = anim.walk_path(astro, [(-17.0, -40.0), (-17.0, 2.0)], sp * 1.4, t, 0.0, face_end=yaw_to(-1, 0.3))
        astro["head"].rotation_euler = (-0.08, 0, 0.9 if moving else 0.0)
        anim.place(guide, -6.0, 16.0, yaw_to(-1, -0.4))
        anim.stand_pose(guide, t)
        k = smooth((u - 0.8) / 0.2)
        ay = astro["root"].location.y
        W.aim(cam, (lerp(-24, -26, k), lerp(cy, cy - 8, k), 9), (lerp(-34, -17, k), lerp(cy + 12, ay, k), lerp(9, 5.6, k)))
    return update


def shot_guide(total):
    """The guide beside him in the hall, gently: 'How does it feel... to be home?'"""
    museum4()
    astro, guide = _museum_people(dict(mouth="flat", brows="sad"), dict(mouth="flat", brows="soft"))
    cam = W.camera((-2, -12, 6.6), (-1, 6, 5.0), lens=34, fstop=3.2)
    W.freeze_static([astro["root"], guide["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(astro, 1.4, 6.0, yaw_to(-1, -0.6))
        anim.stand_pose(astro, t)
        astro["head"].rotation_euler = (0.1, 0, 0.0)
        anim.place(guide, -3.0, 4.4, yaw_to(1, -0.5))
        anim.stand_pose(guide, t)
        guide["head"].rotation_euler = (0.08, 0, 0.0)
        say(guide, t, 0.4 * total, 0.95 * total, 0.5)
        expr_at(guide, "GUIDE", t, [(0, dict(mouth="flat", brows="soft")), (0.4 * total, dict(mouth="smile", brows="soft"))], st)
        W.aim(cam, (lerp(-2.5, -0.5, u), lerp(-12, -10.5, smooth(u)), lerp(6.6, 6.2, u)), (-0.8, 5.2, 5.0))
    return update


def shot_win(total):
    """At the tall window: the blue sky over a world he does not know. He answers, then the camera pulls back."""
    museum4()
    astro, guide = _museum_people(dict(mouth="flat", brows="sad"), dict(mouth="flat", brows="soft"))
    bpy.context.scene.view_settings.exposure = -0.7
    cam = W.camera((25, -8, 5.5), (33.5, 3.5, 7.0), lens=30, fstop=4.0)
    W.freeze_static([astro["root"], guide["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(astro, 31.5, 2.0, yaw_to(0.6, -1))
        anim.stand_pose(astro, t)
        astro["head"].rotation_euler = (-0.1, 0, 0.1)
        say(astro, t, 0.16 * total, 0.48 * total, 0.4)
        anim.place(guide, 22.0, 8.0, yaw_to(1, -0.5))
        anim.stand_pose(guide, t)
        expr_at(astro, "ASTRONAUT", t, [(0, dict(mouth="flat", brows="sad")), (0.5 * total, dict(mouth="smile", brows="sad"))], st)
        k = smooth((u - 0.5) / 0.5)
        W.aim(cam, (lerp(25.0, 18.0, k), lerp(-8.0, -24.0, k), lerp(5.5, 9.0, k)), (lerp(33.5, 32.0, k), lerp(3.5, 4.0, k), lerp(7.0, 8.0, k)))
    return update


SHOTS = {"l1": shot_l1, "sp": shot_sp, "hug": shot_hug, "orb": shot_orb, "city": shot_city, "walk": shot_walk,
         "hall": shot_hall, "face": shot_face, "port": shot_port, "guide": shot_guide, "win": shot_win}
