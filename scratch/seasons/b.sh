#!/bin/bash
# b.sh: build, then the command given
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ae0b6a7369368ad07; S=/tmp/claude-0/s/948675706019/scratchpad; . $S/env.sh; export POSES=$PWD/poses_mine.json
$SLOT ninja -C build 2>&1 | grep -E "error|FAILED|warning: unused" ; [ $# -gt 0 ] && "$@"; echo finished
