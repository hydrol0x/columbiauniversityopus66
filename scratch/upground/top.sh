#!/bin/bash
# top.sh LIST OUTDIR [W H] : stills from a list, run from the work tree through $SLOT
exec xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 1024 --shots $1 $2 --size ${3:-1920} ${4:-1080} --frames 6
