"""Sound design, synthesized (no samples): ambience per location, sfx cues, score, mix.

Motif: the turnstile. RED = two short low square buzzes. GREEN = a bright two-note chime.
The same two sounds are used every time a light turns, so the ear learns them.
"""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from voice import speak, SR

rng = np.random.default_rng(11)


def T(d):
    return np.arange(int(d * SR)) / SR


def lp(x, f, o=2):
    return sosfilt(butter(o, f, btype="low", fs=SR, output="sos"), x)


def hp(x, f, o=2):
    return sosfilt(butter(o, f, btype="high", fs=SR, output="sos"), x)


def bp(x, a, b, o=2):
    return sosfilt(butter(o, [a, b], btype="band", fs=SR, output="sos"), x)


def noise(d):
    return rng.standard_normal(int(d * SR))


def env(n, a=0.005, r=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)


def norm(x, p=1.0):
    m = np.max(np.abs(x)) or 1
    return x / m * p


def place(buf, s, t0, g=1.0):
    i = int(t0 * SR)
    if s.ndim == 1:
        s = np.stack([s, s], 1)
    a, b = max(i, 0), min(i + len(s), len(buf))
    if b > a:
        buf[a:b] += s[a - i:b - i] * g


def verb(x, wet=0.25, dec=1.2):
    n = int(dec * SR)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / (dec * SR / 6))
    ir = lp(ir, 6000)
    tail = fftconvolve(x, ir)[:len(x) + n // 2]
    out = np.zeros(len(tail))
    out[:len(x)] += x * (1 - wet)
    out += norm(tail, np.max(np.abs(x)) + 1e-9) * wet
    return out


# ------------------------------------------------------------------ sfx
def s_red():
    out = np.zeros(int(0.45 * SR))
    for k in range(2):
        t = T(0.12)
        sq = np.sign(np.sin(2 * np.pi * 196 * t)) * 0.5 + np.sign(np.sin(2 * np.pi * 233 * t)) * 0.3
        place2 = int(k * 0.17 * SR)
        out[place2:place2 + len(t)] += lp(sq, 2500) * np.minimum(1, t / 0.004) * np.exp(-t / 0.2)
    return norm(out, 0.8)


def s_green():
    out = np.zeros(int(0.9 * SR))
    for k, f in enumerate((1046.5, 1568)):
        t = T(0.7)
        tone = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2 * t)
        i = int(k * 0.11 * SR)
        out[i:i + len(t)] += tone * env(len(t), 0.003, 0.22)
    return norm(out, 0.7)


def s_ding():
    t = T(1.6)
    x = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((880, 1), (1320, 0.4), (2210, 0.2)))
    return norm(x * env(len(t), 0.002, 0.5), 0.6)


def s_door():
    t = T(0.6)
    thud = lp(noise(0.6), 180) * env(len(t), 0.002, 0.08)
    creak = bp(noise(0.6), 600, 1400) * np.exp(-((t - 0.25) / 0.12) ** 2) * 0.3
    return norm(thud * 2 + creak, 0.8)


def s_buzz():
    out = np.zeros(int(1.0 * SR))
    for k in range(2):
        t = T(0.32)
        x = np.sin(2 * np.pi * 165 * t) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 30 * t)))
        i = int(k * 0.45 * SR)
        out[i:i + len(t)] += lp(x, 900) * np.minimum(1, t / 0.01)
    return norm(out, 0.6)


def s_ring():
    out = np.zeros(int(2.2 * SR))
    for k in range(2):
        t = T(0.8)
        x = np.sin(2 * np.pi * 1300 * t) * np.sign(np.sin(2 * np.pi * 18 * t)) * 0.5 + np.sin(2 * np.pi * 1700 * t) * 0.3
        i = int(k * 1.1 * SR)
        out[i:i + len(t)] += bp(x, 600, 4000) * np.minimum(1, t / 0.01)
    return norm(out, 0.45)


def s_rip():
    t = T(0.6)
    x = bp(noise(0.6), 1500, 7000) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 37 * t))) * np.exp(-t / 0.35)
    return norm(x, 0.5)


def s_flood():
    out = np.zeros(int(2.5 * SR))
    for k in range(3):
        t = T(0.4)
        x = lp(noise(0.4), 300) * env(len(t), 0.001, 0.05) * 1.5 + bp(noise(0.4), 2000, 5000) * env(len(t), 0.001, 0.01)
        i = int(k * 0.33 * SR)
        out[i:i + len(t)] += x
    t = T(2.5)
    out += np.sin(2 * np.pi * 100 * t) * 0.05 * np.minimum(1, t / 1.0)
    return norm(out, 0.8)


