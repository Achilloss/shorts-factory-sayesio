"""Trailer sound for an episode, on the SCREEN timeline: python3 engine/audio.py epNN
Inputs: epNN/build/edit.json (written by render.js: cue/sfx screen times, black, reveal, score),
        epNN/build/lines.json + L*.wav, epNN/cast.json (per-voice fx).
Score: quiet, continuous tension bed (detuned minor pad + pulse that builds + low kick + tremolo),
never loud, no booms or stings; dips a few dB under lines, voice band carved out of it."""
import json, os, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve

DF = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ep = sys.argv[1]
B = os.path.join(DF, ep, "build")
SR = 44100
E = json.load(open(os.path.join(B, "edit.json")))
LINES = json.load(open(os.path.join(B, "lines.json")))
CAST = json.load(open(os.path.join(DF, ep, "cast.json")))["cast"]
D = E["duration"]; BLACK = E["black"]; REVEAL = E["reveal"] or D * 0.75
SC = E.get("score", {})
rng = np.random.default_rng(1)
N = int(D * SR); t = np.arange(N) / SR
music = np.zeros((N, 2)); sfx = np.zeros((N, 2)); vmix = np.zeros((N, 2))


def t_(d): return np.arange(int(d * SR)) / SR
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], btype="band", fs=SR, output="sos"), x, axis=0)
def lp(x, f, o=2): return sosfilt(butter(o, f, btype="low", fs=SR, output="sos"), x, axis=0)
def hp(x, f, o=2): return sosfilt(butter(o, f, btype="high", fs=SR, output="sos"), x, axis=0)
def norm(x, p=1.0): m = np.max(np.abs(x)) or 1; return x / m * p
def db(x): return 10 ** (x / 20)


def place(snd, t0, gain, buf, pan=0.0):
    if t0 is None: return
    if snd.ndim == 1: snd = np.stack([snd * (1 - max(pan, 0)), snd * (1 + min(pan, 0))], 1)
    i = int(t0 * SR); a, b = max(i, 0), min(i + len(snd), N)
    if b > a: buf[a:b] += snd[a - i:b - i] * gain


def reverb(x, wet=0.3, decay=1.4, seed=3):
    r = np.random.default_rng(seed); n = int(decay * SR)
    ir = r.standard_normal(n) * np.exp(-np.arange(n) / (decay * SR / 6.5)); ir = lp(ir, 4500)
    y = fftconvolve(x, ir)[:len(x) + n // 2]
    o = np.zeros(len(y)); o[:len(x)] = x * (1 - wet)
    return o + norm(y, np.max(np.abs(x)) + 1e-9) * wet


# ================================================================ score
root = SC.get("root", 73.42)                      # D2 by default
pts = SC.get("points") or [[0, 0.45], [2, 0.5], [REVEAL * 0.45, 0.62], [REVEAL * 0.8, 0.78], [REVEAL, 1.0], [REVEAL + 1.5, 0.9], [BLACK, 0.75], [BLACK + 1.6, 0.0], [D, 0.0]]
pts = sorted(pts)
inten = lp(np.interp(t, [p[0] for p in pts], [p[1] for p in pts]), 3)
def saw(f, ph=0.0, tt=t): return 2 * ((f * tt + ph) % 1) - 1
minor = [1, 1.5, 2, 2 * 1.1892]                     # root, fifth, octave, minor third above
pad = np.zeros(N)
for f, a in zip(minor, [1, .6, .45, .4]):
    for det in (-0.15, 0.15): pad += a * saw(root * f * (1 + det / 100), rng.random())
dis = sum(saw(root * 2 * 1.0595 * (1 + d_ / 100), rng.random()) for d_ in (-0.12, 0.12)) * np.clip((t - D * 0.3) / 10, 0, 1) * 0.35
pad = norm(lp(pad + dis, 520, 4) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.09 * t)), 1)
place(np.stack([pad, np.roll(pad, 600)], 1) * (0.55 + 0.45 * inten)[:, None], 0, db(-26), music)
notes = [root * m for m in (1, 1, 1.5, 1, 1.189, 1, 1.5, 1)]
def pluck(f, d=0.22):
    tt = t_(d); w = np.sign(np.sin(2 * np.pi * f * tt)) * 0.6 + np.sin(2 * np.pi * f * 2 * tt) * 0.3
    return lp(w, 900) * np.exp(-tt / 0.07) * np.minimum(1, tt / 0.004)
