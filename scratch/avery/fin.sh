#!/bin/bash
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ad8134e1d2de447a1; O=/tmp/claude-0/s/948675706019/scratchpad/avery
ninja -C build 2>&1 | grep -E "error|FAILED|Linking"; timeout 200 python3 $O/cmp.py new ./build/morningside 844 362 756 750 338; grep -h "AVERY\|static" $O/r_new/log.txt | head -3
cp $O/keep.cpp src/b_avery.cpp; touch src/b_avery.cpp
timeout 200 python3 $O/cmp.py before $O/morningside_old 844 362 756 750 338; grep -h static $O/r_before/log.txt | head -1
