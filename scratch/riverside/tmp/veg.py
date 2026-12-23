import sys;sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/riverside/scripts')
from ov import *
I=crop(-660,-700,-290,700,2).astype(np.float32);b=cv2.GaussianBlur(I,(0,0),1.)
G,R,Bl=b[...,1],b[...,2],b[...,0];L=(R+G+Bl)/3
e=(2*G-R-Bl)/np.maximum(L,20);rb=(R-Bl)/np.maximum(L,20)
w=np.clip((L-35)/40,0,1)
def bl(a): return cv2.GaussianBlur(a*w,(0,0),5)/np.maximum(cv2.GaussianBlur(w,(0,0),5),.02)
E,RB=bl(e),bl(rb)
np.save('riverside/raw/veg.npy',np.stack([E,RB],-1).astype(np.float32))
V1=cv2.applyColorMap((np.clip((E+.12)/.3,0,1)*255).astype(np.uint8),cv2.COLORMAP_JET);V2=cv2.applyColorMap((np.clip((RB+.1)/.5,0,1)*255).astype(np.uint8),cv2.COLORMAP_JET)
H=[ (V1[k:k+1400],V2[k:k+1400],np.clip(I[k:k+1400]*1.3,0,255).astype(np.uint8)) for k in (0,1400)]
cv2.imwrite('riverside/tmp/veg.jpg',np.hstack([cv2.resize(x,None,fx=.7,fy=.7) for q in H for x in q]))
