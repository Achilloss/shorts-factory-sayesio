"""Face textures for an episode from the face pool: python3 engine/faces.py epNN
Reads epNN/cast.json {"cast": {name: {"pool": "g4_12", ...}}} and writes epNN/build/faces/
{name}.png (neutral, smile removed), {name}_fear.png, {name}_anger.png and faces.json."""
import json, os, sys
import numpy as np
from scipy.ndimage import map_coordinates
from PIL import Image, ImageFilter

DF = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FACES = os.path.join(DF, "..", "assets", "faces")
POOL = json.load(open(os.path.join(FACES, "pool.json")))
HEADS = json.load(open(os.path.join(FACES, "heads", "heads.json")))
ep = sys.argv[1]
CAST = json.load(open(os.path.join(DF, ep, "cast.json")))["cast"]
OUT = os.path.join(DF, ep, "build", "faces"); os.makedirs(OUT, exist_ok=True)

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
        for (px, py) in (lm["mc"] if grp in ("mc", "mcup") else lm[grp]):
            if grp == "mcup": py -= .06
            sgn = 1 if px < .5 else -1
            g = np.exp(-(((xx - px * w) / w) ** 2 + ((yy - py * h) / h) ** 2) / (2 * sg ** 2))
            dx += g * sgn * ix * w; dy += g * iy * h
    out = np.stack([map_coordinates(rgba[..., c].astype(np.float64), [yy - dy, xx - dx], order=1, mode="nearest") for c in range(4)], -1)
    return np.clip(out, 0, 255).astype(np.uint8)


meta = {}
faces_needed = {}
for name, c in CAST.items():
    if "pool" in c: faces_needed[c.get("face", name)] = c["pool"]
    if "head" in c: faces_needed[c.get("face", name)] = c["head"]


def block_head(name, hid):
    """the whole photographed head becomes the cube's front: every row of the head is stretched to the
    full width, so hair, ears, cheeks and jaw fill the square edge to edge with no backdrop left"""
    from scipy.ndimage import binary_fill_holes, label, median_filter, uniform_filter1d
    p = HEADS[hid]
    src = np.asarray(Image.open(os.path.join(FACES, p["file"])).convert("RGB")).astype(float)
    x0, y0, x1, y1 = p["box"]
    bg = np.median(np.concatenate([src[:, :10], src[:, -10:]], 1), 1)[:, None, :]
    crop = src[y0:y1, x0:x1]; h, w = crop.shape[:2]
    m = np.abs(crop - bg[y0:y1]).sum(-1) > 45
    lab, n = label(m); big = np.argmax(np.bincount(lab.ravel())[1:]) + 1 if n else 0
    m = binary_fill_holes(lab == big)
    L = np.full(h, np.nan); R = np.full(h, np.nan)
    for y in range(h):
        xs = np.where(m[y])[0]
        if len(xs) > w * 0.2: L[y], R[y] = xs.min(), xs.max()
    ok = ~np.isnan(L); idx = np.arange(h)
    L = np.interp(idx, idx[ok], L[ok]); R = np.interp(idx, idx[ok], R[ok])
    L = uniform_filter1d(median_filter(L, 9), 7) + 2; R = uniform_filter1d(median_filter(R, 9), 7) - 2
    top = int(idx[ok][0])            # first head row: rows above it are dropped (hair starts at the top edge)
    bot = int(h * 0.95)             # the chin (the box ran 3% past it, into neck and pedestal)
    TW, TH = 600, 618                # cube front 1.32 x 1.36
    ty = top + (np.arange(TH) / (TH - 1)) * (bot - top)
    yy = np.repeat(ty[:, None], TW, 1)
    ly = np.interp(ty, idx, L); ry = np.interp(ty, idx, R)
    xx = ly[:, None] + (np.arange(TW)[None, :] / (TW - 1)) * (ry - ly)[:, None]
    rgb = np.stack([map_coordinates(crop[..., c], [yy, xx], order=1, mode="nearest") for c in range(3)], -1)
    im = Image.fromarray(rgb.clip(0, 255).astype(np.uint8))
    # landmarks into the stretched square
    def tr(q):
        px, py = q[0] * w, q[1] * h
        l, r = np.interp(py, idx, L), np.interp(py, idx, R)
        return [float((px - l) / (r - l)), float((py - top) / (bot - top))]
    lm = {k: [tr(q) for q in v] for k, v in p["lm"].items()}
    eyes = [tr(e) for e in p["eyes"]]
    mouth = (p["mouth"] * h - top) / (bot - top)
    yy2, xx2 = np.mgrid[0:TH, 0:TW]
    rx, ry_ = TW * 0.17, TH * 0.165
    cx_ = np.clip(np.maximum(rx - xx2, xx2 - (TW - 1 - rx)), 0, None) / rx
    cy_ = np.clip(np.maximum(ry_ - yy2, yy2 - (TH - 1 - ry_)), 0, None) / ry_
    a = np.clip((1 - np.sqrt(cx_ ** 2 + cy_ ** 2)) / 0.06, 0, 1)
    im.putalpha(Image.fromarray((a * 255).astype(np.uint8)))
    up = np.asarray(im)
    for ex, ops in EXPR.items():
        Image.fromarray(warp(up, lm, ops)).save(os.path.join(OUT, f"{name}{'' if ex == 'neutral' else '_' + ex}.png"))
    side = np.median(rgb[int(TH * 0.55):int(TH * 0.8), :8].reshape(-1, 3), 0)
    skin = "#%02x%02x%02x" % tuple(int(v) for v in side)
    meta[name] = dict(aspect=1.32 / 1.36, mouth=mouth, eyes=eyes, skin=skin, scalp=p["hair"], hair=p["hair"], block=True)
    print(name, hid)


