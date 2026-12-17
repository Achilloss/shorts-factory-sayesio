"""Stick-figure story Shorts (Turkish narration).

    python make_story.py stories/cekmece.py

Output: out/<slug>/video.mp4, captions.srt, description.txt
"""
import asyncio, hashlib, importlib.util, json, math, os, re, subprocess, sys
import numpy as np
import cairo

from engine import stick as S
from engine.tts import _synth, CACHE
from engine import sfx as X

FPS = 30
SR = 44100
XFADE = 0.3

CHAIN = ("highpass=f=75,equalizer=f=220:t=q:w=1:g=1.5,equalizer=f=3000:t=q:w=1.2:g=2.5,"
         "acompressor=threshold=-22dB:ratio=3:attack=8:release=160:makeup=3")
CHAIN_MEMORY = ("highpass=f=90,lowpass=f=6500,equalizer=f=250:t=q:w=1:g=2,"
                "acompressor=threshold=-22dB:ratio=3:attack=8:release=160:makeup=3,"
                "aecho=0.85:0.55:55|110:0.22|0.12")
CHAIN_PHONE = ("highpass=f=320,lowpass=f=3400,equalizer=f=1500:t=q:w=1:g=4,"
               "acompressor=threshold=-24dB:ratio=4:attack=5:release=120:makeup=4")
CHAIN_FAR = ("highpass=f=380,lowpass=f=2600,volume=0.55,aecho=0.8:0.6:40|90:0.3|0.18,"
             "acompressor=threshold=-26dB:ratio=3:attack=5:release=150:makeup=3")
SOFT_SFX = {"step", "rustle", "papers", "unfold", "knock", "click", "drawer"}
FX_CHAINS = {"memory": CHAIN_MEMORY, "phone": CHAIN_PHONE, "far": CHAIN_FAR}


_ST = None


def load_story(path):
    spec = importlib.util.spec_from_file_location("story", path)
    m = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    spec.loader.exec_module(m)
    return m


def tts(text, voice, rate, pitch, fx=None):
    key = hashlib.md5(f"{voice}|{rate}|{pitch}|{text}".encode()).hexdigest()
    mp3, js = os.path.join(CACHE, key + ".mp3"), os.path.join(CACHE, key + ".json")
    if not (os.path.exists(mp3) and os.path.exists(js)):
        for attempt in range(4):
            try:
                words = asyncio.run(_synth(text, voice, rate, pitch, mp3))
                if os.path.getsize(mp3) > 1000 and words:
                    json.dump(words, open(js, "w"))
                    break
            except Exception as e:
                print("  ! tts retry", attempt, e)
        else:
            raise RuntimeError("TTS failed")
    words = json.load(open(js))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp3, "-af", FX_CHAINS.get(fx, CHAIN),
                          "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.float32).copy()
    idx = np.where(np.abs(a) > 0.012)[0]
    off = 0.0
    if len(idx):
        i0 = max(idx[0] - int(0.03 * SR), 0)
        i1 = min(idx[-1] + int(0.15 * SR), len(a))
        off = i0 / SR
        a = a[i0:i1]
    words = [dict(text=w["text"], start=max(w["start"] - off, 0), end=max(w["end"] - off, 0)) for w in words]
    return a, words


def norm_word(s):
    return re.sub(r"[^\wçğıöşüâîû]", "", s.lower())


