# strip.py OUT PHOTO  u0,v0,u1,v1[,scale] ... : crops side by side with a pixel ruler in full-image coordinates
import sys; from PIL import Image, ImageDraw; Image.MAX_IMAGE_PIXELS=None
F={'A':'4a11092u.tif','B':'4a23556u.tif','W':'../refs/mathematics/loc_3c07942_from_west_1907.tif'}
im=Image.open(F[sys.argv[2]]).convert('RGB'); T=[]
for a in sys.argv[3:]:
    q=[float(x) for x in a.split(',')]; s=q[4] if len(q)>4 else 1; u0,v0,u1,v1=map(int,q[:4]); t=im.crop((u0,v0,u1,v1)).resize((int((u1-u0)*s),int((v1-v0)*s)),Image.LANCZOS); d=ImageDraw.Draw(t)
    st=10 if s>=3 else 20 if s>=1.5 else 50 if s>.6 else 100
    for v in range((v0//st+1)*st,v1,st): L=v%(5*st)==0; d.line([(0,(v-v0)*s),(14 if L else 7,(v-v0)*s)],fill=(255,0,0)); L and d.text((16,(v-v0)*s-6),str(v),fill=(255,0,0))
    for u in range((u0//st+1)*st,u1,st): L=u%(5*st)==0; d.line([((u-u0)*s,0),((u-u0)*s,14 if L else 7)],fill=(0,0,255)); L and d.text(((u-u0)*s-10,16),str(u),fill=(0,0,255))
    T.append(t)
S=Image.new('RGB',(sum(t.width+6 for t in T),max(t.height for t in T))); x=0
for t in T: S.paste(t,(x,0)); x+=t.width+6
S.save(sys.argv[1],quality=92); print(S.size)
