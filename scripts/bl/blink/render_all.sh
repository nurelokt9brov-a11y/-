#!/bin/bash
# resumable full render of 'What if you stopped blinking for 24 hours?' (879 frames @24fps, full HD); safe to re-run
cd "$(dirname "$0")/../../.."
OUT=out/blink/frames
mkdir -p $OUT
for a in $(seq 0 40 878); do
  b=$((a + 40)); [ $b -gt 879 ] && b=879
  python3 scripts/bl/blink/blink.py $OUT $a $b 1.0 16 >> out/blink/render.log 2>> out/blink/render.err
done
echo ALLDONE >> out/blink/render.log
