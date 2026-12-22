# final.py OUT BEFOREPAIR AFTERPAIR u v w  (4K pixels): film | before | after, same crop
import sys; from PIL import Image
o,b,a,u,v,w=sys.argv[1],sys.argv[2],sys.argv[3],*map(float,sys.argv[4:7]); B=Image.open(b).convert('RGB'); A=Image.open(a).convert('RGB'); h=w*.8; x0=max(0,min(1920-w/2,u/2-w/4)); y0=max(0,min(1080-h/2,v/2-h/4)); bx=lambda k:(int(x0),int(y0+k*1080),int(x0+w/2),int(y0+k*1080+h/2)); W=800; H=640
c=Image.new('RGB',(W*3+16,H)); [c.paste(i.crop(bx(k)).resize((W,H),3),(j*(W+8),0)) for j,(i,k) in enumerate(((A,0),(B,1),(A,1)))]; c.save(o,quality=92)
