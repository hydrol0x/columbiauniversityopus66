#!/bin/bash
# one turn in the queue: far levels again, then our pictures
V=/tmp/claude-0/s/948675706019/scratchpad/vehicles; W=/home/user/columbiauniversityopus66/.claude/worktrees/agent-a8603a64798d56e99; . $V/../env.sh; cd $W
(blender -b --python $W/tools/blender/street_cars.py -- $V/mdl2; blender -b --python $W/tools/blender/street_trucks.py -- $V/mdl2) > $V/blender2.log 2>&1
cp $V/mdl2/*.mdl $W/assets/models/; cp $W/build/morningside $V/ms1
xvfb-run -a -s "-screen 0 1280x800x24" $V/ms1 --tex 512 --shots $V/list1.txt $V/a1 --size 960 540 --frames 6 > $V/a1.log 2>&1
