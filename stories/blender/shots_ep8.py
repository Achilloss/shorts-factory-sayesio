"""Episode 8 - The World Where No One Could Be Alone: same rules and look as the earlier episodes.

  * fixed cast: YOUNG_MAN (sage hoodie, sandy shaggy hair, a thin glowing earpiece), the PAINTER (denim shirt
    with paint spots, auburn curls); a newborn; a family of three at dinner
  * every AI is a soft blue glow: a light orb over a crib, a pulsing earpiece; switched off, it goes dark
  * realistic Cycles sets, Roblox-style figures, wide / medium framing, slow camera moves
"""
import math
import random

import bpy

import anim
import cast
import world as W
from anim import lerp, smooth, yaw_to
from shots_ep1 import chair, expr_at, say, wall_with_window
from shots_ep5 import city_night
from shots_ep6 import city_block
from shots_ep7 import cafe, kitchen, lie

GRADE = {}
AI_BLUE = (110, 190, 255)


# ---------------------------------------------------------------- props
def earpiece(name, rig, on=True):
    """A thin curved earpiece on the left side of the head with a glowing strip. Returns the glow object."""
    """Earbuds on both sides of the head, each with a glowing outer face. Returns the glows (one shared material)."""
    H = rig["H"]
    m = W.mat_emit(AI_BLUE, 20.0 if on else 0.0).copy()
    glows = []
    for sx in (-1, 1):
        W.box(f"{name}_body{sx}", (0.16 * H, 0.3 * H, 0.36 * H), (sx * 0.56 * H, 0.04 * H, 0.42 * H),
              cast.mat_plastic((236, 238, 242), rough=0.3), 0.04 * H, parent=rig["head"])
        g = W.box(f"{name}_glow{sx}", (0.06 * H, 0.22 * H, 0.26 * H), (sx * 0.65 * H, 0.04 * H, 0.42 * H),
                  m, 0.02 * H, parent=rig["head"])
        g.material_slots[0].material = m
        glows.append(g)
    return glows[0]


def set_glow(obj, strength):
    m = obj.data.materials[0]
    for n in m.node_tree.nodes:
        if n.type == "EMISSION":
            n.inputs["Strength"].default_value = strength
        elif n.type == "BSDF_PRINCIPLED":
            n.inputs["Emission Strength"].default_value = strength


def own_glow_mat(obj, col=AI_BLUE, strength=14.0):
    """Give an object its own emissive material so its brightness can be animated alone (earbuds already have one)."""
    obj.material_slots[0].material = W.mat_emit(col, strength).copy()
    return obj


def orb(name, loc, r=0.5):
    o = W.sphere(name, r, loc, W.mat_emit(AI_BLUE, 2.0), 3)
    own_glow_mat(o, AI_BLUE, 2.0)
    l = W.point(loc, 30, (0.5, 0.75, 1.0), 0.4)
    return o, l


def crib(name, x, y):
    wht = cast.mat_plastic((244, 244, 240), rough=0.4)
    W.box(f"{name}_base", (3.0, 4.6, 0.3), (x, y, 2.8), wht, 0.05)
    W.box(f"{name}_mat", (2.7, 4.3, 0.3), (x, y, 3.1), W.mat_fabric_soft((220, 232, 244)), 0.1)
    for sx in (-1.45, 1.45):
        for i in range(7):
            W.box(f"{name}_bar{sx}{i}", (0.1, 0.1, 1.4), (x + sx, y - 2.1 + i * 0.7, 3.65), wht, 0.02)
        W.box(f"{name}_rail{sx}", (0.16, 4.6, 0.16), (x + sx, y, 4.4), wht, 0.03)
    for sy in (-2.25, 2.25):
        W.box(f"{name}_end{sy}", (3.0, 0.2, 1.0), (x, y + sy, 3.4), wht, 0.04)
    for sx in (-1.3, 1.3):
        for sy in (-2.1, 2.1):
            W.cyl(f"{name}_leg{sx}{sy}", 0.12, 2.7, (x + sx, y + sy, 1.35), W.mat_metal((180, 184, 190), 0.3), 8)
    return 3.25


