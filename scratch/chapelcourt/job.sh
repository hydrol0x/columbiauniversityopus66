#!/bin/bash
# one place in the queue for the lettering and all comparison sheets
. /tmp/claude-0/s/948675706019/scratchpad/chapelcourt/env.sh
[ -n "$LET" ] && ONLY=txt_stpauls blender -b -P tools/blender/letters.py > $C/letters.log 2>&1
k=0; for g in "$@"; do k=$((k+1)); timeout 400 python3 $C/cmp.py $C/${PRE:-j}$k.jpg $g; done
