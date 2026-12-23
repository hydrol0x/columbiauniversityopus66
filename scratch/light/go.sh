#!/bin/bash
# go.sh NAME [variants] [seconds]: dump into scratch ld, then keep it in lightdata
S=/tmp/claude-0/s/948675706019/scratchpad; cp $S/light/dump.py $S/ld/dump.py; rm -rf $S/ld/out; mkdir -p $S/ld/out
for k in 1 2 3; do $S/slot python3 $S/ld/dump.py $S/ld/out "${2:-base}" $3 2>&1 | tail -1 | cut -c1-200; [ "$(ls $S/ld/out | wc -l)" -gt 0 ] && break; sleep 5; done
rm -rf $S/lightdata/$1; mv $S/ld/out $S/lightdata/$1; ln -sfn $S/lightdata/$1 $S/light/$1; ls $S/lightdata/$1 | wc -l
