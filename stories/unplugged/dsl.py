"""Tiny language for the long-form story: an episode is a list of scenes, a scene is one place with one
cast, a beat is one camera set-up with its lines and actions. No Blender in here, so the voice, render and
edit steps all read the same script and agree on every start time.
"""
import hashlib
import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CACHE = os.path.join(ROOT, "cache", "unplugged")
FPS = 24


def S(id, set, cast, beats, music=None, amb=(), grade="day", ver=1, args=None, key=None):
    return dict(id=id, set=set, cast=cast, beats=beats, music=music, amb=list(amb), grade=grade, ver=ver,
                args=args or {}, key=key)


def B(id, cam, lines=(), acts=None, dur=0.0, lead=0.3, tail=0.5, fx=(), fn=None, key=None, auto=True, ver=1,
      music=None, cut="cut", shake=0.0, label=None):
    return dict(id=id, cam=cam, lines=list(lines), acts=acts or {}, dur=dur, lead=lead, tail=tail, fx=list(fx), fn=fn,
                key=key, auto=auto, ver=ver, music=music, cut=cut, shake=shake, label=label)


def L(who, text, gap=0.28, **o):
    """One spoken line. Emotion tags in square brackets steer the voice and the face, and never reach the captions."""
    return dict(who=who, text=text, gap=gap, **o)


def cam(kind, *a, **k):
    return dict(kind=kind, a=list(a), k=k)


TAG = re.compile(r"\[([a-z ]+)\]\s*")


def caption(text):
    return re.sub(r"\s+", " ", TAG.sub("", text)).strip()


def tags(text):
    return TAG.findall(text)


def line_key(ln):
    return hashlib.sha1(json.dumps([ln["who"], ln["text"], ln.get("seed", 0), ln.get("speed", 1.0)]).encode()).hexdigest()[:16]


def voice_dir():
    d = os.path.join(CACHE, "voice")
    os.makedirs(d, exist_ok=True)
    return d


def voice_info(ln):
    p = os.path.join(voice_dir(), line_key(ln) + ".json")
    if os.path.exists(p):
        return json.load(open(p))
    n = len(caption(ln["text"]).split())
    return dict(dur=0.45 + n / 2.7, env=None, words=None, guess=True)


def timeline(ep):
    """Add t0/dur to every beat and line. Returns the total length in seconds."""
    t = 0.0
    for sc in ep["scenes"]:
        sc["t0"] = t
        for b in sc["beats"]:
            b["t0"] = t
            x = b["lead"]
            for ln in b["lines"]:
                v = voice_info(ln)
                x = max(0.0, x + ln.get("pre", 0.0))
                ln["t0"], ln["t1"], ln["v"] = x, x + v["dur"], v
                x = ln["t1"] + ln["gap"]
            end = (b["lines"][-1]["t1"] if b["lines"] else 0.0) + b["tail"]
            b["len"] = math.ceil(max(end, b["dur"]) * FPS) / FPS
            t += b["len"]
        sc["t1"] = t
    ep["len"] = t
    return t


def at(b, ref):
    """Seconds inside a beat: a number, "L0" (start of line 0), "L0e" (its end), "end", each with +x / -x."""
    if isinstance(ref, (int, float)):
        return float(ref)
    m = re.fullmatch(r"(L(\d+)(e?)|end)([+-][\d.]+)?", ref)
    base = b["len"] if m[1] == "end" else b["lines"][int(m[2])]["t1" if m[3] else "t0"]
    return base + float(m[4] or 0)