def build(st):
    voices = getattr(st, "VOICES", None) or dict(n=st.NARR, d=st.DAD)
    scenes = []
    for sc in st.SCENES:
        sc = dict(sc)
        cur = 0.0
        sc["part_t"], sc["words"], sc["audio"] = [], [], []
        sc["caps"] = []
        for pi, (spk, pairs, pause) in enumerate(sc["parts"]):
            cur += pause
            sc["part_t"].append(cur)
            if not pairs:
                continue
            v = voices[spk]
            txt = " ".join(en for en, _ in pairs)
            a, ws = tts(txt, v["voice"], v["rate"], v["pitch"], v.get("fx"))
            for w in ws:
                sc["words"].append(dict(text=w["text"], t=cur + w["start"], end=cur + w["end"], part=pi, spk=spk))
            # map each (english, turkish) pair onto the spoken words by word count
            k = 0
            for j, (en, tr) in enumerate(pairs):
                n = len(en.split())
                seg = ws[min(k, len(ws) - 1):min(k + n, len(ws))] or ws[-1:]
                if j == len(pairs) - 1:
                    seg = ws[min(k, len(ws) - 1):]
                sc["caps"].append(dict(en=en, text=tr, t=cur + seg[0]["start"], end=cur + seg[-1]["end"], spk=spk))
                k += n
            sc["audio"].append((cur, a))
            cur += len(a) / SR
        sc["T"] = cur + sc.get("tail", 0.4)
        scenes.append(sc)
    natural = sum(s["T"] for s in scenes)
    extra = st.TARGET - natural
    print(f"natural length {natural:.1f}s, target {st.TARGET}s")
    if extra > 0:                     # spread the slack over the scene tails, weighted by their tail
        tw = sum(s.get("tail", 0.4) for s in scenes)
        for s in scenes:
            s["T"] += extra * s.get("tail", 0.4) / tw
    t = 0.0
    for s in scenes:
        s["start"] = t
        t += s["T"]
    return scenes, t


def make_cue(sc):
    def cue(word):
        if word.startswith("p") and word[1:].isdigit():
            i = int(word[1:])
            return sc["part_t"][i] if i < len(sc["part_t"]) else None
        nw = norm_word(word)
        for w in sc["words"]:
            if norm_word(w["text"]).startswith(nw):
                return w["t"]
        return None
    return cue


# ------------------------------------------------------------------ audio
def piano_note(f, d, amp):
    t = np.arange(int(d * SR)) / SR
    x = np.zeros_like(t)
    for k, (a, tau) in enumerate(((1, 1.6), (0.45, 0.9), (0.22, 0.6), (0.12, 0.35), (0.06, 0.22)), 1):
        fk = f * k * (1 + 0.0004 * k * k)
        x += a * np.sin(2 * np.pi * fk * t) * np.exp(-t / tau)
    x *= np.minimum(1, t / 0.006)
    x[-int(0.05 * SR):] *= np.linspace(1, 0, int(0.05 * SR))
    return x * amp


def midi(n):
    return 440 * 2 ** ((n - 69) / 12)


def music(total, quiet_spans, swell_t, prog=None):
    n = int(total * SR)
    out = np.zeros(n)
    # A minor: Am - F - C - G ... ; last loop resolves F - C
    prog = prog or [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [48, 52, 55]), (55, [55, 59, 62])]
    bar = 3.2
    step = bar / 8
    t0, i = 0.15, 0
    rng = np.random.default_rng(5)
    # no closing chord or low bass hit near the end: the music simply thins out and fades (no gong-like ending)
    while t0 < total - 4.5:
        root, tri = prog[i % 4]
        quiet = any(a <= t0 < b for a, b in quiet_spans)
        if t0 < total - 2 * bar - 1.5:
            bass = piano_note(midi(root - 12), bar + 1.0, 0.32)
            i0 = int(t0 * SR)
            seg = out[i0:i0 + len(bass)]
            seg += bass[:len(seg)]
        pat = [tri[0], tri[1], tri[2], tri[1] + 12, tri[2] + 12, tri[1] + 12, tri[2], tri[1]]
        for k, nn in enumerate(pat):
            if quiet and k % 4:
                continue
            tt = t0 + k * step + rng.uniform(-0.01, 0.01)
            note = piano_note(midi(nn + 12 if quiet else nn), 2.0, (0.13 if k else 0.17) * (0.7 if quiet else 1))
            j = int(tt * SR)
            seg2 = out[j:j + len(note)]
            seg2 += note[:len(seg2)]
        t0 += bar
        i += 1
    # soft pad underneath
    t = np.arange(n) / SR
    pad = sum(np.sin(2 * np.pi * midi(m) * t + p) for m, p in ((45, 0), (52, 1), (57, 2))) * 0.03
    out += X._lp(pad, 900)
    out = X.reverb(out, wet=0.38, decay=2.2)
    env = np.ones(n)
    for a, b in quiet_spans:
        ia, ib = int(a * SR), int(b * SR)
        env[ia:ib] = 0.55
    env = X._lp(env, 1.5, 1)
    sw = int(swell_t * SR)
    if 0 < sw < n:
        env[sw:] *= np.minimum(1.25, 1 + (np.arange(n - sw) / SR) * 0.15)
    return out * env


