#!/bin/bash
# bench.sh OUT: the program's own speed test, its table kept
QUICK=${Q:-200} xvfb-run -a -s "-screen 0 2560x1440x24" ./build/morningside --bench --size 2560 1440 2>&1 | grep -v "^ *$" | tail -60 > $1; cp bench.txt $1.table 2>/dev/null; true
