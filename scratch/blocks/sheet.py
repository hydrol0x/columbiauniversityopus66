import sys
from PIL import Image, ImageDraw
S='/tmp/claude-0/s/948675706019/scratchpad'
out=sys.argv[1]; secs=sys.argv[2:]
import os
W,H=640,360
rows=[]
for s in secs:
    p='%s/full/%04d.png'%(S,int(s))
    if os.path.exists(p): i=Image.open(p).convert('RGB')
    else:
        i=Image.new('RGB',(1280,360)); i.paste(Image.open('%s/all/f_%04d.jpg'%(S,int(s)//2+1)).convert('RGB').resize((640,360)),(0,0))
    ImageDraw.Draw(i).text((5,5),s,fill=(255,255,0)); rows.append(i)
o=Image.new('RGB',(1280,360*len(rows)))
for k,i in enumerate(rows): o.paste(i,(0,360*k))
o.save(out,quality=90)
