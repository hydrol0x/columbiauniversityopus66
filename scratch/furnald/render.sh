#!/bin/bash
# render.sh LIST OUT FRAMES : waits for a running cook of mine, then renders
D=/tmp/claude-0/s/948675706019/scratchpad/furnald; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a062b9b3c045035b3; . /tmp/claude-0/s/948675706019/scratchpad/env.sh
for i in $(seq 200); do grep -q real $D/cook.log && break; sleep 1; done; mkdir -p $D/$2
xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 256 --shots $D/$1 $D/$2 --size 640 360 --frames ${3:-2} 2>&1 | tail -4
