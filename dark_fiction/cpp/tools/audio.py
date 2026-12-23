"""Original score + sound design for one episode, driven by epNN/ep.json ("score", "sfx", "fx").
Every episode gets its own key, mode, pad colour, motif instrument and motif, so no two episodes sound alike.
Quiet tension bed under the whole film, voice ducking, soft effects, never gongs or blasts.
usage: python3 tools/audio.py epNN -> epNN/build/mix.wav"""
import json, os, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve

CPP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ep = sys.argv[1]; D = os.path.join(CPP, ep); OUT = os.path.join(D, "build"); os.makedirs(OUT, exist_ok=True)
E = json.load(open(os.path.join(D, "ep.json")))
SRC = os.path.join(CPP, "..", E["src"], "build")
LINES = json.load(open(os.path.join(SRC, "lines.json")))
SR = 44100; END, BLACK = E["end"], E["black"]
SC = E.get("score", {})
N = int(END * SR); t = np.arange(N) / SR
rng = np.random.default_rng(E["num"] * 7 + 1)
music = np.zeros((N, 2)); sfx = np.zeros((N, 2)); vox = np.zeros((N, 2))

def tt(d): return np.arange(max(1, int(d * SR))) / SR
def lp(x, f, o=2): return sosfilt(butter(o, f, btype="low", fs=SR, output="sos"), x, axis=0)
def hp(x, f, o=2): return sosfilt(butter(o, f, btype="high", fs=SR, output="sos"), x, axis=0)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], btype="band", fs=SR, output="sos"), x, axis=0)
def norm(x, p=1.0): m = np.max(np.abs(x)) or 1; return x / m * p
def db(x): return 10 ** (x / 20)
def place(s, t0, g, buf, pan=0.0):
    if s.ndim == 1: s = np.stack([s * (1 - max(pan, 0)), s * (1 + min(pan, 0))], 1)
    i = int(t0 * SR); a, b = max(i, 0), min(i + len(s), N)
    if b > a: buf[a:b] += s[a - i:b - i] * g