def noise(d):
    return np.random.default_rng(int(d * 1000)).standard_normal(int(d * SR))


def sfx_sound(kind):
    t = lambda d: np.arange(int(d * SR)) / SR
    if kind == "click":
        x = X._bp(noise(0.06), 2500, 7000) * np.exp(-t(0.06) / 0.006)
        y = X._bp(noise(0.08), 1500, 5000) * np.exp(-t(0.08) / 0.01)
        out = np.zeros(int(0.25 * SR)); out[:len(x)] += x * 1.2; out[int(0.12 * SR):int(0.12 * SR) + len(y)] += y * 1.6
        return X._norm(out, 0.9)
    if kind == "drawer":
        d = 1.0
        x = X._lp(noise(d), 700) * np.sin(np.pi * t(d) / d) ** 0.6
        cr = np.sin(2 * np.pi * (260 + 60 * np.sin(2 * np.pi * 7 * t(d))) * t(d)) * 0.25 * np.sin(np.pi * t(d) / d)
        thud = np.sin(2 * np.pi * 70 * t(0.3)) * np.exp(-t(0.3) / 0.06)
        x = x + cr
        x[-len(thud):] += thud * 0.8
        return X._norm(x, 0.8)
    if kind in ("papers", "rustle"):
        d = 1.6 if kind == "papers" else 0.6
        x = np.zeros(int(d * SR))
        rng = np.random.default_rng(11)
        for _ in range(16 if kind == "papers" else 5):
            s = rng.uniform(0, d - 0.25)
            b = X._bp(rng.standard_normal(int(0.2 * SR)), 2000, 8000) * np.exp(-t(0.2) / 0.05)
            i = int(s * SR); x[i:i + len(b)] += b * rng.uniform(0.4, 1)
        return X._norm(x, 0.6)
    if kind == "flip":
        return X._norm(X.whoosh(0.5), 0.5)
    if kind == "pop":
        d = 0.18
        f = 500 + 900 * t(d) / d
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t(d) / 0.05) * 0.5
    if kind == "jingle":
        x = np.zeros(int(1.0 * SR))
        for i, f in enumerate((2637, 3136, 2794, 3520)):
            b = np.sin(2 * np.pi * f * t(0.6)) * np.exp(-t(0.6) / 0.12)
            j = int(i * 0.07 * SR); x[j:j + len(b)] += b * 0.3
        return x
    if kind == "whoosh":
        return X._norm(X.whoosh(0.8), 0.45)
    if kind == "boom":
        return X._norm(X.boom(1.6), 0.7)
    if kind == "bell":
        return X._norm(X.bell(880, 2.0), 0.4)
    if kind == "unfold":
        return X._norm(X._bp(noise(0.7), 1200, 6000) * np.sin(np.pi * t(0.7) / 0.7) ** 2, 0.45)
    if kind == "swell":
        return X._norm(X.riser(2.5), 0.3)
    if kind == "buzz":       # phone vibrating on a table: two short buzzes
        x = np.zeros(int(1.0 * SR))
        for j0 in (0.0, 0.45):
            d = 0.3
            b = X._bp(np.sign(np.sin(2 * np.pi * 160 * t(d))) * 0.5 + noise(d) * 0.2, 120, 2500) * np.minimum(1, np.minimum(t(d) / 0.02, (d - t(d)) / 0.03))
            j = int(j0 * SR); x[j:j + len(b)] += b
        return X._norm(x, 0.35)
    if kind == "knock":      # three knocks on a wooden door
        x = np.zeros(int(1.2 * SR))
        for j0 in (0.0, 0.22, 0.44):
            b = X._bp(noise(0.12), 150, 1800) * np.exp(-t(0.12) / 0.018) + np.sin(2 * np.pi * 180 * t(0.12)) * np.exp(-t(0.12) / 0.03) * 0.6
            j = int(j0 * SR); x[j:j + len(b)] += b
        return X._norm(x, 0.7)
    if kind == "step":
        x = np.zeros(int(2.0 * SR))
        for i in range(5):
            b = X._lp(noise(0.08), 900) * np.exp(-t(0.08) / 0.02)
            j = int(i * 0.42 * SR); x[j:j + len(b)] += b
        return X._norm(x, 0.35)
    if kind == "bus":
        d = 4.0
        x = X._lp(noise(d), 260) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.7 * t(d))) * np.minimum(1, np.minimum(t(d) / 0.6, (d - t(d)) / 0.6))
        return X._norm(x, 0.25)
    if kind == "tick":
        x = np.zeros(int(4.0 * SR))
        for i in range(8):
            b = X._bp(noise(0.03), 2500, 6000) * np.exp(-t(0.03) / 0.004) * (1 if i % 2 == 0 else 0.7)
            j = int(i * 0.5 * SR); x[j:j + len(b)] += b
        return X._norm(x, 0.5)
    if kind == "rain":
        d = 6.0
        x = X._lp(X._hp(noise(d), 400), 5000) * np.minimum(1, np.minimum(t(d) / 0.8, (d - t(d)) / 0.8))
        return X._norm(x, 0.22)
    if kind == "clink":
        x = sum(np.sin(2 * np.pi * f * t(0.5)) * np.exp(-t(0.5) / 0.08) for f in (2900, 4100, 5300))
        return X._norm(x, 0.35)
    if kind == "pour":
        d = 1.2
        x = X._bp(noise(d), 600, 3000) * np.sin(np.pi * t(d) / d) ** 0.5 * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * t(d)))
        return X._norm(x, 0.35)
    raise ValueError(kind)


