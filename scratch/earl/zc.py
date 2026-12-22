import sys
from PIL import Image, ImageDraw, ImageOps
Image.MAX_IMAGE_PIXELS=None
# zc.py IMG OUT x0 y0 w h scale tick
IM={'03':'e03u.tif','07':'../refs/mathematics/loc_3c07942_from_west_1907.tif'}
def z(img,out,x0,y0,w,h,s,t):
    im=Image.open(IM.get(img,img)).convert('RGB').crop((x0,y0,x0+w,y0+h)); im=ImageOps.autocontrast(im,cutoff=.5).resize((int(w*s),int(h*s)),Image.LANCZOS); d=ImageDraw.Draw(im)
    for g in range((x0//t+1)*t,x0+w,t): X=(g-x0)*s; d.line((X,0,X,im.height),fill=(255,60,60) if g%(5*t)==0 else (120,160,255)); d.text((X+2,0),str(g),fill=(255,0,0))
    for g in range((y0//t+1)*t,y0+h,t): Y=(g-y0)*s; d.line((0,Y,im.width,Y),fill=(255,60,60) if g%(5*t)==0 else (120,160,255)); d.text((0,Y+1),str(g),fill=(255,0,0))
    im.save(out,quality=90)
if __name__=='__main__': a=sys.argv; z(a[1],a[2],*[int(v) for v in a[3:7]],float(a[7]),int(a[8]))
