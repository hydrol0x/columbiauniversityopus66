#!/bin/bash
# gy.sh: guard views against plain mrg, then a sheet of the year from four places
S=/tmp/claude-0/s/948675706019/scratchpad; $S/seasons/ref.sh; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ae0b6a7369368ad07; . $S/env.sh
rm -rf $S/seasons/m4 $S/seasons/yr; mkdir -p $S/seasons/m4 $S/seasons/yr
$SLOT bash -c "xvfb-run -a -s '-screen 0 1280x800x24' ./build/morningside --tex 512 --shots $S/seasons/base.txt $S/seasons/m4 --size 960 540 --frames 6 </dev/null 2>&1 | grep -iE 'error|missing'; xvfb-run -a -s '-screen 0 1280x800x24' ./build/morningside --tex 512 --shots $S/seasons/year.txt $S/seasons/yr --size 800 450 --frames 6 </dev/null 2>&1 | grep -iE 'error|missing'"
python3 $S/seasons/cmp.py $S/seasons_ref/out $S/seasons/m4
python3 - <<'P'
import cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/seasons/'; R=[]
for d in ['0405','0416','0427','0520','1007','1102','1117','1204']:
    r=[]
    for v in ('cw','low','up','van'): m=cv2.resize(cv2.imread(S+'yr/%s_%s.jpg'%(v,d)),(560,315),interpolation=cv2.INTER_AREA); r.append(m)
    cv2.putText(r[0],d,(8,300),0,.8,(0,255,255),2); R.append(np.hstack(r))
cv2.imwrite(S+'year.jpg',np.vstack(R),[1,88])
P
date -u; echo allended
