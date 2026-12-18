"""Human Experiment #1 — The Most Honest Man in the World. One function per shot key.

shot(key, t, dur) -> (Scene, Camera). Cameras stay at medium/wide distance and drift slowly.
"""
import math

import numpy as np

from .engine import Scene, Camera, Box, Quad, rot_y
from . import actors as A


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def lerp(a, b, x):
    return np.asarray(a, float) * (1 - x) + np.asarray(b, float) * x


# ----------------------------------------------------------- environments
def day_light(s, warm=False):
    s.ambient = np.array([0.62, 0.62, 0.66]) if not warm else np.array([0.66, 0.6, 0.56])
    s.sun_dir = np.array([0.35, 0.8, 0.55])
    s.sun_col = np.array([0.5, 0.46, 0.4]) if not warm else np.array([0.55, 0.45, 0.32])


def night_light(s):
    s.ambient = np.array([0.24, 0.26, 0.42])
    s.sun_dir = np.array([-0.3, 0.7, 0.4])
    s.sun_col = np.array([0.12, 0.14, 0.26])
    s.sky = [(0, (14, 18, 46)), (0.55, (34, 40, 92)), (1, (60, 54, 96))]
    s.stars = 140


def dusk_light(s):
    s.ambient = np.array([0.56, 0.42, 0.44])
    s.sun_dir = np.array([0.45, 0.45, 0.75])
    s.sun_col = np.array([0.55, 0.36, 0.2])
    s.sky = [(0, (84, 70, 140)), (0.3, (196, 108, 120)), (0.5, (250, 160, 90)), (1, (250, 190, 120))]
    s.fog = ((236, 160, 120), 30, 90)


def street(s, z0=-70, z1=16, lit_lamps=False, seed=5, dusk=True, lamp_x=3.6):
    rng = np.random.default_rng(seed)

    def gcol(gx, gz, r):
        if gx >= 4:      # road
            return (62, 60, 66) if not (gx == 8 and int(gz) % 6 < 3) else (200, 190, 150)
        if gx < -4:      # grass verge by buildings
            return (90, 130, 70)
        v = r.integers(-6, 7)
        return (176 + v, 166 + v, 156 + v)

    A.ground(s, -6, 14, z0, z1, 2, gcol)
    zz = z0
    while zz < z1:
        d = rng.uniform(7, 11)
        hgt = rng.uniform(9, 20)
        col = tuple(int(v) for v in rng.choice([(190, 150, 120), (170, 120, 100), (200, 180, 150), (150, 140, 160)]))
        s.add(A.building((-10, 0, zz + d / 2), 8, hgt, d - 0.6, col, rng, lit=0.35 if dusk or lit_lamps else 0.1))
        zz += d
    for lz in np.arange(z0 + 4, z1, 12):
        s.add(A.lamp_post((lamp_x, 0, lz), 8.5, lit=lit_lamps, scene=s, arm=-1.2))
    for k, tz in enumerate(np.arange(z0 + 10, z1, 16)):
        s.add(A.tree((-5.2, 0, tz), seed=k + seed, size=0.8))


# ------------------------------------------------------------------ shots
def s1(t, dur):  # kitchen, morning: "do you still love me?"
    s = Scene(); day_light(s, warm=True)
    s.sky = [(0, (186, 204, 196)), (1, (186, 204, 196))]
    A.ground(s, -16, 16, -6, 20, 2, [(168, 128, 92), (158, 120, 86), (176, 136, 98)])
    s.add(Box((0, 7, -6.2), (34, 14, 0.4), (186, 204, 196), layer=1))                     # back wall
    s.add(A.wall_quad(-5.5, -0.5, 4.2, 9.2, -5.98, (255, 246, 214), emissive=True))  # window
    s.add(A.wall_quad(-3.2, -2.8, 4.2, 9.2, -5.96, (214, 196, 168), bias=80.0), A.wall_quad(-5.5, -0.5, 6.55, 6.85, -5.95, (214, 196, 168), bias=81.0))
    s.add(Box((5, 6.5, -5.6), (4.0, 0.3, 1.0), (160, 104, 60)), Box((4.0, 7.4, -5.6), (1.0, 1.2, 1.0), (196, 120, 80)),
          Box((4.0, 8.4, -5.6), (1.4, 1.0, 1.4), (80, 150, 70)), Box((6.0, 7.2, -5.6), (1.0, 1.2, 0.8), (240, 236, 228)))
    s.add(Box((-11, 2, -5), (6, 4, 2), (200, 180, 160)))                       # counter
    s.lights.append((np.array([-3.0, 6.5, -4.5]), (0.55, 0.45, 0.3), 9))
    s.add(A.table((0, 0, 0), 4.6, 3.0, 3.1))
    s.add(A.mug((-1.0, 3.45, 0.2)), A.mug((1.1, 3.45, 0.1)))
    s.add(A.chair((-3.2, 0, 0.2), math.radians(70)), A.chair((3.2, 0, 0.2), math.radians(-70)))
    sad = t > dur * 0.5
    wife_expr = dict(mouth="frown" if sad else "smile", brows="sad" if sad else "raised", eyes=A.blink(t, 3.1, 0.7))
    man_expr = dict(mouth="flat" if sad else "neutral", eyes=A.blink(t, 3.6))
    b, _ = A.character("MAN", (-3.1, 1.65, 0.2), math.radians(62), dict(sit=True, arm_l=1.25, arm_r=1.25, head_yaw=0.15),
                       man_expr)
    s.add(b)
    hp = 0.35 * ease((t - dur * 0.5) / 1.5)
    b, _ = A.character("WIFE", (3.1, 1.65, 0.2), math.radians(-62),
                       dict(sit=True, arm_l=1.25, arm_r=1.25, head_yaw=-0.15, head_pitch=hp), wife_expr)
    s.add(b)
    s.shadow(0, 0, 3.6, 2.2, 0.45)
    k = ease(t / dur)
    cam = Camera(lerp((-2.0, 8.6, 27), (1.0, 8.0, 24), k), (0, 4.2, 0), 38)
    return s, cam


