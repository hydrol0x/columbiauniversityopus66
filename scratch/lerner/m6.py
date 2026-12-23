from pnp import *
c=load(1842); c0=load(1960); c2=load(1962)
r=lambda p,c,a,v: np.round(on(p,c,a,v),2).tolist()
print('1842 glass top', r((1031,372.7),c,1,-196.3), r((1278.6,655.4),c,1,-196.3))
for p in ((560,143.4),(785.8,160.9)): print('1960 rail',r(p,c0,1,-196.3))
for p in ((560,117),(696.5,112.8),(775,105.8)): print('1960 white edge at y-196.3',r(p,c0,1,-196.3),'at z55.8',r(p,c0,2,55.8),'at y-199',r(p,c0,1,-199.1))
g=lambda k,z,*p: [np.round(on(a,load(k),2,z),2)[:2].tolist() for a in p]
print('1820 pale/brick',g(1820,40.05,(0,1310-720),(300,1290-720),(600,1275-720),(720,1268-720)),'bins',g(1820,40.05,(490,1240-720),(537,1240-720),(583,1240-720),(90,1290-720),(385,1270-720)))
# lamp triangulation 1812 (666,270) & 1820 (1208,1030-720) 
import itertools
def rays(k,p): c=load(k); a=np.array(on(p,c,2,44.5)); o=np.array([c[0],c[1],c[2]]) if not hasattr(c,'C') else c.C; return o,a-o
