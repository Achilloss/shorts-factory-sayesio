"""Encode the captured low-poly 3D frames with captions and the shared audio."""
import os, cairo
from common import run, ROOT
from common import pill_caption as caption

FR = os.path.join(ROOT, "web3d", "frames")


def draw(c, t, f):
    p = os.path.join(FR, f"f{min(f, 164):04d}.png")
    s = cairo.ImageSurface.create_from_png(p)
    c.set_source_surface(s, 0, 0); c.paint()


run("1_low_poly_3d", draw, caption)