def s2(t, dur):  # office meeting
    s = Scene(); day_light(s)
    s.sky = [(0, (150, 196, 236)), (1, (214, 232, 246))]
    A.ground(s, -14, 14, -8, 16, 2, [(150, 156, 166), (142, 148, 158), (156, 162, 172)])
    # glass back wall: frames + pale panels
    for x in np.arange(-14, 15, 4):
        s.add(Box((x, 6, -7), (0.4, 12, 0.4), (70, 74, 84), layer=1))
    s.add(Box((0, 0.3, -7), (30, 0.6, 0.4), (70, 74, 84), layer=1), Box((0, 11.8, -7), (30, 0.4, 0.4), (70, 74, 84), layer=1))
    for x in np.arange(-14, 14, 4):
        s.add(A.wall_quad(x + 0.2, x + 3.8, 0.6, 11.6, -6.78, (196, 222, 240), emissive=True, bias=0.0))
    s.add(Box((5.5, 6.2, -6.5), (5.6, 3.6, 0.3), (40, 40, 46), layer=1))
    s.add(A.wall_quad(2.9, 8.1, 4.6, 7.8, -6.33, (255, 255, 255), tex=A.chart_tex(), emissive=True, bias=90.0))
    s.add(A.table((0, 0, -0.5), 7.5, 3.2, 2.9, top=(176, 130, 90), leg=(90, 90, 96)))
    for k, (who, x) in enumerate([("CW1", -2.4), ("CW2", 0.2), ("CW3", 2.6)]):
        b, _ = A.character(who, (x, 1.5, -2.9), 0.0,
                           dict(sit=True, arm_l=1.4, arm_r=1.4, head_pitch=0.45 + 0.05 * math.sin(t + k)),
                           dict(mouth="flat", brows="sad", eyes=A.blink(t, 2.9, k)))
        s.add(b, A.chair((x, 0, -3.1), 0.0, (60, 60, 66)))
    gest = 0.5 + 0.35 * math.sin(t * 2.6)
    b, _ = A.character("BOSS", (3.7, 0, 1.0), math.radians(-35),
                       dict(arm_r=1.2 + 0.25 * gest, roll_r=0.5, arm_l=0.3, head_yaw=-0.25),
                       dict(mouth="open" if (t * 2.2) % 1 < 0.6 else "flat", brows="angry", eyes=A.blink(t, 3.3)))
    s.add(b); s.shadow(3.7, 1.0, 1.4, 0.9)
    b, _ = A.character("MAN", (-3.9, 0, 1.6), math.radians(30), dict(head_yaw=0.15),
                       dict(mouth="neutral" if t < dur * 0.5 else "flat", eyes=A.blink(t, 3.8, 1.1)))
    s.add(b); s.shadow(-3.9, 1.6, 1.4, 0.9)
    A.birds(s, t, n=5, seed=2, center=(0, 9.5, -22), spread=(14, 1.5, 3), speed=2.2)
    k = ease(t / dur)
    cam = Camera(lerp((-1.5, 9.0, 30), (1.5, 8.5, 27), k), (0, 4.2, -0.5), 40)
    return s, cam


