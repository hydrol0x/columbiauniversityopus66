import sys,glob,os
from PIL import Image,ImageDraw
# out cols W files...
out,c,W=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); fs=sys.argv[4:]; a=Image.open(fs[0]); H=W*a.height//a.width
im=Image.new('RGB',(c*W,(len(fs)+c-1)//c*H)); d=ImageDraw.Draw(im)
for k,f in enumerate(fs):
    t=Image.open(f).convert('RGB').resize((W,H),Image.LANCZOS); im.paste(t,(k%c*W,k//c*H)); d.text((k%c*W+4,k//c*H+3),os.path.basename(f),fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0))
im.save(out,quality=88)
