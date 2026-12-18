"""Put a rendered Pixar-style episode together: frames + the episode's audio + overlays + karaoke captions.

The captions are white with a dark outline; as each word is spoken, yellow fills the inside of its letters
from left to right. Usage: python formats/pixar/encode.py ep1|ep2
"""
import json, math, os, re, subprocess, sys
import cairo

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT)
from engine import stick as S  # noqa: E402

W, H, FPS = 1080, 1920, 30
OUT = os.path.join(ROOT, "out", "formats", "pixar")
EPS = {
    "ep1": dict(audio="out/babamin_cekmecesi/audio.wav", out="ep1_babamin_cekmecesi_pixar3d.mp4"),
    "ep2": dict(audio="out/ayni_saatte_gelen_adam/audio.wav", out="ep2_ayni_saatte_gelen_adam_pixar3d.mp4", extra=1.0),
}
YELLOW = (1.0, 0.84, 0.1)
CREAM = (1, 0.98, 0.94)
RED, INK = (0.85, 0.16, 0.16), (0.12, 0.1, 0.1)
CAP_SIZE, CAP_Y, CAP_LH, CAP_MAXW = 64, 1560, 80, 920


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def ramp(t, a, d):
    return ease((t - a) / d)


def pop(t, t0, d=0.35):
    x = min(max((t - t0) / d, 0.0), 1.0)
    return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2 if x < 1 else 1.0


def norm(s):
    return re.sub(r"[^a-z0-9']", "", s.lower().replace("’", "'"))


def caption_words(tl):
    """Attach to every caption the spoken time of each of its words."""
    allw = [(sc["start"] + w["t"], sc["start"] + w["e"], w["w"]) for sc in tl["scenes"] for w in sc["words"]]
    caps = []
    for cp in tl["caps"]:
        toks = cp["text"].split()
        ws = [w for w in allw if cp["t"] - 0.03 <= w[0] <= cp["end"] + 0.03]
        times, j = [], 0
        for tok in toks:
            # match the token to the next spoken word with the same start; fall back to even spacing
            k = j
            while k < len(ws) and not norm(ws[k][2]).startswith(norm(tok)[:3] or "x"):
                k += 1
            if k < len(ws):
                times.append((ws[k][0], ws[k][1])); j = k + 1
            else:
                times.append(None)
        for i, tm in enumerate(times):      # fill gaps
            if tm is None:
                a = cp["t"] + (cp["end"] - cp["t"]) * i / len(toks)
                times[i] = (a, a + (cp["end"] - cp["t"]) / len(toks))
        caps.append(dict(t=cp["t"], end=cp["end"], toks=toks, times=times))
    return caps


def layout(c, toks):
    """Wrap tokens into lines: returns [(line_tokens[(idx, x, w)], line_width)]."""
    sp = S.text_width(c, "a b", CAP_SIZE) - S.text_width(c, "ab", CAP_SIZE)
    lines, cur, x = [], [], 0.0
    for i, tok in enumerate(toks):
        w = S.text_width(c, tok, CAP_SIZE)
        if cur and x + w > CAP_MAXW:
            lines.append((cur, x - sp)); cur, x = [], 0.0
        cur.append((i, x, w)); x += w + sp
    lines.append((cur, x - sp))
    return lines


def draw_caption(c, caps, t):
    cp = next((k for k in caps if k["t"] - 0.08 <= t < k["end"] + 0.35), None)
    if not cp:
        return
    a = ramp(t, cp["t"] - 0.08, 0.12) * (1 - ramp(t, cp["end"] + 0.2, 0.15))
    lines = layout(c, cp["toks"])
    y0 = CAP_Y - (len(lines) - 1) * CAP_LH / 2
    c.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(CAP_SIZE)
    for li, (items, lw) in enumerate(lines):
        x0, y = W / 2 - lw / 2, y0 + li * CAP_LH
        text = " ".join(cp["toks"][i] for i, _, _ in items)
        # outline + white body
        c.move_to(x0, y); c.text_path(text)
        c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_width(11); c.set_source_rgba(0.05, 0.04, 0.05, 0.95 * a)
        c.stroke_preserve(); c.set_source_rgba(1, 1, 1, a); c.fill()
        # yellow fill inside the letters up to the spoken position
        fill_x = x0
        for i, x, w in items:
            ws, we = cp["times"][i]
            if t >= we:
                fill_x = x0 + x + w + 30
            elif t > ws:
                fill_x = x0 + x + w * (t - ws) / max(we - ws, 0.05)
                break
            else:
                break
        if fill_x > x0:
            c.save(); c.rectangle(x0 - 5, y - CAP_SIZE * 1.1, fill_x - x0 + 5, CAP_SIZE * 1.6); c.clip()
            c.move_to(x0, y); c.text_path(text); c.set_source_rgba(*YELLOW, a); c.fill()
            c.restore()


