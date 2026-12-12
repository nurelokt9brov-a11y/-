#!/bin/bash
# resumable full render of the book-stack short (791 frames @24fps, full HD); safe to re-run
cd "$(dirname "$0")/../../.."
OUT=out/books/frames
mkdir -p $OUT
for a in $(seq 0 40 790); do
  b=$((a + 40)); [ $b -gt 791 ] && b=791
  python3 scripts/bl/books/books.py $OUT $a $b 1.0 16 >> out/books/render.log 2>> out/books/render.err
done
echo ALLDONE >> out/books/render.log
