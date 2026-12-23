"""Film score and final mix, synthesised: piano, bowed strings, low brass, pulses. Follows the moods, holds and stings of the timeline."""
import os, sys, functools
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
import types  # noqa: E402
sys.modules.setdefault("voice", types.SimpleNamespace(SR=48000, speak=None))   # the old series voices are not needed here
import sound as S  # noqa: E402
SR = 48000
R = np.random.default_rng(5)


def flt(x, f, kind, o=2):
    return sosfilt(butter(o, f, btype=kind, fs=SR, output="sos"), x, axis=0)


def T(d):
    return np.arange(int(d * SR)) / SR


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


@functools.lru_cache(None)
def room(dec=2.8, dark=4200):
    n = int(dec * SR)
    t = np.arange(n) / SR
    ir = R.standard_normal((n, 2)) * np.exp(-6.2 * t / dec)[:, None]
    ir = flt(flt(ir, dark, "low"), 140, "high")
    ir[:int(.018 * SR)] = 0
    return ir / np.sqrt((ir ** 2).sum(0))


def reverb(x, wet, dec=2.8, dark=4200):
    ir = room(dec, dark)
    w = np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)
    return x + w * wet


@functools.lru_cache(400)
def piano(m, vel=1., d=4.5):
    f, t = hz(m), T(d)
    x = np.zeros(len(t))
    for k in range(1, 9):
        fk = k * f * np.sqrt(1 + .0004 * k * k)
        if fk > 9000:
            break
        for det in (-.4, .35):
            x += np.sin(2 * np.pi * (fk + det * .5) * t + k) * vel ** (k * .35) / k ** 1.5 * np.exp(-t * (.7 + .5 * k) * (f / 260) ** .4)
    x += flt(R.standard_normal(len(t)), 900, "low") * np.exp(-t / .012) * .25
    x *= np.minimum(1, t / .004) * np.minimum(1, (d - t) / .3)
    return x * .22


@functools.lru_cache(400)
def strings(m, d, bright=1500, att=.9, trem=0.):
    f, t = hz(m), T(d)
    out = np.zeros((len(t), 2))
    for i in range(6):
        det = 1 + (i - 2.5) * .0021
        vib = 1 + .0032 * np.sin(2 * np.pi * (4.7 + .23 * i) * t + i * 1.7) * np.minimum(1, t / 1.2)
        ph = np.cumsum(f * det * vib) / SR + i * .37
        saw = 2 * (ph % 1) - 1
        pan = i / 5
        out[:, 0] += saw * (1 - pan * .7)
        out[:, 1] += saw * (.3 + pan * .7)
    out = flt(flt(out, bright, "low"), 90, "high")
    e = np.minimum(1, t / att) ** 1.4 * np.minimum(1, (d - t) / min(1.2, d * .4))
    if trem:
        e = e * (1 - trem * .5 * (1 + np.sin(2 * np.pi * 11.5 * t + np.sin(2 * np.pi * .7 * t))))
    return out * e[:, None] * .05


@functools.lru_cache(100)
def pluck(m, d=.5):      # short bowed ostinato note
    f, t = hz(m), T(d)
    x = sum(2 * ((f * q * t + p) % 1) - 1 for q, p in ((1, 0), (1.004, .3), (.996, .6)))
    x = flt(x, 1300, "low") * np.minimum(1, t / .012) * np.exp(-t / .13)
    return x * .16


@functools.lru_cache(8)
def thump(f=48., d=.6):
    t = T(d)
    return np.sin(2 * np.pi * f * (1 + .8 * np.exp(-t / .03)) * t) * np.minimum(1, t / .004) * np.exp(-t / .13)


def put(buf, x, t, g=1., pan=0.):
    i = int(t * SR)
    if x.ndim == 1:
        x = np.stack([x * (1 - max(0, pan)), x * (1 + min(0, pan))], 1)
    b = min(len(buf), i + len(x))
    if i >= 0 and b > i:
        buf[i:b] += x[:b - i] * g


