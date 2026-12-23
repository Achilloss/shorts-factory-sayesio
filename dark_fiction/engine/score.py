"""Composed background score for every episode, played by sampled instruments (FluidR3 GM soundfont, MIT licence).
Each episode is a list of story sections (start time, mood, level 1-4); sections are filled with whole beats, so the
harmony always turns exactly where the story turns. Moods: tense, eerie, sad, hold (a held breath at a reveal).
usage: python3 engine/score.py epNN [...]  -> cpp/epNN/build/score.wav      needs: apt install fluidsynth fluid-soundfont-gm"""
import json, os, random, struct, subprocess, sys
DF = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
# num: (tonic midi note, beat scale, tense progression, sad progression, melody instrument, [(t, mood, level), ...])
S = {
1: (50, 1.0, 0, 0, "cello", [(0, "tense", 2), (5.1, "tense", 1), (9.3, "tense", 2), (11.9, "tense", 3), (14.3, "tense", 1), (18.6, "tense", 2), (22.6, "tense", 3), (25.0, "tense", 4), (27.2, "hold", 2), (29.8, "tense", 3)]),
2: (53, 1.0, 1, 0, "violin", [(0, "sad", 1), (4.6, "sad", 2), (11.0, "eerie", 2), (14.0, "sad", 3), (18.2, "tense", 1), (20.4, "sad", 2), (24.6, "sad", 3), (27.3, "sad", 4)]),
3: (52, .92, 2, 1, "cello", [(0, "tense", 3), (5.7, "tense", 1), (9.1, "sad", 2), (12.6, "tense", 3), (16.0, "hold", 2), (17.6, "sad", 3), (22.6, "tense", 4), (27.9, "tense", 1), (31.2, "sad", 3)]),
4: (48, 1.08, 1, 2, "cello", [(0, "sad", 1), (4.3, "sad", 2), (7.0, "sad", 3), (13.1, "sad", 1), (15.2, "tense", 2), (19.2, "sad", 1), (23.5, "sad", 2), (28.9, "sad", 3), (35.0, "sad", 4)]),
5: (55, 1.05, 3, 1, "violin", [(0, "tense", 2), (4.5, "tense", 1), (10.7, "tense", 2), (18.0, "tense", 3), (24.0, "tense", 4), (28.7, "hold", 3), (32.4, "tense", 3)]),
6: (48, .95, 2, 0, "violin", [(0, "eerie", 2), (4.0, "tense", 1), (9.1, "tense", 2), (15.8, "tense", 3), (19.3, "eerie", 1), (23.9, "eerie", 2), (27.2, "hold", 2), (30.8, "tense", 4)]),
7: (45, 1.0, 0, 3, "cello", [(0, "tense", 2), (6.0, "tense", 2), (10.6, "tense", 1), (13.4, "tense", 3), (22.6, "tense", 1), (25.9, "tense", 2), (30.8, "tense", 3), (35.6, "tense", 4)]),
8: (51, 1.0, 1, 2, "violin", [(0, "eerie", 2), (5.3, "eerie", 1), (9.0, "tense", 2), (14.0, "tense", 3), (19.0, "hold", 3), (22.3, "eerie", 2), (28.4, "tense", 4), (32.4, "sad", 3)]),
9: (47, 1.04, 3, 0, "violin", [(0, "tense", 1), (7.0, "tense", 2), (14.4, "tense", 3), (21.2, "hold", 2), (23.3, "sad", 2), (27.6, "sad", 4)]),
10: (46, 1.05, 2, 3, "cello", [(0, "sad", 2), (3.0, "tense", 1), (5.9, "sad", 1), (7.7, "hold", 2), (10.0, "tense", 2), (14.3, "sad", 3), (18.6, "sad", 2), (22.6, "tense", 2), (28.6, "sad", 4)]),
11: (52, .98, 1, 0, "cello", [(0, "eerie", 2), (3.9, "eerie", 1), (8.0, "tense", 1), (10.6, "hold", 2), (14.6, "tense", 3), (18.2, "tense", 2), (22.8, "eerie", 2), (29.4, "tense", 2), (33.0, "sad", 3)]),
12: (55, 1.0, 0, 1, "violin", [(0, "sad", 1), (3.0, "sad", 2), (8.5, "sad", 3), (14.0, "hold", 2), (16.6, "tense", 3), (20.6, "tense", 4), (25.2, "tense", 1), (29.1, "sad", 4)]),
13: (46, .9, 3, 2, "cello", [(0, "tense", 3), (6.2, "tense", 3), (9.7, "tense", 4), (12.6, "sad", 2), (16.2, "tense", 3), (19.3, "hold", 2), (22.6, "sad", 3), (26.2, "tense", 2), (28.4, "tense", 4)]),
14: (49, 1.0, 2, 1, "violin", [(0, "eerie", 2), (4.0, "eerie", 1), (9.0, "tense", 2), (14.3, "eerie", 1), (19.0, "hold", 2), (22.8, "tense", 3), (24.4, "tense", 4), (28.8, "eerie", 2), (33.4, "tense", 3)]),
15: (47, .96, 0, 2, "cello", [(0, "tense", 2), (2.7, "tense", 1), (8.3, "tense", 3), (12.4, "tense", 4), (16.1, "sad", 2), (22.7, "sad", 3), (27.6, "sad", 4), (31.0, "tense", 2), (34.7, "sad", 2), (36.5, "tense", 4)]),
16: (55, 1.06, 1, 3, "violin", [(0, "eerie", 2), (8.9, "sad", 1), (10.4, "sad", 2), (14.0, "hold", 2), (15.9, "sad", 1), (18.6, "sad", 2), (22.2, "sad", 3), (27.8, "sad", 4)]),
17: (54, .94, 2, 0, "cello", [(0, "tense", 2), (6.6, "tense", 2), (13.6, "tense", 1), (15.4, "hold", 2), (17.6, "tense", 2), (19.8, "sad", 3), (25.2, "tense", 1), (28.6, "tense", 4), (33.2, "eerie", 2), (35.0, "tense", 3)]),
18: (51, .9, 3, 1, "violin", [(0, "tense", 2), (8.3, "tense", 2), (11.0, "tense", 3), (12.8, "tense", 1), (14.5, "tense", 3), (16.9, "tense", 2), (20.9, "tense", 3), (23.1, "tense", 2), (26.1, "tense", 3), (29.0, "tense", 4), (32.3, "tense", 3)]),
19: (54, 1.04, 0, 0, "cello", [(0, "tense", 1), (8.5, "tense", 2), (13.0, "sad", 1), (15.5, "sad", 2), (18.7, "sad", 3), (24.8, "tense", 2), (27.2, "tense", 3), (29.7, "sad", 2), (31.4, "sad", 4)]),
20: (52, .98, 1, 2, "violin", [(0, "eerie", 2), (5.5, "tense", 2), (8.6, "hold", 2), (10.4, "tense", 2), (15.4, "tense", 3), (18.6, "tense", 4), (22.0, "hold", 2), (23.2, "eerie", 1), (26.1, "eerie", 2)]),
}
C = dict(i=(0, 3, 7), II=(1, 5, 8), III=(3, 7, 10), iv=(5, 8, 12), v=(7, 10, 14), V=(7, 11, 14), VI=(8, 12, 15), VII=(10, 14, 17), dim=(11, 14, 17))
TENSE = [["i", "i", "VI", "V"], ["i", "II", "i", "dim"], ["i", "VI", "iv", "V"], ["i", "iv", "II", "V"]]
SAD = [["i", "VI", "III", "VII"], ["i", "iv", "VI", "V"], ["VI", "III", "iv", "i"], ["i", "v", "VI", "iv"]]
EERIE = [["i", "II"], ["i", "VI"], ["i", "dim"], ["i", "iv"]]
BEAT = dict(tense=.54, sad=.78, eerie=.66, hold=.8)
PROG = dict(piano=0, strings=48, trem=44, pizz=45, cello=42, violin=40, bass=43, box=10, choir=52, celesta=8)
CH = {k: (i if i < 9 else i + 1) for i, k in enumerate(PROG)}
VOL = dict(piano=108, strings=88, trem=84, pizz=112, cello=112, violin=92, bass=100, box=100, choir=70, celesta=96)
PAN = dict(piano=60, strings=64, trem=74, pizz=44, cello=54, violin=78, bass=64, box=84, choir=64, celesta=48)
class Score:
    def __init__(s, seed): s.ev = []; s.r = random.Random(seed)
    def n(s, ins, t, d, p, v, hum=.008):
        while p > 96: p -= 12
        t = max(0, t + s.r.uniform(-hum, hum)); v = max(8, min(120, int(v + s.r.uniform(-5, 5)))); c = CH[ins]
        s.ev += [(t, 1, bytes([0x90 | c, p, v])), (t + max(.05, d), 0, bytes([0x80 | c, p, 0]))]
    def swell(s, ins, t0, t1, a, b):
        for k in range(13): s.ev.append((t0 + (t1 - t0) * k / 12, 0, bytes([0xB0 | CH[ins], 11, int(max(1, min(127, a + (b - a) * k / 12)))])))
    def write(s, path):
        head = [(0, 0, bytes([0xC0 | CH[k], PROG[k]])) for k in PROG] + [(0, 0, bytes([0xB0 | CH[k], 7, VOL[k]])) for k in PROG] + [(0, 0, bytes([0xB0 | CH[k], 10, PAN[k]])) for k in PROG] \
            + [(0, 0, bytes([0xB0 | CH[k], 91, 70])) for k in PROG]
        out, last = bytearray(b"\x00\xff\x51\x03" + (500000).to_bytes(3, "big")), 0          # 500 ticks per 0.5 s: one tick is a millisecond
        for t, _, m in sorted(head + s.ev, key=lambda e: (e[0], e[1])):
            k = int(round(t * 1000)); d = k - last; last = k; q = [d & 127]; d >>= 7
            while d: q.append((d & 127) | 128); d >>= 7
            out += bytes(reversed(q)) + m
        out += b"\x00\xff\x2f\x00"; open(path, "wb").write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, 500) + b"MTrk" + struct.pack(">I", len(out)) + out)
