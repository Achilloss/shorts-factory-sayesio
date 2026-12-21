"""Episode 1 (BREATH): trailer sound -> build/mix.wav (stereo 44.1k), on the SCREEN timeline.
scene.js cuts story time into a trailer (the EDIT list); every story-time cue and physics event is
mapped onto screen time here the same way, and dropped if its moment is cut out of the edit.
Sound: a quiet tension score (low pad + pulse that builds), soft effects, no booms or stings."""
import json, os, re
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve

ROOT = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(ROOT, "build")
SR = 44100
src = open(os.path.join(ROOT, "scene.js")).read()
CUE = {k: float(v) for k, v in re.findall(r"(L\d): ([\d.]+)", re.search(r"const CUE = \{(.*?)\}", src).group(1))}
EDIT = []
o = 0.0
for m in re.finditer(r"\{ d: ([\d.]+), s: ([\d.]+)(?:, sp: ([\d.]+))?(, black: true)?", re.search(r"const EDIT = \[(.*?)\n\];", src, re.S).group(1)):
    d, s, sp = float(m.group(1)), float(m.group(2)), float(m.group(3) or 1)
    EDIT.append(dict(d=d, s=s, sp=sp, o=o, black=bool(m.group(4)))); o += d
D = o
BLACK_O = next(e["o"] for e in EDIT if e["black"])


def out(ts):
    for e in EDIT:
        if e["s"] - 1e-6 <= ts < e["s"] + e["d"] * e["sp"]:
            return e["o"] + (ts - e["s"]) / e["sp"]
    return None


def entry_of(story_s):
    return next(e for e in EDIT if abs(e["s"] - story_s) < 1e-6)


LINES = json.load(open(os.path.join(B, "lines.json")))
events = json.load(open(os.path.join(B, "events.json"))) if os.path.exists(os.path.join(B, "events.json")) else []
CRASH = next((e["t"] for e in events if e["type"] == "crash"), 43.73)
REVEAL_O = entry_of(41.75)["o"]
GLASS = entry_of(31.6)
rng = np.random.default_rng(1)
N = int(D * SR)
music = np.zeros((N, 2)); sfx = np.zeros((N, 2)); vmix = np.zeros((N, 2))
t = np.arange(N) / SR


def t_(d): return np.arange(int(d * SR)) / SR
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], btype="band", fs=SR, output="sos"), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, btype="low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, btype="high", fs=SR, output="sos"), x)
def norm(x, p=1.0): m = np.max(np.abs(x)) or 1; return x / m * p
def db(x): return 10 ** (x / 20)


def place(snd, t0, gain, buf, pan=0.0):
    if t0 is None: return
    if snd.ndim == 1:
        snd = np.stack([snd * (1 - max(pan, 0)), snd * (1 + min(pan, 0))], 1)
    i = int(t0 * SR); a, b = max(i, 0), min(i + len(snd), N)
    if b > a: buf[a:b] += snd[a - i:b - i] * gain


def reverb(x, wet=0.3, decay=1.4, seed=3):
    r = np.random.default_rng(seed); n = int(decay * SR)
    ir = r.standard_normal(n) * np.exp(-np.arange(n) / (decay * SR / 6.5)); ir = lp(ir, 4500)
    y = fftconvolve(x, ir)[:len(x) + n // 2]
    o = np.zeros(len(y)); o[:len(x)] = x * (1 - wet)
    return o + norm(y, np.max(np.abs(x)) + 1e-9) * wet


# ================================================================ score
# intensity over the trailer: starts low, climbs, holds its breath in the glass, lifts at the
# reveal, then fades gently through the black ending (no hit at the end)
inten = np.interp(t, [0, 2, 9, 16.5, GLASS["o"], GLASS["o"] + GLASS["d"], REVEAL_O, REVEAL_O + 1.5, BLACK_O, BLACK_O + 1.6, D],
                  [0.45, 0.5, 0.6, 0.75, 0.65, 0.85, 1.0, 0.9, 0.75, 0.0, 0.0])
inten = lp(inten, 3)


def saw(f, ph=0.0, tt=t): return 2 * ((f * tt + ph) % 1) - 1


# pad: D minor (D2 A2 D3 F3) in slow detuned saws, low-passed, with a dissonant Eb3 creeping in
pad = np.zeros(N)
for f, a in [(73.42, 1), (110.0, .6), (146.83, .45), (174.61, .4)]:
    for det in (-0.15, 0.15):
        pad += a * saw(f * (1 + det / 100), rng.random())
eb = sum(saw(155.56 * (1 + d_ / 100), rng.random()) for d_ in (-0.12, 0.12)) * np.clip((t - 12) / 10, 0, 1) * 0.35
pad = norm(lp(pad + eb, 520, 4) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.09 * t)), 1)
place(np.stack([pad, np.roll(pad, 600)], 1) * (0.55 + 0.45 * inten)[:, None], 0, db(-26), music)

