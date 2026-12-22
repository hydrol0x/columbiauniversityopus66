import json,sys,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
P=json.load(open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a19da075aea6dd496/poses_mine.json'))
def proj(s,X): p,z=v.project(np.atleast_2d(np.array(X,float)),P[str(s)],v.K1); return p
def ray(s,u,w):
    c=P[str(s)]; B=v.basis(c[3],c[4],c[6])
    # invert distortion numerically
    from scipy.optimize import least_squares
    f=lambda q: proj(s,[np.array(c[:3])+ (B[2]+q[0]*B[0]+q[1]*B[1])*10])[0]-[u,w]
    q=least_squares(f,[0,0]).x; return np.array(c[:3]),(B[2]+q[0]*B[0]+q[1]*B[1])
def on(s,u,w,ax,val): o,d=ray(s,u,w); t=(val-o[ax])/d[ax]; return np.round(o+d*t,2)
def onu(s,u,w,ax,val):   # pixel of the undistorted frame
    from scipy.optimize import least_squares
    c=P[str(s)]; B=v.basis(c[3],c[4],c[6]); o=np.array(c[:3]); f=lambda q: v.project(np.atleast_2d(o+(B[2]+q[0]*B[0]+q[1]*B[1])*10),c,0)[0][0]-[u,w]
    q=least_squares(f,[0,0]).x; d=B[2]+q[0]*B[0]+q[1]*B[1]; t=(val-o[ax])/d[ax]; return np.round(o+d*t,2)
