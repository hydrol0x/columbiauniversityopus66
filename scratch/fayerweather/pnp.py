# solve video cameras on the measured building: points = (pixel in 640x360, 3D)
import sys,json,numpy as np; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
from scipy.optimize import least_squares
G=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/fayerweather/bun.json'))['g']; ZF=47.22; xW,xC,xE,yS,yN=100.65,100.09,117.78,17.17,63.46; YC=40.36
def solve(sec,pts,free=6,prior=None,out=None):
    P=json.load(open('poses.json')); c0=np.array(P[str(sec)] if prior is None else prior,float); X=np.array([p[2:5] for p in pts],float); uv=np.array([p[:2] for p in pts],float)
    def full(p): return [p[0],p[1],p[2],p[3],p[4],55.5,p[5]]
    p0=np.r_[c0[:5],c0[6]]; r=least_squares(lambda p:np.r_[(v.project(X,full(p),v.K1)[0]-uv).ravel(),(p[2]-c0[2])/.3],p0,loss='soft_l1',f_scale=2.,x_scale=[1,1,1,1,1,1]); q=v.project(X,full(r.x),v.K1)[0]-uv
    print(sec,np.round(full(r.x),2).tolist(),'was',np.round(c0,2).tolist()); print(q.round(1).tolist()); return full(r.x)
