"""Episode 1 (BREATH): synthesize every line, write build/lines.json with durations and a 30 fps
mouth-open envelope per line (drives the jaw in the 3D scene)."""
import json, os, sys
import numpy as np
from scipy.io import wavfile

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "..", ".."))
from engine.tts import speak, SR  # noqa: E402

CAST = {
    "walter": dict(voice="en-US-ChristopherNeural", rate="-20%", pitch="-14Hz"),
    "kyle":   dict(voice="en-US-BrianNeural", rate="+4%", pitch="+2Hz"),
    "dana":   dict(voice="en-US-AvaNeural", rate="-6%", pitch="-2Hz"),
}
LINES = [
    ("L1", "walter", "There are three of you."),
    ("L2", "kyle", "I'm alone, old man."),
    ("L3", "walter", "I heard three sets of footsteps."),
    ("L4", "walter", "But only two of you are breathing."),
    ("L5", "kyle", "Shut up!"),
    ("L6", "walter", "Which one are you, son?"),
    ("L7", "walter", "The one who isn't breathing?"),
    ("L8", "dana", "Who is the old man talking to?"),
    ("L9", "walter", "Not you."),
]
FPS = 30

out = os.path.join(ROOT, "build")
os.makedirs(out, exist_ok=True)
meta = {}
for key, who, text in LINES:
    a, words = speak(text, **CAST[who])
    wavfile.write(os.path.join(out, f"{key}.wav"), SR, a.astype(np.float32))
    hop = SR // FPS
    env = [float(np.sqrt(np.mean(a[i:i + hop] ** 2))) for i in range(0, len(a), hop)]
    m = max(env) or 1
    env = [round(min(1.0, (e / m) ** 0.7 * 1.15), 3) for e in env]
    meta[key] = dict(who=who, text=text, dur=round(len(a) / SR, 3), env=env)
    print(key, who, f"{len(a)/SR:.2f}s", text)
json.dump(meta, open(os.path.join(out, "lines.json"), "w"), ensure_ascii=False)
