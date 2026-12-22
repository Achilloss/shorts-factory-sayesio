#!/bin/bash
# make.sh epNN [W H SS]: compile, render, sound, captions, mux -> epNN/<FILE>_cpp_epNN.mp4
set -e -o pipefail
cd "$(dirname "$0")/.."
EP=$1; W=${2:-1080}; H=${3:-1920}; SS=${4:-2}
python3 tools/mkep.py $EP
NAME=$(python3 -c "import json;print(json.load(open('$EP/ep.json'))['file'])")
END=$(python3 -c "import json;print(json.load(open('$EP/ep.json'))['end'])")
NF=$(python3 -c "print(int(round($END*30)))")
g++ -O3 -march=native -std=c++20 -pthread -I$EP -o $EP/scene $EP/scene.cpp
mkdir -p $EP/build
python3 tools/audio.py $EP
python3 tools/subs.py $EP
./$EP/scene $W $H 0 $NF $SS 2>$EP/build/render.log | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s ${W}x${H} -r 30 -i - -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p $EP/build/frames.mp4
ffmpeg -v error -y -i $EP/build/frames.mp4 -i $EP/build/mix.wav -vf "subtitles=$EP/build/subs.ass" -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -shortest $EP/${NAME}_cpp_$EP.mp4
echo "DONE $EP/${NAME}_cpp_$EP.mp4"
