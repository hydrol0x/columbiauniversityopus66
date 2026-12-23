import re,sys
from PIL import Image,ImageDraw
S='/tmp/claude-0/s/948675706019/scratchpad/'
R=[]
for l in open(S+'plants/beds.txt'):
    m=re.match(r'(\d+) (\w+) x (\S+) y (\S+) .*?tour:(\d+)@(\d+),(\d+)\((\d+)m\)',l)
    if m: R.append((int(m[1]),m[2],int(m[5]),int(m[6]),int(m[7]),int(m[8])))
import os
R=[r for r in R if r[5]<60 and os.path.exists(S+'refvid/tour/f_%04d.jpg'%(r[2]//2+1))]
def sheet(rs,out,cols=3,w=640,h=400):
    o=Image.new('RGB',(cols*w,(len(rs)+cols-1)//cols*h))
    for k,(n,t,s,u,v,d) in enumerate(rs):
        W=1600 if d<25 else 1000 if d<35 else 700; H=W*h//w; im=Image.open(S+'refvid/tour/f_%04d.jpg'%(s//2+1)); x=min(max(0,u-W//2),3840-W); y=min(max(0,v-H//2),2160-H); c=im.crop((x,y,x+W,y+H)).resize((w,h)); dr=ImageDraw.Draw(c); dr.text((6,4),f'{n} {t} {s} {d}m',fill=(255,255,0),font_size=26,stroke_width=2,stroke_fill=(0,0,0)); cx,cy=(u-x)*w/W,(v-y)*h/H; dr.ellipse((cx-6,cy-6,cx+6,cy+6),outline=(255,0,0),width=2); o.paste(c,(k%cols*w,k//cols*h))
    o.save(out,quality=88)
R=[r for r in R if r[0]>=47]; sheet(R[:15],'q2.jpg'); sheet(R[15:],'q3.jpg'); print(len(R))
