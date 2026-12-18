"""Tiny blocky 3D renderer: boxes and quads, painter's algorithm, flat plastic shading.

Everything is drawn with PIL polygons at 1.5x and downscaled for anti-aliasing.
y is up. A character faces its local +z.
"""
import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

SS = 1.5  # supersampling


def rot_x(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def rot_y(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rot_z(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


I3 = np.eye(3)

# face name -> (normal, corners as bl, br, tr, tl when looking at that face from outside)
FACES = {
    "+z": ((0, 0, 1), [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]),
    "-z": ((0, 0, -1), [(1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1)]),
    "+x": ((1, 0, 0), [(1, -1, 1), (1, -1, -1), (1, 1, -1), (1, 1, 1)]),
    "-x": ((-1, 0, 0), [(-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)]),
    "+y": ((0, 1, 0), [(-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, -1)]),
    "-y": ((0, -1, 0), [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)]),
}
FACE_N = {k: np.array(v[0], float) for k, v in FACES.items()}
FACE_C = {k: np.array(v[1], float) * 0.5 for k, v in FACES.items()}


class Box:
    __slots__ = ("c", "s", "R", "color", "tex", "emissive", "outline", "skip", "layer")

    def __init__(self, c, s, color, R=None, tex=None, emissive=False, outline=True, skip=(), layer=2):
        self.c = np.asarray(c, float)
        self.s = np.asarray(s, float)
        self.R = I3 if R is None else R
        self.color = color
        self.tex = tex or {}          # face -> RGBA image
        self.emissive = emissive
        self.outline = outline
        self.skip = skip              # faces never drawn
        self.layer = layer            # 1 = backdrop (walls), drawn before objects


class Quad:
    """A single-sided flat quad. corners: bl, br, tr, tl (world). Visible from its front."""
    __slots__ = ("p", "color", "tex", "emissive", "layer", "two_sided", "bias")

    def __init__(self, p, color=(255, 255, 255), tex=None, emissive=False, layer=2, two_sided=False, bias=0.0):
        self.p = np.asarray(p, float)
        self.color = color
        self.tex = tex
        self.emissive = emissive
        self.layer = layer
        self.two_sided = two_sided
        self.bias = bias              # drawn as if this much nearer (decals)


class Scene:
    def __init__(self):
        self.boxes, self.quads, self.shadows = [], [], []
        self.ambient = np.array([0.55, 0.55, 0.6])
        self.sun_dir = np.array([0.3, 0.8, 0.5])
        self.sun_col = np.array([0.55, 0.5, 0.45])
        self.lights = []              # (pos, rgb 0..1, radius)
        self.fog = None               # (rgb 0..255, start, end)
        self.sky = [(0, (120, 170, 230)), (1, (210, 230, 250))]   # stops top->bottom
        self.ground_color = (90, 90, 90)
        self.stars = 0
        self.glows = []               # (world pos, radius px at 1080 width, rgb, strength)
        self.sun_disc = None          # (world pos, size px, rgb)
        self.clouds = []              # screen-space (x frac, y frac, w frac, h frac, rgb)
        self.horizon_frac = None

    def add(self, *items):
        for it in items:
            if isinstance(it, (list, tuple)):
                self.add(*it)
            elif isinstance(it, Box):
                self.boxes.append(it)
            elif isinstance(it, Quad):
                self.quads.append(it)
        return self

    def shadow(self, x, z, rx, rz, strength=0.55):
        self.shadows.append((x, z, rx, rz, strength))


class Camera:
    def __init__(self, pos, target, fov=40.0):
        self.pos = np.asarray(pos, float)
        self.target = np.asarray(target, float)
        self.fov = fov


# ------------------------------------------------------------------ helpers
@lru_cache(maxsize=16)
def _sky(stops, w, h, stars, seed=7):
    ys = np.linspace(0, 1, h)[:, None]
    pos = [s[0] for s in stops]
    cols = np.array([s[1] for s in stops], float)
    img = np.zeros((h, 1, 3))
    for ch in range(3):
        img[:, 0, ch] = np.interp(ys[:, 0], pos, cols[:, ch])
    img = np.repeat(img, w, axis=1)
    if stars:
        rng = np.random.default_rng(seed)
        for _ in range(stars):
            x, y = rng.integers(0, w), rng.integers(0, int(h * 0.55))
            r = int(rng.choice([1, 1, 2, 2, 3]) * SS)
            b = rng.uniform(150, 255)
            img[y:y + r, x:x + r] = b
    return Image.fromarray(img.clip(0, 255).astype(np.uint8))


@lru_cache(maxsize=8)
def _glow_sprite(r, rgb, strength):
    n = int(r * 2)
    y, x = np.mgrid[0:n, 0:n] - r
    d = np.sqrt(x * x + y * y) / r
    a = np.clip(1 - d, 0, 1) ** 2.2 * strength
    img = np.stack([a * c for c in rgb], -1)
    return Image.fromarray(img.clip(0, 255).astype(np.uint8))


def _coeffs(dst, src):
    m = []
    for (x, y), (u, v) in zip(dst, src):
        m.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        m.append([0, 0, 0, x, y, 1, -v * x, -v * y])
    return np.linalg.solve(np.array(m, float), np.array(src, float).reshape(8))


def _shade(scene, base, n, p, depth, emissive):
    b = np.array(base[:3], float)
    if emissive:
        col = b
    else:
        L = scene.sun_dir / np.linalg.norm(scene.sun_dir)
        light = scene.ambient + scene.sun_col * max(0.0, float(n @ L))
        # soft "sky" fill from above, keeps tops lighter
        light = light + 0.08 * max(0.0, n[1])
        for lp, lc, rad in scene.lights:
            d = lp - p
            dist = float(np.linalg.norm(d)) + 1e-6
            lam = 0.35 + 0.65 * max(0.0, float(n @ d) / dist)
            light = light + np.asarray(lc) * lam / (1 + (dist / rad) ** 2)
        col = b * light
    if scene.fog:
        fc, fs, fe = scene.fog
        f = min(max((depth - fs) / (fe - fs), 0), 1) * 0.85
        col = col * (1 - f) + np.array(fc, float) * f
    return tuple(int(v) for v in np.clip(col, 0, 255))


# ------------------------------------------------------------------- render
def render(scene, cam, W=1080, H=1920):
    w, h = int(W * SS), int(H * SS)
    stops = tuple((float(a), tuple(b)) for a, b in scene.sky)
    img = _sky(stops, w, h, scene.stars).copy()
    draw = ImageDraw.Draw(img)

    f = cam.target - cam.pos
    f = f / np.linalg.norm(f)
    r = np.cross(f, [0, 1, 0]); r = r / np.linalg.norm(r)
    u = np.cross(r, f)
    focal = (h / 2) / math.tan(math.radians(cam.fov) / 2)
    M = np.stack([r, u, f])

    def proj(P):
        d = (np.atleast_2d(P) - cam.pos) @ M.T
        z = d[:, 2]
        zs = np.maximum(z, 1e-3)
        return np.stack([w / 2 + d[:, 0] / zs * focal, h / 2 - d[:, 1] / zs * focal], 1), z

    # clouds (screen space) and sun disc
    for (cx, cy, cw, ch, col) in scene.clouds:
        draw.rectangle([cx * w, cy * h, (cx + cw) * w, (cy + ch) * h], fill=col)
    if scene.sun_disc:
        sp, z = proj(scene.sun_disc[0])
        if z[0] > 0:
            s = scene.sun_disc[1] * SS
            x, y = sp[0]
            draw.rectangle([x - s, y - s, x + s, y + s], fill=scene.sun_disc[2])

    items = []  # (layer, -depth, kind, payload)
    NEAR = 0.4

    for b in scene.boxes:
        for name, n0 in FACE_N.items():
            if name in b.skip:
                continue
            n = b.R @ n0
            corners = b.c + (b.R @ (FACE_C[name] * b.s).T).T
            cen = corners.mean(0)
            if float(n @ (cam.pos - cen)) <= 1e-6:
                continue
            pts, z = proj(corners)
            if (z < NEAR).any():
                continue
            depth = float(np.linalg.norm(cen - cam.pos))
            col = _shade(scene, b.color, n, cen, depth, b.emissive)
            items.append((b.layer, -depth, "poly", (pts, col, b.outline)))
            tex = b.tex.get(name)
            if tex is not None:
                tcol = _shade(scene, (255, 255, 255), n, cen, depth, b.emissive)
                items.append((b.layer, -depth + 1e-4, "tex", (pts, tex, tcol)))

    for q in scene.quads:
        cen = q.p.mean(0)
        n = np.cross(q.p[1] - q.p[0], q.p[3] - q.p[0])
        n = n / (np.linalg.norm(n) + 1e-9)
        facing = float(n @ (cam.pos - cen))
        pts_order = q.p
        if facing <= 0:
            if not q.two_sided:
                continue
            n = -n
        pts, z = proj(pts_order)
        if (z < NEAR).any():
            continue
        depth = float(np.linalg.norm(cen - cam.pos))
        if q.tex is not None:
            tcol = _shade(scene, (255, 255, 255), n, cen, depth, q.emissive)
            items.append((q.layer, -(depth - q.bias), "tex", (pts, q.tex, tcol)))
        else:
            col = _shade(scene, q.color, n, cen, depth, q.emissive)
            items.append((q.layer, -(depth - q.bias), "poly", (pts, col, q.layer >= 2)))

    items.sort(key=lambda it: (it[0], it[1]))
    shadows_done = False
    for layer, _, kind, pay in items:
        if layer >= 1 and not shadows_done:
            _draw_shadows(img, scene, proj, w, h)
            draw = ImageDraw.Draw(img)
            shadows_done = True
        if kind == "poly":
            pts, col, outline = pay
            xy = [tuple(p) for p in pts]
            if outline:
                oc = tuple(int(c * 0.78) for c in col)
                draw.polygon(xy, fill=col, outline=oc, width=max(1, int(1.6 * SS)))
            else:
                draw.polygon(xy, fill=col)
        else:
            pts, tex, tcol = pay
            _draw_tex(img, pts, tex, tcol, w, h)
    if not shadows_done:
        _draw_shadows(img, scene, proj, w, h)

    # glows (additive)
    for gp, gr, grgb, gs in scene.glows:
        sp, z = proj(gp)
        if z[0] <= 0:
            continue
        rr = int(gr * SS * 1.0 / max(z[0] / 10, 0.6))
        spr = _glow_sprite(max(rr, 8), tuple(grgb), gs)
        x0, y0 = int(sp[0][0] - spr.width / 2), int(sp[0][1] - spr.height / 2)
        bx = (max(x0, 0), max(y0, 0), min(x0 + spr.width, w), min(y0 + spr.height, h))
        if bx[2] <= bx[0] or bx[3] <= bx[1]:
            continue
        reg = img.crop(bx)
        sp_c = spr.crop((bx[0] - x0, bx[1] - y0, bx[2] - x0, bx[3] - y0))
        img.paste(ImageChops.add(reg, sp_c), bx[:2])

    return img.resize((W, H), Image.LANCZOS)


def _draw_shadows(img, scene, proj, w, h):
    if not scene.shadows:
        return
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    for x, z, rx, rz, s in scene.shadows:
        ang = np.linspace(0, 2 * np.pi, 20, endpoint=False)
        P = np.stack([x + rx * np.cos(ang), np.full_like(ang, 0.02), z + rz * np.sin(ang)], 1)
        pts, zz = proj(P)
        if (zz < 0.4).any():
            continue
        d.polygon([tuple(p) for p in pts], fill=int(255 * s))
    mask = mask.filter(ImageFilter.BoxBlur(int(6 * SS)))
    img.paste((18, 16, 28), (0, 0), mask)


def _draw_tex(img, pts, tex, tcol, w, h):
    x0, y0 = np.floor(pts.min(0)).astype(int)
    x1, y1 = np.ceil(pts.max(0)).astype(int)
    if x1 < 0 or y1 < 0 or x0 > w or y0 > h or x1 - x0 < 2 or y1 - y0 < 2 or x1 - x0 > w * 2:
        return
    tw, th = tex.size
    src = [(0, th), (tw, th), (tw, 0), (0, 0)]
    dst = [(p[0] - x0, p[1] - y0) for p in pts]
    try:
        co = _coeffs(dst, src)
    except np.linalg.LinAlgError:
        return
    t = tex
    if tcol != (255, 255, 255):
        a = np.asarray(tex).astype(np.float32)
        a[..., :3] *= np.array(tcol, np.float32) / 255.0
        t = Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")
    warped = t.transform((int(x1 - x0), int(y1 - y0)), Image.PERSPECTIVE, tuple(co), Image.BILINEAR)
    img.paste(warped, (int(x0), int(y0)), warped)