def near(p, target):
    while p < target - 6: p += 12
    while p > target + 6: p -= 12
    return p
def melody(s, ins, t, beats, bt, chord, root, state, centre, vel):
    """One bar of a singing line: a chord tone on the strong beat, then steps in the scale; the rhythm returns every second bar."""
    pcs = {0, 2, 3, 5, 7, 8, 11 if 11 in chord or 11 in [c % 12 for c in chord] else 10}
    scale = [p for p in range(centre - 14, centre + 15) if (p - root) % 12 in pcs]; tones = [p for p in scale if (p - root) % 12 in [c % 12 for c in chord]]
    R = [[2, 1, 1], [3, 1], [1.5, .5, 2], [1, 1, 2]]; pat = R[(state["seed"] + state["bar"] % 2) % 4]; prev = state.get("p", centre + 3); up = state["bar"] % 4 < 2
    at = 0
    for j, r in enumerate(pat):
        if at >= beats - .01: break
        r = min(r, beats - at)
        if j == 0: p = min(tones, key=lambda q: abs(q - prev - (3 if up else -3)))
        else: i = scale.index(p); p = scale[max(0, min(len(scale) - 1, i + (1 if up == (j % 2 == 1) else -1)))]
        s.n(ins, t + at * bt, r * bt * 1.04, p, vel - 6 * (j > 0)); at += r
    state["p"] = p; state["bar"] += 1
