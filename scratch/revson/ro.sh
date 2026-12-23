#!/bin/bash
# ro.sh OUT rows.. : render only
S=/tmp/claude-0/s/948675706019/scratchpad; WT=/home/user/columbiauniversityopus66/.claude/worktrees/agent-a00b9457db546b606
cd $S/revson; . ../env.sh; export POSES=$WT/poses_mine.json FR=${FR:-4}; o=$1; shift
$S/slot timeout 540 python3 rv.py $o "$@" 2>&1 | grep -v "^$" | tail -20; python3 pk2.py $o ${o%.jpg}_; echo done $(date +%T)
