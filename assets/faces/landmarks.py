"""Detect face landmarks for every head in pool/ and write pool.json: the crop box the cube-head
face texture uses, mouth line, eye centres and the expression landmarks (normalised to the crop).
Run after adding images to pool/:  python3 assets/faces/landmarks.py"""
import json, os, glob
import numpy as np
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(HERE, "models", "face_landmarker.task")
if not os.path.exists(MODEL):   # mediapipe face landmarker model (pip install mediapipe; needs libegl1)
    import urllib.request
    os.makedirs(os.path.dirname(MODEL), exist_ok=True)
    urllib.request.urlretrieve("https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task", MODEL)
det = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=MODEL), num_faces=1))
ASPECT = 278 / 310          # face plane width / height, as in episode 1
pool = {}
for f in sorted(glob.glob(os.path.join(HERE, "pool", "*.png"))):
    img = mp.Image.create_from_file(f)
    r = det.detect(img)
    if not r.face_landmarks:
        print("no face:", f); continue
    W, H = img.width, img.height
    p = np.array([(l.x * W, l.y * H) for l in r.face_landmarks[0]])
    eyes = [p[468], p[473]] if len(p) > 473 else [p[33:133].mean(0), p[362:463].mean(0)]
    eyes = sorted(eyes, key=lambda e: e[0])
    cheekL, cheekR = p[234], p[454]
    cx = (cheekL[0] + cheekR[0]) / 2
    w = (cheekR[0] - cheekL[0]) * 1.08
    h = w / ASPECT
    ey = (eyes[0][1] + eyes[1][1]) / 2
    y0 = ey - 0.40 * h; x0 = cx - w / 2
    box = [int(round(x0)), int(round(y0)), int(round(x0 + w)), int(round(y0 + h))]
    n = lambda q: [round(float((q[0] - x0) / w), 4), round(float((q[1] - y0) / h), 4)]
    mouth = (p[13][1] + p[14][1]) / 2
    L = sorted([p[61], p[291]], key=lambda q: q[0])
    pool[os.path.splitext(os.path.basename(f))[0]] = dict(
        file=os.path.relpath(f, HERE), box=box, mouth=int(round(mouth)),
        eyes=[[int(round(e[0])), int(round(e[1]))] for e in eyes],
        lm=dict(mc=[n(L[0]), n(L[1])], bi=sorted([n(p[55]), n(p[285])]), bo=sorted([n(p[46]), n(p[276])])))
json.dump(pool, open(os.path.join(HERE, "pool.json"), "w"), indent=1)
print(len(pool), "faces")
