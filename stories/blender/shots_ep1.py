"""Episode 1 - The Honest Man: realistic sets, the fixed cast, physically consistent motion.

Rules kept in every shot:
  * at most one or two background elements, each entering and leaving the frame on its own path
  * nothing ever passes between the camera and a face
  * wide or medium framing; the camera drifts slowly
"""
import math
import os

import bpy
from mathutils import Vector
from PIL import Image, ImageDraw

import anim
import cast
import world as W
from anim import lerp, lerp3, smooth, yaw_to

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")


# ---------------------------------------------------------------- textures
def drawing_png():
    """A child's crayon drawing: a wobbly house, a big sun, a green hill."""
    p = os.path.join(cast.TEX_DIR, "kid_drawing.png")
    if os.path.exists(p):
        return p
    import random
    rnd = random.Random(7)
    S = 512
    im = Image.new("RGB", (S, int(S * 0.75)), (247, 244, 236))
    d = ImageDraw.Draw(im)

    def wob(pts, col, w):
        q = [(x + rnd.uniform(-4, 4), y + rnd.uniform(-4, 4)) for x, y in pts]
        for _ in range(3):
            d.line([(x + rnd.uniform(-2, 2), y + rnd.uniform(-2, 2)) for x, y in q], fill=col, width=w)

    d.ellipse([20, 250, 520, 520], fill=(120, 190, 90))
    for i in range(60):
        x = rnd.uniform(20, 490); y = rnd.uniform(280, 380)
        d.line([(x, y), (x + rnd.uniform(-6, 6), y - 12)], fill=(80, 150, 60), width=3)
    d.ellipse([370, 30, 470, 130], fill=(250, 200, 40))
    for k in range(10):
        a = k / 10 * math.tau
        wob([(420 + 60 * math.cos(a), 80 + 60 * math.sin(a)), (420 + 85 * math.cos(a), 80 + 85 * math.sin(a))],
            (240, 170, 30), 5)
    wob([(120, 300), (120, 190), (270, 190), (270, 300), (120, 300)], (190, 60, 50), 6)
    d.polygon([(110, 195), (195, 110), (282, 195)], fill=(200, 70, 60))
    d.rectangle([178, 238, 214, 300], fill=(120, 80, 50))
    d.rectangle([136, 212, 166, 240], fill=(120, 180, 230))
    d.rectangle([228, 212, 258, 240], fill=(120, 180, 230))
    for x, y in ((60, 60), (150, 50)):
        wob([(x, y), (x + 20, y - 10), (x + 40, y)], (60, 60, 70), 4)
    im.save(p)
    return p


def paper(name, w, h, path):
    o = W.plane(name, w, h, (0, 0, 0), cast.mat_decal(path), rot=(math.pi / 2, 0, 0))
    return o


# ------------------------------------------------------------- street set
def street(mode="dusk", y0=-80, y1=420, lamps_lit=False, seed=1, wall_at=None, lamp_ys=None):
    """Two-lane street running along +Y. Right sidewalk x 9..22, left -22..-9, road z=-0.5.
    mode: 'dusk' or 'night'. wall_at: y range for a low brick wall on the right sidewalk."""
    night = mode == "night"
    L = y1 - y0
    cy = (y0 + y1) / 2
    W.box("road", (18, L, 1.0), (0, cy, -1.0), W.mat_asphalt())
    for sx in (1, -1):
        W.box(f"walk{sx}", (14, L, 1.0), (sx * 16, cy, -0.5), W.mat_paving())
        W.box(f"kerb{sx}", (0.9, L, 1.0), (sx * 9.0, cy, -0.45), W.mat_plaster((170, 168, 162)))
    paint = W.mat_plaster((226, 222, 210))
    y = y0
    while y < y1:
        W.box(f"dash{y}", (0.35, 7.0, 0.04), (0, y, -0.48), paint)
        y += 16
    # buildings: right side (front at x=22 facing -X), left side (front at x=-22 facing +X)
    import random
    rnd = random.Random(seed)
    styles = [("brick", (150, 74, 56)), ("plaster", (214, 196, 168)), ("brick", (120, 64, 52)),
              ("plaster", (186, 170, 150)), ("plaster", (168, 178, 172)), ("brick", (164, 96, 70))]
    for side, rootx, yaw in ((1, 22.0, -math.pi / 2), (-1, -22.0, math.pi / 2)):
        root = bpy.data.objects.new(f"bldroot{side}", None)
        bpy.context.scene.collection.objects.link(root)
        root.location = (rootx, 0, 0)
        root.rotation_euler = (0, 0, yaw)
        yy = y0
        k = 0
        while yy < y1:
            w = rnd.uniform(26, 40)
            floors = rnd.choice([3, 4, 4, 5, 6])
            kind, col = styles[(k + (0 if side > 0 else 3)) % len(styles)]
            mat = W.mat_brick(col) if kind == "brick" else W.mat_plaster(col)
            # local x -> world y: right side y = -x, left side y = x
            lx0, lx1 = ((-(yy + w), -yy) if side > 0 else (yy, yy + w))
            W.building(lx0 + 0.3, lx1 - 0.3, 0.0, 30, floors, mat, night=night, seed=seed * 100 + side * 50 + k,
                       ground_shop=rnd.random() < 0.4, parent=root, lit_ratio=0.5)
            yy += w
            k += 1
    lamps = []
    if lamp_ys is None:
        lamp_ys = [(yy, yy + 23) for yy in range(int(y0) + 20, int(y1), 46)]
    for ry, ly in lamp_ys:
        if ry is not None:
            lamps.append(W.street_lamp(10.2, ry, lit=lamps_lit, d=(-1, 0)))
        if ly is not None:
            lamps.append(W.street_lamp(-10.2, ly, lit=lamps_lit, d=(1, 0)))
    if wall_at:
        a, b = wall_at
        W.box("lowwall", (1.6, b - a, 9.0), (21.0, (a + b) / 2, 4.5), W.mat_brick((140, 70, 54)))
        W.box("lowwall_cap", (2.0, b - a + 0.4, 0.5), (21.0, (a + b) / 2, 9.2), W.mat_plaster((180, 176, 168)))
    return lamps