def s3(t, dur):  # park bench at noon
    s = Scene(); day_light(s)
    s.sky = [(0, (96, 156, 230)), (1, (196, 224, 248))]
    s.clouds = [(0.08, 0.10, 0.22, 0.04, (250, 250, 252)), (0.14, 0.075, 0.1, 0.03, (250, 250, 252)),
                (0.62, 0.16, 0.26, 0.04, (250, 250, 252))]
    s.fog = ((200, 222, 244), 30, 80)

    def gcol(gx, gz, r):
        if -2 <= gz < 2 + 0 * gx and abs(gx) < 30 and gz >= 2:
            return (200, 190, 170)
        if 2 <= gz < 4:
            return (204, 192, 168)
        v = r.integers(-8, 9)
        return (104 + v, 164 + v, 78 + v)

    A.ground(s, -20, 20, -40, 16, 2, gcol)
    for k, (x, z) in enumerate([(-7, -7), (6, -9), (-2, -16), (11, -18), (-13, -14), (2, -28)]):
        s.add(A.tree((x, 0, z), seed=k + 3, size=1.1))
    s.add(A.lamp_post((-5.5, 0, -1.0), 8))
    s.add(A.bench((0, 0, 0)))
    turn = ease((t - dur * 0.35) / 1.2)
    b, _ = A.character("MAN", (-1.35, 1.7, 0.2), 0.0, dict(sit=True, arm_l=1.35, arm_r=1.35, head_yaw=0.45),
                       dict(mouth="neutral", eyes=A.blink(t, 3.5)))
    s.add(b)
    b, _ = A.character("FRIEND", (1.35, 1.7, 0.2), 0.0,
                       dict(sit=True, arm_l=1.2, arm_r=1.2, roll_l=-0.38, roll_r=-0.38, head_yaw=-0.35 + 1.15 * turn),
                       dict(mouth="frown" if turn > 0.3 else "neutral", brows="angry" if turn > 0.3 else "neutral",
                            eyes=A.blink(t, 3.0, 0.4)))
    s.add(b)
    s.shadow(0, 0.3, 3.4, 1.4, 0.5)
    for i, (zz, x0, x1, sp) in enumerate([(-11, -14, 14, 1.2), (-13, 14, -14, 1.0), (-19, -16, 16, 1.1), (-10, 13, -13, 1.3),
                                                (-16, 15, -15, 0.9), (-21, -15, 15, 1.2)]):
        b, (wx, wz) = A.walker_x(30 + i, zz, x0, x1, t, sp)
        s.add(b); s.shadow(wx, wz, 1.3, 0.8, 0.4)
    A.birds(s, t, n=7, seed=3, center=(0, 17, -30), spread=(22, 3, 6), speed=2.6)
    k = ease(t / dur)
    cam = Camera(lerp((1.5, 7.0, 25), (-0.6, 6.6, 22), k), (0, 4.0, 0), 40)
    return s, cam


def s4(t, dur):  # walking home at dusk with a box
    s = Scene(); dusk_light(s)
    street(s, z0=-80, z1=48, lit_lamps=False, lamp_x=7.0)
    s.sun_disc = (np.array([2, 16, -400]), 26, (255, 236, 190))
    s.glows.append((np.array([2, 16, -400]), 260, (255, 170, 90), 0.7))
    z = -32 + 1.5 * t
    ph = t * 5.2
    pose = A.walk_pose(ph, 0.5)
    pose.update(arm_l=1.05, arm_r=1.05, roll_l=0.12, roll_r=0.12, head_pitch=0.12)
    b, info = A.character("MAN", (0, 0, z), 0.0, pose, dict(mouth="flat", brows="sad", eyes=A.blink(t, 3.4)))
    s.add(b)
    box_c = info["torso"] + np.array([0, -0.35, 1.45])
    s.add(A.cardboard(box_c, rot_y(0)))
    s.shadow(0, z, 1.4, 1.0)
    for i, (wx, a, bz, sp) in enumerate([(-3.0, -60, -10, 1.2), (2.6, -10, -60, 1.1), (-2.2, -48, -12, 1.4),
                                          (3.0, -14, -55, 1.0), (-3.4, -15, -58, 1.3)]):
        b, (px, pz) = A.walker(10 + i, wx, z + a, z + bz, t, sp)
        s.add(b); s.shadow(px, pz, 1.3, 0.8, 0.4)
    A.traffic(s, t, [(9.4, 1), (12.6, -1)], z - 95, z + 12, n=5, seed=4, speed=8.0)
    A.birds(s, t, n=8, seed=4, center=(0, 22, z - 45), spread=(22, 3, 6), speed=2.4, dark=True)
    cam = Camera((-0.4, 7.4, z + 23), (0.2, 4.0, z), 40)
    return s, cam


