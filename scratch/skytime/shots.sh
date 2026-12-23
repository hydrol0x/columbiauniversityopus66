#!/bin/bash
# shots.sh LIST OUT W H FRAMES [TEX]: from the work tree, through $SLOT
xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex ${6:-1024} --shots "$1" "$2" --size $3 $4 --frames $5 2>&1 | grep -v "^bk\|^  " | tail -${LINES_:-30}