def overlays_ep1(c, t, sc):
    s = {x["id"]: x for x in sc}
    if t < s["rule"]["start"]:
        a = pop(t, 0.05, 0.4)
        c.save(); c.translate(W / 2, 330); c.scale(a, a); c.translate(-W / 2, -330)
        S.text(c, "30 YEARS", W / 2, 300, 150, col=RED, outline=16, outline_col=CREAM)
        S.text(c, "ONE LOCKED DRAWER", W / 2, 400, 70, col=INK, outline=12, outline_col=CREAM)
        c.restore()
    for k in ("rule", "silent"):
        a0, T = s[k]["start"], s[k]["T"]
        if a0 <= t < a0 + T:
            S.text(c, "years ago...", W / 2, 260, 80, font="Caveat", col=(1, 0.97, 0.9), alpha=ramp(t, a0 + 0.1, 0.5),
                   outline=10, outline_col=(0.15, 0.1, 0.06))
    a0 = s["rule"]["start"]
    if a0 + 0.5 <= t < a0 + 3.2:
        p = pop(t, a0 + 0.5, 0.3) * (1 - ramp(t, a0 + 2.8, 0.4))
        c.save(); c.translate(300, 560); c.rotate(-0.08); c.scale(p, p)
        S.text(c, "DON'T TOUCH!", 0, 0, 92, col=RED, outline=14, outline_col=CREAM)
        c.restore()
    a0 = s["outro"]["start"]
    if t >= a0:
        S.text(c, "Tell the people you love,", W / 2, 1320, 96, font="Caveat", col=(1, 0.98, 0.94), alpha=ramp(t, a0 + 0.2, 0.6),
               outline=12, outline_col=(0.12, 0.08, 0.06))
        S.text(c, "before it's too late.", W / 2, 1430, 96, font="Caveat", col=(1, 0.42, 0.38), alpha=ramp(t, a0 + 0.9, 0.6),
               outline=12, outline_col=(0.12, 0.08, 0.06))


def overlays_ep2(c, t, sc):
    s = {x["id"]: x for x in sc}
    if t < s["coffees"]["start"]:
        a = pop(t, 0.05, 0.4)
        c.save(); c.translate(W / 2, 250); c.scale(a, a); c.translate(-W / 2, -250)
        S.text(c, "3:10 PM", W / 2, 195, 140, col=RED, outline=16, outline_col=CREAM)
        S.text(c, "TWO COFFEES. ONE MAN.", W / 2, 282, 62, col=INK, outline=12, outline_col=CREAM)
        c.restore()
    a0, T = s["end"]["start"], s["end"]["T"]
    a = ramp(t, a0 + T - 2.6, 0.7)
    if a > 0:
        S.text(c, "Some tables are", W / 2, 200, 96, font="Caveat", col=(1, 0.98, 0.94), alpha=a, outline=12,
               outline_col=(0.12, 0.08, 0.06))
        S.text(c, "never really empty.", W / 2, 300, 96, font="Caveat", col=(1, 0.42, 0.38),
               alpha=ramp(t, a0 + T - 2.0, 0.7), outline=12, outline_col=(0.12, 0.08, 0.06))


def overlays_generic(c, t, sc, tl):
    """Hook title (big red line + small line) over the first scene, closing two lines over the last 2.6 s."""
    hk, ou = tl.get("hook", ["", ""]), tl.get("outro", ["", ""])
    if t < sc[0]["start"] + sc[0]["T"] and hk[0]:
        a = pop(t, 0.05, 0.4) * (1 - ramp(t, sc[0]["T"] - 0.35, 0.3))
        if a > 0.01:
            c.save(); c.translate(W / 2, 250); c.scale(a, a); c.translate(-W / 2, -250)
            S.text(c, hk[0], W / 2, 195, min(120, int(980 / (0.62 * max(1, len(hk[0]))))), col=RED, outline=16, outline_col=CREAM)
            S.text(c, hk[1], W / 2, 282, 58, col=INK, outline=12, outline_col=CREAM)
            c.restore()
    end = tl["total"]
    a = ramp(t, end - 2.8, 0.7)
    if a > 0 and ou[0]:
        S.text(c, ou[0], W / 2, 200, 92, font="Caveat", col=(1, 0.98, 0.94), alpha=a, outline=12, outline_col=(0.12, 0.08, 0.06))
        S.text(c, ou[1], W / 2, 300, 92, font="Caveat", col=(1, 0.42, 0.38), alpha=ramp(t, end - 2.2, 0.7), outline=12,
               outline_col=(0.12, 0.08, 0.06))


def main(ep):
    tl = json.load(open(os.path.join(ROOT, "out", "formats", "cine", f"{ep}_timeline.json")))
    cfg = EPS.get(ep) or dict(audio=f"out/{tl['slug']}/audio.wav", out=f"{ep}_{tl['slug']}_pixar3d.mp4")
    caps = caption_words(tl)
    n_src = int(round(tl["total"] * FPS))
    total = max(tl["total"] + cfg.get("extra", 0), 62.0)      # every video runs at least 62 s
    n = int(round(total * FPS))
    frames = os.path.join(OUT, f"{ep}_frames")
    out = os.path.join(OUT, cfg["out"])
    over = {"ep1": overlays_ep1, "ep2": overlays_ep2}.get(ep) or (lambda c, t, sc: overlays_generic(c, t, sc, tl))
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", os.path.join(ROOT, cfg["audio"]), "-map", "0:v", "-map", "1:a", "-af", "apad",
           "-t", f"{n / FPS:.3f}", "-c:v", "libx264",
           "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart", out]
    only = [float(x) for x in sys.argv[2:]]
    proc = None if only else subprocess.Popen(cmd, stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)
    for f in range(n):
        t = f / FPS
        if only and not any(abs(t - o) < 0.5 / FPS for o in only):
            continue
        p = os.path.join(frames, f"f{min(f, n_src - 1):04d}.png")
        img = cairo.ImageSurface.create_from_png(p)
        c.set_source_surface(img, 0, 0); c.paint()
        c.save(); over(c, t, tl["scenes"]); c.restore()
        c.save(); draw_caption(c, caps, t); c.restore()
        surf.flush()
        if only:
            surf.write_to_png(os.path.join(OUT, f"{ep}_check_{t:.2f}.png"))
        else:
            proc.stdin.write(bytes(surf.get_data()))
    if proc:
        proc.stdin.close(); proc.wait()
        print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1])
