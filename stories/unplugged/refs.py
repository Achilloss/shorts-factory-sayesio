"""One synthetic voice per character: a blend of Kokoro speakers read aloud once. Chatterbox then speaks every
line of that character from this same sample, so anger, laughter and whispers stay the same person."""
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from dsl import CACHE, ROOT  # noqa: E402

V = {  # speakers, speed, pitch
    "NARR": ({"am_fenrir": .55, "am_puck": .45}, 0.98, 1.02),
    "NOAH": ({"am_liam": .5, "am_eric": .3, "pm_alex": .2}, 0.96, 1.03),
    "MARA": ({"af_heart": .4, "af_kore": .35, "if_sara": .25}, 0.97, 0.98),
    "SOLACE": ({"bf_emma": .5, "bf_isabella": .3, "af_alloy": .2}, .90, .97),
    "DAX": ({"am_onyx": .5, "am_adam": .3, "bm_lewis": .2}, .96, .93),
    "ELIAS": ({"bm_george": .55, "am_santa": .25, "am_adam": .2}, .88, .95),
    "JUNO": ({"af_sky": .5, "af_jessica": .3, "af_nova": .2}, 1.03, 1.1),
    "KANE": ({"bm_daniel": .5, "am_michael": .3, "em_alex": .2}, .92, .95),
    "LEO": ({"am_echo": .5, "am_puck": .25, "hm_omega": .25}, .98, 1.05),
    "HALE": ({"am_michael": .5, "bm_george": .2, "am_adam": .3}, .92, 1.0),
    "WARDEN": ({"am_onyx": .6, "bm_lewis": .4}, .86, .86),
    "ANCHOR": ({"af_bella": .6, "af_sarah": .4}, 1.0, 1.02),
    "ANNA": ({"af_aoede": .6, "af_nova": .4}, 1.0, 1.04),
    "BEN": ({"am_echo": .6, "bm_fable": .4}, 1.0, 1.0),
    "KID": ({"af_sky": .6, "af_jessica": .4}, 1.0, 1.28),
    "OLD": ({"bm_lewis": .5, "am_santa": .5}, .86, .98),
    "GRAN": ({"bf_lily": .5, "bf_alice": .5}, .86, .95),
    "BAKER": ({"bm_fable": .5, "am_santa": .5}, .96, 1.0),
    "CARL": ({"am_puck": .5, "am_eric": .3, "bm_fable": .2}, 1.04, 1.06),
    "PASSER": ({"af_river": .5, "af_alloy": .5}, 1.0, 1.0),
    "VIOLIN": ({"ff_siwis": .3, "af_aoede": .4, "bf_emma": .3}, .94, 1.02),
    "MUM": ({"bf_isabella": .4, "af_sarah": .6}, .98, 1.0),
    "TEEN": ({"am_puck": .4, "am_echo": .6}, 1.0, 1.13),
    "TEACHER": ({"af_nicole": .2, "bf_alice": .5, "af_sarah": .3}, .95, 1.0),
}
TEXT = ("You know, I never really thought about it before. But that morning, everything felt different! I looked out of the "
        "window, and I just started to laugh. Can you believe that? It was the strangest, most wonderful feeling in the whole world.")


def main():
    d = os.path.join(CACHE, "ref")
    os.makedirs(d, exist_ok=True)
    todo = [k for k in V if not os.path.exists(os.path.join(d, k + ".wav"))]
    if not todo:
        return
    from kokoro_onnx import Kokoro
    R = os.path.join(ROOT, "cache", "kokoro")
    k = Kokoro(os.path.join(R, "kokoro-v1.0.onnx"), os.path.join(R, "voices-v1.0.bin"))
    for n in todo:
        blend, sp, p = V[n]
        st = sum(k.get_voice_style(v) * w for v, w in blend.items()).astype(np.float32)
        a, sr = k.create(TEXT, voice=st, speed=sp / p, lang="en-us")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(int(sr * p)), "-ac", "1", "-i", "-", "-ar", "24000",
                        os.path.join(d, n + ".wav")], input=np.asarray(a, np.float32).tobytes(), check=True)
        print("ref", n, round(len(a) / sr / p, 1), "s")


main()
