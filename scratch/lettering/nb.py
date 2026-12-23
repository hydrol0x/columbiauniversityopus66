# nb.py OUT cols W film sec...  -> small contact sheet
import sys
from PIL import Image, ImageDraw
S='/tmp/claude-0/s/948675706019/scratchpad'; out,c,W,f=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; T=[]
for s in sys.argv[5:]:
    im=Image.open(f'{S}/refvid/{f}/f_{int(s)//2+1:04d}.jpg').convert('RGB'); h=W*im.height//im.width; im=im.resize((W,h)); ImageDraw.Draw(im).text((4,2),s,fill=(255,0,255)); T.append(im)
h=T[0].height; o=Image.new('RGB',(c*W,h*((len(T)+c-1)//c)))
for k,t in enumerate(T): o.paste(t,(k%c*W,k//c*h))
o.save(out,quality=88); print(o.size)
