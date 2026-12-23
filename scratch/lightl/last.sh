#!/bin/bash
L=$(dirname $0); $L/run.sh fin $L/last.txt; xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --walk tests/walks.txt > $L/walk.txt 2>&1; grep -c " ok " $L/walk.txt; grep -v " ok " $L/walk.txt | tail -6
