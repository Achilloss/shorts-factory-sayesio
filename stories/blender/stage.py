"""Stage: turns a scene of the script (stories/unplugged) into posed figures, lip-sync, props and camera moves.

Everything is a function of the time inside a beat, so a frame can be rendered alone and nobody pops or slides.
Acts for one figure (time first, may be "L0", "L1e+0.2", "end-1"):
  ("at", x, y, yaw[, z])      placed there from the start of the beat        ("sit", x, y, yaw, seat_z)  ("lie", x, y, yaw, z)
  ("walk", t, [(x, y)..], speed[, {"run":1, "face":yaw}])                     ("turn", t, yaw[, dur])
  ("look", t, target[, dur])  target = figure, (x, y, z), None                ("g", t, gesture, dur[, amount])
  ("mood", t, name)           ("hide", t) ("show", t)                         ("up", t, z, dur)
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "unplugged"))
import anim  # noqa: E402
import cast  # noqa: E402
import cast_unplugged as U  # noqa: E402
import world as W  # noqa: E402
from anim import lerp, smooth, yaw_to  # noqa: E402
from dsl import FPS, at, tags  # noqa: E402

PI = math.pi
MOODS = {  # mouth at rest, small talk, big talk, brows, eyes
    "neutral": ("neutral", "talk1", "talk2", "neutral", "open"),
    "happy": ("smile", "talk1", "smile1", "soft", "open"),
    "joy": ("big_smile", "smile1", "big_smile", "raised", "happy"),
    "sad": ("frown", "talk1", "talk1", "sad", "open"),
    "cry": ("frown", "talk1", "talk2", "sad", "closed"),
    "angry": ("frown", "talk1", "talk2", "angry", "open"),
    "furious": ("frown", "talk2", "shout", "angry", "wide"),
    "fear": ("open", "talk1", "talk2", "sad", "wide"),
    "surprise": ("open", "talk1", "talk2", "raised", "wide"),
    "smug": ("smile", "talk1", "smile1", "angry", "open"),
    "focus": ("flat", "talk1", "talk2", "angry", "open"),
    "worry": ("flat", "talk1", "talk2", "sad", "open"),
    "tense": ("flat", "talk1", "talk1", "raised", "open"),
    "blank": ("smile", "smile1", "smile1", "neutral", "wide"),
    "asleep": ("neutral", "talk1", "talk1", "soft", "closed"),
    "down": ("flat", "talk1", "talk1", "sad", "down"),
    "shy": ("smile", "talk1", "smile1", "soft", "down"),
    "grin": ("grin", "talk1", "grin", "raised", "wide"),
    "love": ("smile", "talk1", "smile1", "soft", "open"),
    "calm": ("smile", "talk1", "talk2", "soft", "open"),
}
TAG_MOOD = {"happy": "happy", "laugh": "joy", "chuckle": "happy", "angry": "angry", "furious": "furious", "fear": "fear",
            "crying": "cry", "sad": "sad", "whispering": "tense", "surprised": "surprise", "gasp": "surprise",
            "sarcastic": "smug", "sigh": "worry", "dramatic": "focus"}


def wrap(a):
    return (a + PI) % (2 * PI) - PI


# ---------------------------------------------------------------- gestures
def _g(name, t, d, amt):
    """Target pose of a gesture at its local time t. Arms: x<0 swings forward/up; y opens to the side."""
    s = math.sin
    if name == "point":
        return dict(arm_r=(-1.5, 0, 0.0), torso=(0.04, 0, 0.12))
    if name == "point_l":
        return dict(arm_l=(-1.5, 0, 0.0), torso=(0.04, 0, -0.12))
    if name == "pointup":
        return dict(arm_r=(-2.5, 0, 0.1))
    if name == "wave":
        return dict(arm_r=(-2.7, 0.25 + 0.22 * s(t * 11), 0))
    if name == "shrug":
        return dict(arm_l=(-0.75, -0.55, 0), arm_r=(-0.75, 0.55, 0), head=(0, 0.12, 0))
    if name == "handsup":
        return dict(arm_l=(-2.95, 0, 0), arm_r=(-2.95, 0, 0))
    if name == "halfup":
        return dict(arm_l=(-1.9, -0.25, 0), arm_r=(-1.9, 0.25, 0))
    if name == "open":
        return dict(arm_l=(-0.9, -0.5 - 0.06 * s(t * 3), 0), arm_r=(-0.9, 0.5 + 0.06 * s(t * 3), 0))
    if name == "hold":
        return dict(arm_r=(-1.25, 0, 0))
    if name == "hold_l":
        return dict(arm_l=(-1.25, 0, 0))
    if name == "hold2":
        return dict(arm_l=(-1.2, 0, -0.12), arm_r=(-1.2, 0, 0.12))
    if name == "read":
        return dict(arm_l=(-1.15, 0, -0.16), arm_r=(-1.15, 0, 0.16), head=(0.12, 0, 0))
    if name == "ear":
        return dict(arm_l=(-2.62, -0.04, 0), head=(0.05, 0.1, 0))
    if name == "ear_r":
        return dict(arm_r=(-2.62, 0.04, 0), head=(0.05, -0.1, 0))
    if name == "hush":
        return dict(arm_r=(-1.72, 0, 0.34))
    if name == "slam":
        k = -2.2 if t < 0.28 else lerp(-2.2, -1.05, smooth((t - 0.28) / 0.09))
        return dict(arm_l=(k, 0, 0.05), arm_r=(k, 0, -0.05), torso=(0.05 if t < 0.28 else 0.22, 0, 0), snap=0.12)
    if name == "bang":
        return dict(arm_r=(-1.75 + 0.35 * abs(s(t * 9)), 0, 0), arm_l=(-1.75 + 0.35 * abs(s(t * 9 + 1.5)), 0, 0), torso=(0.1, 0, 0))
    if name == "laugh":
        b = abs(s(t * 10.5)) * max(0.25, 1 - t / max(d, 0.1))
        return dict(torso=(-0.07 + 0.09 * b, 0, 0), head=(-0.16 + 0.1 * b, 0, 0), arm_l=(-0.35 - 0.15 * b, -0.1, 0),
                    arm_r=(-0.35 - 0.15 * b, 0.1, 0), hip=0.05 * b)
    if name == "nod":
        return dict(head=(0.2 * max(0, s(t * 8)), 0, 0))
    if name == "shake":
        return dict(head=(0, 0, 0.3 * s(t * 8.5)))
    if name == "hug":
        return dict(arm_l=(-1.35, 0, -0.42), arm_r=(-1.35, 0, 0.42), torso=(0.08, 0, 0))
    if name == "type":
        return dict(arm_l=(-1.12 + 0.07 * s(t * 17), 0, -0.1), arm_r=(-1.12 + 0.07 * s(t * 17 + 2), 0, 0.1), head=(0.12, 0, 0))
    if name == "push":
        return dict(arm_l=(-1.5, 0, 0.05), arm_r=(-1.5, 0, -0.05), torso=(0.16, 0, 0))
    if name == "cower":
        return dict(arm_l=(-2.1, 0, -0.3), arm_r=(-2.1, 0, 0.3), torso=(0.2, 0, 0), head=(0.3, 0, 0), hip=-0.12)
    if name == "facepalm":
        return dict(arm_r=(-2.0, 0, 0.45), head=(0.4, 0, 0))
    if name == "kneel":     # down on both knees, picking small things up one by one
        k = 0.5 + 0.5 * s(t * 2.6)
        return dict(leg_l=(1.52, 0, 0), leg_r=(1.52, 0, 0), hip=-1.46, torso=(0.16, 0, 0), head=(0.3 - 0.12 * k, 0, 0), arm_r=(-0.5 - 0.62 * k, 0, 0.12), arm_l=(-0.5 - 0.62 * (1 - k), 0, -0.12))
    if name == "droop":
        return dict(torso=(0.14, 0, 0), head=(0.42, 0, 0), arm_l=(-0.12, 0, 0), arm_r=(-0.12, 0, 0))
    if name == "cheer":
        b = abs(s(t * 7))
        return dict(arm_l=(-2.8, -0.2 - 0.15 * b, 0), arm_r=(-2.8, 0.2 + 0.15 * b, 0), hip=0.28 * b)
    if name == "paint":
        return dict(arm_r=(-1.6 + 0.22 * s(t * 3.1), 0.16 * s(t * 2.3), 0))
    if name == "flip":
        k = -0.95 if t < 0.35 else (-1.55 if t < 0.55 else -1.2)
        return dict(arm_r=(k, 0, 0), snap=0.1)
    if name == "drink":
        return dict(arm_r=(-1.72, 0, 0.3), head=(-0.08, 0, 0))
    if name == "press":
        k = -1.3 if t < 0.12 else lerp(-1.3, -0.98, smooth((t - 0.12) / 0.07))
        return dict(arm_r=(k, 0, 0), torso=(0.05, 0, 0), snap=0.1)
    if name == "lean":
        return dict(torso=(0.2, 0, 0))
    if name == "back":
        return dict(torso=(-0.14, 0, 0), arm_l=(-0.5, -0.2, 0), arm_r=(-0.5, 0.2, 0))
    if name == "grab":
        return dict(arm_r=(-1.5, 0, 0), torso=(0.12, 0, 0.1), snap=0.12)
    if name == "plugback":    # facing us, one hand behind on the big plug
        return dict(arm_r=(1.42, 0, -0.06), torso=(0.05, 0, -0.1), snap=0.14)
    if name == "worried":     # one hand on the temple, the face stays free
        return dict(arm_l=(-2.5, 0, 0.42), head=(0.16, 0.12, 0))
    if name == "cuffed":
        return dict(arm_l=(0.5, 0, 0.35), arm_r=(0.5, 0, -0.35), head=(0.14, 0, 0))
    if name == "salute":
        return dict(arm_r=(-2.3, 0.1, 0.5))
    if name == "dance":
        return dict(arm_l=(-1.7 + 0.5 * s(t * 4), -0.3, 0), arm_r=(-1.7 - 0.5 * s(t * 4), 0.3, 0), torso=(0, 0.12 * s(t * 4), 0.1 * s(t * 2)),
                    hip=0.08 * abs(s(t * 4)))
    if name == "fiddle":
        return dict(arm_l=(-1.45, -0.2, -0.25), arm_r=(-1.35, 0, 0.6 + 0.3 * s(t * 5)), head=(0.1, 0.18, -0.3))
    if name == "stiff":
        return dict(arm_l=(0, 0, 0), arm_r=(0, 0, 0), torso=(0, 0, 0))
    raise KeyError(name)


class Figure:
    def __init__(self, key, look, opts):
        self.key = key
        self.extra = opts.pop("extra", 0)
        self.rig = U.make(key, base=look, **opts)
        self.look = self.rig["look"]
        self.seed = random.Random(key).random() * 10
        self.sc = self.rig["scale"]
        self.robot = self.look == "WARDEN"
        self.face = None
        self.env = None
        self.now = {}

    # ------------------------------------------------------------ state over time
    def compile(self, beat, acts, start, stage):
        self.beat, self.start = beat, dict(start)
        ev = []
        for a in acts:
            if a[0] in ("at", "sit", "lie"):
                self.start.update(x=a[1], y=a[2], yaw=a[3], mode={"at": "stand"}.get(a[0], a[0]), hidden=False,
                                  z=(a[4] if len(a) > 4 else 0.0) if a[0] != "sit" else 0.0,
                                  seat=a[4] if a[0] == "sit" else None)
            else:
                ev.append((at(beat, a[1]), a))
        self.ev = sorted(ev, key=lambda e: e[0])
        self.lines = [ln for ln in beat["lines"] if ln["who"] == self.key]
        self.explicit_look = any(a[0] == "look" for _, a in self.ev)

    def state(self, t):
        s = dict(self.start, moving=0.0, dist=0.0, run=False)
        for t0, a in self.ev:
            if t < t0:
                break
            k = a[0]
            if k == "walk":
                pts = [(s["x"], s["y"])] + [tuple(p) for p in a[2]]
                v = a[3]
                o = a[4] if len(a) > 4 else {}
                seg = [math.dist(p, q) for p, q in zip(pts, pts[1:])]
                Ltot = sum(seg)
                ramp = min(0.45, Ltot / v * 0.5)
                T = Ltot / v + ramp
                tau = t - t0
                if tau >= T:
                    d, sp = Ltot, 0.0
                elif tau < ramp:
                    d, sp = v * tau * tau / (2 * ramp), tau / ramp
                elif tau > T - ramp:
                    r = T - tau
                    d, sp = Ltot - v * r * r / (2 * ramp), r / ramp
                else:
                    d, sp = v * (tau - ramp / 2), 1.0

                def pos(q):
                    q = max(0.0, min(Ltot, q))
                    for (p, n), g in zip(zip(pts, pts[1:]), seg):
                        if q <= g or (p, n) == (pts[-2], pts[-1]):
                            u = 0 if g == 0 else q / g
                            return lerp(p[0], n[0], u), lerp(p[1], n[1], u)
                        q -= g
                x, y = pos(d)
                a0, a1 = pos(d - 0.9), pos(d + 0.9)
                if o.get("back"):
                    a0, a1 = a1, a0
                yaw = yaw_to(a1[0] - a0[0], a1[1] - a0[1]) if math.dist(a0, a1) > 1e-3 else s["yaw"]
                yaw = s["yaw"] + wrap(yaw - s["yaw"]) * smooth(tau / 0.35)
                if tau > T and "face" in o:
                    yaw = yaw + wrap(o["face"] - yaw) * smooth((tau - T) / 0.4)
                s.update(x=x, y=y, yaw=yaw, moving=sp, dist=d * (-1 if o.get("back") else 1), run=bool(o.get("run")), mode="stand")
            elif k == "turn":
                dur = a[3] if len(a) > 3 else 0.5
                s["yaw"] = s["yaw"] + wrap(a[2] - s["yaw"]) * smooth((t - t0) / dur)
            elif k == "stand":
                s["mode"] = "stand"
            elif k == "up":
                s["z"] = lerp(s["z"], a[2], smooth((t - t0) / a[3]))
            elif k == "mood":
                s["mood"] = a[2]
            elif k == "hide":
                s["hidden"] = True
            elif k == "show":
                s["hidden"] = False
        return s

    def head_pos(self, s):
        z = s["z"] + (4.7 * self.sc if s["mode"] != "sit" else (s["seat"] or 2) + 3.2 * self.sc)
        return s["x"], s["y"], z

    # ------------------------------------------------------------ posing
    def speaking(self, t):
        for ln in self.lines:
            if ln["t0"] - 0.05 <= t <= ln["t1"] + 0.02:
                env = ln["v"].get("env")
                if env:
                    i = int((t - ln["t0"]) * FPS)
                    return ln, env[max(0, min(len(env) - 1, i))]
                return ln, 0.5 + 0.5 * math.sin(t * 19)
        return None, 0.0

    def pose(self, t, stage):
        s = self.state(t)
        r, sc = self.rig, self.sc
        self.now = s
        hid = s.get("hidden", False)
        if hid != self.start.get("_hid"):
            pass
        r["root"].scale = (1e-4,) * 3 if hid else (1, 1, 1)
        if hid:
            return
        tt = t + stage.clock + self.seed
        ln, lvl = self.speaking(t)
        tg = tags(ln["text"]) if ln else []
        mood = s.get("mood", "neutral")
        for q in self.lines:  # the emotion of the line stays on the face a moment after it
            if q["t0"] - 0.15 <= t <= q["t1"] + 0.7:
                for w in tags(q["text"]):
                    mood = TAG_MOOD.get(w, mood)
                mood = q.get("mood", mood)
        P = {k: [0.0, 0.0, 0.0] for k in ("arm_l", "arm_r", "leg_l", "leg_r", "torso", "head")}
        hip = 2.0 * sc
        z = s["z"]
        if s["mode"] == "sit":
            for k in ("leg_l", "leg_r"):
                P[k][0] = -PI / 2 + 0.05
            hip = s["seat"] + 0.5 * sc
            P["arm_l"][0] = P["arm_r"][0] = -0.55
        elif s["mode"] == "lie":
            pass
        elif s["moving"] > 0:
            run = s["run"]
            stride = anim.STRIDE * sc * (1.5 if run else 1.0)
            ph = s["dist"] / stride * math.tau
            am = (0.74 if run else 0.55) * (0.35 + 0.65 * s["moving"])
            w = math.sin(ph)
            P["leg_l"][0], P["leg_r"][0] = am * w, -am * w
            P["arm_l"][0], P["arm_r"][0] = -am * (1.25 if run else 0.8) * w, am * (1.25 if run else 0.8) * w
            if self.robot:
                P["arm_l"][0] *= 0.5; P["arm_r"][0] *= 0.5
            hip += abs(math.cos(ph)) * 0.08 * sc * (1.8 if run else 1.0)
            P["torso"] = [(0.2 if run else 0.03) * s["moving"], 0, 0.04 * w]
        if s["mode"] != "lie":
            br = math.sin(tt * 1.7)
            hip += 0.008 * br
            if not self.robot:
                P["torso"][2] += 0.012 * math.sin(tt * 0.6)
                P["arm_l"][0] += 0.03 * br; P["arm_r"][0] += 0.03 * math.sin(tt * 1.7 + 1)
                P["arm_l"][1] -= 0.04; P["arm_r"][1] += 0.04
                P["head"][0] += 0.02 * math.sin(tt * 0.9); P["head"][2] += 0.03 * math.sin(tt * 0.47)
        # talking body language: louder and angrier lines move more
        if ln and not self.robot:
            big = 1.7 if {"angry", "furious"} & set(tg) else 0.5 if {"whispering", "sad", "crying"} & set(tg) else 1.0
            u = min(1, (t - ln["t0"]) / 0.3) * min(1, max(0, ln["t1"] - t) / 0.3)
            still = s["moving"] > 0.2 or s["mode"] == "lie"
            if not still and ln.get("hands", True):
                P["arm_r"][0] += -u * big * (0.32 + 0.2 * math.sin(tt * 3.3))
                P["arm_l"][0] += -u * big * (0.2 + 0.2 * math.sin(tt * 2.6 + 1.3))
                P["arm_r"][1] += u * big * 0.08; P["arm_l"][1] -= u * big * 0.08
            P["head"][0] += u * big * 0.055 * math.sin(tt * 5.1) * (0.4 + lvl)
            P["head"][2] += u * big * 0.045 * math.sin(tt * 2.2)
            P["torso"][0] += u * (0.07 if big > 1 else 0.02)
        # look at: blend from one target to the next
        yaw_h, pit = self.look_angle(t, s, stage)
        if self.key in stage.main and stage.beat["cam"]["kind"] in ("two", "fix", "orb") and s["mode"] != "lie":
            hx, hy, _ = self.head_pos(s)      # stage cheat: a pure profile opens up a little toward the camera
            dc = wrap(yaw_to(stage.cam_loc.x - hx, stage.cam_loc.y - hy) - (s["yaw"] + yaw_h))
            if 0.75 < abs(dc) < 2.3:
                yaw_h += math.copysign(min(0.55, abs(dc) - 0.75), dc)
        P["head"][2] += yaw_h
        P["head"][0] += pit
        # gestures over everything else
        for t0, a in self.ev:
            if a[0] != "g":
                continue
            d = at(self.beat, a[3]) - (t0 if isinstance(a[3], str) else 0.0)
            tau = t - t0
            if not 0 <= tau <= d + 0.35:
                continue
            G = _g(a[2], tau, d, a[4] if len(a) > 4 else 1.0)
            snap = G.pop("snap", 0.26)
            w = smooth(tau / snap) * (1 - smooth((tau - d) / 0.35))
            hip += G.pop("hip", 0.0) * w * sc
            for k, v in G.items():
                for i in range(3):
                    if k in ("head", "torso"):
                        P[k][i] += v[i] * w
                    else:
                        P[k][i] = lerp(P[k][i], v[i], w)
        if s["mode"] == "lie":
            r["root"].location = (s["x"], s["y"], z)
            r["root"].rotation_euler = (-PI / 2, 0, s["yaw"])
        else:
            r["root"].location = (s["x"], s["y"], z)
            r["root"].rotation_euler = (0, 0, s["yaw"])
        r["hip"].location = (0, 0, hip)
        for k, v in P.items():
            r[k].rotation_euler = v
        if not self.robot and r.get("face"):
            self.set_face(t, tt, mood, lvl if ln else None)

    def look_angle(self, t, s, stage):
        ev = [(t0, a[2], a[3] if len(a) > 3 else 0.4) for t0, a in self.ev if a[0] == "look"]
        if not self.explicit_look and stage.beat["auto"] and self.key in stage.main:
            for ln in stage.beat["lines"]:
                if ln["who"] == self.key:
                    to = ln.get("to") or stage.partner(self.key)
                    ev.append((ln["t0"] - 0.2, to, 0.35))
                elif ln["who"] in stage.main:
                    ev.append((ln["t0"] + 0.12 + 0.03 * self.seed, ln["who"], 0.4))
        ev.sort(key=lambda e: e[0])

        def ang(target):
            if target is None:
                return 0.0, 0.0
            if isinstance(target, str):
                f = stage.fig.get(target)
                if f is None or not f.now or f is self:
                    return 0.0, 0.0
                tx, ty, tz = f.head_pos(f.now)
            else:
                tx, ty, tz = target
            x, y, z = self.head_pos(s)
            dx, dy = tx - x, ty - y
            if math.hypot(dx, dy) < 0.2:
                return 0.0, 0.0
            a = wrap(yaw_to(dx, dy) - s["yaw"])
            if abs(a) > 2.2:
                a = 0.0
            return max(-1.05, min(1.05, a)), max(-0.5, min(0.36, -math.atan2(tz - z, math.hypot(dx, dy))))
        cur = ang(self.start.get("look"))
        for t0, tgt, d in ev:
            if t < t0:
                break
            n = ang(tgt)
            u = smooth((t - t0) / d)
            cur = (lerp(cur[0], n[0], u), lerp(cur[1], n[1], u))
        return cur

    def set_face(self, t, tt, mood, lvl):
        rest, a, b, brows, eyes = MOODS[mood]
        mouth = rest if lvl is None or lvl < 0.16 else (a if lvl < 0.5 else b)
        if eyes in ("open", "wide", "lookl", "lookr"):
            period = 3.1 + 0.27 * (self.seed % 5)
            if (tt % period) < 0.125:
                eyes = "closed"
        f = (mouth, brows, eyes)
        if f != self.face:
            self.face = f
            cast.set_face(self.rig, self.look, mouth=mouth, brows=brows, eyes=eyes)

    def end_state(self):
        s = self.state(self.beat["len"] + 5.0)
        lk = [a[2] for _, a in self.ev if a[0] == "look"]
        s["look"] = lk[-1] if lk else (self.start.get("look") if self.explicit_look else None)
        return {k: s[k] for k in ("x", "y", "z", "yaw", "mode", "seat", "mood", "hidden", "look") if k in s}


class Stage:
    """One scene: the set, its figures and the beats. `goto(beat)` then `update(t)`."""

    def __init__(self, scene, sets):
        self.scene = scene
        self.sets = sets
        self.props = getattr(sets, "set_" + scene["set"])(**scene["args"]) or {}
        self.fig = {}
        self.main = []
        for c in scene["cast"]:
            key, look, opts = c if isinstance(c, (tuple, list)) else (c, None, {})
            self.fig[key] = Figure(key, look, dict(opts))
            if not dict(opts).get("extra") and not key.startswith(("X_",)):
                self.main.append(key)
        self.cam = W.camera((0, -10, 5), (0, 0, 4), lens=35)
        self.keyl = W.area((0, 0, -900), (0, 0, 0), 0.0, 6.0, (1, 1, 1))
        self.clock = 0.0
        for f in self.fig.values():
            f.start0 = dict(x=0, y=-500, z=0, yaw=0, mode="stand", seat=None, mood="neutral", hidden=True, look=None)
        dyn = [f.rig["root"] for f in self.fig.values()]

        def walk(v):
            if isinstance(v, bpy.types.Object):
                dyn.append(v)
            elif isinstance(v, dict):
                for x in v.values():
                    walk(x)
            elif isinstance(v, (list, tuple)):
                for x in v:
                    walk(x)
        walk(self.props)
        W.freeze_static(dyn)
        # where everybody is when each beat starts
        st = {k: f.start0 for k, f in self.fig.items()}
        self.starts = {}
        clock = 0.0
        for b in scene["beats"]:
            self.beat = b
            self.starts[b["id"]] = (clock, {k: dict(v) for k, v in st.items()})
            for k, f in self.fig.items():
                f.compile(b, b["acts"].get(k, ()), st[k], self)
                st[k] = f.end_state()
            clock += b["len"]

    def partner(self, key):
        for ln in self.beat["lines"]:
            if ln["who"] != key and ln["who"] in self.main:
                return ln["who"]
        for k in self.main:
            if k != key and not self.fig[k].start.get("hidden"):
                return k
        return None

    def goto(self, beat):
        self.beat = beat
        self.clock, st = self.starts[beat["id"]]
        for k, f in self.fig.items():
            f.compile(beat, beat["acts"].get(k, ()), st[k], self)
        for f in self.fig.values():
            f.now = f.state(0.0)
        self.fn = getattr(self.sets, beat["fn"]) if beat["fn"] else None
        self.cam_setup()

    def T(self, ref):
        return at(self.beat, ref)

    def pos(self, who, t=0.0, z=None):
        s = self.fig[who].state(t)
        x, y, hz = self.fig[who].head_pos(s)
        return Vector((x, y, hz if z is None else z)), s["yaw"]

    # ------------------------------------------------------------ camera
    def cam_setup(self):
        c = self.beat["cam"]
        k, a, o = c["kind"], c["a"], dict(c["k"])
        lens = o.get("lens", 35)
        push = o.get("push", 0.06)
        when = self.T(o.get("when", 0.0))
        T = self.beat["len"]
        if k == "fix":
            p0, l0 = Vector(a[0]), Vector(a[1])
            p1 = Vector(a[2]) if len(a) > 2 else p0
            l1 = Vector(a[3]) if len(a) > 3 else l0

            def f(t, u):
                return p0.lerp(p1, u), l0.lerp(l1, u)
        elif k == "cu":
            p, yaw = self.pos(a[0], when)
            d, ang, h = o.get("d", 7.5), math.radians(o.get("ang", 18)), o.get("h", 0.15)
            dr = Vector((math.sin(yaw + ang), -math.cos(yaw + ang), 0))
            look = p + Vector((0, 0, o.get("lz", -0.55))) + Vector((-dr.y, dr.x, 0)) * o.get("off", 0.0)

            def f(t, u):
                dd = d * (1 - push * u)
                a2 = o.get("arc", 0.0) * u
                v = Vector((math.sin(yaw + ang + a2), -math.cos(yaw + ang + a2), 0))
                return look + v * dd + Vector((0, 0, h + 0.4)), look
        elif k == "two":
            p, _ = self.pos(a[0], when)
            q, _ = self.pos(a[1], when)
            mid = (p + q) / 2
            ab = (q - p); ab.z = 0
            ab.normalize()
            n = Vector((ab.y, -ab.x, 0)) * o.get("side", 1)
            r = math.radians(o.get("ang", 0))
            n = Vector((n.x * math.cos(r) - n.y * math.sin(r), n.x * math.sin(r) + n.y * math.cos(r), 0))
            d, h = o.get("d", 12), o.get("h", 0.6)
            look = mid + Vector((0, 0, o.get("lz", -0.9)))
            slide = Vector((-n.y, n.x, 0)) * o.get("slide", 0.0)

            def f(t, u):
                return look + n * d * (1 - push * u) + slide * (u - 0.5) + Vector((0, 0, h + 0.5)), look
        elif k == "ots":
            p, _ = self.pos(a[0], when)
            q, _ = self.pos(a[1], when)
            v = (q - p); v.z = 0
            v.normalize()
            n = Vector((-v.y, v.x, 0)) * o.get("side", 1)
            loc = p - v * o.get("d", 4.0) + n * o.get("off", 2.1) + Vector((0, 0, o.get("h", 0.9)))
            look = q + Vector((0, 0, -0.45))

            def f(t, u):
                return loc.lerp(look, push * 0.6 * u), look
        elif k == "fol":
            off, lk = Vector(a[1]), Vector(a[2])
            off2 = Vector(a[3]) if len(a) > 3 else off

            def f(t, u):
                q = Vector((0, 0, 0))
                for i in range(5):  # a little lag, like an operator following
                    s = self.fig[a[0]].state(max(0, t - o.get("lag", 0.0) + (i - 2) * 0.12))
                    q += Vector((s["x"], s["y"], s["z"]))
                q /= 5
                return q + off.lerp(off2, u), q + lk
        elif k == "orb":
            c0 = Vector(a[0])
            r0, h0, a0, a1 = a[1], a[2], math.radians(a[3]), math.radians(a[4])
            r1 = o.get("r1", r0); h1 = o.get("h1", h0)

            def f(t, u):
                an = lerp(a0, a1, u)
                return c0 + Vector((math.sin(an) * lerp(r0, r1, u), -math.cos(an) * lerp(r0, r1, u), lerp(h0, h1, u))), c0
        else:
            raise KeyError(k)
        self.cam_f, self.lens = f, (lens, o.get("lens1", lens))
        self.ease = o.get("ease", "smooth")
        ks = self.beat["key"] if self.beat["key"] is not None else self.scene["key"]
        if ks:
            loc, look = f(0, 0)
            v = (loc - look); v.z = 0
            v.normalize()
            sd = ks[2] if len(ks) > 2 else 0.7
            v2 = Vector((v.x * math.cos(sd) - v.y * math.sin(sd), v.x * math.sin(sd) + v.y * math.cos(sd), 0))
            self.key_off = v2 * 9 + Vector((0, 0, 5.5))
            self.keyl.data.energy = ks[0]
            self.keyl.data.color = [c / 255 for c in ks[1]]
        else:
            self.key_off = None
            self.keyl.data.energy = 0.0

    def ai_glow(self, t):
        """Earpieces breathe softly and light up while Solace speaks."""
        k = 0.0
        for ln in self.beat["lines"]:
            if ln["who"] == "SOLACE" and not ln.get("room") and ln["t0"] <= t <= ln["t1"]:
                env = ln["v"].get("env") or [0.6]
                k = 0.35 + env[min(len(env) - 1, int((t - ln["t0"]) * FPS))]
        gone = (self.scene["set"], self.scene["args"].get("mode")) in (("tower", "off"), ("center", "dark"), ("roof", "blackout"), ("seaside", "dawn"), ("seaside", "day"))
        for f in self.fig.values():
            if f.rig["ear"] and not f.now.get("hidden"):
                U.set_emit(f.rig["ear"], strength=0.0 if gone else 5.0 + 1.5 * math.sin((t + self.clock) * 2.0) + 26.0 * k)

    def update(self, t):
        T = self.beat["len"]
        for f in self.fig.values():
            f.now = f.state(t)
        self.cam_loc = self.cam_f(t, t / max(T, 0.01))[0]
        for f in self.fig.values():
            f.pose(t, self)
        self.ai_glow(t)
        if hasattr(self.sets, "tick_" + self.scene["set"]):
            getattr(self.sets, "tick_" + self.scene["set"])(self, t + self.clock)
        self.cam_over = None
        if self.fn:
            self.fn(self, t, T)
        u = t / max(T, 0.01)
        u = lerp(u, smooth(u), 0.6) if self.ease == "smooth" else u
        loc, look = self.cam_over or self.cam_f(t, u)
        sh = self.beat["shake"]
        if sh:
            q = t + self.clock
            loc = loc + Vector((math.sin(q * 9.1) + 0.6 * math.sin(q * 15.7), math.sin(q * 7.7 + 1), math.sin(q * 11.3 + 2) + 0.5 * math.sin(q * 19))) * sh * 0.09
            look = look + Vector((math.sin(q * 6.3 + 3), 0, math.sin(q * 8.9 + 4))) * sh * 0.06
        W.aim(self.cam, loc, look)
        self.cam.data.lens = lerp(self.lens[0], self.lens[1], u)
        if self.key_off is not None:
            self.keyl.location = look + self.key_off
            self.keyl.rotation_euler = (-self.key_off).to_track_quat("-Z", "Y").to_euler()
