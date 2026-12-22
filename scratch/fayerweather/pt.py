import sys
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=None
# pt.py img out half k x,y x,y ...
im=Image.open(sys.argv[1]).convert('L'); h=int(sys.argv[3]); k=float(sys.argv[4]); P=[tuple(map(int,a.split(','))) for a in sys.argv[5:]]
s=int(2*h*k); c=min(5,len(P)); o=Image.new('RGB',(s*c,s*((len(P)+c-1)//c)))
for i,(x,y) in enumerate(P):
    t=im.crop((x-h,y-h,x+h,y+h)).resize((s,s),Image.LANCZOS).convert('RGB'); d=ImageDraw.Draw(t); st=20
    for a in range((x-h)//st*st+st,x+h,st): d.line([((a-x+h)*k,0),((a-x+h)*k,s)],fill=(255,120,0) if a%100 else (255,0,0)); d.text(((a-x+h)*k+1,1),str(a),fill=(255,0,0))
    for a in range((y-h)//st*st+st,y+h,st): d.line([(0,(a-y+h)*k),(s,(a-y+h)*k)],fill=(255,120,0) if a%100 else (255,0,0)); d.text((1,(a-y+h)*k+1),str(a),fill=(0,140,0))
    d.rectangle([0,0,s-1,s-1],outline=(0,0,255)); o.paste(t,(i%c*s,i//c*s))
o.save(sys.argv[2],quality=92)
