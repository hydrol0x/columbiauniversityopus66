#!/bin/bash
# vm.sh args: video_match with my settings through the slot
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-aab7b486a5c4a4244
. /tmp/claude-0/s/948675706019/scratchpad/env.sh; export POSES=$PWD/poses_mine.json WORK=/tmp/claude-0/s/948675706019/scratchpad/groundmat
exec /tmp/claude-0/s/948675706019/scratchpad/slot python3 tools/video_match.py "$@"
