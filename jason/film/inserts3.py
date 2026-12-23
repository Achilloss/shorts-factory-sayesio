"""Insert shots: every prop, paper, screen and hidden-camera view of the story, built in the same 3-D world."""
import math
import numpy as np
import sets, stage, tex
from sets import MATTE, WOOD, GLOSS, METAL, GLASS, EMIT, FABRIC, STONE

FPS = 24
WHITE = (240, 244, 255)


def frames(sh):
    return max(1, round(sh["end"] * FPS) - round(sh["start"] * FPS))


def desk(S0=None, top="#6a4034", m=WOOD, day=False):
    """a table seen from above, a warm lamp just outside the frame"""
    S = sets.Set()
    S.box(m, 0, .74, 0, 2.6, .02, 1.8, top)
    S.sun = ((-.55, 1.0, .35), (.44, .37, .29), (.36, .35, .46), 2.2)
    S.light(-.42, 1.02, -.28, "#ffb860", .50, .62)
    S.light(.60, 1.1, .2, "#6a90ff", .6, .55)
    S.fog = ("#101634", 50, 90, .1)
    S.bg = ("#0a1030", "#141c44")
    S.grade = [1, 1, 1, 1.05, 1.05, .95, .22, 0]
    return S


TOPS = {"interview": ("#6e7a9a", METAL), "bank": ("#5a3a4a", GLOSS), "laundry": ("#a8b8cc", MATTE), "shipyard": ("#5a5046", WOOD), "pier": ("#7a6058", WOOD), "banquet": ("#7a5468", FABRIC),
        "office": ("#5a3a34", WOOD), "boardroom": ("#5a3432", GLOSS), "kitchen": ("#a86a44", WOOD), "cafe": ("#a86a48", WOOD), "workers": ("#a8784c", WOOD), "edit": ("#3a3244", WOOD),
        "suite": ("#6a4038", WOOD), "street": ("#3e4668", STONE), "station": ("#6a5a58", WOOD), "yacht": ("#d8a878", WOOD), "terrace": ("#f0e2cc", STONE), "yardoffice": ("#6a4636", WOOD),
        "balcony": ("#5a5a78", STONE), "lockers": ("#a8704c", WOOD), "flat": ("#8a6a58", WOOD), "court": ("#6a4034", WOOD)}


def surface(loc):
    c, m = TOPS.get(loc, ("#6a4034", WOOD))
    return desk(top=c, m=m)


def flat(S, t, x, z, hw, hh, rot=0., y=.762, emit=False, lift=0., thick="#d8d0c2", m=MATTE):
    """a sheet lying on the table, readable from the camera side"""
    if thick:
        S.box(MATTE, x, y - .003, z, hw * 1.005, .0016, hh * 1.005, thick, rot)
    S.add("quad", EMIT if emit else m, t, (x, y + lift, z, hw, hh, rot, -math.pi / 2, 0), (1, 1, 1))


def shoot(o, S, n, seed, w=.62, aim=(0, .76, 0), pitch=62, yaw=5, dist=1.1, move="push", ap=7, ep=1, cast=(), curves=(), focus=None):
    stage.grade(S, ep)
    if pitch > 40:                       # leave the lower edge to the subtitles
        aim = (aim[0], aim[1], aim[2] + .075 * w)
        w *= 1.05
    a, b = math.radians(pitch), math.radians(yaw)
    eye = (aim[0] + dist * math.cos(a) * math.sin(b), aim[1] + dist * math.sin(a), aim[2] + dist * math.cos(a) * math.cos(b))
    head = stage.camera_head(n, move, n / FPS, seed, bgk=.95)
    head[:, 3] = 1 + (head[:, 0] - 1) * 1.0
    head[:, 0] = head[:, 3]                                    # props are in the plate: one layer, one move
    head[:, 1], head[:, 2] = head[:, 4], head[:, 5]
    o.shot(S, dict(eye=eye, aim=aim, w=w, focus=focus or dist, ap=ap, at=(aim[0], 1, 0)), list(cast), n, head, list(curves))


def pen(S, x, z, a, c="#2a3a7a"):
    dx, dz = .075 * math.cos(a), .075 * math.sin(a)
    S.cyl(GLOSS, (x - dx, .768, z - dz), (x + dx, .768, z + dz), .0052, c)
    S.cyl(METAL, (x + dx, .768, z + dz), (x + dx * 1.16, .768, z + dz * 1.16), .005, "#e0b860", .001)


def cup(S, x, z, c="#e8e0d4", tea="#6a3a20"):
    S.cyl(STONE, (x, .76, z), (x, .845, z), .036, c, .042)
    S.cyl(MATTE, (x, .838, z), (x, .8461, z), .038, tea)
    S.ring(STONE, x + .052, .80, z, 0, 0, .022, .006, c)


def smart(S, t, x=0, z=0, hw=.155, rot=0.):
    """a phone lying on the table, screen lit"""
    hh = hw * 640 / 1300
    S.box(GLOSS, x, .768, z, hw * 1.06, .008, hh * 1.12, "#20243c", rot)
    flat(S, t, x, z, hw, hh, rot, .7795, emit=True, thick=None)
    S.light(x, .90, z + .05, "#7a9cff", .22, .8)


