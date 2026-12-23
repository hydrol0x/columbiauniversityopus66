import numpy as np
D='/tmp/claude-0/s/948675706019/scratchpad/upground/'
a=np.load(D+'up.npy')[:,:3]; b=np.load('/tmp/claude-0/s/948675706019/scratchpad/furnald/gnd.npy'); a=np.vstack([a,b]).astype(float)
def grid(x0,x1,y0,y1,s,z1=49):
    print('      '+' '.join('%5.1f'%x for x in np.arange(x0+s/2,x1,s)))
    for y in np.arange(y1-s,y0-1e-6,-s):
        r=[]
        for x in np.arange(x0,x1,s):
            k=(a[:,0]>=x)&(a[:,0]<x+s)&(a[:,1]>=y)&(a[:,1]<y+s)&(a[:,2]<z1)&(a[:,2]>45.5)
            r.append('%5.2f'%(np.percentile(a[k,2],40)-.3) if k.sum()>0 else '  .  ')
        print('%5.1f '%(y+s/2)+' '.join(r))
import sys
grid(*map(float,sys.argv[1:6]))
