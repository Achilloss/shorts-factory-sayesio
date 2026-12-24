"""Cast portraits (4:5) for the posting pages, staged like the covers. usage: portraits.py OUT [ids]"""
import sys
import sets, thumbs
from PIL import Image
# id: place, variant, chapter, expression, eye height without a seat, light on the edge
WHO = {
    "jason": ("street", "", 1, "smile", 1.655), "elena": ("flat", "", 5, "neutral", 1.59), "mark": ("office", "", 2, "smirk", 1.67),
    "victor": ("boardroom", "", 3, "cold", 1.70), "nina": ("office", "", 20, "smirk", 1.59), "ben": ("suite", "", 19, "worry", 1.655),
    "ruth": ("shop", "", 4, "tender", 1.49), "leo": ("office", "", 18, "smile", 1.655), "frank": ("shipyard", "", 21, "neutral", 1.655),
    "arthur": ("shipyard", "", 22, "smirk", 1.64), "ellis": ("office", "", 25, "cold", 1.655), "celeste": ("terrace", "", 30, "smile", 1.59),
    "planner": ("hall", "", 1, "worry", 1.655), "guard": ("lobby", "", 2, "cold", 1.735), "reporter": ("street", "", 3, "neutral", 1.655),
    "clerk": ("bank", "", 5, "neutral", 1.655), "officer": ("station", "", 7, "neutral", 1.655), "auditor": ("shipyard", "", 22, "neutral", 1.655),
    "malta": ("yacht", "", 30, "smile", 1.655), "cabbie": ("street", "", 31, "worry", 1.655),
}
if __name__ == "__main__":
    out = sys.argv[1]
    for i in sys.argv[2:] or WHO:
        loc, var, ep, ex, eye = WHO[i]
        eye -= .372 if sets.ALL[loc](var).seat else 0
        s = -1 if i in ("mark", "victor", "nina", "arthur", "celeste") else 1
        im = thumbs.scene(loc, var, [(i, ex, (), .0, .1, .26 * s, .13 * s, (.25 * s, eye, 5))], ep, (0, eye - .075, 1.02, 0), thumbs.mood((1., .8, .6), 1.05, .85))
        im.crop((352, 0, 928, 720)).save(f"{out}/{i}.jpg", quality=88)