# ---------------------------------------------------------------- sets
def nursery():
    W.sky(30, 200, strength=0.5, sun=True, sun_energy=2.0)
    bpy.context.scene.view_settings.exposure = -0.1
    W.box("floor", (50, 40, 1.0), (0, 4, -0.5), W.mat_paving((214, 216, 214), 1.0))
    wall = W.mat_plaster((222, 232, 236))
    wall_with_window(18, -24, 24, 14, -8, 8, 3, 11, wall, "nback")
    W.box("left", (1.0, 40, 14), (-16, 0, 7), wall)
    W.box("right", (1.0, 40, 14), (16, 0, 7), wall)
    W.box("ceil", (50, 40, 1.0), (0, 0, 14.5), wall)
    W.box("outside", (200, 100, 1), (0, 70, -2), W.mat_grass())
    for i, (x, y) in enumerate(((-20, 50), (12, 60))):
        W.tree(x, y, h=24, r=9, seed=40 + i)
    W.area((0, 3, 14), (0, 0, 0), 1400, 14, (1.0, 0.97, 0.94))
    W.area((0, 26, 8), (math.radians(-90), 0, 0), 900, 12, (1.0, 0.95, 0.88))


def subway():
    """A subway car: two long benches, grab poles, dark windows with passing tunnel lights."""
    W.sky(-10, 0, strength=0.01, sun=False, night=True)
    bpy.context.scene.view_settings.exposure = 0.8
    shell = W.mat_paint((210, 214, 218), 0.35)
    W.box("floor", (10, 60, 0.4), (0, 0, -0.2), W.mat_paint((70, 74, 80), 0.6))
    W.box("ceil", (10, 60, 0.4), (0, 0, 9.0), shell)
    for sx in (-1, 1):
        W.box(f"wall_lo{sx}", (0.3, 60, 3.4), (sx * 5.0, 0, 1.7), shell)
        W.box(f"wall_hi{sx}", (0.3, 60, 1.6), (sx * 5.0, 0, 8.2), shell)
        W.box(f"glass{sx}", (0.1, 60, 4.0), (sx * 5.05, 0, 5.4), W.mat_glass((60, 70, 80), 0.05))
        W.box(f"bench{sx}", (1.8, 40, 0.5), (sx * 3.9, 0, 2.0), W.mat_paint((40, 90, 150), 0.5), 0.1)
        W.box(f"bench_b{sx}", (0.4, 40, 2.0), (sx * 4.7, 0, 3.0), W.mat_paint((40, 90, 150), 0.5), 0.1)
        W.box(f"lightstrip{sx}", (0.6, 58, 0.15), (sx * 2.6, 0, 8.85), W.mat_emit((240, 246, 255), 6.0))
    for y in range(0, 25, 8):
        W.cyl(f"pole{y}", 0.12, 9.0, (0, y, 4.5), W.mat_metal((200, 204, 210), 0.2), 12)
    W.box("tunnel_l", (1, 200, 20), (-9, 0, 5), W.mat_plaster((30, 30, 32)))
    W.box("tunnel_r", (1, 200, 20), (9, 0, 5), W.mat_plaster((30, 30, 32)))
    lamps = []
    for i in range(10):
        lamp = W.box(f"tlamp{i}", (0.2, 1.4, 0.4), (-8.4, -60 + i * 14, 6), W.mat_emit((255, 200, 120), 20.0))
        lamps.append(lamp)
        lamp2 = W.box(f"tlampr{i}", (0.2, 1.4, 0.4), (8.4, -60 + i * 14 + 7, 6), W.mat_emit((255, 200, 120), 20.0))
        lamps.append(lamp2)
    W.area((0, 0, 8.6), (0, 0, 0), 1400, 8, (0.95, 0.97, 1.0), size_y=50)
    return lamps


