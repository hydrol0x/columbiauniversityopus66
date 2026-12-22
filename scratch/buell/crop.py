import sys
from PIL import Image
# crop.py OUT SEC x0 y0 x1 y1 scale
out=sys.argv[1]; s=int(sys.argv[2]); x0,y0,x1,y1=map(int,sys.argv[3:7]); k=float(sys.argv[7])
f=Image.open('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(s//2+1)).crop((x0,y0,x1,y1)); f.resize((int((x1-x0)*k),int((y1-y0)*k)),Image.LANCZOS).save(out,quality=92)
