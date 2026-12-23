"""Sound effects, all made here from noise and simple tones, kept soft and natural. No bells, gongs or whooshes.
Each function returns a mono array at 48 kHz; d is the wanted length in seconds."""
import math

import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
RND = np.random.default_rng(7)


def T(d):
    return np.arange(int(d * SR)) / SR


def noise(d):
    return RND.standard_normal(int(d * SR))


def lp(x, f, o=2):
    return sosfilt(butter(o, min(f, SR * .45), "low", fs=SR, output="sos"), x)


def hp(x, f, o=2):
    return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)


def bp(x, a, b, o=2):
    return sosfilt(butter(o, (a, b), "band", fs=SR, output="sos"), x)


def ex(d, k):
    return np.exp(-T(d) * k)


def norm(x, p=1.0):
    return x * p / (np.abs(x).max() + 1e-9)


def put(buf, x, t, g=1.0):
    i = int(t * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(x))
    buf[i:j] += x[:j - i] * g


def fade(x, a=.02, b=.06):
    n, m = min(len(x) // 2, int(a * SR)), min(len(x) // 2, int(b * SR))
    x = x.copy()
    if n:
        x[:n] *= np.linspace(0, 1, n)
    if m:
        x[-m:] *= np.linspace(1, 0, m)
    return x


def thump(f=70, d=.25, k=18, sweep=1.6):
    t = T(d)
    return np.sin(2 * np.pi * (f * t + f * (sweep - 1) / 30 * (1 - np.exp(-30 * t)))) * np.exp(-k * t)


def footstep(wet=False, hard=1.0):
    x = thump(RND.uniform(62, 80), .16, 30) * .9
    x[:int(.05 * SR)] += lp(noise(.05), 900) * ex(.05, 70) * .9 * hard
    if wet:
        n = bp(noise(.16), 900, 4200) * ex(.16, 26)
        x += n * .32
    return x


def steps(d, cadence=2.1, wet=False):
    b = np.zeros(int(d * SR))
    t = .1
    while t < d:
        put(b, footstep(wet), t, RND.uniform(.75, 1))
        t += 1 / cadence * RND.uniform(.95, 1.05)
    return norm(b, .55)


def run(d):
    b = np.zeros(int(d * SR))
    t = .05
    while t < d:
        put(b, footstep(True, 1.3), t, RND.uniform(.8, 1))
        t += .2 * RND.uniform(.94, 1.06)
    return norm(b, .7)


def drone(d):
    t = T(d)
    m = 1 + .05 * np.sin(2 * np.pi * .7 * t) + .02 * np.sin(2 * np.pi * 5.3 * t)
    x = sum(np.sin(2 * np.pi * np.cumsum(f * m) / SR * h + p) / h for f, p in ((148, 0), (153, 1), (161, 2)) for h in (1, 2, 3, 5))
    x = lp(x, 1500) + .35 * bp(noise(d), 500, 2200) * (1 + .5 * np.sin(2 * np.pi * 31 * t))
    return fade(norm(x, .4), .5, .6)


def hover(d):
    t = T(d)
    x = np.sin(2 * np.pi * 196 * t) + .5 * np.sin(2 * np.pi * 294 * t + .4) + .25 * np.sin(2 * np.pi * 392.7 * t)
    return fade(norm(x * (1 + .15 * np.sin(2 * np.pi * 2.6 * t)) + .3 * bp(noise(d), 300, 1100), .16), .5, .7)


def breath(d):
    b = np.zeros(int(d * SR))
    t, k = 0.0, 0
    while t < d:
        L = .42 if k % 2 == 0 else .5
        n = bp(noise(L), 500 if k % 2 else 800, 2400 if k % 2 else 3600) * np.sin(np.pi * T(L) / L) ** 1.6
        put(b, n, t, .9 if k % 2 else .6)
        t += L + (.08 if k % 2 == 0 else .16)
        k += 1
    return norm(b, .28)


def curtain(d=1.8):
    n = bp(noise(d), 250, 1500) * np.sin(np.pi * T(d) / d) ** 1.2
    return norm(n * (1 + .4 * lp(noise(d), 9) / .05 * .05), .16)


def tick(f=1500, k=70, d=.09):
    return bp(noise(d), f * .6, f * 1.7) * ex(d, k) + .4 * np.sin(2 * np.pi * f * .5 * T(d)) * ex(d, k * 1.3)


def plate(d=.3):
    b = np.zeros(int(.35 * SR))
    put(b, thump(150, .12, 45), 0, .6); put(b, tick(1900, 60), .004, .8); put(b, tick(1700, 75), .07, .35)
    return norm(b, .42)


cup = plate


def shimmer(d=2.4):
    t = T(d)
    x = sum(np.sin(2 * np.pi * f * t + i) * (1 + .3 * np.sin(2 * np.pi * (.6 + .17 * i) * t)) for i, f in enumerate((262, 330, 392, 523)))
    return norm(lp(x, 1400) * np.sin(np.pi * t / d) ** 1.5, .14)


def carstop(d=1.4):
    t = T(1.4)
    f = 210 * np.exp(-t * 1.9) + 45
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + .4 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    n = bp(noise(1.4), 350, 1500) * np.exp(-((t - .35) / .3) ** 2)
    return fade(norm(x * np.exp(-t * 2.2) + .7 * n, .5), .02, .2)


def static(d):
    n = hp(lp(noise(d), 6500), 500)
    gate = (lp(np.abs(noise(d)), 22) > np.quantile(lp(np.abs(noise(d)), 22), .35)).astype(float)
    return fade(norm(n * lp(gate, 200), .3), .004, .05)


def thud(d=.8):
    return norm(thump(48, .8, 6, 2.2) + .25 * lp(noise(.8), 200) * ex(.8, 9), .85)


def heart(d):
    b = np.zeros(int(d * SR))
    t = .1
    while t < d:
        put(b, thump(54, .2, 22), t, 1); put(b, thump(46, .22, 20), t + .22, .7)
        t += .86
    return norm(b, .75)


def piece(d=.2):
    return norm(thump(240, .1, 60) + .6 * tick(900, 90, .1), .5)


def paper(d=1.2):
    b = np.zeros(int(1.3 * SR))
    for _ in range(26):
        L = RND.uniform(.015, .07)
        put(b, bp(noise(L), 1400, 6500) * np.sin(np.pi * T(L) / L), RND.uniform(0, 1.0), RND.uniform(.2, 1))
    return norm(b, .24)


def clock(d):
    b = np.zeros(int(d * SR))
    t, k = .2, 0
    while t < d:
        put(b, tick(1250 if k % 2 else 1600, 110, .05), t, 1)
        t += .5; k += 1
    return norm(b, .2)


def unplug(d=1.6):
    t = T(1.5)
    f = 420 * np.exp(-t * 3.2) + 30
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.4)
    b = np.zeros(int(1.6 * SR))
    put(b, tick(2100, 80), 0, .9); put(b, tick(1300, 60), .05, .9); put(b, x, .08, .55)
    return norm(b, .5)


