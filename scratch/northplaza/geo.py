import sys,json,os,numpy as np; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
PF='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a5a7fd7eae456067e/poses_mine.json'
P=json.load(open(PF))
def ray(cam,u,w):   # raw (distorted) 640x360 pixel -> direction
    if not hasattr(cam,'__len__') or isinstance(cam,str): cam=P[str(cam)]
    f=v.focal(v.FOV); d=np.array([(u-320)/f,(w-180)/f]); q=d.copy()
    for _ in range(12): r2=(q**2).sum(); q=d/(1+v.K1*r2+v.K2*r2*r2)
    r=np.array([q[0],q[1],1])@v.basis(cam[3],cam[4],cam[6]); return np.array(cam[:3]),r/np.linalg.norm(r)
def ground(cam,u,w,z): p,d=ray(cam,u,w); return np.round(p+d*(z-p[2])/d[2],2)
def onx(cam,u,w,x): p,d=ray(cam,u,w); return np.round(p+d*(x-p[0])/d[0],2)
def ony(cam,u,w,y): p,d=ray(cam,u,w); return np.round(p+d*(y-p[1])/d[1],2)
def proj(cam,X):
    if isinstance(cam,(str,int)): cam=P[str(cam)]
    uv,z=v.project(np.atleast_2d(np.array(X,float)),cam,v.K1); return np.round(uv,1),np.round(z,1)
def fit(pts,uv,cam0,prior=None,free=(0,1,2,3,4,6)):   # least squares pose from 3D-2D pairs, raw pixels
    from scipy.optimize import least_squares
    pts=np.array(pts,float); uv=np.array(uv,float); c0=np.array(cam0,float)
    def F(x):
        c=c0.copy(); c[list(free)]=x; q,z=v.project(pts,c,v.K1); r=(q-uv).ravel(); r[np.repeat(z<.3,2)]=200
        return np.r_[r,(c[6])*.3,(c[2]-c0[2])*2]
    s=least_squares(F,c0[list(free)],loss='soft_l1',f_scale=2.); c=c0.copy(); c[list(free)]=s.x; q,z=v.project(pts,c,v.K1); return c,np.round(q-uv,1)
def fitw(P3,cam0,free=(0,1,2,3,4,6),zp=2.):   # P3: (X,(u,v or None),weight)
    from scipy.optimize import least_squares
    pts=np.array([p[0] for p in P3],float); uv=np.array([[a if a is not None else np.nan for a in p[1]] for p in P3],float); W=np.array([p[2] if len(p)>2 else 1. for p in P3]); c0=np.array(cam0,float)
    def F(x):
        c=c0.copy(); c[list(free)]=x; q,z=v.project(pts,c,v.K1); r=(q-uv)*W[:,None]; r[z<.3]=200; r=np.nan_to_num(r,nan=0.).ravel(); return np.r_[r,(c[6])*.3,(c[2]-c0[2])*zp]
    s=least_squares(F,c0[list(free)],loss='soft_l1',f_scale=2.); c=c0.copy(); c[list(free)]=s.x; q,z=v.project(pts,c,v.K1); return c,np.round(q-uv,1)
