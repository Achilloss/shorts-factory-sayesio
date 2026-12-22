#!/bin/bash
# still proofs: ./shot.sh a 960 540 20 70 160   -> $OUT/a-020.png ...
set -e; cd "$(dirname "$0")"; s=$1 W=$2 H=$3; shift 3; O=${OUT:-/tmp/jcpp}; mkdir -p $O
clang++ -std=c++20 -O3 -march=native -fno-math-errno -ffp-contract=fast $s/main.cpp -o $O/$s
for f in "$@"; do ( $O/$s $W $H $f 1 | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s ${W}x$H -i - $O/$s-$(printf %03d $f).png ) & done; wait
