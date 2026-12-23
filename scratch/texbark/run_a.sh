#!/bin/bash
. /tmp/claude-0/s/948675706019/scratchpad/env.sh; cd /tmp/claude-0/s/948675706019/scratchpad/texbark/snap_a; export POSES=/tmp/claude-0/s/948675706019/scratchpad/poses_pool.json
xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 2048 --shots /tmp/claude-0/s/948675706019/scratchpad/texbark/cams1.txt /tmp/claude-0/s/948675706019/scratchpad/texbark/close_a --size 1280 720 --frames 8
TEX=1024 FRAMES=4 python3 /tmp/claude-0/s/948675706019/scratchpad/reshoot.py /tmp/claude-0/s/948675706019/scratchpad/texbark/shots_a 348 46 288 362 1520 2120 884 1300 350 38
