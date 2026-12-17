"""Ten 5-second looks for the same Episode 1 moment (the key turns, the drawer opens, "ME + DADDY").

Five come straight from the 3D renders (formats/cine.html: pixar, anime, clay, noir, lowpoly);
five are painted over those renders here: ukiyo-e, pixel art, watercolor, comic pop-art, 80s VHS.
Usage: python formats/cine_styles.py [style ...]
"""
import math, os, subprocess, sys
import cairo
import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from engine import stick as S  # noqa: E402

W, H, FPS, N = 1080, 1920, 30, 159
SRC = os.path.join(os.path.dirname(__file__), "..", "out", "formats", "cine")
OUT = os.path.join(SRC, "10")
CAPS = [("I turned the lock.", 0.15, 1.42), ("And out came every drawing", 1.42, 3.2),
        ("I made in primary school.", 3.2, 5.3)]
RNG = np.random.default_rng(7)


def frame(base, f):
    return cv2.imread(os.path.join(SRC, f"frames_{base}", f"f{f:04d}.png"))


def cap_now(t):
    for s, a, b in CAPS:
        if a <= t < b:
            return s, t - a
    return None, 0


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


# ------------------------------------------------------------------ caption styles
def cap_plain(c, t, font="Inter", size=64, col=(1, 1, 1), oc=(0, 0, 0), y=1580):
    s, age = cap_now(t)
    if s:
        S.text(c, s, W / 2, y, size, font=font, col=col, alpha=ease(age / 0.15), outline=10, outline_col=oc)


def cap_box(c, t, font, size, fg, bg, border, y=1530, pad=34, rot=0.0):
    s, age = cap_now(t)
    if not s:
        return
    a = ease(age / 0.12)
    tw = S.text_width(c, s, size, font=font)
    bw, bh = min(tw + pad * 2, 1000), size + pad * 1.6
    c.save(); c.translate(W / 2, y); c.rotate(rot)
    c.rectangle(-bw / 2 + 8, -bh / 2 + 8, bw, bh); c.set_source_rgba(0, 0, 0, a); c.fill()
    c.rectangle(-bw / 2, -bh / 2, bw, bh); c.set_source_rgba(*bg, a); c.fill_preserve()
    c.set_line_width(6); c.set_source_rgba(*border, a); c.stroke()
    S.text(c, s, 0, size * 0.36, size, font=font, col=fg, alpha=a)
    c.restore()


# ------------------------------------------------------------------ 1) ukiyo-e
UKI_PAL = np.array([(238, 226, 196), (219, 200, 158), (38, 52, 92), (55, 90, 132), (126, 158, 170), (196, 66, 46),
                    (150, 72, 42), (208, 156, 78), (122, 76, 46), (72, 44, 32), (32, 28, 26), (238, 204, 170),
                    (214, 150, 128), (100, 124, 86), (176, 120, 80)], np.float32)[:, ::-1]   # to BGR
_paper = None