def powerdown(d=3.0):
    """The whole city goes: a long fall into nothing."""
    t = T(3.0)
    f = 300 * np.exp(-t * 1.25) + 18
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + .5 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR) + .3 * np.sign(np.sin(2 * np.pi * np.cumsum(f * .5) / SR))
    return norm(lp(x, 1600) * np.exp(-t * .9) + thump(40, 3.0, 2.2, 2) * .8, .8)


def alarm(d):
    t = T(d)
    f = np.where((t % .9) < .45, 392, 311)
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) + .5 * np.sin(2 * np.pi * np.cumsum(f * .5) / SR)
    return fade(norm(lp(x, 1100), .3), .02, .1)


def lock(d=.5):
    b = np.zeros(int(.6 * SR))
    put(b, thump(95, .2, 24), 0, 1); put(b, tick(800, 50), .01, .8); put(b, thump(130, .15, 34), .17, .7); put(b, tick(1000, 60), .18, .6)
    return norm(b, .6)


def robo(d):
    b = np.zeros(int(d * SR))
    t = .08
    while t < d:
        w = T(.24)
        put(b, np.sin(2 * np.pi * np.cumsum(170 + 90 * np.sin(np.pi * w / .24)) / SR) * np.sin(np.pi * w / .24) ** 2, t - .06 if t > .06 else 0, .16)
        put(b, thump(58, .26, 17), t + .1, 1); put(b, bp(noise(.12), 300, 1400) * ex(.12, 40), t + .1, .5)
        t += .46
    return norm(b, .62)


def bang(d):
    b = np.zeros(int(d * SR))
    t = 0.0
    while t < d:
        put(b, thump(88, .3, 15) + .35 * np.sin(2 * np.pi * 203 * T(.3)) * ex(.3, 20) + .5 * lp(noise(.3), 700) * ex(.3, 45), t, RND.uniform(.8, 1))
        t += .19 if RND.random() < .75 else .34
    return norm(b, .75)


def door(d=.8):
    b = np.zeros(int(1.0 * SR))
    put(b, lock(), 0, .9)
    t = T(.6)
    put(b, np.sin(2 * np.pi * np.cumsum(150 + 60 * t + 12 * np.sin(2 * np.pi * 17 * t)) / SR) * np.sin(np.pi * t / .6) ** 2, .2, .10)
    return norm(b, .55)


