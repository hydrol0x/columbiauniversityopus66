import sys
from PIL import Image
L=[l.split()[0] for l in open(sys.argv[1]) if l.strip()]; n=len(L); W=Image.new('RGB',(1920,540*((n+1)//2)))
for i,q in enumerate(L): W.paste(Image.open(q+'.jpg').resize((960,540)),((i%2)*960,(i//2)*540))
W.save('m.jpg',quality=92)
