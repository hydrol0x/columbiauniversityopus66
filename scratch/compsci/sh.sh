#!/bin/bash
# sh.sh LIST OUTDIR : stills with morningside
S=/tmp/claude-0/s/948675706019/scratchpad; mkdir -p $2; for k in 1 2 3; do $S/slot xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 1024 --shots $1 $2 --size 1600 900 --frames 6 > $S/compsci/sh.log 2>&1 && break; sleep 5; done; grep -i "error\|no proto" $S/compsci/sh.log | head; ls $2 | head -20