def mix_audio(scenes, total, out_wav):
    n = int(total * SR) + SR
    voice = np.zeros(n)
    fx = np.zeros(n)
    quiet, swell = [], 0
    for sc in scenes:
        for t0, a in sc["audio"]:
            i = int((sc["start"] + t0) * SR)
            voice[i:i + len(a)] += a[:n - i]
        if sc.get("quiet"):
            quiet.append((sc["start"], sc["start"] + sc["T"]))
        cue = make_cue(sc)
        for s in sc.get("sfx", []):
            kind, _, w = s.partition("@")
            if kind not in SOFT_SFX:      # no bells, gongs, dings, buzzes, rumbles or train-like noise, ever
                continue
            lt = cue(w) if w else 0.02
            if lt is None:
                continue
            snd = sfx_sound(kind)
            i = int((sc["start"] + lt - (0.05 if kind == "click" else 0)) * SR)
            if i < 0:
                continue
            fx[i:i + len(snd)] += snd[:n - i] * 0.8
    mus = music(total + 1, quiet, swell, getattr(_ST, "PROG", None))[:n]
    env = np.abs(voice)
    k = int(0.08 * SR)
    env = np.convolve(env, np.ones(k) / k, mode="same")
    env = np.clip(env / (np.percentile(env[env > 0], 90) + 1e-9), 0, 1)
    duck = 1 - 0.45 * X._lp(env, 4, 1)
    mix = voice * 1.0 + mus * 0.55 * duck + fx * 0.7
    fo = int(1.2 * SR)
    end = int(total * SR)
    mix = mix[:end]
    mix[-fo:] *= np.linspace(1, 0, fo)
    mix = np.tanh(mix / (np.max(np.abs(mix)) + 1e-9) * 1.1) * 0.9
    st = np.stack([mix, mix], 1).astype(np.float32)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", out_wav],
                   input=st.tobytes(), check=True)


# ------------------------------------------------------------------ captions
def caption_chunks(scenes):
    """Turkish subtitle per English sentence: [dict(text, t, end)] in global time."""
    chunks = []
    for sc in scenes:
        if sc.get("caption") is False:
            continue
        for cp in sc["caps"]:
            if cp["spk"] not in getattr(_ST, "CAPTION_SPEAKERS", ("n",)):
                continue
            chunks.append(dict(text=cp["en"], t=cp["t"] + sc["start"], end=cp["end"] + sc["start"]))
    for i, ch in enumerate(chunks):
        nxt = chunks[i + 1]["t"] if i + 1 < len(chunks) else ch["end"] + 0.7
        ch["chunk_end"] = min(ch["end"] + 0.7, nxt)
    return chunks


def wrap(c, words, size, maxw):
    lines, cur = [], []
    for w in words:
        if cur and S.text_width(c, " ".join(cur + [w]), size) > maxw:
            lines.append(cur); cur = []
        cur.append(w)
    lines.append(cur)
    return [" ".join(l) for l in lines]


