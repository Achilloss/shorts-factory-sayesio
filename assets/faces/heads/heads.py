"""Block-head pool: python3 assets/faces/heads/heads.py
Each hG_RC.png is one head on a pedestal (cut from the 3x2 grids in src/). Writes heads.json with the
whole head box (hair top .. chin, ear to ear) that becomes the full front of the cube head, plus
mouth line, eyes, expression landmarks (normalised to the box), skin and hair colours."""
import json, os, glob
import numpy as np
from PIL import Image
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(HERE, "..", "models", "face_landmarker.task")
det = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=MODEL), num_faces=1))
out = {}
for f in sorted(glob.glob(os.path.join(HERE, "h*_*.png"))):
    name = os.path.splitext(os.path.basename(f))[0]
    im = np.asarray(Image.open(f).convert("RGB")).astype(int); H, W = im.shape[:2]
    r = det.detect(mp.Image.create_from_file(f))
    if not r.face_landmarks: print("no face", name); continue
    p = np.array([(l.x * W, l.y * H) for l in r.face_landmarks[0]])
    bg = np.median(np.concatenate([im[:, :10], im[:, -10:]], 1), 1)[:, None, :]   # per-row backdrop (it has a gradient)
    mask = np.abs(im - bg).sum(-1) > 45
    # keep only the blob that holds the face: walk outwards from the face centre on every row
    cx = int(p[1][0]); keep = np.zeros_like(mask)
    for y in range(H):
        row = mask[y]
        if not row[cx]:
            continue
        l = cx
        while l > 0 and row[l - 1:l].any() or (l > 3 and row[l - 4:l].any()): l -= 1
        r_ = cx
        while r_ < W - 1 and row[r_ + 1] or (r_ < W - 4 and row[r_ + 1:r_ + 4].any()): r_ += 1
        keep[y, l:r_ + 1] = True
    mask = keep
    chin = p[152][1]
    y1 = int(min(H - 1, chin + (chin - p[10][1]) * 0.03))
    rows = np.where(mask[:y1].sum(1) > 25)[0]
    y0 = int(rows.min())
    cols = np.where(mask[y0:y1].sum(0) > (y1 - y0) * 0.12)[0]
    x0, x1 = int(cols.min()), int(cols.max())
    w, h = x1 - x0, y1 - y0
    n = lambda q: [round(float((q[0] - x0) / w), 4), round(float((q[1] - y0) / h), 4)]
    eyes = sorted([p[468], p[473]], key=lambda e: e[0])
    L = sorted([p[61], p[291]], key=lambda q: q[0])
    skin = np.median(np.concatenate([im[int(p[k][1]) - 4:int(p[k][1]) + 4, int(p[k][0]) - 4:int(p[k][0]) + 4].reshape(-1, 3) for k in (50, 280, 205, 425)]), 0)
    top = im[y0:y0 + max(6, int(h * 0.1)), x0 + w // 4:x1 - w // 4].reshape(-1, 3); top = top[mask[y0:y0 + max(6, int(h * 0.1)), x0 + w // 4:x1 - w // 4].reshape(-1)]
    hair = np.median(top, 0) if len(top) else skin
    out[name] = dict(file=os.path.relpath(f, os.path.join(HERE, "..")), box=[x0, y0, x1, y1],
                     mouth=round(float(((p[13][1] + p[14][1]) / 2 - y0) / h), 4), eyes=[n(e) for e in eyes],
                     lm=dict(mc=[n(L[0]), n(L[1])], bi=sorted([n(p[55]), n(p[285])]), bo=sorted([n(p[46]), n(p[276])])),
                     skin="#%02x%02x%02x" % tuple(int(v) for v in skin), hair="#%02x%02x%02x" % tuple(int(v) for v in hair))
json.dump(out, open(os.path.join(HERE, "heads.json"), "w"), indent=1)
print(len(out), "heads")
