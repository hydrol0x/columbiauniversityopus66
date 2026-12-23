#!/bin/bash
# mv.sh OUT.jpg FILM SEC x y z yaw pitch fov [SEC x y ...] : film | ours from an own camera
S=/tmp/claude-0/s/948675706019/scratchpad; D=$S/upground; O=$1; F=$2; shift 2; rm -rf $D/mvd; : > $D/mv.txt; while [ $# -ge 7 ]; do echo "s$1 day $2 $3 $4 $5 $6 $7" >> $D/mv.txt; shift 7; done
$S/slot $D/top.sh $D/mv.txt $D/mvd 1920 1080 2>&1 | grep -i "error" ; python3 - $O $F <<'P'
import cv2,glob,sys,numpy as np,re
R='/tmp/claude-0/s/948675706019/scratchpad/refvid/'; o=[]
for l in open('/tmp/claude-0/s/948675706019/scratchpad/upground/mv.txt'):
    n=l.split()[0]; a=cv2.imread(R+sys.argv[2]+f'/f_{int(n[1:])//2+1:04d}.jpg'); b=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/upground/mvd/'+n+'.jpg'); r=lambda i:cv2.resize(i,(960,540),interpolation=cv2.INTER_AREA); f=r(a); cv2.putText(f,sys.argv[2]+':'+n[1:],(6,20),0,.6,(0,255,255),2); o.append(np.hstack([f,r(b)]))
cv2.imwrite(sys.argv[1],np.vstack(o),[1,88])
P