def s_crash():
    t = T(3.0)
    x = lp(noise(3.0), 400) * env(len(t), 0.002, 0.5) * 2 + bp(noise(3.0), 800, 5000) * env(len(t), 0.004, 0.9) * 0.6
    x += np.sin(2 * np.pi * 45 * t) * env(len(t), 0.005, 0.6)
    return norm(verb(x, 0.3, 1.5), 0.95)


def s_clap():
    out = np.zeros(int(1.8 * SR))
    for k in range(6):
        t = T(0.08)
        i = int(k * 0.27 * SR)
        out[i:i + len(t)] += bp(noise(0.08), 800, 4000) * env(len(t), 0.001, 0.015)
    return norm(verb(out, 0.4, 1.8), 0.6)


def s_mic():
    t = T(0.4)
    return norm(lp(noise(0.4), 220) * env(len(t), 0.001, 0.05) + np.sin(2 * np.pi * 60 * t) * env(len(t), 0.01, 0.1), 0.5)


def s_dial():
    out = np.zeros(int(1.3 * SR))
    pairs = [(697, 1209), (852, 1336), (941, 1336)]
    for k, (a, b) in enumerate(pairs):
        t = T(0.12)
        i = int(k * 0.2 * SR)
        out[i:i + len(t)] += (np.sin(2 * np.pi * a * t) + np.sin(2 * np.pi * b * t)) * 0.3
    t = T(0.5)
    i = int(0.75 * SR)
    out[i:i + len(t)] += np.sin(2 * np.pi * 425 * t) * 0.2
    return out


def s_hangup():
    t = T(0.8)
    x = lp(noise(0.8), 600) * env(len(t), 0.001, 0.02)
    tone = np.sin(2 * np.pi * 425 * t) * 0.15 * (t > 0.2)
    return norm(x + tone, 0.5)


def s_washer():
    t = T(6.0)
    x = lp(noise(6.0), 200) * (0.6 + 0.4 * np.sin(2 * np.pi * 1.4 * t)) + np.sin(2 * np.pi * 50 * t) * 0.3
    return norm(x, 0.35)


def s_washer_stop():
    t = T(1.5)
    x = lp(noise(1.5), 200) * np.exp(-t / 0.4) + np.sin(2 * np.pi * (50 - 20 * t) * t) * 0.3 * np.exp(-t / 0.5)
    click = np.zeros(len(t))
    click[int(1.2 * SR):int(1.2 * SR) + 400] = 1
    return norm(x + lp(click, 2000) * 0.5, 0.4)


def s_toybuzz():
    t = T(0.6)
    return norm(lp(np.sign(np.sin(2 * np.pi * 110 * t)), 3000) * np.minimum(1, t / 0.01) * (t < 0.5), 0.6)


def s_bell():
    t = T(1.2)
    x = sum(np.sin(2 * np.pi * f * t) for f in (2300, 2900, 3700))
    return norm(x * env(len(t), 0.001, 0.15) * (1 + 0.5 * np.sin(2 * np.pi * 14 * t)), 0.35)


def s_kick():
    t = T(1.2)
    x = bp(noise(1.2), 200, 3000) * env(len(t), 0.001, 0.06) + np.sin(2 * np.pi * 180 * t) * env(len(t), 0.001, 0.3) * 0.5
    x += np.sin(2 * np.pi * 523 * t) * env(len(t), 0.001, 0.4) * 0.2
    return norm(verb(x, 0.3, 1.0), 0.9)


def s_pen():
    t = T(0.9)
    x = bp(noise(0.9), 2000, 8000) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 6 * t))) * (t < 0.8)
    return norm(x, 0.35)


def s_unplug():
    t = T(1.5)
    pop = lp(noise(1.5), 1500) * env(len(t), 0.001, 0.01)
    down = np.sin(2 * np.pi * (120 * np.exp(-t * 2)) * t) * np.exp(-t / 0.5) * 0.6
    return norm(pop + down, 0.8)


def s_buzzes():
    out = np.zeros(int(2.0 * SR))
    b = s_buzz()
    for k in range(9):
        i = int(rng.uniform(0, 0.9) * SR)
        out[i:i + len(b)] += b[:len(out) - i] * rng.uniform(0.3, 0.7)
    return norm(out, 0.6)


def s_alarm():
    out = np.zeros(int(1.2 * SR))
    for k in range(3):
        t = T(0.15)
        i = int(k * 0.3 * SR)
        out[i:i + len(t)] += np.sin(2 * np.pi * 1800 * t) * 0.5
    return out


