"""Make the two images episode 4 shows inside the museum, from the cast itself:
  * ep4_footage.png - a wide frame of the hangar goodbye, aged like old video
  * ep4_portrait_<WHO>.png - studio portraits of his daughter at 6, 16, 40 and 85
python stories/blender/prep_ep4.py
"""
import math
import os
import random
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim  # noqa: E402
import cast  # noqa: E402
import world as W  # noqa: E402
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont  # noqa: E402

TEX = cast.TEX_DIR


def fresh(w, h, samples=24):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    cast._MATS.clear()
    W._M.clear()
    W._UNIT.clear()
    for k in [k for k in getattr(cast, "_UNIT", {})]:
        cast._UNIT.pop(k)
    W.setup_render(w, h, samples)


def footage():
    import shots_ep4 as S
    fresh(960, 540)
    up = S.shot_hug(10.0)
    up(3.0)
    cam = bpy.context.scene.camera
    cam.data.lens = 30
    W.aim(cam, (1.0, -14.0, 4.6), (1.0, 0.0, 3.2))
    raw = os.path.join(TEX, "ep4_footage_raw.png")
    bpy.context.scene.render.filepath = raw
    bpy.ops.render.render(write_still=True)
    im = Image.open(raw).convert("RGB")
    im = ImageEnhance.Color(im).enhance(0.7)
    im = ImageEnhance.Contrast(im).enhance(0.9)
    r, g, b = im.split()
    im = Image.merge("RGB", (r.point(lambda v: min(255, v + 12)), g, b.point(lambda v: max(0, v - 10))))
    im = im.filter(ImageFilter.GaussianBlur(0.8))
    rnd = random.Random(1)
    px = im.load()
    for _ in range(40000):
        x, y = rnd.randrange(im.width), rnd.randrange(im.height)
        n = rnd.randint(-22, 22)
        p = px[x, y]
        px[x, y] = tuple(max(0, min(255, c + n)) for c in p)
    d = ImageDraw.Draw(im)
    sl = Image.new("RGB", im.size, (0, 0, 0))
    mask = Image.new("L", im.size, 0)
    md = ImageDraw.Draw(mask)
    for y in range(0, im.height, 4):
        md.line([(0, y), (im.width, y)], fill=40, width=1)
    im = Image.composite(sl, im, mask)
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Medium.otf", 26)
    d.text((24, im.height - 44), "REC  2026.03.14  06:12", font=f, fill=(255, 236, 200))
    d.ellipse([im.width - 60, 24, im.width - 36, 48], fill=(220, 40, 40))
    im.save(os.path.join(TEX, "ep4_footage.png"))


def portrait(who, warm):
    fresh(512, 640)
    W.box("bg", (40, 1, 40), (0, 6, 10), W.mat_plaster(warm))
    W.box("floor", (40, 40, 1), (0, 0, -0.5), W.mat_plaster(warm))
    rig = cast.build(who, expr=dict(mouth="smile", brows="soft"))
    anim.stand_pose(rig, 0.0, breathe=False)
    sc = rig["scale"]
    head_z = 4.0 * sc + rig["H"] * 0.5
    W.area((-6, -10, head_z + 6), (math.radians(55), 0, math.radians(-30)), 900, 8, (1.0, 0.95, 0.88))
    W.area((8, -6, head_z + 2), (math.radians(70), 0, math.radians(50)), 300, 6, (0.9, 0.95, 1.0))
    W.camera((0, -9, head_z - 0.4), (0, 0, head_z - 0.8), lens=50)
    bpy.context.scene.view_settings.exposure = 0.0
    out = os.path.join(TEX, f"ep4_portrait_{who}.png")
    bpy.context.scene.render.filepath = out
    bpy.ops.render.render(write_still=True)
    im = Image.open(out).convert("RGB")
    im = ImageEnhance.Color(im).enhance(0.85)
    v = Image.new("L", im.size, 0)
    ImageDraw.Draw(v).ellipse([-80, -60, im.width + 80, im.height + 60], fill=255)
    v = v.filter(ImageFilter.GaussianBlur(60))
    im = Image.composite(im, Image.new("RGB", im.size, (40, 30, 24)), v)
    im.save(out)


if __name__ == "__main__":
    footage()
    for who, warm in (("DAUGHTER", (200, 170, 140)), ("DAUGHTER_TEEN", (170, 186, 196)),
                      ("DAUGHTER_ADULT", (190, 180, 160)), ("DAUGHTER_OLD", (176, 164, 150))):
        portrait(who, warm)
    print("prep done")
