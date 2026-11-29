"""Sound design, fully synthesized with numpy/scipy (no samples, no downloads).

Layers: stadium crowd bed, minor-key drone, whooshes on every transition, sub-boom
impact on each rank reveal, bell ding on the stat, riser + huge hit for #1,
a pulse that restarts on every reveal, and sidechain ducking under the voice.
"""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100
rng = np.random.default_rng(7)


def _t(d):
    return np.arange(int(d * SR)) / SR


def _bp(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)


def _lp(x, fc, order=2):
    return sosfilt(butter(order, fc, btype="low", fs=SR, output="sos"), x)


def _hp(x, fc, order=2):
    return sosfilt(butter(order, fc, btype="high", fs=SR, output="sos"), x)


def _place(buf, snd, t0, gain=1.0):
    """Add (n,) or (n,2) sound into stereo buf at time t0 (clips at edges)."""
    i = int(t0 * SR)
    if snd.ndim == 1:
        snd = np.stack([snd, snd], 1)
    a, b = max(i, 0), min(i + len(snd), len(buf))
    if b > a:
        buf[a:b] += snd[a - i:b - i] * gain


def _norm(x, peak=1.0):
    m = np.max(np.abs(x)) or 1.0
    return x / m * peak


def reverb(x, wet=0.35, decay=1.1):
    n = int(decay * SR)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / (decay * SR / 5))
    ir = _lp(ir, 5000)
    tail = fftconvolve(x, ir)[:len(x)]
    return x * (1 - wet) + _norm(tail, np.max(np.abs(x))) * wet


def woodtok(f0=560, deep=False):
    """Full, clearly audible wooden "tok" (woodblock-like): audible on phone speakers, warm body."""
    t = _t(0.3)
    x = np.sin(2 * np.pi * f0 * t) * np.exp(-t / (0.06 if deep else 0.045))
    x += 0.45 * np.sin(2 * np.pi * f0 * 2.72 * t) * np.exp(-t / 0.018)      # wood overtone
    x += 0.7 * np.sin(2 * np.pi * (f0 / 3.5) * t) * np.exp(-t / 0.08)       # body / fullness
    x += _bp(rng.standard_normal(len(t)), 1500, 4000) * np.exp(-t / 0.004) * 0.15   # tiny attack
    x *= np.minimum(1, t / 0.0015)
    return reverb(_norm(_lp(x, 5000), 0.9), wet=0.12, decay=0.35)


def tock(f0=170, deep=False):
    """Soft, full "tok": warm low wooden thump with a falling pitch, no harsh highs."""
    t = _t(0.35)
    f = f0 * (0.72 + 0.28 * np.exp(-t / 0.025))               # quick downward settle
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (0.11 if deep else 0.085))
    knock = _bp(rng.standard_normal(len(t)), 700, 1800) * np.exp(-t / 0.006) * 0.25
    x = _lp(body + knock, 2200) * np.minimum(1, t / 0.002)
    return reverb(_norm(x, 0.8), wet=0.12, decay=0.4)


def blink(f0=1320, double=False):
    """Short, bright "blink": quick upward glint + octave sparkle, tiny room. Easy on the ear."""
    def one(f):
        t = _t(0.28)
        glide = f * (1 + 0.12 * (1 - np.exp(-t / 0.012)))
        x = np.sin(2 * np.pi * np.cumsum(glide) / SR) * np.exp(-t / 0.055)
        x += 0.35 * np.sin(2 * np.pi * np.cumsum(glide * 2.0) / SR) * np.exp(-t / 0.03)
        return x * np.minimum(1, t / 0.002)
    x = one(f0)
    if double:                                   # "blink-blink" for the #1 reveal
        gap = int(0.09 * SR)
        y = one(f0 * 1.335)                      # a fourth up
        out = np.zeros(gap + len(y)); out[:len(x)] += x; out[gap:] += y
        x = out
    return reverb(_norm(x, 0.7), wet=0.15, decay=0.5)


def droplet(f0=520, d=0.6, deep=False):
    """Soft, round water-drop "bloop": fast upward pitch glide + warm low body + light reverb."""
    t = _t(d)
    glide = f0 * (1 + 1.6 * (1 - np.exp(-t / 0.035)))          # the drop's rising pitch
    tone = np.sin(2 * np.pi * np.cumsum(glide) / SR) * np.exp(-t / (0.11 if deep else 0.085))
    tone += 0.25 * np.sin(2 * np.pi * np.cumsum(glide * 2.01) / SR) * np.exp(-t / 0.05)
    body_f = 110 if deep else 150
    body = 0.55 * np.sin(2 * np.pi * body_f * t) * np.exp(-t / (0.16 if deep else 0.12))
    x = (tone + body) * np.minimum(1, t / 0.003)
    return reverb(_norm(x, 0.8), wet=0.22, decay=0.9)


# ---------------------------------------------------------------- one-shots
def whoosh(d=0.9, up=True):
    t = _t(d)
    out = np.zeros(len(t))
    centers = np.geomspace(250, 9000, 7)
    for k, fc in enumerate(centers):
        n = rng.standard_normal(len(t))
        band = _bp(n, fc * 0.7, min(fc * 1.4, 20000))
        pos = (k / (len(centers) - 1)) if up else 1 - k / (len(centers) - 1)
        env = np.exp(-((t / d - (0.15 + 0.7 * pos)) ** 2) / 0.012)
        out += band * env
    out *= np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.7
    return _norm(out, 0.9)


