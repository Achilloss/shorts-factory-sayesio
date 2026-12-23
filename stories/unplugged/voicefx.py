"""Trim, level and colour one spoken line; measure the mouth movement and the word times for the captions."""
import difflib
import json
import re
import subprocess

import numpy as np
import soundfile as sf

import dsl

SR = 24000
LOUD = {"whispering": 0.55, "angry": 1.18, "furious": 1.25, "fear": 1.12, "crying": 0.85, "sad": 0.85}


# how fast each person talks compared with the raw take; pitch stays the same
TEMPO = {"ELIAS": 0.83, "SOLACE": 0.92, "NARR": 0.955, "NOAH": 0.96, "DAX": 0.93, "HALE": 0.93, "KANE": 0.88, "OLDMAN": 0.93, "MARA": 0.96, "WARDEN": 0.95}


def stretch(x, k):
    """k < 1 is slower."""
    if abs(k - 1) < 0.005:
        return x
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"atempo={k}", "-f", "f32le", "-"],
                       input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).astype(float)


def _filt(x, lo=None, hi=None):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = np.ones_like(f)
    if lo:
        g *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4)
    if hi:
        g *= 1 / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * g, len(x))


def _room(x, wet, dec, seed=3):
    r = np.random.default_rng(seed)
    n = int(dec * SR)
    ir = r.standard_normal(n) * np.exp(-np.arange(n) / (dec * SR / 6.0))
    ir = _filt(ir, 200, 5000)
    ir /= np.sqrt((ir ** 2).sum())
    N = len(x) + n
    w = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)
    y = np.zeros(N)
    y[:len(x)] = x
    return y + w * wet


def colour(who, ln, x):
    t = np.arange(len(x)) / SR
    if who == "SOLACE" or ln.get("ai"):       # calm voice in the ear: a soft double, a little air
        d = int(0.011 * SR)
        y = x * 0.85
        y[d:] += 0.35 * x[:-d]
        x = _filt(y, 130, 9000)
        x = _room(x, 0.5 if ln.get("room") else 0.14, 0.9 if ln.get("room") else 0.5)
    elif who == "MASK":                       # a hijacked loudspeaker
        x = _filt(np.tanh(x * 5) * 0.42, 260, 3800)
        x = _room(x * (1 + 0.12 * np.sin(2 * np.pi * 31 * t)), 0.55, 1.1)
    elif who == "WARDEN":
        x = 0.62 * x + 0.5 * x * np.sin(2 * np.pi * 52 * t)
        x = _room(_filt(np.tanh(x * 2.4) * 0.6, 90, 5200), 0.3, 0.5)
    elif who in ("ANCHOR",):
        x = _filt(x, 220, 6500)
    elif who == "CHORUS":
        x = _room(x, 0.45, 1.2)
    elif who == "NARR":
        x = _filt(x, 60, None)
    else:
        x = _room(x, 0.12 if not ln.get("room") else 0.45, 0.45)
    return x


def one(raw, ws):
    x, sr = sf.read(raw)
    assert sr == SR
    env = np.abs(x)
    th = 0.02 * env.max()
    on = np.where(env > max(th, 0.004))[0]
    a = max(0, on[0] - int(0.03 * SR))
    e = on[-1] + int(0.06 * SR)
    if ws:                                    # anything long after the last word is an artefact
        e = min(e, int((ws[-1][2] + 0.3) * SR))
    x = x[a:min(len(x), e)].copy()
    n = int(0.05 * SR)
    x[-n:] *= np.linspace(1, 0, n)
    return x, a / SR


def finish(ln, res, k):
    parts = [(one(r, ws), ws) for _, ws, r, _ in res]
    k_ = TEMPO.get(ln["who"], 1.0) * ln.get("speed", 1.0)
    parts = [((stretch(p[0], k_), p[1]), w) for p, w in parts]
    n = max(len(p[0][0]) for p in parts)
    x = np.zeros(n)
    for i, ((p, _), _) in enumerate(parts):
        x[:len(p)] += p / np.sqrt((p ** 2).mean()) * 0.1
    off, ws = parts[0][0][1], parts[0][1]
    act = np.abs(x) > 0.05 * np.abs(x).max()
    x = x / np.sqrt((x[act] ** 2).mean()) * 0.13
    tg = dsl.tags(ln["text"])
    x = x * min([LOUD[t] for t in tg if t in LOUD] or [1.0])if any(LOUD.get(t, 1) < 1 for t in tg) else x * max([LOUD.get(t, 1.0) for t in tg] or [1.0])
    dur = len(x) / SR
    h = SR // dsl.FPS
    ev = np.array([np.sqrt((x[i:i + h] ** 2).mean()) for i in range(0, len(x), h)])
    ev = ev / (np.percentile(ev, 95) + 1e-9)
    q = [0.0 if v < 0.16 else 0.35 if v < 0.55 else 0.9 for v in ev]
    for i in range(1, len(q) - 1):            # no single-frame flicker
        if q[i] != q[i - 1] and q[i] != q[i + 1]:
            q[i] = q[i - 1]
    y = colour(ln["who"], ln, x)
    pk = np.abs(y).max()
    if pk > 0.95:
        y *= 0.95 / pk
    sf.write(k + ".wav", y, SR)
    # caption words from the script, timed by the words that were heard
    words = dsl.caption(ln["text"]).split()
    cl = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())  # noqa: E731
    heard = [(cl(w), max(0, s - off) / k_, max(0, e - off) / k_) for w, s, e in ws]
    A, H = [cl(w) for w in words], [h_[0] for h_ in heard]
    T = [None] * len(words)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, H, autojunk=False).get_opcodes():
        if tag == "equal":
            for i, j in zip(range(i1, i2), range(j1, j2)):
                T[i] = [heard[j][1], heard[j][2]]
        elif tag == "replace":
            s, e = heard[j1][1], heard[j2 - 1][2]
            for c, i in enumerate(range(i1, i2)):
                T[i] = [s + (e - s) * c / (i2 - i1), s + (e - s) * (c + 1) / (i2 - i1)]
    for i in range(len(T)):
        if T[i] is None:
            p = T[i - 1][1] if i and T[i - 1] else 0.0
            nx = next((z[0] for z in T[i + 1:] if z), dur)
            T[i] = [p, max(p + 0.08, min(nx, p + 0.4))]
    json.dump(dict(dur=dur, tempo=k_, env=q, words=[[w, round(min(a, dur), 3), round(min(b, dur), 3)] for w, (a, b) in zip(words, T)]), open(k + ".json", "w"))