def compose(num, black, end, loop):
    root, sc, tp, sp, solo, secs = S[num]; s = Score(num * 31 + 5); st = dict(seed=num, bar=0); ends = [x[0] for x in secs[1:]] + [black]; r = s.r
    lowr = root - 12 if root >= 48 else root
    for (t0, mood, lv), t1 in zip(secs, ends):
        beats = max(2, round((t1 - t0) / (BEAT[mood] * sc * (.94 if lv == 4 and mood == "tense" else 1)))); bt = (t1 - t0) / beats; k = b = 0
        prog = TENSE[tp] if mood == "tense" else SAD[sp] if mood == "sad" else EERIE[tp]; rise = [70, 84, 98, 112][lv - 1]
        for ins in ("strings", "trem", "choir"): s.swell(ins, t0, t1, rise * (.8 if mood != "hold" else 1), rise * 1.12 if mood != "hold" else rise * .6)
        for ins in ("cello", "violin", "bass"): s.swell(ins, t0, t1, rise, min(127, rise * 1.1))
        while k < beats:
            nb = min(4, beats - k); nb = beats - k if beats - k == 5 else nb; t = t0 + k * bt; d = nb * bt; ch = C[prog[b % len(prog)]]; c0 = near(root + ch[0], root + 2)
            tri = [near(root + x, root + 12) for x in ch]; hi = [near(root + x, root + 20) for x in ch]
            if mood == "tense":
                s.n("bass", t, d * .98, near(lowr + ch[0], lowr + 1), 62 + 8 * lv); s.n("strings", t, d * 1.02, c0, 50 + 8 * lv); s.n("strings", t, d * 1.02, near(root + ch[2], root + 9), 44 + 8 * lv)
                pat = [0, 2, 1, 2, 0, 2, 1, 2] if num % 2 else [0, 0, 1, 0, 2, 0, 1, 0]
                for q in range(int(nb * 2)):                                             # the running ostinato that carries the tension
                    p = tri[pat[q % 8]]; acc = 14 if q % 4 == 0 else 0
                    if lv == 1 and q % 2: continue
                    s.n("pizz", t + q * bt / 2, bt * .4, p, 52 + 9 * lv + acc)
                    if lv >= 2: s.n("cello", t + q * bt / 2, bt * .22, p - 12 if p - 12 >= 40 else p, 46 + 9 * lv + acc)
                    if lv >= 3: s.n("violin", t + q * bt / 2, bt * .2, p + 12, 40 + 8 * lv + acc); s.n("violin", t + q * bt / 2 + bt / 4, bt * .16, p + 12, 32 + 8 * lv)
                if lv >= 2:
                    for p in hi[:2 if lv < 4 else 3]: s.n("trem", t, d * 1.02, p, 34 + 9 * lv)
                if lv == 1 or lv == 2:                                                   # a small questioning piano figure
                    for q, x in ((0, 0), (1.5, 1), (2, 0)) if b % 2 == 0 else ((0, 2), (2, 1)):
                        if q < nb: s.n("piano", t + q * bt, bt * 1.8, hi[0] + 12 + x, 58 + 5 * lv)
                if lv >= 3: s.n("piano", t, d, c0 - 12, 62 + 8 * lv); s.n("piano", t, d, c0, 56 + 8 * lv)
                if lv == 4: s.n("strings", t, d * 1.02, hi[1] + 12, 74); s.n("choir", t, d * 1.02, tri[0], 66); s.n("choir", t, d * 1.02, tri[1], 62)
            elif mood == "eerie":
                s.n("bass", t, d, near(lowr + ch[0], lowr + 1), 56 + 6 * lv); s.n("trem", t, d * 1.02, hi[1], 40 + 8 * lv); s.n("choir", t, d * 1.02, tri[0], 52 + 6 * lv); s.n("choir", t, d * 1.02, tri[2], 48 + 6 * lv)
                fig = [0, 1, 2, 1, 3, 2, 1, 2] if b % 2 == 0 else [2, 1, 0, 1, 4, 1, 0, 1]; tones = [x + 12 for x in hi] + [hi[0] + 24, hi[0] + 13]
                for q in range(int(nb * 2)):
                    if lv == 1 and q % 2: continue
                    s.n("box" if num % 2 == 0 else "celesta", t + q * bt / 2, bt, tones[fig[q % 8]], 62 + 8 * lv - 10 * (q % 2))
                if lv >= 2: s.n("strings", t, d, c0, 58); s.n("strings", t, d, near(root + ch[2], root + 9), 52)
            elif mood == "sad":
                arp = [c0 - 12 if c0 > 48 else c0, tri[1] - 12 if tri[1] > 60 else tri[1], tri[2], tri[0] + 12, tri[1], tri[0] + 12, tri[2], tri[1]]
                for q in range(int(nb * 2)):                                             # rolling piano
                    s.n("piano", t + q * bt / 2, bt * 2.2, arp[q % 8], 60 + 6 * lv + (10 if q == 0 else 0) - 4 * (q % 2), .012)
                if lv == 1: s.n("strings", t, d * 1.03, tri[0], 40)
                if lv <= 2: melody(s, "piano", t, nb, bt, ch, root, st, root + 26 if root < 50 else root + 22, 78)
                if lv >= 2:
                    for p in [c0] + tri[1:]: s.n("strings", t, d * 1.03, p, 44 + 8 * lv)
                    s.n("bass", t, d, near(lowr + ch[0], lowr + 1), 52 + 7 * lv)
                if lv >= 3: melody(s, solo, t, nb, bt, ch, root, st, root + (14 if solo == "cello" else 24), 84 + 5 * lv)
                if lv == 4:
                    for p in hi: s.n("strings", t, d * 1.03, p, 72)
                    s.n("choir", t, d * 1.03, tri[0], 60); s.n("choir", t, d * 1.03, tri[2], 56)
            else:                                                                        # hold: one high thread and a low floor, the music stops breathing
                if k == 0:
                    L = t1 - t0; s.n("trem", t0, L, near(root, root + 24) + 1, 40 + 8 * lv); s.n("violin", t0, L, near(root, root + 24), 48 + 8 * lv); s.n("strings", t0, L, root, 52 + 8 * lv); s.n("bass", t0, L, lowr, 66 + 8 * lv)
                if b % 1 == 0: s.n("piano", t, d, near(root, root + 24) + (1 if b % 2 else 0), 62)
            k += nb; b += 1
    if not loop:                                                                         # the last chord is left to ring under the title
        for ins in ("strings", "cello", "bass", "choir"): s.swell(ins, black, end - .2, 92, 20)
        last = secs[-1][1]
        for x in (0, 3, 7): s.n("strings", black, end - black - .2, near(root + x, root + 6), 66)
        s.n("bass", black, end - black - .2, lowr, 74); s.n("piano", black, 2, root, 74); s.n("piano", black, 2, root + (12 if last == "sad" else 13), 60)
    return s