def light_street(mode):
    if mode == "dusk":
        # sun low at the far end of the street (+Y): warm backlight, long shadows
        W.sky(3.5, 180, strength=0.9, sun=True, sun_energy=4.5, sun_angle=1.2, sun_color=(1.0, 0.55, 0.28),
              air=2.0, dust=4.0)
    else:
        W.sky(0, 0, strength=0.6, sun=False, night=True, stars=True)
        # faint cool moonlight so shapes read
        bpy.ops.object.light_add(type="SUN")
        m = bpy.context.object
        m.data.energy = 0.06
        m.data.color = (0.6, 0.7, 1.0)
        m.data.angle = math.radians(2)
        m.rotation_euler = (math.radians(50), 0, math.radians(-30))


# ------------------------------------------------------------------- shots
def shot_s4(total):
    """Dusk: the man walks home along the sidewalk with a box of his office things.
    One background element: a single car driving up the far lane toward camera and out of frame."""
    street("dusk", lamps_lit=False)
    light_street("dusk")
    man = cast.build("MAN", expr=dict(mouth="frown", brows="sad"))
    # cardboard box held in front of the chest
    bx = W.box("box", (2.6, 1.8, 1.9), (0, -1.55, 0.95), W.mat_cardboard(), 0.08, parent=man["torso"])
    W.box("box_lid", (2.62, 1.82, 0.1), (0, -1.55, 1.92), W.mat_cardboard(), 0.02, parent=man["torso"])
    car = W.car("car1", (40, 60, 92), lights=True)
    # passers-by: a woman on the far sidewalk walking the other way (away from camera), and an older man
    # far ahead on this sidewalk, also walking away. Both keep walking for the whole shot.
    p1 = cast.build("PASSER_1", expr=dict(mouth="neutral"))
    p2 = cast.build("PASSER_3", expr=dict(mouth="neutral"))
    speed = 3.6
    start_y = 150.0
    end_y = start_y - speed * total
    cam = W.camera((8, 0, 0), (12, 10, 4), lens=30, fstop=5.6)
    W.freeze_static([man["root"], car, p1["root"], p2["root"]])

    def update(t):
        y = start_y - speed * t
        anim.place(man, 14.5, y, 0.0)
        anim.walk_pose(man, speed * t, arms=False)
        man["arm_l"].rotation_euler = (-1.25, 0, 0.12)
        man["arm_r"].rotation_euler = (-1.25, 0, -0.12)
        man["head"].rotation_euler = (0.12, 0, 0)
        # camera keeps ~30 units ahead, slowly closing in and drifting from the road side
        u = t / max(total, 0.1)
        cy = y - lerp(22, 17, smooth(u))
        cx = lerp(17.0, 16.2, u)
        W.aim(cam, (cx, cy, 4.8), (13.6, y + 6.0, 4.6))
        # car: far lane (x=-4.5), heading -Y toward the camera, passes out of frame on the left
        cyc = start_y + 260 - 22.0 * max(0.0, t - 1.0)
        car.location = (-4.5, cyc, -0.5)
        car.rotation_euler = (0, 0, -math.pi / 2)
        anim.walk_path(p1, [(-15.5, start_y + 30), (-15.5, start_y + 600)], 3.2, t, -1.0)
        anim.walk_path(p2, [(19.0, start_y + 46), (19.0, start_y + 600)], 2.6, t, -2.0)
    return update




# ------------------------------------------------------------------ helpers
def say(rig, t, a, b, amount=1.0):
    """Talking head motion only between a and b (seconds)."""
    if a <= t <= b:
        anim.talk(rig, t, amount)


def expr_at(rig, who, t, plan, state):
    """plan: list of (time, expr dict). Swaps the face texture when the time is reached."""
    cur = None
    for tt, e in plan:
        if t >= tt:
            cur = e
    key = tuple(sorted(cur.items())) if cur else None
    if cur and state.get(who) != key:
        cast.set_face(rig, who, **cur)
        state[who] = key


