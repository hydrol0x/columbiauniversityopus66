#!/bin/bash
# shot.sh LIST OUT COLS WIDTH: free views in one sheet
S=/tmp/claude-0/s/948675706019/scratchpad; python3 $S/plants2/pc.py view e $1 2>&1 | grep -v "^\[" | tail -3; cd $S/plants2/o; rm -f $2; python3 ../sheet.py $2 ${4:-2400} $3 $(awk 'NF>7{print "v_"$1"_e.jpg"}' $1)
