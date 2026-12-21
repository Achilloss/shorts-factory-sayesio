"""Cut each character's face out of the user's reference renders and write a face texture
(RGBA, soft-edged so it blends into the cube head) plus metadata for the 3D scene."""
import json, os
import numpy as np
from scipy.ndimage import map_coordinates
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "..", "..", "assets", "characters")
OUT = os.path.join(ROOT, "build", "faces")
FACES = os.path.join(ROOT, "..", "..", "assets", "faces")
POOL = json.load(open(os.path.join(FACES, "pool.json")))   # heads from the face pool (assets/faces/landmarks.py)
os.makedirs(OUT, exist_ok=True)

# crop box (x0, y0, x1, y1) inside each 576x432 reference, mouth line y, eye centres
CHARS = {
    "kyle":  dict(src="kerem.png", box=(150, 62, 428, 372), mouth=310, eyes=[(222, 187), (352, 187)]),
    "walter": dict(src="yasli_adam.png", box=(152, 52, 428, 362), mouth=296, eyes=[(226, 178), (348, 178)]),
    "marge": dict(src="yasli_kadin.png", box=(150, 52, 428, 362), mouth=297, eyes=[(234, 185), (352, 185)]),
    "rick":  dict(pool="g4_12"),
    "dana":  dict(src="kadin.png", box=(150, 62, 428, 372), mouth=312, eyes=[(222, 190), (352, 190)]),
}

# facial landmarks, normalised to the crop: mouth corners, inner & outer brows (left, right)
LM = {
    "kyle":   dict(mc=[(.27, .787), (.72, .787)], bi=[(.38, .29), (.59, .28)], bo=[(.11, .30), (.88, .27)]),
    "walter": dict(mc=[(.26, .782), (.71, .782)], bi=[(.40, .31), (.59, .31)], bo=[(.12, .35), (.86, .30)]),
    "dana":   dict(mc=[(.275, .79), (.715, .79)], bi=[(.40, .29), (.60, .29)], bo=[(.09, .31), (.90, .30)]),
    "marge":  dict(mc=[(.29, .79), (.69, .787)], bi=[(.40, .315), (.59, .315)], bo=[(.11, .34), (.86, .32)]),
}
# expression = list of (landmark group, dx toward centre (+=inward), dy (+=down), sigma) in face units
NEUTRAL = [("mc", .018, .03, .055), ("mcup", 0, .014, .06)]
EXPR = {
    "neutral": NEUTRAL,
    "fear":  NEUTRAL + [("bi", -.004, -.034, .07), ("bo", 0, -.014, .07), ("mc", -.012, .014, .05)],
    "anger": NEUTRAL + [("bi", .016, .026, .06), ("bo", 0, -.006, .06), ("mc", .006, .01, .05)],
}


def warp(rgba, lm, ops):
    h, w = rgba.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    dx = np.zeros_like(xx); dy = np.zeros_like(yy)
    for grp, ix, iy, sg in ops:
        pts = lm["mc"] if grp in ("mc", "mcup") else lm[grp]
        for (px, py) in pts:
            if grp == "mcup": py -= .06
            sgn = 1 if px < .5 else -1
            cx, cy = px * w, py * h
            g = np.exp(-(((xx - cx) / w) ** 2 + ((yy - cy) / h) ** 2) / (2 * sg ** 2))
            dx += g * sgn * ix * w; dy += g * iy * h
    out = np.stack([map_coordinates(rgba[..., c].astype(np.float64), [yy - dy, xx - dx], order=1, mode="nearest") for c in range(4)], -1)
    return np.clip(out, 0, 255).astype(np.uint8)


for name, c in CHARS.items():
    if "pool" in c:
        p = POOL[c["pool"]]
        c.update(src=os.path.join(FACES, p["file"]), box=tuple(p["box"]), mouth=p["mouth"], eyes=[tuple(e) for e in p["eyes"]])
        LM[name] = {k: [tuple(v) for v in vs] for k, vs in p["lm"].items()}

meta = {}
for name, c in CHARS.items():
    im = Image.open(os.path.join(SRC, c["src"])).convert("RGB")
    x0, y0, x1, y1 = c["box"]
    face = im.crop(c["box"])
    w, h = face.size
    # soft rounded-rect alpha: opaque centre, ~14% feather to the edges
    yy, xx = np.mgrid[0:h, 0:w]
    dx = np.minimum(xx, w - 1 - xx) / (w * 0.14)
    dy = np.minimum(yy, h - 1 - yy) / (h * 0.12)
    a = np.clip(np.minimum(dx, dy), 0, 1) ** 1.4
    # key out the grey studio backdrop that shows in the corners around the rounded head
    px = np.asarray(face).astype(int)
    warm = np.clip((px[..., 0] - px[..., 2] - 18) / 14.0, 0, 1)
    border = np.clip(1 - np.minimum(dx * .14 / .3, dy * .12 / .3), 0, 1) > 0
    a = np.where(border, a * warm, a)
    alpha = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
    face.putalpha(alpha)
    up = np.asarray(face.resize((w * 3, h * 3), Image.LANCZOS))
    for ex, ops in EXPR.items():
        Image.fromarray(warp(up, LM[name], ops)).save(os.path.join(OUT, f"{name}{'' if ex == 'neutral' else '_' + ex}.png"))
    arr = np.asarray(im.crop((x0 + int(w * .12), y0 + int(h * .45), x0 + int(w * .22), y0 + int(h * .6))))
    skin = arr.reshape(-1, 3).mean(0)
    top = np.asarray(im.crop((x0 + int(w * .4), y0 + 4, x0 + int(w * .6), y0 + 20))).reshape(-1, 3).mean(0)
    meta[name] = dict(
        aspect=w / h,
        mouth=(c["mouth"] - y0) / h,                     # from top
        eyes=[[(ex - x0) / w, (ey - y0) / h] for ex, ey in c["eyes"]],
        skin="#%02x%02x%02x" % tuple(int(v) for v in skin),
        scalp="#%02x%02x%02x" % tuple(int(v) for v in top),
    )
    print(name, meta[name])
json.dump(meta, open(os.path.join(OUT, "faces.json"), "w"))
