#!/bin/bash
# es.sh: compile every shader under browser rules (morningside, xvfb-run)
d=$(mktemp -d); printf 'a overcast -41 -107 43.4 -35 -18 55 0\nb summer -41 -107 43.4 -35 -18 55 0\n' | ES=1 xvfb-run -a -s "-screen 0 1280x800x24" build/morningside --tex 256 --shots - $d --size 640 360 --frames 3 > $d/log 2>&1; echo exit $?; grep -i -n "error\|warning\|fail\|version" $d/log | head -20; ls $d
