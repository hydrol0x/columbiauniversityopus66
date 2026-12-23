import sys,json,numpy as np
from scipy.optimize import least_squares
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a0317480ab8ea0e40/tools'); import video_match as v
v.W,v.H=4096,1856; XC,YC=-86.5,.4
def solve(P,uv,c0,k=True,ff=True):
    P=np.array(P,float)+[XC,YC,0]; uv=np.array(uv,float)
    def F(p):
        c=[*p[:3],p[3],p[4],p[6] if ff else c0[5],p[5]]; q,d=v.project(P,c); 
        f=v.focal(c[5]); n=(q-[v.W/2,v.H/2])/f; r2=(n**2).sum(1,keepdims=True); q=n*(1+p[7]*r2)*f+[v.W/2,v.H/2]
        return np.concatenate([(q-uv).ravel(),[p[7]*(300 if k else 1e6)]])
    r=least_squares(F,[c0[0],c0[1],c0[2],c0[3],c0[4],c0[6],c0[5],0],loss='soft_l1',f_scale=6,x_scale=[1,1,1,1,1,1,1,.01])
    p=r.x; c=[*map(float,p[:5]),float(p[6] if ff else c0[5]),float(p[5])]; e=F(p)[:-1].reshape(-1,2)
    return c,float(p[7]),e
