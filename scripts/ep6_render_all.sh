#!/bin/sh
# Render every ep6 shot (skips frames already on disk), then assemble the mp4.
# Usage: sh scripts/ep6_render_all.sh <mh_root> <film_dir>
MH=$1; FILM=$2; D=$(dirname "$0")
export SKIP_DONE=1 SAMPLES=${SAMPLES:-10} STEP=${STEP:-2}
python3 -I $D/ep6_shot1.py $MH $FILM all
for s in 2 3 4 5 6; do python3 -I $D/ep6_sea.py $FILM $s all; done
for s in 7 8 9 10 11 12; do python3 -I $D/ep6_land.py $MH $FILM $s all; done
python3 -I $D/ep6_assemble.py $FILM $FILM/ep6_ghostnets_en.mp4
echo ALLDONE
