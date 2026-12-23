"""Performance: turns the timeline into per-frame body, face, gaze and hand curves (NP numbers per character per frame)."""
import functools, os
import numpy as np
import soundfile as sf
from scipy.ndimage import gaussian_filter1d as gf

FPS, NP = 24, 36
#          smile asym  up  furrow squint worry open
EXPR = {"neutral": (.05, 0, .05, .05, .05, 0, 0), "smile": (.62, .1, .2, 0, .18, 0, 0), "grin": (.95, .25, .25, .05, .3, 0, .06), "smirk": (.5, .85, .12, .15, .3, 0, 0),
        "tender": (.32, .05, .15, 0, .12, .28, 0), "worry": (-.15, 0, .30, .22, 0, .7, 0), "fear": (-.25, 0, .72, .1, 0, .9, .07), "shock": (-.1, 0, 1.0, 0, 0, .55, .15),
        "sad": (-.35, 0, .15, .05, .22, .95, 0), "cry": (-.5, 0, .12, .1, .5, 1.1, .03), "angry": (-.3, .15, .05, 1.1, .38, 0, .03), "cold": (-.06, .1, 0, .5, .34, 0, 0),
        "vo": (0, 0, .08, .1, .06, .12, 0)}
REST = {"m": ((.82, -2.42, .20), (-.82, -2.42, .20)), "f": ((.74, -2.18, .16), (-.74, -2.18, .16)), "back": ((.18, -2.05, -.62), (-.18, -2.12, -.60)),
        "clasp": ((.10, -1.78, .66), (-.12, -1.74, .70)), "fold": ((-.40, -1.28, .52), (.42, -1.16, .56)), "sit": ((.40, -1.50, 1.12), (-.42, -1.50, 1.08)),
        "lap": ((.30, -1.95, .95), (-.30, -1.92, .98)), "hip": ((.86, -1.95, .10), (-.82, -2.42, .20)), "give": ((.30, -1.45, 1.05), (-.16, -1.36, 1.30)), "pocket": ((.80, -2.0, .22), (-.82, -2.42, .20))}
STANCE = {"victor": "back", "elena": "clasp", "nina": "fold", "ruth": "clasp", "ellis": "back", "celeste": "clasp", "planner": "clasp", "clerk": "clasp",
          "guard": "clasp", "officer": "back", "leo": "pocket", "arthur": "pocket", "reporter": "clasp"}


@functools.lru_cache(4096)
def lips(path):
    """mouth opening and rounding per film frame from the voice itself"""
    if not os.path.exists(path):          # not voiced yet: babble, for previews only
        q = np.arange(200)
        return .45 + .4 * np.sin(q * 1.3), .3 + 0 * q
    x, sr = sf.read(path, dtype="float32")
    if x.ndim > 1:
        x = x.mean(1)
    n = int(np.ceil(len(x) / sr * FPS)) + 1
    o, r = np.zeros(n), np.zeros(n)
    w = int(sr / FPS * 1.4)
    win = np.hanning(w)
    f = np.fft.rfftfreq(w, 1 / sr)
    lo, mid, hi = (f > 200) & (f < 550), (f >= 550) & (f < 1300), (f >= 1300) & (f < 3500)
    for i in range(n):
        a = int(i * sr / FPS) - w // 2
        s = np.zeros(w, np.float32)
        b, e = max(0, a), min(len(x), a + w)
        if e > b:
            s[b - a:e - a] = x[b:e]
        S = np.abs(np.fft.rfft(s * win)) ** 2
        E = S[(f > 150) & (f < 4000)].sum()
        o[i] = E ** .3
        r[i] = S[lo].sum() / (S[lo].sum() + S[mid].sum() + 1.4 * S[hi].sum() + 1e-9)
    o /= max(1e-6, np.percentile(o, 93))
    o = np.clip((o - .20) / .80, 0, 1.05)
    o = gf(o, .55)
    return np.clip(o * (1.02 - .35 * r), 0, 1) * .92, gf(np.clip((r - .45) * 1.8, 0, 1), .9)


