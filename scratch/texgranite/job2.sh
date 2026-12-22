#!/bin/bash
# job.sh OUTDIR "SECONDS" "CAMERAS.txt" : film frames at 640x360 and close views, from the current folder
S=/tmp/claude-0/s/948675706019/scratchpad; export MORNINGSIDE_CACHE=$S/texcache; unset FRAMES; O=$1; mkdir -p $O
[ -n "$2" ] && TEX=${TEX:-1024} FRAMES=${FR:-3} python3 $S/reshoot.py $O $2
[ -n "$3" ] && xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 2048 --shots $3 $O --size ${SZ:-960 540} --frames ${FC:-6}
