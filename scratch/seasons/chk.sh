#!/bin/bash
# chk.sh: ES shaders, walk test, triangles and speed of the seasons, in one go on the graphics machine
S=/tmp/claude-0/s/948675706019/scratchpad
ES=1 xvfb-run -a ./build/morningside --tex 512 --shots $S/seasons/es.txt $S/seasons/xes --size 640 400 --frames 4 </dev/null 2>&1 | grep -iE "error|undecl|link|warn|static \+" | head -30; echo "ES done"
./build/morningside --walk tests/walks.txt </dev/null 2>&1 | tail -3
PASSTIME=1 xvfb-run -a -s "-screen 0 1920x1080x24" ./build/morningside --tex 1024 --shots $S/seasons/sp.txt $S/seasons/xes --size 1920 1080 --frames 40 </dev/null 2>&1 | grep -E " ms$|error|tri|inst" | tail -40
