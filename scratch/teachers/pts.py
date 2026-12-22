import sys,laspy,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools');from frame import *
O=[]
for n in ['riverside/laz/992232.laz','riverside/laz/992235.laz','uppercampus/laz/995232.laz','riverside/laz/995235.laz']:
    with laspy.open(S+n) as l:
        k=0
        for c in l.chunk_iterator(3000000):
            X,Y=np.asarray(c.x),np.asarray(c.y);x,y=sp2loc(X,Y);m=(x>-130)&(x<130)&(y>195)&(y<305); k+=m.sum()
            if not m.any(): continue
            O.append(np.stack([x[m],y[m],np.asarray(c.z)[m]*FT,np.asarray(c.classification)[m],np.asarray(c.return_number)[m]*10+np.asarray(c.number_of_returns)[m],np.minimum(np.asarray(c.intensity)[m],65535)],1).astype(np.float32))
    print(n,k)
A=np.concatenate(O);np.save(S+'teachers/pts.npy',A)
import collections;print(A.shape,A.min(0),A.max(0),collections.Counter(A[:,3].astype(int).tolist()))
