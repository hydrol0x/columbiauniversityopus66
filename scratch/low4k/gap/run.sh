#!/bin/bash
# morningside gap finder (run on the machine that holds the dump)
cd /tmp/claude-0/s/948675706019/scratchpad/low4k/gap/; [ -f low.bin ] || { echo no dump here; exit 3; }
g++ -O3 -pthread -o gapr gap.cpp && ./gapr low.bin cams.txt . && python3 -c "
import cv2,glob,os
for f in glob.glob('*.ppm'): cv2.imwrite(f[:-4]+'.jpg',cv2.imread(f),[1,85]); os.remove(f)"
