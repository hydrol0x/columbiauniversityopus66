#!/bin/bash
# multi.sh OUT DIR "VIEW U V W H" ... : stacks film|ours strips
O=/tmp/claude-0/s/948675706019/scratchpad/plaza; cd $O; out=$1; dir=$2; shift 2; k=0; L=()
for a in "$@"; do python3 cut.py _m$k.jpg $dir $a; L+=("_m$k.jpg"); k=$((k+1)); done
python3 - $out "${L[@]}" <<'P'
import cv2,sys,numpy as np
a=[cv2.imread(f) for f in sys.argv[2:]]; w=max(x.shape[1] for x in a)
cv2.imwrite(sys.argv[1],np.vstack([cv2.copyMakeBorder(x,0,6,0,w-x.shape[1],cv2.BORDER_CONSTANT) for x in a]))
P
