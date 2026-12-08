#!/bin/bash
# resumable full render of the 11-days-awake short (879 frames @24fps, full HD); safe to re-run
cd "$(dirname "$0")/../../.."
OUT=out/sleep/frames
mkdir -p $OUT
for a in $(seq 0 40 878); do
  b=$((a + 40)); [ $b -gt 879 ] && b=879
  python3 scripts/bl/sleep/sleep.py $OUT $a $b 1.0 48 >> out/sleep/render.log 2>> out/sleep/render.err
done
echo ALLDONE >> out/sleep/render.log
