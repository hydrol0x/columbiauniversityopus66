#!/bin/bash
# go.sh OUT.jpg "SEC .." ... : build then compare, in one machine slot
WT=/home/user/columbiauniversityopus66/.claude/worktrees/agent-a00b9457db546b606; S=/tmp/claude-0/s/948675706019/scratchpad
ninja -C $WT/build 2>&1 | grep -E "error|FAILED" | head -20
cd $S/revson; . ../env.sh; export POSES=$WT/poses_mine.json
[ $# -gt 1 ] && python3 rv.py "$@" 2>&1 | grep -v "^$" | tail -20
