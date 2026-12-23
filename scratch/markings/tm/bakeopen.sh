#!/bin/bash
# morningside: bake the open-sky map in this machine's own copy, look at two views, put the old map back
S=/tmp/claude-0/s/948675706019/scratchpad; F=assets/light/open.pak; cp $F $S/markings/tm/open_old.pak
timeout 500 xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --bake open 2>&1 | tail -4; ls -la $F $S/markings/tm/open_old.pak
$S/markings/tm/look.sh $1 $2 1920 1080; mv $S/markings/tm/open_old.pak $F
