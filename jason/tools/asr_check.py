"""Speech-recognition check: transcribe every voiced line of an episode with Whisper (small.en, ONNX)
and compare it with the script. A word the recogniser gets wrong is usually a word that is unclear.

usage: python3 asr_check.py EP [EP ...]      writes out/jason/asr_epNN.txt
"""
import os, re, sys, difflib
import numpy as np
from scipy.signal import resample_poly

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
import script, timeline, sound            # noqa: E402
import sherpa_onnx                        # noqa: E402

M = os.path.join(HERE, "..", "..", "cache", "asr", "sherpa-onnx-whisper-small.en")
OUT = os.path.join(HERE, "..", "..", "out", "jason")
NUM = {"0": "zero", "1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six", "7": "seven",
       "8": "eight", "9": "nine", "10": "ten", "20": "twenty", "37": "thirty seven"}


def norm(s):
    s = s.lower().replace("£", " pounds ").replace("%", " percent").replace("-", " ")
    s = re.sub(r"[^a-z0-9' ]", " ", s)
    return [NUM.get(w, w) for w in s.split()]


def recogniser():
    return sherpa_onnx.OfflineRecognizer.from_whisper(
        encoder=os.path.join(M, "small.en-encoder.int8.onnx"), decoder=os.path.join(M, "small.en-decoder.int8.onnx"),
        tokens=os.path.join(M, "small.en-tokens.txt"), language="en", task="transcribe", num_threads=4)


def check(num, rec):
    ep = [e for e in script.parse() if e["num"] == num][0]
    tl = timeline.build(ep)
    rows, tw, te = [], 0, 0
    for s in tl["shots"]:
        for e in s["events"]:
            if e["type"] != "line":
                continue
            a = resample_poly(np.asarray(e["audio"], np.float64), 1, sound.SR // 16000).astype(np.float32)
            st = rec.create_stream()
            st.accept_waveform(16000, a)
            rec.decode_stream(st)
            heard = st.result.text.strip()
            ref, hyp = norm(e["text"]), norm(heard)
            sm = difflib.SequenceMatcher(a=ref, b=hyp)
            errs = sum(max(i2 - i1, j2 - j1) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal")
            diffs = [f"'{' '.join(ref[i1:i2])}' -> '{' '.join(hyp[j1:j2])}'" for op, i1, i2, j1, j2 in sm.get_opcodes()
                     if op != "equal"]
            tw += len(ref)
            te += errs
            rows.append((e["who"], e["text"], heard, errs, len(ref), diffs))
    wer = te / max(tw, 1)
    lines = [f"EPISODE {num:02d}  word error rate {wer * 100:.1f}%  ({te} of {tw} words)", ""]
    for who, txt, heard, errs, n, diffs in rows:
        mark = "OK " if errs == 0 else "!! "
        lines.append(f"{mark}{who:<8} {txt}")
        if errs:
            lines.append(f"   heard    {heard}")
            lines.append(f"   diff     {'; '.join(diffs)}")
    path = os.path.join(OUT, f"asr_ep{num:02d}.txt")
    open(path, "w").write("\n".join(lines) + "\n")
    return wer, path


if __name__ == "__main__":
    r = recogniser()
    for n in [int(x) for x in sys.argv[1:]]:
        w, p = check(n, r)
        print(f"ep{n:02d}: WER {w * 100:.1f}%  -> {p}")
