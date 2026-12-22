# pair.py OUT scale SEC x0 y0 x1 y1 ... : film | ours (undistorted 640x360 coords) from $S/full
import sys
from PIL import Image, ImageDraw
S='/tmp/claude-0/s/948675706019/scratchpad'
out,sc=sys.argv[1],float(sys.argv[2]); a=list(map(float,sys.argv[3:])); T=[]
for k in range(0,len(a),5):
    s,x0,y0,x1,y1=a[k:k+5]; f=Image.open(f'{S}/full/{int(s):04d}.png').convert('RGB'); w,h=int((x1-x0)*sc),int((y1-y0)*sc); t=Image.new('RGB',(2*w+4,h))
    for i in (0,1): t.paste(f.crop((int(x0)+640*i,int(y0),int(x1)+640*i,int(y1))).resize((w,h),Image.LANCZOS),(i*(w+4),0))
    ImageDraw.Draw(t).text((4,2),f'{int(s)}',fill=(255,255,0)); T.append(t)
W=1700; x=y=h=0; pos=[]
for t in T:
    if x+t.width>W and x: x=0; y+=h+4; h=0
    pos.append((x,y)); x+=t.width+8; h=max(h,t.height)
c=Image.new('RGB',(max(p[0]+t.width for p,t in zip(pos,T)),y+h))
for p,t in zip(pos,T): c.paste(t,p)
c.save(out,quality=90); print(c.size)
