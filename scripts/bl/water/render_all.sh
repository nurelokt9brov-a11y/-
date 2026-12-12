#!/bin/bash
# resumable full render of 'What if you stopped drinking water for 7 days?' (895 frames @24fps, full HD); safe to re-run
cd "$(dirname "$0")/../../.."
OUT=out/water/frames
mkdir -p $OUT
for a in $(seq 0 40 894); do
  b=$((a + 40)); [ $b -gt 895 ] && b=895
  python3 scripts/bl/water/water.py $OUT $a $b 1.0 16 >> out/water/render.log 2>> out/water/render.err
done
echo ALLDONE >> out/water/render.log
