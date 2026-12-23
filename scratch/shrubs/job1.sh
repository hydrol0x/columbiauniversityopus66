#!/bin/bash
# cook the layout, rank the bed frames, a few stills in other light; "base" also takes the stills with the older build for the triangle counts
S=/tmp/claude-0/s/948675706019/scratchpad; W=/home/user/columbiauniversityopus66/.claude/worktrees/agent-a0fdb3174ee1dd13a; cd $W; . $S/env.sh; export POSES=$W/poses_mine.json
if [ "$1" != cook ] && [ -f $S/shrubs/COOK ]; then rm $S/shrubs/COOK; python3 tools/cook_world.py $S/raw assets/world > $S/shrubs/cook.log 2>&1; fi
if [ "$1" = cook ]; then python3 tools/cook_world.py $S/raw assets/world > $S/shrubs/cook.log 2>&1; shift; fi
o=$1; shift
python3 tools/video_match.py rank $S/shrubs/$o "$@" > $S/shrubs/$o.txt 2>&1
[ -f $S/shrubs/$o.list ] && xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 512 --shots $S/shrubs/$o.list $S/shrubs/$o --size 960 540 --frames 4 > $S/shrubs/$o.shots.txt 2>&1
if [ ! -f $S/shrubs/base.shots.txt ]; then cd $S/shrubs/base; mkdir -p $S/shrubs/basepics; xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 512 --shots $S/shrubs/base.list $S/shrubs/basepics --size 960 540 --frames 4 > $S/shrubs/base.shots.txt 2>&1; fi
date >> $S/shrubs/$o.txt
