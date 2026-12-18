"""Render one blocky shot to an mp4 (frames piped straight into ffmpeg)."""
import importlib
import subprocess

from .engine import render

FPS = 30


def render_clip(module, key, dur, out, t_offset=0.0, W=1080, H=1920):
    shots = importlib.import_module(f"stories.blocky.{module}").SHOTS
    fn = shots[key]
    n = int(round(dur * FPS))
    total = dur + t_offset
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
                           "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(n):
        t = t_offset + i / FPS
        scene, cam = fn(t, total)
        ff.stdin.write(render(scene, cam, W, H).tobytes())
    ff.stdin.close()
    if ff.wait() != 0:
        raise RuntimeError(f"ffmpeg failed for {key}")
    return out
