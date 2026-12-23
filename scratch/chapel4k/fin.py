# fin.py: film | before | after, same crop
import cv2,numpy as np,sys
for v in sys.argv[1:]:
    b=cv2.imread('before/tour_%s.jpg'%v); a=cv2.imread('g3/tour_%s.jpg'%v); k=.5
    p=[cv2.resize(x,None,fx=k,fy=k,interpolation=cv2.INTER_AREA) for x in (a[:2160],b[2160:],a[2160:])]
    for x,t in zip(p,('film','before','after')): cv2.putText(x,t,(24,1050),0,1.6,(0,0,0),8); cv2.putText(x,t,(24,1050),0,1.6,(255,255,255),3)
    cv2.imwrite('final_%s.jpg'%v,np.hstack(p),[1,90]); print(v)
