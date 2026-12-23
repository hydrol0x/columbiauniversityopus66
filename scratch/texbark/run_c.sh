#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad; . $S/env.sh; cd $S/texbark/snap_c; export POSES=$S/poses_pool.json; T=$S/texbark
todo() { for s in $1; do [ -f $T/shots_c/$(printf %04d $s).png ] || echo -n "$s "; done; }
for k in 1 2; do L=$(todo "348 46 362 288 1520 2120 884 1300 38 2164 1112"); [ -n "$L" ] && TEX=1024 FRAMES=4 python3 $S/reshoot.py $T/shots_c $L; done
for k in 1 2 3; do grep -v "^$" $T/cams1.txt | while read n r; do [ -f $T/close_c/$n.jpg ] || echo "$n $r"; done > $T/cams_leftc.txt; [ -s $T/cams_leftc.txt ] && xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 2048 --shots $T/cams_leftc.txt $T/close_c --size 1120 640 --frames 6; done
