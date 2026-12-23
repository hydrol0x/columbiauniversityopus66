import sys
from PIL import Image
out=sys.argv[1]; fs=sys.argv[2:]; ims=[Image.open(f).convert('RGB') for f in fs]; h=max(i.size[1] for i in ims)
W=Image.new('RGB',(sum(i.size[0] for i in ims)+6*len(ims),h)); x=0
for i in ims: W.paste(i,(x,0)); x+=i.size[0]+6
W.save(out,quality=90)
