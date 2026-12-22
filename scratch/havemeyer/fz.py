# fz.py OUT sec x0 y0 x1 y1 scale : frame crop with rulers (raw frame pixels)
import sys; from PIL import Image, ImageDraw
o,s,x0,y0,x1,y1,k=sys.argv[1],int(sys.argv[2]),*map(float,sys.argv[3:8]); im=Image.open('../all/f_%04d.jpg'%(s//2+1)).convert('RGB').crop((int(x0),int(y0),int(x1),int(y1))); im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS); d=ImageDraw.Draw(im)
for v in range((int(y0)//10+1)*10,int(y1),10): d.line([(0,(v-y0)*k),(12 if v%50==0 else 6,(v-y0)*k)],fill=(255,255,0)); v%20==0 and d.text((14,(v-y0)*k-6),str(v),fill=(255,255,0))
for u in range((int(x0)//10+1)*10,int(x1),10): d.line([((u-x0)*k,0),((u-x0)*k,12 if u%50==0 else 6)],fill=(255,0,255)); u%20==0 and d.text(((u-x0)*k-8,14),str(u),fill=(255,0,255))
im.save(o,quality=92)
