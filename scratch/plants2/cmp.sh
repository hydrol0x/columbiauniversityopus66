#!/bin/bash
# cmp.sh TAG OUT KEY... : film | before | now for cut-outs, stacked
P=/tmp/claude-0/s/948675706019/scratchpad/plants2; T=$1; O=$2; shift 2; [ -n "$NOSHOT" ] || $SLOT python3 $P/pc.py crop $T "$@" 2>&1 | grep -iE "error|solved"; cd $P/o; L=""
for k in "$@"; do k=$(echo $k | cut -d, -f1,2 | tr , _ | tr -d :); for t in film a $T; do f=${k}_$t.jpg; [ -f $f ] && L="$L $f" || L="$L ${k}_film.jpg"; done; done; python3 ../sheet.py ../$O.jpg ${W:-2250} 3 $L