def chair(x, y, yaw, name):
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    root.location = (x, y, 0)
    root.rotation_euler = (0, 0, yaw)
    wood = W.mat_wood((118, 80, 50), planks=False)
    W.box(f"{name}_seat", (2.6, 2.6, 0.3), (0, 0, 1.85), wood, 0.06, parent=root)
    W.box(f"{name}_back", (2.6, 0.3, 3.0), (0, 1.25, 3.4), wood, 0.06, parent=root)
    for lx in (-1.1, 1.1):
        for ly in (-1.1, 1.1):
            W.box(f"{name}_l{lx}{ly}", (0.28, 0.28, 1.8), (lx, ly, 0.9), wood, 0.04, parent=root)
    return root


def mug(x, y, z, col, name):
    W.cyl(name, 0.42, 0.95, (x, y, z + 0.47), cast.mat_plastic(col, rough=0.2, coat=0.6), 24)
    W.cyl(name + "_c", 0.36, 0.05, (x, y, z + 0.86), W.mat_plaster((70, 42, 26)), 24)


def wall_with_window(y, x0, x1, h, wx0, wx1, wz0, wz1, mat, name="wall"):
    """Back wall (facing -Y) with a rectangular opening and a white frame + mullion."""
    W.box(f"{name}_l", (wx0 - x0, 1.0, h), ((x0 + wx0) / 2, y, h / 2), mat)
    W.box(f"{name}_r", (x1 - wx1, 1.0, h), ((wx1 + x1) / 2, y, h / 2), mat)
    W.box(f"{name}_b", (wx1 - wx0, 1.0, wz0), ((wx0 + wx1) / 2, y, wz0 / 2), mat)
    W.box(f"{name}_t", (wx1 - wx0, 1.0, h - wz1), ((wx0 + wx1) / 2, y, (wz1 + h) / 2), mat)
    fr = cast.mat_plastic((240, 240, 236), rough=0.4, coat=0)
    t = 0.3
    W.box(f"{name}_fl", (t, 1.2, wz1 - wz0), (wx0 + t / 2, y, (wz0 + wz1) / 2), fr)
    W.box(f"{name}_fr", (t, 1.2, wz1 - wz0), (wx1 - t / 2, y, (wz0 + wz1) / 2), fr)
    W.box(f"{name}_fb", (wx1 - wx0, 1.6, t), ((wx0 + wx1) / 2, y - 0.2, wz0 + t / 2), fr)
    W.box(f"{name}_ft", (wx1 - wx0, 1.2, t), ((wx0 + wx1) / 2, y, wz1 - t / 2), fr)
    W.box(f"{name}_fm", (0.22, 1.1, wz1 - wz0), ((wx0 + wx1) / 2, y, (wz0 + wz1) / 2), fr)
    W.box(f"{name}_fh", (wx1 - wx0, 1.1, 0.22), ((wx0 + wx1) / 2, y, (wz0 + wz1) / 2), fr)


def chart_png():
    p = os.path.join(cast.TEX_DIR, "slide_chart.png")
    if os.path.exists(p):
        return p
    from PIL import ImageFont
    im = Image.new("RGB", (960, 540), (246, 248, 252))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", 54)
    f2 = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Medium.otf", 28)
    d.rectangle([0, 0, 960, 90], fill=(34, 64, 120))
    d.text((40, 14), "PROJECT NOVA  -  Q3 PLAN", font=f, fill=(255, 255, 255))
    vals = [0.35, 0.55, 0.72, 0.95]
    for i, v in enumerate(vals):
        x = 120 + i * 190
        d.rectangle([x, 480 - int(330 * v), x + 110, 480], fill=(60, 130, 220))
        d.text((x + 20, 486), f"Q{i + 1}", font=f2, fill=(60, 60, 70))
    d.line([(90, 480), (900, 480)], fill=(90, 90, 100), width=4)
    d.line([(150, 420), (860, 120)], fill=(230, 90, 60), width=6)
    im.save(p)
    return p


