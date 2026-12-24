#!/bin/bash
# recaption.sh epNN [...]: burn build/subs.ass again into finished episodes; the picture and the sound stay as they are
set -e -o pipefail; cd "$(dirname "$0")/.."
for EP in "$@"; do
  NAME=$(python3 -c "import json;print(json.load(open('$EP/ep.json'))['file'])"); F=$EP/${NAME}_cpp_$EP.mp4; O=final/${EP#ep}_$NAME.mp4
  N=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 $O)
  ffmpeg -v error -y -i $EP/build/frames.mp4 -i $O -map 0:v -map 1:a -vf "subtitles=$EP/build/subs.ass" -frames:v $N -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a copy $EP/build/recap.mp4
  mv $EP/build/recap.mp4 $F; ln -f $F $O; echo "RECAPTIONED $O"
done
