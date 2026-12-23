"""Render scenes of the long story.

  python stories/blender/render_scene.py ep1 flat              all beats of a scene -> cache/unplugged/shots/ep1/*.mp4
  python stories/blender/render_scene.py ep1 flat --still      one small picture per beat, to check the staging
"""
import argparse
import hashlib
import importlib
import inspect
import json
import math
import os
import shutil
import subprocess
import sys
import time

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "unplugged"))
import dsl  # noqa: E402
import world as W  # noqa: E402

RW, RH = 960, 540


def beat_key(sc, b):
    d = {k: b[k] for k in ("cam", "acts", "fn", "key", "auto", "ver", "shake", "len")}
    d["lines"] = [(l["who"], l["text"], round(l["t0"], 3), round(l["t1"], 3), l.get("to"), l.get("mood")) for l in b["lines"]]
    d["scene"] = [sc["set"], sc["args"], sc["ver"], sc["cast"], sc["key"]]
    return hashlib.sha1(json.dumps(d, sort_keys=True, default=str).encode()).hexdigest()[:12]


def beat_file(ep, sc, b):
    d = os.path.join(dsl.CACHE, "shots", ep)
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, f"{sc['id']}_{b['id']}_{beat_key(sc, b)}.mp4")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ep"); ap.add_argument("scene")
    ap.add_argument("--beats"); ap.add_argument("--still", action="store_true"); ap.add_argument("--at", default="0.12,0.75")
    ap.add_argument("--w", type=int, default=480); ap.add_argument("--samples", type=int, default=4)
    ap.add_argument("--out", default=None); ap.add_argument("--threads", type=int, default=0)
    ap.add_argument("--draft", type=int, default=0, help="quick small preview at this many pictures a second, into --out")
    a = ap.parse_args()
    ep = importlib.import_module(a.ep).EP
    dsl.timeline(ep)
    sc = next(s for s in ep["scenes"] if s["id"] == a.scene)
    beats = [b for b in sc["beats"] if not a.beats or b["id"] in a.beats.split(",")]
    if not a.still and not a.draft:
        beats = [b for b in beats if not os.path.exists(beat_file(a.ep, sc, b))]
        if not beats:
            return
    import stage
    sets = importlib.import_module("sets_" + a.ep)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    small = a.still or a.draft
    W.setup_render(a.w if small else RW, (a.w * 9 // 16) if small else RH, a.samples)
    st = stage.Stage(sc, sets)
    s = bpy.context.scene
    s.cycles.denoising_quality = "FAST"
    s.cycles.denoising_prefilter = "FAST"
    if a.threads:
        s.render.threads_mode, s.render.threads = "FIXED", a.threads
    for b in beats:
        st.goto(b)
        if a.still:
            for i, u in enumerate(float(x) for x in a.at.split(",")):
                st.update(u * b["len"])
                s.render.filepath = os.path.join(a.out, f"{sc['id']}_{b['id']}_{i}.png")
                bpy.ops.render.render(write_still=True)
            print(f"STILL {sc['id']} {b['id']} {b['len']:.1f}s", flush=True)
            continue
        if a.draft:
            p = os.path.join(a.out, f"{sc['id']}_{b['id']}")
            os.makedirs(p, exist_ok=True)
            for i in range(math.ceil(b["len"] * a.draft)):
                st.update(i / a.draft)
                s.render.filepath = os.path.join(p, f"{i:04d}.png")
                bpy.ops.render.render(write_still=True)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(a.draft), "-i", os.path.join(p, "%04d.png"), "-vf", "fps=24,format=yuv444p", "-frames:v",
                            str(round(b["len"] * dsl.FPS)), "-c:v", "libx264", "-crf", "16", p + ".mp4"], check=True)
            shutil.rmtree(p)
            print(f"DRAFT {sc['id']} {b['id']}", flush=True)
            continue
        out = beat_file(a.ep, sc, b)
        fd = out + ".frames"
        os.makedirs(fd, exist_ok=True)
        n = round(b["len"] * dsl.FPS)
        t0 = time.time()
        for i in range(n):
            p = os.path.join(fd, f"{i:05d}.png")
            if os.path.exists(p) and os.path.getsize(p) > 1000:
                continue
            st.update(i / dsl.FPS)
            s.render.filepath = p + ".part.png"
            bpy.ops.render.render(write_still=True)
            os.replace(p + ".part.png", p)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(dsl.FPS), "-i", os.path.join(fd, "%05d.png"),
                        "-c:v", "libx264", "-preset", "medium", "-crf", "8", "-pix_fmt", "yuv444p", out + ".tmp.mp4"], check=True)
        os.replace(out + ".tmp.mp4", out)
        shutil.rmtree(fd)
        print(f"DONE {sc['id']} {b['id']} {n} frames {(time.time() - t0) / n:.2f}s/frame", flush=True)


if __name__ == "__main__":
    main()
