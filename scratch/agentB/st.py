import sys
from PIL import Image
D='/tmp/claude-0/s/948675706019/scratchpad/agentB/'; ims=[Image.open(D+n+'.jpg') for n in sys.argv[2:]]
W=Image.new('RGB',(max(i.size[0] for i in ims),sum(i.size[1] for i in ims))); y=0
for i in ims: W.paste(i,(0,y)); y+=i.size[1]
W.save(D+sys.argv[1])
