#!/bin/bash
# Build one episode end to end:  engine/make.sh ep02 VELAYET   ->  ep02/VELAYET_ep02.mp4
#   stages: voice + faces (skipped with SKIP_PREP=1), info, 2 parallel render parts, sound, grade.
set -e
EP=$1; NAME=$2
cd "$(dirname "$0")/.."
DF=$(pwd)
cp engine/scene.html $EP/scene.html
mkdir -p $EP/build
if [ -z "$SKIP_PREP" ]; then python3 engine/voice.py $EP; python3 engine/faces.py $EP; fi
export NODE_PATH=$(npm root -g)
DUR=$(node render.js $EP info 2>/dev/null | grep '^DURATION' | awk '{print $2}')
HALF=$(python3 -c "print(round($DUR/2,2))")
echo "duration $DUR"
node render.js $EP video 30 0 $HALF part1.mp4 > $EP/build/r1.log 2>&1 &
P1=$!
node render.js $EP video 30 $HALF $DUR part2.mp4 > $EP/build/r2.log 2>&1 &
P2=$!
wait $P1 $P2
node render.js $EP info > /dev/null 2>&1
python3 engine/audio.py $EP
cd $EP/build
printf "file 'part1.mp4'\nfile 'part2.mp4'\n" > parts.txt
ffmpeg -y -v error -f concat -safe 0 -i parts.txt -c copy frames.mp4
ffmpeg -y -v error -i frames.mp4 -i mix.wav -filter_complex \
  "[0:v]eq=contrast=1.06:saturation=1.0:gamma=1.03,colorbalance=bs=0.04:bm=0.02:rh=0.02,vignette=PI/4.6,noise=alls=3:allf=t,format=yuv420p[v];[1:a]loudnorm=I=-14:TP=-1.5:LRA=11[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 22 -maxrate 9M -bufsize 18M -profile:v high -movflags +faststart \
  -c:a aac -b:a 192k -ar 44100 -shortest ../${NAME}_${EP}.mp4
echo "done: $DF/$EP/${NAME}_${EP}.mp4"
