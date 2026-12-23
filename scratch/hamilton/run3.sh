#!/bin/bash
H=/tmp/claude-0/s/948675706019/scratchpad/hamilton
[ "$1" = cook ] && python3 tools/cook_world.py /tmp/claude-0/s/948675706019/scratchpad/raw assets/world > $H/cook.log 2>&1
[ -f $H/solve.txt ] && { mapfile -t Q < $H/solve.txt; rm $H/solve.txt; python3 tools/video_match.py solve $H/s3.jpg "${Q[@]}" 2>&1 | grep solved -i; X=$(printf '%s\n' "${Q[@]}" | cut -d' ' -f1); }
python3 $H/cmp.py $H/$2 ${@:3} $X