b0, b1 = SC.get("bpm", [96, 126])
def bpm_at(k): return b0 + (b1 - b0) * min(1, k / max(REVEAL, 1))
k, i = 0.15, 0
while k < BLACK + 0.6:
    lvl = float(np.interp(k, t, inten))
    if lvl > 0.3: place(pluck(notes[i % 8]), k, db(-24) * (lvl - 0.2) * (1.25 if i % 8 == 0 else 1), music, pan=0.15 if i % 2 else -0.15)
    k += 60 / bpm_at(k) / 2; i += 1
def kick():
    tt = t_(0.35); return np.sin(2 * np.pi * 52 * tt * (1 - 0.4 * tt)) * np.exp(-tt / 0.09)
k = 0.15
while k < BLACK:
    place(lp(kick(), 140), k, db(-22) * float(np.interp(k, t, inten)), music); k += 60 / bpm_at(k) * 2
trem = sum(np.sin(2 * np.pi * f * t + rng.random() * 6) for f in (root * 8, root * 8 * 1.0595)) * (0.6 + 0.4 * np.sin(2 * np.pi * 11 * t))
trem_env = np.clip((t - REVEAL * 0.6) / 6, 0, 1) * np.interp(t, [0, BLACK, BLACK + 1.4, D], [1, 1, 0, 0])
place(lp(trem, 2500) * trem_env * 0.5, 0, db(-34), music)
def swell(d):
    tt = t_(d); return lp(rng.standard_normal(len(tt)), 1800) * (tt / d) ** 2 * np.exp(-np.maximum(0, tt - d + 0.25) / 0.12)
place(norm(swell(1.6), 1), REVEAL - 1.6, db(-30), music)

# ================================================================ effect library (all soft)
def tick(f0=2500):
    tt = t_(0.06); return np.sin(2 * np.pi * f0 * tt) * np.exp(-tt / 0.005) + 0.5 * bp(rng.standard_normal(len(tt)), 1500, 6000) * np.exp(-tt / 0.003)
def creak(d=1.1):
    tt = t_(d); f = 90 + 50 * np.sin(2 * np.pi * 0.7 * tt) + 30 * tt
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 9 * tt)))
    return (bp(x, 400, 2400) + 0.5 * bp(x, 900, 1300, 4)) * np.minimum(1, tt / 0.05) * np.exp(-np.maximum(0, tt - d + 0.3) / 0.12)
def click():
    tt = t_(0.1); return bp(rng.standard_normal(len(tt)), 2500, 8000) * np.exp(-tt / 0.004) + 0.4 * np.sin(2 * np.pi * 1700 * tt) * np.exp(-tt / 0.01)
def thud(f0=60, d=0.4):
    tt = t_(d); return np.sin(2 * np.pi * f0 * tt * (1 - 0.3 * tt)) * np.exp(-tt / 0.07) + 0.3 * lp(rng.standard_normal(len(tt)), 800) * np.exp(-tt / 0.02)
def shatter():
    tt = t_(1.3); x = hp(rng.standard_normal(len(tt)), 2500) * np.exp(-tt / 0.045)
    for _ in range(36):
        f0 = rng.uniform(2500, 7000); s0 = rng.uniform(0, 0.8)
        x += np.sin(2 * np.pi * f0 * tt) * np.exp(-np.maximum(0, tt - s0) / rng.uniform(0.02, 0.1)) * (tt >= s0) * rng.uniform(0.04, 0.18)
    return lp(x, 7000)
def beat():
    tt = t_(0.5); return np.sin(2 * np.pi * 46 * tt) * np.exp(-tt / 0.06) + 0.6 * np.sin(2 * np.pi * 38 * (tt - 0.2)) * np.exp(-np.maximum(0, tt - 0.2) / 0.07) * (tt > 0.2)
def whoosh(d=0.5):
    tt = t_(d); return bp(rng.standard_normal(len(tt)), 400, 3000) * np.sin(np.pi * tt / d) ** 2
def buzz(d=0.5):
    tt = t_(d); return bp(np.sign(np.sin(2 * np.pi * 100 * tt)) * 0.3 + np.sin(2 * np.pi * 200 * tt) * 0.2, 100, 2500)
def beep(f=1000, d=0.15):
    tt = t_(d); return np.sin(2 * np.pi * f * tt) * np.minimum(1, tt / 0.005) * np.minimum(1, (d - tt) / 0.02)
def ring(d=2.0):   # phone ring: two-tone warble bursts
    tt = t_(d); env = ((tt % 0.6) < 0.4).astype(float)
    return (np.sin(2 * np.pi * 1400 * tt) + np.sin(2 * np.pi * 1750 * tt)) * 0.5 * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 20 * tt))) * env
def knock():
    out = np.zeros(int(0.8 * SR))
    for k_ in (0, 0.22, 0.44): s = thud(120, 0.18); i_ = int(k_ * SR); out[i_:i_ + len(s)] += s
    return out
