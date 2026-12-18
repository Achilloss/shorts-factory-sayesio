"""Builds the character bible images: cast sheet, colour catalog, Jason's colour arc."""
import os, sys
import cairo
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "engine"))
import draw  # noqa: E402
import blocky  # noqa: E402

OUT = os.path.dirname(__file__)
BG = (0.07, 0.075, 0.09)


def text(c, s, x, y, size, col=(1, 1, 1), font="Inter", bold=True, align="l", alpha=1.0):
    c.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    w = c.text_extents(s).x_advance
    if align == "c":
        x -= w / 2
    elif align == "r":
        x -= w
    c.set_source_rgba(*col, alpha)
    c.move_to(x, y)
    c.show_text(s)
    return w


def cast_sheet():
    ids = ["jason", "ruth", "ben", "mark", "elena", "victor", "nina", "leo", "frank", "arthur", "ellis", "celeste"]
    W, H = 2400, 3000
    sf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(sf)
    c.set_source_rgb(*BG)
    c.paint()
    text(c, "JASON", 80, 150, 120, font="Anton", bold=False)
    text(c, "CAST BIBLE  ·  colour = goodness score  ·  accent = identity", 80, 215, 38, (0.7, 0.72, 0.78), bold=False)
    cw, ch = 380, 1300
    for i, cid in enumerate(ids):
        col, row = i % 6, i // 6
        x0, y0 = 40 + col * (cw + 13), 280 + row * (ch + 40)
        ch_ = draw.CHARS[cid]
        g = draw.goodness(cid, 1 if cid != "celeste" else 30)
        cat = draw.catalog(g)
        c.save()
        c.rectangle(x0, y0, cw, 760)
        c.clip()
        c.set_source_rgb(0.15, 0.165, 0.2)
        c.paint()
        blocky.draw_character(c, cid, 1 if cid != "celeste" else 30, x0 + cw / 2 - 6, y0 + 175, 0.72, {"expr": ["smile","tender","neutral","grin","smirk","cold","neutral","neutral","smile","smirk","neutral","tender"][i]})
        c.restore()
        y = y0 + 820
        text(c, ch_["name"].upper(), x0 + 8, y, 40, font="Oswald", bold=False)
        text(c, f"age {ch_['age']}", x0 + 8, y + 44, 26, (0.65, 0.67, 0.72), bold=False)
        # swatches
        c.set_source_rgb(*draw.rgb(cat["hex"]))
        c.rectangle(x0 + 8, y + 70, 170, 64)
        c.fill()
        c.set_source_rgb(*draw.rgb(ch_["accent"]))
        c.rectangle(x0 + 190, y + 70, 170, 64)
        c.fill()
        tc = (0.1, 0.1, 0.1) if g > 60 else (1, 1, 1)
        text(c, f"{cat['name']} {g}%", x0 + 16, y + 112, 24, tc)
        text(c, ch_["accent_name"].split(" (")[0], x0 + 198, y + 112, 22, (1, 1, 1))
        # role, wrapped
        words, line, ly = ch_["role"].split(), "", y + 185
        c.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
        c.set_font_size(24)
        for w in words:
            t = (line + " " + w).strip()
            if c.text_extents(t).x_advance > cw - 20:
                text(c, line, x0 + 8, ly, 24, (0.85, 0.86, 0.9), bold=False)
                line, ly = w, ly + 32
            else:
                line = t
        text(c, line, x0 + 8, ly, 24, (0.85, 0.86, 0.9), bold=False)
        v = ch_["voice"]["id"].replace("Neural", "").replace("Multilingual", "")
        text(c, "voice: " + v, x0 + 8, y0 + ch - 40, 22, (0.55, 0.75, 0.9), bold=False)
    sf.write_to_png(os.path.join(OUT, "cast_sheet.png"))


def arc_sheet():
    eps = [1, 5, 10, 13, 17, 20, 24, 27, 30]
    W, H = 2400, 1500
    sf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(sf)
    c.set_source_rgb(*BG)
    c.paint()
    text(c, "JASON'S COLOUR ARC", 60, 110, 80, font="Anton", bold=False)
    text(c, "I · Collapse: ivory → ash     II · Apprenticeship: slate → steel → cobalt     III · Reckoning: navy → midnight → ink",
         60, 170, 30, (0.7, 0.72, 0.78), bold=False)
    cw = (W - 120) / len(eps)
    for i, ep in enumerate(eps):
        x0 = 60 + i * cw
        g = draw.goodness("jason", ep)
        cat = draw.catalog(g)
        c.save()
        c.rectangle(x0 + 4, 220, cw - 8, 950)
        c.clip()
        c.set_source_rgb(0.15, 0.165, 0.2)
        c.paint()
        expr = ["smile", "worry", "sad", "cold", "worry", "smirk", "cold", "cold", "smirk"][i]
        blocky.draw_character(c, "jason", ep, x0 + cw / 2 - 6, 480, 0.54, {"expr": expr, "lie": 1.0 if ep == 17 else 0.0})
        c.restore()
        c.set_source_rgb(*draw.rgb(cat["hex"]))
        c.rectangle(x0 + 4, 1190, cw - 8, 110)
        c.fill()
        tc = (0.1, 0.1, 0.1) if g > 60 else (1, 1, 1)
        text(c, f"EP {ep:02d}", x0 + cw / 2, 1240, 34, tc, font="Oswald", bold=False, align="c")
        text(c, f"{cat['name']} · {g}%", x0 + cw / 2, 1282, 24, tc, align="c")
    # catalog bar
    sc = draw.SCALE
    bw = (W - 120) / len(sc)
    for i, s in enumerate(sc):
        c.set_source_rgb(*draw.rgb(s["hex"]))
        c.rectangle(60 + i * bw, 1350, bw, 90)
        c.fill()
        tc = (0.1, 0.1, 0.1) if s["min"] > 60 else (1, 1, 1)
        text(c, s["name"], 60 + i * bw + bw / 2, 1390, 22, tc, align="c")
        text(c, f"{s['min']}+", 60 + i * bw + bw / 2, 1422, 20, tc, align="c", bold=False)
    sf.write_to_png(os.path.join(OUT, "jason_arc.png"))


if __name__ == "__main__":
    cast_sheet()
    arc_sheet()
    print("ok")
