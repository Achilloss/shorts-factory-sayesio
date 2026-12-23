"""Builds one part of the film: stage, render (resumable, in short runs of shots), subtitles, score, mux.
usage: make.py PART [--jobs N] [--video-only]   ->  out/film/JASON_Part_N.mp4"""
import hashlib, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
W, H, FPS = 1920, 1080, 24
TTS = os.environ.get("TTS_PY", "/home/user/tts/v/bin/python")


def ts(t):
    t = max(0, t)
    return f"{int(t // 3600)}:{int(t // 60) % 60:02d}:{t % 60:05.2f}"


def cues(text, d, width=46):
    """break a line into subtitle cards of at most two rows, at commas and stops where possible"""
    w = text.split()
    cards, cur = [], []
    for i, x in enumerate(w):
        cur.append(x)
        n = len(" ".join(cur))
        rest = len(" ".join(w[i + 1:]))
        if rest and ((n > 30 and x[-1] in ".?!" and rest > 12) or (n > 52 and x[-1] in ",;" and rest > 14) or n > 2 * width - 14):
            cards.append(" ".join(cur))
            cur = []
    if cur:
        cards.append(" ".join(cur))
    tot = sum(len(c) + 4 for c in cards)
    t = 0
    for c in cards:
        k = d * (len(c) + 4) / tot
        if len(c) > width:                       # balance the two rows
            q = c.split()
            best = min(range(1, len(q)), key=lambda i: abs(len(" ".join(q[:i])) - len(" ".join(q[i:]))))
            c = " ".join(q[:best]) + r"\N" + " ".join(q[best:])
        yield t, t + k, c
        t += k


def subs(tl, path):
    st = "Style: {0},{1},{2},{3},&H000000FF,&H00180E0A,&H96100804,{4},{5},0,0,100,100,{6},0,1,{7},{8},{9},120,120,{10},1"
    out = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
           st.format("say", "Inter", 54, "&H00FFFFFF", -1, 0, 0, 3.2, 1.5, 2, 58), st.format("vo", "Inter", 54, "&H00BFE9FF", -1, 0, 0, 3.2, 1.5, 2, 58),
           st.format("part", "Oswald", 132, "&H00F4FBFF", -1, 0, 8, 4, 3, 5, 0), st.format("small", "Oswald", 50, "&H00A8DCFF", -1, 0, 14, 3, 2, 5, 0),
           st.format("chap", "Oswald", 74, "&H00F4FBFF", -1, 0, 4, 3.4, 2, 7, 0), "", "[Events]",
           "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    E = lambda a, b, s, t, l=0: out.append(f"Dialogue: {l},{ts(a)},{ts(b)},{s},,0,0,0,,{t}")
    first = min(s["start"] for s in tl["says"])
    a, b = .5, max(2.6, min(first + 1.6, 4.4))
    E(a, b, "small", r"{\pos(960,110)\fad(350,350)}" + f"JASON   PART {tl['part']}", 2)
    E(a + .15, b, "part", r"{\pos(960,222)\fad(450,350)}" + tl["title"].upper(), 2)
    for c in tl["chapters"][1:]:
        s = c["start"] + .25
        q = next(x for x in tl["shots"] if x["end"] > c["start"] + .3)
        y = 770 if q.get("name") in ("waves", "statement", "tickets", "thumb") else 0      # papers and screens carry text of their own
        E(s, s + 3.0, "small", rf"{{\an7\pos(110,{96 + y})\fs40\fad(250,350)}}" + f"CHAPTER {c['ep']}", 2)
        E(s, s + 3.0, "chap", rf"{{\pos(108,{146 + y})\fad(300,350)}}" + c["title"].upper(), 2)
    says = sorted(tl["says"], key=lambda s: s["start"])
    for i, s in enumerate(says):
        nxt = says[i + 1]["start"] if i + 1 < len(says) else tl["total"]
        C = list(cues(s["text"], s["d"]))
        for k, (x, y, t) in enumerate(C):
            end = s["start"] + y if k < len(C) - 1 else min(s["start"] + y + .30, nxt - .02)
            E(s["start"] + x, end, "vo" if s["vo"] else "say", t)
    if tl["part"] == 4:
        E(tl["total"] - 3.4, tl["total"], "part", r"{\pos(960,150)\fad(900,300)}THE END", 2)
    open(path, "w", encoding="utf8").write("\n".join(out) + "\n")


