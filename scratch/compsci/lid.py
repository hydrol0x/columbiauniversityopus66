import sys,laspy,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools');from frame import *
S='/tmp/claude-0/s/948675706019/scratchpad/'
import os,glob
fs=sorted(glob.glob(S+'*/laz/*.laz')); print(fs)
O=[];seen=set()
for n in fs:
    b=os.path.basename(n)
    if b in seen: continue
    seen.add(b)
    with laspy.open(n) as l:
        h=l.header; 
        for c in l.chunk_iterator(2000000):
            x,y=sp2loc(np.asarray(c.x),np.asarray(c.y));m=(x>60)&(x<150)&(y>115)&(y<212)
            if not m.any(): continue
            O.append(np.stack([x[m],y[m],np.asarray(c.z)[m]*FT,np.asarray(c.classification)[m],np.asarray(c.intensity)[m]],1).astype(np.float32))
A=np.concatenate(O);np.save(S+'compsci/pts.npy',A);print(A.shape)