def recorder(S, x, z, rot, label):
    S.rbox(MATTE, x, .775, z, .062, .016, .115, "#23263c", rot)
    c, s = math.cos(rot), math.sin(rot)
    P = lambda u, v: (x + u * c + v * s, z - u * s + v * c)
    X, Z = P(0, -.045)
    flat(S, tex.text_overlay(("rect", 4, 4, 396, 236, (90, 220, 190), 6), (200, 90, "REC", "m", 80, (255, 110, 90), "mm", 0), (200, 180, "09:14:02", "m", 60, (120, 240, 210), "mm", 0), w=400, h=240),
         X, Z, .046, .028, rot, .7925, emit=True, thick=None)
    for i in range(3):
        X, Z = P(-.03 + i * .03, .045)
        S.cyl(METAL, (X, .789, Z), (X, .796, Z), .010, ["#d03a34", "#b8c0d0", "#b8c0d0"][i])
    X, Z = P(0, -.128)
    S.ball(METAL, X, .776, Z, .020, "#9aa2b8")
    X, Z = P(0, .19)
    flat(S, tex.plate_text(label, 74, "#2a2030", "#f0e4c4", 900, 180), X, Z, .13, .026, rot)


# ------------------------------------------------------------------------------------------------ the inserts
def insert(o, tl, si, sh):
    a, name, ep, n = sh["args"], sh["name"], sh["ep"], frames(sh)
    near = [s for s in tl["shots"][max(0, si - 3):si + 4] if s["ep"] == ep and s["k"] == "shot"]
    prev = [s for s in tl["shots"][:si] if s["ep"] == ep and s["k"] == "shot"]
    loc = (prev[-1] if prev else near[0])["loc"] if near else "office"
    f = globals().get("i_" + name)
    if not f:
        raise KeyError(name)
    f(o, tl, si, sh, a, ep, n, loc)


def i_doc(o, tl, si, sh, a, ep, n, loc):
    S = surface(loc)
    flat(S, tex.doc(a["title"], a.get("rows", ""), a.get("total", ""), int(a.get("sig", 0)), a.get("stamp", "")), 0, 0, .245, .175, .05)
    flat(S, tex.gradient("#ece4d4", "#e2dacb"), .02, -.01, .245, .175, -.08, .7585)
    pen(S, .30, .02, 1.2)
    if loc in ("kitchen", "workers", "cafe"):
        cup(S, -.33, -.10, "#d88a60")
    shoot(o, S, n, si, w=.70, ep=ep, yaw=-4 if si % 2 else 5, move=("push", "drift")[si % 2])


def i_statement(o, tl, si, sh, a, ep, n, loc):
    S = surface(loc)
    t = tex.doc(a["title"], a.get("rows", ""), a.get("total", ""), 0, "", "statement", int(a.get("frozen", 0)))
    if loc == "bank":
        flat(S, t, 0, 0, .245, .175, -.04)
        pen(S, .30, .02, 1.3)
        shoot(o, S, n, si, w=.70, ep=ep)
    else:
        S.box(GLOSS, 0, .768, 0, .262, .008, .19, "#15172a")
        flat(S, t, 0, 0, .245, .175, 0, .7795, emit=True, thick=None)
        S.light(0, .95, .05, "#8ab0ff", .3, .8)
        shoot(o, S, n, si, w=.70, ep=ep)


