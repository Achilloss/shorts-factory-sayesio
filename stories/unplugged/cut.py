"""Edit one episode: shots, titles, captions, music, effects, mix.
  python cut.py ep1 [--draft DIR]   DIR holds <scene>_<beat>.mp4 drafts instead of the final shots
"""
import argparse
import hashlib
import importlib
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cards  # noqa: E402
import dsl  # noqa: E402
import score  # noqa: E402
import sfx  # noqa: E402

SR = 48000
TITLE, END = 3.8, 4.6
W, H = 1920, 1080
# picture mood of each kind of scene: contrast, saturation, brightness lift, (shadow r,g,b), (highlight r,g,b), bloom, vignette
GRADE = dict(rose=(1.05, 1.16, .01, (.02, -.01, .02), (.03, .0, -.01), .22, .20), day=(1.06, 1.14, .0, (.0, .0, .02), (.02, .01, -.02), .18, .20),
             dusk=(1.07, 1.12, .0, (.01, -.01, .03), (.04, .01, -.03), .20, .30), night=(1.08, 1.10, .015, (-.02, .0, .04), (.02, .01, -.01), .26, .32),
             lamp=(1.06, 1.12, .015, (.01, .0, -.01), (.04, .02, -.03), .22, .34), cold=(1.08, .96, .0, (-.02, .0, .04), (-.01, .01, .03), .20, .34),
             red=(1.10, 1.10, .0, (.03, -.02, -.01), (.03, -.01, -.02), .24, .36), sun=(1.05, 1.18, .01, (.02, .0, -.01), (.05, .02, -.04), .26, .20))
LOUD = {"MASK": 1.15}      # the hijacked loudspeaker has to cut through its own noise
FXG = dict(run=.42, steps=.35, drone=.34, hover=.5, breath=.6, curtain=.7, plate=.55, cup=.55, shimmer=.8, carstop=.6, static=.6, thud=.7, heart=.62, piece=.6,
           paper=.8, clock=.55, unplug=.9, powerdown=.95, alarm=.42, lock=.75, robo=.5, bang=.6, door=.7, slam=.85, cloth=.8, coin=.8, spray=.8)


def offsets(ep):
    """Global start of every beat: the title card sits after the first scene."""
    ta = ep.get("title_after", ep["scenes"][0]["id"])
    shift, out = 0.0, []
    for sc in ep["scenes"]:
        for b in sc["beats"]:
            out.append((sc, b, b["t0"] + shift))
        if sc["id"] == ta:
            ep["title_t"] = sc["t1"] + shift
            shift += TITLE
    ep["end_t"] = ep["len"] + shift
    ep["total"] = ep["end_t"] + (END if ep.get("next") else 0.0)
    return out


