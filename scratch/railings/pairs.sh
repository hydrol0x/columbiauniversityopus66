#!/bin/bash
# pairs.sh DIR sec sec ...   snaps to the nearest solved camera
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ab50b650a88b29f02; S=/tmp/claude-0/s/948675706019/scratchpad; . $S/env.sh; D=$S/railings/$1; shift; mkdir -p $D
V=$(python3 - "$S" "$@" <<'P'
import json,sys
k=[int(x) for x in json.load(open(sys.argv[1]+'/refvid/tour.poses.json'))]; o=[]
for t in map(int,sys.argv[2:]):
    n=min(k,key=lambda q:abs(q-t))
    if abs(n-t)<=6 and n not in o: o.append(n)
print(' '.join(f'tour:{n}' for n in o))
P
)
echo $V; T=1 timeout 590 $S/slot $S/railings/own.sh python3 $S/film.py pair $D $V 2>&1 | grep -v "^\[" | tail -4
