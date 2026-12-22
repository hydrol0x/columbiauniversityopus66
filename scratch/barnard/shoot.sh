#!/bin/bash
# shoot.sh LIST
W=/home/user/columbiauniversityopus66/.claude/worktrees/agent-a29814c83781ba031; S=/tmp/claude-0/s/948675706019/scratchpad; cd $W
grep -E "$1" $S/barnard/shots.txt > $S/barnard/l.txt; mkdir -p $S/barnard/r
$S/slot timeout 400 xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 512 --shots $S/barnard/l.txt $S/barnard/r --size 960 540 --frames 6 2>&1 | grep -iE "no proto|missing|error|MISSING|not available" | head
ls -la $S/barnard/r | tail -8
