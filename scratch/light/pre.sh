#!/bin/bash
# pre.sh TREE OUT
S=/tmp/claude-0/s/948675706019/scratchpad; cd $1; rm -rf $S/ld/$2; mkdir -p $S/ld/$2; $S/slot xvfb-run -a ./build/morningside --shots $S/ld/pre.txt $S/ld/$2 --size 960 540 --frames 24 2>&1 | grep -iE "error|fail" | head; ls $S/ld/$2 | head -3
