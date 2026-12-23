#!/bin/bash
# job3.sh OUTDIR "SECONDS" CAMERAS.txt : full HD views, from the current folder
export NOBAKE=1; S=/tmp/claude-0/s/948675706019/scratchpad; export MORNINGSIDE_CACHE=$S/texcache; unset FRAMES; O=$1; mkdir -p $O
[ -n "$2" ] && TEX=2048 FRAMES=8 python3 $S/reshoot.py $O $2
[ -n "$3" ] && xvfb-run -a -s "-screen 0 1920x1080x24" ./build/morningside --tex 2048 --shots $3 $O --size 1920 1080 --frames 16 2>&1 | grep -v ":.*s,.*draws"
exit 0
