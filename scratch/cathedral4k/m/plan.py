import numpy as np, cv2
from bld import *
P=np.load('pts.npy'); 
# height map 0.1 m, max z
x0,y0,x1,y1=158,-466,346,-380; s=10
W=int((x1-x0)*s);H=int((y1-y0)*s)
k=(P[:,0]>x0)&(P[:,0]<x1)&(P[:,1]>y0)&(P[:,1]<y1); Q=P[k]
s=5;W=int((x1-x0)*s);H=int((y1-y0)*s)
Z=np.full((H,W),0.); i=((y1-Q[:,1])*s).astype(int).clip(0,H-1); j=((Q[:,0]-x0)*s).astype(int).clip(0,W-1); np.maximum.at(Z,(i,j),Q[:,2])
print(len(Q),(Z>0).mean())
im=np.clip((Z-30)/75,0,1)*255; im=cv2.applyColorMap(im.astype(np.uint8),cv2.COLORMAP_TURBO); im[Z==0]=0; im=cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST); s=10
B=L()[1082706]
for t,p in B['s']:
    if t!='R': continue
    q=np.array([((a[0]-x0)*s,(y1-a[1])*s) for a in p],np.int32); cv2.polylines(im,[q],True,(255,255,255),1,cv2.LINE_AA)
for g in range(160,346,10): cv2.putText(im,str(g),(int((g-x0)*s),12),0,.4,(255,255,255),1); cv2.line(im,(int((g-x0)*s),0),(int((g-x0)*s),6),(255,255,255),1)
for g in range(-460,-380,10): cv2.putText(im,str(g),(2,int((y1-g)*s)),0,.4,(255,255,255),1)
cv2.imwrite('hm.jpg',im)
