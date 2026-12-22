import sys,laspy,numpy as np,struct
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools');from frame import *
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/furnald'); import gb
S='/tmp/claude-0/s/948675706019/scratchpad/'
O=[]
for n in ['riverside/laz/992232.laz','riverside/laz/992230.laz','uppercampus/laz/995232.laz']:
    with laspy.open(S+n) as l:
        for c in l.chunk_iterator(3000000):
            m0=np.asarray(c.classification)==2; X,Y=np.asarray(c.x)[m0],np.asarray(c.y)[m0]; x,y=sp2loc(X,Y); z=np.asarray(c.z)[m0]*FT
            m=(x>-420)&(x<260)&(y>-480)&(y<420); O.append(np.stack([x[m],y[m],z[m]],1).astype(np.float32))
P=np.concatenate(O); np.save(S+'furnald/gnd.npy',P); print(P.shape,P.min(0),P.max(0))
d=open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a062b9b3c045035b3/assets/world/terrain.bin','rb').read()
x0,y0,st,nx,ny=struct.unpack('<fffii',d[:20]); Z=np.frombuffer(d,np.float32,nx*ny,20).reshape(ny,nx)
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
R=np.concatenate([gb.G['road']]).reshape(-1,3,3).mean(1); T=cKDTree(R[:,:2]); dd,_=T.query(P[:,:2],distance_upper_bound=1.2); Q=P[np.isfinite(dd)]
h=map_coordinates(Z,[(Q[:,1]-y0)/st,(Q[:,0]-x0)/st],order=1); e=h-Q[:,2]
print('road n',len(Q),'median',np.median(e),np.percentile(e,[5,25,75,95]))
for y in range(-440,400,40):
    print('%5d'%y,' '.join('%5.2f'%np.median(e[m]) if (m:=(abs(Q[:,0]-x)<20)&(abs(Q[:,1]-y)<20)).sum()>10 else '  .  ' for x in range(-400,260,40)))
