import sys; sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a00b9457db546b606/tools')
from video_match import *
from scipy.optimize import least_squares
import json,os
PF='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a00b9457db546b606/poses_mine.json'
def pnp(picks,cam,free=(0,1,2,3,4,6),verbose=True,save=None,rollw=2.,loss='soft_l1'):
    """picks: (X,Y,Z|name|None,u,v[,w]); a coordinate given as a string is a shared unknown (start value after '=')"""
    names={}; cam=list(cam)+[0]*(7-len(cam))
    def reg(z):
        if isinstance(z,str): n,_,s=z.partition('='); names.setdefault(n,float(s) if s else 50.); return n
        return z
    P=[]
    for i,p in enumerate(picks):
        X,Y,Z=[reg(q) for q in p[:3]] if p[2] is not None else (reg(p[0]),reg(p[1]),reg('_%d=%g'%(i,52)))
        P.append((X,Y,Z,p[3],p[4],p[5] if len(p)>5 else 1.))
    ns=list(names); x0=[cam[i] for i in free]+[names[n] for n in ns]
    def unpack(x): c=cam[:]; [c.__setitem__(i,x[k]) for k,i in enumerate(free)]; return c,dict(zip(ns,x[len(free):]))
    def res(x):
        c,N=unpack(x); g=lambda q: N[q] if isinstance(q,str) else q
        A=np.array([[g(a),g(b),g(d)] for a,b,d,*_ in P]); uv,z=project(A,c); r=(uv-np.array([[p[3],p[4]] for p in P]))*np.array([[p[5]] for p in P]); r[z<.3]=300
        return np.concatenate([r.ravel(),[c[6]*rollw]])
    s=least_squares(res,x0,loss=loss,f_scale=2.,x_scale=[1,1,1,.3,.3,.1][:len(free)]+[1]*len(ns)); c,N=unpack(s.x)
    if verbose:
        print('cam',np.round(c,2),{k:round(v,2) for k,v in N.items() if k[0]!='_'}); r=res(s.x)[:-1].reshape(-1,2)
        for p,q in zip(P,r): print('  ',p[:3],(p[3],p[4]),np.round(q,1))
    if save: K=json.load(open(PF)); K[str(save)]=[round(float(v),3) for v in c]; json.dump(K,open(PF,'w'),indent=0)
    return c,N
