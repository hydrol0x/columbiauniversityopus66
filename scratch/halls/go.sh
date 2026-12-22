#!/bin/bash
# go.sh OUT WIDTH NCOLS specs... : build, render, montage
S=/tmp/claude-0/s/948675706019/scratchpad; . $S/env.sh; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a3176902dc485ee45
B=$(timeout 580 $S/slot ninja -C build 2>&1 | grep -E "error|FAILED" | head -20); [ -n "$B" ] && { echo "$B" | cut -c1-400; exit 1; }
O=$1; W=$2; N=$3; shift 3; timeout 580 $S/slot python3 $S/halls/mc.py $S/halls/$O "$@" 2>&1 | grep -iE "error|undefined|done"; cd $S/halls; L=""; for q in "$@"; do L="$L $PWD/$O/${q%%=*}.jpg"; done; python3 mont.py $O $W $N $L
