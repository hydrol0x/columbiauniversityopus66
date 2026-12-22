#!/bin/bash
# go.sh TAG views... : build, shoot
W=/home/user/columbiauniversityopus66/.claude/worktrees/agent-a45786a44b843a08b; S=/tmp/claude-0/s/948675706019/scratchpad; cd $W; . $S/env.sh; export POSES=$W/poses_mine.json
[ -z "$NOB" ] && { cmake -S . -B build > /dev/null; $S/slot ninja -C build 2>&1 | grep -E "error|FAILED|ninja: no" -A4 | head -30; }
$S/blocks/r/shoot.sh "$@"