for name, pid in faces_needed.items():
    if pid.startswith("h"):
        block_head(name, pid); continue
    p = POOL[pid]
    im = Image.open(os.path.join(FACES, p["file"])).convert("RGB")
    x0, y0, x1, y1 = p["box"]
    face = im.crop(p["box"]); w, h = face.size
    yy, xx = np.mgrid[0:h, 0:w]
    dx = np.minimum(xx, w - 1 - xx) / (w * 0.06); dy = np.minimum(yy, h - 1 - yy) / (h * 0.05)
    a = np.clip(np.minimum(dx, dy), 0, 1) ** 1.4
    # round the corners like the block head (radius 0.24 of a 1.32 x 1.36 head)
    rx, ry = w * 0.2, h * 0.19
    cx_ = np.clip(np.maximum(rx - xx, xx - (w - 1 - rx)), 0, None) / rx
    cy_ = np.clip(np.maximum(ry - yy, yy - (h - 1 - ry)), 0, None) / ry
    a = a * np.clip((1 - np.sqrt(cx_ ** 2 + cy_ ** 2)) / 0.08, 0, 1)
    px = np.asarray(face).astype(int)
    warm = np.clip((px[..., 0] - px[..., 2] - 18) / 14.0, 0, 1)
    border = (np.minimum(xx, w - 1 - xx) < w * 0.06) | (yy < h * 0.05)   # only the outer rim can show backdrop
    a = np.where(border, a * np.maximum(warm, 0.0), a)
    face.putalpha(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)))
    up = np.asarray(face.resize((w * 3, h * 3), Image.LANCZOS))
    for ex, ops in EXPR.items():
        Image.fromarray(warp(up, p["lm"], ops)).save(os.path.join(OUT, f"{name}{'' if ex == 'neutral' else '_' + ex}.png"))
    # head colour = the face's own edge tone (cheeks at both sides), so the cube and the face blend
    band = np.concatenate([np.asarray(im.crop((x0 + int(w * a), y0 + int(h * .5), x0 + int(w * b), y0 + int(h * .72)))).reshape(-1, 3) for a, b in ((.06, .14), (.86, .94))])
    warmpx = band[(band[:, 0].astype(int) - band[:, 2] > 12)]
    skin = (warmpx if len(warmpx) > 20 else band).mean(0)
    top = np.asarray(im.crop((x0 + int(w * .4), y0 + 4, x0 + int(w * .6), y0 + 20))).reshape(-1, 3).mean(0)
    meta[name] = dict(aspect=w / h, mouth=(p["mouth"] - y0) / h, eyes=[[(ex - x0) / w, (ey - y0) / h] for ex, ey in p["eyes"]],
                      skin="#%02x%02x%02x" % tuple(int(v) for v in skin), scalp="#%02x%02x%02x" % tuple(int(v) for v in top))
    print(name, pid)
json.dump(meta, open(os.path.join(OUT, "faces.json"), "w"))
