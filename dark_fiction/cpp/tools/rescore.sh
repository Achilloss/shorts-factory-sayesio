#!/bin/bash
# rescore.sh epNN [...]: new background score and mix for finished episodes; the picture is copied untouched
set -e -o pipefail; cd "$(dirname "$0")/.."
for EP in "$@"; do
  NAME=$(python3 -c "import json;print(json.load(open('$EP/ep.json'))['file'])"); F=$EP/${NAME}_cpp_$EP.mp4
  python3 ../engine/score.py $EP; if [ $EP = ep01 ]; then python3 -W ignore ep01/audio.py; else python3 -W ignore tools/audio.py $EP; fi
  ffmpeg -v error -y -i $F -i $EP/build/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest $EP/build/scored.mp4
  mv $EP/build/scored.mp4 $F; mkdir -p final; ln -f $F final/${EP#ep}_$NAME.mp4; echo "SCORED $F"
done
