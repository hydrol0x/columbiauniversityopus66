# pose.py: camera from hand-picked 3D-2D pairs; px in 1.9x tiles
import sys; sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a00b9457db546b606/tools')
from video_match import *
import json
from scipy.optimize import least_squares
PF='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a00b9457db546b606/poses_mine.json'
def solve(sec,pts,g,zf=50.05,wz=30.,save=True,sc=1.9,lines=[]):
    P=np.array([p[:3] for p in pts],float); U=np.array([p[3:5] for p in pts],float)/sc; f=focal(55.5)
    def proj(c):
        B=basis(c[3],c[4],c[5]); q=(P-np.array(c[:3]))@np.array(B).T; return np.stack([W/2+f*q[:,0]/q[:,2],H/2+f*q[:,1]/q[:,2]],1)
    LN=[(x,y,np.array(q,float)/sc) for x,y,q in lines]
    def lr(c):      # vertical world line at x,y seen at pixel (u,v): sideways miss in px
        o=[]; B=np.array(basis(c[3],c[4],c[5]))
        for x,y,q in LN:
            for u,v in q:
                a=(np.array([x,y,40.])-np.array(c[:3]))@B.T; b=(np.array([x,y,100.])-np.array(c[:3]))@B.T
                pa=np.array([W/2+f*a[0]/a[2],H/2+f*a[1]/a[2]]); pb=np.array([W/2+f*b[0]/b[2],H/2+f*b[1]/b[2]]); d=(pb-pa)/np.linalg.norm(pb-pa); o.append(d[0]*(v-pa[1])-d[1]*(u-pa[0]))
        return np.array(o)
    def r(c): return np.concatenate([lr(c),(proj(c)-U).ravel(),[(c[2]-zf)*wz*.3,c[5]*1.]])
    s=least_squares(r,np.array(list(g)+[0.] if len(g)==5 else g,float),loss='soft_l1',f_scale=4); c=s.x; e=np.linalg.norm(proj(c)-U,axis=1)
    print(sec,np.round(c,2),'err',np.round(e,1),'lines',np.round(lr(c),1))
    if save: K=json.load(open(PF)); K[str(sec)]=[*[round(float(x),3) for x in c[:5]],55.5,round(float(c[5]),3)]; json.dump(K,open(PF,'w'),indent=0)
    return c
