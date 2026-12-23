"""Speak every line of an episode with Chatterbox Turbo (runs in the voice environment).
  python tts.py ep1      writes <key>.raw.wav for lines that have none; keeps trying until the voice matches its owner."""
import glob
import importlib
import json
import os
import sys
import time
import warnings

warnings.filterwarnings("ignore")
os.environ["TQDM_DISABLE"] = "1"
os.environ["HF_HUB_OFFLINE"] = "1"
import librosa  # noqa: E402
import numpy as np  # noqa: E402
import soundfile as sf  # noqa: E402
import torch  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dsl  # noqa: E402

CHORUS = ["OLD", "ANNA", "BEN", "SOLACE"]
ALIAS = {"MASK": "DAX", "OLDMAN": "OLD", "KID2": "KID", "BABY": "KID", "HOOD": "LEO", "BROTHER": "PASSER"}


def main():
    ep = importlib.import_module(sys.argv[1]).EP
    jobs = []
    seen = set()
    for sc in ep["scenes"]:
        for b in sc["beats"]:
            for ln in b["lines"]:
                k = dsl.line_key(ln)
                bad = os.path.join(dsl.voice_dir(), k + ".bad")
                tries = json.load(open(bad)) if os.path.exists(bad) else []
                whos = CHORUS if ln["who"] == "CHORUS" else [ln["who"]]
                for w in whos:
                    out = os.path.join(dsl.voice_dir(), k + (f".{w}" if ln["who"] == "CHORUS" else "") + ".raw.wav")
                    if not os.path.exists(out) and out not in seen:
                        seen.add(out)
                        jobs.append((ALIAS.get(w, w), ln, out, len(tries)))
    if not jobs:
        print("nothing to speak"); return
    jobs.sort(key=lambda j: j[0])
    torch.set_num_threads(len(os.sched_getaffinity(0)))
    from chatterbox.tts_turbo import ChatterboxTurboTTS
    m = ChatterboxTurboTTS.from_local(glob.glob(os.path.expanduser(
        "~/.turkce-ses/hf/hub/models--ResembleAI--chatterbox-turbo/snapshots/*/"))[0], "cpu")
    cur, ref = None, None
    emb = lambda w16: m.ve.embeds_from_wavs([w16], sample_rate=16000).mean(0)  # noqa: E731
    for i, (who, ln, out, tries) in enumerate(jobs):
        if who != cur:
            rp = os.path.join(dsl.CACHE, "ref", who + ".wav")
            m.prepare_conditionals(rp, exaggeration=0.0)
            ref, cur = emb(librosa.load(rp, sr=16000)[0]), who
        best = None
        t0 = time.time()
        for a in range(3):
            torch.manual_seed(11 + 101 * ln.get("seed", 0) + 17 * tries + 7 * a)
            w = m.generate(ln["text"], temperature=ln.get("temp", 0.75))[0].numpy()
            e = emb(librosa.resample(w, orig_sr=m.sr, target_sr=16000))
            sim = float(e @ ref / np.linalg.norm(e) / np.linalg.norm(ref))
            n = len(dsl.caption(ln["text"]).split())
            ok = 0.12 * n < len(w) / m.sr < 1.6 + 0.62 * n
            score = sim - (0 if ok else 0.3)
            if best is None or score > best[0]:
                best = (score, w)
            if score > (0.80 if n > 3 else 0.7):
                break
        sf.write(out, best[1], m.sr)
        print(f"{i + 1}/{len(jobs)} {who} sim {best[0]:.2f} tries {a + 1} {len(best[1]) / m.sr:.1f}s in {time.time() - t0:.0f}s | {ln['text'][:60]}", flush=True)


main()
