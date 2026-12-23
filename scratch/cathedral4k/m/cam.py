import numpy as np
from scipy.optimize import least_squares
class Cam:
    """pos, yaw(0=+X, ccw), pitch, roll, f px; principal point = middle"""
    def __init__(s,p,W,H): s.p=np.array(p,float); s.W=W; s.H=H
    def basis(s):
        yaw,pit,rol=s.p[3:6]; f=np.array([np.cos(yaw)*np.cos(pit),np.sin(yaw)*np.cos(pit),np.sin(pit)]); r=np.array([np.sin(yaw),-np.cos(yaw),0]); u=np.cross(r,f); c,q=np.cos(rol),np.sin(rol); return f,r*c+u*q,u*c-r*q
    def px(s,X):
        f,r,u=s.basis(); d=np.atleast_2d(X)-s.p[:3]; z=d@f; return np.stack([s.W/2+s.p[6]*(d@r)/z,s.H/2-s.p[6]*(d@u)/z],1)
    def ray(s,uv):
        f,r,u=s.basis(); uv=np.atleast_2d(uv); d=f+r*((uv[:,:1]-s.W/2)/s.p[6])-u*((uv[:,1:]-s.H/2)/s.p[6]); return d
    def onplane(s,uv,ax,val):
        d=s.ray(uv); t=(val-s.p[ax])/d[:,ax]; return s.p[:3]+d*t[:,None]
def solve(X,U,W,H,p0,free=(0,1,2,3,4,5,6),n=1):
    X=np.array(X,float);U=np.array(U,float);p0=np.array(p0,float);fr=list(free)
    def F(q): p=p0.copy(); p[fr]=q; return (Cam(p,W,H).px(X)-U).ravel()
    sc=np.array([1,1,1,.02,.02,.02,100.])[fr]; r=least_squares(F,p0[fr],x_scale=sc,loss='soft_l1',f_scale=6); p=p0.copy(); p[fr]=r.x; c=Cam(p,W,H); e=np.linalg.norm(c.px(X)-U,axis=1); return c,e
