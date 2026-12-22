#!/bin/bash
# every line waits for its own turn, one after the other
G=/tmp/claude-0/s/948675706019/scratchpad/groundmat
$G/shot.sh fa $G/fin_aa 2048 960 540 6 > $G/fa1.log 2>&1
$G/shot.sh fa $G/fin_ab 2048 960 540 6 > $G/fa2.log 2>&1
$G/shot.sh fx $G/extra.txt 1024 960 540 4 > $G/fx.log 2>&1
$G/vm.sh colour 96 144 154 > $G/final.colour 2>&1
NOOCCLUDE=1 $G/shot.sh ta $G/fin.txt 256 320 180 1 > $G/ta.log 2>&1
NOOCCLUDE=1 $G/base.sh tb $G/fin.txt 256 320 180 1 > $G/tb.log 2>&1
$G/base.sh fb $G/fin_aa 2048 960 540 6 > $G/fb1.log 2>&1
$G/base.sh fb $G/fin_ab 2048 960 540 6 > $G/fb2.log 2>&1
