from pnp import *
import cv2, und
# overlay the surveyed Carman and Lerner edges on 1822, 1842 and 144
E={'EblkNE':((-55.2,-243.85),(39.5,87.66),(0,0,255)),'EblkSE':((-55.2,-259.25),(39.5,81),(0,255,255)),'LernerSE':((-54.42,-241.82),(39.5,55.79),(0,255,0)),'towNE':((-51,-245),(39.5,87.4),(255,0,255)),'LernerNE':((-54.42,-195.95),(43.5,55.79),(0,255,0))}
out=[]
for s in (1822,1842,144):
    im=cv2.resize(und.und(s),(1280,720)); im=np.clip(im*1.2,0,255).astype(np.uint8)
    if im is None: print('no u',s); continue
    h,w=im.shape[:2]; k=w/1280; c=load(s)
    for n,((x,y),(a,b),col) in E.items():
        P=np.array(proj([[x,y,z] for z in np.linspace(a,b,40)],c))[:, :2]*k
        cv2.polylines(im,[P.astype(np.int32)],False,col,1)
    out.append(cv2.resize(im,(1280,720)))
cv2.imwrite('z.jpg',np.vstack(out))
