#!/bin/bash
L=$(dirname $0); $L/run.sh fin $L/fin.txt; rm -rf $L/now; $L/shots.sh $L/guard.txt $L/now 960 540 8 1024 > /dev/null 2>&1; xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --walk tests/walks.txt 2>&1 | tail -1
ES=1 xvfb-run -a ./build/morningside --shots $L/one.txt $L/xes --size 640 400 --frames 4 2>&1 | grep -iE "error|undecl|link|warn|static \+" | head
