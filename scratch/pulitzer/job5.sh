#!/bin/bash
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-addf053dde87434a2; . /tmp/claude-0/s/948675706019/scratchpad/env.sh; export POSES=$PWD/poses_mine.json; P=/tmp/claude-0/s/948675706019/scratchpad/pulitzer
cp build/morningside $P/eng_bin; cd $P; timeout 235 python3 rend.py ${TAG:-d} ${SECS} > $P/rend.log 2>&1; echo done >> $P/rend.log; tail -12 $P/rend.log
