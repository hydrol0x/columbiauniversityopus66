#!/bin/bash
J=/tmp/claude-0/s/948675706019/scratchpad/johnjay
$J/run.sh g 1528 1532 1540 152 1666 near=91.5,-229.5,41.4,-85,12,55 lobby=86,-228.5,41.4,-90,14,60 wend=48,-240,41.4,-62,24,62 street=80,-270,39.6,60,18,75 dusk=88,-222,41.4,-100,14,60,0,dusk
cd $J && NOOCCLUDE=1 python3 rr.py h 1528 wend=48,-240,41.4,-62,24,62 lobby=86,-228.5,41.4,-90,14,60
