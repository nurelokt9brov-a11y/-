#!/bin/bash
# Final 1920x1080 60 fps in 20 s chunks, resumable. Run from rooms/engine. Chunks: work/final/cNN.mp4
mkdir -p work/final
for i in $(seq 0 14); do
  a=$((i*20)); b=$((a+20)); n=1200; [ $i = 14 ] && b=286.89 && n=413
  c=$(printf work/final/c%02d.mp4 $i); [ -f $c ] && continue
  f=work/final/f$i
  python3 tools/seg.py $a $b 1920 1080 1 $f 60 | tail -3
  got=$(ls $f/*.jpg | wc -l); [ $got -eq $n ] || { echo "chunk $i: $got of $n frames"; exit 1; }
  ffmpeg -y -v error -framerate 60 -start_number $((a*60)) -i $f/%05d.jpg -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p $c.tmp.mp4 && mv $c.tmp.mp4 $c && rm -r $f && echo "$(date +%H:%M) chunk $i ready $(du -h $c | cut -f1)"
done
echo ALL DONE
