import sys,numpy as np,laspy
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools')
from frame import sp2loc,FT
S='/tmp/claude-0/s/948675706019/scratchpad/'
O=[]
for f in (S+'riverside/laz/992230.laz',S+'east/laz/995230.laz',S+'riverside/laz/992232.laz',S+'uppercampus/laz/995232.laz'):
    with laspy.open(f) as l:
        for c in l.chunk_iterator(3000000):
            x,y=sp2loc(np.asarray(c.x),np.asarray(c.y)); z=np.asarray(c.z)*FT; k=(x>125)&(x<470)&(y>-670)&(y<215)&(z>0)&(z<170); O.append(np.stack([x[k],y[k],z[k],np.asarray(c.classification)[k],np.asarray(c.intensity)[k]],1).astype(np.float32))
P=np.concatenate(O); np.save(S+'east/pts.npy',P); print(P.shape,P.min(0),P.max(0)); print(np.unique(P[:,3],return_counts=True))
