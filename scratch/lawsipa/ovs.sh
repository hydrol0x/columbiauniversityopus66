#!/bin/bash
# video_match: runs far
W=/tmp/claude-0/s/948675706019/scratchpad/lawsipa; cd $W; o=$1; shift; L=""
for s in "$@"; do python3 $W/ov.py $W/ov_${s/:/_}.jpg $s & L="$L $W/ov_${s/:/_}.jpg"; done; wait
python3 -c "
import cv2,sys,numpy as np
I=[cv2.imread(p) for p in sys.argv[2:]]; n=2 if len(I)>1 else 1; I+= [I[0]*0]*((-len(I))%n); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(I[k:k+n]) for k in range(0,len(I),n)]),[1,85])" $o $L