# ---------------------------------------------------------------- sound
def mix(ep, beats, path):
    N = int((ep["total"]) * SR) + SR // 4
    voice, music, fx, amb = np.zeros(N), np.zeros((N, 2)), np.zeros(N), np.zeros(N)

    def put(buf, x, t, g=1.0):
        i = int(round(t * SR))
        if i < 0:
            x, i = x[-i:], 0
        j = min(N, i + len(x))
        if j > i:
            buf[i:j] += x[:j - i] * g

    for sc, b, t0 in beats:
        for ln in b["lines"]:
            p = os.path.join(dsl.voice_dir(), dsl.line_key(ln) + ".wav")
            x, sr = sf.read(p)
            put(voice, resample_poly(x, SR, sr), t0 + ln["t0"], ln.get("vol", 1.0) * LOUD.get(ln["who"], 1.0))
        for f in b["fx"]:
            name, a = f[0], dsl.at(b, f[1]) if len(f) > 1 else 0.0
            third = f[2] if len(f) > 2 else None
            if name == "rainfade":
                d = dsl.at(b, third or "end") - a
                put(amb, sfx.rain(d) * np.linspace(0, .5, int(d * SR)), t0 + a)
                continue
            if name in sfx.LONG:
                e = dsl.at(b, third) if isinstance(third, str) else a + float(third or b["len"] - a)
                x, g = sfx.FX[name](max(.4, min(e, b["len"] + .3) - a)), 1.0
                x = sfx.fade(x, .03, .18)
            else:
                x, g = sfx.FX[name](), float(third) if third is not None else 1.0
            put(fx, x, t0 + a, FXG[name] * g)
    # ambience runs through a whole scene
    ends = {}
    for sc, b, t0 in beats:
        ends.setdefault(sc["id"], [sc, t0, 0])[2] = t0 + b["len"]
    for sc, a, e in ends.values():
        for name, g in sc["amb"]:
            put(amb, sfx.fade(sfx.AMB[name](e - a + .3), .35, .35), a, g * .55)
    # music: a cue lasts until the next one
    cues = []
    for sc, b, t0 in beats:
        m = b["music"] or (sc["music"] if b is sc["beats"][0] else None)
        if m:
            cues.append((t0, m[0], m[1] if len(m) > 1 else {}))
    if ep.get("title_t") is not None:
        cues.append((ep["title_t"], "boom", {"level": .95, "seed": 1}))
        cues.sort(key=lambda c: c[0])
    if ep.get("next"):
        cues.append((ep["end_t"], ep.get("end_music", "boom"), {"level": .8, "seed": 2}))
    for i, (t, name, o) in enumerate(cues):
        e = cues[i + 1][0] if i + 1 < len(cues) else ep["total"]
        nxt = cues[i + 1][1] if i + 1 < len(cues) else ""
        tail = 0.25 if nxt in ("boom", "none", "chase") else 1.1
        d = min(e - t + tail, ep["total"] - t)
        x = score.render(name, d, o.get("seed", 0)).astype(float)
        n0, n1 = int((.05 if name in ("boom", "chase") else .5) * SR), int(min(tail + .15, d / 2) * SR)
        x[:n0] *= np.linspace(0, 1, n0)[:, None]
        x[-n1:] *= np.linspace(1, 0, n1)[:, None] ** 1.3
        i0 = int(t * SR)
        j = min(N, i0 + len(x))
        music[i0:j] += x[:j - i0] * o.get("level", .8)
    # the music makes room for the voice, quickly down and slowly up again
    hop = SR // 100
    act = (np.array([np.abs(voice[i:i + hop]).max() for i in range(0, N, hop)]) > .02).astype(float)
    duck, g = np.zeros(len(act)), 0.0
    look = np.array([act[i:i + 14].max() for i in range(len(act))])
    for i, a in enumerate(look):
        g += (a - g) * (.16 if a > g else .022)
        duck[i] = g
    env = np.interp(np.arange(N) / hop, np.arange(len(duck)), duck)
    st = music * (1.15 * 10 ** (-9.5 * env / 20))[:, None]
    side = fx * (1 - .35 * env) + amb * .8 * (1 - .3 * env)
    out = st + side[:, None] + voice[:, None] * 1.55
    pk = np.abs(out).max()
    out = np.tanh(out / max(1.0, pk) * 1.2) / np.tanh(1.2) * .95
    sf.write(path + ".pre.wav", out, SR, subtype="PCM_24")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path + ".pre.wav", "-af", "loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    m = json.loads(r[r.rindex("{"):])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path + ".pre.wav", "-af",
                    f"loudnorm=I=-14:TP=-1.2:LRA=11:linear=true:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
                    f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}", "-ar", str(SR), "-c:a", "pcm_s16le", path], check=True)
    os.remove(path + ".pre.wav")


# ---------------------------------------------------------------- captions
def chunks(ws):
    out, cur = [], []
    for w in ws:
        cur.append(w)
        n = sum(len(x[0]) + 1 for x in cur)
        if n > 34 or len(cur) >= 7 or (w[0][-1] in ".?!" and n > 6) or (w[0][-1] in ",;:" and n > 16):
            out.append(cur); cur = []
    if cur:
        if out and len(cur) == 1 and sum(len(x[0]) + 1 for x in out[-1]) < 34 and out[-1][-1][0][-1] not in ".?!":
            out[-1] += cur
        else:
            out.append(cur)
    return out


def tc(t, sep="."):
    t = max(0, t)
    return f"{int(t // 3600)}:{int(t // 60) % 60:02d}:{t % 60:05.2f}" if sep == "." else \
        f"{int(t // 3600):02d}:{int(t // 60) % 60:02d}:{int(t) % 60:02d},{int(t * 1000) % 1000:03d}"