def wob(t, seed, f=1.0):
    r = np.random.default_rng(seed)
    a = r.uniform(0, 6.28, 4)
    return .5 * np.sin(t * .9 * f + a[0]) + .3 * np.sin(t * 1.7 * f + a[1]) + .2 * np.sin(t * 2.9 * f + a[2])


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def seg(t, a, b, r=.3):
    return ease((t - a) / r) * (1 - ease((t - b) / r))


def person(t0, n, p, says, partner=None, seed=0):
    """p: dict(id, x, z, yaw, headyaw, expr, sit, walk, look, headh, flags, pose, size, fem). t0: film time of frame 0.
    says: every spoken line of this character that touches the shot."""
    t = t0 + np.arange(n) / FPS
    A = np.zeros((n, NP), np.float32)
    A[:, 34] = 1
    T = np.arange(n) / FPS
    fem = p["fem"]
    sz = p["size"]
    # ---- expression, cross-faded with the acting note of each own line
    e0 = np.array(EXPR[p["expr"]])
    E = np.repeat(e0[None], n, 0)
    speak = np.zeros(n)
    op, ro = np.zeros(n), np.zeros(n)
    for s in says:
        if s["vo"] or {"off", "phone", "rec"} & set(s["flags"]):
            continue
        k = seg(t, s["start"] - .25, s["end"] + .25, .3)[:, None]
        E = E * (1 - k) + np.array(EXPR[s["expr"]]) * k
        speak = np.maximum(speak, seg(t, s["start"], s["end"], .12))
        o, r = lips(s["file"])
        u = (t - s["start"]) * FPS
        g = (u >= 0) & (u < len(o) - 1)
        op[g] = np.interp(u[g], np.arange(len(o)), o)
        ro[g] = np.interp(u[g], np.arange(len(r)), r)
    q = 1 + .10 * wob(t, seed + 3, .8)
    A[:, 13] = np.clip(op + E[:, 6] * (1 - speak), 0, 1)
    A[:, 14] = ro
    em = gf(op, 3.0)                                # emphasis of the voice drives brows and head
    A[:, 15] = E[:, 0] * q
    A[:, 16] = E[:, 1]
    A[:, 17] = np.clip(E[:, 2] + .32 * np.maximum(0, em - .35) * (1 if p["expr"] != "angry" else 0), 0, 1.2)
    A[:, 18] = E[:, 3]
    A[:, 19] = E[:, 4]
    A[:, 21] = E[:, 5] * (1 + .08 * wob(t, seed + 9))
    # ---- blinks
    r = np.random.default_rng(seed + int(t0 * 10))
    b = np.zeros(n)
    c = r.uniform(.3, 2.2)
    while c < n / FPS:
        b += np.exp(-((T - c) / .062) ** 2)
        c += r.uniform(1.7, 4.6) * (1.5 if p["expr"] in ("cold", "shock") else 1)
    A[:, 20] = np.clip(b * 1.02, 0, 1)
    # ---- place and walk
    x, z = np.full(n, p["x"]), np.full(n, p["z"])
    wk = p.get("walk")
    if wk == "path":
        (x0, z0), (x1, z1) = p["path"]
        L = float(np.hypot(x1 - x0, z1 - z0))
        v = p.get("speed", 1.0)
        s = np.minimum(v * T, L)
        rem = np.clip((L - v * T) / (.45 * v), 0, 1)
        s = np.where(v * T < L - .22 * v, v * T, L - .22 * v * ease(np.clip(1 - (v * T - (L - .22 * v)) / (.5 * v), 0, 1)))
        x, z = x0 + (x1 - x0) * s / L, z0 + (z1 - z0) * s / L
        amt = ease(rem) * min(1, .55 + .45 * v)
        A[:, 22] = 2 * np.pi * s / (.784 * min(1, .55 + .45 * v)) + 1
        A[:, 23] = amt
        yw = np.arctan2(x1 - x0, z1 - z0)
        stop = (1 - ease(rem))
        yaw = yw * (1 - stop) + p["yaw"] * stop
    elif wk == "treadmill":
        v = p.get("speed", 1.0)
        A[:, 22] = 2 * np.pi * v * T / .784
        A[:, 23] = 1
        yaw = np.full(n, p["yaw"]) + .02 * wob(t, seed)
    else:
        yaw = np.full(n, p["yaw"]) + .055 * wob(t, seed, .45)
        x = x + .020 * wob(t, seed + 1, .42) * (0.25 if p["sit"] else 1)          # weight shifts
        rs, c, to = np.random.default_rng(seed + 77 + int(t0 * 10)), 0., 0.
        shift = np.zeros(n)
        c = rs.uniform(.5, 1.8)
        while c < n / FPS:                           # from one foot to the other
            nw = rs.choice([-1, 1]) * rs.uniform(.5, 1)
            shift += (nw - to) * ease((T - c) / rs.uniform(.55, .9))
            to = nw
            c += rs.uniform(1.8, 4.2)
        x = x + .032 * shift * (.3 if p["sit"] else 1)
        yaw = yaw + .10 * shift * (.5 if p["sit"] else 1)
    A[:, 0], A[:, 2], A[:, 3] = x, z, yaw
    walking = A[:, 23]
    # ---- spine: breath, lean into the words, recoil on shock
    br = np.sin(2 * np.pi * T / (3.4 if p["expr"] not in ("fear", "cry", "angry", "shock") else 2.1) + seed)
    A[:, 30] = br * (1.0 if p["expr"] not in ("fear", "cry") else 1.8)
    lean = {"angry": .10, "fear": -.05, "shock": -.06, "sad": .07, "cry": .10, "cold": .01, "worry": .03}.get(p["expr"], .02)
    A[:, 4] = lean + .060 * em * speak + .008 * br + .02 * walking + (.06 if p["sit"] else 0)
    A[:, 5] = .042 * wob(t, seed + 5, .5)
    A[:, 6] = .085 * wob(t, seed + 6, .5) + .05 * speak * em * wob(t, seed + 7, 1.1)
    # ---- head and eyes
    look = np.repeat(np.array(p["look"], float)[None], n, 0)
    if partner is not None:
        look = partner(t)
    hy = 1.655 * sz - (.372 if p["sit"] else 0)
    away = np.zeros(n)
    aside = np.zeros(n)                              # signed: the head goes with the eyes
    listen = np.zeros(n)
    c = r.uniform(1.6, 3.5)
    while c < n / FPS:                               # thinking eyes: a glance down or aside
        d = r.uniform(.5, 1.3)
        ev = seg(T, c, c + d, .16) * r.choice([1, .7])
        away = np.maximum(away, ev)
        aside += seg(T, c - .03, c + d, .34) * r.choice([-1, 1]) * r.uniform(.16, .36)
        cn = c + d + r.uniform(.5, 1.2)
        for q2 in (0, .42):                          # a small nod while listening
            listen += np.exp(-((T - cn - q2) / .15) ** 2) * r.uniform(.4, 1)
        c += d + r.uniform(2.2, 5) * (.6 if p["expr"] in ("sad", "worry", "fear", "cry", "vo") else 1.2)
    side = np.sign(np.sin(seed * 7.7 + .5)) or 1
    # quick saccades keep the eyes alive
    sac = np.zeros((n, 2))
    k = 0
    while k < n:
        m = int(r.uniform(10, 34))
        sac[k:k + m] = r.normal(0, 1, 2) * (.035, .02)
        k += m
    sac = gf(sac, .5, axis=0)
    dn = -.55 if p["expr"] in ("sad", "cry", "vo", "worry") else -.18
    g = look + np.stack([away * side * .55 + sac[:, 0], away * dn + sac[:, 1], 0 * t], 1)
    A[:, 10:13] = g
    base = np.arctan2(look[:, 0] - x, look[:, 2] - z)
    lim = p.get("maxturn", .85)
    hd = np.clip(base - yaw, -lim, lim) * p.get("turn", .80) + yaw
    nod = .065 * (em - gf(em, 9)) * 2.2 * speak
    drop = {"sad": .13, "cry": .20, "cold": .045, "angry": .04, "smirk": -.03, "fear": -.03, "shock": -.05, "smile": -.02}.get(p["expr"], .02)
    A[:, 7] = gf(hd + aside * (1 - .45 * speak) + .060 * wob(t, seed + 11, .6) + .045 * speak * wob(t, seed + 12, 1.5), 2.2)
    A[:, 8] = drop + nod + .06 * away * (1 if dn < -.3 else .3) + .075 * listen * (1 - speak) + .05 * np.abs(aside) + .016 * wob(t, seed + 13, .9)
    A[:, 9] = .050 * wob(t, seed + 14, .55) + {"tender": .07, "sad": .05, "smirk": -.05, "worry": .03}.get(p["expr"], 0) * side
    # a disbelieving shake when the news lands
    if p["expr"] == "shock" and n > 30:
        A[:, 7] += .05 * np.sin(T * 5.2) * seg(T, .9, 1.9, .3)
    # ---- arms: natural rest, swing with the walk, never thrown up while talking
    pose = p.get("pose") or ("sit" if p["sit"] else STANCE.get(p["id"], "f" if fem else "m"))
    l, rr = (np.repeat(np.array(v, float)[None], n, 0) for v in REST[pose])
    if fem and pose not in ("f",):
        l[:, 0] *= .86
        rr[:, 0] *= .86
    if walking.max() > 0:
        w = walking[:, None]
        sw = np.sin(A[:, 22])
        R = REST["f" if fem else "m"]
        l = l * (1 - w) + w * (np.array(R[0]) + np.stack([0 * t - .03, .10 * np.abs(sw), .62 * sw], 1))
        rr = rr * (1 - w) + w * (np.array(R[1]) + np.stack([0 * t + .03, .10 * np.abs(sw), -.62 * sw], 1))
    bit = .05 * em * speak
    ges = gf(speak * np.clip(em * 1.5, 0, 1), 7) * (1 - walking)
    if pose in ("m", "f", "hip", "pocket", "clasp", "sit", "lap"):
        s1, s2 = np.clip(.5 + .9 * wob(t, seed + 31, .9), 0, 1), np.clip(.35 + .9 * wob(t, seed + 32, .8), 0, 1)
        up = .30 if p["sit"] or pose == "clasp" else .62
        rr += (ges * s1)[:, None] * np.array((-.02, up * .75, up))
        l += (ges * s2)[:, None] * np.array((.02, up * .75, up))
    l += np.stack([.015 * wob(t, seed + 21), bit + .012 * br, .02 * wob(t, seed + 22)], 1)
    rr += np.stack([.015 * wob(t, seed + 23), bit * .7 + .012 * br, .02 * wob(t, seed + 24)], 1)
    rel = np.clip(A[:, 7] - yaw, -.8, .8)            # the ears move with the head
    ear = np.stack([0 * t, 0 * t, np.sin(rel)], 1)
    if "phone" in p["flags"]:
        h = np.array((-.50, .42, .34))
        rr = rr * 0 + h + .30 * ear + np.stack([.01 * wob(t, seed), .01 * wob(t, seed + 1), 0 * t], 1)
        A[:, 32] = .85
    for a, bb in p.get("lies", ()):                  # the tell: left hand to the left ear
        k = seg(t, a, bb, .42)[:, None]
        l = l * (1 - k) + k * (np.array((.50, .46, .30)) - .36 * ear + np.stack([0 * t, .02 * np.sin(T * 9), 0 * t], 1)) + np.array((.22, 0, .30)) * (k * (1 - k) * 4)
        A[:, 31] = np.maximum(A[:, 31], k[:, 0] * .45)
    A[:, 24:27], A[:, 27:30] = l, rr
    A[:, 31] = np.maximum(A[:, 31], .22 + (.5 if p["expr"] == "angry" else 0))
    A[:, 32] = np.maximum(A[:, 32], .22 + (.5 if p["expr"] == "angry" else 0))
    A[:, 33] = 1 if p["sit"] else 0
    A[:, 35] = 1 if p["sit"] else 0
    return A


def head_of(A, sz):
    """world position of the eyes, for partners to look at"""
    return np.stack([A[:, 0] + .05 * np.sin(A[:, 3]), np.where(A[:, 33] > .5, 1.655 * sz - .372, 1.655 * sz) + .0 * A[:, 0], A[:, 2] + .05 * np.cos(A[:, 3])], 1)
