# resection of extra frames from known points; picks: (X,Y,Z,u,v) nan to ignore
import sys,json,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
from scipy.optimize import least_squares
nan=float('nan')
def resect(pk,c0,ground=None,wz=6.,free=None):
    X=np.array([p[:3] for p in pk],float); uv=np.array([p[3:5] for p in pk],float)
    def f(c,full=False):
        p,z=v.project(X,[c[0],c[1],c[2],c[3],c[4],v.FOV,c[5]],v.K1); e=np.nan_to_num(p-uv); e[z<.3]=80
        if full: return e
        r=e.ravel(); 
        if ground is not None: r=np.append(r,(c[2]-ground-1.55)*wz)
        return np.append(r,c[5]*.5)
    s=least_squares(f,c0,loss='soft_l1',x_scale=[1,1,1,2,2,2]); e=f(s.x,True); return s.x,np.sqrt((e**2).mean()),e
def proj(c,P): return v.project(np.atleast_2d(np.array(P,float)),[c[0],c[1],c[2],c[3],c[4],v.FOV,c[5]],v.K1)[0]
