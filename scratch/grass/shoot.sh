#!/bin/bash
# shoot.sh LIST OUTDIR [frames] [w h]
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ae3cacda2dfa55618
exec /tmp/claude-0/s/948675706019/scratchpad/slot xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 1024 --shots $1 $2 --size ${4:-960} ${5:-540} --frames ${3:-6}