def crowd(d=3.0):
    tt = t_(d); x = bp(rng.standard_normal(len(tt)), 250, 2200) * (0.6 + 0.4 * lp(np.abs(rng.standard_normal(len(tt))), 3) * 4)
    return x * np.minimum(1, tt / 0.4) * np.minimum(1, (d - tt) / 0.4)
def applause(d=3.0):
    tt = t_(d); x = np.zeros(len(tt))
    for _ in range(int(d * 260)):
        i_ = rng.integers(0, len(tt) - 900); x[i_:i_ + 900] += hp(rng.standard_normal(900), 1500) * np.exp(-np.arange(900) / 120) * rng.uniform(0.3, 1)
    return x * np.minimum(1, tt / 0.3) * np.minimum(1, (d - tt) / 0.6)
def wind(d=4.0):
    tt = t_(d); return bp(rng.standard_normal(len(tt)), 250, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * tt)) * np.minimum(1, tt / 0.5) * np.minimum(1, (d - tt) / 0.5)
def rain(d=4.0):
    tt = t_(d); return hp(rng.standard_normal(len(tt)), 2000) * 0.5 * np.minimum(1, tt / 0.5) * np.minimum(1, (d - tt) / 0.5)
def hum(d=4.0, f=60):
    tt = t_(d); return (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 2 * tt) + 0.2 * np.sin(2 * np.pi * f * 3 * tt)) * np.minimum(1, tt / 0.3) * np.minimum(1, (d - tt) / 0.3)
def glitch(d=0.4):
    tt = t_(d); x = np.sign(np.sin(2 * np.pi * rng.uniform(200, 900) * tt)) * (rng.random(len(tt)) > 0.3)
    return bp(x * ((tt * 40) % 1 > 0.4), 300, 6000)
def static(d=1.5):
    tt = t_(d); return bp(rng.standard_normal(len(tt)), 800, 6000) * (0.5 + 0.5 * (rng.random(len(tt)) > 0.97)) * np.minimum(1, tt / 0.05) * np.minimum(1, (d - tt) / 0.1)
def steps(d=2.0, every=0.45):
    out = np.zeros(int(d * SR))
    for k_ in np.arange(0, d - 0.2, every): s = thud(90, 0.15) + 0.3 * bp(rng.standard_normal(int(0.15 * SR)), 800, 3000) * np.exp(-t_(0.15) / 0.02); i_ = int(k_ * SR); out[i_:i_ + len(s)] += s
    return out
def shovel():
    tt = t_(0.7); return lp(rng.standard_normal(len(tt)), 900) * np.exp(-tt / 0.12) + 0.5 * thud(70, 0.7)
def horn(d=1.4):
    tt = t_(d); return lp(np.sign(np.sin(2 * np.pi * 220 * tt)) + np.sign(np.sin(2 * np.pi * 277 * tt)), 1800) * np.minimum(1, tt / 0.03) * np.minimum(1, (d - tt) / 0.1)
def engine(d=3.0):
    tt = t_(d); return lp(np.sign(np.sin(2 * np.pi * (38 + 8 * tt / d) * tt)), 400) * np.minimum(1, tt / 0.6)
def ding(f=1320):
    tt = t_(1.2); return (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.7 * tt)) * np.exp(-tt / 0.35)
def coin():
    tt = t_(0.4); return np.sin(2 * np.pi * 2900 * tt) * np.exp(-tt / 0.08) + np.sin(2 * np.pi * 4200 * tt) * np.exp(-tt / 0.05) * 0.5
def gunshot():   # muffled, distant (kept soft)
    tt = t_(0.8); return lp(rng.standard_normal(len(tt)), 2500) * np.exp(-tt / 0.06) + 0.6 * thud(55, 0.8)
def zap(d=0.8):
    tt = t_(d); f = 200 + 1800 * (tt / d); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) * 0.6 + 0.3 * bp(rng.standard_normal(len(tt)), 2000, 8000) * np.sin(np.pi * tt / d)
def drone(d=4.0, f=40):
    tt = t_(d); return (np.sin(2 * np.pi * f * tt) + 0.6 * np.sin(2 * np.pi * f * 1.5 * tt)) * np.minimum(1, tt / 1) * np.minimum(1, (d - tt) / 1)
def splash():
    tt = t_(1.0); return lp(rng.standard_normal(len(tt)), 3000) * np.exp(-tt / 0.2)

LIB = dict(tick=tick, creak=creak, click=click, thud=thud, shatter=shatter, whoosh=whoosh, buzz=buzz, beep=beep, ring=ring,
           knock=knock, crowd=crowd, applause=applause, wind=wind, rain=rain, hum=hum, glitch=glitch, static=static, steps=steps,
           shovel=shovel, horn=horn, engine=engine, ding=ding, coin=coin, gunshot=gunshot, zap=zap, drone=drone, splash=splash)
