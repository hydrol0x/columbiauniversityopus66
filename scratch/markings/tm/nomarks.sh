#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad; NOMARKS=1 xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 2048 --shots $1 $2 --size 1920 1080 --frames 14 >/dev/null 2>&1
