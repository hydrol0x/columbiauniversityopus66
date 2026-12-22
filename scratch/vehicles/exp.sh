#!/bin/bash
V=/tmp/claude-0/s/948675706019/scratchpad/vehicles; W=/home/user/columbiauniversityopus66/.claude/worktrees/agent-a8603a64798d56e99; mkdir -p $V/mdl2
(blender -b --python $W/tools/blender/street_cars.py -- $V/mdl2; blender -b --python $W/tools/blender/street_trucks.py -- $V/mdl2) > $V/blender2.log 2>&1
echo exported >> $V/blender2.log