def washi():
    global _paper
    if _paper is None:
        n = RNG.normal(0, 1, (H // 4, W // 4)).astype(np.float32)
        n = cv2.resize(cv2.GaussianBlur(n, (0, 0), 3), (W, H))
        fib = np.zeros((H, W), np.float32)
        for _ in range(900):
            x, y = RNG.integers(0, W), RNG.integers(0, H)
            a = RNG.uniform(0, math.pi); L = RNG.integers(15, 60)
            cv2.line(fib, (int(x), int(y)), (int(x + L * math.cos(a)), int(y + L * math.sin(a))), 1.0, 1)
        grain = np.tile(np.sin(np.linspace(0, 260, H))[:, None] * 0.5 + RNG.normal(0, 0.3, (H, 1)), (1, W)).astype(np.float32)
        _paper = 1.0 - 0.035 * n - 0.05 * cv2.GaussianBlur(fib, (0, 0), 0.7) - 0.02 * grain
    return _paper


def nearest(img, pal):
    flat = img.reshape(-1, 3).astype(np.float32)
    d = ((flat[:, None, :] - pal[None, :, :]) ** 2).sum(-1)
    return pal[d.argmin(1)].reshape(img.shape).astype(np.uint8)


def ukiyoe(f, t):
    src = frame("anime", f)
    sm = cv2.bilateralFilter(src, 9, 60, 9)
    small = cv2.resize(sm, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    small = cv2.convertScaleAbs(small, alpha=0.95, beta=8)
    q = cv2.resize(nearest(small, UKI_PAL), (W, H), interpolation=cv2.INTER_NEAREST)
    q = cv2.medianBlur(q, 7)
    g = cv2.cvtColor(sm, cv2.COLOR_BGR2GRAY)
    e = cv2.Canny(g, 40, 110)
    e = cv2.dilate(e, np.ones((3, 3), np.uint8))
    out = q.astype(np.float32)
    out[e > 0] = (26, 28, 32)
    # bokashi: indigo gradient at the top, like a woodblock sky
    grad = np.clip(1 - np.arange(H) / 420.0, 0, 1)[:, None, None] ** 1.6
    out = out * (1 - 0.55 * grad) + np.array((92, 52, 38), np.float32) * 0.55 * grad
    out *= washi()[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)


def ukiyoe_over(c, t):
    # title cartouche (vertical) + red seal
    c.rectangle(900, 70, 120, 520); c.set_source_rgb(0.93, 0.89, 0.77); c.fill_preserve()
    c.set_line_width(5); c.set_source_rgb(0.13, 0.11, 0.1); c.stroke()
    c.select_font_face("IPAGothic"); c.set_font_size(78)
    for i, ch in enumerate("父の引出し"):
        e = c.text_extents(ch); c.move_to(960 - e.width / 2 - e.x_bearing, 160 + i * 96); c.set_source_rgb(0.13, 0.11, 0.1)
        c.show_text(ch)
    c.rectangle(918, 620, 84, 84); c.set_source_rgb(0.75, 0.16, 0.12); c.fill()
    c.set_font_size(58); e = c.text_extents("父")
    c.move_to(960 - e.width / 2 - e.x_bearing, 662 - e.height / 2 - e.y_bearing); c.set_source_rgb(0.97, 0.92, 0.82); c.show_text("父")
    s, age = cap_now(t)
    if s:
        a = ease(age / 0.15)
        c.rectangle(0, 1500, W, 140); c.set_source_rgba(0.93, 0.89, 0.77, 0.92 * a); c.fill()
        c.rectangle(0, 1500, W, 140); c.set_line_width(4); c.set_source_rgba(0.13, 0.11, 0.1, a); c.stroke()
        S.text(c, s, W / 2, 1593, 58, font="DejaVu Serif", col=(0.13, 0.11, 0.1), alpha=a)


# ------------------------------------------------------------------ 2) pixel art
PW, PH, PX = 135, 240, 8
_pix_pal = None
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) / 16 - 0.5)


def pixel_pal():
    global _pix_pal
    if _pix_pal is None:
        from PIL import Image
        imgs = [cv2.resize(frame("pixar", f), (PW, PH), interpolation=cv2.INTER_AREA) for f in (10, 60, 100, 150)]
        big = Image.fromarray(cv2.cvtColor(np.vstack(imgs), cv2.COLOR_BGR2RGB)).quantize(20, method=Image.Quantize.MEDIANCUT)
        p = np.array(big.getpalette()[:20 * 3], np.float32).reshape(-1, 3)[:, ::-1]
        _pix_pal = np.vstack([p, [(20, 16, 24), (250, 245, 240)]])
    return _pix_pal


def pixel(f, t):
    src = cv2.resize(frame("pixar", f), (PW, PH), interpolation=cv2.INTER_AREA).astype(np.float32)
    th = np.tile(BAYER, (PH // 4 + 1, PW // 4 + 1))[:PH, :PW, None] * 30
    q = nearest(np.clip(src + th, 0, 255), pixel_pal())
    return cv2.resize(q, (W, H), interpolation=cv2.INTER_NEAREST)


def pixel_over(c, t):
    s, age = cap_now(t)
    if not s:
        return
    n = int(len(s) * min(1, age / 0.6))
    x0, y0, bw, bh = 48, 1470, W - 96, 210
    c.rectangle(x0, y0, bw, bh); c.set_source_rgb(0.08, 0.07, 0.16); c.fill()
    for i, col in enumerate(((1, 1, 1), (0.35, 0.4, 0.7))):
        c.rectangle(x0 + 6 + i * 12, y0 + 6 + i * 12, bw - 12 - i * 24, bh - 12 - i * 24)
        c.set_line_width(6); c.set_source_rgb(*col); c.stroke()
    words, lines, cur = s[:n].split(" "), [], ""
    for w_ in words:
        if len(cur) + len(w_) + 1 > 26 and cur:
            lines.append(cur); cur = w_
        else:
            cur = (cur + " " + w_).strip()
    lines.append(cur)
    for i, l in enumerate(lines):
        S.text(c, l, x0 + 50, y0 + 85 + i * 56, 32, font="Press Start 2P", bold=False, col=(1, 1, 1), align="left")
    if n == len(s) and int(t * 4) % 2:
        c.move_to(x0 + bw - 70, y0 + bh - 52); c.rel_line_to(24, 0); c.rel_line_to(-12, 14); c.close_path()
        c.set_source_rgb(1, 1, 1); c.fill()


# ------------------------------------------------------------------ 3) watercolor
_wc_noise = None


def watercolor(f, t):
    global _wc_noise
    src = frame("pixar", f)
    half = cv2.resize(src, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    st = cv2.stylization(half, sigma_s=45, sigma_r=0.5)
    st = cv2.resize(st, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32)
    if _wc_noise is None:
        lo = cv2.resize(RNG.normal(0, 1, (24, 14)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
        mid = cv2.GaussianBlur(RNG.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 6)
        gr = cv2.GaussianBlur(RNG.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.2)
        _wc_noise = (lo, mid, gr)
    lo, mid, gr = _wc_noise
    # lighten into washes, pigment pooling at edges, granulation on paper
    out = 255 - (255 - st) * 0.82
    g = cv2.cvtColor(st.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    edge = np.abs(g - cv2.GaussianBlur(g, (0, 0), 4))
    out *= (1 - np.clip(edge / 60, 0, 0.3))[..., None]
    out *= (1 + 0.05 * lo + 0.04 * mid + 0.05 * gr)[..., None]
    lines = cv2.Canny(cv2.GaussianBlur(cv2.cvtColor(src, cv2.COLOR_BGR2GRAY), (5, 5), 0), 30, 80)
    out[lines > 0] *= 0.72
    # unpainted paper around a ragged border
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.minimum.reduce([xx, W - xx, yy, H - yy]) + 14 * lo + 12 * mid
    m = np.clip((d - 18) / 40, 0, 1)[..., None]
    paper = np.array((228, 240, 246), np.float32) * (1 + 0.03 * gr)[..., None]
    return np.clip(out * m + paper * (1 - m), 0, 255).astype(np.uint8)


def watercolor_over(c, t):
    cap_plain(c, t, font="Caveat", size=84, col=(0.18, 0.16, 0.22), oc=(0.98, 0.97, 0.94), y=1600)


# ------------------------------------------------------------------ 4) comic pop-art
CELL = 12
_yy, _xx = np.mgrid[0:H, 0:W]
_dist = np.hypot((_xx % CELL) - CELL / 2 + 0.5, (_yy % CELL) - CELL / 2 + 0.5)


def comic(f, t):
    src = frame("anime", f)
    sm = cv2.bilateralFilter(src, 9, 80, 9)
    post = (sm // 64) * 64 + 40
    post = cv2.convertScaleAbs(post, alpha=1.15, beta=0)
    L = cv2.cvtColor(sm, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    cellL = cv2.resize(cv2.resize(L, (W // CELL, H // CELL), interpolation=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_NEAREST)
    r = CELL * 0.62 * np.sqrt(np.clip(0.85 - cellL, 0, 1))
    dots = _dist < r
    out = post.astype(np.float32)
    out[dots] *= 0.45
    e = cv2.dilate(cv2.Canny(cv2.GaussianBlur(cv2.cvtColor(src, cv2.COLOR_BGR2GRAY), (3, 3), 0), 50, 120), np.ones((4, 4), np.uint8))
    out[e > 0] = 10
    return np.clip(out, 0, 255).astype(np.uint8)


def burst(c, x, y, r, n, col):
    c.new_path()
    for i in range(n * 2):
        a = i * math.pi / n
        rr = r if i % 2 == 0 else r * 0.62
        c.line_to(x + rr * math.cos(a), y + rr * math.sin(a))
    c.close_path(); c.set_source_rgb(*col); c.fill_preserve(); c.set_line_width(8); c.set_source_rgb(0, 0, 0); c.stroke()


def comic_over(c, t):
    c.rectangle(14, 14, W - 28, H - 28); c.set_line_width(16); c.set_source_rgb(0, 0, 0); c.stroke()
    for word, t0, x, y, rot, col in (("CLICK!", 0.3, 640, 560, -0.18, (1, 0.85, 0.1)),
                                    ("WHOOSH!", 1.6, 560, 360, 0.12, (0.2, 0.75, 1.0))):
        k = t - t0
        if 0 <= k < 1.1:
            sc = 1 + 0.4 * math.exp(-k * 9) * math.cos(k * 30)
            c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
            burst(c, 0, -30, 230, 12, (1, 1, 1))
            S.text(c, word, 0, 10, 120, font="Anton", bold=False, col=col, outline=14, outline_col=(0, 0, 0))
            c.restore()
    cap_box(c, t, "Anton", 62, (0, 0, 0), (1, 0.93, 0.3), (0, 0, 0), y=1560, rot=-0.02)


# ------------------------------------------------------------------ 5) 80s VHS home video
def vhs(f, t):
    src = frame("pixar", f)
    img = cv2.resize(cv2.resize(src, (W // 3, H // 3), interpolation=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_LINEAR)
    ycc = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb).astype(np.float32)
    for ch in (1, 2):
        ycc[..., ch] = cv2.blur(ycc[..., ch], (31, 1))
        ycc[..., ch] = 128 + (ycc[..., ch] - 128) * 1.15
    ycc[..., 1] = np.roll(ycc[..., 1], 7, axis=1)
    img = cv2.cvtColor(np.clip(ycc, 0, 255).astype(np.uint8), cv2.COLOR_YCrCb2BGR).astype(np.float32)
    img[..., 2] = np.roll(img[..., 2], 4, axis=1)
    img = img * np.array((0.9, 0.97, 1.06)) + 10
    img[::3] *= 0.82
    rng = np.random.default_rng(f)
    img += rng.normal(0, 9, (H, W, 1))
    # tracking band drifting up
    y0 = int((H - (t * 380) % (H + 200)))
    for y in range(max(y0, 0), min(y0 + 60, H)):
        img[y] = np.roll(img[y], int(rng.integers(-24, 24)), axis=0) * 1.15 + rng.normal(0, 25, (W, 1))
    jit = int(rng.integers(-2, 3))
    img = np.roll(img, jit, axis=0)
    yy = (np.arange(H) / H - 0.5)[:, None]; xx = (np.arange(W) / W - 0.5)[None, :]
    img *= (1 - 0.9 * (xx ** 2 + yy ** 2 * 0.4))[..., None]
    return np.clip(img, 0, 255).astype(np.uint8)


def vhs_over(c, t):
    def osd(s, x, y, size=40, align="left"):
        S.text(c, s, x + 4, y + 4, size, font="Press Start 2P", bold=False, col=(0, 0, 0), align=align, alpha=0.6)
        S.text(c, s, x, y, size, font="Press Start 2P", bold=False, col=(1, 1, 1), align=align)
    if int(t * 2) % 2 == 0:
        osd("PLAY", 70, 140)
        c.move_to(260, 105); c.rel_line_to(0, 40); c.rel_line_to(34, -20); c.close_path(); c.set_source_rgb(1, 1, 1); c.fill()
    osd("SP", W - 70, 140, align="right")
    osd("DEC. 24 1996", W - 70, 1800, size=34, align="right")
    osd(f"PM 7:{14 + int(t) // 60:02d}:{int(t) % 60 + 32:02d}", W - 70, 1740, size=34, align="right")
    cap_plain(c, t, font="JetBrains Mono", size=52, col=(1, 0.95, 0.35), oc=(0, 0, 0), y=1560)


# ------------------------------------------------------------------ straight 3D renders
def plain(base):
    return lambda f, t: frame(base, f)


STYLES = {
    "ukiyoe": ("01_ukiyo_e", ukiyoe, ukiyoe_over),
    "pixel": ("02_piksel_sanati", pixel, pixel_over),
    "anime": ("03_anime", plain("anime"), cap_plain),
    "lowpoly": ("04_low_poly", plain("lowpoly"), cap_plain),
    "pixar": ("05_pixar_3d", plain("pixar"), cap_plain),
    "clay": ("06_kil_stop_motion", plain("clay"), cap_plain),
    "watercolor": ("07_suluboya", watercolor, watercolor_over),
    "comic": ("08_cizgi_roman_pop_art", comic, comic_over),
    "noir": ("09_film_noir", plain("noir"), cap_plain),
    "vhs": ("10_80ler_vhs", vhs, vhs_over),
}


def render(key):
    name, fn, over = STYLES[key]
    os.makedirs(OUT, exist_ok=True)
    out = os.path.join(OUT, name + ".mp4")
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", os.path.join(SRC, "clip.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
           "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
           "-movflags", "+faststart", "-shortest", out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    buf = np.zeros((H, W, 4), np.uint8)
    surf = cairo.ImageSurface.create_for_data(memoryview(buf), cairo.FORMAT_RGB24, W, H, W * 4)
    c = cairo.Context(surf)
    for f in range(N):
        t = f / FPS
        img = fn(f, t)
        buf[..., :3] = img
        surf.mark_dirty()
        c.save(); over(c, t); c.restore()
        if f < 5:
            c.set_source_rgba(0, 0, 0, 1 - f / 5); c.paint()
        surf.flush()
        proc.stdin.write(buf.tobytes())
    proc.stdin.close(); proc.wait()
    print("wrote", out, flush=True)


if __name__ == "__main__":
    for k in sys.argv[1:] or STYLES:
        render(k)
