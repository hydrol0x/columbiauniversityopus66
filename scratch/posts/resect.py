# resect(sec, [(u,v,x,y[,z])...], init) : camera from ground landmarks with loose priors
import json,sys,numpy as np; from scipy.optimize import least_squares
import post as p
v=p.v
def resect(sec,L,init=None,hc=1.63,sp=.6,sy=3.,sxy=6.,free=True,quiet=False):
    c0=np.array(init if init is not None else p.P[str(sec)],float); X=np.array([[l[2],l[3],l[4] if len(l)>4 else p.gz(l[2],l[3])] for l in L]); U=np.array([[l[0],l[1]] for l in L],float)
    def f(q):
        cam=[q[0],q[1],q[2],q[3],q[4],55.5,q[5]]; uv,z=v.project(X,cam,v.K1); r=(uv-U)/2.; r[np.isnan(U)]=0; r[z<.3]=100
        return np.r_[r.ravel(),(q[2]-p.gz(q[0],q[1])-hc)/.06,(q[4]-c0[4])/sp,(q[3]-c0[3])/sy,(q[0]-c0[0])/sxy,(q[1]-c0[1])/sxy,(q[5]-c0[6])/.7]
    b=None
    for dx in (0,-3,3):
        for dy in (0,-3,3):
            s=least_squares(f,[c0[0]+dx,c0[1]+dy,c0[2],c0[3],c0[4],c0[6]],loss='soft_l1')
            if b is None or s.cost<b.cost: b=s
    q=b.x; cam=[*q[:5],55.5,q[5]]; uv,z=v.project(X,cam,v.K1)
    if not quiet: print(sec,'cam',np.round(cam,2),'was',np.round(c0,1),'res px',np.round(np.hypot(*(uv-U).T),1))
    p.P[str(sec)]=cam; return cam
