import sys,laspy,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools');from frame import *
S='/tmp/claude-0/s/948675706019/scratchpad/'
O=[]
for n in ['riverside/laz/992232.laz']:
    with laspy.open(S+n) as l:
        for c in l.chunk_iterator(2000000):
            x,y=sp2loc(np.asarray(c.x),np.asarray(c.y));m=(x>35)&(x<125)&(y>-285)&(y<-115)
            if not m.any(): continue
            O.append(np.stack([x[m],y[m],np.asarray(c.z)[m]*FT,np.asarray(c.classification)[m],np.asarray(c.return_number)[m]*10+np.asarray(c.number_of_returns)[m],np.minimum(np.asarray(c.intensity)[m],65535)],1).astype(np.float32))
A=np.concatenate(O);np.save(S+'southeast/pts.npy',A)
import collections;print(A.shape,A.min(0),A.max(0),collections.Counter(A[:,3].astype(int).tolist()))
