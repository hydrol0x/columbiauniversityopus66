#!/bin/bash
# morningside
echo "DISPLAY=$DISPLAY"; glxinfo -B 2>/dev/null | grep -E "renderer string|OpenGL version" ; ./build/morningside --shots /tmp/claude-0/s/948675706019/scratchpad/edge/t1.txt /tmp/claude-0/s/948675706019/scratchpad/edge/tt --size 1920 1080 --frames 60 > /tmp/fr.log 2>&1 & p=$!; for i in $(seq 1 14); do sleep 3; nvidia-smi --query-gpu=utilization.gpu,clocks.gr,memory.used --format=csv,noheader | tr '\n' ' '; ps -o %cpu= -p $p | tr '\n' ' '; done; wait $p; tail -5 /tmp/fr.log