# --------------------------------------------------------------- s1 kitchen
def shot_s1(total):
    """Morning kitchen. Sun through the back window; wife asks, he answers. No extras."""
    W.sky(24, 200, strength=1.0, sun=True, sun_energy=4.0, sun_angle=2.0, sun_color=(1.0, 0.9, 0.78))
    floor = W.mat_wood((150, 104, 66))
    W.box("floor", (44, 50, 1.0), (0, -6, -0.5), floor)
    wallm = W.mat_plaster((232, 220, 198))
    wall_with_window(14.0, -22, 22, 10.5, -6.5, 6.5, 3.8, 8.8, wallm)
    W.box("wall_l", (1.0, 46, 10.5), (-22, -8, 5.25), wallm)
    W.box("wall_r", (1.0, 46, 10.5), (22, -8, 5.25), wallm)
    W.box("ceiling", (46, 50, 1.0), (0, -6, 11.0), W.mat_plaster((240, 236, 228)))
    W.box("skirting", (44, 0.3, 0.6), (0, 13.4, 0.3), cast.mat_plastic((236, 232, 224), coat=0))
    # counters along the back wall, left of the window; fridge on the right
    cab = cast.mat_plastic((214, 222, 216), rough=0.45, coat=0.1)
    top = W.mat_wood((70, 52, 40), planks=False)
    W.box("counter", (13, 3.6, 2.9), (-14.8, 11.8, 1.45), cab, 0.05)
    W.box("counter_top", (13.4, 4.0, 0.35), (-14.8, 11.7, 3.05), top, 0.03)
    W.box("upper_cab", (13, 2.2, 3.2), (-14.8, 12.8, 8.0), cab, 0.05)
    for i in range(4):
        W.box(f"handle{i}", (0.8, 0.12, 0.12), (-19.6 + i * 3.2, 9.95, 2.4), W.mat_metal((180, 180, 186)), 0.03)
    W.box("fridge", (4.6, 3.8, 9.0), (17.4, 11.6, 4.5), cast.mat_plastic((230, 232, 234), rough=0.3, coat=0.4), 0.2)
    W.box("fridge_h", (0.18, 0.3, 3.0), (15.6, 9.6, 5.8), W.mat_metal((180, 180, 186)), 0.05)
    W.cyl("pot_plant", 0.7, 1.2, (-10.0, 12.0, 3.8), cast.mat_plastic((196, 110, 76), rough=0.7, coat=0))
    W.sphere("pot_leaves", 1.1, (-10.0, 12.0, 5.0), W.mat_leaves((70, 120, 50)), 2)
    # outside: lawn, fence, a tree, sky
    W.box("garden", (200, 120, 1.0), (0, 75, -0.6), W.mat_grass())
    for i in range(-30, 31, 3):
        W.box(f"fence{i}", (0.6, 0.3, 4.0), (i, 36, 2.0), W.mat_wood((200, 190, 170), planks=False))
    W.box("fence_rail", (62, 0.3, 0.4), (0, 36.2, 3.0), W.mat_wood((200, 190, 170), planks=False))
    W.tree(6, 55, h=22, r=8, seed=3)
    W.tree(-14, 70, h=26, r=9, seed=4)
    # table
    tw = W.mat_wood((160, 112, 70), planks=False)
    W.box("table_top", (12.0, 6.0, 0.4), (0, 1.5, 3.5), tw, 0.08)
    for lx in (-5.4, 5.4):
        for ly in (-1.2, 4.2):
            W.box(f"tleg{lx}{ly}", (0.4, 0.4, 3.3), (lx, ly, 1.65), tw, 0.05)
    mug(-2.6, 0.9, 3.7, (236, 236, 230), "mug1")
    mug(2.7, 1.2, 3.7, (60, 110, 150), "mug2")
    W.cyl("plate", 1.2, 0.12, (0.2, 2.6, 3.76), cast.mat_plastic((245, 245, 242), rough=0.2, coat=0.5), 32)
    W.sphere("bread", 0.55, (0.2, 2.6, 4.1), W.mat_wood((196, 140, 80), planks=False), 2)
    # pendant lamp
    W.cyl("pend_cord", 0.04, 3.2, (0, 1.5, 9.0), W.mat_metal((30, 30, 30)), 8)
    W.cyl("pend_shade", 1.1, 0.9, (0, 1.5, 7.1), cast.mat_plastic((40, 44, 48), rough=0.4), 24)
    W.cyl("pend_bulb", 0.6, 0.12, (0, 1.5, 6.62), W.mat_emit((255, 222, 170), 12.0), 24)
    W.point((0, 1.5, 6.3), 250, (1.0, 0.82, 0.6), 0.6)
    # interior fill (bounce from the room)
    W.area((0, -26, 9.5), (math.radians(80), 0, 0), 9000, 14, (1.0, 0.93, 0.85))
    W.area((-18, -6, 9.0), (math.radians(60), 0, math.radians(-70)), 2500, 10, (1.0, 0.95, 0.9))
    chair(-4.4, 0.6, yaw_to(1, -0.75), "chair_m")
    chair(4.4, 0.6, yaw_to(-1, -0.75), "chair_w")
    man = cast.build("MAN", expr=dict(mouth="neutral"))
    wife = cast.build("WIFE", expr=dict(mouth="smile", brows="soft"))
    neighbour = cast.build("PASSER_2", expr=dict(mouth="neutral"))
    W.box("lane", (200, 8, 0.3), (0, 42, -0.3), W.mat_paving((160, 156, 148), 0.6))
    cam = W.camera((0, -22, 6), (0, 2, 4.5), lens=30, fstop=4.0)
    W.freeze_static([man["root"], wife["root"], neighbour["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(man, -4.4, 0.6, yaw_to(1, -0.75))
        anim.place(wife, 4.4, 0.6, yaw_to(-1, -0.75))
        anim.sit_pose(man, 1.95, t)
        anim.sit_pose(wife, 1.95, t + 1)
        for r in (man, wife):
            r["arm_l"].rotation_euler = (-1.0, 0, 0.05)
            r["arm_r"].rotation_euler = (-1.0, 0, -0.05)
            r["head"].rotation_euler = (0, 0, 0)
        # she looks at him; he looks at her
        wife["head"].rotation_euler = (0.04 if u < 0.82 else 0.22, 0, -0.18)
        man["head"].rotation_euler = (0.02, 0, 0.16)
        say(wife, t, 0.38 * total, 0.52 * total)
        say(man, t, 0.75 * total, 0.96 * total, 0.7)
        expr_at(wife, "WIFE", t, [(0, dict(mouth="smile", brows="soft")),
                                  (0.84 * total, dict(mouth="frown", brows="sad"))], st)
        expr_at(man, "MAN", t, [(0, dict(mouth="neutral")), (0.75 * total, dict(mouth="flat"))], st)
        W.aim(cam, (lerp(-0.8, 0.6, u), lerp(-22, -18.5, smooth(u)), lerp(5.8, 5.4, u)), (0, 1.8, 4.6))
        # neighbour strolls along the lane behind the fence, left to right, once
        anim.walk_path(neighbour, [(-60, 42), (80, 42)], 3.0, t, 0.0 - (60 - 22) / 3.0)
    return update


# ---------------------------------------------------------------- s2 office
def shot_s2(total):
    """Glass meeting room. The boss stops mid-pitch; coworkers look at the table."""
    W.sky(48, 140, strength=1.0, sun=True, sun_energy=3.0, sun_angle=2.0)
    W.box("floor", (52, 50, 1.0), (0, -6, -0.5), W.mat_fabric_soft((96, 100, 108)))
    wallm = W.mat_plaster((226, 228, 230))
    W.box("wall_l", (1.0, 46, 11), (-24, -6, 5.5), wallm)
    W.box("wall_r", (1.0, 46, 11), (24, -6, 5.5), wallm)
    W.box("ceiling", (52, 50, 1.0), (0, -6, 11.5), W.mat_plaster((236, 236, 236)))
    # back: floor-to-ceiling windows with dark mullions and the city outside
    mul = W.mat_metal((40, 42, 46), 0.4)
    W.box("sill", (48, 1.2, 1.2), (0, 16, 0.6), mul)
    W.box("head", (48, 1.2, 1.0), (0, 16, 10.5), mul)
    for x in range(-24, 25, 8):
        W.box(f"mul{x}", (0.4, 1.0, 11), (x, 16, 5.5), mul)
    W.box("outside_ground", (400, 300, 1.0), (0, 170, -30), W.mat_asphalt())
    import random
    rnd = random.Random(5)
    for i in range(9):
        x = -110 + i * 28 + rnd.uniform(-4, 4)
        h = rnd.uniform(60, 150)
        col = rnd.choice([(170, 176, 184), (140, 150, 160), (200, 196, 186), (120, 130, 146)])
        W.building(x, x + 22, 80 + rnd.uniform(0, 60), 30, int(h // 10), W.mat_plaster(col), seed=200 + i,
                   floor_h=10, win_w=2.4, gap=1.6)
    for side in (-1, 1):
        W.box(f"bld_base{side}", (1, 1, 1), (0, 0, -200), wallm)
    # meeting table
    tt = cast.mat_plastic((236, 236, 232), rough=0.3, coat=0.3)
    W.box("table", (18, 6.5, 0.4), (0, 4.0, 3.5), tt, 0.08)
    W.box("table_base", (12, 1.2, 3.3), (0, 4.0, 1.65), W.mat_metal((70, 72, 76), 0.4), 0.05)
    for i, x in enumerate((-5.5, 0.0, 5.5)):
        W.box(f"laptop{i}", (2.0, 1.4, 0.1), (x, 3.0, 3.75), W.mat_metal((160, 162, 166), 0.3), 0.02)
    # screen on the left wall area
    syaw = yaw_to(0.75, -1)
    W.box("screen_frame", (7.4, 0.4, 4.4), (-10.0, 6.5, 6.6), W.mat_metal((20, 20, 22), 0.5), 0.05, rot=(0, 0, syaw))
    W.box("screen_stand", (0.5, 0.5, 4.4), (-10.0 + 0.3 * math.sin(syaw), 6.5 + 0.3 * math.cos(syaw), 2.2),
          W.mat_metal((50, 50, 54), 0.4), 0.05)
    W.box("screen_foot", (3.0, 2.0, 0.2), (-10.0, 6.8, 0.1), W.mat_metal((50, 50, 54), 0.4), 0.05, rot=(0, 0, syaw))
    scr = W.plane("screen", 7.0, 3.95, (-10.0 - 0.22 * math.sin(syaw), 6.5 - 0.22 * math.cos(syaw), 6.6),
                  W.mat_emit((255, 255, 255), 1.0), rot=(math.pi / 2, 0, syaw))
    m = cast.mat_decal(chart_png())
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    nt.links.new(nt.nodes["Image Texture"].outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1.4
    scr.data.materials[0] = m
    W.cyl("plant_pot", 1.0, 2.2, (20, 12, 1.1), cast.mat_plastic((60, 60, 64), rough=0.6, coat=0))
    W.sphere("plant", 2.0, (20, 12, 4.0), W.mat_leaves((60, 110, 50)), 2)
    # ceiling light panels + their light
    for x in (-10, 0, 10):
        W.box(f"panel{x}", (6, 3, 0.1), (x, 2, 10.95), W.mat_emit((255, 250, 240), 6.0))
    W.area((0, 2, 10.6), (0, 0, 0), 5000, 20, (1.0, 0.98, 0.94), size_y=8)
    W.area((0, -26, 8), (math.radians(80), 0, 0), 2600, 16, (0.95, 0.97, 1.0))
    bpy.context.scene.view_settings.exposure = -0.5
    boss = cast.build("BOSS", expr=dict(mouth="smile", brows="neutral"))
    man = cast.build("MAN", expr=dict(mouth="neutral"))
    c1 = cast.build("COWORKER_1", expr=dict(mouth="flat", brows="sad"))
    c2 = cast.build("COWORKER_2", expr=dict(mouth="flat", brows="sad"))
    for i, x in enumerate((-3.4, 3.4)):
        chair(x, 9.2, math.pi, f"chair{i}")
    cam = W.camera((0, -23, 6.5), (0, 3, 4.5), lens=26, fstop=5.6)
    W.freeze_static([boss["root"], man["root"], c1["root"], c2["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(boss, -6.2, -0.4, yaw_to(0.6, -1))
        anim.place(man, 6.6, -1.2, yaw_to(-0.7, -1))
        anim.place(c1, -3.4, 8.4, 0.0)
        anim.place(c2, 3.4, 8.4, 0.0)
        anim.stand_pose(boss, t)
        anim.stand_pose(man, t + 2)
        for r, k in ((c1, 0), (c2, 1)):
            anim.sit_pose(r, 1.95, t + k)
            r["arm_l"].rotation_euler = (-1.1, 0, 0.05)
            r["arm_r"].rotation_euler = (-1.1, 0, -0.05)
            r["head"].rotation_euler = (lerp(0.1, 0.42, smooth((u - 0.55) * 4)), 0, 0)
        # boss gestures at the slide, then freezes mid-gesture when the man answers
        g = 0.0 if u > 0.5 else math.sin(t * 2.2) * 0.25
        boss["arm_r"].rotation_euler = (-1.5 + g, 0, -0.5)
        boss["head"].rotation_euler = (0, 0, -0.25 if u < 0.22 else 0.35)
        man["head"].rotation_euler = (0, 0, -0.3)
        man["arm_r"].rotation_euler = (-0.15, 0, -0.05)
        say(boss, t, 0.24 * total, 0.47 * total)
        say(man, t, 0.5 * total, 0.97 * total, 0.6)
        expr_at(boss, "BOSS", t, [(0, dict(mouth="smile")), (0.56 * total, dict(mouth="open", brows="raised")),
                                  (0.76 * total, dict(mouth="flat", brows="angry"))], st)
        W.aim(cam, (lerp(-1.2, 1.2, u), lerp(-24, -21, smooth(u)), 6.6), (0, 3, 4.8))
    return update


# ------------------------------------------------------------------ s3 park
def shot_s3(total):
    """Noon in the park. One bird crosses the sky once, high above everyone."""
    W.sky(58, 150, strength=0.7, sun=True, sun_energy=5.0, sun_angle=1.5)
    bpy.context.scene.view_settings.exposure = -0.45
    W.box("lawn", (300, 300, 1.0), (0, 100, -0.5), W.mat_grass())
    W.box("path", (300, 7.0, 0.2), (0, -6.5, 0.02), W.mat_paving((176, 170, 158), 0.7))
    bench = W.bench(0, 0, 0.0)
    for i, (x, y, h, r) in enumerate([(-26, 34, 24, 9), (14, 46, 28, 10), (40, 30, 22, 8), (-50, 70, 30, 11),
                                      (60, 80, 30, 11), (-6, 95, 32, 12)]):
        W.tree(x, y, h=h, r=r, seed=10 + i, col=(62 + i * 3, 104, 40))
    W.street_lamp(-14, 4, h=13, d=(0, -1))
    W.box("bin", (1.6, 1.6, 3.0), (8.0, 1.0, 1.5), W.mat_metal((40, 60, 46), 0.5), 0.1)
    # far hedge line
    W.box("hedge", (300, 6, 5), (0, 130, 2.5), W.mat_leaves((50, 86, 36)))
    man = cast.build("MAN", expr=dict(mouth="neutral"))
    fr = cast.build("FRIEND", expr=dict(mouth="smile", brows="raised"))
    walker = cast.build("PASSER_1", expr=dict(mouth="neutral"))
    W.box("path2", (300, 5.0, 0.2), (0, 28, 0.02), W.mat_paving((176, 170, 158), 0.7))
    bird, wl, wr = W.bird("bird")
    cam = W.camera((0, -22, 5.4), (0, 0, 4.6), lens=32, fstop=5.6)
    W.freeze_static([man["root"], fr["root"], bird, bench, walker["root"]])
    st = {}

    def update(t):
        u = t / max(total, 0.1)
        anim.place(man, -2.3, -0.2, 0.0)
        anim.place(fr, 2.3, -0.2, 0.0)
        anim.sit_pose(man, 2.3, t)
        anim.sit_pose(fr, 2.3, t + 1)
        for r in (man, fr):
            r["arm_l"].rotation_euler = (-0.35, 0, 0.05)
            r["arm_r"].rotation_euler = (-0.35, 0, -0.05)
        man["head"].rotation_euler = (0, 0, 0.35)
        if u < 0.86:
            fr["head"].rotation_euler = (0, 0, -0.38)
        else:
            k = smooth((u - 0.86) / 0.1)
            fr["head"].rotation_euler = (lerp(0, 0.16, k), 0, lerp(-0.38, 0.55, k))
        say(fr, t, 0.28 * total, 0.5 * total)
        say(man, t, 0.56 * total, 0.95 * total, 0.6)
        expr_at(fr, "FRIEND", t, [(0, dict(mouth="smile", brows="raised")),
                                  (0.86 * total, dict(mouth="frown", brows="sad"))], st)
        # one bird: enters right, exits left, well above the heads (z 26 -> 30)
        bt = t - 0.15 * total
        bx = 40 - 11.0 * bt
        bird.location = (bx, 20 + 0.5 * bt, 26 + 0.4 * bt + 0.3 * math.sin(bt * 2))
        bird.rotation_euler = (0, 0, math.pi)
        bird.scale = (1.4, 1.4, 1.4)
        f = math.sin(bt * 18) * 0.8
        wl.rotation_euler = (f, 0, 0)
        wr.rotation_euler = (-f, 0, 0)
        W.aim(cam, (lerp(-1.6, 1.6, u), lerp(-23, -20, smooth(u)), 5.6), (0, 0, 5.0))
        # a woman walks along the far path, right to left, entering and leaving the frame on her own
        anim.walk_path(walker, [(22, 28), (-80, 28)], 3.8, t, 0.0)
    return update


# ----------------------------------------------------------- night street
WALL = (40, 72)     # low brick wall on the right sidewalk (x 20.2 face)
NIGHT_LAMPS = [(55, 30), (-5, -20), (110, 80), (165, 140), (220, 195)]


def night_set(with_drawings=True):
    street("night", lamps_lit=True, wall_at=WALL, lamp_ys=NIGHT_LAMPS, seed=2)
    light_street("night")
    # warm wall lamp above the drawings
    W.box("sconce", (0.8, 1.2, 1.2), (20.0, 53, 10.2), W.mat_metal((30, 30, 32)), 0.1)
    W.box("sconce_g", (0.3, 0.9, 0.5), (19.55, 53, 9.8), W.mat_emit((255, 210, 150), 20))
    W.spot((19.0, 53, 9.6), (math.radians(35), 0, math.radians(-90)), 700, (1.0, 0.78, 0.52), 110, 0.9, 0.4)
    if with_drawings:
        dp = drawing_png()
        for i, (yy, zz, rr) in enumerate([(47.5, 6.0, 0.06), (51.0, 6.6, -0.05), (57.5, 6.2, 0.04), (61, 5.6, -0.08)]):
            pl = W.plane(f"draw{i}", 2.6, 1.95, (20.15, yy, zz), cast.mat_decal(dp), rot=(math.pi / 2 + rr, 0, -math.pi / 2))
            W.box(f"tape{i}", (0.05, 0.6, 0.2), (20.1, yy, zz + 0.95), cast.mat_plastic((230, 226, 200), coat=0))


def held_paper(name):
    pl = W.plane(name, 2.2, 1.65, (0, 0, -100), cast.mat_decal(drawing_png()), rot=(math.pi / 2, 0, 0))
    return pl


def place_paper(pl, pos, yaw, tilt=0.0):
    pl.location = pos
    pl.rotation_euler = (math.pi / 2 - tilt, 0, yaw)


def shot_s5(total):
    """The boy by the wall holds up a drawing; the man walks in from the left of frame and stops."""
    night_set()
    boy = cast.build("BOY", expr=dict(mouth="big_smile", brows="raised"))
    man = cast.build("MAN", expr=dict(mouth="frown", brows="sad"))
    pl = held_paper("held")
    cam = W.camera((-6, 49, 5.5), (16.5, 49.5, 4.6), lens=38, fstop=4.0)
    W.freeze_static([boy["root"], man["root"], pl])
    st = {}
    man_stop = (15.4, 45.6)

    def update(t):
        u = t / max(total, 0.1)
        # the man walks up the sidewalk from outside the frame and stops facing the boy
        anim.walk_path(man, [(14.6, 22.0), man_stop], 3.6, t, 0.0, face_end=yaw_to(-0.55, 1))
        man["head"].rotation_euler = (0.08, 0, 0)
        boy_yaw = yaw_to(-0.8, -1)
        anim.place(boy, 17.4, 51.5, boy_yaw)
        anim.stand_pose(boy, t)
        lift = smooth((u - 0.3) / 0.15)
        boy["arm_r"].rotation_euler = (lerp(-0.3, -1.45, lift), 0, -0.25 * lift)
        boy["arm_l"].rotation_euler = (lerp(-0.3, -1.45, lift), 0, 0.25 * lift)
        say(boy, t, 0.6 * total, 0.95 * total, 1.2)
        hp = anim.hand_world(boy, "arm_r")
        hl = anim.hand_world(boy, "arm_l")
        mid = (hp + hl) / 2
        place_paper(pl, (mid.x, mid.y, mid.z + 0.6), boy_yaw, 0.0)
        expr_at(man, "MAN", t, [(0, dict(mouth="frown", brows="sad")), (0.6 * total, dict(mouth="neutral", brows="soft"))], st)
        W.aim(cam, (lerp(-6.5, -4.5, u), lerp(48.6, 49.4, u), 5.4), (16.4, 49.0, 4.4))
    return update


def shot_s6(total):
    """Medium shot: the man holds the drawing and looks at it for a long moment; the boy waits."""
    night_set()
    boy = cast.build("BOY", expr=dict(mouth="smile", brows="raised"))
    man = cast.build("MAN", expr=dict(mouth="flat", brows="soft"))
    pl = held_paper("held")
    cam = W.camera((-2, 47, 5.2), (16, 49, 4.4), lens=40, fstop=3.5)
    W.freeze_static([boy["root"], man["root"], pl])

    def update(t):
        u = t / max(total, 0.1)
        myaw = yaw_to(-1, 0.45)
        anim.place(man, 15.2, 47.6, myaw)
        anim.stand_pose(man, t)
        man["arm_r"].rotation_euler = (-0.95, 0, 0)
        man["arm_l"].rotation_euler = (-0.95, 0, 0)
        man["head"].rotation_euler = (0.42 + 0.03 * math.sin(t * 0.7), 0, 0)
        hp = anim.hand_world(man, "arm_r")
        hl = anim.hand_world(man, "arm_l")
        mid = (hp + hl) / 2
        place_paper(pl, (mid.x, mid.y, mid.z + 0.75), myaw, 0.6)
        anim.place(boy, 17.6, 51.0, yaw_to(-0.8, -1))
        anim.stand_pose(boy, t)
        boy["head"].rotation_euler = (0, 0, -0.2 + 0.05 * math.sin(t * 0.9))
        W.aim(cam, (lerp(-2.5, 1.5, smooth(u)), lerp(46.5, 47.2, u), lerp(5.4, 5.0, u)), (16.0, 49.0, 4.4))
    return update


def shot_s7(total):
    """He smiles and answers; the boy grins and runs off down the sidewalk, out of frame.
    The camera stays on the man, who turns his head to watch him go."""
    night_set()
    boy = cast.build("BOY", expr=dict(mouth="open", brows="raised"))
    man = cast.build("MAN", expr=dict(mouth="smile", brows="soft"))
    pl = held_paper("held")
    cam = W.camera((2, 22, 5.5), (15, 46, 4.5), lens=36, fstop=4.0)
    W.freeze_static([boy["root"], man["root"], pl])
    st = {}
    run_t = 0.72 * total

    def update(t):
        u = t / max(total, 0.1)
        anim.place(man, 15.2, 47.6, yaw_to(-0.2, -1))
        anim.stand_pose(man, t)
        say(man, t, 0.22 * total, 0.55 * total, 0.6)
        # boy: hands the drawing back... it stays with him; he runs along the sidewalk toward -Y
        path = [(17.2, 50.5), (15.8, 42.0), (13.4, 0.0)]
        moving = anim.walk_path(boy, path, 9.0, t, run_t, run=True)
        if t < run_t:
            anim.place(boy, 17.2, 50.5, yaw_to(-0.6, -1))
            anim.stand_pose(boy, t)
        boy["arm_r"].rotation_euler = (-1.3, 0, -0.1) if not moving else boy["arm_r"].rotation_euler
        hp = anim.hand_world(boy, "arm_r")
        place_paper(pl, (hp.x, hp.y, hp.z + 0.4), boy["root"].rotation_euler.z + math.pi, 0.2)
        expr_at(boy, "BOY", t, [(0, dict(mouth="open", brows="raised")), (0.62 * total, dict(mouth="big_smile", brows="raised"))], st)
        # the man follows the boy with his eyes
        bx, by = boy["root"].location.x, boy["root"].location.y
        look = math.atan2(bx - 15.2, -(by - 47.6)) - man["root"].rotation_euler.z
        look = max(-0.7, min(0.7, look)) if t > run_t else 0.25
        man["head"].rotation_euler = (0.05, 0, look)
        W.aim(cam, (lerp(2.0, 3.5, u), lerp(22, 25, u), 5.6), (15.0, 46.0, 4.6))
    return update


def shot_s8(total):
    """Alone under the lamp, he looks up at the stars. The camera slowly rises and pulls back."""
    night_set(with_drawings=True)
    man = cast.build("MAN", expr=dict(mouth="smile", brows="soft"))
    cam = W.camera((1, 30, 3), (14.6, 43.5, 8), lens=30, fstop=5.6)
    W.freeze_static([man["root"]])

    def update(t):
        u = t / max(total, 0.1)
        anim.place(man, 14.6, 43.5, yaw_to(-1, -0.4))
        anim.stand_pose(man, t)
        man["head"].rotation_euler = (lerp(-0.1, -0.42, smooth(u * 2.5)), 0, 0)
        W.aim(cam, (lerp(2, 0, u), lerp(30, 26, smooth(u)), lerp(3.0, 4.2, u)), (14.6, 44.5, lerp(6.5, 9.0, smooth(u))))
    return update


SHOTS = {"s1": shot_s1, "s2": shot_s2, "s3": shot_s3, "s4": shot_s4,
         "s5": shot_s5, "s6": shot_s6, "s7": shot_s7, "s8": shot_s8}
