#!/bin/bash
# episode 1 predates the framework: its own program, score and captions
set -e -o pipefail
cd "$(dirname "$0")/../ep01"
g++ -O3 -march=native -std=c++20 -pthread -o breath breath.cpp
[ -f build/mix.wav ] || python3 audio.py
./breath 1080 1920 0 1038 2 2>build/render.log | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p build/frames.mp4
ffmpeg -v error -y -i build/frames.mp4 -i build/mix.wav -vf "subtitles=build/subs.ass" -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -shortest BREATH_cpp_ep01_v2.mp4
