#!/usr/bin/env python3
"""Build one vertical Top-10 countdown video from a topic JSON.

    python make_video.py topics/wc_top_scorers.json [--no-photos] [--seconds-limit N]
"""
import argparse, json, os, subprocess, sys, time
import numpy as np
from PIL import Image
from scipy.io import wavfile

sys.path.insert(0, os.path.dirname(__file__))
from engine import tts, images, sfx, render  # noqa: E402

SR = tts.SR
GENERIC_PHOTOS = {   # stand-in images: never acceptable for a named person
    "File:Wembley Stadium - The first football match - geograph.org.uk - 3869535.jpg",
    "File:Football-gloves Oliver Kahn.jpg", "File:Banquillo Rico Pérez 2010.JPG",
    "File:Soccer City Stadium, Johannesburg.jpg"}
NUMWORDS = {"eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen",
            "eighteen", "nineteen", "twenty", "thirty", "forty", "fifty", "sixty", "seventy",
            "eighty", "ninety", "hundred", "thousand", "million", "point", "nil"}


def map_display(show, spoken):
    """Align display tokens to spoken-word timings (handles 2026 -> 'twenty twenty-six')."""
    toks, S = show.split(), len(spoken)
    out = []
    for j, tk in enumerate(toks):
        a = int(j * S / len(toks))
        b = max(a, int(np.ceil((j + 1) * S / len(toks))) - 1)
        out.append(dict(txt=tk.upper(), start=spoken[a]["start"], end=spoken[min(b, S - 1)]["end"]))
    return out


def build_timeline(topic):
    parts = [("hook", topic["hook"], None)] + \
            [("rank", it, it["rank"]) for it in topic["items"]] + [("outro", topic["outro"], None)]
    # pass 1: voice + natural durations
    raw = []
    for idx, (kind, d, rank) in enumerate(parts):
        audio, words = tts.speak(d["say"], topic["voice"], topic["rate"], topic.get("pitch", "+0Hz"))
        lead = {"hook": 0.12, "rank": 0.25, "outro": 0.25}[kind]
        dur = max(lead + len(audio) / SR + (0.9 if kind == "outro" else 0.14),
                  {"hook": 4.2, "rank": 3.8, "outro": 2.6}[kind])
        raw.append([idx, kind, d, rank, audio, words, lead, dur])

    # pass 2: stretch to target length (default 61.5 s = "just over a minute");
    # extra time goes to the reveals, double weight for the #1 finale.
    target = float(topic.get("target_seconds", 61.5))
    natural = sum(r[7] for r in raw)
    if natural < target:
        wts = [2.0 if r[3] == 1 else 1.0 if r[1] == "rank" else 0.5 for r in raw]
        extra = target - natural
        for r, w in zip(raw, wts):
            r[7] += extra * w / sum(wts)
    elif natural > target + 3:
        print(f"    ! narration is {natural:.1f}s, above target {target}s — shorten the script")

    segs, t = [], 0.0
    voice_parts = []
    for idx, kind, d, rank, audio, words, lead, dur in raw:
        stat_t = lead + 1.5
        for w in words[2:]:
            if w["text"].lower().strip(".,!?") in NUMWORDS:
                stat_t = lead + w["start"] - 0.05
                break
        toks = [dict(tk, start=tk["start"] + t + lead, end=tk["end"] + t + lead)
                for tk in map_display(d["show"], words)]
        segs.append(dict(idx=idx, kind=kind, rank=rank, start=t, dur=dur, stat_t=stat_t,
                         name=d.get("name", ""), country=d.get("country", ""),
                         stat=d.get("stat", ""), toks=toks, d=d, imgs=[]))
        voice_parts.append((t + lead, audio))
        t += dur
    total = t
    voice = np.zeros(int(total * SR) + SR, dtype=np.float32)
    for st, a in voice_parts:
        i = int(st * SR)
        voice[i:i + len(a)] += a
    return segs, voice, total


