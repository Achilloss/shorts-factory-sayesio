"""Directs a part: timeline -> scene.txt + curve files for the renderer.
usage: stage.py PART OUTDIR [ep ...]"""
import hashlib, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import act, looks, sets, tex, timeline  # noqa: E402

FPS = 24
# Jason's life drains of colour: a light grade tint per stretch of the story
ARC = [(5, (1.03, 1.0, .97), 1.06), (8, (1.0, 1.0, 1.0), .92), (14, (.97, 1.0, 1.05), .84), (15, (.90, 1.0, 1.14), 1.0), (24, (.92, .98, 1.10), .94),
       (29, (.96, .98, 1.04), .84), (30, (1.03, 1.0, .97), 1.05), (31, (1.0, 1.0, 1.0), .90)]
# view width in metres and height of the aim, for people standing (seated: lowered)
SIZE = {"est": (6.4, 1.30), "wide": (4.6, 1.22), "two": (2.95, 1.34), "ms": (2.05, 1.40), "ots": (2.45, 1.38)}
ASPECT = 9 / 16


def sm(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def h(*a):
    return int(hashlib.sha1(repr(a).encode()).hexdigest()[:8], 16)


def fmt(v):
    return " ".join(f"{x:.4g}" for x in v)


class Out:
    def __init__(s, d):
        s.d, s.lines, s.n = d, [], 0
        os.makedirs(d, exist_ok=True)

    def shot(s, S, cam, cast, frames, head, curves, extra=None):
        """cam: eye, aim, width, focus, ap, roll, plateBlur; cast: [(layer, look)], head: n x 8"""
        i = len([1 for q in s.lines if q.startswith("shot ")])
        b = os.path.join(s.d, f"s{i:03d}.bin")
        np.concatenate([head] + curves, 1).astype(np.float32).tofile(b)
        L = s.lines
        L.append(f"shot {i} {frames} {b}")
        L.append("cam " + fmt(cam["eye"]) + " " + fmt(cam["aim"]) + " " + fmt((cam["w"], cam["focus"], cam["ap"], cam.get("roll", 0), cam.get("blur", 1))))
        L.append("key " + " ".join(fmt(v) for v in S.key) + " " + fmt((cam.get("span", 2.4), *cam["at"])))
        L.append("rim " + fmt(S.rim[0]) + " " + fmt(S.rim[1]) + " " + fmt((S.rim[2],)))
        L.append("warm " + fmt(S.warm[0]) + " " + fmt(S.warm[1]) + " " + fmt((S.warm[2],)))
        L.append("sun " + " ".join(fmt(v) for v in S.sun[:3]) + " " + fmt((S.sun[3],)))
        L.append("bg " + fmt(sets.rgb(S.bg[0])) + " " + fmt(sets.rgb(S.bg[1])))
        L.append("fog " + fmt(sets.rgb(S.fog[0])) + " " + fmt(S.fog[1:]))
        for p in S.pl:
            L.append("pl " + fmt(p))
        L.append("grade " + fmt(S.grade))
        L.extend(S.p)
        L.extend("dyn " + q for q in S.dyn)
        for lay, (hd, nums, cols) in cast:
            hd = [lay] + hd[1:]
            L.append("cast " + " ".join(map(str, hd)) + " " + fmt(nums) + " " + " ".join(fmt(c) for c in cols))
        L.extend("fx " + f for f in S.fx)
        s.n += frames

    def write(s):
        with open(os.path.join(s.d, "scene.txt"), "w") as f:
            f.write("\n".join(s.lines) + "\n")


def grade(S, ep):
    t, sat = next((c, k) for e, c, k in ARC if ep <= e)
    g = S.grade
    S.grade = [g[0] * t[0], g[1] * t[1], g[2] * t[2], g[3], g[4] * (sat if not S.day else (sat + 1) / 2), g[5], g[6], g[7]]


def camera_head(n, move, T, seed, bgk=.55):
    """2-D camera: slow, eased, with a breath of handheld. The backdrop moves less than the actors: parallax."""
    u = np.linspace(0, 1, n)
    H = np.zeros((n, 8), np.float32)
    amt = min(.125, .034 + .015 * T)
    z = {"push": 1 + amt * sm(u * .95 + .02), "pull": 1 + amt * (1 - sm(u)), "hold": 1 + .024 * u, "drift": 1 + .035 * u}.get(move, 1 + .02 * u)
    x = {"drift": (min(.060, .018 + .006 * T) * (1 if seed % 2 else -1)) * (u - .5)}.get(move, (.014 if seed % 2 else -.014) * (u - .5))
    t = np.arange(n) / FPS
    x = x + .0020 * act.wob(t, seed, .8)
    y = .0018 * act.wob(t, seed + 1, .7)
    H[:, 0], H[:, 1], H[:, 2] = z, x, y
    H[:, 3], H[:, 4], H[:, 5] = 1 + (z - 1) * bgk, x * bgk, y * bgk
    H[:, 6] = 1 + .05 * act.wob(t, seed + 2, 2.4)
    return H


def shot(o, tl, si, sh, mod=None, camfix=None, fx=(), look_ep=None, close=None, phone=True, drain=None, pose=None, shift=0.):
    ep = sh["ep"]
    f0, f1 = round(sh["start"] * FPS), round(sh["end"] * FPS)
    n = max(1, f1 - f0)
    sets.SHIFT = ep
    S = sets.ALL[sh["loc"]](sh["var"])
    if S.day:
        S.key = (S.key[0], tuple(v * .84 for v in S.key[1]), tuple(v * .92 for v in S.key[2]))
    grade(S, ep)
    seat = S.seat and not any("walk" in p["flags"] for p in sh["people"])
    S.single = len(sh["people"]) == 1
    if S.top and seat:
        S.top()
    if mod:
        mod(S)
    if drain:
        S.grade[4] *= drain
    S.fx = list(S.fx) + list(fx)
    says = [s for s in tl["says"] if s["end"] > sh["start"] - .3 and s["start"] < sh["end"] + .3 and s["ep"] == ep]
    ppl = sh["people"]
    size, move = sh["size"], sh["move"]
    single = len(ppl) == 1
    w, aimy = SIZE[size]
    if single and size == "two":
        w = 2.4
    rnd = h(tl["part"], si, ep)
    side = 1 if rnd % 2 else -1
    walkers = [p for p in ppl if "walk" in p["flags"]]
    P = []
    gap = close or S.gap if seat else (.50 if size in ("two", "ots", "ms") else .62)
    # who is spoken to off screen: keep the eyelines of the scene
    prev = [s for s in tl["shots"] if s["ep"] == ep and s.get("loc") == sh["loc"] and s["k"] == "shot" and len(s["people"]) == 2]
    for i, p in enumerate(ppl):
        cid, fl = p["id"], p["flags"]
        lk = looks.look(cid, look_ep or ep, fl, sh["loc"], 0, 1.0 if p["expr"] == "cry" else .55 if p["expr"] == "sad" and cid != "jason" else 0)
        sz, fem = lk[1][7], bool(lk[0][1])
        x = {"L": -gap, "R": gap, "C": 0.}[p["pos"]] if not single else 0.
        if len(ppl) == 3 and p["pos"] == "C":
            x = 0.
        z = -.22 if seat and not single else (-.45 if len(ppl) == 3 and p["pos"] == "C" else 0.)
        yaw = 0.
        d = dict(id=cid, x=x, z=z, expr=p["expr"], flags=set(fl), sit=seat or "chair" in fl, size=sz, fem=fem, look=(0, 1.6, 6))
        eye = 1.655 * sz - (.372 if d["sit"] else 0)
        if single:
            # the scene remembers which side this person stood on
            sd = 0
            for q in prev:
                for a in q["people"]:
                    if a["id"] == cid and a["pos"] in "LR":
                        sd = 1 if a["pos"] == "L" else -1
            talk = any(not s["vo"] and s["who"] == cid for s in says)
            other = any(not s["vo"] and s["who"] != cid for s in says)
            sd = {"L": 1, "R": -1}.get(p.get("side"), sd) or side
            if talk or other or sd != side:
                d["yaw"], d["look"] = .42 * sd, (1.15 * sd, eye - .02, 1.9)
            else:                                    # alone with a thought
                d["yaw"], d["look"] = .46 * side, (1.5 * side, eye - (.35 if p["expr"] in ("sad", "cry", "worry") else .10), 2.2)
            d["x"] = -.10 * sd if size in ("ms", "ots", "two") else 0
        else:
            s_ = -1 if x > 0 else 1
            d["yaw"] = (.86 if seat else .58) * s_ if p["pos"] != "C" else 0
            d["look"] = None
            d["maxturn"], d["turn"] = .62, .80
        if pose:
            d["pose"] = pose
        if "walk" in fl:
            if single:
                if size in ("est", "wide"):
                    L = min(3.4, .95 * n / FPS)
                    d.update(walk="path", path=((-1.5 * side - .2 * side, -1.3), (-1.5 * side + side * L * .72, -1.3 + L * .50)), yaw=.5 * side, speed=1.0)
                    if L < 2:
                        d["path"] = ((-.9 * side, -.9), (.5 * side, -.1))
                    d["look"] = (3 * side, eye - .1, 5)
                else:
                    d.update(walk="path", path=((-1.1 * side, -.9), (0, 0)), yaw=.45 * side, speed=1.05, look=(1.6 * side, eye - .06, 2.6))
            else:
                s_ = -1 if x < 0 else 1
                d.update(walk="path", path=((x + s_ * 1.3, z - .5), (x, z)), speed=1.05)
        elif single and size in ("est", "wide") and not seat:
            pass
        d["lies"] = [(s["start"] + .15, s["end"] + .1) for s in says if s["who"] == cid and ("lie" in s["flags"])]
        if "lie" in fl and not d["lies"]:
            d["lies"] = [(sh["start"] + .5, sh["end"] - .2)]
        # a phone at the ear while a voice comes down the line, or while speaking into one
        P.append((d, lk, [s for s in says if s["who"] == cid]))
    far = [s for s in says if "phone" in s["flags"]]
    if phone and far and single and sh["loc"] != "bridal" and not {"lie"} & P[0][0]["flags"] and "phone" not in P[0][0]["flags"]:
        P[0][0]["flags"].add("phone")
    # who looks at whom: the listener watches the talker, the talker watches the listener
    cast, curves = [], []
    for i, (d, lk, mine) in enumerate(P):
        if d["look"] is None:
            others = [q for j, (q, _, _) in enumerate(P) if j != i]

            def partner(t, others=others):
                R = np.zeros((len(t), 3))
                q0 = others[0]
                cur = np.zeros(len(t), int)
                for k, q in enumerate(others):
                    for s in says:
                        if s["who"] == q["id"] and not s["vo"]:
                            cur[(t > s["start"] - .2) & (t < s["end"] + .5)] = k
                for k, q in enumerate(others):
                    R[cur == k] = (q["x"], 1.655 * q["size"] - (.372 if q["sit"] else 0), q["z"])
                return act.gf(R, 3, axis=0)
        else:
            partner = None
        A = act.person(sh["start"], n, d, mine, partner, seed=h(d["id"], si) % 1000)
        cast.append((0, lk))
        curves.append(A)
        if "phone" in d["flags"]:
            pass
    # ---- lens
    seated = bool(P) and all(d["sit"] for d, _, _ in P)
    ay = aimy - (.36 if seated else 0)
    if seated and size in ("est", "wide"):
        ay += .12
    ax = 0. if not single else .06 * (1 if P[0][0]["yaw"] > 0 else -1)
    if single and size in ("ms", "ots"):
        ax = P[0][0]["x"] + .20 * (1 if P[0][0]["yaw"] > 0 else -1)      # looking room
    if not ppl:
        ax = 0.
    ax += shift
    if single and P[0][0]["fem"]:
        ay -= .04
    if not single:
        w = max(w, 2 * gap + (1.75 if size != "wide" else 2.6))
        if len(ppl) == 3:
            w = max(w, 3.4)
    if size == "ots":
        w = 2.3
    ang = {"est": .10, "wide": .16, "two": .10, "ms": .20, "ots": .3}[size] * (side if single else (1 if rnd % 3 else -1))
    dist = {"est": 8.2, "wide": 6.6, "two": 5.2, "ms": 4.4, "ots": 4.4}[size]
    up = {"est": -.28, "wide": -.05, "two": .10, "ms": .08, "ots": .1}[size]
    aim = (ax, ay, 0)
    eye = (ax + dist * math.sin(ang), ay + up, dist * math.cos(ang))
    cam = dict(eye=eye, aim=aim, w=w, focus=dist, ap={"est": 7, "wide": 10, "two": 11, "ms": 13, "ots": 13}[size], at=(ax, 1.0, 0), span=max(2.4, w * .9))
    if camfix == "lighthouse":
        cam.update(eye=(1.2, 1.5, 7), aim=(3.2, 2.0, -6), w=9.5, focus=12, ap=3)
    head = camera_head(n, move, n / FPS, rnd % 97)
    o.shot(S, cam, cast, n, head, curves)


def main():
    part, out = int(sys.argv[1]), sys.argv[2]
    eps = set(map(int, sys.argv[3:])) or None
    tl = timeline.build(part, eps, None if eps else timeline.TARGET, strict=False)
    o = Out(out)
    import inserts3
    for i, sh in enumerate(tl["shots"]):
        if sh["k"] == "shot":
            shot(o, tl, i, sh)
        else:
            inserts3.insert(o, tl, i, sh)
    o.write()
    print("frames", o.n, "seconds", round(o.n / FPS, 2), "natural", round(tl["natural"], 1), "total", round(tl["total"], 2))
    return tl


if __name__ == "__main__":
    main()
