#!/bin/bash
# bench2.sh A B: the speed test of ./build/morningside twice, marks on (A) and off (B)
S=/tmp/claude-0/s/948675706019/scratchpad; for k in 1 2; do $S/markings/tm/bench.sh $1$k; [ -n "$2" ] && NOMARKS=1 $S/markings/tm/bench.sh $2$k; done; true
