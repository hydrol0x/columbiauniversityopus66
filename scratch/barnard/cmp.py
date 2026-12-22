import numpy as np, gz
gz.A2=gz.A[(gz.A[:,:,0].min(1)<-105)&(gz.A[:,:,0].max(1)>-235)&(gz.A[:,:,1].min(1)<150)&(gz.A[:,:,1].max(1)>-190)]; gz.N2=['']*len(gz.A2)
A=np.load('/tmp/claude-0/s/948675706019/scratchpad/barnard/ptsw.npy'); g=A[A[:,3]==2]
xs=[-215,-207,-197,-191,-185,-178,-172,-168,-164,-160,-156,-150,-144,-139,-133,-128]
print('lidar minus model;   ',xs)
for y in range(100,-95,-6):
    r=[]
    for x in xs:
        m=(np.abs(g[:,0]-x)<1)&(np.abs(g[:,1]-y)<2); q=gz.gz(x,y); r.append('%6.2f(%5.2f)'%(np.median(g[m,2])-q,np.median(g[m,2])) if m.sum()>2 and q else '      .      ')
    print('%5d'%y,*r)
