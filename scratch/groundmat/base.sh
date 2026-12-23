#!/bin/bash
# base.sh OUT LIST TEX W H FRAMES : the same views on untouched main
G=/tmp/claude-0/s/948675706019/scratchpad/groundmat; cd $G/base; mkdir -p $G/$1
exec /tmp/claude-0/s/948675706019/scratchpad/slot xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex $3 --shots $2 $G/$1 --size $4 $5 --frames $6
