# ov.py: our model from a free camera with depth kept, for picking points: ov.py OUT.jpg X,Y,Z,YAW,PITCH,FOV [x0 y0 w h scale]
import sys,os,cv2,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F, video_match as v
c=[float(q) for q in sys.argv[2].split(',')]; c+=[0]*(7-len(c)); F.size(1920,1080); v.FOV,v.K1,v.K2=55.5,0,0
e=v.Engine('/tmp/ov%d'%os.getpid(),tex=1024,frames=6); r=e.shot('s',c,'overcast'); e.close()
H,W=r.z.shape; V,U=np.mgrid[0:H,0:W]; P=v.unproject(np.stack([U.ravel(),V.ravel()],1).astype(float),r.z.ravel(),c).reshape(H,W,3).astype(np.float32)
np.save(sys.argv[1][:-4]+'.npy',P); im=r.rgb.copy()
for k in range(100,W,100): cv2.line(im,(k,0),(k,H),(80,80,255),1); cv2.putText(im,str(k),(k+2,12),0,.42,(0,255,255),1)
for k in range(100,H,100): cv2.line(im,(0,k),(W,k),(80,80,255),1); cv2.putText(im,str(k),(2,k-2),0,.42,(0,255,255),1)
cv2.imwrite(sys.argv[1],im)
