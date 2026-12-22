#!/bin/bash
H=/tmp/claude-0/s/948675706019/scratchpad/hamilton
FR=2 python3 $H/cmp.py $H/r11 cornerNE=122,-116,44.3,-128,-8,55,0 | grep "done\|rror"
timeout 420 ./build/morningside --robot $H/robot.csv > $H/robot.log 2>&1
