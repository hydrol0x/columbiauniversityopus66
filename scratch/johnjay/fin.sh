#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad; J=$S/johnjay; W=/home/user/columbiauniversityopus66/.claude/worktrees/agent-a7f067ec539eee886; cd $W
xvfb-run -a -s "-screen 0 1280x800x24" $J/ms_dbg --walk $W/tests/walks.txt 2>&1 | grep JJTRI
$J/rk.sh
ROBOT=1 WALK=1 $J/run2.sh f 1540 1528 1532 152 1622 corner=140.3,-281,41.5,115,8,45 northw=55,-222,41.4,-45,16,62 link=94,-229,41.4,-60,12,60 $EXTRA