def _evening_wall(s, wall_z=-2.5):
    A.ground(s, -14, 14, -4, 16, 2, lambda gx, gz, r: (150 + r.integers(-6, 7), 140, 132) if gz < 8 else (70, 68, 74))
    s.add(Box((0, 4, wall_z - 0.3), (34, 8, 0.6), (196, 170, 140), layer=1))
    for k, x in enumerate(np.arange(-14, 15, 2.0)):          # brick rows
        s.add(A.wall_quad(x, x + 1.9, 0.1, 0.6, wall_z + 0.01, (170, 146, 120), bias=30.0))
    s.add(A.wall_quad(-0.4, 2.4, 4.2, 6.1, wall_z + 0.02, (255, 255, 255), tex=A.drawing_tex("tree")))
    s.add(A.wall_quad(3.0, 5.6, 4.6, 6.4, wall_z + 0.02, (255, 255, 255), tex=A.drawing_tex("sun")))
    s.add(A.wall_quad(0.4, 3.0, 1.7, 3.7, wall_z + 0.02, (255, 255, 255), tex=A.drawing_tex("flowers")))
    s.add(Box((6.2, 6.8, wall_z + 0.6), (1.0, 1.2, 1.0), (255, 214, 140), emissive=True))
    s.add(Box((6.2, 7.6, wall_z + 0.6), (1.4, 0.3, 1.4), (60, 58, 62)), Box((6.2, 6.8, wall_z + 0.1), (0.3, 0.3, 1.0), (60, 58, 62)))
    s.lights.append((np.array([6.2, 6.2, wall_z + 1.6]), (1.3, 0.85, 0.45), 7))
    s.glows.append((np.array([6.2, 6.8, wall_z + 0.6]), 170, (255, 190, 110), 0.9))


def s5(t, dur):  # boy shows his drawing
    s = Scene(); night_light(s); s.stars = 40
    s.sky = [(0, (40, 34, 80)), (0.6, (110, 70, 120)), (1, (160, 100, 120))]
    s.ambient = np.array([0.36, 0.32, 0.44])
    _evening_wall(s)
    bounce = abs(math.sin(t * 5.0)) * 0.12
    b, info = A.character("BOY", (1.6, bounce, 1.6), math.radians(-50),
                          dict(arm_l=1.55, arm_r=1.55, roll_l=-0.05, roll_r=-0.05, head_pitch=-0.12),
                          dict(mouth="big_smile", brows="raised", eyes=A.blink(t, 2.6)))
    s.add(b)
    A.held_paper(info, s.quads, size=(2.0, 1.5), tilt=-0.15, fwd=2.1, up=0.9)
    s.shadow(1.6, 1.6, 1.0, 0.7)
    b, _ = A.character("MAN", (-2.4, 0, 1.2), math.radians(55), dict(head_pitch=0.28, arm_l=0.1, arm_r=0.1),
                       dict(mouth="neutral", brows="soft", eyes=A.blink(t, 3.6, 1.0)))
    s.add(b); s.shadow(-2.4, 1.2, 1.4, 0.9)
    for i, (x0, x1, sp) in enumerate([(-11, 11, 1.0), (11, -11, 0.9), (-12, 12, 1.2)]):
        b, (wx, wz) = A.walker_x(50 + i, -1.2, x0, x1, t, sp)
        s.add(b); s.shadow(wx, wz, 1.3, 0.8, 0.4)
    A.birds(s, t, n=5, seed=5, center=(0, 13.5, -10), spread=(16, 1.5, 3), speed=2.0, dark=True)
    k = ease(t / dur)
    cam = Camera(lerp((-1.0, 6.4, 24), (0.6, 6.0, 21), k), (0, 3.8, 0.5), 40)
    return s, cam


