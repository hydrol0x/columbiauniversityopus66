#!/bin/bash
# triangles per plant and per view: SEC list
S=/tmp/claude-0/s/948675706019/scratchpad; L=/tmp/st$$.txt; rm -f $L
python3 - "$@" > $L <<'P'
import json,sys
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); P=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/refvid/tour.poses.json'))
for s in sys.argv[1:]: print('s'+s,'overcast',*['%.3f'%v for v in P[s][:6]])
P
SHRUBSTATS=1 DRAWSTATS=1 xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 512 --shots $L /tmp/sto --size 1920 1080 --frames 2 2>&1 | grep -v "^\[" | tail -${TAILN:-120}
