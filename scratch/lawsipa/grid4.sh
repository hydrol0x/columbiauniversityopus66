#!/bin/bash
# video_match: runs far
W=/tmp/claude-0/s/948675706019/scratchpad/lawsipa; cd $W; export OPENBLAS_NUM_THREADS=2
for q in "$@"; do IFS=, read a b <<< "$q"; python3 $W/ba4.py $a $b h_${a}_$b > $W/h_${a}_$b.log 2>&1 & done; wait; grep -h "FINAL\|NEAR" $W/h_*.log