def make_chunks(segs):
    chunks = []
    for s in segs:
        cur = []
        for tk in s["toks"]:
            cur.append(tk)
            if len(cur) == 3 or tk["txt"][-1] in ".?!":
                chunks.append(dict(words=cur, start=cur[0]["start"], seg=s["idx"]))
                cur = []
        if cur:
            chunks.append(dict(words=cur, start=cur[0]["start"], seg=s["idx"]))
    for i, c in enumerate(chunks):
        nxt = chunks[i + 1] if i + 1 < len(chunks) and chunks[i + 1]["seg"] == c["seg"] else None
        c["end"] = nxt["start"] if nxt else c["words"][-1]["end"] + 0.35
    return chunks


def srt(chunks, path):
    def ts(x):
        return f"{int(x // 3600):02}:{int(x % 3600 // 60):02}:{int(x % 60):02},{int(x % 1 * 1000):03}"
    with open(path, "w") as f:
        for i, c in enumerate(chunks, 1):
            f.write(f"{i}\n{ts(c['start'])} --> {ts(c['end'])}\n{' '.join(w['txt'] for w in c['words'])}\n\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("topic")
    ap.add_argument("--no-photos", action="store_true", help="use gradient backgrounds (offline test)")
    ap.add_argument("--pin-photos", action="store_true",
                    help="write the chosen Commons file titles into the topic JSON")
    ap.add_argument("--max-seconds", type=float, default=0, help="render only first N seconds (preview)")
    a = ap.parse_args()

    topic = json.load(open(a.topic))
    out_dir = os.path.join(os.path.dirname(__file__), "out", topic["slug"])
    os.makedirs(out_dir, exist_ok=True)
    t0 = time.time()

    print("1/5 voice (Edge neural TTS)…")
    segs, voice, total = build_timeline(topic)
    print(f"    total length {total:.1f}s")

    print("2/5 photos (Wikimedia Commons, free licences)…")
    credits, missing = [], []
    avoid = set(topic.get("avoid_photos", []))           # photos used by other videos
    pub_file = os.path.join(os.path.dirname(__file__), "published_photos.json")
    published = set(json.load(open(pub_file))) if os.path.exists(pub_file) else set()
    mine = {topic["slug"]}
    published = {t for t in published if set(json.load(open(pub_file))[t]) - mine}
    avoid |= published                                   # never reuse a photo from a posted video
    hook_imgs, hook_credit = [], []
    for s in segs:
        if a.no_photos:
            continue
        if s["kind"] == "outro":                      # outro reuses the hook photo: no extra image
            s["imgs"] = list(hook_imgs)
            continue
        if s["d"].get("no_photo"):                    # agreed text card: no image at all
            print(f"    {s['name'] or s['kind']:<20} text card (no free photo exists)")
            continue
        if s["d"].get("photos"):                      # pinned, already checked by a human/Claude
            got = images.fetch_titles(s["d"]["photos"])
            for t in {x.split("#crop=")[0] for x in s["d"]["photos"]} & published:
                missing.append(f"{s['name'] or s['kind']} (photo already used in a posted video: {t})")
            if s["kind"] == "rank" and topic.get("people", True) and set(s["d"]["photos"]) & GENERIC_PHOTOS:
                missing.append(f"{s['name']} (generic image, no real photo)")   # blocks publishing
        else:
            got = images.fetch(s["d"]["image_queries"], s["d"].get("must", []),
                               want=int(os.environ.get("PHOTOS_PER_SCENE", "1")),
                               exclude=s["d"].get("exclude", []),
                               prefer=s["d"].get("prefer", topic.get("prefer", [])),
                               avoid=avoid, exclude_title=s["d"].get("exclude_title", []))
        if not got and topic.get("fallback_photos"):      # pinned generic image (checked by hand)
            got = images.fetch_titles([p for p in topic["fallback_photos"] if p not in avoid])
            if got:
                print(f"    (no photo of {s['name'] or s['kind']}: using the topic's generic image)")
                if s["kind"] == "rank" and topic.get("people", True):
                    missing.append(f"{s['name']} (generic image, no real photo)")   # blocks publishing
        if not got and topic.get("fallback_queries"):     # never show a wrong person: generic scene
            got = images.fetch(topic["fallback_queries"], topic.get("fallback_must", []), want=1,
                               exclude=topic.get("fallback_exclude", []), avoid=avoid)
            if got:
                print(f"    (no photo of {s['name'] or s['kind']}: using a generic football image)")
                if s["kind"] == "rank" and topic.get("people", True):
                    missing.append(f"{s['name']} (generic image, no real photo)")   # blocks publishing
        avoid.update(g["title"] for g in got)               # no repeats inside this video either
        if a.pin_photos and got:
            s["d"]["photos"] = [g["title"] for g in got]
        if not got:
            missing.append(s["name"] or s["kind"])
        for g in got:
            s["imgs"].append(dict(im=Image.open(g["path"]).convert("RGB"), credit=g["credit"]))
            credits.append(dict(segment=s["name"] or s["kind"], file=g["title"], author=g["artist"],
                                license=g["license"], source=g["page"]))
        if s["kind"] == "hook":
            hook_imgs = list(s["imgs"])
        print(f"    {s['name'] or s['kind']:<20} {len(got)} photo(s)")

    json.dump(dict(missing_photos=missing), open(os.path.join(out_dir, "report.json"), "w"))
    try:                                              # cover image (spoiler-free)
        from engine import cover
        # Never show the #1 on the cover (no spoilers): a hand-picked famous name from the list
        # ("cover_photo"), else the hook photo, else any photo that is not the #1.
        photo = None
        if topic.get("cover_photo"):
            got_c = images.fetch_titles([topic["cover_photo"]])
            if got_c:
                photo = Image.open(got_c[0]["path"]).convert("RGB")
        if photo is None:
            pick = [x for x in segs if x["kind"] == "hook" and x["imgs"]] or \
                   [x for x in segs if x["kind"] == "rank" and x["rank"] != 1 and x["imgs"]]
            photo = pick[0]["imgs"][0]["im"] if pick else None
        if photo is not None:
            cover.make(photo, topic, out_dir)
            print("    cover.jpg + cover_16x9.jpg written")
    except Exception as e:                            # a cover problem must never block the video
        print(f"    (cover skipped: {e})")
    if missing:
        print(f"    ! NO PHOTO for: {', '.join(missing)} (video will be blocked from publishing)")
    if a.pin_photos:
        json.dump(topic, open(a.topic, "w"), indent=2, ensure_ascii=False)
        print(f"    pinned photo titles into {a.topic}")

    print("3/5 sound design (synthesized)…")
    stereo = sfx.build(segs, voice, total)
    wav = os.path.join(out_dir, "audio.wav")
    wavfile.write(wav, SR, stereo)

    print("4/5 rendering frames…")
    chunks = make_chunks(segs)
    srt(chunks, os.path.join(out_dir, "captions.srt"))
    r = render.Renderer(segs, total, chunks, topic.get("hook_title", topic["short_title"].replace("TOP 10", "").strip()))
    n = int(total * render.FPS) if not a.max_seconds else int(a.max_seconds * render.FPS)
    video = os.path.join(out_dir, "video.mp4")
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{render.W}x{render.H}",
         "-r", str(render.FPS), "-i", "-", "-i", wav,
         "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "8M", "-bufsize", "16M",
         "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{n / render.FPS:.3f}", video],
        stdin=subprocess.PIPE)
    for i in range(n):
        ff.stdin.write(r.frame(i / render.FPS).tobytes())
        if i % 150 == 0:
            print(f"    frame {i}/{n}")
    ff.stdin.close()
    ff.wait()

    print("5/5 metadata…")
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from publish import caption
    desc = (caption.build(topic) + "\n\nPhoto credits (Wikimedia Commons):\n"
            + "\n".join(f"- {c['segment']}: {c['author']} ({c['license']}) {c['source']}" for c in credits)
            + f"\n\nData: {topic['data_as_of']}\n")
    open(os.path.join(out_dir, "description.txt"), "w").write(desc)
    json.dump(credits, open(os.path.join(out_dir, "credits.json"), "w"), indent=2)
    print(f"done in {time.time() - t0:.0f}s -> {video}")


if __name__ == "__main__":
    main()
