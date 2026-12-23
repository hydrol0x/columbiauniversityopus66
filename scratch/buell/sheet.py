import sys
from PIL import Image, ImageDraw
out=sys.argv[1]; cols=int(sys.argv[2]); secs=[int(s) for s in sys.argv[3:]]
import math
W,H=640,360
r=math.ceil(len(secs)/cols); im=Image.new('RGB',(W*cols,H*r))
for i,s in enumerate(secs):
    f=Image.open('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(s//2+1)); im.paste(f,((i%cols)*W,(i//cols)*H)); ImageDraw.Draw(im).text(((i%cols)*W+4,(i//cols)*H+4),str(s),fill=(255,255,0))
im.save(out,quality=88)