def draw_caption(c, chunks, tt):
    for ch in chunks:
        if ch["t"] - 0.05 <= tt < ch["chunk_end"]:
            size = 68
            lines = wrap(c, ch["text"].split(), size, 940)
            while len(lines) > 2 and size > 48:
                size -= 4
                lines = wrap(c, ch["text"].split(), size, 940)
            pp = min(max((tt - ch["t"]) / 0.15, 0), 1)
            y0 = 1590 - (len(lines) - 1) * size * 0.6
            c.save(); c.translate(S.W / 2, 1600); sc_ = 0.94 + 0.06 * pp; c.scale(sc_, sc_); c.translate(-S.W / 2, -1600)
            tc, oc = S.caption_colors()
            font = "Anton" if S.STYLE == "comic" else "Inter"
            if S.STYLE == "comic":           # yellow narration box
                bw = max(S.text_width(c, l, size, font=font) for l in lines) + 60
                bh = len(lines) * size * 1.2 + 30
                S.wrect(c, S.W / 2 - bw / 2, y0 - size - 8, bw, bh, w=6, fill=(1, 0.9, 0.3), key="capbox", alpha=pp)
            for i, l in enumerate(lines):
                S.text(c, l, S.W / 2, y0 + i * size * 1.2, size, font=font, col=tc,
                       outline=0 if S.STYLE == "comic" else 15, outline_col=oc, alpha=pp)
            c.restore()
            return


def tr_upper(s):
    return s.replace("i", "İ").replace("ı", "I").upper()


def srt(chunks, path):
    f = lambda x: f"{int(x // 3600):02}:{int(x % 3600 // 60):02}:{int(x % 60):02},{int(x * 1000 % 1000):03}"
    with open(path, "w") as fh:
        for i, ch in enumerate(chunks, 1):
            fh.write(f"{i}\n{f(ch['t'])} --> {f(ch['chunk_end'])}\n{ch['text']}\n\n")


# ------------------------------------------------------------------ video
def draw_scene(c, sc, t, paper):
    c.set_source_surface(paper, 0, 0); c.paint()
    fx, fy, z0, z1 = sc.get("cam", (540, 960, 1.0, 1.0))
    p = min(max(t / sc["T"], 0), 1)
    z = z0 + (z1 - z0) * (p * p * (3 - 2 * p))
    c.save(); c.translate(fx, fy); c.scale(z, z); c.translate(-fx, -fy)
    cue = make_cue(sc)
    kw = {}
    args = [c, t, sc["T"], cue]
    if sc.get("needs_parts"):
        args.append(sc["part_t"])
    if sc.get("needs_words"):
        args += [sc["part_t"], sc["words"]]
    sc["draw"](*args)
    c.restore()
    if sc.get("flash") and S.STYLE in ("sketch", "watercolor", "comic"):
        c.save()
        c.set_operator(cairo.OPERATOR_MULTIPLY)
        c.set_source_rgb(0.93, 0.8, 0.62); c.paint()
        c.restore()
        g = cairo.RadialGradient(S.W / 2, S.H / 2, S.H * 0.25, S.W / 2, S.H / 2, S.H * 0.62)
        g.add_color_stop_rgba(0, 0.3, 0.2, 0.1, 0); g.add_color_stop_rgba(1, 0.3, 0.2, 0.1, 0.45 + 0.04 * math.sin(t * 40))
        c.set_source(g); c.paint()
    if sc.get("overlay"):
        sc["overlay"](c, t, sc["T"], cue)
    if S.STYLE == "comic":                # panel border
        c.set_source_rgb(0, 0, 0); c.set_line_width(14); c.rectangle(28, 28, S.W - 56, S.H - 56); c.stroke()


