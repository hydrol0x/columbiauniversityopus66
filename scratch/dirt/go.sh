#!/bin/bash
# go.sh NAME [list] : morningside views, with and without silt
S=/tmp/claude-0/s/948675706019/scratchpad; L=${2:-v}; cd "$PWD"
SILTDUMP=/tmp/silt_$$.ppm xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 2048 --shots $S/dirt/$L.txt $S/dirt/$1 --size 1920 1080 --frames 14 2>&1 | grep -iE "error|warn|silt|rror:|^[a-z0-9_]+: "
python3 -c "
import cv2; i=cv2.imread('/tmp/silt_$$.ppm'); cv2.imwrite('$S/dirt/$1/map.jpg',i,[1,85])"; rm -f /tmp/silt_$$.ppm
[ -n "$OFF" ] && NOSILT=1 xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 2048 --shots $S/dirt/$L.txt $S/dirt/$1_off --size 1920 1080 --frames 14 2>&1 | grep -iE "error"
exit 0
