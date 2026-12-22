#!/bin/bash
# shot.sh LIST OUTDIR FRAMES
WT=/home/user/columbiauniversityopus66/.claude/worktrees/agent-a00b9457db546b606
cd $WT; xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 512 --shots $1 $2 --size 960 540 --frames ${3:-6} 2>&1 | tail -3