if __name__ == "__main__":
    for ep in sys.argv[1:]:
        E = json.load(open(f"{DF}/cpp/{ep}/ep.json")); B = f"{DF}/cpp/{ep}/build"; num = E["num"]
        compose(num, E["black"], E["end"], E["black"] >= E["end"]).write(f"{B}/score.mid")
        subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.5", "-o", "synth.reverb.room-size=0.7", "-o", "synth.reverb.level=0.6", "-o", "synth.chorus.active=0", "-r", "44100", "-O", "float", "-T", "wav", "-F", f"{B}/score_raw.wav", SF2, f"{B}/score.mid"], check=True, stdout=subprocess.DEVNULL)
        # warm, a little room for the voice around 2-4 kHz, an even level so quiet sections are still heard on a phone
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{B}/score_raw.wav", "-t", str(E["end"]), "-af", "highpass=f=45,equalizer=f=2800:t=q:w=1:g=-3,equalizer=f=350:t=q:w=1:g=1.5,acompressor=threshold=-28dB:ratio=2:attack=60:release=500:makeup=2,aresample=44100", "-c:a", "pcm_f32le", f"{B}/score.wav"], check=True)
        o = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f"{B}/score.wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
        I = float(o.split("Integrated loudness:")[1].split("I:")[1].split("LUFS")[0]); json.dump({"lufs": I}, open(f"{B}/score.json", "w")); print("score", ep, I, flush=True)
