#!/bin/bash
# revoice.sh epNN: put a new voice build into a finished episode: new mix and captions, and only the frames where a mouth moves
# (old or new line) are drawn again. The previous voice build is expected in ../epNN/build/old_voice.
set -e -o pipefail; cd "$(dirname "$0")/.."; EP=$1
python3 tools/mkep.py $EP; if [ $EP = ep01 ]; then python3 ep01/audio.py; else python3 tools/audio.py $EP; fi; python3 tools/subs.py $EP
R=$(python3 - $EP <<'PY'
import json, sys
e = sys.argv[1]; E = json.load(open(f"{e}/ep.json")); B = f"../{E['src']}/build/"
N, O = json.load(open(B + "lines.json")), json.load(open(B + "old_voice/lines.json"))
sp = sorted([int(t * 30) - 3, int((t + max(N[k]["dur"], O[k]["dur"])) * 30) + 8] for k, t in E["cues"].items() if N[k]["env"] != O[k]["env"]); m = []
for a, b in sp:
    a, b = max(0, a), min(b, int(round(E["end"] * 30)))
    if m and a - m[-1][1] < 15: m[-1][1] = max(b, m[-1][1])
    else: m.append([a, b])
print(" ".join(f"{a} {b - a}" for a, b in m))
PY
); echo "frames: $R"
tools/patch.sh $EP $R
