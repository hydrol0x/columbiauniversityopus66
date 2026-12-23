#!/bin/bash
# look.sh: build (ninja), then crops of the five places, stacked
S=/tmp/claude-0/s/948675706019/scratchpad; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-adf32b8b03364980c; . $S/env.sh; export POSES=$PWD/poses_mine.json
$SLOT ninja -C build 2>&1 | grep -E "error|FAILED" && exit 1
rm -f $S/law4k/c/*; $SLOT python3 $S/law4k/crops.py $S/law4k/c "tour:1052=2900,500,1800,1000;3300,1250,1080,640;1920,1080,3840,2160" "tour:1072=1920,1080,3840,2160" "tour:1090=1920,1080,3840,2160" 2>&1 | tail -3; rm -f $S/law4k/c/full*
cd $S/law4k; python3 stack.py v/p1.jpg c/tour_1052_0.jpg c/tour_1052_1.jpg; python3 stack.py v/p2.jpg c/tour_1052_2.jpg c/tour_1072_0.jpg c/tour_1090_0.jpg; echo looked
