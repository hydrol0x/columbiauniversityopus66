#!/bin/bash
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d68a25ee73d9825; . /tmp/claude-0/s/948675706019/scratchpad/env.sh; export POSES=$PWD/poses_mine.json
exec /tmp/claude-0/s/948675706019/scratchpad/slot timeout 600 python3 tools/video_match.py "$@"
