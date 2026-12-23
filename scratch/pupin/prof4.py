import numpy as np
p=np.load('pupin/pts.npy')
def zp(n,ax,a0,a1,o0,o1,z0=46,z1=80,st=.5,sgn=1):
    o=1-ax; m=(p[:,o]>o0)&(p[:,o]<o1)&(p[:,ax]>a0)&(p[:,ax]<a1); print(n)
    r=[]
    for z in np.arange(z0,z1,st):
        k=m&(p[:,2]>=z)&(p[:,2]<z+st); v=p[k,ax]*sgn
        if k.sum()>2: r.append('%.2f:%d:%.2f/%.2f/%.2f'%(z+st/2,k.sum(),*np.percentile(v,[10,50,90])))
    print(' '.join(r))
zp('S main W',1,181,184,-75.5,-68); zp('S main E',1,181,184,-58,-50); zp('pav W',1,178,181.5,-90,-77.5); zp('pav E',1,178,181.5,-48,-36)
zp('N main',1,197.5,200.5,-75,-50,36,80,1); zp('N W',1,197.5,200.5,-90,-78,36,80,1); zp('N E',1,197.5,200.5,-47,-36,36,80,1); zp('W',0,-92,-89.5,182,198,36,80,1); zp('E',0,-36.5,-33.5,180,185,46,80,1)