def reverb(x, wet=0.3, dec=1.6, seed=3):
    r = np.random.default_rng(seed); n = int(dec * SR)
    ir = lp(r.standard_normal(n) * np.exp(-np.arange(n) / (dec * SR / 6.5)), 5000)
    y = fftconvolve(x, ir)[:len(x) + n // 2]; o = np.zeros(len(y)); o[:len(x)] = x * (1 - wet)
    return o + norm(y, np.max(np.abs(x)) + 1e-9) * wet
def env(pts): pts = sorted(pts); return np.interp(t, [p[0] for p in pts], [p[1] for p in pts])

# ------------------------------------------------------------ score
MODES = {"minor": [0, 2, 3, 5, 7, 8, 10], "phrygian": [0, 1, 3, 5, 7, 8, 10], "dorian": [0, 2, 3, 5, 7, 9, 10], "harmonic": [0, 2, 3, 5, 7, 8, 11],
         "locrian": [0, 1, 3, 5, 6, 8, 10], "whole": [0, 2, 4, 6, 8, 10, 12], "lydian": [0, 2, 4, 6, 7, 9, 11]}
root = SC.get("root", 73.42); mode = MODES[SC.get("mode", "minor")]
def deg(d, octv=0): o, i = divmod(d, 7); return root * 2 ** (octv + o + mode[i] / 12)
REVEAL = SC.get("reveal", E.get("reveal", BLACK * 0.75))
inten = lp(env([[0, .55], [1.5, .45], [REVEAL * .5, .6], [REVEAL * .85, .8], [REVEAL, 1.0], [BLACK, .8], [BLACK + 1.8, 0], [END, 0]]), 3)
def saw(f, ph): return 2 * ((f * t + ph) % 1) - 1
def tri(f, ph): return 2 * np.abs(saw(f, ph)) - 1
pad_t = SC.get("pad", "strings")
chord = [deg(0), deg(4), deg(2, 1), deg(0, 1)]
if pad_t == "strings":
    pad = sum(a * sum(saw(f * (1 + d / 120), rng.random()) for d in (-1, 1)) for f, a in zip(chord, [1, .55, .35, .25])); pad = lp(pad, 650, 4)
elif pad_t == "organ":
    pad = sum(a * sum(np.sin(2 * np.pi * f * h * t + rng.random() * 6) / h for h in (1, 2, 3, 4)) for f, a in zip(chord, [1, .6, .4, .3])); pad = lp(pad, 1400)
elif pad_t == "glass":
    pad = sum(a * np.sin(2 * np.pi * f * 2 * t + rng.random() * 6) * (0.6 + 0.4 * np.sin(2 * np.pi * (0.13 + k * 0.05) * t)) for k, (f, a) in enumerate(zip(chord, [1, .8, .6, .5]))); pad = lp(pad, 3000)
elif pad_t == "choir":
    vow = sum(saw(f * (1 + d / 90), rng.random()) for f in chord for d in (-1, 0, 1)); pad = bp(vow, 300, 900) + .5 * bp(vow, 1100, 1500)
else:   # "drone": a low grinding fifth
    pad = sum(tri(f / 2 * (1 + d / 200), rng.random()) for f in chord[:2] for d in (-1, 1)); pad = lp(pad, 380, 4)
rub = sum(saw(root * 2 * 1.0595 * (1 + d / 120), rng.random()) for d in (-1, 1)) * np.clip((t - REVEAL * .7) / 6, 0, 1) * .35
pad = norm(lp(pad + rub, 2000) * (0.75 + 0.25 * np.sin(2 * np.pi * .1 * t) * np.sin(2 * np.pi * .043 * t + 1)), 1)
place(np.stack([pad, np.roll(pad, 900)], 1) * inten[:, None], 0, db(SC.get("padDb", -18)), music)
# motif
instr = SC.get("instr", "mbox")
def note(f):
    d = tt(1.8)
    if instr == "mbox": x = (np.sin(2 * np.pi * f * d) + .35 * np.sin(2 * np.pi * f * 4.03 * d) + .2 * np.sin(2 * np.pi * f * 5.9 * d)) * np.exp(-d / .45)
    elif instr == "piano": x = sum(np.sin(2 * np.pi * f * h * d) * np.exp(-d * (1.5 + h)) / h for h in (1, 2, 3, 4, 5)) * (1 - np.exp(-d / .003))
    elif instr == "bell": x = (np.sin(2 * np.pi * f * d) + .6 * np.sin(2 * np.pi * f * 2.76 * d) + .4 * np.sin(2 * np.pi * f * 5.4 * d)) * np.exp(-d / .8)
    elif instr == "pluck": x = lp(np.sign(np.sin(2 * np.pi * f * d)) * .6 + np.sin(2 * np.pi * f * 2 * d) * .3, 1200) * np.exp(-d / .12)
    else: x = np.sin(2 * np.pi * f * d) * np.exp(-d / .3) * (1 + .3 * np.sin(2 * np.pi * 6 * d))   # "sine" (eerie whistle)
    return x * np.minimum(1, d / .002)
motif = SC.get("motif", [7, 9, 11, 10, 9, 7, 6, 7]); step = SC.get("step", 0.62); octv = SC.get("octave", 2)
quiet = SC.get("quiet", [])
k, i = SC.get("motifStart", 2.0), 0
while k < BLACK - .4:
    keep = 1 - .55 * np.clip((k - REVEAL * .4) / (REVEAL * .6 + 1e-6), 0, 1)
    if rng.random() < keep and not any(a <= k <= b for a, b in quiet):
        place(reverb(note(deg(motif[i % len(motif)], octv) * (1 + (rng.random() - .5) * .01)), .45, 2.2, seed=i), k, db(SC.get("motifDb", -30)), music, pan=.3 * np.sin(i))
    k += step; i += 1
if os.path.exists(os.path.join(OUT, "score.wav")): music[:] = 0; SC["pulse"] = False       # the composed score takes over
# pulse (low kick) that tightens toward the reveal
if SC.get("pulse", True):
    b0, b1 = SC.get("bpm", [70, 112]); k = 0.3
    def kick(): d = tt(.35); return np.sin(2 * np.pi * 50 * d * (1 - .4 * d)) * np.exp(-d / .09)
    while k < BLACK:
        lvl = float(np.interp(k, t, inten))
        if lvl > .5: place(lp(kick(), 140), k, db(-24) * lvl, music)
        k += 60 / (b0 + (b1 - b0) * min(1, k / max(REVEAL, 1)))
for a, b in SC.get("heartbeat", []):
    k, bpm = a, 66
    def beat(): d = tt(.32); return np.sin(2 * np.pi * 48 * d * (1 - .5 * d)) * np.exp(-d / .07)
    while k < b: place(lp(beat(), 160), k, db(-13), music); place(lp(beat(), 160), k + .22, db(-17), music); bpm = min(120, bpm + 4); k += 60 / bpm
for a, b in SC.get("riser", []):
    r = tt(b - a); x = lp(rng.standard_normal(len(r)), 900) * (r / r[-1]) ** 2.2; place(np.stack([x, np.roll(x, 300)], 1), a, db(-30), music)

# ------------------------------------------------------------ effects library (soft)
def noise(d): return rng.standard_normal(len(tt(d)))
def tick(): d = tt(.06); return bp(noise(.06), 2200, 6000) * np.exp(-d / .008) + .4 * np.sin(2 * np.pi * 1900 * d) * np.exp(-d / .01)
def creak(d=1.4):
    x = tt(d); f = 140 + 60 * np.sin(2 * np.pi * .9 * x); s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (.6 + .4 * np.sin(2 * np.pi * 23 * x))
    return bp(s, 300, 2600) * np.sin(np.pi * x / d)
def step(): d = tt(.22); return lp(noise(.22), 700) * np.exp(-d / .03) + .5 * np.sin(2 * np.pi * 70 * d) * np.exp(-d / .05)
def click(): d = tt(.12); return bp(noise(.12), 1500, 7000) * np.exp(-d / .006)
def exhale(d=.9): x = tt(d); return bp(noise(d), 500, 2600) * np.sin(np.pi * x / d) ** 1.5
def hit(): d = tt(1.8); return np.sin(2 * np.pi * 41 * d * (1 - .25 * d)) * np.exp(-d / .5) + .3 * lp(noise(1.8), 300) * np.exp(-d / .2)
def whoosh(d=.7): x = tt(d); return bp(noise(d), 400, 3000) * np.sin(np.pi * x / d) ** 2
def knock(): d = tt(.25); return lp(noise(.25), 900) * np.exp(-d / .02) + np.sin(2 * np.pi * 110 * d) * np.exp(-d / .04)
def buzz(d=.8): x = tt(d); return lp(np.sign(np.sin(2 * np.pi * 160 * x)), 900) * (np.sin(2 * np.pi * 8 * x) > -.3) * np.minimum(1, (d - x) / .05)
def beep(f=1000, d=.15): x = tt(d); return np.sin(2 * np.pi * f * x) * np.minimum(1, (d - x) / .01)
def ring(d=2.0): x = tt(d); return (np.sin(2 * np.pi * 820 * x) + np.sin(2 * np.pi * 1020 * x)) * ((x * 20) % 1 < .5) * ((x % 1) < .5)
def glass(): d = tt(1.2); return sum(np.sin(2 * np.pi * f * d) * np.exp(-d / .25) for f in (2600, 3400, 4700, 5900)) + hp(noise(1.2), 3000) * np.exp(-d / .08)
def thud(): d = tt(.5); return np.sin(2 * np.pi * 60 * d) * np.exp(-d / .12) + lp(noise(.5), 400) * np.exp(-d / .05)
def static(d=1.0): return bp(noise(d), 1000, 7000) * (.6 + .4 * (rng.random(len(tt(d))) > .5))
def siren(d=3.0): x = tt(d); f = 700 + 300 * np.sin(2 * np.pi * .5 * x); return lp(np.sin(2 * np.pi * np.cumsum(f) / SR), 2000) * np.minimum(1, x / .5) * np.minimum(1, (d - x) / .5)
def engine(d=3.0): x = tt(d); return lp(np.sign(np.sin(2 * np.pi * (38 + 8 * x / d) * x)), 400) * np.minimum(1, x / .6)
def horn(d=1.2): x = tt(d); return lp(np.sign(np.sin(2 * np.pi * 220 * x)) + np.sign(np.sin(2 * np.pi * 277 * x)), 1800) * np.minimum(1, (d - x) / .1)
def ding(f=1320): d = tt(1.2); return (np.sin(2 * np.pi * f * d) + .4 * np.sin(2 * np.pi * f * 2.7 * d)) * np.exp(-d / .35)
def coin(): d = tt(.4); return np.sin(2 * np.pi * 2900 * d) * np.exp(-d / .08) + .5 * np.sin(2 * np.pi * 4200 * d) * np.exp(-d / .05)
def shot(): d = tt(.9); return lp(noise(.9), 2500) * np.exp(-d / .06) + .6 * np.sin(2 * np.pi * 55 * d) * np.exp(-d / .15)
def splash(): d = tt(1.0); return lp(noise(1.0), 3000) * np.exp(-d / .2)
def crowd(d=3.0): x = tt(d); return bp(noise(d), 300, 2500) * (.6 + .4 * np.sin(2 * np.pi * .7 * x)) * np.minimum(1, x / .4) * np.minimum(1, (d - x) / .4)
def applause(d=3.0): x = tt(d); return hp(noise(d), 800) * (rng.random(len(x)) > .7) * np.minimum(1, x / .2) * np.minimum(1, (d - x) / .6)
def zap(d=.8): x = tt(d); f = 200 + 1800 * x / d; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * x / d)
def shutter(): d = tt(.15); return bp(noise(.15), 2000, 8000) * (np.exp(-d / .01) + .7 * np.exp(-np.maximum(0, d - .07) / .01) * (d > .07))
def vibrate(d=1.0): x = tt(d); return lp(np.sin(2 * np.pi * 150 * x) * ((x * 2.5) % 1 < .6), 400)
def shovel(): d = tt(.5); return lp(noise(.5), 1800) * np.exp(-d / .1) + .4 * thud()
def hum(d=3.0, f=60): x = tt(d); return lp(np.sin(2 * np.pi * f * x) + .5 * np.sign(np.sin(2 * np.pi * f * 2 * x)), 400)
def drone(d=4.0, f=40): x = tt(d); return (np.sin(2 * np.pi * f * x) + .6 * np.sin(2 * np.pi * f * 1.5 * x)) * np.minimum(1, x) * np.minimum(1, (d - x))
def gasp(): d = tt(.5); return bp(noise(.5), 700, 3500) * np.sin(np.pi * d / .5) ** .7
def pour(d=1.2): x = tt(d); return bp(noise(d), 800, 4000) * (.5 + .5 * np.sin(2 * np.pi * 30 * x)) * np.sin(np.pi * x / d)
def type_(d=1.5):
    x = np.zeros(len(tt(d))); k = 0
    while k < d - .1: c = click(); i = int(k * SR); x[i:i + len(c)] += c[:len(x) - i] * (0.6 + .4 * rng.random()); k += .08 + .1 * rng.random()
    return x
