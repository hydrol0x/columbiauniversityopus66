import sys
from PIL import Image
out=sys.argv[1]; cols=int(sys.argv[2]); F=float(sys.argv[3]); ims=[]
for a in sys.argv[4:]:
    q=a.split(','); s=float(q[0]); im=Image.open(f"/tmp/claude-0/s/948675706019/scratchpad/all/f_{int(s//2)+1:04d}.jpg")
    if len(q)>1: im=im.crop(tuple(int(v) for v in q[1:5]))
    ims.append(im.resize((int(im.width*F),int(im.height*F)),Image.LANCZOS))
w=max(i.width for i in ims);h=max(i.height for i in ims);rows=(len(ims)+cols-1)//cols;W=Image.new("RGB",(cols*w,rows*h))
for k,i in enumerate(ims): W.paste(i,((k%cols)*w,(k//cols)*h))
W.save(out,quality=93)
