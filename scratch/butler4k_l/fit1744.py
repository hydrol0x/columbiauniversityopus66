from up import *
from scipy.optimize import least_squares
F.lens('tour'); F.size(3840,2160); Y=-210.96
W=np.array([[30.88,Y,60.3],[38.12,Y,60.3],[30.88,Y,57.15],[30.88,Y,56.37],[38.12,Y,57.15],[38.12,Y,56.37]]); uv=np.array([[1006,856],[804,1033],[933.6,1051],[915.5,1098],[728.6,1217],[708,1265]],float)
c0=np.array(F.cam('tour','1744'),float); q0=np.r_[c0[:5],c0[6]]
def proj(q,P): return v.project(P,[*q[:5],55.5,q[5]])[0]
def res(q): return np.r_[(proj(q,W)-uv).ravel(), (q[1]+204)/.6*2,(q[2]-42.85)/.15*2]
s=least_squares(res,q0,x_scale=[1,1,.2,2,2,1]); q=s.x; print('cam',np.round(q,3),'rms',np.sqrt(np.mean(res(q)[:12]**2)),np.round(res(q)[:12],1)); np.save('q1744.npy',q)
def cor(u,w): f=lambda a: proj(q,np.array([[39.5+a[0],-210.9+a[0],a[1]]]))[0]-[u,w]; r=least_squares(f,[.3,61.8]); return np.round(r.x,3),round(r.cost,3)
X=lambda a,b:(720+a/2.2,640+b/2.2)
for n,a in [('wall corner frieze top',(118,858)),('drip corner',(45,822)),('corona top',(42,765)),('cyma tip',(22,740))]: print(n,cor(*X(*a)))
# edges along the front wall: at world x = 34.5
def on_line(P,Q):   # edge line in the film through two pixels; for given projection p give z at x=34.5
    out=[]
    for p in (0,.1,.2,.3,.4,.5,.7,.9):
        f=lambda z: (lambda m: np.cross(np.r_[Q-P,0],np.r_[m-P,0])[2]/np.linalg.norm(Q-P))(proj(q,np.array([[34.5,-210.9+p,z[0]]]))[0]); r=least_squares(f,[61.8]); out.append((p,round(r.x[0],2)))
    return out
A=lambda *t: np.array(X(*t))
for n,a,b in [('brick top',(185,865),(630,475)),('frieze top/bed foot',(120,858),(690,330)),('drip',(45,822),(760,180)),('corona top',(42,765),(740,130)),('sky line',(22,740),(755,25))]: print(n,on_line(A(*a),A(*b)))
