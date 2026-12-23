#!/bin/bash
# runs inside one heavy slot: take the cooked ground, then render the comparison rows
S=/tmp/claude-0/s/948675706019/scratchpad; WT=/home/user/columbiauniversityopus66/.claude/worktrees/agent-a00b9457db546b606
cd $S/revson; . ../env.sh; export POSES=$WT/poses_mine.json FR=${FR:-3}
o=$1; shift; [ $o = f2.jpg ] && set -- "$@" 1084 1200; timeout 560 python3 rv.py $o "$@" 2>&1 | grep -v "^$" | tail -20; python3 pk2.py $o ${o%.jpg}_; echo done $(date +%T)
