#!/bin/bash
# round.sh N: build, then film pairs (lane film) and grass views (lane light) side by side
S=/tmp/claude-0/s/948675706019/scratchpad; cd /home/user/columbiauniversityopus66/.claude/worktrees/mrg; M=/tmp/claude-0/s/948675706019/mlog; t=$SECONDS
$S/r --r-light ninja -C build > $M/build.log 2>&1; grep -E "error:|FAILED" $M/build.log | head -5; echo "built after $((SECONDS-t)) s"
$S/r --r-film bash $S/edge/pairs.sh > $M/pairs.log 2>&1 & $S/r --r-light bash $S/edge/g.sh $1 > $M/g.log 2>&1 & wait; echo "rendered after $((SECONDS-t)) s"; tail -1 $M/pairs.log | cut -c1-200; grep -i "error" $S/edge/g$1.log | grep -v mirror | head -5
