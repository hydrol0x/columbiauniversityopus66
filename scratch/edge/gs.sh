#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad; xvfb-run -a ./build/morningside --tex 1024 --shots $S/edge/g3.txt $S/edge/g3 --size 1200 800 --frames 6 2>&1 | grep -iE "error|undecl"