def s_click():
    t = T(0.2)
    return norm(bp(noise(0.2), 1000, 6000) * env(len(t), 0.0005, 0.006), 0.5)


def s_gavel():
    out = np.zeros(int(1.6 * SR))
    for k in range(2):
        t = T(0.4)
        x = lp(noise(0.4), 900) * env(len(t), 0.001, 0.03) + np.sin(2 * np.pi * 320 * t) * env(len(t), 0.001, 0.06)
        i = int(k * 0.35 * SR)
        out[i:i + len(t)] += x
    return norm(verb(out, 0.45, 1.6), 0.8)


def s_block():
    t = T(0.3)
    return np.sin(2 * np.pi * 620 * t) * env(len(t), 0.002, 0.08) * 0.4


def s_cuffs():
    out = np.zeros(int(0.8 * SR))
    for k in range(4):
        t = T(0.05)
        i = int((0.1 + k * 0.07) * SR)
        out[i:i + len(t)] += bp(noise(0.05), 3000, 9000) * env(len(t), 0.0005, 0.01)
    return norm(out, 0.5)


def s_shove():
    t = T(0.5)
    return norm(lp(noise(0.5), 250) * env(len(t), 0.003, 0.08) + bp(noise(0.5), 300, 2000) * env(len(t), 0.01, 0.15) * 0.4, 0.8)


def s_doors():
    t = T(0.8)
    x = lp(noise(0.8), 300) * env(len(t), 0.001, 0.1) + bp(noise(0.8), 500, 3000) * env(len(t), 0.001, 0.05) * 0.5
    return norm(verb(x, 0.2), 0.8)


def s_siren():
    t = T(8.0)
    f = np.where((t % 1.4) < 0.7, 960, 770)
    ph = np.cumsum(2 * np.pi * f / SR)
    x = np.sin(ph) * 0.4 + np.sin(2 * ph) * 0.1
    return bp(x, 400, 3000) * np.minimum(1, t / 0.5) * np.minimum(1, (8 - t) / 1.5) * 0.35


def s_mud():
    t = T(0.9)
    x = lp(noise(0.9), 500) * (np.abs(np.sin(2 * np.pi * 2.5 * t)) ** 4)
    return norm(x, 0.4)


def s_zip():
    t = T(0.7)
    x = bp(noise(0.7), 2000, 7000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 70 * t)))
    return norm(x * np.minimum(1, t / 0.05) * (t < 0.6), 0.4)


def s_steps():
    out = np.zeros(int(2.4 * SR))
    for k in range(6):
        t = T(0.15)
        i = int(k * 0.38 * SR)
        out[i:i + len(t)] += (lp(noise(0.15), 500) + bp(noise(0.15), 2000, 6000) * 0.4) * env(len(t), 0.001, 0.025)
    return norm(verb(out, 0.35, 1.4), 0.5)


def s_pour():
    t = T(1.6)
    x = bp(noise(1.6), 500, 2500) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t)) * np.minimum(1, t / 0.1) * np.minimum(1, (1.6 - t) / 0.2)
    return norm(x, 0.3)


def s_gate():
    t = T(1.8)
    f = 300 + 150 * np.sin(2 * np.pi * 0.6 * t)
    x = bp(np.sin(np.cumsum(2 * np.pi * f / SR)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 23 * t))), 200, 2000)
    x = x * np.minimum(1, t / 0.2) * (t < 1.4) + lp(noise(1.8), 200) * env(len(t), 0.001, 0.1) * (t > 1.4)
    return norm(verb(x, 0.3, 1.3), 0.5)


def s_engine():
    t = T(4.0)
    x = lp(noise(4.0), 120) * (0.7 + 0.3 * np.sin(2 * np.pi * 11 * t)) + np.sign(np.sin(2 * np.pi * 38 * t)) * 0.15
    return norm(lp(x, 400) * np.minimum(1, t / 0.8), 0.6)


def s_waves():
    t = T(6.0)
    x = lp(noise(6.0), 900) * (0.3 + 0.7 * np.sin(np.pi * t / 3) ** 2)
    return norm(x, 0.3)


def s_sting():
    t = T(3.5)
    boom = np.sin(2 * np.pi * (55 * np.exp(-t * 0.6)) * t) * env(len(t), 0.003, 1.0)
    hit = lp(noise(3.5), 2500) * env(len(t), 0.001, 0.12) * 0.7
    braam = sum(np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * 3 * t)) for f in (73.4, 110, 146.8)) * env(len(t), 0.02, 1.2) * 0.25
    return norm(verb(boom + hit + braam, 0.35, 2.5), 1.0)


