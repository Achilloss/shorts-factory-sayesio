#!/bin/bash
# re-render only the corrected shots of episode 1 and lay them over the finished picture
set -e -o pipefail; cd "$(dirname "$0")/../ep01"
A=(192 426 930); C=(84 66 42)
[ -f build/seg2.mp4 ] || for i in 0 1 2; do ./breath 1080 1920 ${A[$i]} ${C[$i]} 2 2>/dev/null | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -crf 14 -pix_fmt yuv420p build/seg$i.mp4; done
[ -f build/seg3.mp4 ] || { ./breath 1080 1920 552 270 2 2>build/seg3.log | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -crf 14 -pix_fmt yuv420p build/seg3_tmp.mp4; mv build/seg3_tmp.mp4 build/seg3.mp4; }   # mirror + turn
T="setpts=PTS-STARTPTS"
F="[0:v]split=5[p][q][r][u][s];[p]trim=start_frame=0:end_frame=192,$T[a];[q]trim=start_frame=276:end_frame=426,$T[b];[r]trim=start_frame=492:end_frame=552,$T[c];[u]trim=start_frame=822:end_frame=930,$T[e];[s]trim=start_frame=972,$T[d];[1:v]$T[x];[2:v]$T[y];[3:v]$T[z];[4:v]$T[m];[a][x][b][y][c][m][e][z][d]concat=n=9:v=1:a=0,fps=30,subtitles=build/subs.ass,format=yuv420p[v]"
ffmpeg -v error -y -i build/frames.mp4 -i build/seg0.mp4 -i build/seg1.mp4 -i build/seg2.mp4 -i build/seg3.mp4 -i build/mix.wav -filter_complex "$F" -map "[v]" -map 5:a -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 192k -shortest BREATH_cpp_ep01_v3.mp4
../tools/qa.sh ep01/BREATH_cpp_ep01_v3.mp4 2>/dev/null || (cd .. && tools/qa.sh ep01/BREATH_cpp_ep01_v3.mp4)
touch build/PATCHED
