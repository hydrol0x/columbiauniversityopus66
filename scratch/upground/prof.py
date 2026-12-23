# lidar profile across an edge: prof.py  y|x a0 a1 b0 b1 step ...  (y: heights along y, averaged over x a0..a1)
import sys,numpy as np
D='/tmp/claude-0/s/948675706019/scratchpad/upground/'
a=np.load(D+'up.npy')[:,:3]; b=np.load(D+'../furnald/gnd.npy'); a=np.vstack([a[:,:3],b[:,:3]]).astype(float); a=a[(a[:,2]>45.5)&(a[:,2]<49)&(abs(a[:,0])<48)&(a[:,1]>-48)&(a[:,1]<64)]
for q in sys.argv[1:]:
    ax,a0,a1,b0,b1,s=q.split(','); a0,a1,b0,b1,s=map(float,(a0,a1,b0,b1,s)); u,v=(1,0) if ax=='y' else (0,1); c=a[(a[:,v]>=a0)&(a[:,v]<a1)]
    print(q); print(' '.join('%.1f:%.2f/%.2f'%(t+s/2,*(np.percentile(c[(c[:,u]>=t)&(c[:,u]<t+s),2],[30,80])-.3)) if ((c[:,u]>=t)&(c[:,u]<t+s)).sum()>3 else '%.1f:-'%(t+s/2) for t in np.arange(b0,b1-1e-6,s)))