def s_end():
    x = s_sting()
    t = T(len(x) / SR)
    return x + np.sin(2 * np.pi * 36.7 * t) * env(len(t), 0.01, 1.5) * 0.4


def s_giggle(ctx):
    a, _ = speak("elena", "Ha. Mm-hm. Ha ha.", 1, [])
    return lp(a, 900) * 0.6


def s_laugh(ctx):
    who = [c for c in ctx.get("cast", []) if c in ("jason", "elena", "arthur", "mark")] or ["arthur"]
    out = None
    for w in who[:2]:
        a, _ = speak(w, "Ha ha ha!", ctx.get("ep", 1), [])
        out = a if out is None else np.concatenate([out, np.zeros(max(0, len(a) - len(out)))])[:max(len(out), len(a))] + \
            np.concatenate([a, np.zeros(max(0, len(out) - len(a)))])
    return out * 0.8


SFX = {k[2:]: v for k, v in globals().items() if k.startswith("s_")}
CTX_SFX = {"giggle", "laugh"}
GAINS = {"red": 0.55, "green": 0.5, "sting": 0.8, "end": 0.9, "siren": 0.5, "waves": 0.6, "washer": 0.6,
         "engine": 0.6, "crash": 0.8, "buzzes": 0.6, "ring": 0.6}


# ------------------------------------------------------------------ ambience
def amb(loc, d):
    n = int(d * SR)
    t = np.arange(n) / SR
    w = noise(d)
    if loc in ("street", "shop", "cemetery"):  # rain
        x = hp(w, 1800) * 0.25 + lp(w, 500) * 0.25
        drops = np.zeros(n)
        idx = rng.integers(0, n, int(d * 40))
        drops[idx] = rng.uniform(0.3, 1, len(idx))
        x += bp(drops, 2000, 6000) * 0.5
    elif loc in ("pier", "garden"):
        x = lp(w, 700) * (0.4 + 0.6 * np.sin(np.pi * t / 4) ** 2) + hp(lp(w, 3000), 800) * 0.15
    elif loc in ("yacht", "terrace"):
        x = lp(w, 900) * (0.3 + 0.7 * np.sin(np.pi * t / 3.5) ** 2) * 0.8
    elif loc in ("shipyard", "yardoffice"):
        x = lp(w, 400) * 0.6 + hp(lp(w, 2000), 600) * 0.1 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.2 * t))
    elif loc in ("laundry",):
        x = lp(w, 180) * 0.8 + np.sin(2 * np.pi * 100 * t) * 0.08
    elif loc in ("cafe", "workers", "court"):
        x = bp(w, 300, 2500) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * t)) * 0.6
    elif loc in ("interview", "station", "bank", "lockers", "lift"):
        x = lp(w, 300) * 0.4 + (np.sin(2 * np.pi * 100 * t) + 0.5 * np.sin(2 * np.pi * 200 * t)) * 0.04
    elif loc in ("edit", "suite"):
        x = lp(w, 250) * 0.35 + np.sin(2 * np.pi * 50 * t) * 0.05
    elif loc in ("flat", "balcony", "office", "lobby", "boardroom"):
        x = lp(w, 350) * 0.5 + bp(w, 400, 1200) * 0.05
    else:  # hall, bridal, kitchen, banquet, registry, mirror
        x = lp(w, 300) * 0.35
    return x


# ------------------------------------------------------------------ score
KEYS = {1: 146.83, 2: 138.59, 3: 130.81}   # D3, C#3, C3 - the floor drops a semitone each part