def ass(sc, beats, t_scene, path):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: C,Inter ExtraBold,46,&H00FFFFFF,&H00FFFFFF,&H00181210,&H90000000,0,0,0,0,100,100,0.4,0,1,3.4,1.2,2,120,120,64,1
Style: N,Inter ExtraBold,34,&H005CD0FF,&H00FFFFFF,&H00181210,&H90000000,0,0,0,0,100,100,3,0,1,3,1,7,96,96,84,1
Style: E,Inter ExtraBold,74,&H00FFFFFF,&H00FFFFFF,&H00181210,&H90000000,0,0,0,0,100,100,0.6,0,1,3.4,2,5,120,120,60,1
Style: F,Inter ExtraBold,56,&H00A8E2FF,&H00FFFFFF,&H00181210,&H90000000,0,0,0,0,100,100,0.6,0,1,3,1.6,5,120,120,60,1
Style: T,Inter ExtraBold,66,&H00FFFFFF,&H00FFFFFF,&H00181210,&H90000000,0,0,0,0,100,100,0.6,0,1,4,1.6,7,94,96,122,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    ev = []
    for b, t0 in beats:
        if b.get("label"):     # "TRICK 1: THE COIN" slides in at the top left and fades again
            num, name = (x.strip() for x in b["label"].split(":", 1))
            a = t0 - t_scene + 0.12
            z = min(a + 3.0, t0 - t_scene + b["len"] - 0.05)
            for st, x, y, txt, d in (("N", 96, 84, num, 0), ("T", 94, 122, name, 0.1)):
                ev.append(f"Dialogue: 1,{tc(a + d)},{tc(z)},{st},,0,0,0,,{{\\move({x - 46},{y},{x},{y},0,260)\\fad(200,280)}}{txt}")
        if b.get("end_text"):  # the last words stay on the open sea until the picture fades
            a, z = t0 - t_scene + b["lines"][-1]["t1"] + 2.4, t0 - t_scene + b["len"] - 0.4
            for st, y, txt, d in (("E", H - 172, b["end_text"][0], 0), ("F", H - 82, b["end_text"][1], 1.6)):
                ev.append(f"Dialogue: 1,{tc(a + d)},{tc(z)},{st},,0,0,0,,{{\\pos({W // 2},{y})\\fad(1100,1300)}}{txt}")
        for ln in b["lines"]:
            hot = r"\c&H5CD0FF&" if ln["who"] not in ("SOLACE",) else r"\c&HFFC878&"
            base = r"\c&HFFFFFF&" if ln["who"] != "SOLACE" else r"\c&HFFEEDC&"
            cs = chunks(ln["v"]["words"])
            for ci, c in enumerate(cs):
                end = cs[ci + 1][0][1] if ci + 1 < len(cs) else ln["v"]["dur"] + .12
                for i, (w, a, e) in enumerate(c):
                    s = t0 + ln["t0"] + (a if i else c[0][1]) - t_scene
                    f = t0 + ln["t0"] + (c[i + 1][1] if i + 1 < len(c) else max(end, e)) - t_scene
                    txt = " ".join((f"{{{hot}}}{x[0]}{{{base}}}" if j == i else x[0]) for j, x in enumerate(c))
                    if f - s > .01:
                        ev.append(f"Dialogue: 0,{tc(s)},{tc(f)},C,,0,0,0,,{{{base}}}{txt}")
    open(path, "w").write(head + "\n".join(ev) + "\n")


def srt(beats, path, tr=None):
    out, n = [], 0
    for sc, b, t0 in beats:
        for ln in b["lines"]:
            txt = dsl.caption(ln["text"]) if tr is None else tr.get(dsl.caption(ln["text"]))
            if txt is None:
                raise SystemExit("no translation: " + ln["text"])
            n += 1
            a = t0 + ln["t0"]
            out.append(f"{n}\n{tc(a, ',')} --> {tc(a + max(ln['v']['dur'] + .15, .8), ',')}\n{txt}\n")
    open(path, "w").write("\n".join(out))


