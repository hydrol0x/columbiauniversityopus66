#!/bin/bash
cd /home/user/columbiauniversityopus66/.claude/worktrees/mrg; S=/tmp/claude-0/s/948675706019/scratchpad
j() { local n=$1; shift; local t=$SECONDS; $S/r "$@" > /tmp/claude-0/s/948675706019/mlog/$n.log 2>&1; echo "$n rc $? after $((SECONDS-t)) s" >> /tmp/claude-0/s/948675706019/mlog/rc.log; }
: > /tmp/claude-0/s/948675706019/mlog/rc.log; P=()
[ -z "$NOGAPS" ] && { j gaps $S/edge/gg.sh & P+=($!); }
j es $S/edge/es.sh & P+=($!); j walk ./build/morningside --walk tests/walks.txt & P+=($!); j m4 --r-film bash $S/edge/m4.sh & P+=($!)
for p in ${P[@]}; do while kill -0 $p 2>/dev/null; do wait $p; done; done; cat /tmp/claude-0/s/948675706019/mlog/rc.log; echo all done
