"""Builds the voice track, SFX, music and a frame-accurate timeline for a skit episode.

python skits/build_audio.py skits/episodes/son_friend_circle.json
-> out/skits/<slug>/audio.wav + timeline.json
"""
import json, os, sys, subprocess
import numpy as np
from scipy.signal import butter, sosfilt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine.tts import speak, SR  # noqa: E402
from engine import sfx  # noqa: E402

FPS = 30
LEAD_IN = 0.35       # silence before the first line
GAP = 0.28           # default pause between lines
TAIL = 0.6


def envelope(a, fps=FPS):
    """Per-frame mouth openness 0..1 from a mono voice clip."""
    hop = SR // fps
    n = int(np.ceil(len(a) / hop))
    rms = np.array([np.sqrt(np.mean(a[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(n)])
    ref = np.percentile(rms[rms > 0.005], 90) if np.any(rms > 0.005) else 1.0
    v = np.clip((rms - 0.01) / (ref - 0.01 + 1e-9), 0, 1)
    v = np.convolve(v, [0.25, 0.5, 0.25], mode="same")
    return [round(float(x), 3) for x in v]


def music_loop(total):
    """Light goofy pizzicato loop (synthesised, royalty-free)."""
    bpm = 112
    beat = 60 / bpm
    out = np.zeros(int(total * SR))
    # C major-ish bouncy bass + melody
    bass = [48, 55, 52, 55, 45, 52, 48, 52]
    mel = [72, None, 74, 76, None, 74, 72, None, 69, None, 71, 72, None, 67, None, None]

    def pluck(midi, d, amp):
        f = 440 * 2 ** ((midi - 69) / 12)
        t = np.arange(int(d * SR)) / SR
        x = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t))
        return x * np.exp(-t / (0.09 if midi > 60 else 0.16)) * amp

    i = 0
    t = 0.0
    while t < total:
        s = pluck(bass[i % len(bass)], beat, 0.5)
        k = int(t * SR); out[k:k + len(s)] += s[:max(0, len(out) - k)]
        for h in range(2):
            m = mel[(2 * i + h) % len(mel)]
            if m:
                tt = t + h * beat / 2
                s = pluck(m, beat, 0.32)
                k = int(tt * SR)
                if k < len(out):
                    out[k:k + len(s)] += s[:max(0, len(out) - k)]
        # soft hat on off-beats
        k = int((t + beat / 2) * SR)
        if k < len(out):
            h = sfx.hat() * 0.08
            out[k:k + len(h)] += h[:max(0, len(out) - k)]
        t += beat
        i += 1
    return out


def main(path):
    ep = json.load(open(path))
    cast = ep["cast"]
    outdir = os.path.join(ROOT, "out", "skits", ep["slug"])
    os.makedirs(outdir, exist_ok=True)

    t = LEAD_IN
    clips, timeline = [], []
    for ln in ep["lines"]:
        c = cast[ln["who"]]
        if ln.get("say"):
            a, words = speak(ln["say"], c["voice"], c["rate"], c["pitch"])
            dur = len(a) / SR
        else:
            a, words, dur = np.zeros(1, np.float32), [], ln.get("hold", 1.5)
        dur = max(dur, ln.get("min", 0))
        timeline.append(dict(who=ln["who"], start=round(t, 3), end=round(t + dur, 3),
                             text=ln.get("show", ln.get("say", "")), shot=ln["shot"], tag=ln.get("tag"),
                             mouth=envelope(a) if ln.get("say") else [],
                             words=[dict(w, start=w["start"] + t, end=w["end"] + t) for w in words]))
        clips.append((t, a, ln))
        t += dur + ln.get("pause_after", GAP)
    total = t + TAIL

    n = int(total * SR)
    voice = np.zeros(n)
    for t0, a, _ in clips:
        k = int(t0 * SR); voice[k:k + len(a)] += a[:n - k]

    fx = np.zeros((n, 2))
    music_stop = total
    for t0, a, ln in clips:
        s = ln.get("sfx")
        if s == "whoosh":
            sfx._place(fx, sfx.whoosh(0.5), t0 - 0.3, 0.22)
        elif s == "boom":
            sfx._place(fx, sfx.boom(), t0, 0.55)
        if ln.get("music") == "stop":
            music_stop = t0 - 0.05

    mus = music_loop(total)
    mus[int(music_stop * SR):] *= np.exp(-np.arange(n - int(music_stop * SR)) / (0.04 * SR))
    # duck music under voice
    env = sosfilt(butter(1, 6, fs=SR, output="sos"), np.abs(voice))
    duck = 1 - 0.55 * np.clip(env / (np.max(env) * 0.25 + 1e-9), 0, 1)
    mus = mus / (np.max(np.abs(mus)) + 1e-9) * 0.16 * duck
    # quiet room tone
    room = sfx._lp(sfx.rng.standard_normal(n), 400) * 0.004

    mix = np.stack([voice, voice], 1) * 0.9 + fx + np.stack([mus + room, mus + room], 1)
    mix = np.tanh(mix * 1.1) / np.tanh(1.1)
    raw = os.path.join(outdir, "audio_raw.f32")
    mix.astype(np.float32).tofile(raw)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", raw,
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), os.path.join(outdir, "audio.wav")],
                   check=True)
    os.remove(raw)

    json.dump(dict(episode=ep, total=round(total, 3), fps=FPS, lines=timeline),
              open(os.path.join(outdir, "timeline.json"), "w"), indent=1)
    print(f"audio + timeline -> {outdir}  ({total:.1f}s)")


if __name__ == "__main__":
    main(sys.argv[1])
