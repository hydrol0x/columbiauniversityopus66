import numpy as np
A=np.load('pts.npy'); x,y,z,c=A[:,0],A[:,1],A[:,2],A[:,3]
import collections; print(collections.Counter(c.astype(int).tolist()))
g=c==2
print('ground grid (median of class 2, 2 m)')
xs=np.arange(-190,-155,3); print('      ',*['%6d'%v for v in xs])
for yy in range(100,-42,-4):
    r=[]
    for xx in xs:
        m=g&(np.abs(x-xx)<1.5)&(np.abs(y-yy)<2); r.append('%6.2f'%np.median(z[m]) if m.sum()>2 else '   .  ')
    print('%5d '%yy,*r)
print('roof profile along y=16..20 x from -204 to -184'); 
for xx in np.arange(-204,-180,.5):
    m=(np.abs(x-xx)<.25)&(y>14)&(y<20)&(z>50); 
    if m.sum(): print(round(xx,1),m.sum(),np.round(np.percentile(z[m],(5,50,95)),2),end=' | ')
print('\nprofile along y=1 portico')
for xx in np.arange(-190,-178,.5):
    m=(np.abs(x-xx)<.25)&(y>-2)&(y<5); 
    if m.sum(): print(round(xx,1),m.sum(),np.round(np.percentile(z[m],(5,50,95)),2),end=' | ')
print('\nportico extent in y (z 54..59, x -184.5..-181)')
m=(x>-184.6)&(x<-181)&(z>54)&(z<59); print(m.sum(),np.percentile(y[m],(1,2,5,50,95,98,99)),np.percentile(x[m],(1,2,5,50,95,98,99)))
print('cornice edges: z 61.5..64');
for a in ('y>-15 y<20 east',): 
    m=(z>61.5)&(z<64.5)&(x>-190)&(y>-20)&(y<22); print(np.percentile(x[m],(95,98,99,99.7)))
m=(z>61.5)&(z<64.5)&(x>-200)&(x<-187); print('y ext',np.percentile(y[m],(.1,.3,1,2,98,99,99.7,99.9)))
