#!/bin/bash
# still.sh epNN t1 t2 ... : compile and render preview stills (540x960) -> epNN/stills/sheet.jpg
cd "$(dirname "$0")/.."
EP=$1; shift
python3 tools/mkep.py $EP >/dev/null
g++ -O3 -march=native -std=c++20 -pthread -I$EP -o $EP/scene $EP/scene.cpp 2>&1 | grep -E "error" | head -20
mkdir -p $EP/stills; L=""
for t in "$@"; do f=$(python3 -c "print(int(round($t*30)))"); ./$EP/scene 540 960 $f 1 2 2>/dev/null | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 540x960 -i - $EP/stills/$t.png; L="$L -i $EP/stills/$t.png"; done
ffmpeg -v error -y $L -filter_complex "$(for i in $(seq 0 $(($#-1))); do printf "[$i:v]scale=270:480[v$i];"; done)$(for i in $(seq 0 $(($#-1))); do printf "[v$i]"; done)hstack=inputs=$#" $EP/stills/sheet.jpg
