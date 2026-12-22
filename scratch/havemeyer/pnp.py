import sys,json,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/lewisohn'); import cam
from scipy.optimize import least_squares
P='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a148f8dad9e26a8b2/poses_mine.json'
F0=360/2/np.tan(np.radians(55.5)/2)
def und(uv):
    uv=np.array(uv,float); q=(uv-[320,180])/F0; p=q.copy()
    for _ in range(12): r2=(p**2).sum(-1,keepdims=True); p=q/(1-.08*r2+.01*r2*r2)
    return p*F0+[320,180]
def fit(sec,pts,c0,save=True,free=(0,1,2,3,4,6),prior={6:(0,3.)}):
    X=np.array([p[:3] for p in pts],float); raw=np.array([p[3:5] for p in pts],float); m=np.isnan(raw); r2=np.where(m,np.nanmean(raw,0),raw); uv=und(r2)
    # nan coordinates: use iteration on projected other coordinate
    d=np.array(c0,float)
    for it in range(4):
        u2=und(r2); u2=np.where(m,np.nan,u2); d,r=cam.solve(X,u2,d,free=free,prior=prior)
        pr=cam.project(X,d); q=(pr-[320,180])/F0; rr=(q**2).sum(-1,keepdims=True); back=q*(1-.08*rr+.01*rr*rr)*F0+[320,180]; r2=np.where(m,back,raw)
    print(sec,np.round(d,3)); print(np.round(r,1).tolist())
    if save: j=json.load(open(P)); j[str(sec)]=[float(x) for x in d]; json.dump(j,open(P,'w'))
    return d
X1=-54.74;Y0=73.95
