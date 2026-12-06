#!/bin/bash
# chunked, resumable render of the gum short (24 fps, 734 frames)
cd "$(dirname "$0")/../../.."
N=734
for ((a=0; a<N; a+=60)); do
  z=$((a+60)); ((z>N)) && z=$N
  python3 scripts/bl/gum/shots.py out/gum/frames $a $z 0.6667 16 > /dev/null 2>> out/gum/render.err
done
echo ALLDONE
