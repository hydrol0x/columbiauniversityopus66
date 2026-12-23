#!/bin/bash
# look.sh LIST OUTDIR [W H]: free views, with the renderer's own words
S=/tmp/claude-0/s/948675706019/scratchpad; MARKDUMP=$S/markings/tm/dump.txt xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 2048 --shots $1 $2 --size ${3:-2560} ${4:-1440} --frames 14 2>&1 | grep -i -E "error|marking|missing|0:[0-9]|warn" | head -30
