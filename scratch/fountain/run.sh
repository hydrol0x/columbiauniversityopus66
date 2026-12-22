#!/bin/bash
# run.sh TAG VIEW...: render and report shader trouble
S=/tmp/claude-0/s/948675706019/scratchpad; F=$S/fountain; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-af31096ce51e87281; . $S/env.sh; export TMPDIR=$F/tmp OMP_NUM_THREADS=2; $SLOT python3 $F/cmp.py "$@" 2>&1 | tail -3
