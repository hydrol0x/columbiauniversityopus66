import sys
from PIL import Image
S='/tmp/claude-0/s/948675706019/scratchpad/'; R='/home/user/columbiauniversityopus66/shots/'
P=[a.split('=') for a in sys.argv[2:]]; W=Image.new('RGB',(1284,364*len(P)))
for i,(n,f) in enumerate(P): W.paste(Image.open(S+f).convert('RGB').resize((640,360)),(0,i*364)); W.paste(Image.open(R+n+'.jpg').resize((640,360)),(644,i*364))
W.save(sys.argv[1],quality=90)
