#!/bin/bash
# resumable full render of the vessel short (696 frames @24fps, full HD); safe to re-run
cd "$(dirname "$0")/../../.."
OUT=out/vein/frames
mkdir -p $OUT
for a in $(seq 0 40 695); do
  b=$((a + 40)); [ $b -gt 696 ] && b=696
  python3 scripts/bl/vein/vein.py $OUT $a $b 1.0 48 >> out/vein/render.log 2>> out/vein/render.err
done
echo ALLDONE >> out/vein/render.log
