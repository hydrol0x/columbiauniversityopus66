from tri import *
from scipy.optimize import least_squares
def pix(s,X): uv,z=v.project(np.array([X],float),np.array(P[str(s)]),v.K1); return uv[0]
def res(q,full=False):
    x,y,s,zt,zb=q; hx,hy=1.37*s,1.2*s; r=[]
    for S,X,u,w in ((254,(x-hx,y-hy,zt),227.7,266.7),(254,(x+hx,y-hy,zt),387.7,265),(254,(x-hx,y-hy,zb),227,293.5),(254,(x+hx,y-hy,zb),388,295),(264,(x+hx,y+hy,zt),76.7,296.7),(264,(x+hx,y+hy,zb),76.7,317)):
        p=pix(S,X); r+=[p[0]-u,p[1]-w]
    return r
for fixed in (None,):
    a=least_squares(res,[-.5,-51,1,46.5,46.0]); print(np.round(a.x,2),np.round(a.fun,1))
b=least_squares(lambda q:res([q[0],q[1],1,q[2],q[3]]),[-.5,-51,46.5,46.0]); print('scale 1',np.round(b.x,2),np.round(b.fun,1))
