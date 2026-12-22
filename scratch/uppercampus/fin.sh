#!/bin/bash
. /tmp/claude-0/s/948675706019/scratchpad/uppercampus/e.sh

$SLOT ninja -C build morningside > $U/build.log 2>&1; echo built $(date +%T)
$SLOT ./build/morningside --walk tests/walks.txt > $U/walk.log 2>&1 && echo walk ok $(date +%T) || { echo WALK FAIL; tail -5 $U/walk.log; }
$SLOT ./build/morningside --walk $U/w2.txt > $U/w2.log 2>&1
$SLOT ./build/morningside --robot $U/robot.csv > $U/robot.txt 2>&1; echo robot done $(date +%T)
