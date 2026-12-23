#!/bin/bash
# go.sh LIST OUTNAME [W H]: render the views of LIST into $S/wienv/OUTNAME
S=/tmp/claude-0/s/948675706019/scratchpad; mkdir -p $S/wienv/$2
$S/slot xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex ${T:-1024} --shots $S/wienv/$1 $S/wienv/$2 --size ${3:-1920} ${4:-1080} --frames 8 2>&1 | grep -iE "error|no proto|missing|warn|done" | head -20; ls $S/wienv/$2 | head
