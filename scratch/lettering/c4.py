# c4.py OUT scale  SEC x0 y0 x1 y1 [...]  -> crops of the 4K tour film (coordinates of the 640x360 copy)
import sys
from PIL import Image, ImageDraw
S='/tmp/claude-0/s/948675706019/scratchpad'
out,sc=sys.argv[1],float(sys.argv[2]); a=list(map(float,sys.argv[3:])); T=[]
for k in range(0,len(a),5):
    s,*r=a[k:k+5]; im=Image.open(f'{S}/refvid/tour/f_{int(s)//2+1:04d}.jpg').convert('RGB'); q=im.width/640; im=im.crop(tuple(int(v*q) for v in r))
    im=im.resize((int(im.width*sc),int(im.height*sc)),Image.LANCZOS); ImageDraw.Draw(im).text((4,2),f'{int(s)}',fill=(255,255,0)); T.append(im)
W=1900; x=y=h=0; pos=[]
for t in T:
    if x+t.width>W and x: x=0; y+=h+4; h=0
    pos.append((x,y)); x+=t.width+4; h=max(h,t.height)
c=Image.new('RGB',(max(p[0]+t.width for p,t in zip(pos,T)),y+h))
for p,t in zip(pos,T): c.paste(t,p)
c.save(out,quality=92); print(c.size)