# pulse: muted low plucks on eighths, tempo rising 96 -> 126 bpm
notes = [73.42, 73.42, 110.0, 73.42, 87.31, 73.42, 110.0, 73.42]


def pluck(f, d=0.22):
    tt = t_(d)
    w = np.sign(np.sin(2 * np.pi * f * tt)) * 0.6 + np.sin(2 * np.pi * f * 2 * tt) * 0.3
    return lp(w, 900) * np.exp(-tt / 0.07) * np.minimum(1, tt / 0.004)


def bpm_at(k): return 96 + 30 * min(1, k / REVEAL_O)


k, i = 0.15, 0
while k < BLACK_O + 0.6:
    lvl = float(np.interp(k, t, inten))
    if lvl > 0.3:
        place(pluck(notes[i % 8]), k, db(-24) * (lvl - 0.2) * (1.25 if i % 8 == 0 else 1), music, pan=0.15 if i % 2 else -0.15)
    k += 60 / bpm_at(k) / 2; i += 1


# soft low kick on half notes from the middle on
def kick():
    tt = t_(0.35)
    return np.sin(2 * np.pi * 52 * tt * (1 - 0.4 * tt)) * np.exp(-tt / 0.09)


k = 0.15
while k < BLACK_O:
    place(lp(kick(), 140), k, db(-22) * float(np.interp(k, t, inten)), music)
    k += 60 / bpm_at(k) * 2

# quiet high string tremolo through the last act, gone by the end of the black
trem = sum(np.sin(2 * np.pi * f * t + rng.random() * 6) for f in (587.3, 622.3)) * (0.6 + 0.4 * np.sin(2 * np.pi * 11 * t))
trem_env = np.clip((t - (GLASS["o"] - 1)) / 6, 0, 1) * np.interp(t, [0, BLACK_O, BLACK_O + 1.4, D], [1, 1, 0, 0])
place(lp(trem, 2500) * trem_env * 0.5, 0, db(-34), music)


# soft air swell into the reveal (no hit)
def swell(d):
    tt = t_(d); return lp(rng.standard_normal(len(tt)), 1800) * (tt / d) ** 2 * np.exp(-np.maximum(0, tt - d + 0.25) / 0.12)


place(norm(swell(1.6), 1), REVEAL_O - 1.6, db(-30), music)

# ================================================================ effects (all soft)
room = norm(lp(hp(np.cumsum(rng.standard_normal(N)), 25), 260), 1)
wind = norm(bp(rng.standard_normal(N), 300, 900), 1) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.08 * t))
amb = (room * 0.6 + wind * 0.3) * np.interp(t, [0, 0.4, BLACK_O, BLACK_O + 0.8, D], [0, 1, 1, 0, 0])
place(np.stack([amb, np.roll(amb, 700)], 1), 0, db(-34), sfx)


def tick(f0):
    tt = t_(0.06)
    return np.sin(2 * np.pi * f0 * tt) * np.exp(-tt / 0.005) + 0.5 * bp(rng.standard_normal(len(tt)), 1500, 6000) * np.exp(-tt / 0.003)


for s in np.arange(0.5, 50, 1.0):
    o_ = out(s)
    if o_ is not None and o_ < BLACK_O:
        place(reverb(tick(2500 if int(s) % 2 else 2250), 0.25, 0.4), o_, db(-24) if o_ < 1.2 else db(-31), sfx, pan=-0.3)


def creak(d=1.1):
    tt = t_(d); f = 90 + 50 * np.sin(2 * np.pi * 0.7 * tt) + 30 * tt
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 9 * tt)))
    x = bp(x, 400, 2400) + 0.5 * bp(x, 900, 1300, 4)
    return x * np.minimum(1, tt / 0.05) * np.exp(-np.maximum(0, tt - d + 0.3) / 0.12)


place(reverb(norm(creak(), 1), 0.35, 1.2), out(0.55), db(-22), sfx, pan=-0.4)


def click():
    tt = t_(0.1)
    return bp(rng.standard_normal(len(tt)), 2500, 8000) * np.exp(-tt / 0.004) + 0.4 * np.sin(2 * np.pi * 1700 * tt) * np.exp(-tt / 0.01)


place(norm(click(), 1), out(18.25), db(-20), sfx); place(norm(click(), 1), out(18.42), db(-22), sfx)


