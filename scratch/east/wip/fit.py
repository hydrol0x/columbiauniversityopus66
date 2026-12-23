import numpy as np
from scipy.optimize import least_squares
class Cam:
    def __init__(s,W,H,pts,starts,f0,fs=6,cz=None):
        s.W,s.H=W,H; U=np.array([p[0] for p in pts],float); X=np.array([p[1] for p in pts],float); best=None
        for st in starts:
            d=X.mean(0)-np.array(st,float); y=np.arctan2(d[0],d[1]); p=np.arctan2(d[2],np.hypot(d[0],d[1]))
            for f in ([f0] if np.isscalar(f0) else f0):
                r=least_squares(lambda q:np.append((s.proj(X,q)-U).ravel(),0 if cz is None else (q[2]-cz)*20),[*st,y,p,0,f],loss='soft_l1',f_scale=fs,x_scale=[30,30,5,.3,.1,.05,500])
                if best is None or r.cost<best.cost: best=r
        s.q=best.x; s.cost=best.cost; print('cost %.1f'%best.cost,np.round(s.q,3)); print('resid',np.round(s.proj(X)-U,1).tolist())
    def R(s,y,p,r):
        f=np.array([np.cos(p)*np.sin(y),np.cos(p)*np.cos(y),np.sin(p)]); a=np.cross(f,[0,0,1]); a/=np.linalg.norm(a); u=np.cross(a,f); return a*np.cos(r)+u*np.sin(r),u*np.cos(r)-a*np.sin(r),f
    def proj(s,X,q=None):
        q=s.q if q is None else q; a,u,f=s.R(*q[3:6]); d=np.asarray(X,float)-q[:3]; z=d@f; return np.stack([s.W/2+q[6]*(d@a)/z,s.H/2-q[6]*(d@u)/z],-1)
    def ray(s,px,py): a,u,f=s.R(*s.q[3:6]); return f*s.q[6]+a*(px-s.W/2)-u*(py-s.H/2)
    def x(s,px,py,x): d=s.ray(px,py); t=(x-s.q[0])/d[0]; p=s.q[:3]+t*d; return round(float(p[1]),2),round(float(p[2]),2)
    def y(s,px,py,y): d=s.ray(px,py); t=(y-s.q[1])/d[1]; p=s.q[:3]+t*d; return round(float(p[0]),2),round(float(p[2]),2)
    def z(s,px,py,z): d=s.ray(px,py); t=(z-s.q[2])/d[2]; p=s.q[:3]+t*d; return round(float(p[0]),2),round(float(p[1]),2)