def flat_night():
    """His small apartment at night: a window wall on the city, a sofa, a low table, a lamp."""
    city_night(0.4)
    bpy.context.scene.view_settings.exposure = 0.7
    W.box("floor", (40, 36, 1.0), (0, 0, -0.5), W.mat_wood((110, 84, 62)))
    wall = W.mat_plaster((180, 176, 186))
    W.box("wall_l", (1.0, 36, 16), (-16, 0, 8), wall)
    W.box("wall_r", (1.0, 36, 16), (16, 0, 8), wall)
    W.box("wall_back_lo", (34, 1.0, 1.6), (0, 18, 0.8), wall)
    W.box("wall_back_hi", (34, 1.0, 1.0), (0, 18, 15.5), wall)
    for x in (-8, 0, 8):
        W.box(f"mull{x}", (0.4, 0.6, 14), (x, 18, 8), W.mat_metal((40, 40, 44), 0.4))
    W.box("ceil", (40, 36, 1.0), (0, 0, 16.5), wall)
    sofa = W.mat_fabric_soft((70, 74, 86))
    W.box("sofa_seat", (9, 3.6, 1.6), (-4, 4, 1.1), sofa, 0.3)
    W.box("sofa_back", (9, 1.0, 3.0), (-4, 6.2, 2.6), sofa, 0.3)
    for sx in (-8.9, 0.9):
        W.box(f"sofa_arm{sx}", (1.0, 4.6, 2.4), (sx, 4.4, 1.4), sofa, 0.3)
    W.box("table", (5, 3, 0.3), (-4, -0.4, 1.6), W.mat_wood((150, 110, 76), planks=False), 0.04)
    for sx in (-6.2, -1.8):
        for sy in (-1.6, 0.8):
            W.box(f"tleg{sx}{sy}", (0.2, 0.2, 1.5), (sx, sy, 0.75), W.mat_metal((40, 40, 44), 0.4))
    W.point((8, 4, 9), 120, (1.0, 0.72, 0.45), 0.6)
    W.area((0, -14, 10), (math.radians(70), 0, 0), 120, 12, (0.7, 0.78, 1.0))


# ---------------------------------------------------------------- shots
def shot_nursery(total):
    """A row of cribs; above each newborn floats a small soft light - its own AI, from the very first day."""
    nursery()
    z = 0
    babies, orbs = [], []
    for i, x in enumerate((-7, 0, 7)):
        z = crib(f"crib{i}", x, 6)
        b = cast.build("BABY", expr=dict(mouth="smile", brows="soft", eyes="closed" if i != 1 else "open"))
        babies.append((b, x))
        orbs.append(orb(f"orb{i}", (x, 6, 6.6)))
    cam = W.camera((-9, -8, 12), (0, 6, 3.4), lens=28, fstop=4.0)
    W.freeze_static([b["root"] for b, _ in babies] + [o for o, _ in orbs])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        for i, (b, x) in enumerate(babies):
            lie(b, x, 4.9, z)
            b["arm_l"].rotation_euler = (0, 0, 0.4 + 0.2 * math.sin(t * 1.5 + i))
            b["arm_r"].rotation_euler = (0, 0, -0.4 - 0.2 * math.sin(t * 1.3 + i))
        for i, (o, l) in enumerate(orbs):
            p = 0.5 + 0.5 * math.sin(t * 1.8 + i * 1.1)
            o.location = (o.location.x, 6 + 0.1 * math.sin(t * 0.8 + i), 6.4 + 0.25 * math.sin(t * 1.1 + i))
            set_glow(o, 1.2 + 1.6 * p)
            l.data.energy = 20 + 30 * p
        k = smooth(u)
        W.aim(cam, (lerp(-9, 1, k), lerp(-8, -6, k), lerp(12, 10.5, k)), (lerp(-2, 0, k), 6, 3.4))
    return update


