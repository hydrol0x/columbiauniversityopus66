#!/usr/bin/env python3
# mont.py OUT cols cellw DIR sec,U,V,W[,H] ...   film above, ours below for each (4K pixel coordinates)
import sys; from PIL import Image, ImageDraw
out,cols,cw,d=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; cells=[]
for a in sys.argv[5:]:
    q=a.split(','); s=int(q[0]); U,V,W=map(float,q[1:4]); H=float(q[4]) if len(q)>4 else W*.5625
    im=Image.open(f'{d}/tour_{s:04d}.jpg'); w,h2=im.size; h=h2//2; k=w/3840.; b=[(U-W/2)*k,(V-H/2)*k,(U+W/2)*k,(V+H/2)*k]; ch=int(cw*H/W); c=Image.new('RGB',(cw,2*ch+4))
    for j in range(2): c.paste(im.crop((0,h*j,w,h*j+h)).crop([int(x) for x in b]).resize((cw,ch),3),(0,j*(ch+2)))
    ImageDraw.Draw(c).text((6,6),str(s),fill=(255,255,0)); cells.append(c)
rows=[cells[i:i+cols] for i in range(0,len(cells),cols)]; H=sum(max(c.size[1] for c in r)+6 for r in rows); o=Image.new('RGB',(cols*(cw+6),H)); y=0
for r in rows:
    for i,c in enumerate(r): o.paste(c,(i*(cw+6),y))
    y+=max(c.size[1] for c in r)+6
o.save(out,quality=88)
