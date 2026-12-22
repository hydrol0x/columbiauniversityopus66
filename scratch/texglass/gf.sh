#!/bin/bash
# gf.sh OUT: as $S/edge/lf.sh, every 8 seconds
S=/tmp/claude-0/s/948675706019/scratchpad; O=$S/texglass/$1; rm -rf $O; mkdir -p $O; export FILM=$S/refvid/tour CAMS=$S/refvid/tour.poses.json
L=($(python3 - <<'P'
import json; S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'; P=json.load(open(S+'tour.poses.json')); F=json.load(open(S+'tour.fit.json')); o=[]
for a in range(0,2016,10):
    c=[(F[s][0]*F[s][0]/F[s][1]/(1+F[s][2]/10),s) for s in (str(k) for k in range(a,a+10,2)) if s in P and s in F]
    if c: o.append(max(c)[1])
for k in range(4): print(','.join(o[k::4]))
P
)); for k in 0 1 2 3; do (sleep $((k*2)); xvfb-run -a python3 $S/texglass/gf.py $O ${L[$k]} 2>&1 | tail -1) & done; wait; ls $O | wc -l
