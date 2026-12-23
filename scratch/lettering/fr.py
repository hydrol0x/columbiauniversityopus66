# fr.py OUT W film:file [x0 y0 x1 y1 in 640x360] ... each given as film:file:x0:y0:x1:y1 ; W = width of each piece
import sys
from PIL import Image, ImageDraw
S='/tmp/claude-0/s/948675706019/scratchpad'; out,cols,W=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); T=[]
for a in sys.argv[4:]:
    p=a.split(':'); im=Image.open(f'{S}/refvid/{p[0]}/f_{int(p[1]):04d}.jpg').convert('RGB'); q=im.width/640
    if len(p)>2: im=im.crop(tuple(int(float(v)*q) for v in p[2:6]))
    im=im.resize((W,W*im.height//im.width),Image.LANCZOS); ImageDraw.Draw(im).text((4,2),a,fill=(255,0,255)); T.append(im)
rows=[T[k:k+cols] for k in range(0,len(T),cols)]; o=Image.new('RGB',(cols*W,sum(max(t.height for t in r) for r in rows))); y=0
for r in rows:
    for k,t in enumerate(r): o.paste(t,(k*W,y))
    y+=max(t.height for t in r)
o.save(out,quality=88); print(o.size)
