import sys; sys.path.insert(0,'.')
from eave import *
from scipy.optimize import least_squares
def pj(s,P):
    c=Po[str(s)]; f=180/math.tan(math.radians(c[5])/2); q=basis(c[3],c[4],c[6])@(np.array(P)-np.array(c[:3])); return np.array([320+f*q[0]/q[2],180+f*q[1]/q[2]])
O=[(1904,'cap',1,-1,'zc',84,223),(1904,'cap',1,1,'zc',134.5,224.5),(1904,'cap',-1,1,'zc',139,223),(1904,'die',1,-1,None,91,240),(1904,'die',1,1,None,128.5,240),(1904,'pl',1,-1,'zp',80,274),(1904,'pl',1,1,'zp',134,275),
(1896,'cap',1,-1,'zc',103,238),(1896,'cap',1,1,'zc',129,238),(1896,'die',1,-1,None,106.5,250),(1896,'die',1,1,None,124.5,250),(1896,'pl',1,-1,'zp',97.5,263),
(1922,'brz',-1,-1,'zt',283,316),(1922,'brz',1,-1,'zt',464,315),(1922,'cap',-1,-1,'zc',208,352),(1922,'cap',1,-1,'zc',548,352)]
N=['cx','cy','cap','die','pl','brz','zc','zp','zt']
def res(p,full=False):
    d=dict(zip(N,p)); r=[]
    for s,k,a,b,z,u,v in O:
        q=pj(s,(d['cx']+a*d[k],d['cy']+b*d[k],d[z] if z else 41.9)); r.append((q[0]-u)); r.append((q[1]-v) if z else 0)
    return np.array(r)
r=least_squares(res,[-86.4,-145.5,.7,.55,.75,.43,42.2,41.1,42.35],loss='cauchy',f_scale=2); d=dict(zip(N,np.round(r.x,3))); print(d)
for o,a,b in zip(O,res(r.x)[::2],res(r.x)[1::2]): print(o,round(a,1),round(b,1))
