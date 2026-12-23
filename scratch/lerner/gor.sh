#!/bin/bash
# go.sh TEX sec... : build and render the solved cameras while holding one slot
W=/home/user/columbiauniversityopus66/.claude/worktrees/agent-a178c82f1f8dffae2; cd $W; . /tmp/claude-0/s/948675706019/scratchpad/env.sh; L=/tmp/claude-0/s/948675706019/scratchpad/lerner; T=$1; shift
python3 - "$@" > $L/shots.txt <<'P'
import json,sys,os
c=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/lerner/cams.json'))
for s in sys.argv[1:]:
    if ',' in s: n,p,*v=s.split(','); print(n,p,*v); continue
    x,y,z,a,p,r=c[s]; print(f's{s} {os.environ.get("PRE","overcast")} {x:.3f} {y:.3f} {z:.3f} {a:.3f} {p:.3f} 55.5 {r:.3f}')
P
cat > $L/inner.sh <<P
cd $W; ninja -C build 2>&1 | grep -E "error|FAILED|Linking"; [ \${PIPESTATUS[0]} = 0 ] || exit 1
timeout 600 xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex $T --shots $L/shots.txt $L/r --size ${SZ:-960 540} --frames ${FR:-5} 2>&1 | grep -E "rror|static|no proto|lerner"
P
echo "timeout 500 ./build/morningside --robot $L/robot.csv 2>&1 | grep -E '^robot|indoors|trap' | head -40 > $L/robot.log" >> $L/inner.sh
/tmp/claude-0/s/948675706019/scratchpad/slot bash $L/inner.sh
