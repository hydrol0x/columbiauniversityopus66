import sys
from PIL import Image, ImageDraw
out=sys.argv[1]; cols=int(sys.argv[2]); secs=[float(s) for s in sys.argv[3:]]
ims=[Image.open(f"/tmp/claude-0/s/948675706019/scratchpad/all/f_{int(s//2)+1:04d}.jpg") for s in secs]
rows=(len(ims)+cols-1)//cols; W=Image.new("RGB",(cols*640,rows*360))
for k,(s,i) in enumerate(zip(secs,ims)):
    W.paste(i,((k%cols)*640,(k//cols)*360)); ImageDraw.Draw(W).text(((k%cols)*640+5,(k//cols)*360+5),str(int(s)),fill=(255,255,0))
W.save(out,quality=92)