def shot_ear(total):
    """The young man walks along a bright street, murmuring and smiling; the earpiece pulses as it answers."""
    city_block()
    ym = cast.build("YOUNG_MAN", expr=dict(mouth="smile", brows="soft"))
    glow = (earpiece("ear", ym))
    cam = W.camera((3, -14, 5.8), (0, 10, 5.2), lens=30, fstop=4.0)
    W.freeze_static([ym["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.walk_path(ym, [(-1.0, 30), (-1.0, 0)], 1.6, t)
        ym["head"].rotation_euler = (0.0, 0, 0.12 * math.sin(t * 0.6))
        speaking = (t % 3.2) < 1.4
        if speaking:
            anim.talk(ym, t, 0.4)
        set_glow(glow, 6.0 if speaking else 6.0 + 10.0 * (0.5 + 0.5 * math.sin(t * 9.0)))
        expr_at(ym, "YOUNG_MAN", t, [(0, dict(mouth="smile", brows="soft")), (0.5 * total, dict(mouth="big_smile", brows="raised"))], st)
        y = ym["root"].location.y
        W.aim(cam, (lerp(3, 4.5, u), y - 13, lerp(5.8, 6.2, u)), (-0.6, y, 5.2))
    return update


def shot_train(total):
    """A subway car: three passengers, each smiling and murmuring to an earpiece. No one looks at anyone."""
    lamps = subway()
    ps = []
    for i, (who, x, y, yaw) in enumerate((("FAM_DAD", -3.6, -9, math.pi / 2), ("CITIZEN_B", 3.6, -5, -math.pi / 2),
                                          ("FAM_TEEN", -3.6, -1, math.pi / 2), ("YOUNG_MAN", 3.6, 3, -math.pi / 2))):
        r = cast.build(who, expr=dict(mouth="smile", brows="soft"))
        g = (earpiece(f"ear{i}", r))
        ps.append((r, who, x, y, yaw, g))
    cam = W.camera((1.2, -24, 6.6), (0, 0, 4.0), lens=26)
    W.freeze_static([p[0]["root"] for p in ps] + lamps)
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        for i, l in enumerate(lamps):
            base = -60 + (i // 2) * 14 + (7 if i % 2 else 0)
            l.location.y = ((base - 40 * t) + 70) % 140 - 70
        for i, (r, who, x, y, yaw, g) in enumerate(ps):
            anim.place(r, x, y, yaw)
            anim.sit_pose(r, 2.2, t)
            r["head"].rotation_euler = (0.15, 0, 0.1 * math.sin(t * 0.5 + i))
            if (t + i * 0.9) % 2.6 < 1.2:
                anim.talk(r, t + i, 0.35)
            set_glow(g, 6.0 + 8.0 * (0.5 + 0.5 * math.sin(t * 7.0 + i)))
            expr_at(r, who, t, [(0, dict(mouth="smile", brows="soft"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(1.2, -0.8, k), lerp(-24, -18, k), lerp(6.6, 6.4, k)), (0, lerp(-2, 2, k), 4.0))
    return update


def shot_dinner(total):
    """A family dinner: three plates, three earpieces glowing, three people talking - none of them to each other."""
    kitchen()
    bpy.data.objects.remove(bpy.data.objects["teapot"])
    bpy.context.scene.view_settings.exposure = -0.1
    chair(0, 9.4, 0.0, "ch_t")
    fam = []
    for i, (who, x, y, yaw) in enumerate((("FAM_DAD", -5.2, 6.0, yaw_to(1, -0.3)), ("FAM_MUM", 5.2, 6.0, yaw_to(-1, -0.3)),
                                          ("FAM_TEEN", 0.0, 9.4, 0.0))):
        r = cast.build(who, expr=dict(mouth="smile", brows="soft"))
        g = (earpiece(f"ear{i}", r))
        fam.append((r, who, x, y, yaw, g))
    for i, (x, y) in enumerate(((-2.8, 6.4), (2.8, 6.4), (1.6, 7.7))):
        W.cyl(f"plate{i}", 0.7, 0.08, (x, y, 3.6), cast.mat_plastic((244, 244, 240), rough=0.2), 24)
    cam = W.camera((-3, -12, 6.6), (0, 7, 4.4), lens=30, fstop=4.0)
    W.freeze_static([f[0]["root"] for f in fam])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        for i, (r, who, x, y, yaw, g) in enumerate(fam):
            anim.place(r, x, y, yaw)
            anim.sit_pose(r, 1.95, t)
            r["arm_l"].rotation_euler = (-1.1, 0, 0.05)
            r["arm_r"].rotation_euler = (-1.0, 0, -0.05)
            r["head"].rotation_euler = (0.2, 0, 0.25 * math.sin(t * 0.4 + i * 2))
            if (t + i * 1.3) % 3.0 < 1.4:
                anim.talk(r, t + i, 0.35)
            set_glow(g, 6.0 + 8.0 * (0.5 + 0.5 * math.sin(t * 7.0 + i)))
            expr_at(r, who, t, [(0, dict(mouth="smile", brows="soft"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(-3, 3, k), lerp(-12, -11, k), lerp(6.6, 6.4, k)), (0, 7, 4.4))
    return update


def shot_off(total):
    """He stops in the street, presses the earpiece; its light dies. For the first time: silence. He looks around."""
    city_block()
    ym = cast.build("YOUNG_MAN", expr=dict(mouth="neutral", brows="neutral"))
    glow = (earpiece("ear", ym))
    car = W.car("car", (170, 40, 44))
    cam = W.camera((4, -12, 5.6), (0, 6, 5.4), lens=30, fstop=4.0)
    W.freeze_static([ym["root"], car])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        moving = anim.walk_path(ym, [(-0.6, 9), (-0.6, 4)], 1.6, t, face_end=yaw_to(0, -1))
        tp = max(3.4, 0.2 * total)
        press = smooth((t - tp) / 0.5) * (1 - smooth((t - tp - 1.2) / 0.5))
        if not moving:
            ym["arm_l"].rotation_euler = (lerp(0, -2.5, press), 0, lerp(0, -0.6, press))
        off = smooth((t - tp - 0.5) / 0.3)
        set_glow(glow, lerp(10.0, 0.0, off))
        look = smooth((u - 0.45) / 0.2)
        ym["head"].rotation_euler = (lerp(0, -0.12, look), 0, 0.6 * math.sin((u - 0.45) * 7.0) * look)
        expr_at(ym, "YOUNG_MAN", t, [(0, dict(mouth="neutral", brows="neutral")), (0.36 * total, dict(mouth="open", brows="raised")),
                                     (0.8 * total, dict(mouth="smile", brows="soft"))], st)
        car.location = (lerp(-90, 90, smooth((u - 0.4) / 0.5)), 36, 0)
        k = smooth(u)
        W.aim(cam, (lerp(4, 2, k), lerp(-12, -9, k), lerp(5.6, 5.4, k)), (lerp(0, -0.6, k), lerp(6, 4, k), 5.3))
    return update


def _cafe_two(ym_expr, pa_expr):
    cafe()
    ym = cast.build("YOUNG_MAN", expr=ym_expr)
    pa = cast.build("PAINTER", expr=pa_expr)
    earpiece("ear", ym, on=False)
    return ym, pa


def _seat(ym, pa, t, lean_back=0.0):
    anim.place(ym, -3.4, 8.4, yaw_to(1, -0.35))
    anim.sit_pose(ym, 1.95, t)
    anim.place(pa, 3.4, 8.4, yaw_to(-1, -0.35))
    anim.sit_pose(pa, 1.95, t, lean=-lean_back)
    for r in (ym, pa):
        r["arm_l"].rotation_euler = (-1.1, 0, 0.05)
        r["arm_r"].rotation_euler = (-1.1, 0, -0.05)


def shot_cafe(total):
    """He sits down across from a stranger and, nervously, says hello."""
    ym, pa = _cafe_two(dict(mouth="neutral", brows="raised"), dict(mouth="neutral", brows="neutral"))
    cam = W.camera((-9, -6, 6.4), (0, 8, 4.6), lens=30, fstop=3.5)
    W.freeze_static([ym["root"], pa["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        _seat(ym, pa, t)
        ym["head"].rotation_euler = (0.1, 0, 0.0)
        ym["arm_r"].rotation_euler = (-1.1, 0, -0.05 + 0.15 * math.sin(t * 2.0))
        say(ym, t, 0.45 * total, 0.85 * total, 0.5)
        pa["head"].rotation_euler = (lerp(0.3, 0.0, smooth((u - 0.4) / 0.15)), 0, 0)
        expr_at(pa, "PAINTER", t, [(0, dict(mouth="neutral", brows="neutral")), (0.55 * total, dict(mouth="smile", brows="raised"))], st)
        expr_at(ym, "YOUNG_MAN", t, [(0, dict(mouth="neutral", brows="raised"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(-9, -5, k), lerp(-6, -6.5, k), lerp(6.4, 6.0, k)), (lerp(0, 0.6, k), 8, 4.6))
    return update


def shot_argue(total):
    """She misreads him; they argue - hands up, frowns - then both burst out laughing."""
    ym, pa = _cafe_two(dict(mouth="frown", brows="angry"), dict(mouth="frown", brows="angry"))
    cam = W.camera((0, -9, 6.0), (0, 8, 4.6), lens=30, fstop=3.5)
    W.freeze_static([ym["root"], pa["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        _seat(ym, pa, t)
        arg = 1 - smooth((u - 0.5) / 0.06)
        laugh = smooth((u - 0.52) / 0.06)
        pa["arm_r"].rotation_euler = (-1.4 + 0.4 * math.sin(t * 5.0) * arg, 0, -0.3 * arg)
        ym["arm_l"].rotation_euler = (-1.3 + 0.3 * math.sin(t * 4.0 + 1) * arg, 0, 0.3 * arg)
        if u < 0.5:
            say(pa, t, 0.05 * total, 0.28 * total, 0.6)
            say(ym, t, 0.28 * total, 0.48 * total, 0.6)
        b = 0.1 * abs(math.sin(t * 9.0)) * laugh
        ym["torso"].rotation_euler = (-b, 0, 0)
        pa["torso"].rotation_euler = (-b, 0, 0)
        ym["head"].rotation_euler = (-0.2 * laugh, 0, 0)
        pa["head"].rotation_euler = (-0.2 * laugh, 0, 0)
        expr_at(pa, "PAINTER", t, [(0, dict(mouth="frown", brows="angry")), (0.52 * total, dict(mouth="big_smile", brows="raised"))], st)
        expr_at(ym, "YOUNG_MAN", t, [(0, dict(mouth="frown", brows="angry")), (0.53 * total, dict(mouth="big_smile", brows="raised"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(0, -1.5, k), lerp(-9, -7.5, k), lerp(6.0, 5.8, k)), (0, 8, 4.6))
    return update


def shot_stay(total):
    """Afternoon light. She leans back with her coffee. She could leave. She stays."""
    ym, pa = _cafe_two(dict(mouth="smile", brows="soft"), dict(mouth="smile", brows="soft"))
    cam = W.camera((8, -4, 6.0), (0, 8, 4.4), lens=30, fstop=3.2)
    W.freeze_static([ym["root"], pa["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        _seat(ym, pa, t, lean_back=0.15 * smooth(u / 0.3))
        pa["arm_r"].rotation_euler = (-1.6, 0, -0.35)
        pa["head"].rotation_euler = (0.0, 0, 0.0)
        ym["head"].rotation_euler = (0.05, 0, 0.0)
        say(pa, t, 0.55 * total, 0.85 * total, 0.4)
        expr_at(pa, "PAINTER", t, [(0, dict(mouth="smile", brows="soft"))], st)
        expr_at(ym, "YOUNG_MAN", t, [(0, dict(mouth="smile", brows="soft")), (0.6 * total, dict(mouth="big_smile", brows="soft"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(8, 5, k), lerp(-4, -6, k), lerp(6.0, 5.6, k)), (lerp(0.5, 0, k), 8, 4.4))
    return update


def shot_home(total):
    """Night, his apartment. The earpiece glows on the low table again; it speaks. He looks at it from the sofa."""
    flat_night()
    ym = cast.build("YOUNG_MAN", expr=dict(mouth="neutral", brows="soft"))
    ep = W.box("ep_body", (0.3, 0.9, 0.2), (-3.2, -0.6, 1.86), cast.mat_plastic((236, 238, 242), rough=0.3), 0.05, rot=(0, 0, 0.4))
    glow = W.box("ep_glow", (0.32, 0.6, 0.08), (-3.2, -0.6, 1.98), W.mat_emit(AI_BLUE, 10.0), 0.02, rot=(0, 0, 0.4))
    own_glow_mat(glow)
    light = W.point((-3.2, -0.6, 2.6), 20, (0.5, 0.75, 1.0), 0.2)
    cam = W.camera((6, -12, 6.0), (-4, 3, 3.6), lens=30, fstop=3.5)
    bpy.context.scene.view_settings.exposure = 1.1
    W.freeze_static([ym["root"], glow, light])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(ym, -4.6, 4.4, 0.0)
        anim.sit_pose(ym, 1.9, t)
        ym["arm_l"].rotation_euler = (-0.5, 0, 0.1)
        ym["arm_r"].rotation_euler = (-0.5, 0, -0.1)
        ym["head"].rotation_euler = (0.4, 0, 0.15)
        speaking = 0.35 < u < 0.97
        p = 0.5 + 0.5 * math.sin(t * 9.0) if speaking else 0.3
        set_glow(glow, 4.0 + 12.0 * p)
        light.data.energy = 10 + 40 * p
        expr_at(ym, "YOUNG_MAN", t, [(0, dict(mouth="neutral", brows="soft"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(6, 3, k), lerp(-12, -9, k), lerp(6.0, 5.4, k)), (lerp(-4, -4, k), lerp(3, 2.4, k), lerp(3.6, 3.8, k)))
    return update


def shot_window(total):
    """He stands at the window over the city lights, answers quietly, and smiles."""
    flat_night()
    ym = cast.build("YOUNG_MAN", expr=dict(mouth="smile", brows="soft"))
    glow = W.box("ep_glow", (0.32, 0.6, 0.08), (-3.2, -0.6, 1.98), W.mat_emit(AI_BLUE, 6.0), 0.02, rot=(0, 0, 0.4))
    W.box("ep_body", (0.3, 0.9, 0.2), (-3.2, -0.6, 1.86), cast.mat_plastic((236, 238, 242), rough=0.3), 0.05, rot=(0, 0, 0.4))
    W.area((10, 4, 8), (math.radians(60), 0, math.radians(125)), 420, 6, (1.0, 0.8, 0.6))
    W.area((2, 20, 10), (math.radians(-110), 0, 0), 300, 10, (0.6, 0.7, 1.0))
    cam = W.camera((9, 6, 6.0), (2, 15, 5.4), lens=30, fstop=3.5)
    W.freeze_static([ym["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        k0 = smooth(u / 0.12)
        anim.place(ym, 2.0, 15.0, yaw_to(lerp(1, 0.7, k0), lerp(0.4, -0.7, k0)))
        anim.stand_pose(ym, t)
        ym["head"].rotation_euler = (0.0, 0, 0.0)
        say(ym, t, 0.08 * total, 0.28 * total, 0.4)
        expr_at(ym, "YOUNG_MAN", t, [(0, dict(mouth="smile", brows="soft")), (0.3 * total, dict(mouth="smile", brows="raised"))], st)
        k = smooth(u)
        W.aim(cam, (lerp(9, 10, k), lerp(6, -2, k), lerp(6.0, 8.0, k)), (lerp(2, 0, k), lerp(15, 14, k), lerp(5.4, 6.0, k)))
    return update


SHOTS = {"nursery": shot_nursery, "ear": shot_ear, "train": shot_train, "dinner": shot_dinner, "off": shot_off,
         "cafe": shot_cafe, "argue": shot_argue, "stay": shot_stay, "home": shot_home, "window": shot_window}
