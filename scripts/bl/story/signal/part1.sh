#!/bin/bash
# part1.sh <scratch> <out.mp4> : opening 30 drawings/s + city, hall, room 15 drawings/s, one picture and one sound track
SP=$1; T=$SP/p1; rm -rf $T; mkdir -p $T; i=0
add(){ for f in $1; do for _ in $(seq $2); do ln -s $f $T/$(printf %05d $i).png; i=$((i+1)); done; done; echo "$1 -> $i"; }
add "$SP/off/f*.png" 1; a=$i; add "$SP/ca/c*.png" 2; b=$i; add "$SP/ha/h*.png" 2; c=$i; add "$SP/ra/r*.png" 2
t(){ python3 -c "print(($2-$1)/30)"; }
ffmpeg -v error -y -i $SP/open.wav -i $SP/city.wav -i $SP/hall.wav -i $SP/room.wav -filter_complex "[0]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:$(t 0 $a)[a];[1]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:$(t $a $b)[b];[2]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:$(t $b $c)[c];[3]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:$(t $c $i)[d];[a][b][c][d]concat=n=4:v=0:a=1" $SP/part1.wav
ffmpeg -v error -y -framerate 30 -i $T/%05d.png -i $SP/part1.wav -c:v libx264 -crf 17 -preset fast -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest $2
ffprobe -v error -show_entries format=duration,size -of csv=p=0 $2; ffmpeg -hide_banner -i $2 -af ebur128=peak=true -vn -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
