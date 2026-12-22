#!/bin/bash
G=/tmp/claude-0/s/948675706019/scratchpad/groundmat; cd $G/base; mkdir -p $G/r0
exec /tmp/claude-0/s/948675706019/scratchpad/slot xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 1024 --shots $G/v3.txt $G/r0 --size 960 540 --frames 6
