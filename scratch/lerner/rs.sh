#!/bin/bash
# rs.sh TEX sec... : render the solved cameras
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a178c82f1f8dffae2; . /tmp/claude-0/s/948675706019/scratchpad/env.sh; L=/tmp/claude-0/s/948675706019/scratchpad/lerner; T=$1; shift
python3 - "$@" > $L/shots.txt <<'P'
import json,sys
c=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/lerner/cams.json'))
for s in sys.argv[1:]: x,y,z,a,p,r=c[s]; print(f's{s} {__import__("os").environ.get("PRE","overcast")} {x:.3f} {y:.3f} {z:.3f} {a:.3f} {p:.3f} 55.5 {r:.3f}')
P
/tmp/claude-0/s/948675706019/scratchpad/slot timeout 400 xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex $T --shots $L/shots.txt $L/r --size 960 540 --frames 5 2>&1 | grep -E "error|rror|static|no proto"
