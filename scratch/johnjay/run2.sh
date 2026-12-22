#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad; W=/home/user/columbiauniversityopus66/.claude/worktrees/agent-a7f067ec539eee886; cd $W
if [ -n "$ROBOT" ]; then JJDBG=1 xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --robot $S/johnjay/robot.csv > $S/johnjay/robot.log 2>&1; fi
if [ -n "$WALK" ]; then JJDBG=1 xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --walk tests/walks.txt > $S/johnjay/walk.log 2>&1; fi
exec $S/johnjay/run.sh "$@"
