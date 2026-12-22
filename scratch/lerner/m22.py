from pnp import *
import cv2,und
YG=-196.30; XB=-69.75; XG=-99.30; pw=(99.30-69.75)/17; rail=lambda q,x:41.05+2.72*q+.055*(x+84); ztop=lambda x:55.1+.1*(x+70)
out=[]
for s in (1984,1968,1966):
    im=np.clip(cv2.resize(und.und(s),(1280,720))*1.25,0,255).astype(np.uint8); c=load(s); print(s,c.round(2))
    for i in range(18):
        P=proj([(XB-i*pw,YG,z) for z in np.linspace(39,55,30)],c); cv2.polylines(im,[P.astype(np.int32)],False,(0,0,255),1)
    for q in range(5):
        P=proj([(x,YG,rail(q,x)) for x in np.linspace(XB,XG,30)],c); cv2.polylines(im,[P.astype(np.int32)],False,(0,255,255),1)
    out.append(im)
cv2.imwrite('z.jpg',np.vstack(out))
