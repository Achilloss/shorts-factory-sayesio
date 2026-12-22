#!/bin/bash
# re-render only the corrected shots of episode 1 and lay them over the finished picture
set -e -o pipefail; cd "$(dirname "$0")/../ep01"
A=(192 426 930); C=(84 66 42)
for i in 0 1 2; do ./breath 1080 1920 ${A[$i]} ${C[$i]} 2 2>/dev/null | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -crf 14 -pix_fmt yuv420p build/seg$i.mp4; done
F="[1:v]setpts=PTS+192/30/TB[a];[2:v]setpts=PTS+426/30/TB[b];[3:v]setpts=PTS+930/30/TB[c];[0:v][a]overlay=eof_action=pass:enable='between(n,192,275)'[x];[x][b]overlay=eof_action=pass:enable='between(n,426,491)'[y];[y][c]overlay=eof_action=pass:enable='between(n,930,971)',subtitles=build/subs.ass,format=yuv420p[v]"
ffmpeg -v error -y -i build/frames.mp4 -i build/seg0.mp4 -i build/seg1.mp4 -i build/seg2.mp4 -i build/mix.wav -filter_complex "$F" -map "[v]" -map 4:a -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 192k -shortest BREATH_cpp_ep01_v3.mp4
../tools/qa.sh ep01/BREATH_cpp_ep01_v3.mp4 2>/dev/null || (cd .. && tools/qa.sh ep01/BREATH_cpp_ep01_v3.mp4)
touch build/PATCHED
