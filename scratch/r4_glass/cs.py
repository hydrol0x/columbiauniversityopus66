import sys,os
from PIL import Image,ImageDraw
out,film,a,b,st=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6]); W=int(sys.argv[6]) if len(sys.argv)>6 else 300
S=os.environ['S']; fs=[i for i in range(a,b,st) if os.path.exists(f'{S}/refvid/{film}/f_{i:04d}.jpg')]
n=1800//W; H=W*9//16; im=Image.new('RGB',(n*W,(len(fs)+n-1)//n*H)); d=ImageDraw.Draw(im)
for k,i in enumerate(fs):
    t=Image.open(f'{S}/refvid/{film}/f_{i:04d}.jpg'); t.draft('RGB',(W*2,H*2)); t=t.resize((W,H)); im.paste(t,(k%n*W,k//n*H)); d.text((k%n*W+3,k//n*H+2),str((i-1)*2),fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0))
im.save(out,quality=80); print(im.size)
