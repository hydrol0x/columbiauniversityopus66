#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad; ES=1 xvfb-run -a ./build/morningside --shots $S/speed/v4.txt /dev/shm/spdes --size 1920 1080 --frames 16 2>&1 | grep -iE "error|undecl|link|warn|tris, " | head -30; mkdir -p /dev/shm/spr; for f in 03_walk 06_lawnclose 09_broadway 16_drone2; do cp $S/speed/ref2/$f.jpg /dev/shm/spr/; done; python3 $S/speed/cmp.py /dev/shm/spdes /dev/shm/spr
