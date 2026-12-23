#!/bin/bash
# the same measurement on the untouched commit
G=/tmp/claude-0/s/948675706019/scratchpad/groundmat; cd $G/base; . /tmp/claude-0/s/948675706019/scratchpad/env.sh; export POSES=/home/user/columbiauniversityopus66/.claude/worktrees/agent-aab7b486a5c4a4244/poses_mine.json WORK=$G
exec /tmp/claude-0/s/948675706019/scratchpad/slot python3 tools/video_match.py "$@"
