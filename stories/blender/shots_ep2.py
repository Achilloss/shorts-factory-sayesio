"""Episode 2 - The Man Who Never Got Angry: same rules and look as episode 1.

  * the fixed cast (cast.py), realistic Cycles sets, Roblox-style figures
  * a few background people at most, each on its own continuous path
  * nothing passes between the camera and a face; wide / medium framing, slow camera moves
  * physics: the kicked cart tips over under gravity, the fruit is thrown, bounces and rolls to rest
    (one deterministic simulation shared by every park shot, so the fruit lies in the same place
    in every shot); the orange the girl picks up travels with her hand
"""
import math
import os
import random

import bpy
from PIL import Image, ImageDraw

import anim
import cast
import world as W
from anim import lerp, smooth, yaw_to
from shots_ep1 import chair, expr_at, say

# flashbacks get a warm, slightly faded film look (applied by render_shot after upscaling)
GRADE = {
    "f1": "colorbalance=rs=0.06:gs=0.02:bs=-0.08:rm=0.05:bm=-0.05,eq=saturation=0.78:contrast=0.96,vignette=PI/4.5",
    "f2": "colorbalance=rs=0.05:gs=0.02:bs=-0.06:rm=0.04:bm=-0.04,eq=saturation=0.8:contrast=0.96,vignette=PI/4.5",
    "f3": "colorbalance=rs=0.03:bs=-0.03,eq=saturation=0.85,vignette=PI/4.5",
}

G = 29.7  # gravity in scene units (1 unit ~ 0.33 m)

# --------------------------------------------------------------- park layout
PATH_Y = (-5.0, 5.0)          # main path along X
DAD_STOP = (-6.0, 1.2)        # where the father stops when the cart goes over
GIRL_OFF = -4.33              # girl walks on his right side, holding his hand
CART = (7.0, 7.5)             # cart centre (north edge of the path, on the grass)
CART_PIVOT_Y = CART[1] - 1.3  # south bottom edge: the cart tips over it, toward the path
KICK = 0.72                   # fraction of p1 when the kick lands
BULLY_KICK_POS = (7.4, 11.0)
BULLY_POS = (9.6, 11.5)       # where he stands, fuming, after the kick
VENDOR_POS = (2.0, 7.6)       # beside the cart before the kick
VENDOR_BACK = (0.5, 9.4)      # where he staggers back to
VENDOR_KNEEL = (13.4, 0.6)    # gathering fruit from p3 on (east of the girl, clear of every face)
GIRL_TALK = (-1.6, -1.6)      # where she stands to talk to her father
VKYAW = yaw_to(-0.3, -1)
WATCHERS = [("PASSER_1", (-13.0, 13.0)), ("PASSER_3", (15.5, 2.5))]


