import sys
from PIL import Image
a=[Image.open(n).resize((1000,600)) for n in sys.argv[2:]]; W=Image.new('RGB',(2000,600*((len(a)+1)//2)))
for i,x in enumerate(a): W.paste(x,(i%2*1000,600*(i//2)))
W.save(sys.argv[1],quality=90)
