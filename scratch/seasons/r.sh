#!/bin/bash
# r.sh LIST OUTDIR [TEX] [W H]: render the shots in the list
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ae0b6a7369368ad07; S=/tmp/claude-0/s/948675706019/scratchpad; . $S/env.sh; export POSES=$PWD/poses_mine.json
$SLOT xvfb-run -a -s "-screen 0 1920x1080x24" ./build/morningside --tex ${3:-1024} --shots $1 $2 --size ${4:-960} ${5:-540} --frames ${6:-6} </dev/null 2>&1 | grep -iE "error|day |missing"
