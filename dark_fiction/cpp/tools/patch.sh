#!/bin/bash
# patch.sh epNN first count [first count ...]: re-render only these frame ranges (ascending) of a finished episode and remux
set -e -o pipefail; cd "$(dirname "$0")/.."; EP=$1; shift
NAME=$(python3 -c "import json;print(json.load(open('$EP/ep.json'))['file'])")
C=$EP/scene.cpp; [ -f $C ] || C=$EP/breath.cpp   # episode 1 predates the framework
g++ -O3 -march=native -std=c++20 -pthread -I$EP -o $EP/scene $C
IN=(-i $EP/build/frames.mp4); F=""; L=""; at=0; n=0; T="setpts=PTS-STARTPTS"
while [ $# -gt 0 ]; do a=$1; c=$2; shift 2; n=$((n+1)); o=$EP/build/p$a.mp4
  ./$EP/scene 1080 1920 $a $c 2 2>$EP/build/patch.log | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -crf 16 -pix_fmt yuv420p $o
  IN+=(-i $o); [ $a -gt $at ] && { F+="[0:v]trim=start_frame=$at:end_frame=$a,$T[k$n];"; L+="[k$n]"; }
  F+="[$n:v]$T[n$n];"; L+="[n$n]"; at=$((a+c)); done
F+="[0:v]trim=start_frame=$at,$T[z];${L}[z]concat=n=$(echo $L[z] | tr -cd '[' | wc -c):v=1:a=0,fps=30[v]"
ffmpeg -v error -y "${IN[@]}" -filter_complex "$F" -map "[v]" -c:v libx264 -crf 15 -preset medium -pix_fmt yuv420p $EP/build/frames_new.mp4
A=$(ffprobe -v error -count_packets -show_entries stream=nb_read_packets -of csv=p=0 $EP/build/frames.mp4); B=$(ffprobe -v error -count_packets -show_entries stream=nb_read_packets -of csv=p=0 $EP/build/frames_new.mp4)
[ "$A" = "$B" ] || { echo "frame count changed: $A -> $B"; exit 1; }
mv $EP/build/frames_new.mp4 $EP/build/frames.mp4
ffmpeg -v error -y -i $EP/build/frames.mp4 -i $EP/build/mix.wav -vf "subtitles=$EP/build/subs.ass" -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -shortest $EP/${NAME}_cpp_$EP.mp4
echo "PATCHED $EP/${NAME}_cpp_$EP.mp4"
