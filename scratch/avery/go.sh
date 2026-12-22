#!/bin/bash
# go.sh TAG SEC... : build, then render the seconds
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ad8134e1d2de447a1; O=/tmp/claude-0/s/948675706019/scratchpad/avery
[ -n "$BL" ] && blender -b --python tools/blender/b_avery.py -- assets/models $BL 2>&1 | grep MODEL
ninja -C build 2>&1 | grep -E "error|FAILED|Linking" ; T=$1; shift; timeout 560 python3 $O/cmp.py $T ./build/morningside "$@"; grep -h "error\|tris\|no proto" $O/r_$T/log.txt | tail -12
