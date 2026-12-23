#!/bin/bash
# shot.sh LIST OUT COLS WIDTH: free views in one sheet; run it WITHOUT slot, it takes one itself for the drawing
S=/tmp/claude-0/s/948675706019/scratchpad; rm -f $2; $S/slot python3 $S/plants2/pc.py view ${TAG:-e} $1 2>&1 | grep -v "^\[" | tail -3; cd $S/plants2/o; python3 ../sheet.py $2 ${4:-2400} $3 $(awk 'NF>7{print "v_"$1"_'${TAG:-e}'.jpg"}' $1)
