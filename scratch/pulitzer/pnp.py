import numpy as np,math,json,sys
from scipy.optimize import least_squares
from cmp import basis
F=180/math.tan(math.radians(55.5)/2)
def proj(c,p,fov=55.5):
    f=180/math.tan(math.radians(fov)/2); q=basis(c[3],c[4],c[5])@(np.asarray(p,float)-c[:3]); return np.array([320+f*q[0]/q[2],180+f*q[1]/q[2]])
def solve(pts,c0,un=None,fov=55.5,pri=.0,show=True,free_fov=False):
    # pts: (name,(u,v) with None for unknown coordinate,[X,Y,Z] with numbers or lambdas of dict)
    un=un or {}; k=list(un)
    def split(x): return x[:6],dict(zip(k,x[6:6+len(k)])),(x[-1] if free_fov else fov)
    def res(x,full=False):
        c,U,fv=split(x); r=[]
        for n,uv,P in pts:
            q=proj(c,[g(U) if callable(g) else g for g in P],fv); r+= [(q[i]-uv[i]) if uv[i] is not None else 0 for i in (0,1)]
        if full: return r
        return r+[pri*(x[6+i]-un[a]) for i,a in enumerate(k)]
    s=least_squares(res,list(c0)+[un[a] for a in k]+([fov] if free_fov else []),loss='soft_l1',f_scale=1.5,x_scale=[1,1,.3,2,2,1]+[.1]*len(k)+([1] if free_fov else [])); r=np.array(res(s.x,True)).reshape(-1,2)
    if show:
        for (n,_,_),e in zip(pts,r): print('  %-16s %5.1f %5.1f'%(n,*e))
        print('rms %.2f'%math.sqrt((r**2).mean()),'cam',[round(float(v),2) for v in s.x[:6]],{a:round(float(s.x[6+i]),3) for i,a in enumerate(k)},'fov',round(split(s.x)[2],1))
    return s.x
