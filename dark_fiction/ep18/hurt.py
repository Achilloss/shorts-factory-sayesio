# the copies left behind in every undone minute: bruised, cut, bleeding (run after engine/faces.py)
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import random
for k, seed, n in (("lead", 1, 3), ("c1", 2, 2), ("c2", 3, 4), ("crowd", 4, 3)):
    for v in ("", "_anger", "_fear"):
        p = f"ep18/build/faces/{k}{v}.png"; im = Image.open(p).convert("RGBA"); W, H = im.size; r = random.Random(seed)
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for i in range(n):   # bruises
            x, y, s = r.uniform(0.2, 0.8) * W, r.uniform(0.3, 0.75) * H, r.uniform(0.07, 0.13) * W
            d.ellipse([x - s, y - s * 0.7, x + s, y + s * 0.7], fill=(80, 24, 60, 85))
        lay = lay.filter(ImageFilter.GaussianBlur(W / 60)); d = ImageDraw.Draw(lay)
        x0 = r.uniform(0.3, 0.7) * W   # a cut on the forehead and the blood running down
        d.line([x0 - W * 0.06, H * 0.2, x0 + W * 0.05, H * 0.26], fill=(120, 10, 10, 230), width=max(3, W // 90))
        d.line([x0, H * 0.24, x0 + W * 0.01, H * 0.42], fill=(150, 14, 14, 200), width=max(4, W // 50))
        Image.alpha_composite(im, lay).save(p)
print("hurt")