# chords as MIDI notes (root D minor); transposed down a semitone per part
CH = {"calm": [[50, 57, 62, 65], [46, 53, 62, 65], [53, 57, 60, 65], [48, 55, 60, 64]],
      "warm": [[50, 57, 62, 66], [55, 59, 62, 67], [47, 54, 62, 66], [45, 52, 61, 64]],
      "sad": [[50, 57, 62, 65], [46, 53, 58, 65], [43, 55, 58, 62], [45, 52, 57, 61]],
      "tense": [[38, 50, 57, 62], [38, 50, 58, 62], [39, 51, 58, 63], [38, 50, 56, 62]],
      "dark": [[38, 45, 50], [37, 44, 49], [34, 46, 53], [38, 45, 51]]}
MEL = {"calm": [77, 76, 74, None, 72, 74, 69, None], "warm": [78, 74, 81, None, 79, 78, 74, None],
       "sad": [77, None, 76, 74, None, 73, 74, None]}


def region(mood, d, tr):
    """one stretch of music of length d (+ tail)"""
    n = int((d + 3) * SR)
    dry, sus = np.zeros((n, 2)), np.zeros((n, 2))
    ch = CH[mood]
    if mood in ("calm", "warm", "sad"):
        bar = {"calm": 4.4, "warm": 4.0, "sad": 5.6}[mood]
        k = 0
        while k * bar < d - .5:
            c, t0 = ch[k % 4], k * bar
            for i, m in enumerate(c):
                put(sus, strings(m + tr, round(bar + 1.6, 2), 900 if mood == "sad" else 1200, 1.3), t0, .62)
            if mood == "sad":
                put(sus, strings(c[-1] + 12 + tr, round(bar + 1.2, 2), 1700, 1.6), t0 + .2, .5)
            steps = [0, 1, 2, 3, 2, 1] if mood != "sad" else [0, 2, 3]
            for i, s in enumerate(steps):
                put(dry, piano(c[s] + (12 if i else 0) + tr, .55 + .15 * (i == 0)), t0 + i * bar / len(steps) + R.uniform(-.012, .012), .5, R.uniform(-.3, .3))
            for i in (0, 1):
                m = MEL[mood][(2 * k + i) % 8]
                if m and k:
                    put(dry, piano(m + tr, .7), t0 + i * bar / 2 + .03, .55, .15)
            k += 1
    elif mood == "tense":
        b, k = 60 / 96 / 2, 0
        pat = [0, 0, 1, 0, 2, 0, 1, 0]
        while k * b < d - .2:
            c = ch[(k // 16) % 4]
            grow = .55 + .45 * min(1, k * b / max(8, d * .8))
            put(dry, pluck([c[0], c[1], c[2]][pat[k % 8]] + 12 * (pat[k % 8] == 0) + tr), k * b, .62 * grow * (1.25 if k % 8 == 0 else 1), .25 if k % 2 else -.25)
            if k % 8 in (0, 1.5):
                put(dry, thump(), k * b, .34 * grow)
            if k % 16 == 0:
                for m in c[:3]:
                    put(sus, strings(m + tr, round(16 * b + 1.2, 2), 800, 1.0), k * b, .55 * grow)
                put(sus, strings(c[3] + 12 + tr, round(16 * b + .8, 2), 2300, 2.0, .7), k * b, .42 * grow)
            k += 1
    else:
        bar, k = 7.2, 0
        while k * bar < d - .5:
            c, t0 = ch[k % 4], k * bar
            for m in c:
                put(sus, strings(m + tr, round(bar + 2.2, 2), 420, 2.2), t0, 1.0)
            put(sus, strings(c[-1] + 24 + tr, round(bar + 1, 2), 1900, 3.0, .35), t0 + 1, .28)
            put(dry, thump(41, .9), t0, .5)
            put(dry, piano(c[0] + tr, .9, 6.), t0, .55)
            put(dry, piano(c[-1] + 13 + tr, .4), t0 + bar * .55, .3, .3)
            k += 1
    x = dry + sus
    f = np.ones(n)
    a, r = int(min(1.4, d * .3) * SR), int(2.6 * SR)
    f[:a] = np.linspace(0, 1, a) ** 1.3
    e = int(d * SR)
    m = min(r, n - e)
    f[e:e + m] = np.linspace(1, 0, m) ** 1.6
    f[e + m:] = 0
    return x * f[:, None]


def suspense(d, tr, amount=1.):
    """the held-breath bed: heart, sub, a slowly rising glassy cluster; stops dead at the end"""
    t = T(d)
    out = np.zeros((len(t), 2))
    u = t / d
    for i, m in enumerate((74, 75, 81, 80)):
        f = hz(m + tr) * 2 ** (u * (.8 + .3 * i) / 12)
        ph = np.cumsum(f) / SR
        s = (2 * (ph % 1) - 1) * (.6 + .4 * np.sin(2 * np.pi * (9 + i) * t))
        s = flt(s, [500, 3200], "band")
        out[:, i % 2] += s * .05 * u ** 1.3
        out[:, (i + 1) % 2] += s * .025 * u ** 1.3
    sub = np.sin(2 * np.pi * 36.7 * t) * .16 * np.minimum(1, t / .5)
    out += sub[:, None]
    k = 0.
    while k < d - .2:
        put(out, thump(52, .4), k, .5 + .25 * k / d)
        if k + .24 < d:
            put(out, thump(46, .4), k + .24, .32)
        k += .92 - .18 * k / d
    e = np.minimum(1, t / .08) * np.minimum(1, (d - t) / .05)
    return out * e[:, None] * amount


def sting(tr):
    t = T(4.2)
    x = np.zeros((len(t), 2))
    x += (np.sin(2 * np.pi * (34 + 40 * np.exp(-t * 9)) * t) * np.exp(-t / .9) * .9)[:, None]
    for m in (38, 45, 50, 51, 62, 63):
        x += strings(m + tr, 4.2, 2600, .02) * np.exp(-t / 1.1)[:, None] * 2.6
    h = flt(R.standard_normal(len(t)), [180, 3200], "band") * np.exp(-t / .09) * .5
    x += h[:, None]
    put(x, piano(26 + tr + 12, 1., 4.), 0, 1.2)
    return x * .62


FXG = {"red": .30, "green": .3, "siren": .16, "waves": .3, "washer": .3, "engine": .35, "crash": .5, "buzzes": .3, "ring": .25, "alarm": .16,
       "dial": .3, "clap": .3}
AMB = {"wedding": "hall"}


def curve(x, k):
    c = np.concatenate([[0.], np.cumsum(x, dtype=np.float64)])
    n = len(x)
    lo = np.clip(np.arange(n) - k // 2, 0, n)
    hi = np.clip(lo + k, 0, n)
    return (c[hi] - c[lo]) / k


def voice_fx(x, it, loc):
    f = it["flags"]
    if "phone" in f or "rec" in f:
        x = np.tanh(flt(flt(x, 380 if "phone" in f else 220, "high", 4), 3300 if "phone" in f else 5200, "low", 4) * 2.2) / 1.7
        if "rec" in f:
            x = x + flt(R.standard_normal(len(x)), 2500, "high") * .006
        return np.stack([x, x], 1)
    x = flt(x, 70, "high")
    if it["vo"]:                       # close, warm, a hint of space
        x = x + flt(x, 190, "low") * .28
        return reverb(np.concatenate([np.stack([x, x], 1), np.zeros((int(.5 * SR), 2))]), .05, 1.1, 5000)
    wet, dec = {"lobby": (.2, 2.2), "hall": (.2, 2.4), "boardroom": (.12, 1.2), "banquet": (.17, 1.9), "court": (.2, 2.2), "station": (.14, 1.4),
                "interview": (.13, .9), "lockers": (.16, 1.4), "yardoffice": (.1, .8)}.get(loc, (.08, .8))
    if "off" in f:
        x = flt(x, 5200, "low")
    return reverb(np.concatenate([np.stack([x, x], 1), np.zeros((int(.7 * SR), 2))]), wet, dec)


def load(f):
    x, sr = sf.read(f, dtype="float64")
    if x.ndim > 1:
        x = x.mean(1)
    if sr != SR:
        g = np.gcd(sr, SR)
        x = resample_poly(x, SR // g, sr // g)
    return x


def loud(x):
    import pyloudnorm as pl
    if len(x) < .45 * SR:
        x = np.concatenate([x, np.zeros(int(.45 * SR) - len(x))])
    return pl.Meter(SR).integrated_loudness(x)


def mix(tl, out, with_laughs=None):
    N = int(round(tl["total"] * SR))
    dia, fx, mus, amb = (np.zeros((N, 2)) for _ in range(4))
    mask = np.zeros(N)
    tr = 1 - tl["part"]
    for s in tl["says"]:
        x = load(s["file"])
        g = 10 ** ((-19.5 - loud(x)) / 20)
        g *= {"angry": 1.25, "sad": .92, "cry": .95}.get(s["expr"], 1.) * (.78 if "whisper" in s["flags"] else 1)
        y = voice_fx(x * g, s, tl["shots"][s["shot"]].get("loc", ""))
        put(dia, y, s["start"])
        i = int(s["start"] * SR)
        mask[i:i + len(x)] = 1
    # music by mood, cut to near silence under held breaths
    ms = tl["moods"] + [{"start": tl["total"], "mood": None}]
    for a, b in zip(ms, ms[1:]):
        if b["start"] - a["start"] > 1:
            put(mus, region(a["mood"], b["start"] - a["start"], tr), a["start"])
    duckh = np.ones(N)
    sus = np.zeros((N, 2))
    for h in tl["holds"]:
        i, j = int(h["start"] * SR), int(h["end"] * SR)
        if h["tense"]:
            put(sus, suspense(h["end"] - h["start"], tr), h["start"])
        duckh[i:j] = .1 if h["tense"] else .55
    st = sting(tr)
    for s in tl["sfx"]:
        if s["name"] == "sting" or s["name"] == "end":
            put(sus, st, s["start"], .8)
        elif s["name"] in ("giggle", "laugh"):
            f = (with_laughs or {}).get((s["ep"], s["name"]))
            if f:
                x = load(f)
                put(fx, flt(x, 900, "low") * .5 if s["name"] == "giggle" else x * .5, s["start"])
        elif s["name"] in S.SFX:
            put(fx, np.asarray(S.SFX[s["name"]](), float), s["start"], FXG.get(s["name"], .32))
    fx = reverb(fx, .12, 1.4)
    # room tone per location
    i0 = 0
    sh = tl["shots"]
    while i0 < len(sh):
        loc = sh[i0].get("loc")
        j = i0
        while j + 1 < len(sh) and sh[j + 1].get("loc", loc) == loc:
            j += 1
        if loc:
            d = sh[j]["end"] - sh[i0]["start"] + .6
            a = S.amb(loc, d)
            b = S.amb(loc, d)
            q = np.minimum(1, np.minimum(np.arange(len(a)), np.arange(len(a))[::-1]) / (.5 * SR))
            put(amb, np.stack([a * q, b * q], 1), max(0, sh[i0]["start"] - .3), .05)
        i0 = j + 1
    mus = reverb(mus, .55)
    sus = reverb(sus, .2, 2.2)
    sp = np.clip(curve(mask, int(.5 * SR)) * 1.6, 0, 1)
    hs = curve(duckh, int(.16 * SR))
    mus *= (hs * (1 - .5 * sp))[:, None]
    mus *= 10 ** ((-23.5 - loud(mus)) / 20)
    sus *= (1 - .35 * sp)[:, None] * .75
    amb *= (1 - .3 * sp)[:, None]
    m = dia + fx + mus + sus + amb
    n = int(1.2 * SR)
    m[-n:] *= np.linspace(1, 0, n)[:, None] ** 1.2
    m[:int(.05 * SR)] *= np.linspace(0, 1, int(.05 * SR))[:, None]
    m *= 10 ** ((-14.5 - loud(m)) / 20)
    pk = np.abs(m).max(1)
    c = 10 ** (-1.5 / 20)                      # look-ahead limiter
    g = np.minimum(1, c / np.maximum(pk, 1e-9))
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    g = uniform_filter1d(minimum_filter1d(g, int(.012 * SR)), int(.008 * SR))
    m = np.clip(m * g[:, None], -c, c)
    sf.write(out, m.astype(np.float32), SR, subtype="PCM_16")
    return m


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # before engine/, which has a timeline of its own
    sys.modules.pop("timeline", None)
    sys.modules.pop("script", None)
    import timeline
    v = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "cache", "film", "voice")
    L = {(1, "giggle"): "x_giggle.wav", (14, "laugh"): "x_laugh.wav", (23, "laugh"): "x_laughs.wav"}
    mix(timeline.build(int(sys.argv[1])), sys.argv[2], {k: os.path.join(v, f) for k, f in L.items() if os.path.exists(os.path.join(v, f))})
