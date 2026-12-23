import numpy as np
A=np.load('pts.npy'); x,y,z=A[:,0],A[:,1],A[:,2]
def P(q,p=(5,25,50,75,95)): return np.round(np.percentile(q,p),2) if len(q) else None
for b,d in (('H',0),('W',-50.42)):
    s=(x>98.4)&(x<99.3)&(y<-157+d)&(y>-175+d)&(z>47.25)&(z<48.3); q=np.sort(y[s]); print(b,'panel n',s.sum(),'y',P(q,(0,3,10,50,90,97,100)),'z',P(z[s]),'x',P(x[s]))
    # projection of the arcade: front edge of cornice ledge by y
    for yy in np.arange(-176,-155,1.):
        s=(y>=yy+d)&(y<yy+1+d)&(z>45.7)&(z<47.1)&(x>97)&(x<99.6); s2=s&(z>46.6); q=x[s&(z<46.6)]
        print('   y %.0f'%(yy+d), 'ledge xmin %s z %s'%(P(q,(0,5,50)),P(z[s&(x<98.5)],(10,50,90))),'parapet x',P(x[s2],(0,50,100)),'z',P(z[s2],(10,50,90)))
