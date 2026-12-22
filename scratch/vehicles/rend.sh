#!/bin/bash
# rend.sh DIR : build and draw DIR/list.txt
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a8603a64798d56e99; V=/tmp/claude-0/s/948675706019/scratchpad/vehicles
ninja -C build 2>&1 | tail -2; xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 1024 --shots $V/$1/list.txt $V/$1 --size ${2:-960} ${3:-540} --frames ${4:-10} > $V/$1/log.txt 2>&1; grep -i "error\|vehicles:" $V/$1/log.txt
