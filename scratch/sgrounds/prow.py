import sys,numpy as np
P=np.load('/tmp/claude-0/s/948675706019/scratchpad/sgrounds/pts.npy')
# profile across: axis x|y, lo hi of the axis, lo hi of the other, step
ax,a0,a1,b0,b1,c=sys.argv[1],*map(float,sys.argv[2:7]); i=0 if ax=='x' else 1
q=P[(P[:,i]>a0)&(P[:,i]<a1)&(P[:,1-i]>b0)&(P[:,1-i]<b1)&(P[:,2]<43)]
for u in np.arange(a0,a1,c):
    t=q[(q[:,i]>=u)&(q[:,i]<u+c)][:,2]-40
    print(f'{u+c/2:8.2f} n{len(t):4d}', ' '.join(f'{np.percentile(t,p):5.2f}' for p in (10,30,50,70,90)) if len(t) else '')
