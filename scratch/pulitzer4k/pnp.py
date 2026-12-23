ZC=41.5; WZ=60
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film,numpy as np
from scipy.optimize import least_squares
def solve(q,pts,extra=None,x0=None,loss='soft_l1'):
    f,s=film.view(q); film.size(3840,2160); c=np.array(x0 if x0 else film.cam(f,s),float); fov=c[5]; e0=list(extra or [])
    def full(p): return [p[0],p[1],p[2],p[3],p[4],fov,p[5]]
    def res(p):
        X=np.array([(a[0](p[6:]) if callable(a[0]) else a[0]) for a in pts],float); uv,d=film.v.project(X,full(p)); uv=np.asarray(uv)
        r=[]
        for (a,u,v),t in zip(pts,uv):
            if u is not None: r.append(t[0]-u)
            if v is not None: r.append(t[1]-v)
        r.append((p[2]-ZC)*WZ); r.append(p[5]*8); return np.array(r)
    p0=np.r_[c[:5],c[6],e0]; sol=least_squares(res,p0,loss=loss,f_scale=4,x_scale=np.r_[1,1,1,20,20,20,[1]*len(e0)]); r=res(sol.x); print(q,'rms',np.sqrt((r**2).mean()).round(2),'cam',[round(float(t),3) for t in full(sol.x)],'was',c.round(3).tolist(),'extra',sol.x[6:].round(3)); print(r.round(1)); return full(sol.x)
