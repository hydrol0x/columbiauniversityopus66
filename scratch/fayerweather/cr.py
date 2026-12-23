import sys
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=None
f,x0,y0,x1,y1,k,out=sys.argv[1],*map(int,sys.argv[2:6]),float(sys.argv[6]),sys.argv[7]; st=int(sys.argv[8]) if len(sys.argv)>8 else 0
im=Image.open(f).convert('L').crop((x0,y0,x1,y1)); im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS).convert('RGB'); d=ImageDraw.Draw(im)
if st:
  for a in range((x0//st+1)*st,x1,st): d.line([((a-x0)*k,0),((a-x0)*k,im.height)],fill=(255,80,0)); d.text(((a-x0)*k+2,2),str(a),fill=(255,0,0))
  for a in range((y0//st+1)*st,y1,st): d.line([(0,(a-y0)*k),(im.width,(a-y0)*k)],fill=(255,80,0)); d.text((2,(a-y0)*k+2),str(a),fill=(255,0,0))
im.save(out,quality=93)
