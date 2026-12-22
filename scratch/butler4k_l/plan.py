# plan.py OUT FRAME Z x0 x1 y0 y1 pxpm [tick]: ground plane z=Z seen from above, east at left, north at bottom... (y grows downward)
import sys,cv2,numpy as np; from orth import *
o,f,Z,x0,x1,y0,y1,m=sys.argv[1:9]; Z,x0,x1,y0,y1,m=map(float,(Z,x0,x1,y0,y1,m)); st=float(sys.argv[9]) if len(sys.argv)>9 else 1
i,c,fo,k,k2=cam(f); w=int((x1-x0)*m); h=int((y1-y0)*m); u,v=np.meshgrid(np.arange(w)+.5,np.arange(h)+.5); X=x1-u/m; Y=y0+v/m; q=proj(np.stack([X.ravel(),Y.ravel(),np.full(w*h,Z)],1),c,fo,k,k2).reshape(h,w,2).astype(np.float32)-.5
r=cv2.remap(i,q[...,0],q[...,1],cv2.INTER_CUBIC)
a=np.ceil(x0/st)*st
while a<x1: u=int((x1-a)*m); cv2.line(r,(u,0),(u,14),(0,255,255),1); cv2.putText(r,'%g'%round(a,2),(u+2,12),0,.4,(0,255,255),1); a+=st
a=np.ceil(y0/st)*st
while a<y1: v=int((a-y0)*m); cv2.line(r,(0,v),(14,v),(0,255,255),1); cv2.putText(r,'%g'%round(a,2),(2,v-2),0,.4,(0,255,255),1); a+=st
cv2.imwrite(o,r,[1,94])
