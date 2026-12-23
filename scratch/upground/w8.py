import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/upground')
from df import *
from scipy.optimize import least_squares
s=1920/1624
def C(cx,cy,w,x0,y0): h=w*.5625; return lambda x,y:(cx-w/2+(x-x0)*s*w/960,cy-h/2+(y-y0)*s*w/960)
Sx,Sy=(-57.27,-5.06),(-57.27,-3.61); N1,N2=(-57.27,4.29),(-57.27,5.74)
# refit feb21 cameras with known stairs' blocks: full rays from df, adjusted by rigid yaw/pitch/pos
def P(c,X):
    B=np.array(v.basis(c[3],c[4],c[5])); q=(np.array(X,float)-c[:3])@B.T; x=q[...,0]/q[...,2]; y=q[...,1]/q[...,2]; r=x*x+y*y; F=v.focal(FV); k=1+v.K1*r+v.K2*r*r; return np.stack([1920+F*x*k,1080+F*y*k],-1)
def fit(f,t,K,sg=(3,3,.3,8,4,.5)):
    global FV
    c,_=dray(f,t,0,0); FV=c[5]; c0=np.array([*c[:5],c[6]]); X=np.array([k[0] for k in K]); U=np.array([k[1] for k in K],float)
    r=least_squares(lambda d:np.concatenate([((P(c0+d,X)-U)/4).ravel(),d/np.array(sg)]),np.zeros(6),loss='soft_l1'); print(f,t,'d',r.x.round(2),'res',(P(c0+r.x,X)-U).round(0).tolist()); return c0+r.x
def ray(f,t,c,U,V):
    from types import SimpleNamespace
    dray(f,t,0,0); cc=cam(f,t); F=v.focal(cc[5]); p=np.array([(U-1920)/F,(V-1080)/F]); q=p.copy()
    for _ in range(20): r2=(q**2).sum(); q=p/(1+v.K1*r2+v.K2*r2*r2)
    d=np.array([q[0],q[1],1])@v.basis(c[3],c[4],c[5]); return c[:3],d/np.linalg.norm(d)
def tri(R):
    A=np.zeros((3,3)); b=np.zeros(3)
    for o,d in R: M=np.eye(3)-np.outer(d,d); A+=M; b+=M@o
    x=np.linalg.solve(A,b); return x.round(2),[round(float(np.linalg.norm((np.eye(3)-np.outer(d,d))@(x-o))),2) for o,d in R]
