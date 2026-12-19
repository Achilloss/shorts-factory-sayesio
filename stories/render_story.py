"""Render an İnsanlık Deneyi / Human Experiment story video.

python stories/render_story.py stories/en/01_honest_man.json <images_dir> [--max-part 75]

images_dir holds <key>.png/.jpg for every key in the story's "images" (missing ones get a
plain dark placeholder). Output: out/story_<slug>/part<N>.mp4 (+ captions.srt).

Look and sound, on purpose kept calm: slow push-in on each picture, soft cross-dissolves,
small white captions in the bottom band, a quiet synthesized piano/pad bed under the voice.
No whooshes, bells, gongs or other effects.
"""
import argparse, json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
from engine import tts  # noqa: E402

W, H, FPS, SR = 1080, 1920, 30, tts.SR
GAP = 0.55          # breath after each line
XF = 0.6            # cross-dissolve length
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BLENDER_RES, BLENDER_SAMPLES = 540, 10
BLENDER = None    # module in stories/blender (realistic Cycles renders), e.g. "shots_ep1"
BLOCKY = None      # module name in stories/blocky that animates each shot, e.g. "shots_ep1"


def font_path():
    for p in [os.path.join(ROOT, "assets", f) for f in sorted(os.listdir(os.path.join(ROOT, "assets")))
              if f.lower().endswith((".ttf", ".otf"))] + [FONT]:
        if os.path.exists(p):
            return p
    return None


