import json,sys,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v, post as p
from scipy.optimize import least_squares
def solve(pts,cam0,eye=1.75):
    X=np.array([q[2:5] for q in pts],float); U=np.array([q[:2] for q in pts],float)
    def f(c):
        cam=[c[0],c[1],c[2],c[3],c[4],55.5,c[5]]; B=v.basis(cam[3],cam[4],cam[6]); q=(X-np.array(cam[:3]))@B.T; z=np.maximum(q[:,2],.1); xy=q[:,:2]/z[:,None]; r2=(xy**2).sum(1,keepdims=True); xy=xy*(1+v.K1*r2+v.K2*r2*r2); uv=xy*v.focal(55.5)+[320,180]
        return np.concatenate([((uv-U)/1.5).ravel(),[(c[2]-p.gz(c[0],c[1])-eye)/.25,(c[5])/2.]])
    r=least_squares(f,cam0,x_scale=[1,1,.3,2,2,2]); c=r.x; print(np.round(c,2),'res',np.round(r.fun*1.5,1)); return [c[0],c[1],c[2],c[3],c[4],55.5,c[5]]
