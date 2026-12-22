#!/bin/bash
# go.sh OUTDIR specs... : run crops on the machine
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a37f5a99f6052d3f0; S=/tmp/claude-0/s/948675706019/scratchpad; . $S/env.sh; export POSES=$PWD/poses_mine.json; mkdir -p $1; [ -f $1/k.txt ] || echo x > $1/k.txt
$S/slot python3 $S/casa4k/py/crops.py "$@" 2>&1 | tail -12
