#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad; for n in 30 330; do xvfb-run -a ./build/morningside --shots $S/edge/t1.txt $S/edge/tt --size 1920 1080 --frames $n 2>&1 | grep "static +" | sed "s/^/$n /"; done
