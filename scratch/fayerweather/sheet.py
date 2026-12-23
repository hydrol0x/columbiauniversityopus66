import sys
from PIL import Image, ImageDraw
S='/tmp/claude-0/s/948675706019/scratchpad'
out=sys.argv[1]; cols=int(sys.argv[2]); secs=[int(x) for x in sys.argv[3:]]
ims=[]
for s in secs:
  im=Image.open(f'{S}/all/f_{s//2+1:04d}.jpg').convert('RGB'); ImageDraw.Draw(im).text((5,5),str(s),fill=(255,0,0)); ims.append(im)
w,h=ims[0].size; r=(len(ims)+cols-1)//cols
o=Image.new('RGB',(w*cols,h*r))
for i,im in enumerate(ims): o.paste(im,(i%cols*w,i//cols*h))
o.save(out,quality=92)