def i_phone(o, tl, si, sh, a, ep, n, loc):
    S = surface(loc)
    m = a["mode"]
    if m == "call":
        t = tex.phone("call", a["caller"], a.get("sub", ""))
    elif m == "web":
        t = tex.phone("web", a["title"], a["lines"])
    elif m == "msg":
        t = tex.phone("msg", a["from"], a["text"], int(a.get("out", 0)))
    elif m == "voice":
        t = tex.phone("voice", a["to"])
    else:
        t = tex.phone("video", a["title"])
    smart(S, t, 0, 0, .20, .04)
    if m == "video":                                            # forty-seven phones light up
        for i in range(8):
            x, z = (-.52 + .35 * (i % 4), (-.26, .24)[i // 4])
            smart(S, t, x, z, .12, .3 * math.sin(i * 2.1))
    elif loc in ("cafe", "kitchen", "workers"):
        cup(S, .27, -.10)
    shoot(o, S, n, si, w=.52 if m != "video" else .80, ep=ep, yaw=6 if si % 2 else -6)


def i_ring(o, tl, si, sh, a, ep, n, loc):
    lone = not int(a.get("envelope", 0))
    S = desk(top="#c0a888" if lone else "#3c2c34", m=FABRIC)
    for x in (-.32, 0, .32):
        S.box(FABRIC, x, .761, 0, .004, .003, 1, "#a08a6c" if lone else "#22181e")
    if int(a.get("envelope", 0)):
        S.rbox(MATTE, 0, .775, -.02, .17, .014, .10, "#d8b88a", .12)
        S.quad("-", .02, .7905, -.055, .165, .045, .12, -math.pi / 2, 0, (222, 196, 150))
        for i in range(4):
            S.box(MATTE, .10 + .012 * i, .782 + .003 * i, .055 + .010 * i, .085, .0014, .042, ("#a83a50", "#b8465a")[i % 2], .16 + .02 * i)
    gx, gz, gy = -.035, .035, .800
    S.ring(METAL, gx, gy + .016, gz, .5, 1.05, .026, .0042, "#ffcf70")
    S.ball(GLOSS, gx + .012, gy + .035, gz - .012, .0145, (24, 214, 134), ry=.010, rz=.012)
    for i in range(6):
        q = i * 1.047
        S.ball(METAL, gx + .012 + .016 * math.cos(q), gy + .031, gz - .012 + .014 * math.sin(q), .0032, "#ffe6a8")
    if a.get("hand") == "jason":
        S.tube(MATTE, (.40, .80, .42), (.18, .84, .20), (.06, .81, .085), .0135, "#e8b48e")
        S.tube(MATTE, (.44, .78, .30), (.22, .82, .12), (.08, .795, .045), .0125, "#e2ac86")
    S.light(-.2, .98, .12, "#fff0c0", .30, .55)
    S.fx = [f"glow2 {gx} {gy + .03} {gz} .05 20 90 52 .5 2", "twinkle 7 -.07 .80 .0 .01 .86 .06 5 1.0"]
    shoot(o, S, n, si, w=.34, pitch=44, yaw=-8, dist=.62, ep=ep, ap=5)


def i_thumb(o, tl, si, sh, a, ep, n, loc):
    S = surface("office")
    flat(S, tex.doc("PAYMENT SCHEDULE", "", "", 1, ""), -.02, .0, .245, .175, .06)
    sk = "#dca27a"
    # the pad of the thumb, held over the page he signed
    S.tube(MATTE, (.30, .80, .34), (.14, .90, .20), (.035, .893, .066), .050, sk)
    S.ball(MATTE, .006, .905, .045, .053, sk, ry=.047, rz=.058)
    S.tube(FABRIC, (.52, .74, .56), (.40, .78, .44), (.28, .81, .32), .085, "#e8e0d0")
    S.ball(GLOSS, -.002, .938, .046, .036, "#2446c8", ry=.017, rz=.041)
    for r in (.010, .018, .026):
        S.ring(GLOSS, -.002, .9545 - r * .16, .048, 0, math.pi / 2, r, .0016, "#16309a")
    S.fx = ["glow2 -.012 .955 .035 .02 130 160 240 .3 2"]
    shoot(o, S, n, si, w=.50, aim=(.02, .86, .07), pitch=58, yaw=-6, dist=.9, ep=ep, ap=9)


def i_lift(o, tl, si, sh, a, ep, n, loc):
    S = sets.Set()
    S.box(METAL, 0, 1.6, -.1, 2, 1.8, .08, "#5a6488")
    for x in (-.9, .9):
        S.box(METAL, x, 1.6, 0, .02, 1.8, .03, "#8a96b8")
    S.box(GLOSS, 0, 1.78, .0, .50, .40, .03, "#10121f")
    S.quad(tex.lift(a["caption"]), 0, 1.78, .035, .45, .35, emit=True)
    for i in range(10):
        S.cyl(METAL, (.72, 1.95 - .07 * i, -.02), (.72, 1.95 - .07 * i, .02), .022, "#d8b060" if i != 1 else "#fff0b0")
    S.light(0, 1.7, .5, "#ff6050", .9, .9)
    S.light(-.7, 2.6, .4, "#cfe0ff", 1.0, .9)
    S.key = ((0, .5, 1), (.6, .6, .7), (.3, .3, .4))
    shoot(o, S, n, si, w=1.55, aim=(.06, 1.76, 0), pitch=-5, yaw=-7, dist=2.4, ep=ep, ap=4)


def i_tv(o, tl, si, sh, a, ep, n, loc):
    S = sets.kitchen() if loc == "kitchen" or ep == 3 else sets.ALL[loc if loc in sets.ALL else "kitchen"]()
    t = tex.news(a["headline"], a["ticker"], a.get("tag", ""), int(a.get("smoke", 0)))
    S.box(WOOD, 0, 1.0, 1.0, 1.1, .02, .3, "#8a5a40")
    S.box(GLOSS, 0, 1.52, 1.0, .80, .47, .05, "#1a1a28")
    S.quad(t, 0, 1.53, 1.052, .75, .42, emit=True)
    for x in (-.2, .2):
        S.cyl(METAL, (x, 1.02, 1.0), (x, 1.07, 1.0), .03, "#30303e")
    S.light(0, 1.5, 1.7, "#8ab0ff", 1.0, .8)
    if not a.get("smoke"):
        S.cyl(STONE, (.98, 1.02, 1.05), (.98, 1.16, 1.05), .05, "#d88a60")
        sets.flowers(S, .98, 1.26, 1.05, .10, 18, 4)
    S.fx = [f for f in S.fx if not f.startswith(("motes", "smoke"))] + ["flick .03 11"]
    shoot(o, S, n, si, w=2.15, aim=(0, 1.50, 1.0), pitch=2, yaw=5, dist=2.8, ep=ep, ap=9)


def i_recorder(o, tl, si, sh, a, ep, n, loc):
    S = surface("interview" if ep in (7,) else loc)
    recorder(S, 0, -.02, .18, a["label"])
    for i in range(3):
        flat(S, tex.gradient("#ece4d4", "#dcd4c6"), -.30 + .02 * i, -.05 + .03 * i, .12, .16, .1 * i, .759 + .0012 * i)
    S.fx = ["glow2 -.02 .80 .03 .05 230 50 40 .6 2"]
    shoot(o, S, n, si, w=.62, aim=(.02, .77, .04), pitch=62, yaw=-5, dist=1.1, ep=ep, ap=6)


def i_key(o, tl, si, sh, a, ep, n, loc):
    S = surface(loc)
    c = "#e8c060"
    S.ring(METAL, -.07, .772, .0, 0, math.pi / 2, .030, .008, c)
    S.cyl(METAL, (-.04, .772, .0), (.075, .772, .012), .0065, c)
    for i, h in enumerate((.022, .015, .024)):
        S.box(METAL, .030 + i * .018, .772, .017 + h / 2, .005, .004, h / 2, c)
    S.tube(FABRIC, (-.095, .772, .0), (-.13, .80, .05), (-.10, .772, .075), .0028, "#c8a070")
    S.box(MATTE, .01, .766, .115, .135, .003, .042, "#d8b88a", .06)
    flat(S, tex.plate_text(a["tag"], 100, "#2a2030", "#f4e6c4", 900, 260), .01, .115, .13, .037, .06, .7705)
    shoot(o, S, n, si, w=.40, aim=(-.01, .77, .055), pitch=55, dist=.75, yaw=8, ep=ep, ap=5)


def i_tickets(o, tl, si, sh, a, ep, n, loc):
    S = surface(loc)
    S.box(METAL, 0, .765, -.03, .33, .006, .22, "#a88c5c")
    flat(S, tex.ticket(a["a"]), -.045, -.075, .20, .083, .09, .775)
    flat(S, tex.ticket(a["b"]), .045, .075, .20, .083, -.07, .7785)
    shoot(o, S, n, si, w=.66, aim=(0, .77, 0), ep=ep)


def i_photo(o, tl, si, sh, a, ep, n, loc):
    S = surface("bank" if ep == 5 else "pier" if ep == 6 else loc)
    flat(S, tex.snap(a["scene"]), 0, 0, .215, .145, -.05, .764)
    if ep == 6:
        S.fx = ["rain 40 2 5 90 110 170 .05"]
    shoot(o, S, n, si, w=.50, ep=ep, yaw=6, move="push")


def i_lens(o, tl, si, sh, a, ep, n, loc):
    S = sets.street("fire")
    x, y, z = .0, 1.5, 1.2
    S.rbox(MATTE, x + .02, y, z - .22, .20, .16, .20, "#17182a")
    S.rbox(MATTE, x + .02, y + .19, z - .24, .05, .035, .12, "#17182a")
    S.cyl(MATTE, (x, y, z - .06), (x, y, z + .14), .125, "#1e2036", .135)
    S.ring(METAL, x, y, z + .14, 0, 0, .118, .014, "#8a94b8")
    S.ring(METAL, x, y, z + .06, 0, 0, .132, .010, "#d8a040")
    S.ball(GLASS, x, y, z + .105, .108, "#141a44", rz=.045)
    S.ball(EMIT, x - .035, y + .02, z + .15, .020, (330, 150, 40), ry=.034, rz=.004)
    S.ball(EMIT, x + .012, y + .012, z + .152, .013, (330, 190, 60), ry=.026, rz=.004)
    S.ball(EMIT, x + .045, y + .055, z + .142, .010, (210, 220, 255), rz=.003)
    S.ball(EMIT, x + .17, y + .10, z - .01, .012, (400, 40, 36))
    S.light(x - .3, y + .1, z + .5, "#ff8a40", .8, 1.3)
    shoot(o, S, n, si, w=.95, aim=(x + .03, y, z), pitch=3, yaw=-9, dist=1.9, ep=ep, ap=14)


def i_envelope(o, tl, si, sh, a, ep, n, loc):
    S = surface("interview")
    if a["mode"] == "bill":
        S.rbox(MATTE, -.07, .768, -.10, .16, .007, .10, "#c8a878", .22)
        flat(S, tex.doc("ST MARY'S HOSPITAL", "Patient|Mrs Ruth Hale;Heart ward|11 nights", "PAID IN FULL", 0, ""), .03, .025, .215, .152, -.05, .779)
        shoot(o, S, n, si, w=.68, ep=ep)
    else:
        def mod(S):
            S.box(MATTE, -.045, 1.13, .24, .105, .068, .010, "#d8b480", .1, .25, .12)
            S.box(MATTE, -.045, 1.155, .252, .100, .003, .006, "#a8844e", .1, .25, .12)
        P = [dict(id="guard", pos="L", expr="cold", flags=[]), dict(id="ben", pos="R", expr="worry", flags=[])]
        stage.shot(o, tl, si, dict(sh, loc="station", var="", people=P, size="two", move="push"), mod=mod, close=.40, pose="give", phone=False)


def i_bagphone(o, tl, si, sh, a, ep, n, loc):
    S = surface("banquet")
    S.rbox(GLOSS, -.06, .86, -.05, .19, .10, .07, "#8a2c48")
    S.tube(GLOSS, (-.18, .93, -.05), (-.06, 1.16, -.05), (.06, .93, -.05), .009, "#6a2038")
    S.rbox(METAL, -.06, .935, .02, .025, .015, .01, "#f0c870")
    S.rbox(GLOSS, .13, .775, .06, .058, .008, .105, "#15172a", -.3)
    S.ball(EMIT, .115, .786, .0, .0065, (420, 40, 36), ry=.003)
    S.fx = ["glow2 .115 .79 .0 .06 230 40 34 .5 2"]
    shoot(o, S, n, si, w=.62, aim=(.02, .82, 0), pitch=30, yaw=10, dist=1.1, ep=ep, ap=7)


def i_usb(o, tl, si, sh, a, ep, n, loc):
    S = surface("street")
    S.rbox(WOOD, 0, .775, 0, .20, .015, .14, "#5a3a34", .08)
    S.quad("-", .02, .7925, .0, .17, .115, .08, -math.pi / 2, 0, (40, 110, 84))
    S.tube(FABRIC, (-.17, .795, -.10), (-.12, .86, .0), (-.17, .795, .11), .012, "#2f8a68")
    S.rbox(METAL, .03, .800, .0, .052, .008, .018, "#30344c", .3)
    S.rbox(METAL, .088, .800, -.018, .016, .005, .012, "#d8dcea", .3)
    for x in (.0, .06):
        S.box(MATTE, x, .810, -.003 - (x - .03) * .3, .011, .0008, .045, "#f0e6c8", .3)
    S.fx = ["rain 60 2 5 110 130 200 .05"]
    shoot(o, S, n, si, w=.44, aim=(.01, .78, 0), pitch=55, yaw=-7, dist=.8, ep=ep, ap=5)


def overlay(rows, fade=0):
    return "ovl " + tex.text_overlay(*rows) + " 0 0 1 1" + (f" {fade} .25" if fade else "")


def frame_marks(c=(200, 214, 240)):
    r = []
    for x, y, dx, dy in ((90, 80, 1, 1), (1830, 80, -1, 1), (90, 1000, 1, -1), (1830, 1000, -1, -1)):
        r += [("rect", min(x, x + 90 * dx), min(y, y + 4), max(x, x + 90 * dx), max(y, y + 4), c, 5), ("rect", min(x, x + 4), min(y, y + 90 * dy), max(x, x + 4), max(y, y + 90 * dy), c, 5)]
    return r


CCTV = {"FRANK - OPENING DAY - HANDHELD": ("pier", "two"), "FRANK - OPENING DAY - 14:22": ("pier", "two"), "CAFE - HIDDEN CAMERA": ("cafe", "ms"), "CAFE - HIDDEN CAMERA - ZOOM": ("cafe", "two"),
        "CAFE - SECURITY CAMERA": ("cafe", "two"), "BRIDAL SUITE - BEHIND THE GLASS": ("bridal", "two")}


def i_cctv(o, tl, si, sh, a, ep, n, loc):
    L, size = CCTV[a["label"]]
    who = a["who"].split(",")
    look = {"mark": "smirk", "elena": "smile", "victor": "neutral", "nina": "smile", "ruth": "neutral", "leo": "neutral", "jason": "neutral", "ben": "cold"}
    P = [dict(id=w, pos=("L", "R")[i] if len(who) > 1 else "C", expr=look[w], flags=[]) for i, w in enumerate(who)]
    # the past: characters look as they did then
    past = 2 if L == "pier" else 11 if L == "cafe" else 1

    def mod(S):
        if L == "pier":
            _ = tex._ribbon(S)
        if a.get("money"):
            for i in range(5):
                S.box(MATTE, -.12 + .06 * i, .765 + .004 * (i % 2), .16 + .02 * (i % 3), .038, .006, .018, "#5aa06a", .5 * i)
        if a.get("batteries"):
            for i in (0, 1):
                S.cyl(METAL, (.02 + .03 * i, .752, .16), (.06 + .03 * i, .752, .20), .008, "#e0a040")
        if a.get("camera"):
            S.rbox(MATTE, .16, 1.30, .30, .075, .055, .05, "#15172a")
            S.cyl(MATTE, (.16, 1.30, .34), (.16, 1.30, .41), .032, "#1e2036")
            S.ball(EMIT, .20, 1.345, .35, .008, (400, 40, 36))
    rows = frame_marks() + [("dot", 150, 138, 15, (255, 60, 50)), (186, 138, "REC", "m", 44, (240, 244, 255), "lm", 0), (1790, 138, a["label"], "m", 40, (240, 244, 255), "rm", 0)]
    if a.get("date"):
        rows.append((130, 940, a["date"], "m", 60, (255, 226, 150), "lm", 0))
    q = dict(sh, loc=L, var="", people=P, size=size, move="hold", ep=ep)
    kiss = bool(a.get("kiss"))
    # the hidden camera is grey green and a little rough; faces stay readable
    stage.shot(o, tl, si, q, mod=mod, fx=["scan .80 1.0 .90", overlay(rows)], look_ep=past, close=.27 if kiss else None)


def i_video(o, tl, si, sh, a, ep, n, loc):
    who = a["who"].split(",")
    ex = {"mark": "angry", "elena": "fear", "ben": "smirk"}
    P = [dict(id=w, pos=("L", "R")[i] if len(who) > 1 else "C", expr="shock" if who == ["elena"] else ex[w], flags=[]) for i, w in enumerate(who)]
    rows = frame_marks((120, 140, 190)) + [(960, 96, "VIDEO CALL", "x", 40, (240, 244, 255), "mm", 6), ("dot", 782, 97, 9, (90, 230, 130))]
    stage.shot(o, tl, si, dict(sh, loc="flat" if ep < 20 else "suite", var="", people=P, size="two" if len(who) > 1 else "ms", move="hold"), fx=[overlay(rows)], phone=False)


def i_laptop(o, tl, si, sh, a, ep, n, loc):
    P = [dict(id="mark", pos="C", expr="smirk", flags=[])]
    rows = [("rect", 60, 116, 1860, 128, (90, 100, 140), 12), ("rect", 60, 116, 1100, 128, (255, 110, 90), 12), ("dot", 1100, 122, 18, (255, 240, 230)),
            (70, 70, a["title"], "m", 40, (240, 244, 255), "lm", 0), (1850, 70, "BACKSTAGE MIC: LIVE", "m", 40, (255, 120, 100), "rm", 0)]
    stage.shot(o, tl, si, dict(sh, loc="suite", var="", people=P, size="ms", move="hold"), fx=["scan 1.0 1.0 1.05", overlay(rows)], look_ep=1, phone=False)


def i_toy(o, tl, si, sh, a, ep, n, loc):
    S = surface("cafe")
    S.rbox(GLOSS, 0, .785, 0, .15, .024, .11, "#d8463c")
    S.rbox(GLOSS, -.035, .812, .012, .088, .006, .075, "#f4ead8")
    for i in range(4):
        S.rbox(METAL, -.075 + i * .026, .820, -.018 + .006 * abs(i - 1.4), .009, .003, .034, "#b8c4da")
    S.ball(METAL, -.040, .820, .045, .034, "#b8c4da", ry=.004, rz=.026)
    S.ball(EMIT, .100, .826, -.045, .021, (90, 330, 150))
    S.cyl(METAL, (.100, .805, -.045), (.100, .815, -.045), .027, "#e0c070")
    flat(S, tex.plate_text("TRUTH|OR ZAP", 100, "#ffffff", "#2a4aa8", 420, 300), .100, .045, .036, .027, 0, .8115)
    cup(S, -.27, -.08)
    cup(S, .28, -.10)
    S.fx = ["glow2 .1 .83 -.045 .07 60 200 100 .6 2"]
    shoot(o, S, n, si, w=.56, aim=(0, .80, 0), pitch=48, yaw=-10, dist=.95, ep=ep, ap=6)


def i_bin(o, tl, si, sh, a, ep, n, loc):
    S = sets.Set()
    S.box(STONE, 0, -.05, 0, 4, .05, 4, "#7a5a50")
    S.box(STONE, 0, 1, -.6, 3, 1, .05, "#6a4448")
    S.cyl(METAL, (0, 0, 0), (0, .52, 0), .20, "#5a6a86", .235)
    S.ring(METAL, 0, .52, 0, 0, math.pi / 2, .232, .014, "#c8d0e0")
    S.cyl(MATTE, (0, .47, 0), (0, .485, 0), .222, "#1a1c2c")
    for i in range(7):
        S.rock(.13 * math.cos(i * 2.2), .485, .12 * math.sin(i * 1.9), .05, .03, .045, ("#e8e0d0", "#c89a70", "#e0d4c0")[i % 3], i)
    for i in (0, 1):
        x, z, b = -.02 + .06 * i, .05 - .04 * i, .5 + i
        S.cyl(METAL, (x, .53, z), (x + .036 * math.cos(b), .53, z + .036 * math.sin(b)), .0095, "#d8903a")
        S.cyl(METAL, (x + .036 * math.cos(b), .53, z + .036 * math.sin(b)), (x + .052 * math.cos(b), .53, z + .052 * math.sin(b)), .0095, "#d8dce8")
    S.sun = ((-.4, 1, .5), (.66, .56, .44), (.42, .40, .52), 2.4)
    S.light(.2, .85, .3, "#ffd8a0", .5, 1.1)
    shoot(o, S, n, si, w=.74, aim=(0, .50, 0), pitch=50, yaw=9, dist=1.2, ep=ep, ap=6)


def i_locker(o, tl, si, sh, a, ep, n, loc):
    S = surface("lockers")
    k = 0
    for r in range(4):
        for c in range(9):
            if k >= 36:
                break
            x, z = -.40 + c * .10 + .008 * math.sin(k * 5), -.21 + r * .135 + .008 * math.cos(k * 3)
            flat(S, tex.worker_photo(k), x, z, .045, .057, .16 * math.sin(k * 2.7), .762 + .0009 * (k % 5))
            k += 1
    flat(S, tex.worker_photo(36), .0, .02, .070, .089, -.12, .772)
    shoot(o, S, n, si, w=.84, aim=(0, .76, .0), pitch=64, dist=1.4, ep=ep, move="pull", ap=5)


def i_banner(o, tl, si, sh, a, ep, n, loc):
    S = surface("kitchen")
    flat(S, tex.banner_names(), 0, 0, .42, .224, .04, .766, m=FABRIC, thick="#1e3674")
    cup(S, .47, -.20)
    S.cyl(FABRIC, (-.47, .775, .10), (-.43, .775, .16), .02, "#e0b040")
    shoot(o, S, n, si, w=1.0, dist=1.6, ep=ep, pitch=60, move="pull", ap=5)


def i_waves(o, tl, si, sh, a, ep, n, loc):
    S = sets.suite()
    S.box(GLOSS, 0, 1.45, 1.2, .72, .37, .03, "#15141f")
    S.quad(tex.waves(), 0, 1.45, 1.235, .68, .33, emit=True)
    S.box(WOOD, 0, 1.0, 1.2, 1.4, .02, .4, "#6a4038")
    S.light(0, 1.4, 1.8, "#60d0ff", .9, .9)
    shoot(o, S, n, si, w=1.7, aim=(0, 1.42, 1.2), pitch=4, yaw=-8, dist=2.6, ep=ep, ap=11)


def i_recbutton(o, tl, si, sh, a, ep, n, loc):
    S = surface("suite")
    smart(S, tex.phone("rec"), 0, 0, .19, -.10)
    S.tube(MATTE, (-.02, .80, .40), (-.07, .86, .22), (-.118, .790, .100), .019, "#dca27a")
    S.ball(MATTE, -.119, .789, .098, .020, "#dca27a")
    S.fx = ["glow2 -.13 .79 .07 .06 230 50 40 .7 2"]
    S.sun = ((-.55, 1.0, .35), (.30, .26, .24), (.30, .30, .44), 2.2)
    shoot(o, S, n, si, w=.52, ep=ep, pitch=54, yaw=-7)


def i_coin(o, tl, si, sh, a, ep, n, loc):
    S = surface("boardroom")
    flat(S, tex.doc("CONTRACT OF SALE", "Vale Marina Ltd|all shares;Buyer|J. Hale", "ONE POUND", 0, ""), 0, -.02, .245, .175, .05)
    S.cyl(METAL, (-.05, .764, .075), (-.05, .771, .075), .040, "#e8c050")
    S.ring(METAL, -.05, .772, .075, 0, math.pi / 2, .031, .004, "#e8ecf4")
    flat(S, tex.plate_text("£1", 170, "#6a4a10", "#e8c868", 240, 240), -.05, .075, .019, .019, .1, .7725, thick=None)
    S.fx = ["twinkle 6 .02 .775 .05 .09 .79 .10 5 1"]
    shoot(o, S, n, si, w=.52, aim=(.02, .76, .02), ep=ep)


def i_clock(o, tl, si, sh, a, ep, n, loc):
    S = sets.shipyard()
    hh, mm = map(int, a["time"].split(":")[:2])
    y = 1.8
    S.cyl(METAL, (0, y, .92), (0, y, 1.0), .40, "#20243e")
    S.ring(METAL, 0, y, 1.0, 0, 0, .385, .030, "#d8a040")
    S.quad(tex.clock(hh, mm), 0, y, 1.004, .36, .36, emit=False)
    S.box(METAL, 0, 1.0, .9, .035, .6, .035, "#20243e")
    S.light(0, y + .5, 1.5, "#ffe0a0", .8, 1.5)
    shoot(o, S, n, si, w=1.7, aim=(0, y, 1.0), pitch=-6, yaw=8, dist=2.6, ep=ep, ap=10)


def i_counter(o, tl, si, sh, a, ep, n, loc):
    S = sets.shipyard()
    S.rbox(METAL, 0, 1.8, 1.0, .66, .34, .05, "#1a1c2e")
    S.quad(tex.led(a["n"] + " / 37", a["time"]), 0, 1.8, 1.055, .60, .28, emit=True)
    for x in (-.5, .5):
        S.box(METAL, x, .9, .98, .03, .62, .03, "#30344c")
    S.light(0, 1.7, 1.6, "#ff9a40", .8, 1.0)
    shoot(o, S, n, si, w=1.75, aim=(0, 1.78, 1.0), pitch=-4, yaw=-7, dist=2.6, ep=ep, ap=10)


def i_card(o, tl, si, sh, a, ep, n, loc):
    S = surface("shipyard")
    flat(S, tex.card_back(), 0, 0, .17, .106, -.08, .768)
    S.tube(MATTE, (.42, .83, .26), (.22, .90, .14), (.062, .792, .035), .0165, "#c89070")
    S.ball(GLOSS, .050, .808, .028, .012, "#e8bfa4", ry=.006, rz=.015)
    S.tube(FABRIC, (.80, .82, .48), (.62, .85, .38), (.42, .83, .26), .060, "#7a5a3e")
    S.light(-.1, .92, .0, "#60ffa0", .3, .5)
    shoot(o, S, n, si, w=.46, ep=ep, pitch=56)


def i_black(o, tl, si, sh, a, ep, n, loc):
    S = sets.banquet()
    S.pl = [p[:3] + tuple(c * .06 for c in p[3:6]) + p[6:] for p in S.pl]
    S.sun = (S.sun[0], (.10, .13, .24), (.17, .20, .36), 14)
    S.p = [p for p in S.p if " 5 " not in p[:9]]
    S.fx = ["twinkle 14 -3 1 -3 3 1.2 -2 3 .35"] + [f"glow2 {x} .92 {z} .30 70 100 190 {f} 2" for x, z, f in ((-2.3, -.6, .5), (-.9, .2, .7), (.7, -.2, .4), (2.2, -.7, .6), (1.5, .4, .8))]
    shoot(o, S, n, si, w=6, aim=(0, 1.4, 0), pitch=2, dist=7, ep=ep, ap=6)


def i_offer(o, tl, si, sh, a, ep, n, loc):
    i_doc(o, tl, si, dict(sh), dict(title="OFFER TO PURCHASE", rows="Property|Eastgate Shipyard;Buyer|C. Marlow", total="£20,000,000", sig=0), ep, n, "court")


def i_frosted(o, tl, si, sh, a, ep, n, loc):
    pair = a["pair"]
    S = sets.Set()
    warm = pair == "kiss"
    S.box(WOOD, 0, 2.0, -1.0, 6, 3, .1, "#4a3f72" if warm else "#3a4e80")
    S.quad(tex.gradient("#ffe8c0", "#f0a878") if warm else tex.gradient("#c8dcff", "#7090c8"), 0, 1.45, -.88, 1.05, 1.25, emit=True, tint=(.86, .86, .86))
    fr = "#8a5a40" if warm else "#5a6a90"
    for sx in (-1, 1):
        S.box(WOOD, sx * 1.12, 1.45, -.6, .09, 1.45, .3, fr)
    S.box(WOOD, 0, 2.78, -.6, 1.2, .09, .3, fr)
    S.box(WOOD, 0, .12, -.6, 1.2, .12, .3, fr)
    S.light(1.6, 1.8, .4, "#ffb060" if warm else "#90b0ff", 1.2, 1.0)
    S.light(-1.6, 1.8, .4, "#ffb060" if warm else "#90b0ff", 1.2, 1.0)
    S.key = ((0, .3, -1), (.10, .08, .10), (.10, .08, .13))
    S.rim = ((-.3, .3, -1), (1.0, .7, .45) if warm else (.55, .7, 1.0), 1.1)
    S.warm = ((0, 1, -3), (0, 0, 0), .0)
    who = [("mark", -.24, .85), ("elena", .24, -.85)] if warm else [("ruth", .02, .25)]
    import act, looks
    cast, cur = [], []
    for i, (cid, x, yaw) in enumerate(who):
        lk = looks.look(cid, 1 if warm else ep)
        lk = (lk[0], lk[1], [tuple(v * .34 for v in c) for c in lk[2]])
        d = dict(id=cid, x=x, z=.1, expr="tender", flags=set(), sit=False, size=lk[1][7], fem=bool(lk[0][1]), yaw=yaw * 1.5 if warm else yaw, look=(x + (3 if yaw > 0 else -3), 1.62, .3), maxturn=.2)
        A = act.person(sh["start"], n, d, [], None, seed=si + i)
        if warm:                                   # they lean in
            u = stage.sm(np.linspace(0, 1.5, n))
            A[:, 0] = x * (1.35 - .62 * u)
            A[:, 9] += .16 * u * (1 if i else -1)
        cast.append((1, lk))
        cur.append(A)
    stage.grade(S, ep)
    head = stage.camera_head(n, "push", n / FPS, si, bgk=1)
    o.shot(S, dict(eye=(0, 1.5, 5), aim=(0, 1.45, 0), w=3.3, focus=5.6, ap=58, at=(0, 1, 0), blur=.15), cast, n, head, cur)


def i_grave(o, tl, si, sh, a, ep, n, loc):
    S = sets.cemetery()
    S.rbox(STONE, 0, .55, .5, .52, .60, .10, "#969ab0")
    S.box(STONE, 0, .04, .55, .66, .06, .22, "#7a80a0")
    S.quad(tex.headstone(), 0, .62, .606, .40, .48)
    sets.flowers(S, .40, .20, .82, .13, 22, 3, ("#f6eef4", "#e8a0b0", "#f8dcc0"))
    if a.get("tie"):
        S.tube(FABRIC, (-.46, 1.12, .40), (-.46, 1.27, .55), (-.46, 1.02, .635), .034, "#d8bf8c")
        S.tube(FABRIC, (-.46, 1.02, .635), (-.475, .85, .640), (-.46, .66, .635), .044, "#d8bf8c")
        for i in range(5):
            S.box(FABRIC, -.462, .98 - i * .07, .672, .042, .008, .006, "#a88a5a", 0, 0, .5)
    rows = [(960, 120, a["caption"], "o", 96, (250, 240, 220), "mm", 14)] if a.get("caption") and ep != 31 else []      # chapter 31 is already called that
    S.fx = list(S.fx) + ([overlay(rows, .8)] if rows else [])
    shoot(o, S, n, si, w=2.3, aim=(0, .72, .5), pitch=5, yaw=7, dist=3.2, ep=ep, ap=12)


FATE = {"victor": ("interview", "cold"), "nina": ("balcony", "smile"), "arthur": ("cafe", "smirk"), "ellis": ("yardoffice", "neutral"), "frank": ("shipyard", "smile"), "celeste": ("yacht", "smile")}


def i_fates(o, tl, si, sh, a, ep, n, loc):
    L, e = FATE[a["who"]]
    rows = [(150, 650, a["title"], "o", 84, (255, 240, 214), "lm", 6), ("rect", 152, 706, 520, 710, (216, 170, 90), 4), (150, 756, a["sub"], "b", 46, (226, 232, 248), "lm", 0)]
    # memories: soft, almost without colour
    stage.shot(o, tl, si, dict(sh, loc=L, var="", people=[dict(id=a["who"], pos="C", expr=e, flags=[])], size="ms", move="push"), shift=-.40, fx=[overlay(rows, .5)], drain=.45, phone=False)
