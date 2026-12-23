#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad; mkdir -p $S/speed/$1
xvfb-run -a ./build/morningside --shots $S/speed/views.txt $S/speed/$1 --size 1920 1080 --frames 16 2>&1 | grep -iE "error|undecl|link|missing|16_dr" | head -20
