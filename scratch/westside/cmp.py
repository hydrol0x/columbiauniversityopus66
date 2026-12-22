"""cmp.py OUT KEY U V W [WD]: film | ours crop from 4K, width W pixels, at KEY; or  cmp.py OUT KEY wall ox oy yaw u0 u1 z0 z1 PXM : both straightened to the wall plane"""
import sys,cv2,numpy as np
from ortho import *
o,k=sys.argv[1:3]; f=frame(k); r=cv2.imread(f"r/{k.replace(':','_')}.jpg"); r=cv2.resize(r,(3840,2160)) if r.shape[1]!=3840 else r
if sys.argv[3]=='wall': q=[float(t) for t in sys.argv[4:]]; A=ortho(k,*q,img=f); B=ortho(k,*q,img=r)
else: u,v,w=map(int,sys.argv[3:6]); h=int(w*float(sys.argv[6]) if len(sys.argv)>6 else w*9/16); x=min(max(0,u-w//2),3840-w); y=min(max(0,v-h//2),2160-h); A,B=f[y:y+h,x:x+w],r[y:y+h,x:x+w]
s=lambda i:cv2.resize(i,(int(i.shape[1]*T),int(i.shape[0]*T)),interpolation=cv2.INTER_AREA if T<1 else cv2.INTER_CUBIC)
T=min(960/A.shape[1],1400/A.shape[0]) if A.shape[0]>A.shape[1]*.45 else 1900/A.shape[1]; g=np.hstack if A.shape[0]>A.shape[1]*.45 else np.vstack; cv2.imwrite(o,g([s(A),s(B)]),[1,92])
