#!/bin/bash
# ref.sh: the program of mrg without my changes, rendered from the guard views (base.txt) into seasons_ref/out
S=/tmp/claude-0/s/948675706019/scratchpad; cd $S/seasons_ref; . $S/env.sh
$SLOT ninja -C build 2>&1 | grep -E "error|FAILED"; mkdir -p out; cp $S/seasons/base.txt .
$SLOT xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 512 --shots $S/seasons_ref/base.txt $S/seasons_ref/out --size 960 540 --frames 6 </dev/null 2>&1 | grep -iE "error|missing"; ls out | wc -l
