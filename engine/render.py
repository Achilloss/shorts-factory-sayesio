"""Frame renderer: 1080x1920 vertical video.

Design rules: the photo is the hero. Text lives only in a top band (rank / name / stat)
and a bottom band (captions). Every text element slides + fades in, holds, then fades
away, so the face in the middle of the frame stays clean. Scenes cross-dissolve.
"""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
YELLOW = (255, 210, 40)
WHITE = (255, 255, 255)
FONT = os.path.join(os.path.dirname(__file__), "..", "assets", "Inter-ExtraBold.otf")
XFADE = 0.45            # cross-dissolve between scenes (s)
CAP_BASE = 1530         # caption baseline (above TikTok/Reels bottom UI)
_fonts = {}


def font(sz):
    sz = int(sz)
    if sz not in _fonts:
        _fonts[sz] = ImageFont.truetype(FONT, sz)
    return _fonts[sz]


def ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def ease_in_out(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def envelope(lt, t_in, t_out, fin=0.4, fout=0.55):
    """(alpha, dy) for an element that enters at t_in and leaves at t_out."""
    a_in = ease_out((lt - t_in) / fin)
    a_out = 1 - ease_in_out((lt - t_out) / fout)
    a = max(0.0, min(a_in, a_out))
    dy = (1 - a_in) * 28 - (1 - a_out) * 14           # rise in, drift up on exit
    return a, dy


def fallback_bg(seed):
    rng = np.random.default_rng(seed)
    y = np.linspace(0, 1, 2400)[:, None, None]
    a, b = np.array([10, 24, 48]), np.array([8, 80, 52])
    img = (a * (1 - y) + b * y) * np.ones((1, 1400, 1))
    img += rng.normal(0, 3, img.shape)
    return Image.fromarray(np.clip(img, 0, 255).astype("uint8"))


def _band(levels, y0, y1, peak, top):
    """Pre-computed soft gradient masks at `levels` opacities."""
    ramp = np.linspace(1, 0, y1 - y0) if top else np.linspace(0, 1, y1 - y0)
    ramp = ramp ** 1.6
    out = []
    for k in range(levels + 1):
        m = np.zeros(H)
        m[y0:y1] = ramp * peak * k / levels
        if not top:
            m[y1:] = peak * k / levels
        out.append(Image.fromarray(np.repeat(m.astype("uint8")[:, None], W, 1)))
    return out


class Renderer:
    LEVELS = 16

    def __init__(self, segs, total, chunks, title):
        self.segs, self.total, self.chunks, self.title = segs, total, chunks, title
        for i, c in enumerate(chunks):
            c["tight"] = i + 1 < len(chunks) and chunks[i + 1]["start"] - c["end"] < 0.3
        self.top_masks = _band(self.LEVELS, 0, 620, 175, top=True)
        self.bot_masks = _band(self.LEVELS, 1180, 1920, 165, top=False)
        self.black = Image.new("RGB", (W, H), (0, 0, 0))
        for s in segs:
            if not s["imgs"]:
                s["imgs"] = [dict(im=fallback_bg(s["idx"]), credit="")]
            # header leaves ~1.2 s after the stat lands, photo then breathes alone
            s["hdr_out"] = min(max(s["stat_t"] + 1.6, 2.8), s["dur"] - 0.7)
            if s["kind"] == "outro":
                s["hdr_out"] = 1e9

    # ---------------------------------------------------------- background
    def _bg(self, s, lt):
        n = len(s["imgs"])
        k = min(int(max(lt, 0) / (s["dur"] / n)), n - 1)
        rec = s["imgs"][k]
        im = rec["im"]
        iw, ih = im.size
        prog = lt / s["dur"]
        zin = (s["idx"] % 2 == 0)
        z = (1.04 + 0.10 * prog) if zin else (1.14 - 0.10 * prog)
        z *= 1 + 0.025 * math.exp(-max(lt, 0) / 0.25)       # gentle beat push
        s0 = max(W / iw, H / ih)
        ww, wh = W / (s0 * z), H / (s0 * z)
        drift = (prog - 0.5) * 0.04 * iw * (1 if s["idx"] % 3 else -1)
        cx, cy = 0.5 * iw + drift, 0.42 * ih
        x0 = min(max(cx - ww / 2, 0), iw - ww)
        y0 = min(max(cy - wh / 2, 0), ih - wh)
        return im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + ww, y0 + wh)), rec

    # ------------------------------------------------------------- helpers
    @staticmethod
    def _text(d, xy, txt, sz, color, a, anchor="la", stroke=5):
        if a <= 0.01:
            return
        al = int(255 * a)
        d.text((xy[0], xy[1] + 4), txt, font=font(sz), fill=(0, 0, 0, int(110 * a)), anchor=anchor,
               stroke_width=stroke + 2, stroke_fill=(0, 0, 0, int(70 * a)))
        d.text(xy, txt, font=font(sz), fill=color + (al,), anchor=anchor, stroke_width=stroke,
               stroke_fill=(0, 0, 0, int(200 * a)))

    @staticmethod
    def _fit(txt, sz, maxw):
        while font(sz).getlength(txt) > maxw and sz > 30:
            sz -= 2
        return sz

    # ------------------------------------------------------------ header
    def _header(self, d, s, lt):
        """Returns header visibility (drives the top gradient)."""
        out = s["hdr_out"]
        if s["kind"] == "rank":
            a1, y1 = envelope(lt, 0.05, out)
            a2, y2 = envelope(lt, 0.18, out + 0.06)
            col = YELLOW
            self._text(d, (64, 96 + y1), f"#{s['rank']}", 124, col, a1, stroke=6)
            nm = s["name"].upper()
            self._text(d, (66, 248 + y2), nm, self._fit(nm, 70, 950), WHITE, a2, stroke=5)
            self._text(d, (68, 338 + y2), s["country"], 30, (230, 230, 230), a2 * 0.9, stroke=3)
            a3, y3 = envelope(lt, s["stat_t"], out + 0.12, fin=0.35)
            if a3 > 0.01:
                txt, fz = s["stat"], 38
                tw = font(fz).getlength(txt)
                x0, y0 = 64, 392 + y3
                d.rounded_rectangle([x0, y0, x0 + tw + 40, y0 + fz + 26], 16,
                                    fill=YELLOW + (int(235 * a3),))
                d.text((x0 + 20, y0 + 11), txt, font=font(fz), fill=(15, 15, 15, int(255 * a3)))
            return max(a1, a2)
        if s["kind"] == "hook":
            a1, y1 = envelope(lt, 0.10, out)
            a2, y2 = envelope(lt, 0.30, out + 0.08)
            self._text(d, (W / 2, 100 + y1), "TOP 10", 150, YELLOW, a1, "ma", 6)
            l2 = self.title.upper()
            self._text(d, (W / 2, 275 + y2), l2, self._fit(l2, 64, 980), WHITE, a2, "ma", 5)
            self._text(d, (W / 2, 365 + y2), "COUNTDOWN  10 → 1", 34, (235, 235, 235), a2 * 0.9, "ma", 3)
            return max(a1, a2)
        a1, y1 = envelope(lt, 0.15, 1e9)
        self._text(d, (W / 2, 120 + y1), "FOLLOW FOR MORE", 84, YELLOW, a1, "ma", 5)
        self._text(d, (W / 2, 232 + y1), "FOOTBALL TOP 10s", 56, WHITE, a1, "ma", 4)
        return a1

    # ------------------------------------------------------------ captions
    def _captions(self, d, t):
        """Returns caption visibility (drives the bottom gradient)."""
        vis = 0.0
        for c in self.chunks:
            if not (c["start"] - 0.15 <= t < c["end"] + 0.25):
                continue
            if c.get("tight"):           # next chunk follows: clean hand-off, no overlap
                a_in = ease_out((t - c["start"] + 0.02) / 0.14)
                a_out = 1 - ease_in_out((t - c["end"] + 0.12) / 0.12)
            else:
                a_in = ease_out((t - c["start"] + 0.12) / 0.18)
                a_out = 1 - ease_in_out((t - c["end"]) / 0.3)
            a = max(0.0, min(a_in, a_out))
            if a <= 0.01:
                continue
            vis = max(vis, a)
            words = c["words"]
            sz = 66
            while sum(font(sz).getlength(w["txt"]) for w in words) + font(sz).getlength(" ") * (len(words) - 1) > 940:
                sz -= 2
            space = font(sz).getlength(" ")
            widths = [font(sz).getlength(w["txt"]) for w in words]
            x = (W - (sum(widths) + space * (len(words) - 1))) / 2
            dy = (1 - a_in) * 18 - (1 - a_out) * 10
            for i, (w, wd) in enumerate(zip(words, widths)):
                nxt = words[i + 1]["start"] if i + 1 < len(words) else 1e9
                on = w["start"] - 0.03 <= t < max(w["end"] + 0.05, min(nxt, w["end"] + 0.3)) \
                    or (i == len(words) - 1 and t >= w["start"])
                hl = ease_out((t - w["start"] + 0.03) / 0.10) if on else 0
                col = tuple(int(WHITE[j] + (YELLOW[j] - WHITE[j]) * hl) for j in range(3))
                self._text(d, (x + wd / 2, CAP_BASE + dy), w["txt"], sz, col, a, "ms", 5)
                x += wd + space
        return vis

    # --------------------------------------------------------------- frame
    def _seg_at(self, t):
        return next(x for x in reversed(self.segs) if x["start"] <= t + 1e-6)

    def frame(self, t):
        s = self._seg_at(t)
        lt = t - s["start"]
        img, rec = self._bg(s, lt)
        if s["idx"] > 0 and lt < XFADE:                     # cross-dissolve from previous scene
            p = self.segs[s["idx"] - 1]
            prev, _ = self._bg(p, p["dur"] + lt)
            img = Image.blend(prev, img, ease_in_out(lt / XFADE))

        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        hv = self._header(d, s, lt)
        cv = self._captions(d, t)

        # credit: tiny, under the captions
        if rec.get("credit"):
            d.text((W / 2, CAP_BASE + 52), "Photo: " + rec["credit"][:90], font=font(20),
                   fill=(255, 255, 255, 135), anchor="ma")
        # thin progress line
        d.rectangle([0, 0, int(W * t / self.total), 5], fill=YELLOW + (210,))

        L = self.LEVELS
        img.paste(self.black, mask=self.top_masks[int(round(hv * L))])
        img.paste(self.black, mask=self.bot_masks[int(round(max(cv, 0.45) * L))])
        img = img.convert("RGBA")
        img.alpha_composite(ov)
        return img.convert("RGB")