def thud(f0=60, d=0.4):
    tt = t_(d)
    return np.sin(2 * np.pi * f0 * tt * (1 - 0.3 * tt)) * np.exp(-tt / 0.07) + 0.3 * lp(rng.standard_normal(len(tt)), 800) * np.exp(-tt / 0.02)


for s in (42.0, 42.45, 42.75):
    place(reverb(norm(thud(), 1), 0.2, 0.6), out(s), db(-26), sfx, pan=-0.1)
place(reverb(norm(thud(55, 0.5), 1), 0.25, 0.8), out(CRASH - 0.18), db(-21), sfx)


def shatter():
    tt = t_(1.3)
    x = hp(rng.standard_normal(len(tt)), 2500) * np.exp(-tt / 0.045)
    for _ in range(36):
        f0 = rng.uniform(2500, 7000); s0 = rng.uniform(0, 0.8)
        x += np.sin(2 * np.pi * f0 * tt) * np.exp(-np.maximum(0, tt - s0) / rng.uniform(0.02, 0.1)) * (tt >= s0) * rng.uniform(0.04, 0.18)
    return lp(x, 7000)


place(reverb(norm(shatter(), 1), 0.3, 1.1), out(CRASH), db(-19), sfx, pan=0.15)


# heartbeat inside the glass (soft, quickening)
def beat():
    tt = t_(0.5)
    return np.sin(2 * np.pi * 46 * tt) * np.exp(-tt / 0.06) + 0.6 * np.sin(2 * np.pi * 38 * (tt - 0.2)) * np.exp(-np.maximum(0, tt - 0.2) / 0.07) * (tt > 0.2)


k, bpm = GLASS["o"] + 0.2, 70
while k < GLASS["o"] + GLASS["d"] + 0.4:
    place(lp(beat(), 150), k, db(-17) * min(1, (k - GLASS["o"]) / 1.5 + 0.3), sfx); bpm += 7; k += 60 / bpm


# soft air whooshes into the hardest cuts
def whoosh(d=0.5):
    tt = t_(d); return bp(rng.standard_normal(len(tt)), 400, 3000) * np.sin(np.pi * tt / d) ** 2


for s in (4.5, 8.4, 17.6, 30.1, 40.35, 41.75):
    place(norm(whoosh(), 1), entry_of(s)["o"] - 0.3, db(-31), sfx)


# lamp: faint buzz and a soft click as it dies
def buzz(d):
    tt = t_(d); return bp(np.sign(np.sin(2 * np.pi * 100 * tt)) * 0.3 + np.sin(2 * np.pi * 200 * tt) * 0.2, 100, 2500)


place(buzz(0.5), out(48.7), db(-34), sfx, pan=0.35)
place(norm(click(), 1), out(49.25), db(-28), sfx, pan=0.35)

# ================================================================ dialogue
VOICE_FX = {"walter": dict(wet=0.16, gain=1.0, pan=0.1), "kyle": dict(wet=0.2, gain=0.95, pan=-0.1),
            "dana": dict(wet=0.12, gain=0.85, pan=-0.05)}
vo = np.zeros(N)
for key, c in CUE.items():
    o_ = out(c)
    if o_ is None: print("line cut:", key); continue
    sr, a = wavfile.read(os.path.join(B, f"{key}.wav")); a = a.astype(np.float64)
    who = LINES[key]["who"]; fx = VOICE_FX[who]
    if who == "dana": a = hp(a, 200)
    if who == "kyle": a = lp(hp(a, 150), 7000)
    y = reverb(norm(a, 0.9), fx["wet"], 0.9, seed=len(key)) * fx["gain"]
    i = int(o_ * SR); n = min(len(y), N - i)
    vo[i:i + n] += y[:n]
    place(y, o_, 1.0, vmix, pan=fx["pan"])

speech = norm(lp(np.abs(vo), 6), 1)
duck_m = 1 / (1 + 1.6 * speech)            # music dips ~4 dB under lines, never drops out
duck_s = 1 / (1 + 2.5 * speech)
# carve the voice band out of the music so it can sit louder without masking the lines
mus = music * db(10)
mus = mus - 0.5 * np.stack([bp(mus[:, 0], 900, 3500), bp(mus[:, 1], 900, 3500)], 1)
mixd = mus * duck_m[:, None] + sfx * db(1.5) * duck_s[:, None] + vmix
mixd *= np.clip((D - t) / 0.3, 0, 1)[:, None]
mixd = np.tanh(mixd * 1.1) / np.tanh(1.1)
wavfile.write(os.path.join(B, "mix.wav"), SR, (norm(mixd, 0.95) * 32767).astype(np.int16))
print(f"mix.wav {D:.1f}s  reveal@{REVEAL_O:.2f}  crash@{out(CRASH)}  black@{BLACK_O:.2f}")
