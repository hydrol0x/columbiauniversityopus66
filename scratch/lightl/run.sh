#!/bin/bash
# run.sh OUT LISTS... : builds, renders all lists into OUT
L=$(dirname $0); O=$1; shift; cmake -B build > /dev/null; ninja -C build 2>&1 | grep -E "error|FAILED" | head -20; cat "$@" > $L/all.txt; rm -rf $L/$O; $L/shots.sh $L/all.txt $L/$O 960 540 ${FR:-10} 1024 2>&1 | grep -iE "error|fail|LIGHT gain" | awk "!s[\$0]++" | tail -40
