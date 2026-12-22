import cv2,numpy as np,sys
S=[]
for f in sys.argv[2:]:
    i=cv2.imread('assets/textures/'+f+'.png',-1).astype(float); a=i[...,3:]/255; S.append(i[...,:3]*a+np.array([165,165,165])*(1-a))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(S[:2]),np.hstack(S[2:])]))
