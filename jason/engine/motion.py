"""Character acting: blocking (walks), talking gestures, idle/listening behaviour.

All poses are in figure units (head centre = 0, feet at 1612). Hand targets are side-local:
x positive = outward from the body on that side, so the same pose works for both arms.
"""
import math
import random

SPEED = 520.0          # figure units per second while walking (stride matched to ground)
STRIDE = 300.0         # figure units per half step cycle
BLEND = 0.32           # seconds to move between poses


def POSES(sh):
    return {
        "rest": (sh - 4, 905),
        "explain_lo": (sh - 40, 700),
        "palm_lo": (sh + 40, 770),
        "chop_lo": (sh - 20, 660),
        "pocket": (sh - 50, 880),
        "hip": (sh + 70, 790),
        "clasp": (-10, 800),
        "explain": (sh - 10, 600),
        "explain_hi": (sh + 40, 470),
        "palms": (sh + 170, 650),
        "shrug": (sh + 210, 610),
        "point": (sh + 560, 330),
        "raise": (sh + 150, -210),
        "fist": (sh + 110, 140),
        "chop": (sh + 80, 450),
        "chest": (-20, 470),
        "face": (40, 60),
        "head": (90, -110),
        "ear": (150, 20),
        "cross": (-140, 590),
        "swing": (sh - 4, 900),
    }


OPEN = {"palm_lo", "palms", "shrug", "raise", "explain", "explain_hi", "head"}

TALK = {
    "neutral": [("explain", "rest"), ("rest", "explain"), ("palms", "palms"), ("explain_hi", "pocket"),
                ("explain", "explain"), ("pocket", "explain_hi")],
    "smile": [("explain", "pocket"), ("palms", "rest"), ("rest", "explain_hi"), ("hip", "explain")],
    "grin": [("raise", "rest"), ("palms", "palms"), ("explain_hi", "hip")],
    "tender": [("chest", "rest"), ("explain", "rest"), ("rest", "explain")],
    "smirk": [("hip", "explain"), ("explain", "pocket"), ("pocket", "chop")],
    "cold": [("pocket", "explain"), ("chop", "pocket"), ("rest", "chop"), ("cross", "cross")],
    "angry": [("point", "rest"), ("fist", "hip"), ("chop", "rest"), ("rest", "point"), ("palms", "palms"),
              ("raise", "rest")],
    "sad": [("chest", "rest"), ("rest", "explain"), ("chest", "chest")],
    "cry": [("face", "face"), ("chest", "rest"), ("chest", "chest")],
    "worry": [("palms", "palms"), ("chest", "rest"), ("explain", "explain")],
    "fear": [("palms", "palms"), ("head", "head"), ("chest", "chest")],
    "shock": [("head", "head"), ("palms", "palms"), ("raise", "rest")],
}

IDLE = {"cold": ("cross", "cross"), "angry": ("cross", "cross"), "smirk": ("hip", "pocket"),
        "sad": ("rest", "rest"), "cry": ("chest", "rest"), "fear": ("chest", "rest"), "worry": ("clasp", "clasp"),
        "shock": ("rest", "rest")}


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def seeded(*k):
    return random.Random("|".join(map(str, k)))


# ------------------------------------------------------------------ planning
def plan_gestures(line, expr, part_idle):
    """Natural talking: most lines keep the hands where they are. Only some longer lines get ONE
    small, low gesture with a single hand (waist height), then the hand goes back."""
    d = line["end"] - line["start"]
    r = seeded(line["text"], line["start"])
    if d < 2.2:
        return []
    chance = {"angry": 0.45, "cry": 0.4, "sad": 0.35, "worry": 0.35}.get(expr, 0.38)
    if r.random() > chance:
        return []
    g = {"angry": "chop_lo", "cry": "chest", "sad": "chest", "worry": "chest"}.get(
        expr, r.choice(["explain_lo", "explain_lo", "palm_lo"]))
    side = r.choice((0, 1))
    pose = list(part_idle)
    if pose[side] in ("cross", "clasp"):            # free the hand naturally
        pose = ["rest", "rest"] if pose[0] == "cross" else list(part_idle)
    pose[side] = g
    t0 = line["start"] + r.uniform(0.3, 0.7)
    t1 = min(line["end"] - 0.1, t0 + r.uniform(1.3, 2.0))
    return [(t0, tuple(pose), False), (t1, part_idle, False)]


