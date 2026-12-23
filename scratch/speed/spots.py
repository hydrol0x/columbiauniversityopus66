# spots.py NEW REF OUT name x y [w] ...: for each place reference | new, enlarged, one row each
import sys; from PIL import Image
n,r,out=sys.argv[1:4]; a=sys.argv[4:]; P=[a[i:i+4] for i in range(0,len(a),4)]; H=1080//max(len(P),1); im=Image.new('RGB',(1920,H*len(P)))
for i,(v,x,y,w) in enumerate(P):
    w=int(w); h=w*H//960; x=int(x)-w//2+8; y=int(y)-h//2+8
    for j,k in enumerate([r,n]): im.paste(Image.open('/dev/shm/sp_%s/%s.png'%(k,v)).crop((x,y,x+w,y+h)).resize((960,H),0),(960*j,H*i))
im.save(out,quality=90)
