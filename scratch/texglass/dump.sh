#!/bin/bash
# dump.sh LIST W H : one engine run that writes glass data for offline shading
cd /tmp/claude-0/s/948675706019/scratchpad/texglass/tree; . /tmp/claude-0/s/948675706019/scratchpad/env.sh; T=/tmp/claude-0/s/948675706019/scratchpad/texglass
GDUMP=1 LP_NUM_THREADS=3 xvfb-run -a -s "-screen 0 1280x800x24" ./morningside_dump --tex 512 --shots $T/$1.txt $T/d --size $2 $3 --frames 2
