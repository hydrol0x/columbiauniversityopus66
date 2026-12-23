"""bg.py OUT PX x0 x1 z0 z1 film:sec : crop of the plane x=158.15 seen from the front with a metre grid (X to the right = -(y+64.5), Z over 57.0)"""
import cv2,numpy as np,json,sys
sys.path[:0]=['/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/tools','/tmp/claude-0/s/948675706019/scratchpad/st']; import video_match as v
S='/tmp/claude-0/s/948675706019/scratchpad/'; out,px=sys.argv[1],float(sys.argv[2]); x0,x1,z0,z1=map(float,sys.argv[3:7]); n,k=sys.argv[7].split(':'); grid=len(sys.argv)<9
c=json.load(open(S+'refvid/%s.poses.json'%n))[k]; im=cv2.imread(S+'refvid/%s/f_%04d.jpg'%(n,int(k)//2+1)); s=im.shape[1]/640
W,H=int((x1-x0)*px),int((z1-z0)*px); a=[(x0,z1),(x1,z1),(x1,z0),(x0,z0)]
def P(q): return np.array([[158.15,-64.5-x,57.+z] for x,z in q])
# direct sampling with lens distortion
X,Z=np.meshgrid(x0+(np.arange(W)+.5)/px,z1-(np.arange(H)+.5)/px); p,zz=v.project(P(np.stack([X.ravel(),Z.ravel()],1)),c,v.K1 if n=='tour' else 0.); m=(p*s).astype(np.float32).reshape(H,W,2); o=cv2.remap(im,m[...,0],m[...,1],cv2.INTER_CUBIC)
o=np.clip(255*(o/255.)**.75,0,255).astype(np.uint8)
if grid:
    for g in np.arange(np.ceil(x0),x1+.01,.5):
        i=int((g-x0)*px); 
        if 0<=i<W: o[:,i]=o[:,i]*.65+np.array([0,0,255] if abs(g-round(g))<.01 else [0,90,90])*.35; 
        if abs(g-round(g))<.01: cv2.putText(o,'%d'%g,(i+3,14),0,.5,(0,0,255),1)
    for g in np.arange(np.ceil(z0),z1+.01,.5):
        i=int((z1-g)*px)
        if 0<=i<H: o[i]=o[i]*.65+np.array([0,0,255] if abs(g-round(g))<.01 else [0,90,90])*.35
        if abs(g-round(g))<.01: cv2.putText(o,'%d'%g,(3,i-3),0,.5,(0,0,255),1)
cv2.imwrite(S+'st/%s.jpg'%out,o,[1,92]); print(o.shape, im.shape, c)
