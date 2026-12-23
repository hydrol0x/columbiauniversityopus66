#!/bin/bash
# time.sh: milliseconds of one frame at Broadway and 116th, 2560x1440
S=/tmp/claude-0/s/948675706019/scratchpad
one() { t0=$(date +%s.%N); xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 2048 --shots $S/markings/tm/shots.txt $S/markings/tm/out --size 2560 1440 --frames $1 >/dev/null 2>&1; t1=$(date +%s.%N); python3 -c "print($t1-$t0)"; }
a=$(one 20); b=$(one 420); a2=$(one 20); b2=$(one 420); python3 -c "print('frame ms', ($b-$a)/400*1000, ($b2-$a2)/400*1000, 'runs', $a,$b,$a2,$b2)"
PASSTIME=1 xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 2048 --shots $S/markings/tm/shots.txt $S/markings/tm/out --size 2560 1440 --frames 48 2>/dev/null | grep "ms$" | tail -2
