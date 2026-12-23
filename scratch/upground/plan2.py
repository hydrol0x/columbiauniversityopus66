# plan view film (top) and ours (bottom) from pair pictures: plan2.py OUT z k t,x0,y0,x1,y1 ...
import sys,cv2,numpy as np
from vis import *
O=[]; z=float(sys.argv[2]); k=float(sys.argv[3])
for a in sys.argv[4:]:
    t,x0,y0,x1,y1=[float(q) for q in a.split(',')]; t=int(t); I=cv2.imread('h1/tour_%04d.jpg'%t); C=[]
    for im in (I[:1080],I[1080:]):
        px=np.array([[600,1950],[3200,1950],[900,1600],[2900,1600]],np.float32); g=np.array([P(t,u,v,z) for u,v in px],np.float32)
        dst=np.array([[(x-x0)*k,(y1-y)*k] for x,y in g],np.float32); H=cv2.getPerspectiveTransform((px/2).astype(np.float32),dst); m=np.zeros_like(im); m[620:]=1; W=(int((x1-x0)*k),int((y1-y0)*k)); o=cv2.warpPerspective(im*m,H,W)
        for i in range(int(np.ceil(x0)),int(x1)+1): cv2.putText(o,'%d'%i,(int((i-x0)*k),14),0,.45,(0,255,255),1); cv2.line(o,(int((i-x0)*k),16),(int((i-x0)*k),24),(0,255,255),1)
        for i in range(int(np.ceil(y0)),int(y1)+1): cv2.putText(o,'%d'%i,(0,int((y1-i)*k)),0,.45,(0,255,255),1); cv2.line(o,(0,int((y1-i)*k)),(W[0],int((y1-i)*k)),(0,255,255),1) if i%2==0 else 0
        C.append(o)
    O.append(np.vstack(C))
h=max(o.shape[0] for o in O); O=[cv2.copyMakeBorder(o,0,h-o.shape[0],0,6,cv2.BORDER_CONSTANT) for o in O]; cv2.imwrite(sys.argv[1],np.hstack(O)); print(np.hstack(O).shape)
