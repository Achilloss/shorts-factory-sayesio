"""Encode the captured cinematic frames (Episode 1 scene) with captions and the episode's own audio."""
import os, subprocess, sys
import cairo

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from engine import stick as S  # noqa: E402

W, H, FPS, N = 1080, 1920, 30, 159
ROOT = os.path.join(os.path.dirname(__file__), "..", "out", "formats", "cine")
CAPS = [("I turned the lock.", 0.15, 1.42), ("And out came every drawing", 1.42, 3.2),
        ("I made in primary school.", 3.2, 5.3)]
NAMES = {"pixar": "1_pixar_3d", "anime": "2_anime", "clay": "3_kil_stop_motion", "noir": "4_film_noir"}


def caption(c, t):
    for s, a, b in CAPS:
        if a <= t < b:
            al = min(1.0, (t - a) / 0.15)
            for dx, dy, col, aa in ((0, 5, (0, 0, 0), 0.55 * al), (0, 0, (1, 1, 1), al)):
                S.text(c, s, W / 2 + dx, 1580 + dy, 64, col=col, alpha=aa, outline=10 if col == (0, 0, 0) else 0,
                       outline_col=(0, 0, 0))


def encode(style):
    out = os.path.join(ROOT, NAMES[style] + ".mp4")
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", os.path.join(ROOT, "clip.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
           "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
           "-movflags", "+faststart", "-shortest", out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)
    for f in range(N):
        t = f / FPS
        img = cairo.ImageSurface.create_from_png(os.path.join(ROOT, f"frames_{style}", f"f{f:04d}.png"))
        c.set_source_surface(img, 0, 0); c.paint()
        caption(c, t)
        if f < 5:
            c.set_source_rgba(0, 0, 0, 1 - f / 5); c.paint()
        surf.flush()
        proc.stdin.write(bytes(surf.get_data()))
    proc.stdin.close(); proc.wait()
    print("wrote", out)


if __name__ == "__main__":
    for s in sys.argv[1:] or NAMES:
        encode(s)
