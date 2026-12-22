"""Timing of a part. build(part) -> dict(total, shots=[{kind,start,end,ep,...,events}], says, sfx, holds, moods, chapters)"""
import os, sys
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import script, voices  # noqa: E402

FPS = 24
TARGET = 510.0


def build(part, eps=None, target=TARGET, strict=True):
    p = script.parse()[part]
    chs = [c for c in p["chapters"] if not eps or c["ep"] in eps]
    # a list of (duration, weight): weight says how much of the spare time that gap may take
    T, shots, says, sfx, holds, moods, chapters = [], [], [], [], [], [], []

    def gap(d, w=1.0):
        T.append((d, w))

    for ci, c in enumerate(chs):
        chapters.append({"ep": c["ep"], "title": c["title"], "at": len(T)})
        first = True
        prev = None
        for it in c["items"]:
            k = it["k"]
            if k in ("shot", "insert"):
                shots.append({**it, "ep": c["ep"], "at": len(T)})
                gap((2.2 if first else .28) if k == "shot" else (1.3 if first else .45), 2.2 if first else .9)
                first = False
            elif k == "say":
                f = voices.path(it, part, c["ep"])
                if os.path.exists(f):
                    n = sf.info(f)
                    d = n.frames / n.samplerate
                elif strict:
                    raise FileNotFoundError(f"{c['ep']} {it['who']}: {it['text'][:50]}")
                else:
                    d = .4 + len(it["text"].split()) / 2.5
                if prev == "say":
                    gap(.22, .8)
                says.append({**it, "ep": c["ep"], "file": f, "at": len(T), "d": d, "shot": len(shots) - 1})
                T.append((d, 0))
                gap(.12, .35)
            elif k == "hold":
                holds.append({"at": len(T), "tense": it["tense"], "ep": c["ep"]})
                gap(it["d"], .8 * it["d"])
            elif k == "sfx":
                sfx.append({"name": it["name"], "at": len(T), "ep": c["ep"], "shot": len(shots) - 1})
                gap(.9 if it["name"] == "sting" else .35, .2)
            elif k == "music":
                moods.append({"mood": it["mood"], "at": len(T), "ep": c["ep"]})
            prev = k
        gap(.5, .8)
    natural = sum(d for d, _ in T)
    if target:
        spare = target - natural
        W = sum(w for _, w in T)
        if spare >= 0:
            T = [(d + spare * w / W, w) for d, w in T]
        else:   # shrink silent gaps only, never below a third
            soft = sum(d for d, w in T if w)
            f = max(.34, 1 + spare / soft)
            T = [(d * (f if w else 1), w) for d, w in T]
    t = np.concatenate([[0], np.cumsum([d for d, _ in T])])
    total = float(t[-1])
    for L in (says, sfx, holds, moods, chapters, shots):
        for e in L:
            e["start"] = float(t[e["at"]])
    for h in holds:
        h["end"] = float(t[h["at"] + 1])
    for a, b in zip(shots, shots[1:] + [None]):
        a["start"] = round(a["start"] * FPS) / FPS
        a["end"] = round(b["start"] * FPS) / FPS if b else total
    for s in says:
        s["end"] = s["start"] + s["d"]
    return dict(part=part, title=p["title"], total=total, natural=natural, shots=shots, says=says, sfx=sfx, holds=holds, moods=moods,
                chapters=chapters)
