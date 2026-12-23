import sys
from PIL import Image, ImageDraw
def sheet(secs,out,cols=5,w=400):
    h=w*9//16; rows=(len(secs)+cols-1)//cols; S=Image.new('RGB',(cols*w,rows*h))
    for i,s in enumerate(secs):
        try: im=Image.open('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(s//2+1)).resize((w,h))
        except Exception: continue
        d=ImageDraw.Draw(im); d.text((5,5),str(s),fill=(255,255,0)); S.paste(im,((i%cols)*w,(i//cols)*h))
    S.save(out,quality=88)
a=sys.argv; sheet(list(range(int(a[2]),int(a[3]),int(a[4]))),a[1],int(a[5]) if len(a)>5 else 5,int(a[6]) if len(a)>6 else 400)