def score(ep_num, part, shots, total, body_end):
    n = int(total * SR)
    out = np.zeros(n)
    t = np.arange(n) / SR
    root = KEYS[part]
    # drone: root + fifth, slow swell
    drone = (np.sin(2 * np.pi * root / 2 * t) + 0.6 * np.sin(2 * np.pi * root * 0.75 * t) + 0.3 * np.sin(2 * np.pi * root * t))
    out += lp(drone, 600) * 0.12 * (0.7 + 0.3 * np.sin(2 * np.pi * t / 9))
    # plucked minor motif (piano-ish), sparse
    motif = [1, 1.189, 1.5, 1.335, 1.189, 1, 0.891, 1]
    beat = 60 / (70 + 8 * part)
    k = 0
    tt = 0.6
    while tt < body_end - 1:
        f = root * 2 * motif[k % len(motif)]
        d = T(1.6)
        note = (np.sin(2 * np.pi * f * d) + 0.4 * np.sin(2 * np.pi * 2 * f * d) + 0.15 * np.sin(2 * np.pi * 3 * f * d)) * env(len(d), 0.004, 0.45)
        i = int(tt * SR)
        seg = out[i:i + len(d)]
        seg += note[:len(seg)] * 0.07
        k += 1
        tt += beat * (2 if k % 4 else 3)
    # danger pulse: heartbeat-like sub pulse from DANGER act until body end, intensifying
    dstart = next((s["start"] for s in shots if s.get("act") == "DANGER"), body_end * 0.6)
    bstart = next((s["start"] for s in shots if s.get("act") == "BLOW"), body_end * 0.85)
    tt = dstart
    while tt < body_end - 0.5:
        prog = (tt - dstart) / max(1, body_end - dstart)
        d = T(0.35)
        thump = np.sin(2 * np.pi * 50 * d) * env(len(d), 0.002, 0.09)
        for off in (0, 0.22):
            i = int((tt + off) * SR)
            seg = out[i:i + len(d)]
            seg += thump[:len(seg)] * (0.18 + 0.2 * prog) * (0.6 if off else 1)
        tt += (1.0 - 0.35 * prog) * (0.9 if part == 3 else 1.0)
    # riser into the final blow
    rs = max(0, bstart - 3.0)
    d = T(bstart - rs) if bstart > rs else T(0.1)
    rise = bp(noise(len(d) / SR), 500, 6000) * (np.arange(len(d)) / max(1, len(d))) ** 2 * 0.12
    i = int(rs * SR)
    out[i:i + len(rise)] += rise[:len(out) - i]
    return out


def mix(tl, ep_num, part):
    total, body_end = tl["total"], tl["body_end"]
    n = int(total * SR) + SR
    dia = np.zeros((n, 2))
    fx = np.zeros((n, 2))
    amb_bus = np.zeros(n)
    speech_mask = np.zeros(n)
    for s in tl["shots"]:
        loc = s.get("loc") if s["kind"] == "scene" else None
        if loc:
            a = amb(loc, s["end"] - s["start"] + 0.3)
            fade = np.minimum(1, np.minimum(np.arange(len(a)), np.arange(len(a))[::-1]) / (0.08 * SR))
            i = int(s["start"] * SR)
            seg = amb_bus[i:i + len(a)]
            seg += (a * fade)[:len(seg)] * 0.09
        for e in s["events"]:
            if e["type"] == "line":
                a = e["audio"]
                if "rec" in e["flags"]:
                    a = a + hp(noise(len(a) / SR), 3000) * 0.01
                pan = 0.0
                g = 1.0 if "vo" not in e["flags"] else 0.95
                st = np.stack([a * (1 - pan), a * (1 + pan)], 1) * g
                if "vo" not in e["flags"] and "phone" not in e["flags"] and "rec" not in e["flags"]:
                    st = np.stack([verb(a, 0.08, 0.6)[:len(a)]] * 2, 1) * g
                place(dia, st, e["start"])
                i = int(e["start"] * SR)
                speech_mask[i:i + len(a)] = 1
            else:
                name = e["name"]
                if name not in SFX:
                    continue
                snd = SFX[name](dict(cast=[c["id"] for c in s.get("cast", [])], ep=ep_num)) if name in CTX_SFX else SFX[name]()
                place(fx, snd, e["start"], GAINS.get(name, 0.45))
    mus = score(ep_num, part, tl["shots"], total, body_end)
    mus = np.concatenate([mus, np.zeros(n - len(mus))])[:n]
    # ducking envelope from speech
    k = int(0.25 * SR)
    cs = np.concatenate([[0.0], np.cumsum(speech_mask, dtype=np.float64)])
    lo = np.clip(np.arange(n) - k // 2, 0, n)
    hi = np.clip(np.arange(n) - k // 2 + k, 0, n)
    sm = (cs[hi] - cs[lo]) / k                      # same as np.convolve(mask, ones(k)/k, "same"), O(n)
    duck = 1 - 0.55 * np.clip(sm * 1.5, 0, 1)
    music = np.stack([mus * duck] * 2, 1) * 0.9
    ambs = np.stack([amb_bus * (1 - 0.35 * np.clip(sm, 0, 1))] * 2, 1)
    master = dia + fx + music + ambs
    # silence everything after the end card begins except the end sting tail
    e0 = int((body_end + 0.0) * SR)
    fade = np.ones(n)
    fade[e0:] = np.exp(-np.arange(n - e0) / (0.9 * SR))
    master *= fade[:, None]
    master = master[:int(total * SR)]
    master /= max(1e-6, np.max(np.abs(master))) / 0.9
    return master.astype(np.float32)
