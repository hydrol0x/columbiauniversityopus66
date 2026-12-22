"""rect.py OUT VIEW axis(x|y) VALUE a0 a1 z0 z1 px_per_m [dir] : a wall plane of the film (or of our picture in dir) laid flat; rulers in metres every 1 m.
a runs along the wall as seen from outside (left to right); dz: optional camera correction via env CAM=x,y,z,yaw,pitch,roll"""
import sys,os; O='/tmp/claude-0/s/948675706019/scratchpad/plaza/'; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F,numpy as np,cv2,video_match as v
o,q,ax=sys.argv[1:4]; val,a0,a1,z0,z1,pm=map(float,sys.argv[4:10]); d=sys.argv[10] if len(sys.argv)>10 else None
f,s=F.view(q); im=F.film(f,s) if d is None else cv2.imread(O+d+'/'+q.replace(':','_')+'.jpg'); F.size(3840,2160); c=list(F.cam(f,s))
if os.environ.get('CAM'): k=list(map(float,os.environ['CAM'].split(','))); c[:5]=k[:5]; c[6]=k[5]
B=v.basis(c[3],c[4],c[6]); fo=v.focal(c[5]); W=int(abs(a1-a0)*pm); H=int((z1-z0)*pm); A=a0+(np.arange(W)+.5)/pm*(1 if a1>a0 else -1); Z=z1-(np.arange(H)+.5)/pm; A,Z=np.meshgrid(A,Z)
P=np.stack([A,np.full_like(A,val),Z] if ax=='y' else [np.full_like(A,val),A,Z],-1)-np.array(c[:3]); D=P@B.T; U=v.W/2+fo*D[...,0]/D[...,2]; V=v.H/2+fo*D[...,1]/D[...,2]; U[D[...,2]<.1]=-1
r=cv2.remap(im,U.astype(np.float32),V.astype(np.float32),cv2.INTER_CUBIC); L=pm>=60
for k in range(int(np.ceil(min(a0,a1))),int(max(a0,a1))+1): u=int(abs(k-a0)*pm); cv2.line(r,(u,0),(u,8),(0,255,255),1); cv2.putText(r,str(k),(u-14,20),0,.4,(0,255,255),1)
for k in range(int(np.ceil(z0)),int(z1)+1): u=int((z1-k)*pm); cv2.line(r,(0,u),(8,u),(0,255,255),1); cv2.putText(r,str(k),(10,u+4),0,.4,(0,255,255),1)
cv2.imwrite(o,r,[1,94])
