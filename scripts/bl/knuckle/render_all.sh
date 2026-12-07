#!/bin/bash
# resumable full render of the knuckle short (775 frames @24fps); safe to re-run
cd "$(dirname "$0")/../../.."
OUT=out/knk/frames
mkdir -p $OUT
for a in $(seq 0 40 774); do
  b=$((a + 40)); [ $b -gt 775 ] && b=775
  python3 scripts/bl/knuckle/shots.py $OUT $a $b 0.6 16 >> out/knk/render.log 2>> out/knk/render.err
done
echo ALLDONE >> out/knk/render.log
