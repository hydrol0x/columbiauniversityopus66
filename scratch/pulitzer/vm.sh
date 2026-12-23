#!/bin/bash
# vm.sh OUT secs...   rows of [frame | outlines | render] from my cameras
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-addf053dde87434a2; . /tmp/claude-0/s/948675706019/scratchpad/env.sh; export POSES=$PWD/poses_mine.json; o=$1; shift
/tmp/claude-0/s/948675706019/scratchpad/slot python3 tools/video_match.py solve /tmp/claude-0/s/948675706019/scratchpad/pulitzer/$o "$@" 2>&1 | tail -12
