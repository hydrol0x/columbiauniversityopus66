#!/bin/bash
# go.sh OUT FRAMES views... : views.py on the rented machine from my work tree
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-abe7721b2ac920149; S=/tmp/claude-0/s/948675706019/scratchpad; . $S/env.sh; export TMPDIR=$S/tmp_w; mkdir -p $TMPDIR
o=$1; shift; timeout 1500 $S/r python3 $S/weather/views.py $S/weather/$o "$@" > $S/weather/$o.log 2>&1; grep -iE "error|Traceback" $S/weather/$o.log | head; tail -3 $S/weather/$o.log; ls $S/weather/${o}_*
