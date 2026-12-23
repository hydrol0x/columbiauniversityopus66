# film | before | after at the same view: fin.py OUT before:after ...
import cv2,sys,numpy as np
R=[]
for a in sys.argv[2:]:
    b,f=a.split(':'); x=cv2.imread(b); y=cv2.imread(f); r=np.hstack([x[:1080],x[1080:],y[1080:]]); r=cv2.resize(r,(2400,450),interpolation=cv2.INTER_AREA)
    for k,t in enumerate(('film '+f[-8:-4],'before','after')): cv2.putText(r,t,(k*800+8,20),0,.6,(0,0,0),3); cv2.putText(r,t,(k*800+8,20),0,.6,(0,255,255),1)
    R.append(r)
cv2.imwrite(sys.argv[1],np.vstack(R),[1,88])
