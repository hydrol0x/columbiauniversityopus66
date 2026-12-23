import numpy as np,json,sys
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F; v=F.v
from scipy.optimize import least_squares
def solve(P,uv,c0,W,H,fix=None,w=None):
    F.size(W,H); P=np.array(P,float); uv=np.array(uv,float); w=np.ones(len(P)) if w is None else np.array(w,float)
    def res(c):
        q,z=v.project(P,c); r=(q-uv)*w[:,None]; r[z<.3]=500; return r.ravel()
    best=None
    for dy in (-6,0,6):
        for df in (-8,0,8):
            c=np.array(c0,float); c[3]+=dy; c[5]+=df
            s=least_squares(res,c,loss='soft_l1',f_scale=4,x_scale=[10,10,5,5,5,5,2],max_nfev=400)
            if best is None or s.cost<best.cost: best=s
    r=res(best.x).reshape(-1,2); return best.x,np.hypot(*r.T)
