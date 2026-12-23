"""The music of the series, written note by note and played by sampled instruments (FluidR3 GM).

One small tune, Noah's motif, returns in every cue: bright when the world looks perfect, slow and dark when it
does not. No bells, chimes or gongs anywhere.
"""
import hashlib
import math
import os
import random
import struct
import subprocess

import numpy as np
import soundfile as sf

import dsl

SR = 48000
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
VER = 3
# General MIDI programs used
PIANO, NYLON, STEEL, MARIMBA, UPRIGHT, SYNBASS, VIOLIN, CELLO, TREM, PIZZ, HARP = 0, 24, 25, 12, 32, 38, 40, 42, 44, 45, 46
STRINGS, SLOWSTR, CHOIR, HORN, BRASS, OBOE, BASSOON, CLAR, FLUTE, PAD, TAIKO, TBONE, EBASS = 48, 49, 52, 60, 61, 68, 70, 71, 73, 89, 116, 57, 33

MAJ = [0, 2, 4, 5, 7, 9, 11]
MIN = [0, 2, 3, 5, 7, 8, 10]
# the motif as scale degrees (0 = tonic) and lengths in beats
MOTIF = [(-3, 1), (0, 1), (1, 1), (2, 2.0), (1, .5), (-1, .5), (0, 2)]
ANSWER = [(4, 1), (3, .5), (2, .5), (1, 1), (2, 1), (0, 1), (-3, 3)]


class Score:
    def __init__(self, bpm, tonic, scale, seed=0, beats=4):
        self.bpm, self.tonic, self.scale, self.bar = bpm, tonic, scale, beats
        self.ev = []            # (beat, len, program, note, vel, pan)
        self.rnd = random.Random(seed)

    def deg(self, d, octv=0):
        o, k = divmod(d, 7)
        return self.tonic + 12 * (o + octv) + self.scale[k]

    def n(self, prog, beat, length, note, vel, pan=64, loose=0.012):
        b = max(0.0, beat + self.rnd.uniform(-loose, loose))
        self.ev.append((b, length, prog, int(note), int(max(8, min(124, vel + self.rnd.randint(-5, 5)))), pan))

    def chord(self, root, octv=0, kind=(0, 2, 4)):
        return [self.deg(root + k, octv) for k in kind]

    def pad(self, prog, b0, prog_list, vel, octv=0, kind=(0, 2, 4), pan=64):
        for i, r in enumerate(prog_list):
            for x in self.chord(r, octv, kind):
                self.n(prog, b0 + i * self.bar, self.bar * 1.02, x, vel, pan)

    def arp(self, prog, b0, prog_list, vel, step=.5, pat=(0, 2, 4, 2), octv=0, length=None, pan=64, accent=8):
        k = int(round(self.bar / step))
        for i, r in enumerate(prog_list):
            for j in range(k):
                p = pat[j % len(pat)]
                if p is None:
                    continue
                self.n(prog, b0 + i * self.bar + j * step, length or step * .95, self.deg(r + p, octv), vel + (accent if j == 0 else 0), pan)

    def bass(self, prog, b0, prog_list, vel, hits=((0, 1.8), (2, 1.6)), octv=-2):
        for i, r in enumerate(prog_list):
            for b, l in hits:
                self.n(prog, b0 + i * self.bar + b, l, self.deg(r % 7, octv), vel)

    def tune(self, prog, b0, notes, vel, octv=1, stretch=1.0, pan=64):
        b = b0
        for d, l in notes:
            if d is not None:
                self.n(prog, b, l * stretch * .97, self.deg(d, octv), vel, pan)
            b += l * stretch
        return b

    def drum(self, b0, pat, vel, step=.25):
        """pat: dict of GM drum note -> string of 16 signs per bar, x loud, o soft"""
        for note, line in pat.items():
            for j, c in enumerate(line):
                if c != ".":
                    self.n("D", b0 + j * step, .2, note, vel if c == "x" else vel * .6, loose=.006)

    # ------------------------------------------------ midi file
    def write(self, path):
        TPQ = 480
        chans, tracks = {}, {}
        free = [c for c in range(16) if c != 9]
        for b, l, prog, note, vel, pan in self.ev:
            key = "D" if prog == "D" else (prog, pan)
            if key not in chans:
                chans[key] = 9 if key == "D" else free.pop(0)
                tracks[key] = []
            tracks[key].append((int(b * TPQ), 1, note, vel))
            tracks[key].append((int((b + l) * TPQ), 0, note, 0))

        def vlq(n):
            out = [n & 127]
            while n > 127:
                n >>= 7
                out.insert(0, (n & 127) | 128)
            return bytes(out)
        data = b"\0\xff\x51\x03" + struct.pack(">I", int(60e6 / self.bpm))[1:] + b"\0\xff\x2f\0"
        out = [data]
        for key, evs in tracks.items():
            ch = chans[key]
            d = b""
            if key != "D":
                d += b"\0" + bytes([0xC0 | ch, key[0]]) + b"\0" + bytes([0xB0 | ch, 10, key[1]])
            d += b"\0" + bytes([0xB0 | ch, 91, 70])
            t = 0
            for tt, on, note, vel in sorted(evs):
                d += vlq(tt - t) + bytes([(0x90 if on else 0x80) | ch, note & 127, vel])
                t = tt
            out.append(d + b"\0\xff\x2f\0")
        with open(path, "wb") as f:
            f.write(b"MThd" + struct.pack(">IHHH", 6, 1, len(out), TPQ))
            for d in out:
                f.write(b"MTrk" + struct.pack(">I", len(d)) + d)


