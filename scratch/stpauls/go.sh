#!/bin/bash
# go.sh OUT SCALE [bake] -- SEC... : build, optional local bake, compare
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ae107356632990aab; S=/tmp/claude-0/s/948675706019/scratchpad; O=$1; K=$2; shift 2
timeout 1200 $S/slot ninja -C build 2>&1 | grep -E "error|FAILED" | head -20
if [ "$1" = bake ]; then shift; BAKE_BOX=58,-22,114,22 BAKE_OUT=$S/stpauls/bake timeout 1200 $S/slot ./build/morningside --bake overcast 2>&1 | grep box; fi
. $S/env.sh; export POSES=$S/stpauls/poses_ref.json; timeout 1500 $S/slot python3 $S/stpauls/cmp.py $S/stpauls/$O $K "$@" 2>&1 | tail -5; echo done
