#!/bin/bash
G=/tmp/claude-0/s/948675706019/scratchpad/groundmat
$G/shot.sh iv5 $G/iv.txt 2048 960 540 6 > $G/iv5.log 2>&1
$G/vm.sh colour 96 144 154 > $G/last.colour 2>&1
$G/shot.sh fc $G/fin_aa 2048 960 540 6 > $G/fc1.log 2>&1
$G/shot.sh fc $G/fin_ab 2048 960 540 6 > $G/fc2.log 2>&1
$G/shot.sh fx2 $G/extra.txt 1024 960 540 6 > $G/fx2.log 2>&1
NOOCCLUDE=1 $G/shot.sh tc $G/fin.txt 256 320 180 1 > $G/tc.log 2>&1
