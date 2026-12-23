#!/bin/bash
# (morningside, through xvfb-run) as shots.sh, once with the sky drawn over many frames as in play, once at once
W=/tmp/claude-0/s/948675706019/scratchpad/skytime; export LINES_=400
SKYSTEP=1 $W/shots.sh $1 $W/ta 960 540 260 512 | grep -iE "error|incompl|segm"; $W/shots.sh $1 $W/tb 960 540 260 512 | grep -iE "error|incompl|segm"
