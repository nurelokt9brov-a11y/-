#!/bin/bash
# renders the frames still missing in short batches (blender keeps memory between frames): run_missing.sh <chars.blend> <outdir> <worker> <workers> <first> <last+1>
cd "$(dirname "$0")"
while :; do
  L=$(python3 -c "
import os
m=[i for i in range($5,$6) if i%$4==$3 and not os.path.exists('$2/d%03d_buf.npz'%i)]
print(','.join(map(str,m[:10])))")
  [ -z "$L" ] && break
  python3 blast.py "$1" "$2" 960 "$L" >> "$2_w$3.log" 2>&1 || sleep 5
done
echo DONE$3
