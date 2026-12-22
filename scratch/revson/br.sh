#!/bin/bash
# br.sh OUT SEC.. : build in the light lane, then compare in the heavy lane
S=/tmp/claude-0/s/948675706019/scratchpad; WT=/home/user/columbiauniversityopus66/.claude/worktrees/agent-a00b9457db546b606
cd $WT; $S/slot ninja -C $WT/build 2>&1 | grep -E "error|FAILED" | head -20; echo built $(date +%T)
cd $S/revson; . ../env.sh; export POSES=$WT/poses_mine.json FR=${FR:-4}; o=$1; shift
$S/slot python3 rv.py $o "$@" 2>&1 | grep -v "^$" | tail -20; python3 pk2.py $o ${o%.jpg}_; echo done $(date +%T)
