#!/bin/bash
# bench3.sh: speed test of ./build/morningside twice, marks on and off, printed
S=/tmp/claude-0/s/948675706019/scratchpad; D=$(mktemp -d); for k in 1 2; do $S/markings/tm/bench.sh $D/on$k; NOMARKS=1 $S/markings/tm/bench.sh $D/off$k; done
for f in on1 off1 on2 off2; do echo "== $f"; cat $D/$f; done; rm -r $D
