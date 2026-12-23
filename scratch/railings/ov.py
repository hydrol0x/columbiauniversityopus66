from PIL import Image,ImageDraw
import sys
d,o,*ts=sys.argv[1:]; W,n=640,3
R=(len(ts)+n-1)//n; O=Image.new('RGB',(n*W,R*722))
for i,t in enumerate(ts):
    im=Image.open(f'{d}/tour_{int(t):04d}.jpg').resize((W,720),3); O.paste(im,((i%n)*W,(i//n)*722))
O.save(o,quality=88)
