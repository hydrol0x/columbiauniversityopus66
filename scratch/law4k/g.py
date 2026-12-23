# g.py OUT film:sec x y w h [out width] : crop in 4K pixels with ruler
import sys
from PIL import Image, ImageDraw
S='/tmp/claude-0/s/948675706019/scratchpad'
def g(out,view,x,y,w,h,W=1500):
    f,s=view.split(':'); im=Image.open('%s/refvid/%s/f_%04d.jpg'%(S,f,int(s)//2+1)).convert('RGB').crop((x,y,x+w,y+h)); k=W/w; im=im.resize((W,int(h*k)),3); d=ImageDraw.Draw(im)
    st=[10,20,50,100,200,500]; st=[q for q in st if q*k>=70][0]
    for X in range((x//st+1)*st,x+w,st): d.line([((X-x)*k,0),((X-x)*k,8)],fill=(255,255,0)); d.text(((X-x)*k+2,8),str(X),fill=(255,255,0)); d.line([((X-x)*k,h*k-8),((X-x)*k,h*k)],fill=(255,255,0))
    for Y in range((y//st+1)*st,y+h,st): d.line([(0,(Y-y)*k),(8,(Y-y)*k)],fill=(255,255,0)); d.text((10,(Y-y)*k-5),str(Y),fill=(255,255,0)); d.line([(W-8,(Y-y)*k),(W,(Y-y)*k)],fill=(255,255,0))
    if '-l' in sys.argv:
        for X in range((x//st+1)*st,x+w,st): d.line([((X-x)*k,0),((X-x)*k,h*k)],fill=(255,255,0,60))
        for Y in range((y//st+1)*st,y+h,st): d.line([(0,(Y-y)*k),(W,(Y-y)*k)],fill=(255,255,0,60))
    im.save(out,quality=90)
a=[q for q in sys.argv[1:] if q!='-l']; g(a[0],a[1],*map(int,a[2:]))