def heartbeat1(): d = tt(.32); return np.sin(2 * np.pi * 48 * d * (1 - .5 * d)) * np.exp(-d / .07)
LIB = dict(tick=tick, creak=creak, step=step, click=click, exhale=exhale, hit=hit, whoosh=whoosh, knock=knock, buzz=buzz, beep=beep, ring=ring, glass=glass,
           thud=thud, static=static, siren=siren, engine=engine, horn=horn, ding=ding, coin=coin, shot=shot, splash=splash, crowd=crowd, applause=applause,
           zap=zap, shutter=shutter, vibrate=vibrate, shovel=shovel, hum=hum, drone=drone, gasp=gasp, pour=pour, type=type_, beat=heartbeat1)
BASE = dict(tick=-29, creak=-22, step=-22, click=-15, exhale=-30, hit=-13, whoosh=-22, knock=-14, buzz=-26, beep=-24, ring=-22, glass=-20, thud=-16,
            static=-30, siren=-28, engine=-26, horn=-22, ding=-22, coin=-24, shot=-16, splash=-20, crowd=-30, applause=-26, zap=-24, shutter=-18,
            vibrate=-20, shovel=-20, hum=-34, drone=-24, gasp=-26, pour=-26, type=-26, beat=-14)
REV = dict(creak=.3, step=.2, knock=.25, thud=.2, glass=.3, shot=.35, ding=.4, click=.15, beat=.1)
import inspect
for s in E.get("sfx", []):
    ty = s["type"]; f = LIB[ty]; ps = inspect.signature(f).parameters
    args = {k: v for k, v in s.items() if k in ps}
    times = [s["t"]] if "every" not in s else list(np.arange(s["t"], s["t"] + s.get("for", 1), s["every"]))
    for k in times:
        x = f(**args)
        if ty in REV: x = reverb(norm(x), REV[ty], 1.0)
        place(norm(x), k, db(BASE[ty] + s.get("gain", 0)), sfx, pan=s.get("pan", 0))
