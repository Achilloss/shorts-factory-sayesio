"""Cover images (1080x1920) for the Pixar 3D episodes, built from their own rendered frames.

Each cover: a dramatic frame as the background, a circled close-up of the story's key detail,
a red arrow to it and a big hook headline. Usage: python formats/pixar/covers.py [ep1 ...]
"""
import math, os, sys
import cairo

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT)
from engine import stick as S  # noqa: E402

W, H = 1080, 1920
FR = os.path.join(ROOT, "out", "formats", "pixar")
OUT = os.path.join(FR, "covers")
YEL, WHITE, RED, BLACK = (1.0, 0.86, 0.12), (1, 1, 1), (0.9, 0.12, 0.12), (0.05, 0.04, 0.04)

# bg: frame, zoom, focus (x, y in source px); inset: frame, centre (x, y), source radius; lines: (headline, sub)
COVERS = {
    "ep1": dict(bg=(1792, 1.0, (540, 760)), inset=(1664, (525, 650), 470), lines=("LOCKED FOR 30 YEARS", "WHAT WAS INSIDE?"), slug="babamin_cekmecesi"),
    "ep2": dict(bg=(1230, 1.1, (540, 900)), inset=(615, (520, 890), 600), lines=("TWO COFFEES", "BUT HE DRANK ONE"), slug="ayni_saatte_gelen_adam"),
    "ep3": dict(bg=(124, 1.05, (540, 800)), inset=(620, (560, 1300), 430), lines=("3:07 AM", "A STRANGER TEXTED ME"), slug="yanlis_numara"),
    "ep4": dict(bg=(1488, 1.0, (540, 960)), inset=(1612, (520, 900), 460), lines=("HE FOLLOWED ME", "FOR 40 DAYS"), slug="sokaktaki_kopek"),
    "ep5": dict(bg=(248, 1.0, (540, 800)), inset=(496, (520, 1000), 420), lines=("EMPTY. EVERY DAY.", "UNTIL I DID THIS"), slug="ac_gelen_cocuk"),
    "ep6": dict(bg=(124, 0.95, (540, 900)), inset=(496, (520, 900), 460), lines=("MOM'S LAST VOICEMAIL", "I WAITED 3 YEARS"), slug="annemin_sesli_mesaji"),
    "ep7": dict(bg=(868, 1.05, (540, 900)), inset=(248, (560, 1020), 330), lines=("BEHIND MY WALLPAPER", "60 YEARS OF SECRETS"), slug="duvardaki_yazi"),
    "ep8": dict(bg=(372, 1.0, (560, 760)), inset=(124, (500, 600), 360), lines=("HE STARED AT ME", "FOR 20 MINUTES"), slug="otobusteki_adam"),
    "ep9": dict(bg=(496, 1.08, (540, 700)), inset=(248, (520, 1000), 440), lines=("HE DIED IN MARCH", "HIS LETTERS KEPT COMING"), slug="dedemin_mektuplari"),
    "ep10": dict(bg=(248, 1.0, (540, 800)), inset=(496, (520, 640), 380), lines=("SHE FORGOT ME", "BUT NOT HOW TO LOVE"), slug="seni_taniyor_muyum"),
}


def frame(ep, i):
    return cairo.ImageSurface.create_from_png(os.path.join(FR, f"{ep}_frames", f"f{i:04d}.png"))


def fit(c, s, size, maxw):
    while S.text_width(c, s, size, font="Inter") > maxw and size > 40:
        size -= 4
    return size


def cover(ep, cfg):
    img = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(img)
    # background frame, zoomed on its focus
    fi, z, (fx, fy) = cfg["bg"]
    bg = frame(ep, fi)
    c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-fx, -fy + (H / 2 - fy) * 0 )
    c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
    # punch: warm boost + dark top and bottom so the text reads
    c.set_source_rgba(1, 0.75, 0.4, 0.06); c.paint()
    for y0, y1, a in ((0, 760, 0.78), (H, 1350, 0.55)):
        g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgba(0, 0, 0, 0, a); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.set_source(g); c.paint()
    rg = cairo.RadialGradient(W / 2, H / 2, 500, W / 2, H / 2, 1250); rg.add_color_stop_rgba(0, 0, 0, 0, 0); rg.add_color_stop_rgba(1, 0, 0, 0, 0.55)
    c.set_source(rg); c.paint()

    # circled close-up of the key detail
    ii, (ix, iy), rs = cfg["inset"]
    src = frame(ep, ii)
    R, cx, cy = 250, 745, 1335
    c.save(); c.arc(cx, cy, R, 0, 2 * math.pi); c.clip()
    k = R / rs
    c.translate(cx, cy); c.scale(k, k); c.translate(-ix, -iy)
    c.set_source_surface(src, 0, 0); c.paint(); c.restore()
    c.set_line_width(16); c.set_source_rgb(*WHITE); c.arc(cx, cy, R, 0, 2 * math.pi); c.stroke()
    c.set_line_width(12); c.set_source_rgb(*RED); c.arc(cx, cy, R + 14, 0, 2 * math.pi); c.stroke()

    # red arrow from the headline area to the circle
    ax0, ay0, ax1, ay1 = 250, 760, cx - R * 0.78, cy - R * 0.55
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for col, lw in ((WHITE, 34), (RED, 20)):
        c.set_source_rgb(*col); c.set_line_width(lw)
        c.move_to(ax0, ay0); c.curve_to(ax0 - 40, ay0 + 220, ax1 - 260, ay1 + 40, ax1, ay1); c.stroke()
        ang = math.atan2(ay1 - (ay1 + 40), ax1 - (ax1 - 260))
        hl = 62 if lw == 20 else 78
        c.move_to(ax1, ay1)
        for s in (-1, 1):
            c.move_to(ax1, ay1); c.line_to(ax1 - hl * math.cos(ang + s * 0.55), ay1 - hl * math.sin(ang + s * 0.55))
        c.stroke()

    # headline: big yellow line, then a white line on a red bar
    head, sub = cfg["lines"]
    hs = fit(c, head, 132, 990)
    S.text(c, head, W / 2, 330, hs, col=YEL, outline=22, outline_col=BLACK)
    ss = fit(c, sub, 72, 900)
    sw = S.text_width(c, sub, ss)
    c.set_source_rgb(*RED)
    pad = 26
    c.rectangle(W / 2 - sw / 2 - pad, 400, sw + 2 * pad, ss + 40); c.fill()
    S.text(c, sub, W / 2, 400 + ss + 8, ss, col=WHITE)
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, f"{ep}_{cfg['slug']}_cover.png")
    img.write_to_png(path)
    print("wrote", path)


if __name__ == "__main__":
    for ep in (sys.argv[1:] or COVERS):
        cover(ep, COVERS[ep])
