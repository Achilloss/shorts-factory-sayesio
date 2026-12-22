#!/bin/bash
# qa.sh video.mp4 : 18 evenly spaced frames of a finished video -> <video dir>/stills/qa.jpg
V=$1; D=$(dirname "$V"); mkdir -p $D/stills; L=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V")
ffmpeg -v error -y -i "$V" -vf "fps=18/$L,scale=360:-1,tile=9x2" -frames:v 1 -update 1 -q:v 4 $D/stills/qa.jpg; ffprobe -v error -show_entries stream=codec_name,width,height,duration -of csv=p=0 "$V"