amb = SC.get("ambience", "room")
if amb != "none":
    if amb == "wind": a = lp(noise(END), 500) * (.6 + .4 * np.sin(2 * np.pi * .13 * t)); g = -32
    elif amb == "rain": a = hp(noise(END), 1500) * .6 + lp(noise(END), 400) * .4; g = -30
    elif amb == "city": a = lp(noise(END), 700) + .2 * np.sin(2 * np.pi * 90 * t); g = -33
    elif amb == "hum": a = hum(END); g = -36
    else: a = lp(hp(np.cumsum(noise(END)), 25), 260); g = -34
    a = norm(a) * env([[0, 0], [.3, 1], [BLACK, 1], [BLACK + 1.2, 0], [END, 0]])
    place(np.stack([a, np.roll(a, 1500)], 1), 0, db(g), sfx)

# ------------------------------------------------------------ voices
FX = E.get("fx", {})
for key, c in E["cues"].items():
    sr, a = wavfile.read(os.path.join(SRC, f"{key}.wav")); a = a.astype(np.float64)
    if a.ndim > 1: a = a.mean(1)
    who = LINES[key]["who"]; fx = FX.get(who, "normal"); wet, pan = .2, 0.0
    if fx == "child": a = hp(a, 120); wet = .18
    elif fx == "thin": a = hp(a, 90); wet = .32
    elif fx == "ghost": a = lp(hp(a, 160), 6000); wet = .4
    elif fx == "whisper": a = hp(a, 110); wet = .15
    elif fx == "phone" or fx == "radio": a = np.tanh(bp(a, 350, 3400, 4) * 3) / 2; wet = .05
    elif fx == "robot": a = a * (.75 + .25 * np.sign(np.sin(2 * np.pi * 70 * np.arange(len(a)) / SR))); wet = .12
    elif fx == "giant": a = lp(a, 3000); wet = .45
    elif fx == "old": a = lp(a, 7000); wet = .22
    if fx == "radio": a = a + .02 * rng.standard_normal(len(a))
    wet *= .45 if fx != "giant" else .8      # directed voices sound close and real with little room
    place(reverb(norm(a, .9), wet, 1.1, seed=len(key)), c, 1.0, vox, pan=pan)

