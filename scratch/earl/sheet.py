import sys
from PIL import Image, ImageDraw
S='/tmp/claude-0/s/948675706019/scratchpad'
out=sys.argv[1]; cols=int(sys.argv[2]); secs=[int(a) for a in sys.argv[3:]]
w,h=640//(1 if cols<=3 else 2),360//(1 if cols<=3 else 2)
im=Image.new('RGB',(cols*w,((len(secs)+cols-1)//cols)*h)); d=ImageDraw.Draw(im)
for i,s in enumerate(secs):
    f=Image.open(f'{S}/all/f_{s//2+1:04d}.jpg').resize((w,h)); im.paste(f,(i%cols*w,i//cols*h)); d.text((i%cols*w+4,i//cols*h+4),str(s),fill=(255,0,0))
im.save(out,quality=90)
