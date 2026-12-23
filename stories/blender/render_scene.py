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
DIM = {"base": 3}      # sets lit by a few lamps need one more sample


def beat_key(sc, b):
    d = {k: b[k] for k in ("cam", "acts", "fn", "key", "auto", "ver", "shake", "len")}
    d["lines"] = [(l["who"], l["text"], round(l["t0"], 3), round(l["t1"], 3), l.get("to"), l.get("mood")) for l in b["lines"]]
    d["scene"] = [sc["set"], sc["args"], sc["ver"], sc["cast"], sc["key"]]
    return hashlib.sha1(json.dumps(d, sort_keys=True, default=str).encode()).hexdigest()[:12]


def beat_file(ep, sc, b):
    d = os.path.join(dsl.CACHE, "shots", ep)
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, f"{sc['id']}_{b['id']}_{beat_key(sc, b)}.mp4")


_RIFE = None


def between(pa, pc, out):
    """Draw the picture between two rendered ones, when the motion is calm enough to do it cleanly. False = render it."""
    global _RIFE
    import numpy as np
    from PIL import Image
    a, c = (np.asarray(Image.open(p).convert("RGB"), np.float32) / 255 for p in (pa, pc))
    h, w = a.shape[:2]
    d = np.abs(a - c).mean(2)[:h // 20 * 20, :w // 20 * 20].reshape(h // 20, 20, w // 20, 20).mean((1, 3))
    if (d > 0.09).mean() > 0.10:
        return False
    if _RIFE is None:
        import onnxruntime as ort
        so = ort.SessionOptions()
        so.intra_op_num_threads = os.cpu_count()
        so.add_session_config_entry("session.intra_op.allow_spinning", "0")
        _RIFE = ort.InferenceSession(os.path.join(dsl.ROOT, "cache", "rife", "r48.onnx"), so)
    t = [np.pad(x, ((0, -h % 32), (0, -w % 32), (0, 0)), "edge").transpose(2, 0, 1)[None] for x in (a, c)]
    y = _RIFE.run(None, {"img0": t[0], "img1": t[1], "timestep": np.array([.5], np.float32)})[0][0, :, :h, :w]
    Image.fromarray((y.transpose(1, 2, 0).clip(0, 1) * 255 + .5).astype("uint8")).save(out, compress_level=1)
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ep"); ap.add_argument("scene")
    ap.add_argument("--beats"); ap.add_argument("--still", action="store_true"); ap.add_argument("--at", default="0.12,0.75")
    ap.add_argument("--w", type=int, default=480); ap.add_argument("--samples", type=int, default=0)
    ap.add_argument("--out", default=None); ap.add_argument("--threads", type=int, default=0)
    ap.add_argument("--draft", type=int, default=0, help="quick small preview at this many pictures a second, into --out")
    ap.add_argument("--part", default=None, help="with --draft: only pictures a:b, kept as PNG files")
    ap.add_argument("--wait", action="store_true", help="wait for another worker on this scene instead of leaving it")
    a = ap.parse_args()
    ep = importlib.import_module(a.ep).EP
    dsl.timeline(ep)
    sc = next(s for s in ep["scenes"] if s["id"] == a.scene)
    beats = [b for b in sc["beats"] if not a.beats or b["id"] in a.beats.split(",")]
    if not a.still and not a.draft:
        beats = [b for b in beats if not os.path.exists(beat_file(a.ep, sc, b))]
        if not beats:
            return
        import fcntl           # two workers share an episode: one scene is only ever in one pair of hands
        lock = open(os.path.join(dsl.CACHE, "shots", f"{a.ep}_{a.scene}.lock"), "w")
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | (0 if a.wait else fcntl.LOCK_NB))
        except OSError:
            return
        beats = [b for b in beats if not os.path.exists(beat_file(a.ep, sc, b))]
    import stage
    sets = importlib.import_module("sets_" + a.ep)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    small = a.still or a.draft
    W.setup_render(a.w if small else RW, (a.w * 9 // 16) if small else RH, a.samples or DIM.get(sc["set"], 2))
    st = stage.Stage(sc, sets)
    s = bpy.context.scene
    s.cycles.denoising_quality = "FAST"
    s.cycles.denoising_prefilter = "ACCURATE"      # FAST leaves wrinkles on faces in dim rooms, and takes about as long
    s.cycles.use_light_tree = False
    s.cycles.use_adaptive_sampling = False
    s.cycles.max_bounces, s.cycles.diffuse_bounces = 3, 1       # a third faster, the eye cannot tell
    s.view_settings.exposure += 0.07
    s.render.image_settings.compression = 5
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
            r = range(*map(int, a.part.split(":"))) if a.part else range(math.ceil(b["len"] * a.draft))
            for i in r:
                st.update(i / a.draft)
                s.render.filepath = os.path.join(p, f"{i:04d}.png")
                bpy.ops.render.render(write_still=True)
            if a.part:
                continue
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
        pf = [os.path.join(fd, f"{i:05d}.png") for i in range(n)]
        have = lambda i: os.path.exists(pf[i]) and os.path.getsize(pf[i]) > 1000  # noqa: E731

        def shoot(i):
            if not have(i):
                st.update(i / dsl.FPS)
                s.render.filepath = pf[i] + ".part.png"
                bpy.ops.render.render(write_still=True)
                os.replace(pf[i] + ".part.png", pf[i])
        real = 0
        rain = "rain" in (st.props if isinstance(st.props, dict) else {})
        for i in range(0, n, 2):
            shoot(i)
            if i >= 2 and not have(i - 1):
                if rain or not between(pf[i - 2], pf[i], pf[i - 1] + ".part.png"):
                    shoot(i - 1); real += 1
                else:
                    os.replace(pf[i - 1] + ".part.png", pf[i - 1])
        if n % 2 == 0:
            shoot(n - 1)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(dsl.FPS), "-i", os.path.join(fd, "%05d.png"),
                        "-c:v", "libx264", "-preset", "medium", "-crf", "8", "-pix_fmt", "yuv444p", out + ".tmp.mp4"], check=True)
        os.replace(out + ".tmp.mp4", out)
        shutil.rmtree(fd)
        print(f"DONE {sc['id']} {b['id']} {n} frames, {real} fast ones, {(time.time() - t0) / n:.2f}s/frame", flush=True)


if __name__ == "__main__":
    main()
