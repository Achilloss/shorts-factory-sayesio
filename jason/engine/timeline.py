"""Turns a parsed episode into a timed edit: shots, dialogue (audio + word timings), sfx cues.

Duration rule: every episode lands between 61 and 75 s. The script's target is a wish;
the speech decides. Natural length = speech + breathing gaps + minimum reading time of
inserts + closing hold. Spare seconds go into holds (more on inserts and on the final
beat), never into dead air in the middle of a sentence.
"""
import numpy as np
from voice import speak, SR

FPS = 30
GAP = 0.30          # breath between lines
LEAD = {"scene": 0.22, "insert": 0.30}
MIN_SHOT = {"scene": 1.3, "insert": 2.0}
READ_INSERTS = {"doc": 3.4, "statement": 3.2, "phone": 2.6, "tickets": 2.6, "photo": 2.6, "lift": 2.4,
                "tv": 2.8, "counter": 2.4, "clock": 2.0, "banner": 2.6, "offer": 2.6, "locker": 2.6}
SFX_OCCUPY = {"red": 0.45, "green": 0.55, "ding": 0.5, "door": 0.55, "buzz": 0.6, "ring": 0.9, "giggle": 0.5,
              "rip": 0.6, "flood": 0.7, "crash": 1.2, "clap": 0.9, "mic": 0.35, "dial": 0.8, "hangup": 0.4,
              "washer_stop": 0.6, "toybuzz": 0.6, "laugh": 0.9, "bell": 0.5, "kick": 0.5, "pen": 0.7,
              "unplug": 0.5, "buzzes": 0.9, "alarm": 0.5, "click": 0.4, "gavel": 0.6, "block": 0.4,
              "cuffs": 0.5, "shove": 0.4, "doors": 0.6, "laugh2": 0.8}
TAIL_HOLD = 1.5     # hold on the last image after the sting
END_CARD = 1.6
MIN_T, MAX_T = 61.0, 75.0


def build(ep):
    num = ep["num"]
    shots = ep["shots"]
    lines_audio = {}
    t = 0.0
    timed = []
    for si, sh in enumerate(shots):
        kind = sh["kind"]
        st = t
        t += LEAD[kind]
        events = []
        for it in sh["items"]:
            if it["type"] == "line":
                a, w = speak(it["who"], it["text"], num, it["flags"])
                d = len(a) / SR
                events.append(dict(type="line", who=it["who"], expr=it["expr"], flags=it["flags"], text=it["text"],
                                   start=t, end=t + d, audio=a, words=[dict(x, start=x["start"] + t, end=x["end"] + t) for x in w]))
                t += d + GAP
            else:
                if it["name"] == "beat":
                    t += it["arg"] or 1.0
                    continue
                events.append(dict(type="sfx", name=it["name"], start=t))
                if it["name"] not in ("sting", "end"):
                    t += SFX_OCCUPY.get(it["name"], 0.3)
        need = MIN_SHOT[kind]
        if kind == "insert":
            need = max(need, READ_INSERTS.get(sh["insert"], 2.0))
        t = max(t, st + need)
        timed.append(dict(sh, start=st, end=t, events=events, index=si))
    natural = t + TAIL_HOLD + END_CARD
    wish = ep["target"]
    lo, hi = (MIN_T, MAX_T) if num <= 30 else (70.0, 90.0)     # the finale may run 70-90 s
    target = min(hi, max(lo, wish, natural))
    if natural > hi:
        raise ValueError(f"ep {num}: natural length {natural:.1f}s is over {hi}s - trim the script")
    # do not pad more than ~9 s of holds: keep it tight, let the wish move down if needed
    target = min(target, max(lo, natural + 9.0))
    extra = target - natural
    # weights for holds
    wts = []
    for s in timed:
        w = 1.0
        if s["kind"] == "insert":
            w = 1.6
        if s.get("act") == "BLOW":
            w *= 1.4
        wts.append(w)
    wts = np.array(wts) / sum(wts)
    tail_extra = 0.0
    shift = 0.0
    for s, w in zip(timed, wts):
        add = min(extra * w, 2.4)
        tail_extra += extra * w - add
        s["start"] += shift
        for e in s["events"]:
            e["start"] += shift
            if e["type"] == "line":
                e["end"] += shift
                for x in e["words"]:
                    x["start"] += shift
                    x["end"] += shift
        shift += add
        s["end"] += shift
    body_end = timed[-1]["end"] + TAIL_HOLD + tail_extra
    timed[-1]["end"] = body_end
    total = body_end + END_CARD
    return dict(num=num, title=ep["title"], shots=timed, body_end=body_end, total=round(total * FPS) / FPS,
                natural=natural)


if __name__ == "__main__":
    import sys
    sys.path.insert(0, ".")
    import script
    for ep in script.parse():
        try:
            tl = build(ep)
            print(f"{ep['num']:02d} natural {tl['natural']:5.1f}  final {tl['total']:5.1f}")
        except ValueError as e:
            print(e)