# ---------------------------------------------------------------- the cues: every one fills the asked number of bars
def _bars(s, dur):
    return max(2, math.ceil(dur * s.bpm / 60 / s.bar) + 1)


def _loop(prog, n):
    return [prog[i % len(prog)] for i in range(n)]


def wonder(dur, seed):
    """Morning light: pizzicato, harp, flute. Builds every eight bars."""
    s = Score(112, 60 if seed % 2 == 0 else 62, MAJ, seed)
    n = _bars(s, dur)
    ch = _loop([0, 4, 5, 3, 0, 2, 3, 4] if seed % 2 == 0 else [3, 0, 4, 5, 3, 0, 1, 4], n)
    s.arp(PIZZ, 0, ch, 74, .5, (0, 4, 2, 4, 7, 4, 2, 4), pan=48)
    s.bass(UPRIGHT, 0, ch, 78, ((0, 1.4), (2.5, .5), (3, .9)))
    s.pad(STRINGS, 0, ch, 44)
    for i in range(0, n, 4):
        if i >= 4 or n <= 6:
            s.tune(FLUTE if i % 8 < 4 else CLAR, i * 4, MOTIF if i % 8 < 4 else ANSWER, 82, 1)
        if i >= 4:
            for k in range(min(4, n - i)):
                s.drum((i + k) * 4, {42: "..o...o...o...o.", 37: "....x.......x...", 36: "x.....o.x......."}, 58)
        if i >= 8:
            s.arp(HARP, i * 4, ch[i:i + 4], 56, .25, (0, 2, 4, 7, 9, 7, 4, 2), 1, pan=88)
            s.pad(SLOWSTR, i * 4, ch[i:i + 4], 50, 1, (0, 4))
    return s


def cradle(dur, seed):
    s = Score(84, 65, MAJ, seed, 3)
    n = _bars(s, dur)
    ch = _loop([0, 5, 3, 4], n)
    s.arp(PIANO, 0, ch, 54, .5, (0, 4, 7, 9, 7, 4), -1, 1.4, 60, 4)
    s.pad(SLOWSTR, 0, ch, 44, 0)
    for i in range(1, n, 4):
        s.tune(OBOE if i % 8 > 4 else FLUTE, i * 3, [(4, 2), (2, 1), (3, 2), (1, 1), (0, 3)], 62, 0)
    return s