class Actor:
    """One character inside one scene shot."""

    def __init__(self, cid, slot_x, scale, shot, lines, idle_expr, enter, female, gown):
        self.cid, self.x, self.s, self.shot = cid, slot_x, scale, shot
        self.female, self.gown = female, gown
        self.sh = 215 if female else 250
        self.P = POSES(self.sh)
        h = sum(map(ord, cid))
        base_idle = IDLE.get(idle_expr) or (("pocket", "pocket") if (h % 3 == 0 and not female) else
                                            ("clasp", "clasp") if (female and h % 2) else ("rest", "rest"))
        if gown:
            base_idle = ("clasp", "clasp")
        self.idle = base_idle
        self.keys = [(shot["start"] - 1, base_idle, False)]
        for ln in lines:
            if ln["who"] == cid and "vo" not in ln["flags"] and ln["end"] > shot["start"] and ln["start"] < shot["end"]:
                self.keys += plan_gestures(ln, ln.get("expr") or idle_expr, base_idle)
        # idle fidgets while not speaking: change hand position every few seconds
        busy = [(ln["start"] - 0.5, ln["end"] + 0.6) for ln in lines
                if ln["who"] == cid and "vo" not in ln["flags"]]
        r = seeded("idle", cid, shot["start"])
        if gown:
            pool = [("clasp", "clasp"), ("rest", "clasp"), ("chest", "rest")]
        elif idle_expr in ("cold", "angry"):
            pool = [("cross", "cross"), ("pocket", "pocket"), ("hip", "rest")]
        elif idle_expr in ("sad", "cry", "worry", "fear"):
            pool = [("clasp", "clasp"), ("chest", "rest"), ("rest", "rest")]
        elif female:
            pool = [("clasp", "clasp"), ("rest", "hip"), ("rest", "rest"), ("cross", "cross")]
        else:
            pool = [("pocket", "pocket"), ("rest", "pocket"), ("cross", "cross"), ("rest", "rest"), ("hip", "rest")]
        tt = shot["start"] + r.uniform(2.5, 4.5)
        while tt < shot["end"] - 0.8:
            if not any(a - 0.4 <= tt <= b for a, b in busy):
                self.keys.append((tt, r.choice(pool), False))
            tt += r.uniform(5.0, 8.0)
        self.glances = [(shot["start"] + r.uniform(0.5, 1.0) + i * r.uniform(2.5, 4.0), r.uniform(-0.5, 0.5))
                        for i in range(int((shot["end"] - shot["start"]) / 2.5) + 1)]
        self.keys.sort(key=lambda k: k[0])
        self.lines = [ln for ln in lines if ln["who"] == cid and "vo" not in ln["flags"]]
        # word onsets of own lines -> head beats (longer words get the stress)
        self.beats = []
        for ln in self.lines:
            for k, w in enumerate(ln.get("aligned", [])):
                if w["start"] is not None and (len(w["text"]) > 3 or k == 0):
                    self.beats.append((w["start"], 1.0 if len(w["text"]) > 5 else 0.6, k))
        # listener nods: when someone else speaks in this shot
        r = seeded("nod", cid, shot["start"])
        self.nods = []
        for ln in lines:
            if ln["who"] != cid and "vo" not in ln["flags"] and shot["start"] <= ln["start"] < shot["end"]:
                tt = ln["start"] + r.uniform(0.6, 1.4)
                while tt < ln["end"]:
                    if r.random() < 0.7:
                        self.nods.append(tt)
                    tt += r.uniform(2.2, 3.6)
        # ---- walking path: list of (t0, t1, x0, x1) in screen px
        self.walks = []
        t0 = shot["start"]
        dur = shot["end"] - shot["start"]
        px_speed = SPEED * scale
        if enter:
            x0 = enter
            t1 = t0 + abs(slot_x - x0) / px_speed
            self.walks.append((t0, t1, x0, slot_x))
            t0 = t1
        if dur > 7.0 and shot.get("solo"):
            r = seeded(cid, shot["start"])
            dirn = -1 if slot_x > 540 else 1
            dist = r.uniform(170, 240) * dirn
            a = shot["start"] + dur * r.uniform(0.28, 0.36)
            if a > t0 + 0.5:
                self.walks.append((a, a + abs(dist) / px_speed, slot_x, slot_x + dist))
                b = shot["start"] + dur * r.uniform(0.62, 0.7)
                if b - (a + abs(dist) / px_speed) > 1.2 and shot["end"] - b > 1.8:
                    self.walks.append((b, b + abs(dist) / px_speed, slot_x + dist, slot_x))
        self.lie = []
        self.seated = False

    # -------------------------------------------------------------- evaluation
    def root(self, t):
        """(x px, walking dir, distance walked in px for gait phase)."""
        x = self.x if not self.walks else self.walks[0][2]
        for (a, b, x0, x1) in self.walks:
            if t < a:
                return x, 0, 0.0
            if t <= b:
                u = (t - a) / max(b - a, 1e-3)
                # gentle accel/decel, constant speed in the middle
                k = 0.18
                if u < k:
                    f = u * u / (2 * k * (1 - k))
                elif u > 1 - k:
                    f = 1 - (1 - u) ** 2 / (2 * k * (1 - k))
                else:
                    f = (u - k / 2) / (1 - k)
                return x0 + (x1 - x0) * f, (1 if x1 > x0 else -1), abs(x1 - x0) * f
            x = x1
        return x, 0, 0.0

    def arm_targets(self, t):
        ks = self.keys
        i = max(j for j in range(len(ks)) if ks[j][0] <= t) if ks[0][0] <= t else 0
        cur = ks[i]
        prev = ks[i - 1] if i > 0 else cur
        f = ease((t - cur[0]) / BLEND)
        out = {}
        for k, sg in ((0, -1), (1, 1)):
            a, b = self.P[prev[1][k]], self.P[cur[1][k]]
            out[sg] = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
        sh = (-24 if prev[2] else 0) * (1 - f) + (-24 if cur[2] else 0) * f
        names = {sg: (cur[1][k] if f > 0.5 else prev[1][k]) for k, sg in ((0, -1), (1, 1))}
        return out, sh, names

    def pose(self, t, env, talking, lie, phone, look=0.0, expr="neutral"):
        x, wd, dist = self.root(t)
        hands, shoulder_dy, names = self.arm_targets(t)
        seed = sum(map(ord, self.cid))
        pose = dict(walk_dir=wd, shoulder_dy=shoulder_dy)
        # speech beats: hands lift on stressed syllables, head nods
        if talking:
            for sg in (-1, 1):
                if names[sg] in ("explain_lo", "palm_lo", "chop_lo"):
                    hx, hy = hands[sg]
                    hands[sg] = (hx, hy - 14 * env)
        # idle micro motion
        br = math.sin(t * 1.7 + seed)
        for sg in (-1, 1):
            hx, hy = hands[sg]
            hands[sg] = (hx + 4 * br, hy + 6 * math.sin(t * 1.3 + seed + sg))
        if wd:
            ph = dist / (STRIDE * self.s) * math.pi
            for sg in (-1, 1):
                if names[sg] in ("rest", "pocket", "clasp", "cross", "hip", "swing"):
                    sw = math.sin(ph + (0 if sg < 0 else math.pi)) * 110 * wd
                    hands[sg] = (self.sh + sg * sw, 890 - 25 * abs(math.sin(ph)))
            feet = {}
            for k, sg in enumerate((-1, 1)):
                p = ph + k * math.pi
                fx = math.sin(p) * 105 * wd
                lift = max(0.0, math.cos(p)) * 60
                feet[sg] = (fx + sg * (62 if not self.female else 52), 1588 - lift)
            pose["feet"] = feet
            pose["bob"] = -abs(math.sin(ph)) * 14
            pose["lean"] = 0.035 * wd
            pose["hem_sway"] = math.sin(ph) * 22
        # lie tell: character's left hand (+1 side) to the left ear
        if lie > 0:
            a = hands[1]
            e = self.P["ear"]
            hands[1] = (a[0] + (e[0] - a[0]) * lie, a[1] + (e[1] - a[1]) * lie)
        if phone > 0:
            a = hands[-1]
            e = self.P["ear"]
            hands[-1] = (a[0] + (e[0] - a[0]) * phone, a[1] + (e[1] - a[1]) * phone)
            pose["phone"] = (-1,) if phone > 0.6 else ()
        pose["hands"] = hands
        pose["open"] = tuple(sg for sg in (-1, 1) if names[sg] in OPEN and not (sg == 1 and lie > 0.5))
        # ---------------- head
        tilt = 0.025 * math.sin(t * 0.9 + seed)
        hdy = 3 * math.sin(t * 1.7 + seed)            # breathing
        if not talking and not wd and abs(look) < 0.3:   # idle glances
            g = [v for (gt, v) in self.glances if gt <= t]
            if g:
                look = look + g[-1]
        hdx = 16 * look                                # turn toward what they look at
        tilt += 0.05 * look
        if talking:
            for (bt, w, k) in self.beats:
                if 0 <= t - bt < 0.6:
                    u = (t - bt) / 0.6
                    imp = math.sin(math.pi * u) * w
                    hdy += 13 * imp                    # nod down on the stressed word
                    tilt += (0.06 if k % 2 else -0.06) * imp
            tilt += 0.03 * env * math.sin(t * 5.0 + seed)
        for nt in self.nods:                            # listening: small double nod
            if 0 <= t - nt < 0.9:
                u = (t - nt) / 0.9
                hdy += 11 * abs(math.sin(2 * math.pi * u))
        mood = {"sad": (18, 0.07), "cry": (24, 0.09), "shock": (-14, -0.02), "fear": (-10, 0.03),
                "angry": (8, -0.03), "smirk": (0, 0.08), "cold": (-4, -0.04), "tender": (6, 0.08),
                "worry": (8, 0.05)}.get(expr, (0, 0))
        hdy += mood[0]
        tilt += mood[1] * (1 if seed % 2 else -1)
        if wd:
            hdx += 10 * wd
        pose["tilt"] = tilt
        pose["head_dy"] = hdy
        pose["head_dx"] = hdx
        pose["look"] = look
        if not wd:
            pose["lean"] = 0.006 * math.sin(t * 0.8 + seed)   # weight shift
            pose["feet"] = {-1: (-102 + 6 * math.sin(t * 0.8 + seed), 1588), 1: (102, 1588)} if not self.female else \
                {-1: (-80, 1588), 1: (80, 1588)}
        if self.seated:                              # wheelchair: no weight shift, no feet
            pose.update(seated=True, lean=0.0, bob=0.0)
            pose.pop("feet", None)
        return x, pose
