import sys,laspy,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools');from frame import *
S='/tmp/claude-0/s/948675706019/scratchpad/'
O=[]
for n in ['riverside/laz/992232.laz','uppercampus/laz/995232.laz']:
    with laspy.open(S+n) as l:
        for c in l.chunk_iterator(2000000):
            x,y=sp2loc(np.asarray(c.x),np.asarray(c.y));m=(x>60)&(x<135)&(y>-95)&(y<5)
            if not m.any(): continue
            O.append(np.stack([x[m],y[m],np.asarray(c.z)[m]*FT,np.asarray(c.classification)[m],np.asarray(c.return_number)[m]*10+np.asarray(c.number_of_returns)[m],np.minimum(np.asarray(c.intensity)[m],65535)],1).astype(np.float32))
A=np.concatenate(O);np.save(S+'philosophy/pts.npy',A); print(A.shape)
