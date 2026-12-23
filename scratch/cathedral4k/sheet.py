import sys
from PIL import Image
# sheet.py OUT COLS WIDTH files...
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); f=[Image.open(x).convert('RGB') for x in sys.argv[4:]]
f=[i.resize((w,int(i.height*w/i.width))) for i in f]; rows=[f[i:i+c] for i in range(0,len(f),c)]; H=sum(max(i.height for i in r) for r in rows); W=Image.new('RGB',(w*c,H)); y=0
for r in rows:
    for k,i in enumerate(r): W.paste(i,(k*w,y))
    y+=max(i.height for i in r)
W.save(o,quality=90)
