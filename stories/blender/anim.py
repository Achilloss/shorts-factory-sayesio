"""Per-frame posing helpers. Shots set every transform from t each frame (no keyframes), so a
character's position is always a continuous function of time: nothing pops or teleports."""
import math

from mathutils import Vector

STRIDE = 4.2  # units travelled per full gait cycle (two steps); keeps feet from sliding


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, u):
    return a + (b - a) * u


def lerp3(a, b, u):
    return tuple(lerp(x, y, u) for x, y in zip(a, b))


def yaw_to(dx, dy):
    """Yaw that turns a figure (which faces -Y at yaw 0) toward direction (dx, dy)."""
    return math.atan2(dx, -dy)


def neutral(rig):
    for k in ("arm_l", "arm_r", "leg_l", "leg_r", "head", "torso"):
        rig[k].rotation_euler = (0, 0, 0)
    sc = rig["scale"]
    rig["hip"].location = (0, 0, 2.0 * sc)


def place(rig, x, y, yaw, z=0.0):
    rig["root"].location = (x, y, z)
    rig["root"].rotation_euler = (0, 0, yaw)


def walk_pose(rig, dist, amp=0.55, arms=True, run=False):
    """Gait from distance travelled (not time), so steps match ground speed."""
    sc = rig["scale"]
    stride = STRIDE * sc * (1.5 if run else 1.0)
    ph = dist / stride * math.tau
    a = amp * (1.35 if run else 1.0)
    s = math.sin(ph)
    rig["leg_l"].rotation_euler = (a * s, 0, 0)
    rig["leg_r"].rotation_euler = (-a * s, 0, 0)
    if arms:
        rig["arm_l"].rotation_euler = (-a * 0.8 * s, 0, 0.04)
        rig["arm_r"].rotation_euler = (a * 0.8 * s, 0, -0.04)
    bob = abs(math.cos(ph)) * 0.08 * sc * (1.8 if run else 1.0)
    rig["hip"].location = (0, 0, 2.0 * sc + bob)
    rig["torso"].rotation_euler = ((-0.12 if run else -0.02), 0, 0.03 * s)


def stand_pose(rig, t, breathe=True, sway=0.0):
    sc = rig["scale"]
    rig["leg_l"].rotation_euler = (0, 0, 0)
    rig["leg_r"].rotation_euler = (0, 0, 0)
    b = 0.012 * math.sin(t * 1.7) if breathe else 0.0
    rig["hip"].location = (0, 0, 2.0 * sc + b * sc)
    rig["torso"].rotation_euler = (0, 0, sway * math.sin(t * 0.6))
    rig["arm_l"].rotation_euler = (0.02 * math.sin(t * 1.7), 0, 0.05)
    rig["arm_r"].rotation_euler = (0.02 * math.sin(t * 1.7 + 1), 0, -0.05)


def sit_pose(rig, seat_z, t, lean=0.0):
    """Legs straight forward (toy-figure sitting); hip rests on the seat."""
    sc = rig["scale"]
    rig["leg_l"].rotation_euler = (-math.pi / 2 + 0.05, 0, 0)
    rig["leg_r"].rotation_euler = (-math.pi / 2 + 0.05, 0, 0)
    rig["hip"].location = (0, 0, seat_z + 0.5 * sc + 0.006 * math.sin(t * 1.7))
    rig["torso"].rotation_euler = (lean, 0, 0)
    rig["arm_l"].rotation_euler = (-0.5, 0, 0.05)
    rig["arm_r"].rotation_euler = (-0.5, 0, -0.05)


def walk_path(rig, pts, speed, t, t_start=0.0, run=False, z=0.0, arms=True, face_end=None):
    """Walk along a polyline at constant speed starting at t_start. Before it the figure stands at
    pts[0]; after reaching the end it stands at pts[-1]. Returns True while moving."""
    segs = []
    total = 0.0
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b)
        segs.append((a, b, L))
        total += L
    d = max(0.0, (t - t_start) * speed)
    moving = 0.0 < d < total
    d = min(d, total)
    acc = 0.0
    x, y = pts[0]
    yaw = yaw_to(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1])
    for a, b, L in segs:
        if d <= acc + L or (a, b, L) == segs[-1]:
            u = 0.0 if L == 0 else (d - acc) / L
            x, y = lerp(a[0], b[0], u), lerp(a[1], b[1], u)
            yaw = yaw_to(b[0] - a[0], b[1] - a[1])
            break
        acc += L
    if not moving and d >= total and face_end is not None:
        yaw = face_end
    place(rig, x, y, yaw, z)
    if moving:
        walk_pose(rig, d, run=run, arms=arms)
    else:
        stand_pose(rig, t)
    return moving


def talk(rig, t, amount=1.0):
    """Small head nods/turns while speaking."""
    h = rig["head"]
    rx, ry, rz = h.rotation_euler
    h.rotation_euler = (rx + 0.05 * amount * math.sin(t * 5.3) * max(0, math.sin(t * 1.3)),
                        ry, rz + 0.04 * amount * math.sin(t * 2.1))


def hand_world(rig, side="arm_r"):
    import bpy
    bpy.context.view_layer.update()
    sc = rig["scale"]
    return rig[side].matrix_world @ Vector((0, 0, -1.95 * sc))
