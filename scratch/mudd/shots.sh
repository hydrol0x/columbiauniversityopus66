#!/bin/bash
# shots.sh LIST OUT [frames] [size]
. /tmp/claude-0/s/948675706019/scratchpad/mudd/env.sh
$SLOT xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex ${TEX:-256} --shots $1 $2 --size 960 540 --frames ${3:-2} 2>&1 | tail -2
python3 - $1 $2 <<'P'
import sys
from PIL import Image,ImageDraw
n=[l.split()[0] for l in open(sys.argv[1]) if l.strip()]; c=2 if len(n)>1 else 1; im=Image.new('RGB',(960*c,540*((len(n)+c-1)//c)))
for i,k in enumerate(n):
    a=Image.open(f'{sys.argv[2]}/{k}.jpg'); ImageDraw.Draw(a).text((5,5),k,fill=(255,0,0)); im.paste(a,((i%c)*960,(i//c)*540))
im.save(sys.argv[2]+'/all.jpg',quality=88)
P
