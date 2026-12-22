# grid.py OUT x0 y0 x1 y1 scale : crop of the 1903 photograph with full-resolution pixel ticks
import sys
from PIL import Image, ImageDraw
im=Image.open(sys.argv[7] if len(sys.argv)>7 else 'loc/4a11094u.tif').convert('L'); x0,y0,x1,y1=map(int,sys.argv[2:6]); s=float(sys.argv[6])
q=im.crop((x0,y0,x1,y1)).resize((int((x1-x0)*s),int((y1-y0)*s)),3).convert('RGB'); d=ImageDraw.Draw(q)
st=20
for x in range((x0//st+1)*st,x1,st):
    X=(x-x0)*s; d.line((X,0,X,14 if x%100 else 24),fill=(255,0,0)); d.line((X,q.height-14,X,q.height),fill=(255,0,0))
    if x%100==0: d.text((X+2,12),str(x),fill=(255,0,0)); d.text((X+2,q.height-26),str(x),fill=(255,0,0))
for y in range((y0//st+1)*st,y1,st):
    Y=(y-y0)*s; d.line((0,Y,14 if y%100 else 24,Y),fill=(255,0,0)); d.line((q.width-14,Y,q.width,Y),fill=(255,0,0))
    if y%100==0: d.text((26,Y-6),str(y),fill=(255,0,0)); d.text((q.width-50,Y-6),str(y),fill=(255,0,0))
q.save(sys.argv[1],quality=92); print(q.size)
