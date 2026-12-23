#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad; ES=1 xvfb-run -a ./build/morningside --shots $S/seasons/x.txt $S/seasons/xes --size 640 400 --frames 4 2>&1 | grep -iE "error|undecl|link|warn|static \+" | head -30