def s6(t, dur):  # the man looks at the drawing — medium shot, from a little way back
    s = Scene(); night_light(s); s.stars = 40
    s.sky = [(0, (40, 34, 80)), (0.6, (110, 70, 120)), (1, (160, 100, 120))]
    s.ambient = np.array([0.36, 0.32, 0.44])
    _evening_wall(s)
    b, info = A.character("MAN", (-0.4, 0, 1.0), math.radians(18),
                          dict(arm_l=1.0, arm_r=1.0, roll_l=-0.12, roll_r=-0.12, head_pitch=0.42),
                          dict(mouth="flat", brows="sad", eyes=A.blink(t, 4.2, 0.6)))
    s.add(b)
    A.held_paper(info, s.quads, size=(2.0, 1.5), tilt=0.75, fwd=1.6, up=-0.35)
    s.shadow(-0.4, 1.0, 1.4, 0.9)
    b, _ = A.character("BOY", (2.6, 0, 2.6), math.radians(-60), dict(arm_l=0.2, arm_r=0.2),
                       dict(mouth="smile", brows="raised", eyes=A.blink(t, 2.8)))
    s.add(b); s.shadow(2.6, 2.6, 1.0, 0.7)
    for i, (x0, x1, sp) in enumerate([(-11, 11, 1.0), (11, -11, 0.9), (-12, 12, 1.2)]):
        b, (wx, wz) = A.walker_x(50 + i, -1.2, x0, x1, t + 9.0, sp)
        s.add(b); s.shadow(wx, wz, 1.3, 0.8, 0.4)
    A.birds(s, t, n=5, seed=6, center=(0, 13.5, -10), spread=(16, 1.5, 3), speed=2.0, dark=True)
    k = ease(t / dur)
    cam = Camera(lerp((2.6, 8.0, 20), (1.8, 7.6, 18), k), (0.4, 3.8, 1.0), 40)
    return s, cam


def s7(t, dur):  # the boy runs off, the man smiles
    s = Scene(); night_light(s)
    street(s, z0=-60, z1=30, lit_lamps=True, dusk=False, seed=9)
    run = ease(t / 0.6)
    bz = 3.0 - 3.0 * t * run
    bx = 0.8 + 0.25 * t * run
    pose = A.walk_pose(t * 9.0, 0.6, run=True)
    pose.update(arm_l=1.4, arm_r=1.4)
    b, info = A.character("BOY", (bx, abs(math.sin(t * 9)) * 0.15, bz), math.radians(176), pose,
                          dict(mouth="big_smile", eyes="happy", brows="raised"))
    s.add(b)
    A.held_paper(info, s.quads, size=(1.9, 1.4), tilt=0.0, fwd=1.5, up=0.2)
    s.shadow(bx, bz, 1.0, 0.7)
    b, _ = A.character("MAN", (-2.0, 0, 4.0), math.radians(22), dict(head_yaw=0.35 + 0.2 * ease(t / dur)),
                       dict(mouth="smile", brows="soft", eyes=A.blink(t, 3.9, 0.4)))
    s.add(b); s.shadow(-2.0, 4.0, 1.4, 0.9)
    for i, (wx, a, bz, sp) in enumerate([(-3.2, -55, -16, 1.1), (2.6, -16, -55, 1.0), (-2.6, -20, -50, 1.2)]):
        b, (px, pz) = A.walker(70 + i, wx, a, bz, t, sp)
        s.add(b); s.shadow(px, pz, 1.3, 0.8, 0.4)
    A.traffic(s, t, [(6.6, 1), (10.6, -1)], -90, 22, n=4, seed=7, lights=True, speed=7.0)
    k = ease(t / dur)
    cam = Camera(lerp((0.5, 6.8, 23), (1.2, 7.2, 25), k), (0.0, 3.6, 0.0), 42)
    return s, cam


def s8(t, dur):  # alone under the streetlight, looking at the stars
    s = Scene(); night_light(s)
    s.stars = 260
    street(s, z0=-60, z1=20, lit_lamps=True, dusk=False, seed=11)
    look = ease((t - 0.8) / 2.0)
    b, _ = A.character("MAN", (1.2, 0, 4.0), math.radians(-12), dict(head_pitch=-0.45 * look, arm_l=0.05, arm_r=0.05),
                       dict(mouth="smile", brows="soft", eyes=A.blink(t, 4.5, 1.5)))
    s.add(b); s.shadow(1.2, 4.0, 1.4, 0.9)
    for i, (wx, a, bz, sp) in enumerate([(-3.2, -55, -14, 1.0), (2.8, -12, -50, 0.9)]):
        b, (px, pz) = A.walker(80 + i, wx, a, bz, t, sp)
        s.add(b); s.shadow(px, pz, 1.3, 0.8, 0.4)
    A.traffic(s, t, [(6.6, 1), (10.6, -1)], -90, 24, n=3, seed=8, lights=True, speed=6.0)
    k = ease(t / dur)
    cam = Camera(lerp((-1.0, 5.6, 21), (-2.0, 7.2, 27), k), lerp((0.8, 4.0, 2), (0.6, 6.0, 0), k), 42)
    return s, cam


SHOTS = dict(s1=s1, s2=s2, s3=s3, s4=s4, s5=s5, s6=s6, s7=s7, s8=s8)