def playful(dur, seed):
    s = Score(126, 67 if seed % 2 == 0 else 65, MAJ, seed)
    n = _bars(s, dur)
    ch = _loop([0, 0, 3, 4, 0, 5, 1, 4], n)
    for i, r in enumerate(ch):
        for b, d in ((0, 0), (1, 4), (2, 0), (3, 4)):
            s.n(BASSOON if seed % 2 else UPRIGHT, i * 4 + b, .4, s.deg((r + d) % 7, -2), 84)
        for b in (.5, 1.5, 2.5, 3.5):
            for x in s.chord(r, 0):
                s.n(PIZZ, i * 4 + b, .3, x, 62, 50)
        if i >= 2:
            s.drum(i * 4, {37: "....x.......x..o", 42: "..o...o...o...o."}, 52)
    riffs = [[(4, .5), (None, .5), (4, .5), (5, .5), (4, 1), (2, 1)], [(3, .5), (None, .5), (3, .5), (4, .5), (3, 1), (1, 1)],
             [(2, .5), (1, .5), (2, .5), (3, .5), (4, 1), (7, 1)], [(6, .5), (4, .5), (5, .5), (3, .5), (4, 2)]]
    for i in range(1, n):
        s.tune(CLAR if (i // 4) % 2 == 0 else MARIMBA, i * 4, riffs[(i + seed) % 4], 80, 0 if (i // 4) % 2 == 0 else 1, pan=78)
    return s


def uneasy(dur, seed):
    s = Score(88, 57, MIN, seed)
    n = _bars(s, dur)
    ch = _loop([0, 0, 5, 4], n)
    s.pad(SLOWSTR, 0, ch, 52, 0, (0, 4)); s.pad(CELLO, 0, [c % 7 for c in ch], 62, -1, (0,))
    for i in range(n):
        s.arp(PIZZ, i * 4, [ch[i]], 58, 1, (0, None, 2, 1), pan=44)
        if i % 2 == 1:
            s.n(PIANO, i * 4 + 1.5, 2, s.deg(4, 1), 58, 80); s.n(PIANO, i * 4 + 2.5, 2, s.deg(4, 1) + 1, 46, 80)
    for i in range(2, n, 4):
        s.tune(CLAR, i * 4, MOTIF, 64, 0)
    return s


def cold(dur, seed):
    s = Score(72, 62, MIN, seed)
    n = _bars(s, dur)
    ch = _loop([0, 5, 3, 0], n)
    s.pad(PAD, 0, ch, 64, -1, (0, 4, 7)); s.pad(CHOIR, 0, ch, 38, 0, (0, 2))
    s.bass(CELLO, 0, ch, 62, ((0, 3.9),), -2 + 1)
    for i in range(0, n, 2):
        for k, (d, l) in enumerate(((0, 1.5), (2, .5), (1, 2))):
            s.n(PIANO, i * 4 + (0, 1.5, 2)[k], l + 1, s.deg(d + 7, 0), 60, 72)
    for i in range(3, n, 4):
        s.tune(HORN, i * 4, MOTIF[:4], 54, 0, 1)
    return s


def tension(dur, seed):
    s = Score(118, 62 if seed % 2 == 0 else 60, MIN, seed)
    n = _bars(s, dur)
    ch = _loop([0, 0, 5, 1], n)
    for i, r in enumerate(ch):
        s.arp(CELLO, i * 4, [r], 74 + min(18, i * 2), .5, (0, 0, 2, 0, 1, 0, 2, 0), -1, .24, 52, 14)
        s.n(TAIKO, i * 4, 1.2, 45, 92); s.n(TAIKO, i * 4 + 2.5, 1, 48, 66)
        if i >= 2:
            for x in s.chord(r, 0, (0, 2)):
                s.n(TREM, i * 4, 4, x + (12 if i >= 6 else 0), 50 + min(26, i * 3), 80)
        if i % 4 == 3:
            s.n(TBONE, i * 4 + 2, 2, s.deg(0, -1) + 1, 74); s.n(TBONE, i * 4 + 2, 2, s.deg(4, -2), 74)
    s.bass(SYNBASS, 0, ch, 60, ((0, 3.8),), -2)
    return s


def chase(dur, seed):
    s = Score(152, 62, MIN, seed)
    n = _bars(s, dur)
    ch = _loop([0, 0, 5, 6] if seed % 2 == 0 else [0, 5, 2, 6], n)
    for i, r in enumerate(ch):
        s.arp(CELLO, i * 4, [r], 88, .25, (0, 0, 7, 0, 0, 4, 0, 2) * 2, -1, .2, 50, 16)
        s.arp(STRINGS, i * 4, [r], 62, .5, (7, 4, 2, 4), 0, .3, 82)
        s.drum(i * 4, {36: "x..x..x.x..x....", 38: "....x.......x.oo", 42: "x.o.x.o.x.o.x.o."} if i % 4 < 3 else {36: "x..x..x.x..x..x.", 38: "....x..o.o.xxxxx", 45: "........x.x.x.x."}, 88)
        if i % 2 == 0:
            s.n(TAIKO, i * 4, 1.4, 43, 112); s.n(TAIKO, i * 4 + 3.5, 1, 48, 84)
        for x in s.chord(r, -1, (0, 4)):
            s.n(BRASS, i * 4, .7, x, 84); s.n(BRASS, i * 4 + 1.5, .5, x, 72)
    s.bass(EBASS, 0, ch, 92, tuple((b * .5, .45) for b in range(8)), -2)
    for i in range(2, n, 4):
        s.tune(HORN, i * 4, MOTIF, 92, 0); s.tune(STRINGS, i * 4, MOTIF, 78, 1)
    return s


def spark(dur, seed):
    s = Score(92, 64, MAJ, seed)
    n = _bars(s, dur)
    ch = _loop([3, 0, 4, 5], n)
    s.arp(PIANO, 0, ch, 62, .5, (0, 4, 7, 9, 8, 7, 4, 2), -1, 1.2, 60)
    s.pad(SLOWSTR, 0, ch, 56, 0)
    for i in range(0, n, 4):
        s.tune(VIOLIN, i * 4 + 2, MOTIF, 66, 0)
    s.pad(CELLO, 0, [c % 7 for c in ch], 56, -2 + 1, (0,))
    return s


def hush(dur, seed):
    s = Score(68, 57, MIN, seed)
    n = _bars(s, dur)
    ch = _loop([0, 5, 2, 6], n)
    s.pad(PAD, 0, ch, 52, 0, (0, 4)); s.arp(PIANO, 0, ch, 50, 1, (0, 4, 7, 4), -1, 1.8, 60, 6)
    for i in range(1, n, 3):
        s.tune(CELLO, i * 4, MOTIF, 66, 0)
    return s


def boom(dur, seed):
    s = Score(60, 50, MIN, seed)
    for x in (38, 41):
        s.n(TAIKO, 0, 3, x, 122)
    for x in s.chord(0, -1, (0, 4, 7)):
        s.n(TBONE, 0, 4, x, 92); s.n(SLOWSTR, 0, dur, x + 12, 74)
    s.n(SYNBASS, 0, dur, 26, 84)
    s.tune(PIANO, 1.5, [(0, 1), (2, 1), (1, 3)], 58, 2)
    return s


def heist(dur, seed):
    """Sneaking and grinning: walking bass, brushes, clarinet, muted guitar."""
    s = Score(118, 60 if seed % 2 == 0 else 58, MIN, seed)
    n = _bars(s, dur)
    ch = _loop([0, 0, 3, 4, 0, 5, 1, 4], n)
    for i, r in enumerate(ch):
        for b, d in enumerate((0, 2, 4, 5 if i % 2 else 3)):
            s.n(UPRIGHT, i * 4 + b, .85, s.deg((r + d) % 7, -2), 92)
        for b in (.5, 1.5, 2.75, 3.5):
            for x in s.chord(r, 0, (0, 2, 6)):
                s.n(28, i * 4 + b, .16, x, 58, 40)
        s.drum(i * 4, {42: "x..ox..ox..ox..o", 37: "....x.......x...", 36: "x.........x....."}, 62)
        if i % 4 == 3:
            s.drum(i * 4 + 3, {39: "x.x."}, 70)
    riffs = [[(0, .5), (2, .5), (3, .25), (4, .75), (2, 1), (0, 1)], [(None, 1), (4, .5), (3, .5), (2, .5), (1, .5), (0, 1)],
             [(4, .5), (5, .25), (4, .25), (2, 1), (3, .5), (1, .5), (0, 1)], [(None, 2), (6, .5), (4, .5), (0, 1)]]
    for i in range(2, n):
        s.tune(CLAR if (i // 4) % 2 == 0 else 26, i * 4, riffs[(i + seed) % 4], 84, 0, pan=84)
        if i >= 8:
            s.arp(PIZZ, i * 4, [ch[i]], 60, .5, (7, None, 4, 7, None, 4, 2, None), 0, .25, 92)
    return s


def sorrow(dur, seed):
    s = Score(60, 57 if seed % 2 == 0 else 60, MIN, seed)
    n = _bars(s, dur)
    ch = _loop([0, 3, 5, 4], n)
    s.arp(PIANO, 0, ch, 52, .5, (0, 4, 7, 9, 7, 4, 2, 4), -1, 1.6, 60, 6); s.pad(SLOWSTR, 0, ch, 48, 0)
    for i in range(1, n, 3):
        s.tune(CELLO, i * 4, MOTIF, 78, 0)
        if i >= 4:
            s.tune(VIOLIN, i * 4, [(d + 2, l) for d, l in MOTIF], 60, 1)
    return s


def hope(dur, seed):
    """From one piano to the full orchestra."""
    s = Score(96, 60, MAJ, seed)
    n = _bars(s, dur)
    ch = _loop([3, 4, 5, 0, 3, 4, 0, 4], n)
    s.arp(PIANO, 0, ch, 62, .5, (0, 4, 7, 9, 7, 9, 7, 4), -1, 1.1, 60)
    s.pad(SLOWSTR, 0, ch, 50, 0)
    for i in range(0, n, 4):
        s.tune(VIOLIN if i % 8 < 4 else HORN, i * 4 + (0 if i else 4), MOTIF if i % 8 < 4 else ANSWER, 76, 0)
        if i >= 4:
            for k in range(min(4, n - i)):
                s.arp(STRINGS, (i + k) * 4, [ch[i + k]], 66, .25, (0, 0, 4, 0), 0, .2, 90)
                s.n(TAIKO, (i + k) * 4, 1.5, 45, 96); s.n(TAIKO, (i + k) * 4 + 2.5, 1, 48, 70); s.bass(EBASS, (i + k) * 4, [ch[i + k]], 78)
        if i >= 8:
            for k in range(min(4, n - i)):
                s.drum((i + k) * 4, {36: "x.....x.x.......", 38: "....x.......x..o", 42: "x.x.x.x.x.x.x.x."}, 80)
                for x in s.chord(ch[i + k], -1, (0, 4, 7)):
                    s.n(BRASS, (i + k) * 4, 3.6, x, 72)
    return s


def sea(dur, seed):
    """The last bench: nylon guitar, soft strings, the motif finally at rest."""
    s = Score(76, 60, MAJ, seed)
    n = _bars(s, dur)
    ch = _loop([0, 3, 5, 4, 0, 3, 1, 4], n)
    s.arp(NYLON, 0, ch, 66, .5, (0, 4, 7, 9, 7, 4, 9, 7), -1, 1.4, 56, 8); s.pad(SLOWSTR, 0, ch, 46, 0); s.bass(UPRIGHT, 0, ch, 62, ((0, 3.4),))
    for i in range(1, n, 4):
        s.tune(FLUTE if i % 8 < 4 else VIOLIN, i * 4, MOTIF if i % 8 < 4 else ANSWER, 70, 1 if i % 8 < 4 else 0)
        if i >= 8:
            s.tune(PIANO, i * 4, [(d + 2, l) for d, l in MOTIF], 54, 1)
    return s


def violin(dur, seed):
    """The lullaby the musician wrote for her little boy. One violin, nobody else; it comes back at the very end."""
    s = Score(92, 62, MAJ, seed, 3)
    A = [(4, 2), (3, .5), (2, .5), (4, 2), (7, 1), (6, 1.5), (5, .5), (3, 1), (4, 3), (3, 2), (2, .5), (1, .5), (3, 2), (5, 1), (4, 1.5), (2, .5), (1, 1), (0, 3)]
    b = 0.0
    while b < dur * s.bpm / 60 + 3:
        for d, l in A:
            s.n(VIOLIN, b, l * 1.02, s.deg(d, 0), 88 + (8 if l >= 2 else 0), 58, .03)
            if l >= 2:
                s.n(VIOLIN, b, l, s.deg(d - (2 if d % 7 not in (0, 4) else 4), 0), 60, 58, .02)
            b += l
    return s


CUES = dict(violin=violin, wonder=wonder, cradle=cradle, playful=playful, uneasy=uneasy, cold=cold, tension=tension, chase=chase, spark=spark, hush=hush,
            boom=boom, heist=heist, sorrow=sorrow, hope=hope, sea=sea)
# loudness of the finished cue, LUFS-like RMS in dB, so no mood jumps out of the mix
RMS = dict(violin=-22, chase=-19, tension=-20.5, boom=-19, hope=-20, heist=-21.5, playful=-22.5, wonder=-22, spark=-22.5, sea=-22.5, sorrow=-23, hush=-25, cradle=-24, uneasy=-23.5, cold=-23.5)


def render(name, dur, seed=0):
    """-> stereo float array at 48 kHz, exactly dur seconds, with soft edges."""
    if name == "none":
        return np.zeros((int(dur * SR), 2), np.float32)
    d = os.path.join(dsl.CACHE, "music")
    os.makedirs(d, exist_ok=True)
    k = hashlib.sha1(f"{name}{dur:.2f}{seed}{VER}".encode()).hexdigest()[:10]
    p = os.path.join(d, f"{name}_{k}.wav")
    if not os.path.exists(p):
        CUES[name](dur, seed).write(p + ".mid")
        subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.5", "-r", str(SR), "-o", "synth.reverb.room-size=0.72", "-o", "synth.reverb.level=0.65",
                        "-o", "synth.chorus.active=0", "-F", p + ".raw.wav", SF2, p + ".mid"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        x, _ = sf.read(p + ".raw.wav", always_2d=True)
        n = int(dur * SR)
        x = np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
        r = np.sqrt((x ** 2).mean()) + 1e-9
        x = x * 10 ** (RMS[name] / 20) / r
        x = np.tanh(x * 1.1) / 1.1
        sf.write(p, x.astype(np.float32), SR, subtype="FLOAT")
        os.remove(p + ".raw.wav")
    return sf.read(p, always_2d=True, dtype="float32")[0]


if __name__ == "__main__":
    import sys
    from concurrent.futures import ThreadPoolExecutor
    names = sys.argv[1:] or list(CUES)
    with ThreadPoolExecutor(3) as ex:
        for n, x in zip(names, ex.map(lambda q: render(q, 24.0, 0), names)):
            f = np.abs(np.fft.rfft(x.mean(1) * np.hanning(len(x)))) ** 2
            hz = np.fft.rfftfreq(len(x), 1 / SR)
            print(f"{n:9s} peak {np.abs(x).max():.2f} centroid {int((f * hz).sum() / f.sum())} Hz  >5k {f[hz > 5000].sum() / f.sum():.3f}")
