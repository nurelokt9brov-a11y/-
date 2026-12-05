#!/bin/bash
# Render every frame (30 fps) of the lie short in chunks; resumable (skips existing frames).
cd "$(dirname "$0")/../../.."
OUT=${1:-out/lie/frames}
N=1416   # 47.2 s * 30
STEP=60
for ((a=0; a<N; a+=STEP)); do
  b=$((a+STEP)); [ $b -gt $N ] && b=$N
  python3 scripts/bl/lie/shots.py "$OUT" $a $b 0.6667 12 > /dev/null 2>> out/lie/render.err
done
echo ALLDONE >> out/lie/render.log