# composed score (engine/score.py): it replaces the old synthetic bed, sits clearly audible between the lines and dips under speech
def env_speech(v):
    m = np.abs(v).max(1); k = np.minimum(1, sosfilt(butter(1, 14, btype="low", fs=SR, output="sos"), m) / .07); n = int(.05 * SR)
    b = np.array([k[i:i + n].max() for i in range(0, len(k), n)]); hold = np.array([b[max(0, i - 7):i + 5].max() for i in range(len(b))])     # opens 0.2 s before a word, stays 0.35 s after
    e = np.interp(np.arange(len(k)), np.arange(len(b)) * n + n / 2, np.convolve(np.pad(hold, 2, mode="edge"), np.ones(5) / 5, "valid")); return e
def score_bed():
    sr, m = wavfile.read(os.path.join(OUT, "score.wav")); m = np.asarray(m, np.float64)[:N]; m = np.pad(m, ((0, N - len(m)), (0, 0)))
    g = db(-19.5 - json.load(open(os.path.join(OUT, "score.json")))["lufs"]); sp = env_speech(vox); return m * g * db(-12 * sp)[:, None]
speech = norm(lp(np.abs(vox[:, 0]), 6), 1)
duck = 1 / (1 + 1.8 * speech)
mus = music - .5 * bp(music, 900, 3500)
mix = mus * db(2) * duck[:, None] + sfx * (1 / (1 + 1.2 * speech))[:, None] + vox
if os.path.exists(os.path.join(OUT, "score.wav")): mix = mus * db(-3) * duck[:, None] + sfx * (1 / (1 + 1.2 * speech))[:, None] + vox + score_bed()
if BLACK < END: mix *= np.clip((END - t) / .3, 0, 1)[:, None]
else: mix *= np.clip(np.minimum(END - t, t + .004) / .012, 0, 1)[:, None]      # a loop: only a click guard, the music runs on
mix = np.tanh(mix * 1.2) / np.tanh(1.2)
wavfile.write(os.path.join(OUT, "mix.wav"), SR, (norm(mix, .95) * 32767).astype(np.int16))
print("mix.wav", END)
