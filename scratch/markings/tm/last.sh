#!/bin/bash
# morningside: bake the open-sky map in this machine's own copy, render the last pictures over it, keep the map aside, put the old one back
S=/tmp/claude-0/s/948675706019/scratchpad; F=assets/light/open.pak; O=$S/markings/tm/out; mkdir -p $O; cp $F /tmp/open_old.pak
timeout 500 xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --bake open 2>&1 | tail -2; cp $F $O/open_new.pak
$S/markings/tm/look.sh $1 $O 2560 1440
python3 $S/markings/mf.py $O tour:1042 tour:1040 tour:962 tour:10 tour:16 drone1:56 drone1:62 drone2:80 2>&1 | tail -2
cp /tmp/open_old.pak $F; ls $O | tr '\n' ' '
