#!/bin/bash
# ./render.sh a|b|f  -> silent 1920x1080 24 fps master in $OUT, four chunks in parallel
set -e; cd "$(dirname "$0")"; s=$1; O=${OUT:-/tmp/jcpp}; mkdir -p $O
clang++ -std=c++20 -O3 -march=native -fno-math-errno -ffp-contract=fast $s/main.cpp -o $O/$s 2>/dev/null
for i in 0 1 2 3 4 5 6 7; do echo $i; done | xargs -P4 -I{} sh -c "$O/$s 1920 1080 \$(({}*24)) 24 | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -framerate 24 -i - -c:v libx264 -preset fast -crf 8 -pix_fmt yuv444p $O/$s-{}.mkv"
for i in 0 1 2 3 4 5 6 7; do echo "file '$O/$s-$i.mkv'"; done > $O/$s.txt
ffmpeg -v error -y -f concat -safe 0 -i $O/$s.txt -c copy $O/$s-silent.mkv