def boom(d=1.6):
    t = _t(d)
    f = 38 + 120 * np.exp(-t / 0.06)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.5)
    click = _lp(rng.standard_normal(len(t)), 3500) * np.exp(-t / 0.02) * 0.6
    sub = np.sin(2 * np.pi * 52 * t) * np.exp(-t / 0.9) * 0.5
    x = np.tanh(1.6 * (body + click + sub))
    return reverb(_norm(x, 0.95), wet=0.25, decay=1.0)


def bell(f0=880, d=1.4):
    t = _t(d)
    x = np.zeros(len(t))
    for r, a in [(1, 1), (2.76, 0.5), (5.4, 0.3), (8.93, 0.15)]:
        x += a * np.sin(2 * np.pi * f0 * r * t) * np.exp(-t / (0.5 / (0.6 + r * 0.25)))
    x *= np.minimum(1, t / 0.003)
    return reverb(_norm(x, 0.6), wet=0.3, decay=1.2)


def kick(d=0.28):
    t = _t(d)
    f = 42 + 95 * np.exp(-t / 0.035)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.11)


def hat(d=0.06):
    t = _t(d)
    return _hp(rng.standard_normal(len(t)), 7000) * np.exp(-t / 0.014)


def riser(d=3.0):
    t = _t(d)
    n = _bp(rng.standard_normal(len(t)), 600, 9000)
    env = (t / d) ** 2.2
    f = 220 * 2 ** (3 * t / d)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.35
    return _norm((n * 0.8 + tone) * env, 0.8)


def roar(d=3.0):
    t = _t(d)
    n = _bp(rng.standard_normal(len(t)), 350, 3200)
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.5
    wob = 0.75 + 0.25 * np.sin(2 * np.pi * 5.5 * t + 1.3)
    return _norm(n * env * wob, 0.9)


# ----------------------------------------------------------------- beds
def crowd_bed(total):
    n = int(total * SR)
    out = np.zeros((n, 2))
    for c in range(2):
        x = rng.standard_normal(n)
        x = _bp(x, 300, 2600) * 0.7 + _lp(x, 180) * 0.3
        lfo = 0.55 + 0.45 * _lp(rng.standard_normal(n), 0.6, 1)
        lfo /= np.max(np.abs(lfo))
        out[:, c] = x * (0.5 + 0.5 * lfo)
    return _norm(out, 0.5)


def drone(total):
    t = _t(total)
    x = np.zeros(len(t))
    for f, a in [(55, 1.0), (82.41, 0.6), (110, 0.5), (130.81, 0.35), (164.81, 0.25)]:
        for det in (-0.6, 0.0, 0.7):          # detuned saw-ish stack
            ph = 2 * np.pi * (f + det) * t
            x += a * (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph))
    x = _lp(x, 600)
    x *= 0.8 + 0.2 * np.sin(2 * np.pi * 0.17 * t)
    return _norm(x, 0.5)


# ---------------------------------------------------------------- mixing
def build(segments, voice, total):
    """segments: list of dict(start, dur, kind, rank). voice: mono float array.
    Returns stereo float32 (n,2) at 44.1 kHz."""
    n = int(total * SR)
    voice = np.pad(voice, (0, max(0, n - len(voice))))[:n]

    # ---- beds with energy curve rising toward #1
    energy = np.interp(np.arange(n) / SR, [s["start"] for s in segments] + [total],
                       [0.55 + 0.45 * i / max(1, len(segments) - 1) for i in range(len(segments))]
                       + [0.4])
    bed = crowd_bed(total) * 0.34 * energy[:, None]          # background atmosphere (louder)
    bed += drone(total)[:, None] * 0.22 * energy[:, None]

    sfx = np.zeros((n, 2))
    trans = np.zeros((n, 2))          # transition sounds: added after ducking so they stay audible
    for s in segments:
        t0, kind = s["start"], s["kind"]
        if kind == "rank":
            last = s["rank"] == 1
            _place(trans, woodtok(480 if last else 560, deep=last), t0, 0.62 if last else 0.55)   # "tok" transition (not ducked)
            _place(sfx, bell(880 if not last else 1320), s.get("stat_t", 1.55) + t0, 0.18 if not last else 0.28)
            # pulse that restarts on every reveal (tight to the impact)
            beat = 60 / 118
            k = 0
            while t0 + k * beat < t0 + s["dur"] - 0.1:
                g = (0.40 if k % 2 == 0 else 0.22) * (0.7 + 0.5 * (11 - s["rank"]) / 10)
                _place(sfx, kick(), t0 + k * beat, g)
                _place(sfx, hat(), t0 + k * beat + beat / 2, 0.10 + 0.1 * (10 - s["rank"]) / 10)
                k += 1
        elif kind == "hook":
            _place(trans, woodtok(560), t0 + 0.02, 0.5)
        elif kind == "outro":
            _place(sfx, bell(660), t0 + 0.1, 0.4)

    # ---- sidechain ducking: beds/sfx dip under the voice
    env = np.abs(voice)
    env = np.convolve(env, np.ones(int(0.06 * SR)) / int(0.06 * SR), mode="same")
    env = _lp(env, 6, 1)
    env = np.clip(env / (np.percentile(env, 95) + 1e-9), 0, 1)
    duck = 1 - 0.55 * env
    mix = (bed + sfx * 1.0) * duck[:, None]
    mix[:, 0] += voice
    mix[:, 1] += voice
    mix += trans

    # fade in/out, soft clip
    fi, fo = int(0.05 * SR), int(0.8 * SR)
    mix[:fi] *= np.linspace(0, 1, fi)[:, None]
    mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
    return np.tanh(mix * 0.9).astype(np.float32)
