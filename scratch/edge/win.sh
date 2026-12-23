#!/bin/bash
# morningside
S=/tmp/claude-0/s/948675706019/scratchpad; mkdir -p $S/edge/win; (timeout -s INT 40 xvfb-run -a ./build/morningside --size 1920 1080 > /tmp/win.log 2>&1; echo "exit $?" >> /tmp/win.log) & 
for i in 1 2 3; do sleep 11; ffmpeg -loglevel error -y -f x11grab -video_size 1920x1080 -i :1 -frames:v 1 -q:v 3 $S/edge/win/w$i.jpg; done; wait; tail -4 /tmp/win.log
