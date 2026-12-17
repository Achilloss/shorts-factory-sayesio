"""Print word counts and estimated narration length for every İnsanlık Deneyi episode.

Usage: python stories/check.py [--write]
--write stores est_seconds per scene and in total back into each JSON.
"""
import glob
import json
import os
import sys

WPM = 135          # calm, dramatic Turkish narration
PAUSE = 0.6        # breath between scenes, seconds
LIMITS = {"60–90 sn": (60, 90), "2–3 dk": (120, 180)}


def secs(text):
    return len(text.split()) * 60 / WPM


def main():
    write = "--write" in sys.argv
    here = os.path.dirname(os.path.abspath(__file__))
    ok = True
    for path in sorted(glob.glob(os.path.join(here, "[0-9][0-9]_*.json"))):
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        parts = [d["hook"]] + d["scenes"] + [d["final"], d["outro"]]
        total = 0.0
        for p in parts:
            # hold_seconds: silent picture-and-music beat after the line
            p_s = round(secs(p["say"]) + PAUSE + p.get("hold_seconds", 0), 1)
            total += p_s
            if write and "n" in p:
                p["est_seconds"] = p_s
        total = round(total + 1.0, 1)  # one second of silence before the final question
        words = sum(len(p["say"].split()) for p in parts)
        lo, hi = LIMITS[d["target"]]
        flag = "OK " if lo <= total <= hi else "!! "
        ok &= flag == "OK "
        print(f"{flag}#{d['episode']:>2} {d['title'][:42]:<42} {words:>4} kelime  ~{total:>5.1f} sn  (hedef {d['target']})")
        if write:
            d["est_seconds"] = total
            with open(path, "w", encoding="utf-8") as f:
                json.dump(d, f, ensure_ascii=False, indent=2)
                f.write("\n")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
