"""Timing of a part. build(part) -> dict(total, shots=[{kind,start,end,ep,...,events}], says, sfx, holds, moods, chapters)"""
import os, sys
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import script, voices  # noqa: E402

FPS = 24
TARGET = 510.0


def cover(shots, says):
    """coverage: long takes are cut on the lines, to the person who speaks or to another size of the same scene"""
    out = []
    for sh in shots:
        d = sh["end"] - sh["start"]
        mine = [s for s in says if sh["start"] - .05 <= s["start"] < sh["end"]]
        if sh["k"] != "shot" or d < 5.5:
            out.append(sh)
            continue
        ppl = sh["people"]
        cuts = [(sh["start"], sh)]
        still = lambda p: {**p, "flags": [f for f in p["flags"] if f != "walk"]}
        n = 0
        for s in mine:
            t = round((s["start"] - .10) * FPS) / FPS
            if t - cuts[-1][0] < 2.6 or sh["end"] - t < 1.7:
                continue
            seen = next((p for p in ppl if p["id"] == s["who"]), None)
            on = not s["vo"] and not {"phone", "rec", "off"} & set(s["flags"])
            cur = cuts[-1][1]
            if len(ppl) > 1:
                if on and seen:
                    if len(cur["people"]) == 1 and cur["people"][0]["id"] == s["who"]:
                        continue
                    nw = dict(people=[still({**seen, "pos": "C", "side": seen["pos"], "expr": s["expr"]})], size="ms", move="push")
                elif len(cur["people"]) == 1 or t - cuts[-1][0] > 6:
                    if len(cur["people"]) == 1:
                        nw = dict(people=[still(p) for p in ppl], size="two" if sh["size"] != "two" else "wide", move="drift")
                    else:       # the one who listens to the inner voice, or hears the line
                        q = next((p for p in ppl if p["id"] == "jason"), ppl[-1])
                        nw = dict(people=[still({**q, "pos": "C", "side": q["pos"]})], size="ms", move="push")
                else:
                    continue
            else:
                if t - cuts[-1][0] < 4.2:
                    continue
                nw = dict(people=[still(ppl[0])], size={"est": "two", "wide": "ms", "two": "ms", "ms": "two"}.get(cur["size"], "ms"), move=("drift", "push")[n % 2])
            n += 1
            cuts.append((t, {**sh, **nw}))
        for i, (t, q) in enumerate(cuts):
            out.append({**q, "start": t, "end": cuts[i + 1][0] if i + 1 < len(cuts) else sh["end"]})
    return out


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
    shots = cover(shots, says)
    for L in (says, sfx):
        for s in L:
            s["shot"] = max(i for i, q in enumerate(shots) if q["start"] <= s["start"] + .06 or i == 0)
    return dict(part=part, title=p["title"], total=total, natural=natural, shots=shots, says=says, sfx=sfx, holds=holds, moods=moods,
                chapters=chapters)
