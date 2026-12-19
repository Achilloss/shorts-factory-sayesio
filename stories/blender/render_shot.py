"""Render one shot of an episode with Blender (Cycles, CPU).

  python stories/blender/render_shot.py shots_ep1 s4 <dur> <out.mp4> [--offset 0] [--total T]
  python stories/blender/render_shot.py shots_ep1 s4 <dur> <out.png> --still 3.0 [--res 360]

Each shot module exposes SHOTS = {key: fn(total) -> update(t)}; the function builds the set and
returns a per-frame update that poses everything from the shot time t (seconds).
"""
import argparse
import importlib
import os
import shutil
import subprocess
import sys
import time

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import world  # noqa: E402

FPS = 24


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("module"); ap.add_argument("key"); ap.add_argument("dur", type=float); ap.add_argument("out")
    ap.add_argument("--offset", type=float, default=0.0)
    ap.add_argument("--total", type=float, default=None, help="full length of the shot across its uses")
    ap.add_argument("--still", type=float, default=None)
    ap.add_argument("--res", type=int, default=720, help="render width (height = 16:9 portrait)")
    ap.add_argument("--samples", type=int, default=20)
    ap.add_argument("--fps", type=int, default=FPS)
    a = ap.parse_args()

    bpy.ops.wm.read_factory_settings(use_empty=True)
    mod = importlib.import_module(a.module)
    total = a.total or (a.dur + a.offset)
    W = a.res
    H = int(round(W * 16 / 9 / 2)) * 2
    world.setup_render(W, H, a.samples)
    update = mod.SHOTS[a.key](total)
    sc = bpy.context.scene

    if a.still is not None:
        update(a.still)
        sc.render.filepath = a.out
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"still {a.key} t={a.still} {time.time() - t0:.1f}s -> {a.out}")
        return

    n = int(round(a.dur * a.fps))
    fdir = a.out + ".frames"
    os.makedirs(fdir, exist_ok=True)
    t0 = time.time()
    for i in range(n):
        p = os.path.join(fdir, f"{i:05d}.png")
        if os.path.exists(p):
            continue
        update(a.offset + i / a.fps)
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        if i % 12 == 0:
            el = time.time() - t0
            print(f"  {a.key} frame {i + 1}/{n}  {el / (i + 1):.1f}s/frame", flush=True)
    # upscale to 1080x1920, a touch of sharpening and fine film grain for a filmic finish
    grade = getattr(mod, "GRADE", {}).get(a.key)
    vf = ("scale=1080:1920:flags=lanczos,unsharp=5:5:0.6:5:5:0," + (grade + "," if grade else "") +
          "noise=c0s=5:c0f=t,format=yuv420p")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(a.fps), "-i", os.path.join(fdir, "%05d.png"),
                    "-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-r", str(a.fps), a.out],
                   check=True)
    shutil.rmtree(fdir)
    print(f"{a.key}: {n} frames in {time.time() - t0:.0f}s -> {a.out}")


if __name__ == "__main__":
    main()
