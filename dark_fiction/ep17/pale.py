# the twin who gave away his luck: drained of colour, grey-blue skin (run after engine/faces.py)
import numpy as np, json
from PIL import Image
for v in ("twin", "twin_anger", "twin_fear"):
    p = f"ep17/build/faces/{v}.png"; a = np.asarray(Image.open(p).convert("RGBA")).astype(np.float32) / 255
    rgb = a[..., :3]; g = (rgb @ np.array([0.3, 0.59, 0.11]))[..., None]
    out = 0.22 * rgb + 0.78 * g; out = out * 0.78 + 0.2 * np.array([0.82, 0.88, 0.95]); out = np.clip((out - 0.5) * 1.12 + 0.5, 0, 1)
    a[..., :3] = out; Image.fromarray((a * 255).astype(np.uint8)).save(p)
fj = "ep17/build/faces/faces.json"; F = json.load(open(fj)); F["twin"]["skin"] = "#b8bec6"; F["twin"]["hair"] = F["twin"]["scalp"] = "#5a5e64"; json.dump(F, open(fj, "w"))
print("pale")
