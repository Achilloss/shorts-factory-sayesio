"""Hand-drawn stick-figure toolkit (pycairo).

Every stroke "boils": its points jitter slightly and re-randomise every few frames, which
gives the classic hand-animated look. Call set_boil(frame) once per frame.
"""
import math, random
import cairo
import numpy as np

W, H = 1080, 1920
INK = (0.12, 0.11, 0.10)
PAPER = (0.957, 0.925, 0.867)
GOLD = (0.93, 0.70, 0.20)
WOOD = (0.62, 0.42, 0.25)
WOOD_D = (0.45, 0.29, 0.16)
RED = (0.86, 0.25, 0.22)
BLUE_INK = (0.13, 0.25, 0.55)

_BOIL = 0


def set_boil(frame, every=4):
    global _BOIL
    _BOIL = frame // every


def _rng(key):
    return random.Random(hash((key, _BOIL)) & 0xFFFFFFFF)


# ------------------------------------------------------------------ strokes
def wline(c, pts, w=7, col=INK, amp=1.6, key=0, close=False, fill=None, alpha=1.0):
    """Wobbly polyline through pts. With fill, the closed shape is filled first."""
    r = _rng((key, len(pts), round(pts[0][0]), round(pts[0][1])))
    seq = list(pts) + ([pts[0]] if close else [])
    out = []
    for (x0, y0), (x1, y1) in zip(seq, seq[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(L / 38))
        nx, ny = (-(y1 - y0) / L, (x1 - x0) / L) if L else (0, 0)
        for k in range(n):
            f = k / n
            j = r.uniform(-amp, amp) if (k or out) else r.uniform(-amp, amp) * 0.5
            out.append((x0 + (x1 - x0) * f + nx * j, y0 + (y1 - y0) * f + ny * j))
    out.append((seq[-1][0] + r.uniform(-amp, amp) * 0.5, seq[-1][1] + r.uniform(-amp, amp) * 0.5))
    c.new_path()
    c.move_to(*out[0])
    for p in out[1:]:
        c.line_to(*p)
    if close:
        c.close_path()
    _paint(c, fill, col, w, alpha)


def wcircle(c, x, y, r, w=7, col=INK, fill=None, key=0, amp=1.4, alpha=1.0, a0=0, a1=2 * math.pi):
    rr = _rng((key, round(x), round(y), round(r)))
    n = max(14, int(r / 4))
    full = abs(a1 - a0) >= 2 * math.pi - 1e-6
    pts = []
    for i in range(n + (0 if full else 1)):
        a = a0 + (a1 - a0) * i / n
        d = r + rr.uniform(-amp, amp)
        pts.append((x + d * math.cos(a), y + d * math.sin(a)))
    c.new_path()
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    if full:
        c.close_path()
    _paint(c, fill, col, w, alpha)


def wrect(c, x, y, rw, rh, **kw):
    wline(c, [(x, y), (x + rw, y), (x + rw, y + rh), (x, y + rh)], close=True, **kw)


def text(c, s, x, y, size, font="Inter", bold=True, col=INK, align="center", alpha=1.0,
         outline=0, outline_col=(1, 1, 1), slant=False):
    c.select_font_face(font, cairo.FONT_SLANT_ITALIC if slant else cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    ext = c.text_extents(s)
    if align == "center":
        x0 = x - ext.x_advance / 2
    elif align == "right":
        x0 = x - ext.x_advance
    else:
        x0 = x
    c.move_to(x0, y)
    c.text_path(s)
    if outline:
        c.set_source_rgba(*outline_col, alpha)
        c.set_line_width(outline)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.stroke_preserve()
    c.set_source_rgba(*col, alpha)
    c.fill()
    return ext.x_advance


def text_width(c, s, size, font="Inter", bold=True):
    c.select_font_face(font, cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    return c.text_extents(s).x_advance


# ------------------------------------------------------------------ visual styles
STYLE = "sketch"
STYLES = ("sketch", "chalk", "neon", "silhouette", "watercolor", "comic")
SIL = (0.07, 0.04, 0.09)


def set_style(name):
    global STYLE
    STYLE = name


def _lum(col):
    return 0.3 * col[0] + 0.59 * col[1] + 0.11 * col[2]


def _sat(col, k, bright=1.0):
    l = _lum(col)
    return tuple(min(max((l + (x - l) * k) * bright, 0), 1) for x in col[:3])


def _neon(col):
    if _lum(col) < 0.3:
        return (0.3, 0.95, 1.0)
    m = max(col[:3]) or 1
    return _sat(tuple(x / m for x in col[:3]), 1.8)


def style_fill(fill):
    r, g, b = fill[:3]
    a = fill[3] if len(fill) > 3 else 1.0
    if STYLE == "chalk":
        return (*_sat((r, g, b), 0.6, 1.05), a * 0.4)
    if STYLE == "neon":
        return (*_neon((r, g, b)), a * 0.13)
    if STYLE == "silhouette":
        return (*SIL, a)
    if STYLE == "watercolor":
        return (*_sat((r, g, b), 1.15), a * 0.55)
    if STYLE == "comic":
        return (*_sat((r, g, b), 1.4), a)
    return (r, g, b, a)


def style_stroke(col, w):
    """[(rgb, alpha multiplier, width), ...] drawn in order."""
    dark = _lum(col) < 0.35
    if STYLE == "chalk":
        cc = (0.95, 0.95, 0.9) if dark else _sat(col, 0.7, 1.25)
        return [(cc, 0.18, w * 1.8), (cc, 0.85, w * 0.85)]
    if STYLE == "neon":
        n = _neon(col)
        return [(n, 0.08, w * 4.5), (n, 0.22, w * 2.2), (n, 1.0, w * 0.8), ((1, 1, 1), 0.55, w * 0.3)]
    if STYLE == "silhouette":
        return [(SIL, 1.0, w)]
    if STYLE == "watercolor":
        return [((0.28, 0.2, 0.14) if dark else _sat(col, 1.0, 0.7), 0.7, w * 0.5)]
    if STYLE == "comic":
        k = 1.35 if w >= 6 else 1.0
        return [((0, 0, 0), 1.0, w * k)] if dark else [(_sat(col, 1.4), 1.0, w * 1.1)]
    return [(col, 1.0, w)]


def ink(c, alpha=1.0):
    col, am, _ = style_stroke(INK, 1)[-1]
    c.set_source_rgba(*col, alpha * (1 if STYLE != "chalk" else 0.9))


def _paint(c, fill, col, w, alpha):
    if fill is not None:
        f = style_fill(fill)
        c.set_source_rgba(*f[:3], f[3] * alpha)
        if STYLE == "watercolor":         # pooled pigment at the edges
            c.fill_preserve()
            c.set_source_rgba(*_sat(f[:3], 1.1, 0.8), 0.35 * alpha)
            c.set_line_width(7)
            c.stroke_preserve()
        else:
            c.fill_preserve()
    if w > 0:
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        for col2, am, w2 in style_stroke(col, w):
            c.set_source_rgba(*col2, alpha * am)
            c.set_line_width(w2)
            c.stroke_preserve()
    c.new_path()


def caption_colors():
    """(text, outline) for captions."""
    return {"chalk": ((0.97, 0.97, 0.93), (0.12, 0.17, 0.15)), "neon": ((0.85, 1, 1), (0.05, 0.03, 0.12)),
            "silhouette": ((1, 1, 1), (0.1, 0.05, 0.1)), "comic": ((0, 0, 0), (1, 1, 1))}.get(
        STYLE, (INK, (1, 0.98, 0.94)))


def bg_surface():
    rng = np.random.default_rng(4)
    yy, xx = np.mgrid[0:H, 0:W]
    fy = (yy / H)[..., None]
    if STYLE == "sketch":
        return paper_surface()
    if STYLE == "chalk":
        base = np.array((0.16, 0.23, 0.2)) * np.ones((H, W, 3))
        blot = np.kron(rng.standard_normal((H // 60 + 1, W // 60 + 1)), np.ones((60, 60)))[:H, :W]
        from scipy.ndimage import gaussian_filter
        blot = gaussian_filter(blot, 25)
        base += blot[..., None] * 0.05 + rng.standard_normal((H, W, 1)) * 0.01
    elif STYLE == "neon":
        base = (np.array((0.03, 0.03, 0.09)) * (1 - fy) + np.array((0.09, 0.03, 0.14)) * fy) * np.ones((H, W, 3))
    elif STYLE == "silhouette":
        stops = [(0, (0.3, 0.18, 0.42)), (0.35, (0.85, 0.42, 0.38)), (0.62, (1.0, 0.72, 0.42)), (1.0, (0.55, 0.25, 0.3))]
        base = np.zeros((H, W, 3))
        f = yy / H
        for (a, ca), (b, cb) in zip(stops, stops[1:]):
            m = (f >= a) & (f <= b)
            k = ((f - a) / (b - a))[m][:, None]
            base[m] = np.array(ca) * (1 - k) + np.array(cb) * k
        d = np.sqrt(((xx - W * 0.7) / 260) ** 2 + ((yy - H * 0.6) / 260) ** 2)
        base += (np.clip(1.2 - d, 0, 1) ** 2)[..., None] * np.array((0.2, 0.15, 0.05))
    elif STYLE == "watercolor":
        base = np.array((0.98, 0.965, 0.93)) * np.ones((H, W, 3))
        from scipy.ndimage import gaussian_filter
        for col in ((0.95, 0.8, 0.7), (0.75, 0.85, 0.95), (0.95, 0.9, 0.7)):
            m = gaussian_filter(rng.standard_normal((H // 8, W // 8)), 9)
            m = np.kron(m, np.ones((8, 8)))[:H, :W]
            m = np.clip(m / (np.abs(m).max() + 1e-9) * 2.2, 0, 1)[..., None] * 0.35
            base = base * (1 - m) + np.array(col) * m
        base *= (1 + rng.standard_normal((H, W, 1)) * 0.015)
    else:  # comic
        base = np.array((1.0, 0.96, 0.84)) * np.ones((H, W, 3))
        dots = (((xx % 22) - 11) ** 2 + ((yy % 22) - 11) ** 2) < 9
        base[dots] = (0.97, 0.82, 0.62)
    d = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2)
    base *= (1 - 0.25 * np.clip(d - 0.35, 0, 1) ** 1.4)[..., None]
    return np_to_surface(base)


# ------------------------------------------------------------------ paper
def paper_surface(seed=3):
    rng = np.random.default_rng(seed)
    base = np.array(PAPER)[None, None, :] * np.ones((H, W, 3))
    n = rng.standard_normal((H // 4, W // 4))
    n = np.kron(n, np.ones((4, 4)))[:H, :W]
    fine = rng.standard_normal((H, W)) * 0.012
    base *= (1 + n[..., None] * 0.012 + fine[..., None])
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2)
    base *= (1 - 0.22 * np.clip(d - 0.35, 0, 1) ** 1.4)[..., None]
    return np_to_surface(base)


_KEEP = []


def np_to_surface(rgb):
    a = (np.clip(rgb, 0, 1) * 255).astype(np.uint8)
    h, w = a.shape[:2]
    buf = np.zeros((h, w, 4), np.uint8)
    buf[..., 0], buf[..., 1], buf[..., 2], buf[..., 3] = a[..., 2], a[..., 1], a[..., 0], 255
    surf = cairo.ImageSurface.create_for_data(memoryview(buf).cast("B"), cairo.FORMAT_RGB24, w, h)
    _KEEP.append(buf)
    return surf


# ------------------------------------------------------------------ people
def _dir(a):
    r = math.radians(a)
    return math.sin(r), math.cos(r)


def _pt(p, a, L):
    dx, dy = _dir(a)
    return (p[0] + dx * L, p[1] + dy * L)


POSES = {
    "stand":   dict(la=(-18, -8), ra=(18, 8), ll=(-10, -6), rl=(10, 6)),
    "sad":     dict(la=(-8, -4), ra=(8, 4), ll=(-8, -4), rl=(8, 4)),
    "hold":    dict(la=(-20, 70), ra=(20, -70), ll=(-10, -6), rl=(10, 6)),
    "hold_up": dict(la=(-10, 120), ra=(30, 150), ll=(-10, -6), rl=(10, 6)),
    "reach":   dict(la=(-18, -8), ra=(110, 120), ll=(-10, -6), rl=(10, 6)),
    "reach_up":dict(la=(-18, -8), ra=(140, 150), ll=(-10, -6), rl=(12, 6)),
    "wag":     dict(la=(-15, -5), ra=(60, 165), ll=(-10, -6), rl=(10, 6)),
    "offer":   dict(la=(40, 95), ra=(55, 100), ll=(-10, -6), rl=(10, 6)),
    "hug":     dict(la=(-30, 70), ra=(30, -70), ll=(-10, -6), rl=(10, 6)),
}


def person(c, x, y, u, kind="woman", pose="stand", face="neutral", look=0, tilt=0, lean=0,
           sit=None, tears=0.0, t=0.0, key=0, alpha=1.0, mouth_open=0.0, extra=None):
    """Stick person. (x, y) is the hip; u is the torso length in px.
    sit: None | 'chair' | 'floor'.  look: -1 left, 0 front, 1 right."""
    P = dict(POSES[pose]) if isinstance(pose, str) else dict(pose)
    if extra:
        P.update(extra)
    lw = max(4, u * 0.07)
    k = lambda i: (key, kind, i)
    hip = (x, y)
    sh = (x + math.sin(math.radians(lean)) * u, y - math.cos(math.radians(lean)) * u)
    neck = (sh[0] + math.sin(math.radians(lean + tilt)) * u * 0.1, sh[1] - math.cos(math.radians(lean + tilt)) * u * 0.1)
    hr = u * 0.3
    head = (neck[0] + math.sin(math.radians(lean + tilt)) * hr, neck[1] - math.cos(math.radians(lean + tilt)) * hr)

    # legs
    if sit == "chair":
        legs = [((60 * (1 if look >= 0 else -1)) * 1.0, 0), ((75 * (1 if look >= 0 else -1)), 0)]
        P["ll"] = (95 if look >= 0 else -95, 8 if look >= 0 else -8)
        P["rl"] = (85 if look >= 0 else -85, -4 if look >= 0 else 4)
    elif sit == "floor":
        P["ll"] = (100, 85)
        P["rl"] = (75, 60)
    elif sit == "kneel":
        P["ll"] = (-10, 95)
        P["rl"] = (20, 95)
    for side in ("ll", "rl"):
        a1, a2 = P[side]
        knee = _pt(hip, a1, u * 0.62)
        foot = _pt(knee, a2, u * 0.62)
        wline(c, [hip, knee, foot], w=lw, key=k(side), alpha=alpha)
        fdir = 1 if (look > 0 or (look == 0 and side == "rl")) else -1
        if sit != "floor":
            wline(c, [foot, (foot[0] + fdir * u * 0.13, foot[1] + 1)], w=lw, key=k(side + "f"), alpha=alpha)

    if kind == "girl":       # red triangle dress
        top = (sh[0] * 0.75 + hip[0] * 0.25, sh[1] * 0.75 + hip[1] * 0.25)
        wline(c, [top, (hip[0] - u * 0.38, hip[1] + u * 0.22), (hip[0] + u * 0.38, hip[1] + u * 0.22)],
              close=True, w=lw * 0.9, fill=RED, key=k("dress"), alpha=alpha)
    wline(c, [hip, sh, neck], w=lw, key=k("body"), alpha=alpha)
    if kind == "barista":     # brown apron
        wline(c, [(sh[0] - u * 0.13, sh[1] + u * 0.22), (sh[0] + u * 0.13, sh[1] + u * 0.22),
                  (hip[0] + u * 0.22, hip[1] + u * 0.38), (hip[0] - u * 0.22, hip[1] + u * 0.38)],
              close=True, w=lw * 0.7, fill=(0.5, 0.33, 0.2), key=k("apron"), alpha=alpha)
    if kind in ("woman", "barista", "daughter"):       # scarf
        sc = {"woman": (0.88, 0.62, 0.18), "barista": (0.88, 0.62, 0.18), "daughter": (0.2, 0.6, 0.62)}[kind]
        wline(c, [(neck[0] - u * 0.14, neck[1] + u * 0.02), (neck[0] + u * 0.14, neck[1] + u * 0.02),
                  (neck[0] + u * 0.1, neck[1] + u * 0.32), (neck[0] + u * 0.02, neck[1] + u * 0.1)],
              close=True, w=lw * 0.7, fill=sc, key=k("scarf"), alpha=alpha)
    if kind in ("father", "oldman"):      # cardigan vest
        wline(c, [(sh[0] - u * 0.16, sh[1] + u * 0.05), (sh[0] + u * 0.16, sh[1] + u * 0.05),
                  (hip[0] + u * 0.15, hip[1] - u * 0.02), (hip[0] - u * 0.15, hip[1] - u * 0.02)],
              close=True, w=lw * 0.7, fill=(0.55, 0.38, 0.27) if kind == "father" else (0.36, 0.42, 0.55),
              key=k("vest"), alpha=alpha)

    # arms
    shp = (sh[0] + (hip[0] - sh[0]) * 0.08, sh[1] + (hip[1] - sh[1]) * 0.08)
    hands = {}
    for side in ("la", "ra"):
        a1, a2 = P[side]
        el = _pt(shp, a1 + lean, u * 0.5)
        hd = _pt(el, a2 + lean, u * 0.48)
        wline(c, [shp, el, hd], w=lw, key=k(side), alpha=alpha)
        hands[side] = hd

    if kind == "father" and P.get("keychain", True) and extra and extra.get("keychain"):
        kp = (sh[0], sh[1] + u * 0.32)
        wline(c, [(neck[0] - hr * 0.45, neck[1]), kp, (neck[0] + hr * 0.45, neck[1])], w=2.5,
              col=(0.5, 0.4, 0.2), key=k("chain"), alpha=alpha)
        draw_key(c, kp[0], kp[1] + u * 0.08, u * 0.2, rot=90, key=k("nk"), alpha=alpha)

    # head
    hx, hy = head
    if kind == "daughter":               # bob haircut framing the face
        wcircle(c, hx, hy + hr * 0.15, hr * 1.18, w=lw, fill=(0.3, 0.2, 0.15), key=k("bob"), alpha=alpha)
    if kind in ("woman", "girl", "barista"):        # hair behind head
        if kind in ("woman", "barista"):
            px = hx - (hr * 0.95 if look >= 0 else -hr * 0.95)
            wline(c, [(px, hy - hr * 0.2), (px - (hr * 0.5 if look >= 0 else -hr * 0.5), hy + hr * 0.6),
                      (px - (hr * 0.15 if look >= 0 else -hr * 0.15), hy + hr * 1.0)],
                  w=lw * 2.2, key=k("pony"), alpha=alpha)
        else:
            for s in (-1, 1):
                bx = hx + s * hr * 1.05
                wcircle(c, bx + s * hr * 0.25, hy + hr * 0.15, hr * 0.32, w=lw * 0.8, fill=INK, key=k(("pig", s)), alpha=alpha)
    wcircle(c, hx, hy, hr, w=lw, fill=(1, 0.98, 0.95), key=k("head"), alpha=alpha)
    if kind == "daughter":
        wcircle(c, hx, hy, hr, w=lw * 2.4, col=(0.3, 0.2, 0.15), key=k("hairtop"), a0=math.pi * 1.0, a1=math.pi * 2.0, alpha=alpha)
    if kind in ("woman", "girl", "barista"):
        wcircle(c, hx, hy, hr, w=lw * 1.6, key=k("hairtop"), a0=math.pi * 1.05, a1=math.pi * 1.95, alpha=alpha)
    if kind == "oldman":                 # flat cap
        wline(c, [(hx - hr * 1.0, hy - hr * 0.35), (hx - hr * 0.8, hy - hr * 0.95), (hx + hr * 0.2, hy - hr * 1.15),
                  (hx + hr * 0.95, hy - hr * 0.6), (hx + hr * 1.0, hy - hr * 0.35)], close=True, w=lw * 0.8,
              fill=(0.4, 0.33, 0.28), key=k("cap"), alpha=alpha)
        bd = 1 if look >= 0 else -1
        wline(c, [(hx + bd * hr * 0.3, hy - hr * 0.38), (hx + bd * hr * 1.45, hy - hr * 0.3)], w=lw * 1.4,
              key=k("brim"), alpha=alpha)
    if kind == "father":
        wcircle(c, hx, hy, hr, w=lw * 1.4, key=k("hairtop"), a0=math.pi * 1.1, a1=math.pi * 1.9,
                col=(0.45, 0.45, 0.45), alpha=alpha)
    _face(c, hx, hy, hr, face, look, kind, t, tears, lw, k, alpha, mouth_open)
    return dict(head=head, hands=hands, neck=neck, sh=sh, hr=hr)


def _face(c, hx, hy, hr, face, look, kind, t, tears, lw, k, alpha, mouth_open):
    ox = look * hr * 0.32
    ex = hr * 0.36
    ey = hy - hr * 0.08
    blink = (t % 3.7) < 0.12
    for s in (-1, 1):
        cx = hx + ox + s * ex
        if face in ("closed", "cry") or blink:
            wline(c, [(cx - hr * 0.12, ey + 2), (cx + hr * 0.12, ey + 2)], w=lw * 0.7, key=k(("eye", s)), alpha=alpha)
        else:
            ink(c, alpha)
            c.arc(cx, ey, hr * 0.085, 0, 2 * math.pi)
            c.fill()
        if face in ("sad", "cry"):           # worried brows: inner ends raised
            wline(c, [(cx - s * hr * 0.16, ey - hr * 0.34), (cx + s * hr * 0.14, ey - hr * 0.24)],
                  w=lw * 0.55, key=k(("brow", s)), alpha=alpha)
        if face == "stern":
            wline(c, [(cx - s * hr * 0.14, ey - hr * 0.18), (cx + s * hr * 0.16, ey - hr * 0.32)],
                  w=lw * 0.6, key=k(("brow", s)), alpha=alpha)
    if kind in ("father", "oldman"):           # glasses + moustache
        for s in (-1, 1):
            wcircle(c, hx + ox + s * ex, ey, hr * 0.2, w=lw * 0.45, key=k(("gl", s)), alpha=alpha)
        wline(c, [(hx + ox - hr * 0.16, ey), (hx + ox + hr * 0.16, ey)], w=lw * 0.4, key=k("glb"), alpha=alpha)
        my = hy + hr * 0.3
        wline(c, [(hx + ox - hr * 0.3, my + 3), (hx + ox, my - 3), (hx + ox + hr * 0.3, my + 3)],
              w=lw * 1.3, col=(0.35, 0.33, 0.32), key=k("mst"), alpha=alpha)
    my = hy + hr * 0.48
    mx = hx + ox
    if mouth_open > 0.05:
        ink(c, alpha)
        c.save(); c.translate(mx, my); c.scale(hr * 0.16, hr * 0.12 * (0.4 + mouth_open)); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    elif face in ("smile",):
        wcircle(c, mx, my - hr * 0.2, hr * 0.28, w=lw * 0.7, key=k("m"), a0=0.2 * math.pi, a1=0.8 * math.pi, alpha=alpha)
    elif face in ("sad", "cry", "stern"):
        wcircle(c, mx, my + hr * 0.12, hr * 0.22, w=lw * 0.7, key=k("m"), a0=1.2 * math.pi, a1=1.8 * math.pi, alpha=alpha)
    elif face == "surprise":
        wcircle(c, mx, my, hr * 0.1, w=lw * 0.7, key=k("m"), alpha=alpha)
    elif face == "softsmile":
        wcircle(c, mx, my - hr * 0.12, hr * 0.18, w=lw * 0.65, key=k("m"), a0=0.25 * math.pi, a1=0.75 * math.pi, alpha=alpha)
    else:
        wline(c, [(mx - hr * 0.14, my), (mx + hr * 0.14, my)], w=lw * 0.7, key=k("m"), alpha=alpha)
    if tears > 0:
        for s in (-1, 1):
            ph = (t * 0.9 + (0.5 if s > 0 else 0)) % 1.0
            tx = hx + ox + s * ex
            ty = ey + hr * 0.15 + ph * hr * 0.9
            a = alpha * tears * (1 - ph) ** 0.5
            c.set_source_rgba(0.35, 0.6, 0.9, a)
            c.move_to(tx, ty - 7); c.curve_to(tx + 6, ty + 2, tx + 5, ty + 8, tx, ty + 8)
            c.curve_to(tx - 5, ty + 8, tx - 6, ty + 2, tx, ty - 7); c.fill()


# ------------------------------------------------------------------ props
def draw_key(c, x, y, s, rot=0, key=0, alpha=1.0, shine=0.0):
    c.save(); c.translate(x, y); c.rotate(math.radians(rot))
    if shine > 0:
        g = cairo.RadialGradient(0, 0, 0, 0, 0, s * 1.8)
        g.add_color_stop_rgba(0, 1, 0.9, 0.5, 0.55 * shine * alpha)
        g.add_color_stop_rgba(1, 1, 0.9, 0.5, 0)
        c.set_source(g); c.arc(0, 0, s * 1.8, 0, 2 * math.pi); c.fill()
    lw = max(2.5, s * 0.09)
    wcircle(c, -s * 0.55, 0, s * 0.3, w=lw, fill=GOLD, key=(key, "bow"), amp=0.8, alpha=alpha)
    c.set_source_rgba(*PAPER, alpha); c.arc(-s * 0.55, 0, s * 0.11, 0, 2 * math.pi); c.fill()
    wline(c, [(-s * 0.25, 0), (s * 0.7, 0)], w=lw * 1.8, col=INK, key=(key, "sh"), amp=0.6, alpha=alpha)
    wline(c, [(-s * 0.25, 0), (s * 0.7, 0)], w=lw * 0.8, col=GOLD, key=(key, "sh2"), amp=0.3, alpha=alpha)
    wline(c, [(s * 0.45, 0), (s * 0.45, s * 0.22), (s * 0.6, s * 0.22), (s * 0.6, 0)], w=lw, key=(key, "t"), amp=0.6,
          fill=GOLD, alpha=alpha)
    c.restore()


def padlock(c, x, y, s, open_=0.0, key=0, alpha=1.0):
    lw = max(3, s * 0.1)
    lift = open_ * s * 0.35
    wcircle(c, x, y - s * 0.45 - lift, s * 0.32, w=lw * 1.3, col=(0.4, 0.4, 0.42), a0=math.pi, a1=2 * math.pi,
            key=(key, "sh"), amp=0.6, alpha=alpha)
    wline(c, [(x - s * 0.32, y - s * 0.45 - lift), (x - s * 0.32, y - s * 0.3 - lift * (1 - open_))], w=lw * 1.3,
          col=(0.4, 0.4, 0.42), key=(key, "l"), alpha=alpha)
    wline(c, [(x + s * 0.32, y - s * 0.45 - lift), (x + s * 0.32, y - s * 0.3)], w=lw * 1.3,
          col=(0.4, 0.4, 0.42), key=(key, "r"), alpha=alpha)
    wrect(c, x - s * 0.45, y - s * 0.32, s * 0.9, s * 0.7, w=lw, fill=GOLD, key=(key, "b"), alpha=alpha)
    ink(c, alpha); c.arc(x, y, s * 0.08, 0, 2 * math.pi); c.fill()
    wline(c, [(x, y), (x, y + s * 0.18)], w=lw * 0.8, key=(key, "kh"), alpha=alpha)


def dresser(c, x, y, w, h, open_=0.0, lock=1.0, lock_open=0.0, glow=0.0, key=0, alpha=1.0, inner=None):
    """Front view chest of drawers; (x, y) = bottom-centre. Top drawer can slide open.
    inner(c, rect) is called to draw the drawer contents when open."""
    x0, y0 = x - w / 2, y - h
    if glow > 0:
        g = cairo.RadialGradient(x, y0 + h * 0.2, 0, x, y0 + h * 0.2, w * 0.9)
        g.add_color_stop_rgba(0, 1, 0.85, 0.45, 0.5 * glow * alpha)
        g.add_color_stop_rgba(1, 1, 0.85, 0.45, 0)
        c.set_source(g); c.arc(x, y0 + h * 0.2, w * 0.9, 0, 2 * math.pi); c.fill()
    # legs
    for s in (-1, 1):
        wline(c, [(x + s * w * 0.42, y - 4), (x + s * w * 0.42, y + h * 0.07)], w=9, key=(key, "leg", s), alpha=alpha)
    wrect(c, x0, y0, w, h, w=7, fill=WOOD, key=(key, "body"), alpha=alpha)
    wline(c, [(x0 - w * 0.04, y0), (x0 + w * 1.04, y0)], w=10, key=(key, "top"), alpha=alpha)
    dh = h / 3
    for i in (1, 2):
        yy = y0 + dh * i + dh * 0.12
        wrect(c, x0 + w * 0.07, yy, w * 0.86, dh * 0.76, w=5, fill=WOOD_D, key=(key, "d", i), alpha=alpha)
        for s in (-1, 1):
            wcircle(c, x + s * w * 0.22, yy + dh * 0.38, 7, w=4, fill=GOLD, key=(key, "kn", i, s), alpha=alpha)
    # top drawer: opens toward the viewer (moves down & grows), revealing its inside
    yy = y0 + dh * 0.12
    dw, dhh = w * 0.86, dh * 0.76
    if open_ > 0:
        depth = dh * 1.25 * open_
        ix0, iy0 = x - dw / 2, yy
        # inside of drawer (trapezoid seen from above)
        wline(c, [(ix0, iy0), (ix0 + dw, iy0), (ix0 + dw + 14 * open_, iy0 + depth), (ix0 - 14 * open_, iy0 + depth)],
              close=True, w=5, fill=(0.33, 0.21, 0.12), key=(key, "in"), alpha=alpha)
        if inner:
            inner(c, (ix0, iy0, dw, depth))
        grow = 1 + 0.08 * open_
        fw, fh = dw * grow, dhh * grow
        fy = iy0 + depth - fh * 0.15
        wrect(c, x - fw / 2, fy, fw, fh, w=6, fill=WOOD_D, key=(key, "front"), alpha=alpha)
        wcircle(c, x, fy + fh * 0.5, 9, w=4, fill=GOLD, key=(key, "kn0"), alpha=alpha)
    else:
        wrect(c, x - dw / 2, yy, dw, dhh, w=5, fill=WOOD_D, key=(key, "front"), alpha=alpha)
        if lock > 0:
            padlock(c, x, yy + dhh * 0.55, dhh * 0.55, open_=lock_open, key=(key, "lock"), alpha=alpha * lock)
        else:
            wcircle(c, x, yy + dhh * 0.45, 9, w=4, fill=GOLD, key=(key, "kn0"), alpha=alpha)
    return (x0, y0, w, h)


def armchair(c, x, y, s, key=0, alpha=1.0, flip=1):
    col = (0.42, 0.55, 0.45)
    wrect(c, x - s * 0.55, y - s * 1.05, s * 1.1, s * 0.75, w=7, fill=col, key=(key, "back"), alpha=alpha)
    wrect(c, x - s * 0.65, y - s * 0.38, s * 1.3, s * 0.38, w=7, fill=col, key=(key, "seat"), alpha=alpha)
    for sd in (-1, 1):
        wrect(c, x + sd * s * 0.62 - s * 0.13, y - s * 0.6, s * 0.26, s * 0.6, w=7, fill=(0.36, 0.48, 0.39),
              key=(key, "arm", sd), alpha=alpha)
        wline(c, [(x + sd * s * 0.55, y), (x + sd * s * 0.55, y + s * 0.12)], w=8, key=(key, "lg", sd), alpha=alpha)


def newspaper(c, x, y, w, h, rot=0, key=0, alpha=1.0):
    c.save(); c.translate(x, y); c.rotate(math.radians(rot))
    wrect(c, -w / 2, -h / 2, w, h, w=5, fill=(0.96, 0.95, 0.9), key=(key, "p"), alpha=alpha)
    wline(c, [(0, -h / 2), (0, h / 2)], w=3, key=(key, "fold"), alpha=alpha)
    for i in range(6):
        yy = -h / 2 + h * (0.18 + i * 0.13)
        for sd in (-1, 1):
            wline(c, [(sd * w * 0.08, yy), (sd * w * 0.42, yy)], w=3, col=(0.5, 0.5, 0.5), key=(key, "l", i, sd), alpha=alpha)
    c.restore()


def child_drawing(c, x, y, w, h, kind="house", rot=0, key=0, alpha=1.0, back=None, flip=1.0):
    """A child's crayon drawing on paper, centred at (x, y). flip in [-1,1] for a card-turn
    (negative shows the back, where `back` = list of (text, size, colour) lines)."""
    c.save(); c.translate(x, y); c.rotate(math.radians(rot)); c.scale(max(abs(flip), 0.02), 1)
    lw = max(3, w * 0.012)
    wline(c, [(-w / 2 + 6, -h / 2 + 8), (w / 2 + 6, -h / 2 + 8), (w / 2 + 6, h / 2 + 8), (-w / 2 + 6, h / 2 + 8)],
          close=True, w=0, fill=(0, 0, 0, 0.15), key=(key, "sh"), alpha=alpha)
    paper = (0.99, 0.985, 0.96) if flip >= 0 else (0.95, 0.93, 0.87)
    wrect(c, -w / 2, -h / 2, w, h, w=lw, fill=paper, key=(key, "p"), alpha=alpha)
    if flip >= 0:
        _crayon(c, kind, w, h, key, alpha)
    elif back:
        yy = -h / 2 + h * 0.3
        for s, size, col in back:
            text(c, s, 0, yy, size * w / 400, font="Caveat", bold=True, col=col, alpha=alpha)
            yy += size * w / 400 * 1.25
    c.restore()


def _crayon(c, kind, w, h, key, alpha):
    cw = max(4, w * 0.018)
    sun = (w * 0.3, -h * 0.28)
    wcircle(c, sun[0], sun[1], w * 0.09, w=cw, col=(0.98, 0.72, 0.1), fill=(1, 0.85, 0.25), key=(key, "sun"), alpha=alpha)
    for i in range(8):
        a = i * math.pi / 4
        wline(c, [(sun[0] + math.cos(a) * w * 0.12, sun[1] + math.sin(a) * w * 0.12),
                  (sun[0] + math.cos(a) * w * 0.17, sun[1] + math.sin(a) * w * 0.17)], w=cw * 0.8,
              col=(0.98, 0.72, 0.1), key=(key, "ray", i), alpha=alpha)
    wline(c, [(-w * 0.45, h * 0.3), (w * 0.45, h * 0.32)], w=cw * 1.4, col=(0.3, 0.7, 0.3), key=(key, "grass"), alpha=alpha)
    if kind == "house":
        hx, hy = -w * 0.12, h * 0.3
        wrect(c, hx - w * 0.17, hy - h * 0.3, w * 0.34, h * 0.3, w=cw, col=(0.85, 0.3, 0.25), key=(key, "hs"), alpha=alpha)
        wline(c, [(hx - w * 0.21, hy - h * 0.3), (hx, hy - h * 0.52), (hx + w * 0.21, hy - h * 0.3)], w=cw,
              col=(0.6, 0.25, 0.6), key=(key, "roof"), alpha=alpha)
        wrect(c, hx - w * 0.04, hy - h * 0.14, w * 0.08, h * 0.14, w=cw * 0.8, col=(0.4, 0.3, 0.2), key=(key, "door"), alpha=alpha)
    elif kind == "family":
        for (px, sc, col) in ((-w * 0.15, 1.0, (0.2, 0.35, 0.75)), (w * 0.08, 0.65, (0.9, 0.25, 0.3))):
            base = h * 0.3
            hh = h * 0.5 * sc
            wcircle(c, px, base - hh, w * 0.06 * sc, w=cw * 0.8, col=col, key=(key, "fh", px), alpha=alpha)
            wline(c, [(px, base - hh + w * 0.06 * sc), (px, base - hh * 0.35)], w=cw * 0.8, col=col, key=(key, "fb", px), alpha=alpha)
            wline(c, [(px - w * 0.05 * sc, base), (px, base - hh * 0.35), (px + w * 0.05 * sc, base)], w=cw * 0.8, col=col, key=(key, "fl", px), alpha=alpha)
        wline(c, [(-w * 0.15, h * 0.3 - h * 0.32), (w * 0.08, h * 0.3 - h * 0.18)], w=cw * 0.8, col=(0.3, 0.3, 0.3),
              key=(key, "hands"), alpha=alpha)
        heart(c, -w * 0.03, -h * 0.3, w * 0.07, key=(key, "ht"), alpha=alpha)
    elif kind == "flower":
        for i, fx in enumerate((-w * 0.25, -w * 0.05, w * 0.15)):
            wline(c, [(fx, h * 0.3), (fx + 4, -h * 0.02)], w=cw * 0.8, col=(0.3, 0.65, 0.3), key=(key, "st", i), alpha=alpha)
            col = [(0.9, 0.3, 0.5), (0.6, 0.35, 0.85), (0.95, 0.55, 0.2)][i]
            for j in range(5):
                a = j * 2 * math.pi / 5
                wcircle(c, fx + 4 + math.cos(a) * w * 0.045, -h * 0.05 + math.sin(a) * w * 0.045, w * 0.035, w=cw * 0.6,
                        col=col, fill=col, key=(key, "pt", i, j), alpha=alpha)
    elif kind == "tree":
        wline(c, [(-w * 0.1, h * 0.3), (-w * 0.1, -h * 0.05)], w=cw * 2.2, col=(0.5, 0.32, 0.18), key=(key, "tr"), alpha=alpha)
        wcircle(c, -w * 0.1, -h * 0.15, w * 0.17, w=cw, col=(0.2, 0.6, 0.3), fill=(0.45, 0.78, 0.45), key=(key, "cr"), alpha=alpha)


def heart(c, x, y, s, col=RED, key=0, alpha=1.0, w=4):
    pts = []
    for i in range(30):
        t = i / 30 * 2 * math.pi
        hx = 16 * math.sin(t) ** 3
        hy = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((x + hx * s / 16, y + hy * s / 16))
    wline(c, pts, close=True, w=w, col=INK, fill=col, key=key, alpha=alpha, amp=0.8)


def bubble(c, x, y, w, h, tail=None, key=0, alpha=1.0):
    """Thought bubble (cloud) centred at (x, y); tail = (tx, ty) point near the thinker."""
    pts = []
    n = 11
    for i in range(n):
        a0 = i / n * 2 * math.pi
        a1 = (i + 1) / n * 2 * math.pi
        for j in range(7):
            a = a0 + (a1 - a0) * j / 6
            bump = math.sin(j / 6 * math.pi) * 0.14
            pts.append((x + math.cos(a) * w / 2 * (1 + bump), y + math.sin(a) * h / 2 * (1 + bump)))
    wline(c, pts, close=True, w=6, fill=(1, 1, 1, 0.95), key=(key, "cloud"), alpha=alpha, amp=1.0)
    if tail:
        tx, ty = tail
        for i, f in enumerate((0.25, 0.55, 0.8)):
            px = x + (tx - x) * (0.55 + f * 0.45)
            py = y + h / 2 * 0.9 + (ty - y - h / 2 * 0.9) * f
            wcircle(c, px, py, 22 * (1 - f * 0.6), w=5, fill=(1, 1, 1), key=(key, "tb", i), alpha=alpha)


def banknote(c, x, y, s, rot=0, key=0, alpha=1.0):
    c.save(); c.translate(x, y); c.rotate(math.radians(rot))
    wrect(c, -s, -s * 0.5, s * 2, s, w=5, fill=(0.6, 0.82, 0.6), key=(key, "b"), alpha=alpha)
    wcircle(c, 0, 0, s * 0.3, w=4, key=(key, "c"), alpha=alpha)
    text(c, "$", 0, s * 0.17, s * 0.5, font="Inter", col=INK, alpha=alpha)
    c.restore()


def ground(c, y, key=0, alpha=1.0, x0=60, x1=W - 60):
    wline(c, [(x0, y), (x1, y + 2)], w=6, key=(key, "ground"), alpha=alpha)
