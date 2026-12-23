"""BREATH (C++ remake) — original score and sound design, written for this episode only.
Score: a cold, slow D-minor bed: bowed low strings (filtered saws), a detuned music-box motif that loses notes as the
truth gets closer, a breath-like noise swell in the rhythm of an old man's lungs, and a heartbeat that enters at the TV.
Effects: clock pendulum ticks (one per second, matching the pendulum on screen), door creak, careful footsteps, gun
hammer click, exhaled breath when the living speak, a soft low hit on the hook "3", turn whoosh, and the final click.
Never loud, no gongs. Output: build/mix.wav (44.1 kHz stereo)."""
import json, os
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "..", "ep01", "build")
OUT = os.path.join(HERE, "build"); os.makedirs(OUT, exist_ok=True)
SR = 44100
END, BLACK, FADE, TV, REVEAL, TURN = 34.6, 32.4, 31.9, 20.0, 27.2, 26.2
CUES = dict(L1=1.5, L2=5.1, L3=6.5, L4=9.3, L5=13.45, L6=14.3, L7=16.5, L8=27.6, L9=29.8)
WHO = dict(L1="walter", L2="kyle", L3="walter", L4="walter", L5="kyle", L6="walter", L7="walter", L8="dana", L9="walter")
LINES = json.load(open(os.path.join(SRC, "lines.json")))
N = int(END * SR); t = np.arange(N) / SR
rng = np.random.default_rng(11)
music = np.zeros((N, 2)); sfx = np.zeros((N, 2)); vox = np.zeros((N, 2))


def tt(d): return np.arange(int(d * SR)) / SR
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
def env(pts): return np.interp(t, [p[0] for p in pts], [p[1] for p in pts])

# ------------------------------------------------------------ score
D2 = 73.42
inten = lp(env([[0, .55], [1.3, .45], [6, .5], [12, .65], [18, .75], [TV, .9], [REVEAL, 1.0], [BLACK, .8], [BLACK + 1.8, 0], [END, 0]]), 3)
def saw(f, ph): return 2 * ((f * t + ph) % 1) - 1
# bowed strings: root, fifth, minor third; a semitone rub (Eb) creeps in after the TV
strings = sum(a * sum(saw(D2 * m * (1 + d / 120), rng.random()) for d in (-1, 1)) for m, a in [(1, 1), (1.5, .55), (2.378, .35), (4, .2)])
rub = sum(saw(D2 * 2 * 1.0595 * (1 + d / 120), rng.random()) for d in (-1, 1)) * np.clip((t - TV) / 6, 0, 1) * .45
bow = 0.75 + 0.25 * np.sin(2 * np.pi * 0.11 * t) * np.sin(2 * np.pi * 0.047 * t + 1)
strings = norm(lp(strings + rub, 640, 4) * bow, 1)
place(np.stack([strings, np.roll(strings, 900)], 1) * inten[:, None], 0, db(-17), music)
# breath-like noise swells (inhale 1.6 s / exhale 2.2 s), the rhythm of the room
cyc = 3.8; ph = (t % cyc) / cyc
breath_env = np.where(ph < .42, np.sin(np.pi / 2 * ph / .42) ** 2, np.cos(np.pi / 2 * (ph - .42) / .58) ** 2)
air = bp(rng.standard_normal(N), 300, 1400) * breath_env * np.clip(1 - (t - BLACK) / 1, 0, 1)
place(np.stack([air, np.roll(air, 400)], 1), 0, db(-35), music)
# music box motif, detuned, dropping notes as the film goes on
notes = [587.3, 698.5, 880.0, 830.6, 698.5, 587.3, 554.4, 587.3]
def mbox(f):
    d = tt(1.6); x = (np.sin(2 * np.pi * f * d) + .35 * np.sin(2 * np.pi * f * 4.03 * d) + .2 * np.sin(2 * np.pi * f * 5.9 * d)) * np.exp(-d / .45)
    return x * np.minimum(1, d / .002)
k, i = 3.4, 0
while k < BLACK - 0.4:
    keep = 1 - 0.6 * np.clip((k - 12) / 15, 0, 1)
    if rng.random() < keep and not (TV - 0.3 < k < TV + 4.5):
        f = notes[i % 8] * (1 + (rng.random() - .5) * 0.012)
        place(reverb(mbox(f), .45, 2.2, seed=i), k, db(-31), music, pan=.3 * np.sin(i))
    k += 0.62; i += 1
if os.path.exists(os.path.join(OUT, "score.wav")): music[:] = 0
# heartbeat from the TV to the reveal, speeding up
def beat():
    d = tt(.32); return np.sin(2 * np.pi * 48 * d * (1 - .5 * d)) * np.exp(-d / .07)
