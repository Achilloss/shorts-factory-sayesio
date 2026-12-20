"""Make the portraits episode 5 hangs in the boardroom: the same two leaders, painted century after century.
  * ep5_portrait_<WHO>.png - studio portraits of LEADER_1 and LEADER_2 (unchanged faces, so the joke lands)
python stories/blender/prep_ep5.py   (run with Blender's bpy available)
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim  # noqa: E402
import cast  # noqa: E402
import world as W  # noqa: E402
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter  # noqa: E402
from prep_ep4 import fresh  # noqa: E402

TEX = cast.TEX_DIR


def portrait(who, warm):
    fresh(512, 640)
    W.box("bg", (40, 1, 40), (0, 6, 10), W.mat_plaster(warm))
    W.box("floor", (40, 40, 1), (0, 0, -0.5), W.mat_plaster(warm))
    rig = cast.build(who, expr=dict(mouth="flat", brows="neutral"))
    anim.stand_pose(rig, 0.0, breathe=False)
    sc = rig["scale"]
    head_z = 4.0 * sc + rig["H"] * 0.5
    W.area((-6, -10, head_z + 6), (math.radians(55), 0, math.radians(-30)), 900, 8, (1.0, 0.92, 0.82))
    W.area((8, -6, head_z + 2), (math.radians(70), 0, math.radians(50)), 260, 6, (0.9, 0.95, 1.0))
    W.camera((0, -9.5, head_z - 0.6), (0, 0, head_z - 1.0), lens=50)
    bpy.context.scene.view_settings.exposure = -0.1
    out = os.path.join(TEX, f"ep5_portrait_{who}.png")
    bpy.context.scene.render.filepath = out
    bpy.ops.render.render(write_still=True)
    im = Image.open(out).convert("RGB")
    im = ImageEnhance.Color(im).enhance(0.8)
    v = Image.new("L", im.size, 0)
    ImageDraw.Draw(v).ellipse([-90, -60, im.width + 90, im.height + 60], fill=255)
    v = v.filter(ImageFilter.GaussianBlur(60))
    im = Image.composite(im, Image.new("RGB", im.size, (36, 28, 22)), v)
    im.save(out)


if __name__ == "__main__":
    portrait("LEADER_1", (120, 92, 70))
    portrait("LEADER_2", (84, 96, 110))
    print("prep done")
