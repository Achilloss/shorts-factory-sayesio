#!/bin/sh
# Render every JASON episode that has no finished mp4 yet (safe to re-run after an interruption).
cd "$(dirname "$0")/engine" || exit 1
OUT=../../out/jason
for n in $(seq 1 31); do
  f=$(printf "%s/ep%02d.mp4" "$OUT" "$n")
  [ -s "$f" ] && ffprobe -v error "$f" >/dev/null 2>&1 && [ ! -e "$f.partial" ] || echo "$n"
done | xargs -P2 -I{} sh -c 'touch $(printf "'"$OUT"'/ep%02d.mp4.partial" {}); python3 render.py {} && rm -f $(printf "'"$OUT"'/ep%02d.mp4.partial" {}); echo "ep {} done"'
