import sys,os
from PIL import Image,ImageDraw
out,cols,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); I=[]
for f in sys.argv[4:]:
    im=Image.open(f).convert('RGB'); im=im.resize((w,int(im.height*w/im.width)),Image.LANCZOS); ImageDraw.Draw(im).text((6,4),os.path.basename(f),fill=(255,255,0)); I.append(im)
rows=[I[i:i+cols] for i in range(0,len(I),cols)]; H=sum(max(a.height for a in r) for r in rows)
S=Image.new('RGB',(cols*w,H)); y=0
for r in rows:
    for k,a in enumerate(r): S.paste(a,(k*w,y))
    y+=max(a.height for a in r)
S.save(out,quality=88)
