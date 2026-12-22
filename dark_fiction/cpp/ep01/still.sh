#!/bin/bash
# still.sh W H t1 t2 ... -> stills/t.png, then a strip in stills/sheet.jpg
W=$1; H=$2; shift 2; mkdir -p stills; L=""
for t in "$@"; do f=$(python3 -c "print(int(round($t*30)))"); ./breath $W $H $f 1 2 2>/dev/null | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s ${W}x${H} -i - stills/$t.png; L="$L -i stills/$t.png"; done
ffmpeg -v error -y $L -filter_complex "$(for i in $(seq 0 $(($#-1))); do printf "[$i:v]scale=270:480[v$i];"; done)$(for i in $(seq 0 $(($#-1))); do printf "[v$i]"; done)hstack=inputs=$#" stills/sheet.jpg