def main():
    part = int(sys.argv[1])
    jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 4
    only = "--video-only" in sys.argv
    D = os.path.join(ROOT, "cache", "film", f"part{part}")
    os.makedirs(D + "/seg", exist_ok=True)
    binf = os.path.join(ROOT, "cache", "film", "bin", "film")
    subprocess.check_call(["clang++", "-std=c++20", "-O3", "-march=native", "-fno-math-errno", "-ffp-contract=fast", os.path.join(HERE, "render", "film.cpp"), "-o", binf + ".new"], stderr=subprocess.DEVNULL)
    os.replace(binf + ".new", binf)
    import stage, timeline
    tl = timeline.build(part)
    sys.argv = ["stage", str(part), D]
    stage.main()
    subs(tl, D + "/subs.ass")
    ass = open(D + "/subs.ass").read().split("[Events]")
    # one block of the scene per shot; the hash of a run decides whether it has to be rendered again
    txt = open(D + "/scene.txt").read()
    blocks = ["shot " + b for b in txt.split("\nshot ")]
    blocks[0] = blocks[0][5:]
    n = [int(b.split(None, 3)[2]) for b in blocks]
    binh = hashlib.sha1(open(binf, "rb").read()).hexdigest()
    runs, i, g = [], 0, 0
    while i < len(blocks):
        j, c = i, 0
        while j < len(blocks) and c < 160:
            c += n[j]
            j += 1
        h = hashlib.sha1((binh + W.__str__() + "crf18").encode())
        for k in range(i, j):
            h.update(blocks[k].split("\n", 1)[1].encode())
            h.update(open(os.path.join(D, f"s{k:03d}.bin"), "rb").read())
        a, b = g / FPS, (g + c) / FPS
        for ln in ass[1].splitlines():
            q = ln.split(",")
            if ln.startswith("Dialogue"):
                x, y = (sum(float(v) * m for v, m in zip(z.split(":"), (3600, 60, 1))) for z in q[1:3])
                if y > a and x < b:
                    h.update((f"{x - a:.2f} {y - a:.2f}" + ",".join(q[3:])).encode())
        runs.append((g, g + c, os.path.join(D, "seg", h.hexdigest()[:16] + ".mp4")))
        i, g = j, g + c
    t0 = time.time()
    todo = [r for r in runs if not os.path.exists(r[2])]
    done = [0]

    def go(r):
        a, b, f = r
        vf = f"setpts=PTS+{a}/{FPS}/TB,ass={D}/subs.ass:fontsdir=/root/.fonts,setpts=PTS-STARTPTS,format=yuv420p"
        p = subprocess.Popen([binf, D + "/scene.txt", str(W), str(H), str(a), str(b)], stdout=subprocess.PIPE)
        q = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", vf, "-c:v", "libx264", "-preset", "fast",
                            "-crf", "18", "-threads", "2", "-g", "48", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", f + ".tmp.mp4"], stdin=p.stdout)
        if p.wait() or q.returncode:
            raise SystemExit(f"render failed at {a}")
        os.replace(f + ".tmp.mp4", f)
        done[0] += b - a
        print(f"{done[0]}/{sum(y - x for x, y, _ in todo)} frames {time.time() - t0:.0f}s", flush=True)

    with ThreadPoolExecutor(jobs) as ex:
        list(ex.map(go, todo))
    open(D + "/list.txt", "w").write("".join(f"file '{f}'\n" for _, _, f in runs))
    keep = {f for _, _, f in runs}
    for f in os.listdir(D + "/seg"):
        if os.path.join(D, "seg", f) not in keep:
            os.remove(os.path.join(D, "seg", f))
    if only:
        return
    subprocess.check_call([TTS, os.path.join(HERE, "score.py"), str(part), D + "/mix.wav"])
    out = os.path.join(ROOT, "out", "film", f"JASON_Part_{part}.mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", D + "/list.txt", "-i", D + "/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                           "-c:a", "aac", "-b:a", "256k", "-t", str(tl["total"]), "-movflags", "+faststart", out])
    print("done", out, round(os.path.getsize(out) / 1e6), "MB", f"{time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
