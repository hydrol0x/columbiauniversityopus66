import sys
from PIL import Image, ImageDraw
# zoom.py OUT SEC x0 y0 x1 y1 scale : crop with pixel rulers
out,s,x0,y0,x1,y1,F=sys.argv[1],float(sys.argv[2]),*map(int,sys.argv[3:7]),int(sys.argv[7])
im=Image.open(f"/tmp/claude-0/s/948675706019/scratchpad/all/f_{int(s//2)+1:04d}.jpg").crop((x0,y0,x1,y1)).resize(((x1-x0)*F,(y1-y0)*F),Image.BICUBIC)
d=ImageDraw.Draw(im)
for x in range((x0+9)//10*10,x1,10):
    d.line([((x-x0)*F,0),((x-x0)*F,im.height)],fill=(255,255,0) if x%50==0 else (90,90,90),width=1)
    if x%20==0: d.text(((x-x0)*F+2,2),str(x),fill=(255,255,0))
for y in range((y0+9)//10*10,y1,10):
    d.line([(0,(y-y0)*F),(im.width,(y-y0)*F)],fill=(255,255,0) if y%50==0 else (90,90,90),width=1)
    if y%20==0: d.text((2,(y-y0)*F+2),str(y),fill=(255,255,0))
im.save(out,quality=93)
