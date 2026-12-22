#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad; export SLOT=$S/slot
$SLOT ninja -C build 2>&1 | tail -1
TEX=2048 FRAMES=10 $SLOT python3 $S/reshoot.py $S/texmetal/shots 144 152 236 254 256 260 264 276 286 308 446 910 912 930 984 992 584 660 1924 2174 2260 760 434 436 464 1380 2>&1 | tail -1
REPO=$PWD LIST=${L:-3} MIN=100 FULL=$S/texmetal/shots/ python3 $S/texmetal/mcol.py ${M:-VERDIGRIS BRONZE} 0 1100 | cut -c1-170
$SLOT xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 2048 --shots $S/texmetal/${V:-n2}.txt $S/texmetal/${V:-n2} --size 1280 720 --frames 16 2>&1 | tail -1
