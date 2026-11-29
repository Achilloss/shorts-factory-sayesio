"""Frame renderer — "sports broadcast" style, 1080x1920 vertical.

Rules: the photo is the hero, no text on faces.
  * top-left: rank in a yellow block (stays for the whole scene)
  * bottom:   TV lower-third (yellow accent bar, navy name band, white country strip,
              yellow stat block) + word-box captions (active word turns yellow)
Graphics wipe in left->right, hold, then wipe/fade out. Scenes cross-dissolve.
"""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
YEL, NAVY, INK, WHITE = (255, 204, 0), (14, 22, 46), (12, 12, 16), (255, 255, 255)
ASSETS = os.path.join(os.path.dirname(__file__), "..", "assets")
XFADE = 0.45
LT_X, LT_Y, CAP_Y = 48, 1440, 1628
_fonts = {}


def font(kind, sz):
    key = (kind, int(sz))
    if key not in _fonts:
        name = "Anton-Regular.ttf" if kind == "a" else "Oswald-Bold.ttf"
        _fonts[key] = ImageFont.truetype(os.path.join(ASSETS, name), int(sz))
    return _fonts[key]


def ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def ease_in_out(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def fallback_bg(seed):
    rng = np.random.default_rng(seed)
    y = np.linspace(0, 1, 2400)[:, None, None]
    a, b = np.array([10, 20, 44]), np.array([8, 60, 40])
    img = (a * (1 - y) + b * y) * np.ones((1, 1400, 1)) + rng.normal(0, 3, (2400, 1400, 3))
    return Image.fromarray(np.clip(img, 0, 255).astype("uint8"))


def wipe(layer, frac_in, frac_out, alpha):
    """Reveal a layer from the left (frac_in 0..1); on exit hide from the right."""
    w = layer.width
    x1 = int(w * frac_in)
    x1 = min(x1, int(w * (1 - frac_out)))
    if x1 <= 0 or alpha <= 0.01:
        return None
    out = layer.crop((0, 0, x1, layer.height))
    if alpha < 0.999:
        a = out.getchannel("A").point(lambda v: int(v * alpha))
        out.putalpha(a)
    return out


class Renderer:
    def __init__(self, segs, total, chunks, title):
        self.segs, self.total, self.chunks, self.title = segs, total, chunks, title
        for i, c in enumerate(chunks):
            c["tight"] = i + 1 < len(chunks) and chunks[i + 1]["start"] - c["end"] < 0.3
        m = np.zeros((H, 1), "float32")
        m[1300:] = (np.linspace(0, 1, H - 1300) ** 1.4 * 120)[:, None]
        self.shade = Image.fromarray(np.repeat(m, W, 1).astype("uint8"))
        for s in segs:
            if not s["imgs"]:
                card = bool(s.get("d", {}).get("no_photo"))
                s["imgs"] = [dict(im=fallback_bg(s["idx"]), credit="", card=card)]
            s["hdr_out"] = min(max(s["stat_t"] + 1.7, 2.9), s["dur"] - 0.6)
            if s["kind"] == "outro":
                s["hdr_out"] = 1e9
            s["L_rank"] = self._layer_rank(s) if s["kind"] == "rank" else None
            s["L_band"], s["L_stat"] = self._layer_band(s)

    # ---------------------------------------------------- static layers
    @staticmethod
    def _layer_rank(s):
        f = font("a", 92)
        txt = f"#{s['rank']}"
        w = int(f.getlength(txt) + 44)
        L = Image.new("RGBA", (w + 8, 146), (0, 0, 0, 0))
        d = ImageDraw.Draw(L)
        d.rectangle([8, 10, w + 7, 145], fill=(0, 0, 0, 90))          # drop shadow
        d.rectangle([0, 0, w, 128], fill=YEL + (255,))
        d.rectangle([0, 128, w, 136], fill=NAVY + (255,))
        d.text((22, 10), txt, font=f, fill=INK + (255,))
        return L

    def _layer_band(self, s):
        if s["kind"] == "rank":
            main, sub, stat = s["name"].upper(), s["country"], s["stat"]
        elif s["kind"] == "hook":
            main, sub, stat = self.title.upper(), "COUNTDOWN  •  10 TO 1", "TOP 10"
        else:
            main, sub, stat = "FOLLOW FOR MORE", "FOOTBALL TOP 10s EVERY DAY", None
        fn, fc, fs = font("a", 66), font("o", 28), font("a", 40)
        sw = int(fs.getlength(stat) + 40) if stat else 0
        while fn.getlength(main) > 960 - sw - 90 and fn.size > 36:
            fn = font("a", fn.size - 2)
        pw = int(max(fn.getlength(main), 380) + 64)
        bw = 12 + pw
        L = Image.new("RGBA", (bw + 10, 162), (0, 0, 0, 0))
        d = ImageDraw.Draw(L)
        d.rectangle([10, 10, bw + 9, 161], fill=(0, 0, 0, 80))
        d.rectangle([0, 0, 11, 150], fill=YEL + (255,))
        d.rectangle([12, 0, bw, 104], fill=NAVY + (238,))
        d.text((40, 52), main, font=fn, fill=WHITE + (255,), anchor="lm")
        d.rectangle([12, 104, bw, 150], fill=(255, 255, 255, 242))
        d.text((40, 127), sub, font=fc, fill=NAVY + (255,), anchor="lm")
        S = None
        if stat:
            S = Image.new("RGBA", (sw, 104), YEL + (255,))
            ImageDraw.Draw(S).text((sw / 2, 52), stat, font=fs, fill=INK + (255,), anchor="mm")
        return L, S

    # ---------------------------------------------------------- background
    def _bg(self, s, lt):
        n = len(s["imgs"])
        k = min(int(max(lt, 0) / (s["dur"] / n)), n - 1)
        rec = s["imgs"][k]
        im = rec["im"]
        iw, ih = im.size
        prog = lt / s["dur"]
        z = (1.04 + 0.10 * prog) if s["idx"] % 2 == 0 else (1.14 - 0.10 * prog)
        z *= 1 + 0.025 * math.exp(-max(lt, 0) / 0.25)
        s0 = max(W / iw, H / ih)
        ww, wh = W / (s0 * z), H / (s0 * z)
        cx = 0.5 * iw + (prog - 0.5) * 0.04 * iw * (1 if s["idx"] % 3 else -1)
        x0 = min(max(cx - ww / 2, 0), iw - ww)
        y0 = min(max(0.42 * ih - wh / 2, 0), ih - wh)
        return im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + ww, y0 + wh)), rec

    # ------------------------------------------------------------ elements
    def _rank(self, s, lt):
        L = s["L_rank"]
        fin = ease_out(lt / 0.35)
        fout = ease_in_out((lt - (s["dur"] - 0.3)) / 0.3)
        piece = wipe(L, fin, fout, 1.0)
        if piece:
            self.ov.alpha_composite(piece, (48, 92))

    def _band(self, s, lt):
        out = s["hdr_out"]
        fin = ease_out((lt - 0.10) / 0.45)
        fout = ease_in_out((lt - out) / 0.4)
        piece = wipe(s["L_band"], fin, fout, 1.0)
        if piece:
            self.ov.alpha_composite(piece, (LT_X, LT_Y))
        S = s["L_stat"]
        if S is not None:
            t0 = s["stat_t"] if s["kind"] == "rank" else 0.35
            # glide: rises 46 px while fading in, drifts down and fades on exit
            gin = ease_out((lt - t0) / 0.55)
            gout = ease_in_out((lt - out + 0.1) / 0.4)
            a = min(gin, 1 - gout)
            if a > 0.01 and fin >= 1:
                p = S.copy()
                p.putalpha(S.getchannel("A").point(lambda v: int(v * a)))
                dy = int((1 - gin) * 46 + gout * 24)
                self.ov.alpha_composite(p, (LT_X + s["L_band"].width - 10, LT_Y + dy))

    def _captions(self, t):
        for c in self.chunks:
            if not (c["start"] - 0.15 <= t < c["end"] + 0.3):
                continue
            if c.get("tight"):
                a_in = ease_out((t - c["start"] + 0.02) / 0.14)
                a_out = 1 - ease_in_out((t - c["end"] + 0.12) / 0.12)
            else:
                a_in = ease_out((t - c["start"] + 0.12) / 0.18)
                a_out = 1 - ease_in_out((t - c["end"]) / 0.3)
            a = max(0.0, min(a_in, a_out))
            if a <= 0.01:
                continue
            words = c["words"]
            f, pad, gap = font("o", 46), 17, 10
            ws = [f.getlength(w["txt"]) for w in words]
            while sum(ws) + (2 * pad + gap) * len(ws) > 980 and f.size > 30:
                f = font("o", f.size - 2)
                ws = [f.getlength(w["txt"]) for w in words]
            total = sum(ws) + 2 * pad * len(ws) + gap * (len(ws) - 1)
            # draw the chunk opaque on its own layer, then fade it as one piece
            layer = Image.new("RGBA", (int(total) + 12, 86), (0, 0, 0, 0))
            d = ImageDraw.Draw(layer)
            x, y = 0, 0
            for i, (w, wd) in enumerate(zip(words, ws)):
                nxt = words[i + 1]["start"] if i + 1 < len(words) else 1e9
                on = w["start"] - 0.03 <= t < max(w["end"] + 0.05, min(nxt, w["end"] + 0.3)) \
                    or (i == len(words) - 1 and t >= w["start"])
                hl = ease_out((t - w["start"] + 0.03) / 0.10) if on else 0
                box = tuple(int(WHITE[j] + (YEL[j] - WHITE[j]) * hl) for j in range(3))
                d.rectangle([x + 5, y + 7, x + wd + 2 * pad + 5, y + 79], fill=(0, 0, 0, 70))
                d.rectangle([x, y, x + wd + 2 * pad, y + 72], fill=box + (255,))
                d.text((x + pad, y + 36), w["txt"], font=f, fill=INK + (255,), anchor="lm")
                x += wd + 2 * pad + gap
            if a < 0.999:
                layer.putalpha(layer.getchannel("A").point(lambda v: int(v * a)))
            self.ov.alpha_composite(layer, (int((W - total) / 2),
                                            int(CAP_Y + (1 - a_in) * 14 - (1 - a_out) * 8)))

    # --------------------------------------------------------------- frame
    def frame(self, t):
        s = next(x for x in reversed(self.segs) if x["start"] <= t + 1e-6)
        lt = t - s["start"]
        img, rec = self._bg(s, lt)
        if s["idx"] > 0 and lt < XFADE:
            p = self.segs[s["idx"] - 1]
            prev, _ = self._bg(p, p["dur"] + lt)
            img = Image.blend(prev, img, ease_in_out(lt / XFADE))
        img.paste((0, 0, 0), mask=self.shade)

        self.ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.ov)
        if s["kind"] == "rank":
            self._rank(s, lt)
        self._band(s, lt)
        self._captions(t)
        if rec.get("card"):                          # text card for a person with no free photo
            a = ease_out(lt / 0.5)
            club = s["country"]
            f = font("a", 120)
            while f.getlength(club) > W - 120 and f.size > 50:
                f = font("a", f.size - 4)
            self.d.text((W / 2, 820), club, font=f, fill=WHITE + (int(235 * a),), anchor="mm")
            self.d.text((W / 2, 960), s["d"].get("card_years", ""), font=font("o", 64),
                        fill=YEL + (int(235 * a),), anchor="mm")
        if rec.get("credit"):
            self.d.text((W / 2, 1748), "Photo: " + rec["credit"][:90], font=font("o", 20),
                        fill=(255, 255, 255, 140), anchor="ma")
        self.d.rectangle([0, 0, int(W * t / self.total), 5], fill=YEL + (220,))

        img = img.convert("RGBA")
        img.alpha_composite(self.ov)
        return img.convert("RGB")
