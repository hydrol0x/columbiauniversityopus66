#!/bin/bash
# rk.sh: score the solved frames with the old model (JJOLD) and the new one
S=/tmp/claude-0/s/948675706019/scratchpad; J=$S/johnjay; W=/home/user/columbiauniversityopus66/.claude/worktrees/agent-a7f067ec539eee886; cd $W; export FRAMES=$S/all POSES=$W/poses_mine.json
L="152 1528 1532 1540 1610 1622 1666"
if [ -n "$OLD" ]; then JJOLD=1 WORK=$J/vo python3 tools/video_match.py rank $J/rank_old $L; fi
WORK=$J/vn python3 tools/video_match.py rank $J/rank_new $L
