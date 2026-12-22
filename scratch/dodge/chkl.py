import cv2,numpy as np
from mdl import load
R=[]
for n in ('txt_hamilton','txt_kent','txt_philosophy','txt_low_frieze','txt_butler'):
    v,i=load(n); P=v['p'][i]; c=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); W=P[...,0].max()-P[...,0].min(); F=1300/W; H=P[...,2].max()-P[...,2].min(); im=np.zeros((int(H*F)+20,1340),np.uint8); fr=(c[:,1]<0)&(P[...,1].max(1)<P[...,1].min()+1e-4)
    for t in P[fr]: cv2.fillPoly(im,[np.round(np.stack([(t[:,0]-P[...,0].min())*F+10,10+(P[...,2].max()-t[:,2])*F],1)).astype(np.int32)],255)
    R.append(im); R.append(np.full((6,1340),90,np.uint8))
cv2.imwrite('chkl.png',np.vstack(R))
