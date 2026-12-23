import numpy as np
p=np.load('pupin/pts.npy')
def h(n,ax,a0,a1,o0,o1,z0,z1,st=.1):
    o=1-ax; m=(p[:,o]>o0)&(p[:,o]<o1)&(p[:,2]>z0)&(p[:,2]<z1); c,e=np.histogram(p[m,ax],np.arange(a0,a1+st,st)); print(n,' '.join('%.1f:%d'%(x,k) for x,k in zip(e,c) if k))
for z0,z1 in ((51.5,67.5),(69,74),(75,78.5)):
    print(z0,z1); h('S W',1,178,182,-90,-78,z0,z1); h('S E',1,178,182,-48,-36,z0,z1); h('S main',1,181,184,-75,-50,z0,z1); h('N W',1,198,201,-90,-78,z0,z1); h('N main',1,198,201,-74,-51,z0,z1); h('N E',1,198,201,-46,-36,z0,z1); h('W',0,-92,-89.5,182,198,z0,z1); h('E',0,-36,-33,190,198,z0,z1); h('E2',0,-36,-33,180,185.5,z0,z1); h('re W',0,-78,-75,180,182,z0,z1); h('re E',0,-50,-47,180,182,z0,z1)
# ground levels around
for n,b in (('plaza W',(-90,-78,176,178.5)),('plaza front',(-72,-68,176,181)),('plaza E',(-48,-36,175,178.5)),('gap E',(-33.5,-28,178,199)),('N areaway',(-90,-36,200.2,203)),('sidewalk',(-90,-36,204,208))):
    m=(p[:,0]>b[0])&(p[:,0]<b[1])&(p[:,1]>b[2])&(p[:,1]<b[3])&(p[:,2]<52); z=p[m,2]; print(n,len(z),np.percentile(z,[2,10,50,90,98]).round(2) if len(z) else '')
for x in range(-92,-28,4):
    print(x,' '.join('%.0f:%s'%(y,('%.1f'%np.median(p[k,2])) if (k:=(abs(p[:,0]-x)<2)&(p[:,1]>=y)&(p[:,1]<y+1)&(p[:,2]<52)).sum()>1 else '-') for y in range(198,215)))
print('E side'); 
for y in range(176,212,3): print(y,' '.join('%.0f:%s'%(x,('%.1f'%np.median(p[k,2])) if (k:=(abs(p[:,1]-y)<1.5)&(p[:,0]>=x)&(p[:,0]<x+1)&(p[:,2]<52)).sum()>1 else '-') for x in range(-36,-24)))
