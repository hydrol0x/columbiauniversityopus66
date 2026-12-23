#!/bin/bash
# r.sh LIST OUT [w h]
S=/tmp/claude-0/s/948675706019/scratchpad; export SLOT=$S/slot; . $S/env.sh; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-afae4eb49470e1fd7; export POSES=$PWD/poses_mine.json; [ -f $POSES ] || cp $S/poses_pool.json $POSES
mkdir -p $2; $SLOT xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 512 --shots $1 $2 --size ${3:-1600} ${4:-900} --frames 4 2>&1 | grep -iE "error|no proto|missing|warn" | head
