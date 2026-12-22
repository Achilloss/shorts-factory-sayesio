#!/bin/bash
# dense.sh epNN: a frame every 0.7 s of the finished episode -> epNN/stills/d.jpg (to spot things popping in or out)
cd "$(dirname "$0")/.."; V=$(ls $1/*_cpp_$1.mp4 | head -1); I=""; for k in 0 1 2 3; do ffmpeg -v error -y -ss $((k*10)) -i $V -vf "fps=1.4,scale=180:-1,tile=14x1" -frames:v 1 -update 1 $1/stills/d$k.jpg & I+=" -i $1/stills/d$k.jpg"; done; wait
ffmpeg -v error -y $I -filter_complex vstack=4 -update 1 $1/stills/d.jpg