# ---------------------------------------------------------------- music ----
def music_bed(total, seed=3):
    """Slow, quiet piano-like chords over a soft pad (A minor → F → C → G)."""
    rng = np.random.default_rng(seed)
    n = int(total * SR)
    t = np.arange(n) / SR
    out = np.zeros(n, np.float32)
    chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # midi
    bar = 4.0
    f = lambda m: 440 * 2 ** ((m - 69) / 12)
    # pad
    for i in range(int(total // bar) + 1):
        ch = chords[i % 4]
        s0, s1 = int(i * bar * SR), min(int((i + 1) * bar * SR + SR), n)
        if s0 >= n:
            break
        tt = np.arange(s1 - s0) / SR
        env = np.minimum(1, tt / 1.2) * np.minimum(1, (tt[-1] - tt + 1e-3) / 1.0)
        for m in ch:
            out[s0:s1] += 0.035 * env * np.sin(2 * np.pi * f(m - 12) * tt + rng.random())
    # piano notes: soft arpeggio, one note per beat
    for i in range(int(total // 1.0)):
        ch = chords[int(i // 4) % 4]
        m = ch[[0, 1, 2, 1][i % 4]] + 12
        s0 = int(i * SR)
        d = min(int(2.5 * SR), n - s0)
        if d <= 0:
            break
        tt = np.arange(d) / SR
        env = np.exp(-tt * 2.2) * np.minimum(1, tt / 0.01)
        note = sum(a * np.sin(2 * np.pi * f(m) * k * tt) for k, a in [(1, 1), (2, .35), (3, .12)])
        out[s0:s0 + d] += 0.05 * env * note
    # simple reverb
    from scipy.signal import fftconvolve
    ir_t = np.arange(int(1.8 * SR)) / SR
    ir = rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 3)
    wet = fftconvolve(out, ir)[:n]
    out = 0.7 * out + 0.3 * wet / (np.abs(wet).max() + 1e-9) * np.abs(out).max()
    fade = np.minimum(1, t / 2.0) * np.minimum(1, (total - t) / 3.0)
    return (out * fade).astype(np.float32)


def say_line(story, ln):
    """Voice one script line. Kokoro stories give every speaker their own voice ("parts")."""
    if story.get("tts") == "kokoro":
        from engine import kokoro_tts
        parts = ln.get("parts") or [{"who": "NARRATOR", "text": ln["say"]}]
        return kokoro_tts.speak_parts(parts)
    return tts.speak(ln["say"], story["voice"], story.get("rate", "+0%"))


# --------------------------------------------------------------- captions ---
def restore_punct(words, text):
    """Edge TTS word boundaries drop punctuation; take each word's spelling from the script."""
    toks = text.split()
    out, j = [], 0
    norm = lambda x: "".join(ch for ch in x.lower() if ch.isalnum())
    for w in words:
        k = j
        while k < len(toks) and norm(toks[k]) != norm(w["text"]):
            k += 1
        if k < len(toks):
            out.append(dict(w, text=toks[k])); j = k + 1
        else:
            out.append(w)
    return out


def chunks(words, max_words=5, max_chars=30):
    cur = []
    for w in words:
        cur.append(w)
        txt = " ".join(x["text"] for x in cur)
        if len(cur) >= max_words or len(txt) >= max_chars or w["text"][-1:] in ".,?!":
            yield cur
            cur = []
    if cur:
        yield cur


def caption_png(text, path, size=44):
    im = Image.new("RGBA", (W, 160), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fnt = ImageFont.truetype(font_path(), size)
    bb = d.textbbox((0, 0), text, font=fnt)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x, y = (W - tw) // 2, (160 - th) // 2
    pad = 18
    d.rounded_rectangle([x - pad, y - pad + 4, x + tw + pad, y + th + pad + 4], 14, fill=(0, 0, 0, 120))
    d.text((x, y), text, font=fnt, fill=(255, 255, 255, 255))
    im.save(path)


def final_card_png(text, path):
    im = Image.new("RGBA", (W, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fnt = ImageFont.truetype(font_path(), 54)
    words, lines, cur = text.split(), [], ""
    for w in words:
        if d.textlength((cur + " " + w).strip(), font=fnt) > W - 200:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    y = (520 - len(lines) * 72) // 2
    for ln in lines:
        lw = d.textlength(ln, font=fnt)
        d.text(((W - lw) // 2, y), ln, font=fnt, fill=(255, 255, 255, 255),
               stroke_width=3, stroke_fill=(0, 0, 0, 200))
        y += 72
    im.save(path)


def _ass_t(x):
    x = max(x, 0)
    h, r = divmod(x, 3600); m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def write_karaoke(caps, path):
    """Small karaoke captions: each word turns warm yellow the moment it is spoken."""
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: K,Inter ExtraBold,46,&H0032D2FF,&H00FFFFFF,&H00141414,&H64000000,0,0,0,0,100,100,0,0,1,3.2,1.5,2,80,80,290,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    rows = []
    for s, e, _txt, ws in caps:
        parts = []
        for j, (t0, word) in enumerate(ws):
            t1 = ws[j + 1][0] if j + 1 < len(ws) else e - 0.1
            cs = max(1, int(round((t1 - t0) * 100)))
            parts.append(f"{{\\k{cs}}}{word}")
        lead = max(0, int(round((ws[0][0] - s) * 100)))
        text = (f"{{\\k{lead}}}" if lead else "") + " ".join(parts)
        rows.append(f"Dialogue: 0,{_ass_t(s)},{_ass_t(e)},K,,0,0,0,,{text}")
    with open(path, "w", encoding="utf-8") as f:
        f.write(head + "\n".join(rows) + "\n")


def ts(x):
    h, r = divmod(x, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}".replace(".", ",")


# ------------------------------------------------------------------ main ---
def prep_image(src, dst):
    if src and os.path.exists(src):
        im = Image.open(src).convert("RGB")
    else:
        im = Image.new("RGB", (W, H), (30, 34, 44))
    r = max(W * 1.12 / im.width, H * 1.12 / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    l, t = (im.width - int(W * 1.12)) // 2, (im.height - int(H * 1.12)) // 2
    im.crop((l, t, l + int(W * 1.12), t + int(H * 1.12))).save(dst, quality=95)


def render_part(story, segs, part_no, n_parts, img_dir, out_dir, work):
    voice = story["voice"]; rate = story.get("rate", "+0%")
    lines = list(segs)
    # bridge lines between parts
    if n_parts > 1 and part_no < n_parts:
        outs = story["bridge_out"] if isinstance(story["bridge_out"], list) else [story["bridge_out"]]
        for j, txt in enumerate(outs):
            # slow, separate sentences so the hand-off to part two never feels rushed
            lines.append({"img": lines[-1]["img"], "say": txt, "bridge": True,
                          "pre": 0.7 if j == 0 else 0.0, "hold": 0.9 if j < len(outs) - 1 else 2.0})
    if n_parts > 1 and part_no > 1:
        lines.insert(0, {"img": story.get("bridge_in_img", lines[0]["img"]), "say": story["bridge_in"], "bridge": True})

    audio, caps, clips, t = [], [], [], 0.6
    lead = np.zeros(int(0.6 * SR), np.float32)
    audio.append(lead)
    for i, ln in enumerate(lines):
        a, words = say_line(story, ln)
        words = restore_punct(words, ln["say"])
        start = t
        if ln.get("final"):
            pre = np.zeros(int(1.0 * SR), np.float32); audio.append(pre); t += 1.0; start = t
        elif ln.get("pre"):
            audio.append(np.zeros(int(ln["pre"] * SR), np.float32)); t += ln["pre"]; start = t
        for c in chunks(words):
            caps.append((start + c[0]["start"], start + c[-1]["end"] + 0.15, " ".join(w["text"] for w in c),
                         [(start + w["start"], w["text"]) for w in c]))
        audio.append(a)
        t += len(a) / SR
        hold = 2.2 if ln.get("final") else ln.get("hold", GAP)
        audio.append(np.zeros(int(hold * SR), np.float32)); t += hold
        clips.append((ln["img"], start if i else 0.0, t, ln.get("final", False)))
    total = t + 0.4
    voice_track = np.concatenate(audio + [np.zeros(int(0.4 * SR), np.float32)])
    total = len(voice_track) / SR

    # tidy caption overlaps
    for k in range(len(caps) - 1):
        if caps[k][1] > caps[k + 1][0]:
            caps[k] = (caps[k][0], caps[k + 1][0] - 0.02, caps[k][2], caps[k][3])

    # merge consecutive identical images into one clip
    merged = []
    for img, s, e, fin in clips:
        if merged and merged[-1][0] == img and not fin:
            merged[-1] = (img, merged[-1][1], e, merged[-1][3])
        else:
            merged.append((img, s, e, fin))
    # each clip starts XF earlier so dissolves overlap
    vids, jobs = [], []
    seen = {}
    for k, (img, s, e, fin) in enumerate(merged):
        dur = (e - s) + (XF if k < len(merged) - 1 else 0.4)
        mp4 = os.path.join(work, f"p{part_no}_{k}.mp4")
        if BLENDER:
            off = seen.get(img, 0.0)
            seen[img] = off + dur
            jobs.append((BLENDER, img, dur, mp4, off))
        elif BLOCKY:
            # a shot used twice continues where its first use stopped
            off = seen.get(img, 0.0)
            seen[img] = off + dur
            jobs.append((BLOCKY, img, dur, mp4, off))
        else:
            src = None
            for ext in (".png", ".jpg", ".jpeg", ".webp"):
                p = os.path.join(img_dir, img + ext)
                if os.path.exists(p):
                    src = p; break
            jpg = os.path.join(work, f"p{part_no}_{k}.jpg")
            prep_image(src, jpg)
            nfr = int(dur * FPS) + 2
            z0, z1 = (1.0, 1.08) if k % 2 == 0 else (1.08, 1.0)
            vf = (f"scale={int(W*1.12)*2}:{int(H*1.12)*2},"
                  f"zoompan=z='{z0}+({z1}-{z0})*on/{nfr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
                  f"d={nfr}:s={W}x{H}:fps={FPS},format=yuv420p")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", jpg, "-vf", vf, "-t", f"{dur:.3f}",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", mp4], check=True)
        vids.append((mp4, dur, fin))
    if jobs and BLENDER:
        totals = {}
        for j in jobs:
            totals[j[1]] = totals.get(j[1], 0.0) + j[2]
        print(f"  rendering {len(jobs)} Blender shots ({sum(j[2] for j in jobs):.1f}s of animation)")
        env = dict(os.environ, EGL_PLATFORM="surfaceless")
        script = os.path.join(ROOT, "stories", "blender", "render_shot.py")
        for mod, img, dur, mp4, off in jobs:
            # finished clips are kept between runs (same shot, length and offset)
            key = f"{mod}_{img}_{dur:.3f}_{off:.3f}_{BLENDER_RES}_{BLENDER_SAMPLES}"
            done = mp4 + ".key"
            if os.path.exists(mp4) and os.path.exists(done) and open(done).read() == key:
                print(f"    {img}: cached"); continue
            subprocess.run([sys.executable, script, mod, img, f"{dur:.3f}", mp4, "--offset", f"{off:.3f}",
                            "--total", f"{totals[img]:.3f}", "--res", str(BLENDER_RES),
                            "--samples", str(BLENDER_SAMPLES), "--fps", str(FPS)], check=True, env=env)
            open(done, "w").write(key)
    elif jobs:
        from multiprocessing import Pool
        from stories.blocky.clip import render_clip
        print(f"  rendering {len(jobs)} blocky shots ({sum(j[2] for j in jobs):.1f}s of animation)")
        with Pool(min(4, os.cpu_count() or 1)) as pool:
            pool.starmap(render_clip, sorted(jobs, key=lambda j: -j[2]))

    # chain dissolves
    inputs, fc, prev, off = [], [], "0:v", 0.0
    for k, (mp4, dur, fin) in enumerate(vids):
        inputs += ["-i", mp4]
    off = vids[0][1] - XF
    for k in range(1, len(vids)):
        lab = f"v{k}"
        fc.append(f"[{prev}][{k}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}[{lab}]")
        prev = lab
        off += vids[k][1] - XF
    # darken slightly during the final question
    fin_start = [c for c in clips if c[3]]
    last = prev
    if fin_start:
        fs = fin_start[0][1] - 0.3
        fc.append(f"[{last}]eq=brightness=-0.12:enable='gte(t,{fs:.2f})'[dk]"); last = "dk"

    # caption overlays (pngs)
    n_in = len(vids)
    ov_inputs = []
    final_text = next((ln["say"] for ln in lines if ln.get("final")), None)
    final_caps = set()
    if final_text:
        # final question: show its last sentence as a centered card instead of small captions
        q = final_text.split("? ")[-1] if "? " in final_text else final_text
        fpng = os.path.join(work, f"final{part_no}.png"); final_card_png(q, fpng)
        fin_t = [c for c in clips if c[3]][0]
        # card appears with the last sentence
        q_start = next((c[0] for c in caps if c[0] >= fin_t[1] and q.split()[0] in c[2].split()[0:1]), fin_t[1])
        for i_c, c in enumerate(caps):
            if c[0] >= q_start - 0.01:
                final_caps.add(i_c)
        ov_inputs.append((fpng, q_start, total, (H - 520) // 2))
    ass = os.path.join(work, f"karaoke{part_no}.ass")
    write_karaoke([c for i_c, c in enumerate(caps) if i_c not in final_caps], ass)
    for j, (p, s, e, y) in enumerate(ov_inputs):
        inputs += ["-i", p]
        lab = f"o{j}"
        fc.append(f"[{last}][{n_in + j}:v]overlay=0:{y}:enable='between(t,{s:.3f},{e:.3f})'[{lab}]")
        last = lab
    fc.append(f"[{last}]ass={ass}:fontsdir=/usr/share/fonts/opentype/inter[subs]"); last = "subs"

    # audio mix
    mus = music_bed(total)
    mix = voice_track[:len(mus)] * 1.0
    mix = mix + mus[:len(mix)] * 0.55
    wav = os.path.join(work, f"a{part_no}.wav")
    from scipy.io import wavfile
    wavfile.write(wav, SR, (np.clip(mix, -1, 1) * 32767).astype(np.int16))
    inputs += ["-i", wav]
    a_idx = n_in + len(ov_inputs)
    fc.append(f"[{a_idx}:a]loudnorm=I=-14:TP=-1.5:LRA=11[aout]")

    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f"part{part_no}.mp4" if n_parts > 1 else "video.mp4")
    script = os.path.join(work, f"fc{part_no}.txt")
    open(script, "w").write(";\n".join(fc))
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex_script", script,
                    "-map", f"[{last}]", "-map", "[aout]", "-t", f"{total:.3f}", "-r", str(FPS),
                    "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out], check=True)
    with open(out.replace(".mp4", ".srt"), "w") as f:
        for k, (s, e, txt, _) in enumerate(caps, 1):
            f.write(f"{k}\n{ts(s)} --> {ts(e)}\n{txt}\n\n")
    print(f"  -> {out}  {total:.1f}s")
    return out, total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("story"); ap.add_argument("images")
    ap.add_argument("--max-part", type=float, default=75.0)
    ap.add_argument("--parts", type=int, default=0, help="force number of parts")
    ap.add_argument("--blocky", default=None, help="animate shots with stories/blocky/<module>.py instead of images")
    ap.add_argument("--blender", default=None, help="render shots with stories/blender/<module>.py (Cycles)")
    ap.add_argument("--res", type=int, default=540, help="Blender render width before upscaling to 1080")
    ap.add_argument("--samples", type=int, default=10)
    a = ap.parse_args()
    global BLOCKY, BLENDER, FPS, BLENDER_RES, BLENDER_SAMPLES
    BLOCKY = a.blocky
    BLENDER = a.blender
    BLENDER_RES, BLENDER_SAMPLES = a.res, a.samples
    if BLENDER:
        FPS = 24
    story = json.load(open(a.story, encoding="utf-8"))
    segs = story["segments"]
    # estimate length to decide on parts
    est = 0.6 + sum(len(say_line(story, s)[0]) / SR + GAP for s in segs) + 3
    n = a.parts or (1 if est <= a.max_part else 2)
    print(f"estimated {est:.1f}s -> {n} part(s)")
    work = os.path.join(ROOT, "cache", "story_" + story["slug"]); os.makedirs(work, exist_ok=True)
    out_dir = os.path.join(ROOT, "out", "story_" + story["slug"])
    if n == 1:
        render_part(story, segs, 1, 1, a.images, out_dir, work)
    else:
        cut = story.get("part_break", len(segs) // 2)
        render_part(story, segs[:cut], 1, 2, a.images, out_dir, work)
        render_part(story, segs[cut:], 2, 2, a.images, out_dir, work)


if __name__ == "__main__":
    main()
