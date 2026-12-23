import cv2,numpy as np,sys
import plan
# strip.py OUT Y0 Y1 Z PXM SEC:X0:X1 ...
o=[]; a=sys.argv; y0,y1,z,k=map(float,a[2:6]); k=int(k); M=0
for q in a[6:]:
    s,x0,x1=q.split(':'); x0,x1=int(x0),int(x1); t=plan.warp(s,x0,y0,x1,y1,z,k,far=80); M=max(M,t.shape[1])
    for x in range(x0,x1): cv2.line(t,((x-x0)*k,0),((x-x0)*k,7),(0,255,255),1); cv2.putText(t,str(x),((x-x0)*k+2,18),0,.45,(0,255,255),1)
    for y in range(int(np.ceil(y0)),int(y1)+1): cv2.line(t,(0,int((y1-y)*k)),(8,int((y1-y)*k)),(0,255,255),1); cv2.putText(t,str(y),(10,int((y1-y)*k)+4),0,.4,(0,255,255),1)
    cv2.putText(t,s,(60,60),0,.7,(0,255,255),2); o.append(t)
cv2.imwrite(a[1],np.vstack([cv2.copyMakeBorder(t,0,6,0,M-t.shape[1],cv2.BORDER_CONSTANT) for t in o]))
