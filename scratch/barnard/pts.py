import sys; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); sys.path.append('/tmp/claude-0/s/948675706019/scratchpad/agentA/pylib')
import laspy,numpy as np
from frame import *
O=[]
for n in ['riverside/laz/992232.laz','riverside/laz/992235.laz']:
    with laspy.open('/tmp/claude-0/s/948675706019/scratchpad/'+n) as l:
        for c in l.chunk_iterator(3000000):
            X,Y=np.asarray(c.x),np.asarray(c.y);x,y=sp2loc(X,Y);m=(x>-232)&(x<-108)&(y>-190)&(y<150)
            if m.any(): O.append(np.stack([x[m],y[m],np.asarray(c.z)[m]*FT,np.asarray(c.classification)[m],np.asarray(c.return_number)[m]*10+np.asarray(c.number_of_returns)[m]],1).astype(np.float32))
A=np.concatenate(O);np.save('/tmp/claude-0/s/948675706019/scratchpad/barnard/ptsw.npy',A);print(A.shape)
