"""Listen back with Whisper: is every word there, is there anything extra? Trims, treats and measures each line.
  python check.py ep1    -> <key>.wav + <key>.json (duration, mouth envelope, word times). Bad takes are removed for a retry."""
import difflib
import glob
import importlib
import json
import os
import re
import sys

import numpy as np
from faster_whisper import WhisperModel

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dsl  # noqa: E402
import voicefx  # noqa: E402

norm = lambda s: re.sub(r"[^a-z0-9' ]", "", s.lower().replace("%", " percent").replace("-", " ")).split()  # noqa: E731
NUM = {"12": "twelve", "24": "twenty four", "4012": "four thousand and twelve", "41": "forty one", "9": "nine", "5": "five", "7": "seven",
       "40": "forty", "20": "twenty", "4": "four", "3": "three", "2": "two", "1": "one", "0": "zero", "6": "six", "8": "eight", "11": "eleven",
       "10": "ten", "ok": "okay", "mr": "mister", "15": "fifteen", "17": "seventeen", "39": "thirty nine", "61": "sixty one", "50": "fifty",
       "100": "one hundred", "300": "three hundred", "206": "two hundred and six", "94": "ninety four", "900": "nine hundred", "7": "seven", "30": "thirty", "90": "ninety", "14": "fourteen", "16": "sixteen", "13": "thirteen"}


def words(n):
    one = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
    ten = "- - twenty thirty forty fifty sixty seventy eighty ninety".split()
    return one[n] if n < 20 else ten[n // 10] + (" " + one[n % 10] if n % 10 else "")


def flat(ws):
    ws = re.sub(r"\b(\w+) 000\b", r"\1 thousand", " ".join(ws))                 # "48 000" -> 48 thousand
    ws = re.sub(r"\b(\w+) 0(\d\d)\b", lambda m: f"{m[1]} thousand and {int(m[2])}", ws)
    ws = re.sub(r"\b[1-9]\d?\b", lambda m: words(int(m[0])), ws).split()
    out = []
    for w in ws:
        w = w.replace(",", "")
        out += NUM.get(w, w).split()
    return out


def main():
    ep = importlib.import_module(sys.argv[1]).EP
    m = WhisperModel(glob.glob(os.path.expanduser("~/.turkce-ses/hf/hub/models--Systran--faster-whisper-small.en/snapshots/*"))[0],
                     device="cpu", compute_type="int8", cpu_threads=4)
    fails = 0
    for sc in ep["scenes"]:
        for b in sc["beats"]:
            for ln in b["lines"]:
                k = os.path.join(dsl.voice_dir(), dsl.line_key(ln))
                if os.path.exists(k + ".json"):
                    continue
                raws = sorted(glob.glob(k + "*.raw.wav"))
                if not raws:
                    continue
                want = flat(norm(dsl.caption(ln["text"])))
                res = []
                for r in raws:
                    segs, _ = m.transcribe(r, beam_size=4, word_timestamps=True, condition_on_previous_text=False,
                                           initial_prompt="Noah, Solace, Mara, Dax, Juno, Elias, Leo, Warden, Unplugged.")
                    ws = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
                    got = flat(norm(" ".join(w[0] for w in ws)))
                    q = difflib.SequenceMatcher(None, "".join(want), "".join(got)).ratio()
                    res.append((q, ws, r, " ".join(got)))
                q = min(r[0] for r in res)
                bad = json.load(open(k + ".bad")) if os.path.exists(k + ".bad") else []
                if q < (0.88 if len(want) > 3 else 0.7) and len(bad) < 4:
                    fails += 1
                    bad.append([q, res[0][3]])
                    json.dump(bad, open(k + ".bad", "w"))
                    for r in raws:
                        os.replace(r, r.replace(".raw.wav", f".take{len(bad)}.old"))
                    print(f"RETRY {q:.2f} {ln['who']}: {' '.join(want)} <> {res[0][3]}", flush=True)
                    continue
                if q < 0.88:
                    print(f"KEEP? {q:.2f} {ln['who']}: {' '.join(want)} <> {res[0][3]}", flush=True)
                voicefx.finish(ln, res, k)
    print("FAILS", fails)


main()
