#!/bin/bash
# resumable full render of the book-stack short at native 60 fps (1978 frames, full HD); safe to re-run
cd "$(dirname "$0")/../../.."
OUT=out/books/frames60
mkdir -p $OUT
for a in $(seq 0 40 1977); do
  b=$((a + 40)); [ $b -gt 1978 ] && b=1978
  python3 scripts/bl/books/books.py $OUT $a $b 1.0 16 >> out/books/render.log 2>> out/books/render.err
done
echo ALLDONE >> out/books/render.log
