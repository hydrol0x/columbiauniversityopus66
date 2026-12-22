#!/bin/bash
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a6f2d64f811faa264; . /tmp/claude-0/s/948675706019/scratchpad/env.sh; export POSES=$PWD/poses_mine.json
xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 1024 --shots /tmp/claude-0/s/948675706019/scratchpad/schermerhorn/l5.txt /tmp/claude-0/s/948675706019/scratchpad/schermerhorn/r5 --size 960 540 --frames 4 2>&1 | tail -1
SCHCUT=1 python3 /tmp/claude-0/s/948675706019/scratchpad/schermerhorn/cmp.py /tmp/claude-0/s/948675706019/scratchpad/schermerhorn/c5 810 816 848 712 716
