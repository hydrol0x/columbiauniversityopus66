#!/bin/bash
V=/tmp/claude-0/s/948675706019/scratchpad/vehicles; W=/home/user/columbiauniversityopus66/.claude/worktrees/agent-a8603a64798d56e99
for n in car_sedan car_suv car_taxi car_suvl car_hatch; do blender -b --python $W/tools/blender/street_cars.py -- $V/mdl2 $n > $V/bl_$n.log 2>&1 & done; wait; echo exported > $V/blender3.log
