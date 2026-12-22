#!/bin/bash
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-addf053dde87434a2; . /tmp/claude-0/s/948675706019/scratchpad/env.sh; export POSES=$PWD/poses_mine.json; P=/tmp/claude-0/s/948675706019/scratchpad/pulitzer
timeout 220 python3 tools/cook_world.py /tmp/claude-0/s/948675706019/scratchpad/raw assets/world > $P/cook.log 2>&1; echo cooked >> $P/cook.log
cp build/morningside $P/eng_bin 2>/dev/null
cd $P; timeout 230 python3 rend.py ${TAG:-c} ${SECS:-4 6 40 1880 1886 1904 1924 2156} > $P/rend.log 2>&1; echo done >> $P/rend.log
