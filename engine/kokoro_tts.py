"""Local neural TTS with Kokoro (kokoro-onnx): a separate, blended voice for every character.

Blending two stock voices gives each character a timbre that is not one of the stock voices
everyone hears on Shorts. Word timings for karaoke captions are estimated from the audio itself:
pauses found in the waveform anchor the phrase boundaries, and words inside a phrase are spread
by syllable count.

  audio, words = speak_parts([{"who": "NARRATOR", "text": "..."}, {"who": "WIFE", "text": "..."}])
  -> float32 mono @ 44.1 kHz, [{"text", "start", "end"}, ...]
"""
import hashlib
import json
import os
import re
import subprocess

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
MODEL = os.path.join(ROOT, "cache", "kokoro", "kokoro-v1.0.onnx")
VOICES_BIN = os.path.join(ROOT, "cache", "kokoro", "voices-v1.0.bin")
CACHE = os.path.join(ROOT, "cache", "tts_kokoro")
os.makedirs(CACHE, exist_ok=True)
SR = 44100
KSR = 24000

# who -> (blend {stock voice: weight}, speed, pitch factor, language)
VOICES = {
    # calm, warm storyteller: deep and unhurried
    "NARRATOR": ({"am_fenrir": 0.55, "am_onyx": 0.45}, 0.94, 1.0, "en-us"),
    # the honest man: soft-spoken, a little tired
    "MAN": ({"am_puck": 0.6, "am_liam": 0.4}, 0.95, 0.98, "en-us"),
    # his wife: gentle, clear
    "WIFE": ({"af_aoede": 0.6, "af_kore": 0.4}, 0.96, 1.0, "en-us"),
    # the boss: crisp British, a bit clipped
    "BOSS": ({"bm_george": 0.65, "bm_daniel": 0.35}, 1.0, 1.0, "en-gb"),
    # best friend: brighter, quicker
    "FRIEND": ({"am_eric": 0.5, "am_echo": 0.5}, 1.03, 1.02, "en-us"),
    # the boy: light voice lifted in pitch
    "BOY": ({"af_sky": 0.5, "af_nova": 0.5}, 1.02, 1.16, "en-us"),
}

# gentle voice polish: remove rumble, a little presence, light compression
POLISH = ("highpass=f=70,equalizer=f=220:t=q:w=1:g=1.5,equalizer=f=3500:t=q:w=1.2:g=2.5,"
          "acompressor=threshold=-22dB:ratio=2.5:attack=8:release=150:makeup=2")

_K = None


def _kokoro():
    global _K
    if _K is None:
        from kokoro_onnx import Kokoro
        _K = Kokoro(MODEL, VOICES_BIN)
    return _K


def _style(blend):
    k = _kokoro()
    return sum(k.get_voice_style(v) * w for v, w in blend.items()).astype(np.float32)


def _ff(a, sr_in, extra=""):
    """Resample to 44.1k (and apply the polish chain) with ffmpeg."""
    chain = f"aresample={SR}:resampler=soxr" + ("," + extra if extra else "")
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr_in), "-ac", "1", "-i", "-",
                        "-af", chain, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"],
                       input=a.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).copy()


def synth(who, text):
    blend, speed, pitch, lang = VOICES[who]
    key = hashlib.md5(json.dumps([who, VOICES[who], text]).encode()).hexdigest()
    path = os.path.join(CACHE, key + ".f32")
    if os.path.exists(path):
        return np.fromfile(path, np.float32)
    a, sr = _kokoro().create(text, voice=_style(blend), speed=speed / pitch, lang=lang,
                             sentence_pause=0.32, clause_pause=0.12)
    # pitch > 1: synthesize slower, then play back faster -> higher voice at the intended tempo
    a = _ff(np.asarray(a, np.float32), int(round(sr * pitch)), POLISH)
    a.tofile(path)
    return a


# ----------------------------------------------------------- word timings
def _syll(w):
    w = re.sub(r"[^a-z]", "", w.lower())
    if not w:
        return 1
    n = len(re.findall(r"[aeiouy]+", w))
    if w.endswith("e") and n > 1 and not w.endswith(("le", "ee")):
        n -= 1
    return max(1, n)


def _speech_bounds(a):
    """Return (first sound, last sound, [internal pauses as (start, end)]) in seconds."""
    hop = int(0.01 * SR)
    n = len(a) // hop
    if n == 0:
        return 0.0, len(a) / SR, []
    e = np.sqrt(np.mean(a[: n * hop].reshape(n, hop) ** 2, axis=1))
    thr = max(1e-4, 0.06 * np.percentile(e, 95))
    on = e > thr
    idx = np.nonzero(on)[0]
    if len(idx) == 0:
        return 0.0, len(a) / SR, []
    first, last = idx[0], idx[-1]
    gaps, run = [], None
    for i in range(first, last + 1):
        if not on[i]:
            run = i if run is None else run
        elif run is not None:
            if i - run >= 9:  # >= 90 ms of quiet
                gaps.append((run * 0.01, i * 0.01))
            run = None
    return first * 0.01, (last + 1) * 0.01, gaps


def align(a, text):
    toks = text.split()
    t0, t1, gaps = _speech_bounds(a)
    # phrases end at punctuation
    phrases, cur = [], []
    for tk in toks:
        cur.append(tk)
        if tk[-1:] in ",.?!;:":
            phrases.append(cur); cur = []
    if cur:
        phrases.append(cur)
    # expected boundary times from syllable counts (+ a little for each pause), then snap each one
    # to the nearest real pause in the audio if there is one close enough
    syl = [sum(_syll(w) for w in ph) for ph in phrases]
    pause_w = 1.6
    tot = sum(syl) + pause_w * (len(phrases) - 1)
    chosen, acc, prev_end = [], 0.0, t0
    for i in range(len(phrases) - 1):
        acc += syl[i]
        exp = t0 + (t1 - t0) * (acc + pause_w * (i + 0.5)) / tot
        acc += pause_w
        win = 0.22 * (t1 - t0) / max(1, len(phrases) - 1) + 0.25
        cands = [g for g in gaps if g[0] > prev_end + 0.15 and abs((g[0] + g[1]) / 2 - exp) < win]
        if cands:
            g = min(cands, key=lambda g: abs((g[0] + g[1]) / 2 - exp) - 0.5 * (g[1] - g[0]))
        else:
            g = (exp - 0.05, exp + 0.05)
        chosen.append(g)
        prev_end = g[1]
    gaps = chosen
    spans, s = [], t0
    for g in gaps:
        spans.append((s, g[0])); s = g[1]
    spans.append((s, t1))
    words = []
    for ph, (a0, a1) in zip(phrases, spans):
        w = [_syll(x) for x in ph]
        tot = sum(w)
        acc = 0
        for tk, k in zip(ph, w):
            st = a0 + (a1 - a0) * acc / tot
            acc += k
            en = a0 + (a1 - a0) * acc / tot
            words.append(dict(text=tk, start=round(st, 3), end=round(en, 3)))
    return words


def speak_parts(parts, gap=0.38):
    """Synthesize consecutive lines (each in its speaker's voice) into one clip with word timings."""
    out, words, t = [], [], 0.0
    for i, p in enumerate(parts):
        a = synth(p["who"], p["text"])
        for w in align(a, p["text"]):
            words.append(dict(w, start=w["start"] + t, end=w["end"] + t, who=p["who"]))
        out.append(a)
        t += len(a) / SR
        if i < len(parts) - 1:
            g = p.get("gap", gap)
            out.append(np.zeros(int(g * SR), np.float32))
            t += g
    return np.concatenate(out), words
