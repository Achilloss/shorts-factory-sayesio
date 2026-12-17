"""Format sample: kinetic typography (words slam in with the voice)."""
import math, cairo
from common import S, W, H, run, ease, WORDS

PAGES = [[["HE", "ALWAYS"], ["ORDERED"], ["TWO", "COFFEES."]],
         [["HE", "DRANK"], ["ONE."]],
         [["THE", "OTHER"], ["JUST", "SAT", "THERE"], ["UNTIL", "IT"], ["WENT", "COLD."]]]
KEY = {"TWO": (1, 0.55, 0.15), "COFFEES.": (1, 0.55, 0.15), "ONE.": (1, 0.55, 0.15), "COLD.": (0.55, 0.85, 1)}

# attach a time to every word in order
flat = [w for p in PAGES for l in p for w in l]
times = [w["t"] for w in WORDS]
WT = {i: times[i] if i < len(times) else 99 for i in range(len(flat))}


def draw(c, t, f):
    cold = ease((t - 4.8) / 0.4)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.09 + 0.02 * math.sin(t), 0.07, 0.06 + 0.1 * cold)
    g.add_color_stop_rgb(1, 0.03, 0.03, 0.05 + 0.12 * cold)
    c.set_source(g); c.paint()
    r = cairo.RadialGradient(W / 2, H * 0.45, 50, W / 2, H * 0.45, 900)
    r.add_color_stop_rgba(0, 1 - 0.6 * cold, 0.6, 0.3 + 0.6 * cold, 0.18); r.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(r); c.paint()
    idx = 0
    for pi, page in enumerate(PAGES):
        n = sum(len(l) for l in page)
        start = WT[idx]
        end = WT[idx + n] if idx + n < len(flat) else 99
        if start - 0.05 <= t < end - 0.05:
            sizes = []
            for line in page:
                size = 200 if any(w in KEY for w in line) else 125
                tw = S.text_width(c, " ".join(line), size, font="Anton", bold=False)
                sizes.append(size * min(1, 960 / tw))
            total = sum(sz * 0.98 for sz in sizes)
            y = H / 2 - total / 2 + sizes[0] * 0.75
            k = idx
            for li, line in enumerate(page):
                size = sizes[li]
                if li:
                    y += size * 0.98
                txt = " ".join(line)
                tw = S.text_width(c, txt, size, font="Anton", bold=False)
                x = W / 2 - tw / 2
                for w in line:
                    ww = S.text_width(c, w + " ", size, font="Anton", bold=False)
                    p = ease((t - WT[k] + 0.02) / 0.16)
                    if p > 0:
                        col = KEY.get(w, (0.96, 0.94, 0.9))
                        sc = 1 + 0.6 * (1 - p)
                        jx = (math.sin(t * 60) * 4 * cold) if w == "COLD." else 0
                        c.save(); c.translate(x + ww / 2 + jx, y - size * 0.35); c.scale(sc, sc)
                        c.translate(-(x + ww / 2), -(y - size * 0.35))
                        S.text(c, w, x, y, size, font="Anton", bold=False, col=col, align="left", alpha=p)
                        c.restore()
                    x += ww
                    k += 1
        idx += n


run("3_kinetik_tipografi", draw)
