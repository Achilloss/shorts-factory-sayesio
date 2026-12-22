#!/bin/bash
# sheet.sh epNN : 24 evenly spaced previews of the whole episode -> epNN/stills/all.jpg
cd "$(dirname "$0")/.."; EP=$1; mkdir -p $EP/stills; rm -f $EP/stills/s_*.png
B=$(python3 -c "import json;print(json.load(open('$EP/ep.json'))['black'])")
for i in $(seq 0 23); do f=$(python3 -c "print(int(($i+.4)*$B/24*30))"); ./$EP/scene 270 480 $f 1 2 2>/dev/null | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 270x480 -i - $EP/stills/s_$(printf %02d $i).png; done
ffmpeg -v error -y -i $EP/stills/s_%02d.png -vf "tile=12x2,scale=1980:-1" -frames:v 1 -update 1 -q:v 3 $EP/stills/all.jpg
