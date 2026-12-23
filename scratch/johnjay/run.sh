#!/bin/bash
# run.sh TAG LOG [-m] items...: optional Blender export, then renders
W=/home/user/columbiauniversityopus66/.claude/worktrees/agent-a7f067ec539eee886; J=/tmp/claude-0/s/948675706019/scratchpad/johnjay; T=$1; shift
if [ "$1" = -m ]; then shift; (cd $W && blender -b -P tools/blender/b_johnjay.py -- assets/models $MODELS 2>&1 | grep -E 'MODEL|Error|line'); fi
cd $J && JJDBG=1 python3 rr.py $T "$@"; [ -n "$COL" ] && cd $W && FRAMES=$J/../all POSES=$W/poses_mine.json WORK=$J python3 tools/video_match.py colour $COL