k, bpm = TV - 0.6, 64
while k < REVEAL + 2.4:
    place(lp(beat(), 160), k, db(-12), music); place(lp(beat(), 160), k + .22, db(-16), music)
    bpm = min(118, bpm + 4.5); k += 60 / bpm
# rising tension under the reflection, cut dead at the turn
rise = tt(TURN - TV); r = lp(rng.standard_normal(len(rise)), 900) * (rise / rise[-1]) ** 2.2
place(np.stack([r, np.roll(r, 300)], 1), TV, db(-30), music)

# ------------------------------------------------------------ effects
def tick():
    d = tt(.06); return bp(rng.standard_normal(len(d)), 2200, 6000) * np.exp(-d / .008) + .4 * np.sin(2 * np.pi * 1900 * d) * np.exp(-d / .01)
def creak(d=1.4):
    x = tt(d); f = 140 + 60 * np.sin(2 * np.pi * .9 * x) + 30 * rng.standard_normal(len(x)).cumsum() / np.sqrt(len(x)) * 4
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.6 + .4 * np.sin(2 * np.pi * 23 * x))
    return bp(s, 300, 2600) * np.sin(np.pi * x / d)
def step():
    d = tt(.22); return lp(rng.standard_normal(len(d)), 700) * np.exp(-d / .03) + .5 * np.sin(2 * np.pi * 70 * d) * np.exp(-d / .05)
def click():
    d = tt(.12); return bp(rng.standard_normal(len(d)), 1500, 7000) * np.exp(-d / .006) + bp(rng.standard_normal(len(d)), 900, 3000) * np.exp(-np.maximum(0, d - .05) / .006) * (d > .05)
def exhale(d=0.9):
    x = tt(d); return bp(rng.standard_normal(len(x)), 500, 2600) * np.sin(np.pi * x / d) ** 1.5
def hit():
    d = tt(1.8); return np.sin(2 * np.pi * 41 * d * (1 - .25 * d)) * np.exp(-d / .5) + .3 * lp(rng.standard_normal(len(d)), 300) * np.exp(-d / .2)
def whoosh(d=.7):
    x = tt(d); return bp(rng.standard_normal(len(x)), 400, 3000) * np.sin(np.pi * x / d) ** 2
def wind(d):
    x = tt(d); return lp(rng.standard_normal(len(x)), 500) * (0.6 + 0.4 * np.sin(2 * np.pi * .13 * x))

for s in range(1, int(BLACK)):                                  # the pendulum swings once a second
    place(reverb(tick(), .25, .8), s + 0.0, db(-29), sfx, pan=-.15)
place(norm(reverb(creak(), .3, 1.2)), 0.05, db(-22), sfx, pan=.5)
for k in np.arange(0.15, 1.6, 0.42): place(norm(reverb(step(), .2, .8)), k, db(-21), sfx, pan=.3)
place(norm(hit()), 0.12, db(-12), sfx)                           # the "3"
place(norm(whoosh(.5)), 1.15, db(-24), sfx)
place(norm(click()), 12.3, db(-14), sfx, pan=.2)                 # hammer back
place(norm(whoosh(.9)), TURN, db(-18), sfx)
place(norm(hit()), REVEAL, db(-16), sfx)
place(norm(reverb(click(), .3, 1.0)), BLACK - 0.02, db(-10), sfx)
w = norm(wind(END)); place(np.stack([w, np.roll(w, 2000)], 1) * env([[0, 1], [BLACK, 1], [BLACK + 1.5, 0], [END, 0]])[:, None], 0, db(-34), sfx)
# the living exhale after they speak (the ghost never does)
for key, c in CUES.items():
    if WHO[key] in ("walter", "dana"): place(norm(exhale()), c + LINES[key]["dur"] + 0.05, db(-30), sfx)

# ------------------------------------------------------------ voices
for key, c in CUES.items():
    sr, a = wavfile.read(os.path.join(SRC, f"{key}.wav")); a = a.astype(np.float64)
    if a.ndim > 1: a = a.mean(1)
    who = WHO[key]
    if who == "walter": a = lp(a, 7000); wet, pan = .1, -.1
    elif who == "kyle": a = hp(a, 100); wet, pan = .15, .1                # thinner, more distant: he isn't quite there
    else: wet, pan = .09, .15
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
mus = music - 0.5 * bp(music, 900, 3500)
mix = mus * db(2) * duck[:, None] + sfx * (1 / (1 + 1.2 * speech))[:, None] + vox
if os.path.exists(os.path.join(OUT, "score.wav")): mix = mus * db(-3) * duck[:, None] + sfx * (1 / (1 + 1.2 * speech))[:, None] + vox + score_bed()
mix *= np.clip((END - t) / .3, 0, 1)[:, None]
mix = np.tanh(mix * 1.2) / np.tanh(1.2)
wavfile.write(os.path.join(OUT, "mix.wav"), SR, (norm(mix, .95) * 32767).astype(np.int16))
print("mix.wav", END)
