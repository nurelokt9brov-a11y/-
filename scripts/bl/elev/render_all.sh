#!/bin/bash
# resumable full render of 'The Elevator Only Goes Down' (879 frames @24fps, full HD); safe to re-run
cd "$(dirname "$0")/../../.."
OUT=out/elev/frames
mkdir -p $OUT
for a in $(seq 0 40 878); do
  b=$((a + 40)); [ $b -gt 879 ] && b=879
  python3 scripts/bl/elev/elev.py $OUT $a $b 1.0 32 >> out/elev/render.log 2>> out/elev/render.err
done
echo ALLDONE >> out/elev/render.log
