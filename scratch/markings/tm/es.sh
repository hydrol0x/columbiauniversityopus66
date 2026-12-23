#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad; ES=1 xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 1024 --shots $S/markings/tm/s6.txt $S/markings/tm/out --size 1920 1080 --frames 6 2>&1 | grep -iE "error|warn|0:[0-9]|draws"
