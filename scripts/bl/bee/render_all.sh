#!/bin/bash
# chunked, resumable render of the bee short (24 fps, 674 frames)
cd "$(dirname "$0")/../../.."
N=674
for ((a=0; a<N; a+=60)); do
  z=$((a+60)); ((z>N)) && z=$N
  python3 scripts/bl/bee/shots.py out/bee/frames $a $z 0.6667 16 > /dev/null 2>> out/bee/render.err
done
echo ALLDONE
