#!/bin/bash
# close.sh LIST OUT W H TEX FRAMES
S=/tmp/claude-0/s/948675706019/scratchpad; cd /tmp/claude-0/s/948675706019/scratchpad/texglass/oldtree; . $S/env.sh

mkdir -p $S/texglass/$2; LP_NUM_THREADS=3 xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex $5 --shots $S/texglass/$1 $S/texglass/$2 --size $3 $4 --frames ${FR:-6}
