#!/bin/bash
L=$(dirname $0); MEASURE=1 $L/run.sh n5 $L/c.txt; rm -rf $L/now; $L/shots.sh $L/guard.txt $L/now 960 540 8 1024 > /dev/null 2>&1
