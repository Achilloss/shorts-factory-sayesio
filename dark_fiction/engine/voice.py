"""Dialogue for an episode: python3 engine/voice.py epNN
Reads epNN/cast.json {"cast": {name: {"voice","rate","pitch"}}, "lines": [[id, who, text], ...]}
-> build/<id>.wav + build/lines.json (who, text, dur, 30 fps mouth envelope)."""
import json, os, sys
import numpy as np
from scipy.io import wavfile

DF = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(DF, ".."))
from engine.tts import speak, SR  # noqa: E402

ep = sys.argv[1]
C = json.load(open(os.path.join(DF, ep, "cast.json")))
out = os.path.join(DF, ep, "build"); os.makedirs(out, exist_ok=True)
FPS = 30
meta = {}
for key, who, text in C["lines"]:
    v = C["cast"][who]
    a, words = speak(text, voice=v["voice"], rate=v.get("rate", "+0%"), pitch=v.get("pitch", "+0Hz"))
    wavfile.write(os.path.join(out, f"{key}.wav"), SR, a.astype(np.float32))
    hop = SR // FPS
    env = [float(np.sqrt(np.mean(a[i:i + hop] ** 2))) for i in range(0, len(a), hop)]
    m = max(env) or 1
    meta[key] = dict(who=who, text=text, dur=round(len(a) / SR, 3), env=[round(min(1.0, (e / m) ** 0.7 * 1.15), 3) for e in env])
    print(key, who, f"{len(a)/SR:.2f}s", text)
json.dump(meta, open(os.path.join(out, "lines.json"), "w"), ensure_ascii=False)
