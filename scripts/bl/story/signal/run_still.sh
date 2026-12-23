#!/bin/bash
# draft or final of the key frame: run_still.sh <chars.blend> <prefix> <width>
cd "$(dirname "$0")" && python3 still1.py "$1" "$2" "$3" > "$2.log" 2>&1 && python3 still1_post.py "$2" "$2_out.png"