# ----------------------------------------------------------------- fruit sim
def _fruit_specs():
    rnd = random.Random(11)
    specs = []
    for i in range(16):
        kind = rnd.choice(["orange", "orange", "apple_r", "apple_g"])
        r = 0.34 if kind == "orange" else 0.3
        lx = -1.9 + (i % 8) * 0.54 + rnd.uniform(-0.05, 0.05)
        ly = 0.55 + (i // 8) * 0.62 + 0.62
        lz = 3.35 + r + (0.18 if i % 3 == 0 else 0.0)
        v = (rnd.uniform(-4.5, 4.5), rnd.uniform(-13.0, -8.0), rnd.uniform(1.5, 5.0))
        delay = rnd.uniform(0.0, 0.12)
        specs.append(dict(kind=kind, r=r, local=(lx, ly, lz), v=v, delay=delay))
    return specs


SPECS = _fruit_specs()
_SIM = {}


def _simulate(i):
    """Ballistic flight, bounces with restitution, then rolling friction to rest. Returns a list of
    (x, y, z, spin) sampled every 1/240 s from the moment the fruit leaves the cart."""
    if i in _SIM:
        return _SIM[i]
    sp = SPECS[i]
    x = CART[0] + sp["local"][0]
    y = CART_PIVOT_Y + sp["local"][1]
    z = sp["local"][2]
    vx, vy, vz = sp["v"]
    r = sp["r"]
    dt = 1 / 240
    out = []
    spin = 0.0
    for _ in range(240 * 6):
        vz -= G * dt
        x += vx * dt; y += vy * dt; z += vz * dt
        if z <= r:
            z = r
            if abs(vz) > 1.2:
                vz = -vz * 0.32
                vx *= 0.82; vy *= 0.82
            else:
                vz = 0.0
                sp_ = math.hypot(vx, vy)
                if sp_ > 0:
                    k = max(0.0, sp_ - 7.0 * dt) / sp_
                    vx *= k; vy *= k
        spin += math.hypot(vx, vy) * dt / r
        out.append((x, y, z, spin))
    _SIM[i] = out
    return out


def fruit_at(i, tau):
    """Position of fruit i, tau seconds after the kick (negative = still on the cart)."""
    sp = SPECS[i]
    tt = tau - sp["delay"]
    if tt <= 0:
        return (CART[0] + sp["local"][0], CART_PIVOT_Y + sp["local"][1], sp["local"][2]), 0.0
    tr = _simulate(i)
    k = min(len(tr) - 1, int(tt * 240))
    x, y, z, s = tr[k]
    return (x, y, z), s


def fruit_rest(i):
    (x, y, z), s = fruit_at(i, 99.0)
    return (x, y, z), s


def picked_fruit():
    """The orange the girl picks up: the one resting nearest to the path's middle on her side."""
    best, bd = None, 1e9
    for i, sp in enumerate(SPECS):
        if sp["kind"] != "orange":
            continue
        (x, y, z), _ = fruit_rest(i)
        d = math.dist((x, y), (2.0, -1.5))
        if d < bd:
            best, bd = i, d
    return best


def cart_angle(tau):
    """Tip angle of the cart: still before the kick, falls over under gravity, a small settle."""
    t = tau - 0.04
    if t <= 0:
        return 0.0
    tf = 0.55
    if t < tf:
        return (math.pi / 2) * (t / tf) ** 2
    s = t - tf
    return math.pi / 2 - 0.07 * math.exp(-s * 7) * abs(math.sin(s * 16))


# ---------------------------------------------------------------- set pieces
def fruit_objects():
    mats = {"orange": cast.mat_plastic((236, 130, 30), rough=0.55, coat=0.15),
            "apple_r": cast.mat_plastic((182, 30, 36), rough=0.35, coat=0.4),
            "apple_g": cast.mat_plastic((140, 186, 60), rough=0.35, coat=0.4)}
    stem = W.mat_bark()
    objs = []
    for i, sp in enumerate(SPECS):
        o = W.sphere(f"fruit{i}", sp["r"], (0, 0, -50), mats[sp["kind"]], 2)
        W.cyl(f"fruit{i}_st", 0.04, 0.16, (0, 0, sp["r"] + 0.04), stem, 6, parent=o)
        objs.append(o)
    return objs


def place_fruit(objs, tau, skip=None):
    for i, o in enumerate(objs):
        if i == skip:
            continue
        p, s = fruit_at(i, tau)
        o.location = p
        o.rotation_euler = (s * 0.7, s * 0.4, 0)


def fruit_cart():
    """A wooden market stall on four legs with two fruit crates. Root = tipping edge (ground)."""
    root = bpy.data.objects.new("cart", None)
    bpy.context.scene.collection.objects.link(root)
    root.location = (CART[0], CART_PIVOT_Y, 0)
    wood = W.mat_wood((150, 104, 64), planks=True)
    dark = W.mat_wood((96, 64, 40), planks=False)
    W.box("cart_body", (5.2, 2.6, 1.5), (0, 1.3, 2.4), wood, 0.06, parent=root)
    W.box("cart_top", (5.4, 2.8, 0.2), (0, 1.3, 3.25), dark, 0.03, parent=root)
    for lx in (-2.35, 2.35):
        for ly in (0.2, 2.4):
            W.box(f"cart_leg{lx}{ly}", (0.3, 0.3, 1.65), (lx, ly, 0.82), dark, 0.03, parent=root)
    W.cyl("cart_wheel_l", 0.8, 0.25, (-2.75, 1.3, 0.9), dark, 20, rot=(0, math.pi / 2, 0), parent=root)
    W.cyl("cart_wheel_r", 0.8, 0.25, (2.75, 1.3, 0.9), dark, 20, rot=(0, math.pi / 2, 0), parent=root)
    # low crate rims that held the fruit
    for cy in (1.17, 1.79):
        W.box(f"crate_f{cy}", (4.8, 0.08, 0.35), (0, cy - 0.31, 3.5), dark, 0.0, parent=root)
    W.box("crate_b", (4.8, 0.08, 0.35), (0, 2.12, 3.5), dark, 0.0, parent=root)
    # small hand-painted sign on the front
    W.box("cart_sign", (2.4, 0.1, 0.8), (0, -0.02, 2.4), W.mat_plaster((236, 228, 200)), 0.02, parent=root)
    return root


def park_set(sun_elev=34, sun_rot=230, cart=True, golden=False):
    if golden:
        W.sky(sun_elev, sun_rot, strength=0.8, sun=True, sun_energy=4.2, sun_angle=1.2, sun_color=(1.0, 0.66, 0.38),
              air=1.6, dust=3.0)
        bpy.context.scene.view_settings.exposure = -0.2
    else:
        W.sky(sun_elev, sun_rot, strength=0.7, sun=True, sun_energy=4.6, sun_angle=1.5)
        bpy.context.scene.view_settings.exposure = -0.45
    W.box("lawn", (400, 300, 1.0), (0, 100, -0.5), W.mat_grass())
    W.box("path", (400, PATH_Y[1] - PATH_Y[0], 0.2), (0, (PATH_Y[0] + PATH_Y[1]) / 2, 0.02),
          W.mat_paving((178, 172, 160), 0.7))
    for sx in (-1, 1):
        y = PATH_Y[1] if sx > 0 else PATH_Y[0]
        W.box(f"path_edge{sx}", (400, 0.35, 0.3), (0, y + sx * 0.17, 0.05), W.mat_plaster((150, 146, 138)))
    W.box("path2", (400, 5.0, 0.2), (0, 34, 0.02), W.mat_paving((176, 170, 158), 0.7))
    for i, (x, y, h, r) in enumerate([(-30, 26, 24, 9), (22, 24, 26, 9), (48, 40, 22, 8), (-58, 62, 30, 11),
                                      (66, 78, 30, 11), (-8, 70, 32, 12), (-90, 30, 26, 10), (-120, 52, 28, 10)]):
        W.tree(x, y, h=h, r=r, seed=40 + i, col=(64 + i * 3, 106, 42))
    W.bench(-21, 9.5, 0.0, "bench1")
    W.bench(-60, 9.5, 0.0, "bench2")
    W.street_lamp(-34, 7.5, h=13, d=(0, -1))
    W.street_lamp(30, 7.5, h=13, d=(0, -1))
    W.box("bin", (1.6, 1.6, 3.0), (-15.0, 8.6, 1.5), W.mat_metal((40, 60, 46), 0.5), 0.1)
    W.box("hedge", (400, 6, 5), (0, 120, 2.5), W.mat_leaves((50, 86, 36)))
    W.box("hedge2", (60, 4, 3.6), (40, 54, 1.8), W.mat_leaves((56, 92, 40)))
    return fruit_cart() if cart else None


# ------------------------------------------------------------------ poses
def hold_hands(dad, girl):
    dad["arm_r"].rotation_euler = (0.0, 0.35, 0)
    girl["arm_l"].rotation_euler = (0.0, -1.14, 0)


def kneel_pose(rig, t, reach=0.0):
    sc = rig["scale"]
    rig["leg_l"].rotation_euler = (1.48, 0, 0)
    rig["leg_r"].rotation_euler = (1.48, 0, 0)
    rig["hip"].location = (0, 0, 0.62 * sc + 0.006 * math.sin(t * 1.7))
    rig["torso"].rotation_euler = (lerp(0.18, 0.42, reach), 0, 0)
    rig["arm_l"].rotation_euler = (-0.5, 0, 0.1)
    rig["arm_r"].rotation_euler = (lerp(-0.4, -1.15, reach), 0, -0.05)
    rig["head"].rotation_euler = (0.35, 0, 0)


def kick_pose(rig, k):
    """k: 0..1 through a kick (wind-up, strike, recover) with the right leg."""
    if k < 0.45:
        a = lerp(0.0, 0.7, smooth(k / 0.45))
    elif k < 0.6:
        a = lerp(0.7, -1.15, (k - 0.45) / 0.15)
    else:
        a = lerp(-1.15, 0.0, smooth((k - 0.6) / 0.4))
    rig["leg_r"].rotation_euler = (a, 0, 0)
    rig["leg_l"].rotation_euler = (0, 0, 0)
    rig["torso"].rotation_euler = (-0.1 * max(0, -a), 0, 0)
    rig["arm_l"].rotation_euler = (0.3 * a, 0, 0.35)
    rig["arm_r"].rotation_euler = (-0.3 * a, 0, -0.35)


def angry_stand(rig, t):
    anim.stand_pose(rig, t)
    rig["arm_l"].rotation_euler = (-0.15, 0, 0.28)
    rig["arm_r"].rotation_euler = (-0.15, 0, -0.28)


def place_watchers(ws, t, step=0.0):
    """Two passers-by who stopped to watch. step 0..1 makes them take a few steps toward the bully."""
    for (who, (x, y)), rig in zip(WATCHERS, ws):
        tx, ty = BULLY_POS
        d = math.dist((x, y), (tx, ty))
        k = 2.6 * smooth(step)
        px, py = x + (tx - x) / d * k, y + (ty - y) / d * k
        moving = 0.02 < step < 0.98
        anim.place(rig, px, py, yaw_to(tx - x, ty - y))
        if moving:
            anim.walk_pose(rig, k)
        else:
            anim.stand_pose(rig, t)


def build_park_cast(dad_expr=None, girl_expr=None, vendor_expr=None, bully_expr=None):
    dad = cast.build("DAD", expr=dad_expr or dict(mouth="smile", brows="soft"))
    girl = cast.build("GIRL", expr=girl_expr or dict(mouth="smile", brows="raised"))
    vendor = cast.build("VENDOR", expr=vendor_expr or dict(mouth="neutral", brows="soft"))
    bully = cast.build("BULLY", expr=bully_expr or dict(mouth="frown", brows="angry"))
    ws = [cast.build(who, expr=dict(mouth="flat", brows="sad")) for who, _ in WATCHERS]
    return dad, girl, vendor, bully, ws


def after_kick_static(cart, objs, picked=None):
    cart.rotation_euler = (math.pi / 2, 0, 0)
    place_fruit(objs, 99.0, skip=picked)


def girl_hand_pos(girl):
    return anim.hand_world(girl, "arm_r")


# ------------------------------------------------------------------- shots
def shot_h1(total):
    """Hook: a quiet morning in the park. He sits alone on a bench, calm. A sparrow lands beside him."""
    park_set(sun_elev=22, sun_rot=210, cart=False)
    dad = cast.build("DAD", expr=dict(mouth="smile", brows="soft"))
    walker = cast.build("PASSER_2", expr=dict(mouth="neutral"))
    bird, wl, wr = W.bird("bird", (110, 84, 60))
    cam = W.camera((-21, -14, 5.5), (-21, 9, 4.6), lens=34, fstop=4.5)
    W.freeze_static([dad["root"], walker["root"], bird])
    land = (-17.6, 10.6, 3.85)

    def update(t):
        u = t / max(total, 0.1)
        anim.place(dad, -22.6, 9.3, 0.0)
        anim.sit_pose(dad, 2.3, t)
        dad["arm_l"].rotation_euler = (-0.35, 0, 0.05)
        dad["arm_r"].rotation_euler = (-0.35, 0, -0.05)
        dad["head"].rotation_euler = (0.02 * math.sin(t * 0.5), 0, 0.05 + 0.04 * math.sin(t * 0.3))
        # the bird glides down from the right and lands on the backrest, then hops once
        tl = 0.42 * total
        if t < tl:
            k = t / tl
            start = (26.0, 30.0, 20.0)
            bird.location = (lerp(start[0], land[0], k), lerp(start[1], land[1], k),
                             lerp(start[2], land[2], 1 - (1 - k) ** 2))
            bird.rotation_euler = (0, 0, math.atan2(land[1] - start[1], land[0] - start[0]))
            f = math.sin(t * 16) * (0.8 if k < 0.7 else 0.4)
            wl.rotation_euler = (f, 0, 0); wr.rotation_euler = (-f, 0, 0)
        else:
            s = t - tl
            hop = max(0.0, math.sin(min(1.0, max(0.0, (s - 1.2) / 0.35)) * math.pi)) * 0.4
            bird.location = (land[0] - 0.5 * smooth((s - 1.2) / 0.35), land[1], land[2] + hop)
            bird.rotation_euler = (0, 0, math.pi + 0.3 * math.sin(s * 0.8))
            wl.rotation_euler = (0.9, 0, 0); wr.rotation_euler = (-0.9, 0, 0)
        bird.scale = (1.3, 1.3, 1.3)
        dad["head"].rotation_euler = (0.02, 0, lerp(0.05, -0.35, smooth((t - tl - 0.3) / 1.2)))
        anim.walk_path(walker, [(70, 34), (-120, 34)], 3.4, t, 0.0)
        W.aim(cam, (lerp(-22.5, -20.5, u), lerp(-15, -10.5, smooth(u)), lerp(5.8, 5.2, u)), (-20.6, 9.5, 4.8))
    return update


def shot_f1(total):
    """Flashback, about 1987: a schoolyard. Two kids laugh and walk off; the boy smiles at his broken toy."""
    W.sky(16, 250, strength=0.8, sun=True, sun_energy=4.0, sun_angle=1.5, sun_color=(1.0, 0.78, 0.55), air=1.5, dust=2.5)
    bpy.context.scene.view_settings.exposure = -0.35
    W.box("yard", (300, 300, 1.0), (0, 100, -0.5), W.mat_paving((170, 160, 148), 1.2))
    for i in range(-4, 5):
        W.box(f"court{i}", (0.3, 30, 0.04), (i * 7.0, 20, 0.02), W.mat_plaster((236, 230, 214)))
    W.building(-60, 60, 40, 30, 3, W.mat_brick((150, 80, 60)), seed=77, floor_h=10, win_w=3.4, gap=2.4)
    W.box("fence", (120, 0.3, 6), (0, 36, 3), W.mat_metal((60, 66, 60), 0.5))
    W.tree(-24, 26, h=22, r=8, seed=71)
    W.tree(26, 30, h=20, r=7, seed=72)
    W.bench(-14, 16, 0.0, "yb")
    # the broken wooden train: engine body, loose cab, a wheel that came off, a snapped wagon
    red = cast.mat_plastic((196, 52, 44), rough=0.5, coat=0.1)
    blue = cast.mat_plastic((54, 96, 170), rough=0.5, coat=0.1)
    wood = W.mat_wood((196, 160, 110), planks=False)
    W.box("toy_engine", (1.6, 0.9, 0.8), (-0.4, -2.6, 0.4), red, 0.06, rot=(0, 0, 0.3))
    W.cyl("toy_chim", 0.22, 0.6, (-0.8, -2.75, 1.05), wood, 12)
    W.box("toy_cab", (0.9, 0.9, 0.9), (1.5, -2.2, 0.45), red, 0.06, rot=(0.0, 1.57, 0.7))
    W.cyl("toy_wheel1", 0.32, 0.18, (0.6, -3.5, 0.09), wood, 16)
    W.cyl("toy_wheel2", 0.32, 0.18, (-1.6, -3.0, 0.32), wood, 16, rot=(1.57, 0, 0.4))
    W.box("toy_wagon_a", (0.9, 0.8, 0.6), (2.3, -3.4, 0.3), blue, 0.05, rot=(0, 0, -0.4))
    W.box("toy_wagon_b", (0.8, 0.8, 0.6), (3.0, -2.5, 0.3), blue, 0.05, rot=(0, 0.3, 0.9))
    kid = cast.build("DAD_KID", expr=dict(mouth="frown", brows="sad"))
    a = cast.build("KID_A", expr=dict(mouth="big_smile", brows="raised"))
    b = cast.build("KID_B", expr=dict(mouth="big_smile"))
    cam = W.camera((1.5, -16, 4.0), (0.8, 0, 2.2), lens=32, fstop=4.0)
    W.freeze_static([kid["root"], a["root"], b["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(kid, 0.4, -0.2, 0.0)
        anim.sit_pose(kid, 0.0, t)
        kid["arm_l"].rotation_euler = (-0.75, 0, 0.1)
        kid["arm_r"].rotation_euler = (-0.75, 0, -0.1)
        kid["head"].rotation_euler = (lerp(0.38, 0.12, smooth((u - 0.6) / 0.2)), 0, 0)
        expr_at(kid, "DAD_KID", t, [(0, dict(mouth="frown", brows="sad")),
                                    (0.62 * total, dict(mouth="smile", brows="soft"))], st)
        # the two kids laugh at him, then turn and walk off toward the school, out of frame
        t0 = 0.3 * total
        for rig, start, end, ph in ((a, (3.6, 3.6), (26, 60), 0.0), (b, (5.6, 2.0), (34, 56), 0.7)):
            moving = anim.walk_path(rig, [start, end], 3.6, t, t0 + ph * 0.6)
            if t < t0 + ph * 0.6:
                anim.place(rig, start[0], start[1], yaw_to(0.4 - start[0], -0.2 - start[1]))
                anim.stand_pose(rig, t)
                anim.talk(rig, t * 1.6 + ph, 1.6)
                rig["arm_r"].rotation_euler = (-0.6 - 0.25 * math.sin(t * 7 + ph), 0, -0.1)
            elif moving:
                rig["head"].rotation_euler = (0, 0, 0.2 * math.sin(t * 3 + ph))
        W.aim(cam, (lerp(1.8, 0.8, u), lerp(-17, -13.5, smooth(u)), lerp(4.2, 3.6, u)), (0.8, 0.0, lerp(2.6, 2.2, u)))
    return update


def shot_f2(total):
    """Flashback, about 1997: outside the school gate. His two best friends walk away together."""
    W.sky(30, 120, strength=0.6, sun=True, sun_energy=2.4, sun_angle=6.0, sun_color=(0.98, 0.9, 0.82), air=1.2, dust=3.0)
    bpy.context.scene.view_settings.exposure = -0.3
    W.box("road", (400, 20, 1.0), (0, -22, -1.0), W.mat_asphalt())
    W.box("walk", (400, 14, 1.0), (0, -5, -0.5), W.mat_paving())
    W.box("kerb", (400, 0.9, 1.0), (0, -12, -0.45), W.mat_plaster((170, 168, 162)))
    W.box("yard", (400, 200, 1.0), (0, 100, -0.55), W.mat_paving((160, 156, 150), 1.0))
    brick = W.mat_brick((140, 70, 54))
    W.box("wall_l", (60, 1.6, 7.0), (-38, 2.8, 3.5), brick)
    W.box("wall_r", (60, 1.6, 7.0), (38, 2.8, 3.5), brick)
    for x in (-8.0, 8.0):
        W.box(f"pillar{x}", (2.4, 2.4, 10), (x, 2.8, 5), brick, 0.05)
        W.box(f"pcap{x}", (3.0, 3.0, 0.6), (x, 2.8, 10.3), W.mat_plaster((190, 186, 176)), 0.05)
    iron = W.mat_metal((24, 26, 28), 0.5)
    for i in range(-6, 7):
        W.cyl(f"bar{i}", 0.12, 8.0, (i * 1.0 + (0.5 if i < 0 else -0.5) * 0 + 0.0, 6.5 + abs(i) * 0.0, 4.0), iron, 8)
    W.box("gate_rail1", (13.0, 0.25, 0.3), (0, 6.5, 1.4), iron)
    W.box("gate_rail2", (13.0, 0.25, 0.3), (0, 6.5, 7.2), iron)
    W.building(-50, 50, 46, 30, 4, W.mat_brick((160, 92, 66)), seed=91, floor_h=10, win_w=3.6, gap=2.6)
    W.box("school_sign", (16, 0.4, 2.2), (0, 45.6, 33.5), W.mat_plaster((232, 226, 210)))
    W.tree(-24, 20, h=24, r=8, seed=93)
    W.tree(28, 24, h=22, r=8, seed=94)
    W.street_lamp(-22, -10.5, h=14, d=(0, -1))
    me = cast.build("DAD_YOUNG", expr=dict(mouth="flat", brows="sad"))
    fa = cast.build("EXFRIEND_A", expr=dict(mouth="smile"))
    fb = cast.build("EXFRIEND_B", expr=dict(mouth="smile"))
    cam = W.camera((4, -24, 5.6), (1, 0, 4.4), lens=30, fstop=5.6)
    W.freeze_static([me["root"], fa["root"], fb["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(me, 2.6, -2.0, yaw_to(-0.5, -1))
        anim.stand_pose(me, t)
        # watches them go; nods slowly when he forgives them
        nod = 0.0
        if u > 0.62:
            nod = 0.18 * math.sin(min(1.0, (u - 0.62) / 0.16) * math.pi)
        me["head"].rotation_euler = (0.06 + nod, 0, lerp(-0.2, -0.55, smooth(u / 0.5)))
        expr_at(me, "DAD_YOUNG", t, [(0, dict(mouth="flat", brows="sad")),
                                     (0.66 * total, dict(mouth="smile", brows="soft"))], st)
        # the two friends, side by side, walk away down the sidewalk to the left, laughing together
        anim.walk_path(fa, [(-0.5, -3.5), (-120, -3.5)], 2.3, t, 0.12 * total)
        anim.walk_path(fb, [(-0.5, -7.6), (-120, -7.6)], 2.3, t, 0.12 * total)
        if t < 0.12 * total:
            for r in (fa, fb):
                r["root"].rotation_euler = (0, 0, yaw_to(1, 0.3))
        fa["head"].rotation_euler = (0, 0, -0.5 if 0.25 < u < 0.4 else 0.25)
        fb["head"].rotation_euler = (0, 0, -0.25)
        W.aim(cam, (lerp(5.0, 1.0, u), lerp(-25, -22, smooth(u)), 5.6), (lerp(1.0, -3.0, smooth(u)), -1.5, 4.4))
    return update


def monitor_png():
    p = os.path.join(cast.TEX_DIR, "monitor_sheet.png")
    if os.path.exists(p):
        return p
    im = Image.new("RGB", (480, 300), (226, 234, 244))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 480, 26], fill=(40, 90, 160))
    for r in range(1, 14):
        d.line([(0, 26 + r * 20), (480, 26 + r * 20)], fill=(180, 190, 204), width=1)
    for c in range(1, 6):
        d.line([(c * 80, 26), (c * 80, 300)], fill=(180, 190, 204), width=1)
    rnd = random.Random(3)
    for r in range(13):
        for c in range(6):
            w = rnd.randint(20, 60)
            d.rectangle([c * 80 + 8, 32 + r * 20, c * 80 + 8 + w, 40 + r * 20], fill=(90, 96, 110))
    im.save(p)
    return p


def folders(name, x, y, z, n, rot=0.0, parent=None):
    cols = [(220, 200, 140), (210, 190, 130), (200, 186, 150), (230, 210, 160)]
    objs = []
    for i in range(n):
        o = W.box(f"{name}{i}", (2.2, 1.6, 0.18), (x + 0.04 * math.sin(i * 2.1), y + 0.05 * math.cos(i * 1.7),
                                                   z + 0.09 + i * 0.19),
                  cast.mat_plastic(cols[i % 4], rough=0.7, coat=0), 0.01, rot=(0, 0, rot + 0.05 * math.sin(i * 3.3)),
                  parent=parent)
        objs.append(o)
    return objs


def shot_f3(total):
    """Late night at the office: everyone has gone home. His boss drops another stack of files on his desk."""
    W.sky(0, 0, strength=0.5, sun=False, night=True, stars=False)
    bpy.context.scene.view_settings.exposure = 0.9
    W.box("floor", (60, 50, 1.0), (0, -6, -0.5), W.mat_fabric_soft((84, 88, 96)))
    wallm = W.mat_plaster((200, 204, 208))
    W.box("wall_l", (1.0, 46, 11), (-26, -6, 5.5), wallm)
    W.box("wall_r", (1.0, 46, 11), (26, -6, 5.5), wallm)
    W.box("ceiling", (60, 50, 1.0), (0, -6, 11.5), W.mat_plaster((210, 210, 210)))
    mul = W.mat_metal((40, 42, 46), 0.4)
    W.box("sill", (52, 1.2, 1.2), (0, 16, 0.6), mul)
    W.box("head", (52, 1.2, 1.0), (0, 16, 10.5), mul)
    for x in range(-24, 25, 8):
        W.box(f"mul{x}", (0.4, 1.0, 11), (x, 16, 5.5), mul)
    rnd = random.Random(8)
    for i in range(9):
        x = -110 + i * 28 + rnd.uniform(-4, 4)
        h = rnd.uniform(60, 150)
        W.building(x, x + 22, 80 + rnd.uniform(0, 60), 30, int(h // 10), W.mat_plaster((90, 96, 108)), night=True,
                   seed=300 + i, floor_h=10, win_w=2.4, gap=1.6, lit_ratio=0.3)
    W.box("outside_ground", (400, 300, 1.0), (0, 170, -30), W.mat_asphalt())
    # his desk (centre), two empty desks behind with chairs tucked in
    desk = cast.mat_plastic((214, 208, 196), rough=0.4, coat=0.1)
    W.box("desk", (9.0, 4.4, 0.3), (0, 1.6, 3.4), desk, 0.04)
    W.box("desk_side_l", (0.3, 4.2, 3.3), (-4.3, 1.6, 1.65), desk, 0.02)
    W.box("desk_side_r", (0.3, 4.2, 3.3), (4.3, 1.6, 1.65), desk, 0.02)
    W.box("desk_modesty", (8.4, 0.2, 2.0), (0, 0.0, 2.2), desk, 0.02)
    for i, x in enumerate((-12, 12)):
        W.box(f"desk_b{i}", (8.0, 4.0, 0.3), (x, 10.5, 3.4), desk, 0.04)
        W.box(f"desk_b{i}_s", (7.6, 0.2, 2.4), (x, 12.3, 2.0), desk, 0.02)
        chair(x, 7.4, math.pi, f"chair_b{i}")
    # monitor (left of him so his face stays clear), keyboard, desk lamp, mug, file stacks
    W.box("mon_stand", (0.4, 0.4, 1.4), (-2.6, 2.6, 4.25), W.mat_metal((40, 40, 44)), 0.03)
    W.box("mon", (3.6, 0.25, 2.2), (-2.6, 2.4, 5.8), W.mat_metal((24, 24, 26)), 0.05, rot=(0, 0, 0.35))
    scr = W.plane("mon_scr", 3.3, 1.95, (-2.6 + 0.13 * math.sin(0.35) * -1, 2.27 - 0.0, 5.8),
                  cast.mat_decal(monitor_png()), rot=(math.pi / 2, 0, 0.35))
    m = scr.data.materials[0]
    nt = m.node_tree
    nt.links.new(nt.nodes["Image Texture"].outputs["Color"], nt.nodes["Principled BSDF"].inputs["Emission Color"])
    nt.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.0
    W.box("keyboard", (2.4, 0.9, 0.12), (0.2, 0.9, 3.62), W.mat_metal((60, 60, 64)), 0.02)
    W.cyl("lamp_base", 0.5, 0.15, (3.4, 2.6, 3.62), W.mat_metal((30, 30, 32)), 16)
    W.cyl("lamp_arm", 0.08, 2.6, (3.4, 2.6, 4.9), W.mat_metal((30, 30, 32)), 8)
    W.cyl("lamp_head", 0.55, 0.5, (3.0, 2.2, 6.1), W.mat_metal((30, 30, 32)), 16, rot=(0.5, 0, 0.6))
    W.spot((3.0, 2.1, 5.8), (math.radians(20), 0, math.radians(40)), 600, (1.0, 0.8, 0.55), 90, 0.8, 0.4)
    W.point((-2.6, 1.0, 5.8), 40, (0.7, 0.82, 1.0), 1.2)
    folders("stack_a", -3.4, 0.5, 3.55, 4, 0.1)
    folders("stack_b", 3.4, 0.9, 3.55, 3, -0.15)
    W.cyl("mug", 0.42, 0.95, (2.2, 2.9, 4.02), cast.mat_plastic((200, 60, 50), rough=0.2, coat=0.6), 24)
    # one ceiling light still on, far side; a soft fill so faces read
    W.box("panel", (6, 3, 0.1), (14, 4, 10.95), W.mat_emit((255, 250, 240), 4.0))
    W.area((14, 4, 10.6), (0, 0, 0), 900, 6, (1.0, 0.97, 0.92))
    W.area((-6, -22, 8), (math.radians(78), 0, math.radians(-15)), 1600, 12, (0.85, 0.9, 1.0))
    W.area((10, -10, 9), (math.radians(60), 0, math.radians(40)), 700, 8, (1.0, 0.85, 0.65))
    chair(0, 4.6, math.pi, "his_chair")
    dad = cast.build("DAD", expr=dict(mouth="smile", brows="soft"))
    boss = cast.build("MANAGER", expr=dict(mouth="flat", brows="neutral"))
    stack = bpy.data.objects.new("new_stack", None)
    bpy.context.scene.collection.objects.link(stack)
    folders("new", 0, 0, 0, 4, 0.0, parent=stack)
    cam = W.camera((-3, -20, 7), (0.5, 2.5, 4.6), lens=32, fstop=4.0)
    W.freeze_static([dad["root"], boss["root"], stack])
    st = {}
    t_arrive = 0.24 * total
    t_drop = t_arrive + 0.9
    rest = (3.4, 0.9, 3.55 + 3 * 0.19)

    def update(t):
        u = t / max(total, 0.1)
        anim.place(dad, 0, 4.0, 0.0)
        anim.sit_pose(dad, 1.95, t)
        typing = 0.06 * math.sin(t * 14) if t < t_arrive - 0.5 or t > t_drop + 2.0 else 0.0
        dad["arm_l"].rotation_euler = (-1.25 + typing, 0, 0.12)
        dad["arm_r"].rotation_euler = (-1.25 - typing, 0, -0.12)
        look_up = smooth((t - t_arrive + 0.6) / 0.6) * (1 - smooth((t - t_drop - 2.2) / 0.8))
        dad["head"].rotation_euler = (lerp(0.18, -0.05, look_up), 0, lerp(-0.15, -0.5, look_up))
        expr_at(dad, "DAD", t, [(0, dict(mouth="neutral", brows="neutral")),
                                (t_drop + 0.2, dict(mouth="smile", brows="soft"))], st)
        # boss walks in from the right with a stack, puts it down, walks back out
        path_in = [(22.0, -2.6), (4.2, -1.2)]
        if t < t_drop + 0.4:
            anim.walk_path(boss, path_in, 4.0, t, t_arrive - math.dist(*path_in) / 4.0,
                           face_end=yaw_to(-0.6, 1), arms=False)
            put = smooth((t - t_drop + 0.5) / 0.5)
            boss["arm_l"].rotation_euler = (lerp(-1.2, -1.0, put), 0, 0.15)
            boss["arm_r"].rotation_euler = (lerp(-1.2, -1.0, put), 0, -0.15)
        else:
            anim.walk_path(boss, [(4.2, -1.2), (40.0, -3.0)], 4.0, t, t_drop + 0.9, arms=True)
            if t < t_drop + 0.9:
                anim.place(boss, 4.2, -1.2, yaw_to(-0.6, 1))
                anim.stand_pose(boss, t)
        boss["head"].rotation_euler = (0.05, 0, 0)
        if t < t_drop:
            bpy.context.view_layer.update()
            hl = anim.hand_world(boss, "arm_l"); hr = anim.hand_world(boss, "arm_r")
            mid = (hl + hr) / 2
            stack.location = (mid.x, mid.y, mid.z - 0.1)
            stack.rotation_euler = (0, 0, boss["root"].rotation_euler.z)
            carry = tuple(stack.location)
            update.carry = carry
        else:
            k = smooth((t - t_drop) / 0.25)
            c = getattr(update, "carry", rest)
            stack.location = (lerp(c[0], rest[0], k), lerp(c[1], rest[1], k), lerp(c[2], rest[2], k))
            stack.rotation_euler = (0, 0, lerp(stack.rotation_euler.z, 0.08, k))
        W.aim(cam, (lerp(-3.4, -1.6, u), lerp(-20, -17, smooth(u)), lerp(7.4, 6.8, u)), (0.6, 2.4, 5.0))
    return update


def _park_common(dad_expr=None, girl_expr=None, vendor_expr=None, bully_expr=None, **kw):
    cart = park_set(**kw)
    objs = fruit_objects()
    dad, girl, vendor, bully, ws = build_park_cast(dad_expr, girl_expr, vendor_expr, bully_expr)
    return cart, objs, dad, girl, vendor, bully, ws


def shot_p1(total):
    """They walk along the path; a man storms up to the stall and kicks it over. The fruit flies."""
    cart, objs, dad, girl, vendor, bully, ws = _park_common(
        dad_expr=dict(mouth="smile", brows="soft"), girl_expr=dict(mouth="smile", brows="raised"),
        vendor_expr=dict(mouth="smile", brows="soft"))
    cam = W.camera((-8, -26, 6.5), (-6, 3, 4.0), lens=30, fstop=6.0)
    W.freeze_static([dad["root"], girl["root"], vendor["root"], bully["root"], cart] + [w["root"] for w in ws] + objs)
    st = {}
    tk = KICK * total
    speed = 3.2
    t_stop = tk + 0.15
    start_x = DAD_STOP[0] - speed * t_stop

    def update(t):
        u = t / max(total, 0.1)
        # father and daughter, hand in hand, until they stop dead at the kick
        x = min(DAD_STOP[0], start_x + speed * t)
        d = speed * min(t, t_stop)
        anim.place(dad, x, DAD_STOP[1], yaw_to(1, 0))
        anim.place(girl, x, DAD_STOP[1] + GIRL_OFF, yaw_to(1, 0))
        if t < t_stop:
            anim.walk_pose(dad, d, arms=True)
            anim.walk_pose(girl, d, arms=True)
        else:
            anim.stand_pose(dad, t); anim.stand_pose(girl, t)
        hold_hands(dad, girl)
        look = smooth((t - tk + 0.2) / 0.4)
        dad["head"].rotation_euler = (0, 0, lerp(0.15, -0.55, look))
        girl["head"].rotation_euler = (lerp(-0.2, -0.1, look), 0, lerp(0.5, -0.6, look))
        expr_at(dad, "DAD", t, [(0, dict(mouth="smile", brows="soft")), (tk + 0.3, dict(mouth="open", brows="raised"))], st)
        expr_at(girl, "GIRL", t, [(0, dict(mouth="smile", brows="raised")), (tk + 0.3, dict(mouth="open", brows="raised"))], st)
        # the bully walks down across the lawn, straight at the stall, and kicks it
        walk_end = tk - 0.55
        L = math.dist((7.4, 70.0), BULLY_KICK_POS)
        if t < walk_end:
            anim.walk_path(bully, [(7.4, 70.0), BULLY_KICK_POS], L / walk_end if walk_end > 0 else 5, t, 0.0)
        else:
            anim.place(bully, BULLY_KICK_POS[0], BULLY_KICK_POS[1], 0.0)
            anim.stand_pose(bully, t)
            kick_pose(bully, (t - walk_end) / 0.9)
            if t > walk_end + 0.9:
                # steps aside to where he will stand fuming
                k = smooth((t - walk_end - 0.9) / 0.8)
                anim.place(bully, lerp(BULLY_KICK_POS[0], BULLY_POS[0], k), lerp(BULLY_KICK_POS[1], BULLY_POS[1], k),
                           lerp(0.0, yaw_to(-1, -0.6), k))
                angry_stand(bully, t)
        # the vendor tends his stall, then staggers back when it goes over
        if t < tk:
            anim.place(vendor, VENDOR_POS[0], VENDOR_POS[1], yaw_to(1, -0.7))
            anim.stand_pose(vendor, t)
        else:
            k = smooth((t - tk) / 0.6)
            anim.place(vendor, lerp(VENDOR_POS[0], VENDOR_BACK[0], k), lerp(VENDOR_POS[1], VENDOR_BACK[1], k),
                       yaw_to(1, -0.7))
            anim.walk_pose(vendor, -1.8 * k) if k < 1 else anim.stand_pose(vendor, t)
            vendor["arm_l"].rotation_euler = (-1.3 * k, 0, 0.2)
            vendor["arm_r"].rotation_euler = (-1.3 * k, 0, -0.2)
        expr_at(vendor, "VENDOR", t, [(0, dict(mouth="smile", brows="soft")), (tk, dict(mouth="open", brows="sad"))], st)
        cart.rotation_euler = (cart_angle(t - tk), 0, 0)
        place_fruit(objs, t - tk)
        place_watchers(ws, t)
        # camera: tracks the pair, then settles wide on the stall as it goes over
        # ahead of them and to the side (so the girl never hides her father), then wide on the stall
        k = smooth((t - 0.45 * total) / (0.35 * total))
        W.aim(cam, (lerp(x + 12.0, 1.0, k), lerp(-19, -22, k), lerp(5.2, 5.8, k)),
              (lerp(x + 1.0, 1.5, k), lerp(-0.5, 4.5, k), lerp(4.0, 3.9, k)))
    return update


def _settled(cart, objs, dad, girl, vendor, bully, ws, t, picked=None):
    after_kick_static(cart, objs, picked)
    place_watchers(ws, t)


def shot_p2(total):
    """Everyone freezes. The two passers-by stare; nobody moves. Neither does he."""
    cart, objs, dad, girl, vendor, bully, ws = _park_common(
        dad_expr=dict(mouth="flat", brows="neutral"), girl_expr=dict(mouth="open", brows="sad"),
        vendor_expr=dict(mouth="open", brows="sad"), bully_expr=dict(mouth="open", brows="angry"))
    cam = W.camera((0, -25, 6), (0, 5, 4), lens=30, fstop=7.0)
    W.freeze_static([dad["root"], girl["root"], vendor["root"], bully["root"], cart] + [w["root"] for w in ws] + objs)

    def update(t):
        u = t / max(total, 0.1)
        _settled(cart, objs, dad, girl, vendor, bully, ws, t)
        anim.place(dad, DAD_STOP[0], DAD_STOP[1], yaw_to(1, 0))
        anim.place(girl, DAD_STOP[0], DAD_STOP[1] + GIRL_OFF, yaw_to(1, 0))
        anim.stand_pose(dad, t); anim.stand_pose(girl, t)
        hold_hands(dad, girl)
        dad["head"].rotation_euler = (0, 0, -0.55)
        girl["head"].rotation_euler = (-0.1, 0, lerp(-0.6, -0.2, smooth((u - 0.7) / 0.2)))
        anim.place(bully, BULLY_POS[0], BULLY_POS[1], yaw_to(-1, -0.6))
        angry_stand(bully, t)
        anim.talk(bully, t, 1.6)
        bully["arm_r"].rotation_euler = (-1.2 + 0.2 * math.sin(t * 5), 0, -0.2)
        anim.place(vendor, VENDOR_BACK[0], VENDOR_BACK[1], yaw_to(1, -0.7))
        anim.stand_pose(vendor, t)
        vendor["arm_l"].rotation_euler = (-1.0, 0, 0.2)
        vendor["arm_r"].rotation_euler = (-1.0, 0, -0.2)
        for w in ws:
            w["head"].rotation_euler = (0, 0, 0.05 * math.sin(t * 0.4))
        W.aim(cam, (lerp(-1.5, 0.5, u), lerp(-25, -21.5, smooth(u)), lerp(6.2, 5.6, u)), (-0.8, 4.5, 4.2))
    return update


def _girl_kneel_spot(girl, objs):
    """Place the kneeling girl so her reaching hand ends exactly on the orange she picks up."""
    pi_ = picked_fruit()
    (fx, fy, fz), _ = fruit_rest(pi_)
    yaw = yaw_to(1, 0.25)
    anim.place(girl, fx - 2.0, fy - 0.5, yaw)
    kneel_pose(girl, 0.0, 1.0)
    h = girl_hand_pos(girl)
    x0, y0 = girl["root"].location.x + (fx - h.x), girl["root"].location.y + (fy - h.y)
    return pi_, (x0, y0), yaw


def shot_p3(total):
    """She lets go of his hand, runs to the fruit and kneels to gather it. The vendor kneels too."""
    cart, objs, dad, girl, vendor, bully, ws = _park_common(
        dad_expr=dict(mouth="flat", brows="neutral"), girl_expr=dict(mouth="flat", brows="sad"),
        vendor_expr=dict(mouth="frown", brows="sad"), bully_expr=dict(mouth="flat", brows="angry"))
    pi_, spot_, kyaw = _girl_kneel_spot(girl, objs)
    cam = W.camera((-3, -20, 5.4), (0, 0, 3.4), lens=30, fstop=5.0)
    W.freeze_static([dad["root"], girl["root"], vendor["root"], bully["root"], cart] + [w["root"] for w in ws] + objs)
    t_go = 0.12 * total
    run_speed = 7.0
    start = (DAD_STOP[0], DAD_STOP[1] + GIRL_OFF)
    run_len = math.dist(start, spot_)
    t_arr = t_go + run_len / run_speed
    t_pick = t_arr + 0.9
    (fx, fy, fz), _ = fruit_rest(pi_)

    def update(t):
        u = t / max(total, 0.1)
        _settled(cart, objs, dad, girl, vendor, bully, ws, t, picked=pi_)
        anim.place(dad, DAD_STOP[0], DAD_STOP[1], yaw_to(1, 0))
        anim.stand_pose(dad, t)
        dad["head"].rotation_euler = (0.05, 0, lerp(-0.4, -0.15, smooth((t - t_go) / 1.0)))
        if t < t_go:
            hold_hands(dad, girl)
            anim.place(girl, start[0], start[1], yaw_to(1, 0))
            anim.stand_pose(girl, t)
            hold_hands(dad, girl)
        elif t < t_arr:
            anim.walk_path(girl, [start, spot_], run_speed, t, t_go, run=True)
            dad["arm_r"].rotation_euler = (0, lerp(0.35, 0.05, smooth((t - t_go) / 0.5)), 0)
        else:
            anim.place(girl, spot_[0], spot_[1], kyaw)
            k = smooth((t - t_arr) / 0.35)
            reach = smooth((t - t_arr - 0.35) / 0.55) * (1 - smooth((t - t_pick - 0.1) / 0.5))
            kneel_pose(girl, t, reach)
            if k < 1:
                # drop from standing into the kneel
                sc = girl["scale"]
                girl["hip"].location = (0, 0, lerp(2.0 * sc, 0.62 * sc, k))
                girl["leg_l"].rotation_euler = (lerp(0, 1.48, k), 0, 0)
                girl["leg_r"].rotation_euler = (lerp(0, 1.48, k), 0, 0)
            girl["arm_r"].rotation_euler = (lerp(-0.4, -1.15, reach) if t < t_pick else lerp(-1.15, -0.9, smooth((t - t_pick) / 0.5)), 0, -0.05)
        # the orange: on the ground until her hand closes on it, then it travels with her hand
        o = objs[pi_]
        if t < t_pick:
            o.location = (fx, fy, fz)
        else:
            h = girl_hand_pos(girl)
            o.location = (h.x, h.y, h.z - 0.05)
        # vendor walks over and kneels to gather what he can
        vroute = [VENDOR_BACK, (2.8, 2.0), VENDOR_KNEEL]
        vlen = math.dist(vroute[0], vroute[1]) + math.dist(vroute[1], vroute[2])
        anim.walk_path(vendor, vroute, 3.2, t, 0.12 * total, face_end=VKYAW)
        if t > 0.12 * total + vlen / 3.2:
            kneel_pose(vendor, t, 0.5 + 0.3 * math.sin(t * 1.3))
        anim.place(bully, BULLY_POS[0], BULLY_POS[1], yaw_to(-1, -0.6))
        angry_stand(bully, t)
        gx = girl["root"].location.x
        W.aim(cam, (lerp(-4, 0.0, u), lerp(-21, -18, smooth(u)), 5.2), (lerp(-4, gx, smooth(u * 1.6)), 0.0, 3.2))
    return update


def _girl_stand_hold(girl, t):
    anim.stand_pose(girl, t)
    girl["arm_r"].rotation_euler = (-0.95, 0, -0.08)
    girl["arm_l"].rotation_euler = (-0.6, 0, 0.12)


def _p_after(total, cam_from, cam_to, cam_look, lens, dad_expr, girl_expr, plan_dad, plan_girl, girl_walk=False,
             talk_girl=(), talk_dad=(), dad_head=None):
    cart, objs, dad, girl, vendor, bully, ws = _park_common(
        dad_expr=dad_expr, girl_expr=girl_expr, vendor_expr=dict(mouth="frown", brows="sad"),
        bully_expr=dict(mouth="flat", brows="angry"))
    pi_, spot_, kyaw = _girl_kneel_spot(girl, objs)
    cam = W.camera(cam_from, cam_look(0), lens=lens, fstop=3.5)
    W.freeze_static([dad["root"], girl["root"], vendor["root"], bully["root"], cart] + [w["root"] for w in ws] + objs)
    st = {}
    gyaw = yaw_to(-1, -0.8)

    def update(t):
        u = t / max(total, 0.1)
        _settled(cart, objs, dad, girl, vendor, bully, ws, t, picked=pi_)
        if girl_walk:
            # she stands up and walks back toward her father with the orange
            t_up = 0.04 * total
            if t < t_up + 0.4:
                anim.place(girl, spot_[0], spot_[1], kyaw)
                k = smooth((t - t_up) / 0.4)
                kneel_pose(girl, t, 0.0)
                sc = girl["scale"]
                girl["hip"].location = (0, 0, lerp(0.62 * sc, 2.0 * sc, k))
                girl["leg_l"].rotation_euler = (lerp(1.48, 0, k), 0, 0)
                girl["leg_r"].rotation_euler = (lerp(1.48, 0, k), 0, 0)
                girl["torso"].rotation_euler = (lerp(0.18, 0, k), 0, 0)
                girl["arm_r"].rotation_euler = (-0.9, 0, -0.05)
            else:
                moving = anim.walk_path(girl, [spot_, GIRL_TALK], 3.0, t, t_up + 0.4, face_end=gyaw)
                girl["arm_r"].rotation_euler = (-0.95, 0, -0.08)
                if not moving:
                    _girl_stand_hold(girl, t)
        else:
            anim.place(girl, GIRL_TALK[0], GIRL_TALK[1], gyaw)
            _girl_stand_hold(girl, t)
        girl["head"].rotation_euler = (-0.12, 0, 0.0)
        for a, b in talk_girl:
            say(girl, t, a * total, b * total, 0.9)
        h = girl_hand_pos(girl)
        objs[pi_].location = (h.x, h.y, h.z - 0.05)
        dyaw = yaw_to(1, -0.8) if (not girl_walk or u > 0.2) else lerp(yaw_to(1, 0), yaw_to(1, -0.8), smooth(u / 0.2))
        anim.place(dad, DAD_STOP[0], DAD_STOP[1], dyaw)
        anim.stand_pose(dad, t)
        dad["head"].rotation_euler = dad_head(u) if dad_head else (0.06, 0, 0)
        for a, b in talk_dad:
            say(dad, t, a * total, b * total, 0.6)
        expr_at(dad, "DAD", t, [(p * total, e) for p, e in plan_dad], st)
        expr_at(girl, "GIRL", t, [(p * total, e) for p, e in plan_girl], st)
        anim.place(vendor, VENDOR_KNEEL[0], VENDOR_KNEEL[1], VKYAW)
        kneel_pose(vendor, t, 0.5 + 0.3 * math.sin(t * 1.3))
        anim.place(bully, BULLY_POS[0], BULLY_POS[1], yaw_to(-1, -0.6))
        angry_stand(bully, t)
        W.aim(cam, tuple(lerp(a, b, smooth(u)) for a, b in zip(cam_from, cam_to)), cam_look(u))
    return update


def shot_p4(total):
    """She turns to her father: 'Dad... why didn't you do anything?' He answers softly."""
    return _p_after(total, (-4.6, -19.5, 5.6), (-3.2, -17.0, 5.2),
                    lambda u: (lerp(-2.0, -3.8, smooth(u)), -0.2, 4.0), 32,
                    dict(mouth="flat"), dict(mouth="flat", brows="sad"),
                    plan_dad=[(0, dict(mouth="flat", brows="neutral")), (0.55, dict(mouth="smile", brows="soft"))],
                    plan_girl=[(0, dict(mouth="flat", brows="sad")), (0.26, dict(mouth="open", brows="sad")),
                               (0.5, dict(mouth="flat", brows="sad"))],
                    girl_walk=True, talk_girl=[(0.27, 0.48)], talk_dad=[(0.54, 0.96)])


def shot_p5(total):
    """Closer: her serious face, then his, as the question lands and something changes in him."""
    return _p_after(total, (-4.2, -12.6, 4.2), (-5.0, -11.6, 5.0),
                    lambda u: (lerp(-1.7, -5.9, smooth((u - 0.4) / 0.4)), lerp(-1.6, 1.0, smooth((u - 0.4) / 0.4)),
                               lerp(3.6, 6.2, smooth((u - 0.4) / 0.4))), 40,
                    dict(mouth="smile", brows="soft"), dict(mouth="flat", brows="angry"),
                    plan_dad=[(0, dict(mouth="smile", brows="soft")), (0.55, dict(mouth="flat", brows="sad")),
                              (0.82, dict(mouth="flat", brows="angry"))],
                    plan_girl=[(0, dict(mouth="flat", brows="angry")), (0.4, dict(mouth="open", brows="angry")),
                               (0.7, dict(mouth="flat", brows="angry"))],
                    talk_girl=[(0.38, 0.7)],
                    dad_head=lambda u: (lerp(0.06, 0.2, smooth((u - 0.6) / 0.2)) - 0.14 * smooth((u - 0.85) / 0.1), 0, 0))


def shot_p6(total):
    """He walks over and plants himself in front of the bully. The two passers-by step in behind him."""
    cart, objs, dad, girl, vendor, bully, ws = _park_common(
        dad_expr=dict(mouth="flat", brows="angry"), girl_expr=dict(mouth="flat", brows="raised"),
        vendor_expr=dict(mouth="frown", brows="sad"), bully_expr=dict(mouth="open", brows="angry"))
    pi_, _, _ = _girl_kneel_spot(girl, objs)
    cam = W.camera((-6, -18, 6), (0, 6, 4), lens=28, fstop=6.0)
    W.freeze_static([dad["root"], girl["root"], vendor["root"], bully["root"], cart] + [w["root"] for w in ws] + objs)
    st = {}
    t_walk = 0.38 * total
    stop = (BULLY_POS[0] - 3.6, BULLY_POS[1] - 0.2)
    route = [DAD_STOP, (-3.0, 12.0), stop]
    L = math.dist(route[0], route[1]) + math.dist(route[1], route[2])
    sp = 4.0
    t_there = t_walk + L / sp
    face = yaw_to(1, -0.3)

    def update(t):
        u = t / max(total, 0.1)
        _settled(cart, objs, dad, girl, vendor, bully, ws, t, picked=pi_)
        if t < t_walk:
            anim.place(dad, DAD_STOP[0], DAD_STOP[1], yaw_to(1, -0.8) if t < 0.15 * total else
                       lerp(yaw_to(1, -0.8), yaw_to(1, 0.6), smooth((t - 0.15 * total) / (0.2 * total))))
            anim.stand_pose(dad, t)
            dad["torso"].rotation_euler = (0, 0, 0)
            dad["hip"].location = (0, 0, 2.0 + 0.03 * math.sin(t * 3.2))   # heavy breathing
        else:
            anim.walk_path(dad, route, sp, t, t_walk, face_end=face)
            if t > t_there:
                anim.stand_pose(dad, t)
                dad["torso"].rotation_euler = (-0.05, 0, 0)
        dad["head"].rotation_euler = (0.0, 0, 0.0)
        anim.place(girl, GIRL_TALK[0], GIRL_TALK[1], lerp(yaw_to(-1, -0.8), yaw_to(1, 1), smooth((t - t_walk) / 1.2)))
        _girl_stand_hold(girl, t)
        h = girl_hand_pos(girl)
        objs[pi_].location = (h.x, h.y, h.z - 0.05)
        anim.place(vendor, VENDOR_KNEEL[0], VENDOR_KNEEL[1], VKYAW if t < t_there else yaw_to(-0.4, 1))
        kneel_pose(vendor, t, 0.4)
        vendor["head"].rotation_euler = (0.0 if t > t_there else 0.35, 0, 0)
        # the bully faces him, then backs off a step when the others join in
        back = smooth((t - t_there - 1.2) / 0.8)
        anim.place(bully, BULLY_POS[0] + 1.6 * back, BULLY_POS[1] + 0.4 * back, yaw_to(-1, -0.3))
        angry_stand(bully, t)
        if 0 < back < 1:
            anim.walk_pose(bully, -1.6 * back, arms=False)
        if t < t_there:
            anim.talk(bully, t, 1.3)
        expr_at(bully, "BULLY", t, [(0, dict(mouth="open", brows="angry")), (t_there + 0.6, dict(mouth="flat", brows="angry")),
                                    (t_there + 1.6, dict(mouth="frown", brows="sad"))], st)
        place_watchers(ws, t, smooth((t - t_there - 0.2) / 1.2))
        # camera: wide, follows him across, then holds the stand-off
        dx = dad["root"].location.x
        k = smooth((t - t_walk) / (t_there - t_walk + 0.01))
        W.aim(cam, (lerp(-6, 4.0, smooth(u)), lerp(-18, -11, smooth(u)), lerp(6.0, 7.6, smooth(u))),
              (lerp(-4.0, 7.6, k), lerp(2.0, 11.2, k), lerp(4.5, 5.2, k)))
    return update


def shot_p7(total):
    """Golden hour. Father and daughter walk home hand in hand, toward the camera. He looks different."""
    park_set(sun_elev=7, sun_rot=300, cart=False, golden=True)
    dad = cast.build("DAD", expr=dict(mouth="smile", brows="neutral"))
    girl = cast.build("GIRL", expr=dict(mouth="big_smile", brows="raised"))
    orange = W.sphere("orange", 0.34, (0, 0, -50), cast.mat_plastic((236, 130, 30), rough=0.55, coat=0.15), 2)
    cam = W.camera((-80, 6, 5), (-60, 0, 4), lens=34, fstop=4.0)
    W.area((-100, -20, 12), (math.radians(70), 0, math.radians(-120)), 1800, 20, (1.0, 0.82, 0.62))
    W.freeze_static([dad["root"], girl["root"], orange])
    speed = 2.8
    x0 = -40.0

    def update(t):
        u = t / max(total, 0.1)
        x = x0 - speed * t
        anim.place(dad, x, -0.6, yaw_to(-1, 0))
        anim.place(girl, x, -0.6 - GIRL_OFF, yaw_to(-1, 0))
        anim.walk_pose(dad, speed * t)
        anim.walk_pose(girl, speed * t)
        hold_hands(dad, girl)
        girl["arm_r"].rotation_euler = (-0.9, 0, -0.08)
        h = anim.hand_world(girl, "arm_r")
        orange.location = (h.x, h.y, h.z - 0.05)
        # now and then they look at each other
        k = 0.5 + 0.5 * math.sin(t * 0.7 - 1.0)
        dad["head"].rotation_euler = (0.08 * k, 0, -0.35 * k)
        girl["head"].rotation_euler = (-0.25 * k, 0, 0.4 * k)
        W.aim(cam, (x - lerp(20, 16, smooth(u)), lerp(9.0, 7.0, u), lerp(5.4, 4.8, u)), (x - 1.0, 0.8, 4.2))
    return update


SHOTS = {"h1": shot_h1, "f1": shot_f1, "f2": shot_f2, "f3": shot_f3, "p1": shot_p1, "p2": shot_p2,
         "p3": shot_p3, "p4": shot_p4, "p5": shot_p5, "p6": shot_p6, "p7": shot_p7}
