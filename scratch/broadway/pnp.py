import sys,json,numpy as np
from scipy.optimize import least_squares
from tri import *
def proj(cam,X):
    R=v.basis(cam[3],cam[4],cam[5]); d=(np.asarray(X,float)-np.array(cam[:3]))@R.T; q=d[:,:2]/d[:,2:3]; r2=(q**2).sum(1,keepdims=True); q=q*(1+v.K1*r2+v.K2*r2*r2); return q*v.focal(v.FOV)+[320,180]
def solve(sec,cam0,pts,zfix=None,save=True):
    X=np.array([p[0] for p in pts],float); U=np.array([p[1] for p in pts],float); w=np.array([p[2] if len(p)>2 else 1 for p in pts],float)
    f=lambda c: np.r_[((proj(c,X)-U)*w[:,None]).ravel(), (c[5])*.5, 0 if zfix is None else (c[2]-zfix)*20]
    r=least_squares(f,cam0,loss='soft_l1',f_scale=2.); c=r.x; e=np.hypot(*(proj(c,X)-U).T); print(sec,np.round(c,3),'err px',np.round(e,1))
    if save: P[str(sec)]=[*map(float,c[:5]),v.FOV,float(c[5])]
    return c
if __name__=='__main__':
    # check axis convention of basis: project a point straight ahead
    c=P['8']; print(proj([*c[:5],c[6]],[[c[0]+10*np.cos(np.radians(c[3])),c[1]+10*np.sin(np.radians(c[3])),c[2]]]))
