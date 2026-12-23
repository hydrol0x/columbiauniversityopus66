import cv2, numpy as np, sys
out=sys.argv[1]; ims=[]
for f in sys.argv[2:]:
    a=cv2.imread('assets/textures/'+f+'.png',-1).astype(float); k=a[...,3:]/255; ims.append(a[...,:3]*k+np.array([150,130,110])*(1-k))
cv2.imwrite(out,np.hstack(ims))
