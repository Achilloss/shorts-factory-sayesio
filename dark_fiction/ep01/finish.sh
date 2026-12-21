#!/bin/bash
# Join the rendered parts, grade (contrast, cool shadows, vignette, film grain), lay the mix, -14 LUFS.
set -e
cd "$(dirname "$0")/build"
python3 ../audio.py
printf "file 'part1.mp4'\nfile 'part2.mp4'\n" > parts.txt
ffmpeg -y -v error -f concat -safe 0 -i parts.txt -c copy frames.mp4
ffmpeg -y -v error -i frames.mp4 -i mix.wav -filter_complex \
  "[0:v]eq=contrast=1.08:saturation=0.92:gamma=0.97,colorbalance=bs=0.05:bm=0.02:rh=0.02,vignette=PI/4.6,noise=alls=3:allf=t,format=yuv420p[v];[1:a]loudnorm=I=-14:TP=-1.5:LRA=11[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 22 -maxrate 9M -bufsize 18M -profile:v high -movflags +faststart \
  -c:a aac -b:a 192k -ar 44100 -shortest ../BREATH_ep01.mp4
echo "done: $(cd .. && pwd)/BREATH_ep01.mp4"
