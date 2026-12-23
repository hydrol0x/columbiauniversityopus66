import sys,os
from PIL import Image,ImageDraw
# out cols cellw cellh  film:sec:u:v:w ...
S=os.environ['S']; out,c,W,H=sys.argv[1],*map(int,sys.argv[2:5]); v=sys.argv[5:]
im=Image.new('RGB',(c*W,(len(v)+c-1)//c*H)); d=ImageDraw.Draw(im)
for k,s in enumerate(v):
    f,t,u,y,w=s.split(':'); t,u,y,w=int(t),int(u),int(y),int(w); a=Image.open(f'{S}/refvid/{f}/f_{t//2+1:04d}.jpg'); h=w*H//W
    x0=max(0,min(a.width-w,u-w//2)); y0=max(0,min(a.height-h,y-h//2)); a=a.crop((x0,y0,x0+w,y0+h)).resize((W,H),Image.LANCZOS); im.paste(a,(k%c*W,k//c*H)); d.text((k%c*W+4,k//c*H+3),s,fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0))
im.save(out,quality=88)
