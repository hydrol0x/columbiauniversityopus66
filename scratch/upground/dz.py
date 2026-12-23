import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/upground')
import numpy as np
from gz import *
from scipy.spatial import cKDTree
g=np.load('/tmp/claude-0/s/948675706019/scratchpad/furnald/gnd.npy'); G=ground()
m=(g[:,0]>-120)&(g[:,0]<120)&(g[:,1]>-90)&(g[:,1]<98); g=g[m]; k=np.floor(g[:,:2]/4).astype(int); d={}
for q,z in zip(map(tuple,k),g[:,2]): d.setdefault(q,[]).append(z)
ks=[q for q in d if len(d[q])>3]; pts=[(q[0]*4+2,q[1]*4+2) for q in ks]; r=zs(G,pts); M={}
for q,(z,n) in zip(ks,r): M[q]=np.median(d[q])-float(z) if np.isfinite(float(z)) else np.nan
xs=range(-30,30)
print('cm, lidar minus ours; x from -120 step 4')
print('      '+''.join('%4d'%(x*4+2) if x%2==0 else '    ' for x in xs))
for y in range(24,-23,-1): print('%5d '%(y*4+2)+''.join('%4d'%round(100*M[(x,y)]) if (x,y) in M and np.isfinite(M[(x,y)]) else '   .' for x in xs))
