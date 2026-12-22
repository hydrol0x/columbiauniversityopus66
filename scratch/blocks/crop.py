import sys
from PIL import Image
S='/tmp/claude-0/s/948675706019/scratchpad'
# crop.py OUT k SEC x0 y0 x1 y1 [SEC x0 ...]
o=sys.argv[1]; k=float(sys.argv[2]); a=list(map(float,sys.argv[3:])); im=[]
for i in range(0,len(a),5):
    s,x0,y0,x1,y1=a[i:i+5]; p=Image.open('%s/all/f_%04d.jpg'%(S,int(s)//2+1)).convert('RGB').crop((x0,y0,x1,y1)); im.append(p.resize((int(p.width*k),int(p.height*k)),Image.LANCZOS))
W=max(i.width for i in im); H=sum(i.height+6 for i in im); O=Image.new('RGB',(W,H)); y=0
for i in im: O.paste(i,(0,y)); y+=i.height+6
O.save(o,quality=93)