# ---------------------------------------------------------------- picture
def scene_video(ep, sc, bs, src, out):
    import render_scene as rs
    t_scene = bs[0][1]
    work = os.path.join(dsl.CACHE, "cut")
    os.makedirs(work, exist_ok=True)
    files = [os.path.join(src, f"{sc['id']}_{b['id']}.mp4") if src else rs.beat_file(ep["id"], sc, b) for b, _ in bs]
    a = os.path.join(work, f"{ep['id']}_{sc['id']}.ass")
    ass(sc, bs, t_scene, a)
    c, s, br, sh, hi, bloom, vig = GRADE[sc["grade"]]
    last = bs[-1][0]
    out_f = f",fade=t=out:st={bs[-1][1] + last['len'] - t_scene - 1.5:.3f}:d=1.4" if last.get("end_text") else ""
    lst = os.path.join(work, f"{ep['id']}_{sc['id']}.txt")
    open(lst, "w").write("".join(f"file '{f}'\n" for f in files))
    k = hashlib.sha1((open(a).read() + open(lst).read() + str(GRADE[sc["grade"]]) + str([os.path.getmtime(f) for f in files]) + "v2").encode()).hexdigest()[:12]
    o = os.path.join(work, f"{ep['id']}_{sc['id']}_{k}.mp4")
    if not os.path.exists(o):
        vf = (f"[0:v]scale={W}:{H}:flags=lanczos,format=gbrp,split[a][b];"
              f"[b]scale={W // 4}:{H // 4}:flags=area,curves=all='0/0 0.62/0 1/0.9',gblur=sigma=12,scale={W}:{H}:flags=bilinear[g];"
              f"[a][g]blend=all_mode=screen:all_opacity={bloom},format=yuv444p,"
              f"colorbalance=rs={sh[0]}:gs={sh[1]}:bs={sh[2]}:rh={hi[0]}:gh={hi[1]}:bh={hi[2]},eq=contrast={c}:saturation={s}:brightness={br},"
              f"unsharp=5:5:0.75:3:3:0,vignette=angle={vig}*PI/2,noise=alls=2:allf=t,format=yuv420p,ass={a}{out_f}[v]")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-filter_complex", vf, "-map", "[v]", "-r", "24",
                        "-c:v", "libx264", "-preset", "veryfast" if src else "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-video_track_timescale", "24000", o + ".tmp.mp4"], check=True)
        os.replace(o + ".tmp.mp4", o)
    out[sc["id"]] = o


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ep"); ap.add_argument("--draft"); ap.add_argument("--audio", action="store_true"); ap.add_argument("--out")
    a = ap.parse_args()
    sys.path.insert(0, os.path.join(HERE, "..", "blender"))
    ep = importlib.import_module(a.ep).EP
    ep["id"] = a.ep
    dsl.timeline(ep)
    if ep.get("end_text"):
        ep["scenes"][-1]["beats"][-1]["end_text"] = ep["end_text"]
    beats = offsets(ep)
    d = a.out or os.path.join(dsl.ROOT, "deliver", "unplugged")
    os.makedirs(d, exist_ok=True)
    base = os.path.join(d, f"{a.ep}" + ("_draft" if a.draft else ""))
    wav = base + ".wav"
    mix(ep, beats, wav)
    srt(beats, base + ".en.srt")
    try:
        srt(beats, base + ".tr.srt", importlib.import_module(a.ep + "_tr").TR)
    except ModuleNotFoundError:
        pass
    print(f"total {int(ep['total'] // 60)}:{ep['total'] % 60:04.1f}")
    if a.audio:
        return
    vids = {}
    by = {}
    for sc, b, t0 in beats:
        by.setdefault(sc["id"], (sc, []))[1].append((b, t0))
    with ThreadPoolExecutor(2) as ex:
        list(ex.map(lambda v: scene_video(ep, v[0], v[1], a.draft, vids), by.values()))
    work = os.path.join(dsl.CACHE, "cut")
    ti, en = os.path.join(work, a.ep + "_title.mp4"), os.path.join(work, a.ep + "_end.mp4")
    enc = ["-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-video_track_timescale", "24000"]
    cards.title(ti + ".a.mp4", "THE HUMAN EXPERIMENT", f"Episode {ep['n']}  ·  {ep['title']}", TITLE)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ti + ".a.mp4", *enc, ti], check=True)
    order = []
    ta = ep.get("title_after", ep["scenes"][0]["id"])
    for sc in ep["scenes"]:
        order.append(vids[sc["id"]])
        if sc["id"] == ta:
            order.append(ti)
    if ep.get("next"):
        cards.title(en + ".a.mp4", "NEXT EPISODE", ep["next"], END, pull=1.2)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", en + ".a.mp4", *enc, en], check=True)
        order.append(en)
    lst = os.path.join(work, a.ep + "_all.txt")
    open(lst, "w").write("".join(f"file '{f}'\n" for f in order))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "256k", "-shortest", "-movflags", "+faststart", base + ".mp4"], check=True)
    print(base + ".mp4")


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    os._exit(0)        # bpy crashes when the program closes, after everything is written
