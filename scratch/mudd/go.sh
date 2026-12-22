#!/bin/bash
# go.sh SHOTLIST OUT RANKDIR SECS...
. /tmp/claude-0/s/948675706019/scratchpad/mudd/env.sh; L=$1; D=$2; RD=$3; shift 3; [ -s $O/secs.txt ] && set -- $(cat $O/secs.txt)
ninja -C build 2>&1 | grep -E 'error|FAILED|Linking' ; [ ${PIPESTATUS[0]} = 0 ] || exit 1
[ -n "$L" ] && [ -s "$L" ] && { MUDDCOUNT=1 xvfb-run -a -s '-screen 0 1280x800x24' ./build/morningside --tex 256 --shots $L $D --size 960 540 --frames 3 2>&1 | grep -E 'tris schap|rror'; python3 - $L $D <<'P'
import sys
from PIL import Image,ImageDraw
n=[l.split()[0] for l in open(sys.argv[1]) if l.strip()]; c=2 if len(n)>1 else 1; im=Image.new('RGB',(960*c,540*((len(n)+c-1)//c)))
for i,k in enumerate(n):
    a=Image.open(f'{sys.argv[2]}/{k}.jpg'); ImageDraw.Draw(a).text((5,5),k,fill=(255,0,0)); im.paste(a,((i%c)*960,(i//c)*540))
im.save(sys.argv[2]+'/all.jpg',quality=88)
P
}
[ $# -gt 0 ] && timeout 200 python3 tools/video_match.py rank $RD "$@"
