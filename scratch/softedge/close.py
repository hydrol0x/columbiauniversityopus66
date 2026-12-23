"""close.py OUT.jpg COLS W H PRESET x,y,height,yaw,pitch,fov ...: close views; height above the nearest edge line; needs video_match, run through $SLOT from the work tree"""
import sys,os,numpy as np; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F,cv2
[os.environ.__setitem__(*q[4:].split('=')) for q in sys.argv if q.startswith('ENV:')]; sys.argv=[q for q in sys.argv if not q.startswith('ENV:')]
out,co,W,H,pr=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; E=np.fromfile(S+'softedge/edges.bin',np.float32).reshape(-1,12)
F.v.FOV,F.v.K1,F.v.K2=55.5,0,0; F.size(W,H); e=F.v.Engine('/tmp/close%d'%os.getpid(),tex=2048,frames=14); R=[]
for q in sys.argv[6:]:
    x,y,h,yaw,p,f=map(float,q.split(',')); d=np.hypot((E[:,0]+E[:,2])/2-x,(E[:,1]+E[:,3])/2-y); z=float(np.median(E[np.argsort(d)[:1],4])); r=e.shot('s',[x,y,z+h,yaw,p,f,0],pr); im=r.rgb.copy(); cv2.putText(im,q,(6,20),0,.5,(0,0,0),3); cv2.putText(im,q,(6,20),0,.5,(0,255,255),1); R.append(im)
e.close()
while len(R)%co: R.append(np.zeros_like(R[0]))
cv2.imwrite(out,np.vstack([np.hstack(R[i:i+co]) for i in range(0,len(R),co)]),[1,92])
