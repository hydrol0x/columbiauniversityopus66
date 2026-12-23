#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad; NOSILT=1 xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 2048 --shots $S/dirt/${2:-v}.txt $S/dirt/$1 --size 1920 1080 --frames 14 2>&1 | grep -iE "error"; exit 0
