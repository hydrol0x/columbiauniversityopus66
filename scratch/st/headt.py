# quick look at Alma's head: rays into the volume, simple light (no renderer)
import sys,os,numpy as np; W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/tools/blender'; sys.path.insert(0,W); import alma as a
from figurelib import *
c=a.HT; G=Grid(c+V(-.205,-.20,-.13),c+V(.205,.25,.42),.0028); a.alma_head(G); out=[]
for el,az in ((14,0),(24,-8),(10,35)):
    e,z=np.radians(el),np.radians(az); d=V(math.sin(z)*math.cos(e),math.cos(z)*math.cos(e),math.sin(e)); R=unit(np.cross(d,V(0,0,1))); Up=np.cross(R,d); k=.0019; n=230; X,Y=np.meshgrid(np.arange(-n//2,n//2)*k,np.arange(n//2+40,-n//2-10,-1)*k); C=c+V(0,.0,.13); o=C+X[...,None]*R+Y[...,None]*Up*1. - d*.33; p,ok=G.hit(o.reshape(-1,3),d,.8); N=G.normal(p); L=unit(V(-.3,-.5,.85)); q=np.clip(N@L,0,1)*.6+.22*(.5+.5*N[:,2])+.12*np.clip(-(N@d),0,1); q=np.where(ok,q,1.); 
    w=(p-c)@np.eye(3); out.append((np.clip(q,0,1)**.6*255).astype(np.uint8).reshape(X.shape))
np.save('/tmp/claude-0/s/948675706019/scratchpad/st/headt.npy',np.hstack(out))
