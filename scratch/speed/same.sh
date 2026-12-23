#!/bin/bash
# same.sh: the 16 views at 1920x1080 against speed/ref; KEEP="names" copies some back
S=/tmp/claude-0/s/948675706019/scratchpad; D=/dev/shm/spd; mkdir -p $D
xvfb-run -a ./build/morningside --shots $S/speed/views.txt $D --size 1920 1080 --frames 16 2>&1 | grep -iE "error|undecl|link|missing" | head -20
python3 $S/speed/cmp.py $D $S/speed/ref; mkdir -p $S/speed/new; for f in $KEEP; do cp $D/$f.jpg $S/speed/new/; done
