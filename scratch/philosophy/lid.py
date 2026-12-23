import numpy as np
A=np.load('/tmp/claude-0/s/948675706019/scratchpad/philosophy/pts.npy'); x,y,z=A[:,0],A[:,1],A[:,2]
b=(x>95)&(x<123)&(y>-68)&(y<-12)
B=b&(z>65); print('roof pts',B.sum(),'max z',z[B].max())
# eave extents: roof points with z between 66 and 68
e=B&(z<68.5)&(z>66.5); 
for nm,q,o,lo,hi in (('x',x,y,-55,-25),('y',y,x,104,114)):
    m=B&(o>lo)&(o<hi); print(nm,'roof ext',np.percentile(q[m],[0,.2,1,99,99.8,100]).round(2))
# profile across x
m=B&(y>-45)&(y<-35)
for a in np.arange(98.5,119.5,.5):
    k=m&(x>=a)&(x<a+.5); print('%.1f'%a, k.sum(), np.round(np.percentile(z[k],[5,50,95]),2) if k.any() else '')
# wall returns: points between z 50 and 65 near walls
for nm,q,o,lo,hi,c in (('W',x,y,-60,-20,100.3),('E',x,y,-60,-20,117.8),('S',y,x,102,116,-62.9),('N',y,x,102,116,-17.3)):
    m=(o>lo)&(o<hi)&(z>50)&(z<65)&(abs(q-c)<1.5); h,ed=np.histogram(q[m],bins=np.arange(c-1.5,c+1.51,.1)); print(nm,m.sum(),[(round(float(ed[i]),2),int(h[i])) for i in range(len(h)) if h[i]>0])