BASE = dict(tick=-30, creak=-22, click=-21, thud=-24, shatter=-19, whoosh=-31, buzz=-34, beep=-26, ring=-22, knock=-20, crowd=-30,
            applause=-24, wind=-32, rain=-32, hum=-34, glitch=-26, static=-30, steps=-26, shovel=-22, horn=-18, engine=-28, ding=-24,
            coin=-26, gunshot=-18, zap=-24, drone=-26, splash=-22)
REV = dict(creak=0.35, thud=0.2, shatter=0.3, knock=0.25, steps=0.15, shovel=0.2, gunshot=0.35, ding=0.4)
for s in E["sfx"]:
    ty = s["type"]
    if ty == "heartbeat":
        k, bpm = s["o"], s.get("bpm", 70)
        while k < s["o"] + s.get("dur", 3):
            place(lp(beat(), 150), k, db(-17 + s.get("gain", 0)), sfx); bpm += s.get("accel", 7); k += 60 / bpm
        continue
    f = LIB[ty]; import inspect; _ps = inspect.signature(f).parameters; args = {k: v for k, v in s.items() if k in ("d", "f", "f0", "every") and k in _ps}
    if "every" in s and "every" not in _ps:
        k = s["o"]
        while k < s["o"] + s.get("d", 1):
            y = f(**args); place(norm(y, 1), k, db(BASE[ty] + s.get("gain", 0)), sfx, pan=s.get("pan", 0)); k += s["every"]
        continue
    x = f(**args)
    if ty in REV: x = reverb(norm(x, 1), REV[ty], 1.0)
    place(norm(x, 1), s["o"], db(BASE[ty] + s.get("gain", 0)), sfx, pan=s.get("pan", 0))
# room tone throughout (very low)
amb = norm(lp(hp(np.cumsum(rng.standard_normal(N)), 25), 260), 1) * np.interp(t, [0, 0.4, BLACK, BLACK + 0.8, D], [0, 1, 1, 0, 0])
place(np.stack([amb, np.roll(amb, 700)], 1), 0, db(SC.get("room", -36)), sfx)

# ================================================================ dialogue
FX = {"normal": dict(wet=0.16), "ghost": dict(wet=0.3), "whisper": dict(wet=0.12), "phone": dict(wet=0.05), "robot": dict(wet=0.12),
      "radio": dict(wet=0.05), "child": dict(wet=0.14), "giant": dict(wet=0.4)}
vo = np.zeros(N)
for key, o_ in E["cues"].items():
    if o_ is None or key not in LINES: continue
    sr, a = wavfile.read(os.path.join(B, f"{key}.wav")); a = a.astype(np.float64)
    who = LINES[key]["who"]; c = CAST[who]; fx = c.get("fx", "normal")
    if fx == "phone" or fx == "radio": a = bp(a, 350, 3400, 4) * 1.6; a = np.tanh(a * 2) / 2
    if fx == "radio": a = a + 0.03 * rng.standard_normal(len(a))
    if fx == "ghost": a = lp(hp(a, 150), 6500)
    if fx == "whisper": a = hp(a, 200)
    if fx == "robot": a = a * (0.75 + 0.25 * np.sign(np.sin(2 * np.pi * 70 * np.arange(len(a)) / SR)))
    if fx == "giant": a = lp(a, 3000)
    y = reverb(norm(a, 0.9), FX.get(fx, FX["normal"])["wet"], 1.6 if fx == "giant" else 0.9, seed=len(key)) * c.get("gain", 1.0)
    i = int(o_ * SR); n = min(len(y), N - i)
    vo[i:i + n] += y[:n]
    place(y, o_, 1.0, vmix, pan=c.get("pan", 0))

speech = norm(lp(np.abs(vo), 6), 1)
duck_m = 1 / (1 + 1.6 * speech); duck_s = 1 / (1 + 2.5 * speech)
mus = music * db(10 + SC.get("music_db", 0))
mus = mus - 0.5 * bp(mus, 900, 3500)
mixd = mus * duck_m[:, None] + sfx * db(1.5) * duck_s[:, None] + vmix
mixd *= np.clip((D - t) / 0.3, 0, 1)[:, None]
mixd = np.tanh(mixd * 1.1) / np.tanh(1.1)
wavfile.write(os.path.join(B, "mix.wav"), SR, (norm(mixd, 0.95) * 32767).astype(np.int16))
print(f"mix.wav {D:.1f}s reveal@{REVEAL:.2f} black@{BLACK:.2f} sfx={len(E['sfx'])}")
