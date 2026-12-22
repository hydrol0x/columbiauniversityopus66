import sys
from PIL import Image,ImageDraw,ImageFont
# grid.py plate x0 y0 x1 y1 scale step out
P,x0,y0,x1,y1,k,st,out=sys.argv[1],*map(float,sys.argv[2:8]),sys.argv[8]
im=Image.open(f'/tmp/claude-0/s/948675706019/scratchpad/schermerhorn/ref/{P}.png') if '/' not in P else Image.open(P)
c=im.convert('RGB').crop((int(x0),int(y0),int(x1),int(y1))); c=c.resize((int(c.size[0]*k),int(c.size[1]*k)),Image.LANCZOS); d=ImageDraw.Draw(c); st=int(st)
for x in range(int(x0//st+1)*st,int(x1),st): d.line([((x-x0)*k,0),((x-x0)*k,c.size[1])],fill=(255,60,60) if x%(st*5)==0 else (90,160,255),width=1); d.text(((x-x0)*k+2,2),str(x),fill=(255,255,0)); d.text(((x-x0)*k+2,c.size[1]//2),str(x),fill=(255,255,0))
for y in range(int(y0//st+1)*st,int(y1),st): d.line([(0,(y-y0)*k),(c.size[0],(y-y0)*k)],fill=(255,60,60) if y%(st*5)==0 else (90,160,255),width=1); d.text((2,(y-y0)*k+1),str(y),fill=(255,255,0)); d.text((c.size[0]//2,(y-y0)*k+1),str(y),fill=(255,255,0))
c.save(out)