def render(st, scenes, total, chunks, wav, out_mp4, only=None, span=None):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, S.W, S.H)
    c = cairo.Context(surf)
    c.set_antialias(cairo.ANTIALIAS_GOOD)
    paper = S.bg_surface()
    nfr = int(total * FPS)
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{S.W}x{S.H}", "-r", str(FPS),
           "-i", "-", *(["-ss", f"{span[0]:.3f}", "-t", f"{span[1] - span[0]:.3f}"] if span else []), "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
           "-movflags", "+faststart", "-shortest", out_mp4]
    frames = range(nfr) if only is None else only
    if span:
        frames = range(int(span[0] * FPS), int(span[1] * FPS))
    proc = None if only is not None else subprocess.Popen(cmd, stdin=subprocess.PIPE)
    shots = []
    for f in frames:
        tt = f / FPS
        S.set_boil(f)
        i = max(k for k, s in enumerate(scenes) if s["start"] <= tt + 1e-6)
        sc = scenes[i]
        lt = tt - sc["start"]
        if i > 0 and lt < XFADE:
            c.push_group(); draw_scene(c, scenes[i - 1], scenes[i - 1]["T"], paper); c.pop_group_to_source(); c.paint()
            c.push_group(); draw_scene(c, sc, lt, paper); c.pop_group_to_source(); c.paint_with_alpha(lt / XFADE)
        else:
            draw_scene(c, sc, lt, paper)
        draw_caption(c, chunks, tt)
        if span:
            pass
        elif f < 6:                    # quick fade in from black
            c.set_source_rgba(0, 0, 0, 1 - f / 6); c.paint()
        if not span and tt > total - 0.8:
            c.set_source_rgba(0, 0, 0, (tt - (total - 0.8)) / 0.8); c.paint()
        surf.flush()
        if proc:
            proc.stdin.write(bytes(surf.get_data()))
        else:
            shots.append(f)
            surf.write_to_png(out_mp4.replace(".mp4", f"_{f:05}.png"))
        if proc and f % 300 == 0:
            print(f"  frame {f}/{nfr}")
    if proc:
        proc.stdin.close(); proc.wait()
    return shots


def ensure_fonts():
    """cairo finds fonts through fontconfig: register the repo's fonts once."""
    import shutil
    d = os.path.expanduser("~/.local/share/fonts")
    os.makedirs(d, exist_ok=True)
    new = False
    for f in ("Caveat.ttf", "Inter-ExtraBold.otf", "Anton-Regular.ttf"):
        if not os.path.exists(os.path.join(d, f)):
            shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", f), d)
            new = True
    if new:
        subprocess.run(["fc-cache", "-f"], check=False)


def main():
    ensure_fonts()
    path = sys.argv[1]
    st = load_story(path)
    global _ST
    _ST = st
    out = os.path.join("out", st.SLUG)
    os.makedirs(out, exist_ok=True)
    scenes, total = build(st)
    for s in scenes:
        print(f"  {s['id']:8} {s['start']:6.2f}s  +{s['T']:.2f}s")
    print(f"total {total:.2f}s")
    chunks = caption_chunks(scenes)
    if "--style" in sys.argv:
        S.set_style(sys.argv[sys.argv.index("--style") + 1])
    if "--sample" in sys.argv:            # --sample <scene_id> <seconds>: short style preview
        i = sys.argv.index("--sample")
        sc = next(s for s in scenes if s["id"] == sys.argv[i + 1])
        a = sc["start"] + 0.1
        b = a + float(sys.argv[i + 2])
        wav = os.path.join(out, "audio.wav")
        if not os.path.exists(wav):
            mix_audio(scenes, total, wav)
        os.makedirs(os.path.join(out, "styles"), exist_ok=True)
        render(st, scenes, total, chunks, wav, os.path.join(out, "styles", f"{S.STYLE}.mp4"), span=(a, b))
        print("sample:", os.path.join(out, "styles", f"{S.STYLE}.mp4"))
        return
    if "--stills" in sys.argv:
        fr = [int((s["start"] + s["T"] * q) * FPS) for s in scenes for q in (0.35, 0.9)]
        render(st, scenes, total, chunks, None, os.path.join(out, "still.mp4"), only=fr)
        return
    wav = os.path.join(out, "audio.wav")
    mix_audio(scenes, total, wav)
    srt(chunks, os.path.join(out, "captions.srt"))
    render(st, scenes, total, chunks, wav, os.path.join(out, "video.mp4"))
    with open(os.path.join(out, "description.txt"), "w") as fh:
        fh.write(f"{st.TITLE}\n\n{getattr(st, 'DESCRIPTION', '')}\n\n{st.HASHTAGS}\n")
    print("done:", os.path.join(out, "video.mp4"))


if __name__ == "__main__":
    main()
