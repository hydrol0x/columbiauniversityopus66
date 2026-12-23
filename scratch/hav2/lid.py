import sys; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools')
import numpy as np, laspy
from frame import sp2loc, FT
S='/tmp/claude-0/s/948675706019/scratchpad/'
O=[]
for f in ['riverside/laz/992235.laz','uppercampus/laz/995232.laz','riverside/laz/992232.laz','riverside/laz/990232.laz','riverside/laz/995235.laz']:
    with laspy.open(S+f) as l:
        n0=0
        for c in l.chunk_iterator(3000000):
            x,y=sp2loc(np.asarray(c.x),np.asarray(c.y)); z=np.asarray(c.z)*FT; k=(x>-135)&(x<-40)&(y>60)&(y<145)
            O.append(np.stack([x[k],y[k],z[k],np.asarray(c.classification)[k]],1).astype(np.float32)); n0+=k.sum()
        print(f,n0)
P=np.concatenate(O); np.save('lid.npy',P); print(P.shape,P.min(0),P.max(0)); import collections; print(collections.Counter(P[:,3].astype(int)))
