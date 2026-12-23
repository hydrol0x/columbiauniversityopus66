import sys
from PIL import Image,ImageDraw
out=sys.argv[1]; secs=[int(s) for s in sys.argv[2].split(',')] if ',' in sys.argv[2] else list(range(*map(int,sys.argv[2].split(':'))))
cols=int(sys.argv[3]) if len(sys.argv)>3 else 4; W=int(sys.argv[4]) if len(sys.argv)>4 else 480; H=W*9//16
im=Image.new('RGB',(cols*W,((len(secs)+cols-1)//cols)*H)); d=ImageDraw.Draw(im)
for i,s in enumerate(secs):
    a=Image.open(f'/tmp/claude-0/s/948675706019/scratchpad/all/f_{s//2+1:04d}.jpg').resize((W,H),Image.LANCZOS); im.paste(a,((i%cols)*W,(i//cols)*H)); d.text(((i%cols)*W+4,(i//cols)*H+4),str(s),fill=(255,60,60))
im.save(out,quality=88)
