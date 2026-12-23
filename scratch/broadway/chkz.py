import sys; sys.argv=['x']; sys.path.insert(0,'.')
from kerb import ground
import numpy as np
G=ground('/home/user/columbiauniversityopus66/.claude/worktrees/agent-ad2a2e1538358379f/assets/world/ground.bin')
def zat(n,x,y):
    a=np.asarray(G[n]).reshape(-1,3,3); a=a[(a[:,:,0].min(1)<=x)&(a[:,:,0].max(1)>=x)&(a[:,:,1].min(1)<=y)&(a[:,:,1].max(1)>=y)]; o=[]
    for t in a:
        A,B,C=t; D=(B[0]-A[0])*(C[1]-A[1])-(B[1]-A[1])*(C[0]-A[0])
        if abs(D)<1e-9: continue
        u=((x-A[0])*(C[1]-A[1])-(y-A[1])*(C[0]-A[0]))/D; v=((B[0]-A[0])*(y-A[1])-(B[1]-A[1])*(x-A[0]))/D
        if u>=-1e-4 and v>=-1e-4 and u+v<=1.0001: o.append(float(A[2]+u*(B[2]-A[2])+v*(C[2]-A[2])))
    return max(o) if o else None
f=lambda v: '  -  ' if v is None else '%.3f'%v
print('gate kerb: y, brick/hex/concrete in, curb in, curb out, road')
for y in (-119,-116,-113,-110,-108.2,-107,-104,-102,-101,-99,-96,-93,-90): print(y,[f(zat(n,-125.38,y)) for n in ('brick','hex','concrete','sidewalk')],[f(zat('curb',x,y)) for x in (-125.43,-125.5,-125.56)],f(zat('road',-125.75,y)))
rng=np.random.default_rng(1)
for nm,(x0,x1,y0,y1) in dict(W116S=(-156.5,-144.5,-118,-113.6),W116N=(-156.5,-144.5,-95,-89.5),E116N=(-137.5,-126,-95,-89.5),E116S=(-137.5,-126,-118,-113.6),W114=(-156.5,-145,-279,-276)).items():
    d=[]
    for x,y in zip(rng.uniform(x0,x1,500),rng.uniform(y0,y1,500)):
        p=zat('paint',x,y); r=zat('road',x,y)
        if p is not None: d.append((p-(r if r is not None else -9)))
    d=np.array(d); print(nm,len(d),'paint-road min %.4f med %.4f max %.4f'%(d.min(),np.median(d),np.median(d[d<5]) if (d<5).any() else -1), 'no road below: %.2f'%(d>5).mean())
