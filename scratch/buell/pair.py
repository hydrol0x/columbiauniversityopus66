import sys
from PIL import Image
out,d=sys.argv[1:3]; rows=[]
for s in sys.argv[3:]:
    a=Image.open('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(int(s)//2+1)).resize((960,540),Image.BICUBIC); b=Image.open(d+'/f%s.jpg'%s).convert('RGB'); o=Image.new('RGB',(1920,540)); o.paste(a,(0,0)); o.paste(b,(960,0)); rows.append(o)
o=Image.new('RGB',(1920,540*len(rows))); [o.paste(r,(0,540*i)) for i,r in enumerate(rows)]; o.save(out,quality=90)
