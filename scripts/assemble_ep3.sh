#!/bin/bash
# Concatenate the 7 rendered parts of Episode 3 into one 1080p file.
set -e
cd "$(dirname "$0")/.."
args=(); filt=""
for i in 1 2 3 4 5 6 7; do args+=(-i out/ep3_part$i.mp4); filt+="[$((i-1)):v][$((i-1)):a]"; done
ffmpeg -y -loglevel error "${args[@]}" -filter_complex "${filt}concat=n=7:v=1:a=1[v][a];[a]loudnorm=I=-14:TP=-1.5:LRA=11[an]" -map "[v]" -map "[an]" -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart out/ep3_full.mp4
ffmpeg -y -loglevel error -i out/ep3_full.mp4 -vf scale=1280:-2 -c:v libx264 -crf 25 -preset veryfast -c:a aac -b:a 128k previews/ep3_full.mp4
echo done
