# turns the killer's hair and beard white for the "old" face set (after 30 seconds that lasted a lifetime)
import numpy as np, sys
from PIL import Image, ImageFilter
for v in ("old", "old_anger", "old_fear"):
    p = f"ep15/build/faces/{v}.png"; im = Image.open(p).convert("RGBA"); a = np.asarray(im).astype(np.float32) / 255
    rgb = a[..., :3]; H, W = rgb.shape[:2]
    lum = rgb @ np.array([0.3, 0.59, 0.11]); sat = rgb.max(-1) - rgb.min(-1)
    yy, xx = np.mgrid[0:H, 0:W] / np.array([H, W])[:, None, None]
    eyes = ((yy > 0.33) & (yy < 0.5) & (xx > 0.18) & (xx < 0.82)) | ((yy > 0.6) & (yy < 0.82) & (xx > 0.3) & (xx < 0.7))
    wt = np.clip((0.37 - yy) / 0.09, 0, 1); ws = np.clip((0.15 - np.minimum(xx, 1 - xx)) / 0.05, 0, 1) * np.clip((0.56 - yy) / 0.1, 0, 1)
    m = np.clip(np.maximum(wt, ws) * np.clip((0.36 - lum) / 0.08, 0, 1), 0, 1) * (~eyes)
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32) / 255
    grey = (0.72 + 0.25 * (lum / 0.32))[..., None] * np.array([0.93, 0.93, 0.95])
    out = rgb * (1 - m[..., None]) + np.clip(grey, 0, 1) * m[..., None]
    # pale, tired skin
    out = out * 0.92 + 0.06 * np.array([0.8, 0.82, 0.86])
    a[..., :3] = np.clip(out, 0, 1); Image.fromarray((a * 255).astype(np.uint8)).save(p)
print("aged")
import json
fj = "ep15/build/faces/faces.json"; F = json.load(open(fj)); F["old"]["hair"] = F["old"]["scalp"] = "#d6d6da"; json.dump(F, open(fj, "w"))
