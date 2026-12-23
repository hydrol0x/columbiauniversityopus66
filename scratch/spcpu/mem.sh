#!/bin/bash
# mem.sh: memory of the window program, step by step
PASSTIME=1 MEMTEST=1 timeout 300 xvfb-run -a -s '-screen 0 1920x1080x24' ./build/morningside --size 1600 900 2>&1 | grep -E 'WORLD|rror|gpu setup|most so|world built|collision'
