#!/bin/bash
# rend.sh OUT WIDTH COLS SPEC... : cut-outs film | ours in one sheet
S=/tmp/claude-0/s/948675706019/scratchpad; O=$1; W=$2; C=$3; shift 3; rm -f $O; $S/slot python3 $S/plants2/pc.py crop ${TAG:-e} "$@" > $S/plants2/log.txt 2>&1; grep -iE "error|no proto|no species" $S/plants2/log.txt | sort | uniq -c | head -5; L=""; for k in "$@"; do k=$(echo $k | cut -d, -f1,2 | tr , _ | tr -d :); L="$L ${k}_film.jpg ${k}_${TAG:-e}.jpg"; done; cd $S/plants2/o; python3 ../sheet.py $O $W $C $L; ls -la $O; date -u
