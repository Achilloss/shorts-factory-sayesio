"""Render the character sheet: every figure of episode 1 side by side, studio light.

python stories/blender/cast_sheet.py out/cast_sheet.png
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cast  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
out = sys.argv[-1] if sys.argv[-1].endswith(".png") else os.path.join(ROOT, "out", "cast_sheet.png")
os.makedirs(os.path.dirname(out), exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
order = ["MAN", "WIFE", "BOSS", "FRIEND", "BOY", "COWORKER_1", "COWORKER_2"]
if "--ep10" in sys.argv:
    order = ["LAST_MAN"]
elif "--ep9" in sys.argv:
    order = ["SELLER", "MEM_CLERK", "OLD_MUM", "BUYER"]
elif "--ep8" in sys.argv:
    order = ["YOUNG_MAN", "PAINTER", "BABY", "FAM_DAD", "FAM_MUM", "FAM_TEEN"]
elif "--ep7" in sys.argv:
    order = ["HUSBAND", "HIS_WIFE", "LITTLE_SON", "MOTHER", "OLD_FRIEND", "CLERK", "DATE_M", "DATE_W"]
elif "--ep6" in sys.argv:
    order = ["GARDENER", "JOURNALIST", "CITIZEN_A", "CITIZEN_B", "INFLUENCER"]
elif "--ep5" in sys.argv:
    order = ["ELDER", "SCIENTIST", "LEADER_1", "LEADER_2", "YOUNG_1", "YOUNG_2"]
elif "--ep4" in sys.argv:
    order = ["ASTRONAUT", "DAUGHTER", "DAUGHTER_TEEN", "DAUGHTER_ADULT", "DAUGHTER_OLD", "GUIDE", "FUTURE_1", "FUTURE_2"]
elif "--ep3" in sys.argv:
    order = ["SMITH", "SMITH_NOW", "PROF", "SON", "PASSER_1", "PASSER_2"]
elif "--ep2" in sys.argv:
    order = ["DAD", "GIRL", "VENDOR", "BULLY", "MANAGER", "DAD_YOUNG", "DAD_KID", "KID_A", "KID_B"]
gap = 4.4 if len(order) <= 7 else 5.0
xs = [(i - (len(order) - 1) / 2) * gap for i in range(len(order))]
expr = {"LAST_MAN": dict(mouth="smile", brows="soft"), "SELLER": dict(mouth="neutral", brows="soft"), "MEM_CLERK": dict(mouth="smile", brows="neutral"),
        "OLD_MUM": dict(mouth="big_smile", brows="soft"), "BUYER": dict(mouth="smile", brows="raised"),
        "ELDER": dict(mouth="neutral", brows="soft"), "SCIENTIST": dict(mouth="big_smile", brows="raised"),
        "LEADER_1": dict(mouth="flat"), "LEADER_2": dict(mouth="flat"), "YOUNG_1": dict(mouth="neutral"),
        "YOUNG_2": dict(mouth="neutral"), "GARDENER": dict(mouth="smile", brows="soft"),
        "JOURNALIST": dict(mouth="smile", brows="raised"), "CITIZEN_A": dict(mouth="neutral"),
        "CITIZEN_B": dict(mouth="neutral"), "INFLUENCER": dict(mouth="big_smile", brows="raised"),
        "HUSBAND": dict(mouth="smile", brows="soft"), "HIS_WIFE": dict(mouth="smile", brows="soft"),
        "LITTLE_SON": dict(mouth="big_smile", brows="raised"), "MOTHER": dict(mouth="smile", brows="soft"),
        "OLD_FRIEND": dict(mouth="smile", brows="raised"), "CLERK": dict(mouth="flat"), "DATE_M": dict(mouth="smile"),
        "DATE_W": dict(mouth="neutral"), "YOUNG_MAN": dict(mouth="smile", brows="soft"),
        "PAINTER": dict(mouth="big_smile", brows="raised"), "BABY": dict(mouth="smile", brows="soft"),
        "FAM_DAD": dict(mouth="neutral"), "FAM_MUM": dict(mouth="neutral"), "FAM_TEEN": dict(mouth="neutral"),
        "ASTRONAUT": dict(mouth="smile", brows="soft"), "DAUGHTER": dict(mouth="big_smile", brows="raised"),
        "DAUGHTER_TEEN": dict(mouth="smile"), "DAUGHTER_ADULT": dict(mouth="smile", brows="soft"),
        "DAUGHTER_OLD": dict(mouth="smile", brows="soft"), "GUIDE": dict(mouth="smile", brows="soft"),
        "FUTURE_1": dict(mouth="neutral"), "FUTURE_2": dict(mouth="open", brows="raised"),
        "SMITH": dict(mouth="neutral", brows="soft"), "SMITH_NOW": dict(mouth="smile", brows="soft"),
        "PROF": dict(mouth="smile", brows="soft"), "SON": dict(mouth="big_smile", brows="raised"),
        "PASSER_1": dict(mouth="neutral"), "PASSER_2": dict(mouth="neutral"),
        "MAN": dict(mouth="neutral"), "WIFE": dict(mouth="smile"), "BOSS": dict(mouth="flat", brows="angry"),
        "FRIEND": dict(mouth="smile"), "BOY": dict(mouth="big_smile", brows="raised"),
        "COWORKER_1": dict(mouth="neutral"), "COWORKER_2": dict(mouth="smile"),
        "DAD": dict(mouth="smile", brows="soft"), "GIRL": dict(mouth="smile", brows="raised"),
        "VENDOR": dict(mouth="neutral", brows="soft"), "BULLY": dict(mouth="frown", brows="angry"),
        "MANAGER": dict(mouth="flat"), "DAD_YOUNG": dict(mouth="smile", brows="soft"),
        "DAD_KID": dict(mouth="smile"), "KID_A": dict(mouth="big_smile"), "KID_B": dict(mouth="big_smile")}
for who, x in zip(order, xs):
    rig = cast.build(who, (x, 0, 0), 0.0, expr[who])
    rig["arm_l"].rotation_euler = (0, -0.06, 0)
    rig["arm_r"].rotation_euler = (0, 0.06, 0)
    rig["head"].rotation_euler = (0, 0, 0.12 if x < 0 else -0.12)

if "--ep5" in sys.argv:
    dog = cast.build_dog("DOG", (xs[-1] + gap, 0.5, 0), -0.5)
    xs = xs + [xs[-1] + gap]
    order = order + ["DOG"]
    expr["DOG"] = {}
    cast.CAST["DOG"] = dict(label="His old dog", top=cast.DOG["fur"], legs=cast.DOG["belly"],
                            shoes=cast.DOG["grey"], hair=cast.DOG["collar"])

# studio floor + backdrop (one curved-looking sweep made of floor and wall)
floor = cast.block("floor", (90, 120, 0.2), (0, 0, -0.1), cast.mat_plastic((214, 218, 226), rough=0.6, coat=0), bevel=0)
wall = cast.block("wall", (60, 0.2, 30), (0, 9, 14), cast.mat_plastic((206, 212, 222), rough=0.7, coat=0), bevel=0)

def light(kind, loc, rot, energy, size=6, color=(1, 1, 1)):
    bpy.ops.object.light_add(type=kind, location=loc, rotation=rot)
    bpy.context.object.visible_camera = False
    l = bpy.context.object.data
    l.energy = energy
    l.color = color
    if kind == "AREA":
        l.size = size
    return l

light("AREA", (-12, -18, 15), (math.radians(55), 0, math.radians(-34)), 11000, 9, (1.0, 0.95, 0.88))
light("AREA", (16, -14, 8), (math.radians(65), 0, math.radians(48)), 2600, 12, (0.88, 0.94, 1.0))
light("AREA", (0, 6, 16), (math.radians(-30), 0, 0), 3000, 14)
w = bpy.data.worlds.new("w"); sc.world = w
w.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.78, 0.85, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.35

bpy.ops.object.camera_add(location=(0, -44, 5.4), rotation=(math.radians(89), 0, 0))
cam = bpy.context.object
cam.data.lens = 46 if len(order) <= 7 else 36
sc.camera = cam
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 64
sc.cycles.use_denoising = True
sc.view_settings.view_transform = "Standard"
sc.view_settings.exposure = -0.55
sc.render.resolution_x, sc.render.resolution_y = 2400, 1200
sc.render.filepath = out
bpy.ops.render.render(write_still=True)

# labels
im = Image.open(out).convert("RGB")
d = ImageDraw.Draw(im)
f1 = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", 34 if len(order) <= 7 else 27)
f2 = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Medium.otf", 22)
W = im.width
fov_w = 44 * 36 / cam.data.lens  # visible width at distance 36 for a 36 mm sensor
for who, x in zip(order, xs):
    px = W / 2 + x / fov_w * W
    sp = cast.CAST[who]
    lab = sp["label"]
    tw = d.textlength(lab, font=f1)
    d.text((px - tw / 2, 1060), lab, font=f1, fill=(30, 32, 40))
    sw = [sp["top"], sp["legs"], sp["shoes"], sp["hair"]] + ([sp["cap"]] if "cap" in sp else [])
    x0 = px - len(sw) * 34 / 2
    for i, c in enumerate(sw):
        d.rounded_rectangle([x0 + i * 34, 1112, x0 + i * 34 + 28, 1140], 6, fill=c, outline=(40, 40, 46), width=2)
im.save(out)
print("saved", out)
