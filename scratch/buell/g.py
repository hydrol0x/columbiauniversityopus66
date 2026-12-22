# g.py OUT k SEC x0 y0 x1 y1 [SEC ...] : crops with a pixel grid (raw frame pixels)
import sys
from PIL import Image, ImageDraw
out=sys.argv[1]; k=int(sys.argv[2]); a=sys.argv[3:]; ims=[]
for i in range(0,len(a),5):
    s,x0,y0,x1,y1=map(int,a[i:i+5]); f=Image.open('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(s//2+1)).crop((x0,y0,x1,y1)).resize(((x1-x0)*k,(y1-y0)*k),Image.BICUBIC); d=ImageDraw.Draw(f)
    for x in range((x0+9)//10*10,x1,10): d.line([((x-x0)*k,0),((x-x0)*k,f.size[1])],fill=(255,255,0) if x%50==0 else (90,200,90),width=1); d.text(((x-x0)*k+1,1),str(x),fill=(0,0,255))
    for y in range((y0+9)//10*10,y1,10): d.line([(0,(y-y0)*k),(f.size[0],(y-y0)*k)],fill=(255,255,0) if y%50==0 else (90,200,90),width=1); d.text((1,(y-y0)*k+1),str(y),fill=(0,0,255))
    d.text((40,12),'%ds'%s,fill=(255,0,0)); ims.append(f)
W=max(i.size[0] for i in ims); H=sum(i.size[1] for i in ims); o=Image.new('RGB',(W,H)); y=0
for i in ims: o.paste(i,(0,y)); y+=i.size[1]
o.save(out,quality=93); print(o.size)
