#!/bin/bash
# realistic-people shots first, then the organ shots (resumable)
cd "$(dirname "$0")/../../.."
for r in "0 168" "581 734"; do
  set -- $r
  for ((a=$1; a<$2; a+=40)); do
    z=$((a+40)); ((z>$2)) && z=$2
    python3 scripts/bl/gum/real.py out/gum/frames $a $z 0.6 16 > /dev/null 2>> out/gum/render.err
  done
done
for ((a=168; a<581; a+=60)); do
  z=$((a+60)); ((z>581)) && z=581
  python3 scripts/bl/gum/shots.py out/gum/frames $a $z 0.6667 16 > /dev/null 2>> out/gum/render.err
done
echo ALLDONE