def slam(d=1.0):
    return norm(thump(60, 1.0, 7, 2.4) + .8 * lp(noise(1.0), 900) * ex(1.0, 24) + .3 * np.sin(2 * np.pi * 118 * T(1.0)) * ex(1.0, 9), .95)


def cloth(d=.4):
    return norm(bp(noise(.4), 300, 2000) * np.sin(np.pi * T(.4) / .4) ** 2, .14)


def coin(d=.5):
    """A coin landing on a hand: two dull taps, no ring."""
    b = np.zeros(int(.4 * SR))
    put(b, tick(2600, 90, .06), 0, .5); put(b, thump(180, .1, 50), .24, .8); put(b, tick(1800, 90, .06), .24, .5)
    return norm(b, .4)


def spray(d):
    return fade(norm(bp(noise(d), 1500, 7000) * (1 + .1 * lp(noise(d), 12)), .14), .05, .1)


def birds(d):
    b = np.zeros(int(d * SR))
    t = .3
    while t < d:
        f0 = RND.uniform(2300, 3800)
        for k in range(RND.integers(2, 6)):
            L = RND.uniform(.05, .12)
            u = T(L) / L
            put(b, np.sin(2 * np.pi * np.cumsum(f0 * (1 + .18 * np.sin(np.pi * u) * RND.choice((-1, 1)))) / SR) * np.sin(np.pi * u) ** 2, t + k * .14, RND.uniform(.15, .8))
        t += RND.uniform(.8, 2.6)
    return norm(b + lp(noise(d), 400) * .02, .22)


def rain(d):
    n = bp(noise(d), 500, 7000) * .5 + lp(noise(d), 500) * .35
    b = np.zeros(int(d * SR))
    for _ in range(int(d * 38)):
        put(b, tick(RND.uniform(900, 2600), 160, .03), RND.uniform(0, d), RND.uniform(.1, .7))
    return norm(n * .32 + b * .8, .42)


def city(d):
    t = T(d)
    n = lp(noise(d), 320, 3) * (1 + .3 * np.sin(2 * np.pi * .13 * t)) + .12 * bp(noise(d), 400, 1400)
    return norm(n, .4)


def room(d):
    return norm(lp(noise(d), 220, 3) + .1 * np.sin(2 * np.pi * 100 * T(d)) * .1, .28)


def cafe(d):
    b = np.zeros(int(d * SR))
    for v in range(5):                      # five murmuring voices, no words
        t = RND.uniform(0, 1)
        f0 = RND.uniform(105, 215)
        while t < d:
            L = RND.uniform(.09, .24)
            u = T(L)
            src = sum(np.sin(2 * np.pi * f0 * RND.uniform(.97, 1.04) * h * u) / h for h in range(1, 9))
            fm = RND.uniform(380, 900)
            put(b, bp(src, fm * .7, fm * 1.7) * np.sin(np.pi * u / L), t, RND.uniform(.2, .6))
            t += L + (RND.uniform(.02, .08) if RND.random() < .8 else RND.uniform(.4, 1.6))
    for _ in range(int(d / 2.5)):
        put(b, tick(RND.uniform(1500, 2300), 80), RND.uniform(0, d), .5)
    return norm(lp(b, 1700) + lp(noise(d), 300) * .3, .3)


def sea(d):
    t = T(d)
    w = .55 + .45 * np.sin(2 * np.pi * t / 7.3 - 1.2) * np.sin(2 * np.pi * t / 11.9 + .4)
    return norm(bp(noise(d), 180, 2600, 1) * w ** 1.5, .4)


def crowd(d):
    x = cafe(d)
    return norm(x, .35)


AMB = dict(rain=rain, birds=birds, city=city, room=room, cafe=cafe, sea=sea, crowd=crowd, drone=drone)
LONG = {"run", "steps", "drone", "hover", "breath", "static", "heart", "clock", "alarm", "robo", "bang", "spray"}     # these last as long as asked
FX = {k: v for k, v in globals().items() if callable(v) and k in (
    "run steps drone hover breath curtain plate cup shimmer carstop static thud heart piece paper clock unplug powerdown alarm lock robo bang door slam cloth coin spray").split()}


if __name__ == "__main__":
    for k, f in {**AMB, **FX}.items():
        x = f(3.0)
        assert np.isfinite(x).all(), k
        s = np.abs(np.fft.rfft(x)) ** 2
        hz = np.fft.rfftfreq(len(x), 1 / SR)
        # how much of the energy sits in one narrow ringing partial above 700 Hz (a bell would)
        hi = s[hz > 700]
        print(f"{k:9s} {len(x) / SR:.2f}s peak {np.abs(x).max():.2f} centroid {int((s * hz).sum() / s.sum())}")
