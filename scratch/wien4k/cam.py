import sys,json,os,numpy as np,cv2
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F; v=F.v; v.W,v.H=3840,2160
from scipy.optimize import least_squares
PF='/tmp/claude-0/s/948675706019/scratchpad/wien4k/poses.json'
def load(): return json.load(open(PF)) if os.path.exists(PF) else {}
def solve(name,pts,x0,fov=None,k=1.4907,loss='soft_l1',save=True,verbose=1):
    """pts: list of ((X,Y,Z),(u,v)) with u,v display pixels * k"""
    P=np.array([p for p,_ in pts],float); U=np.array([q for _,q in pts],float)*k
    def cam(x): return [x[0],x[1],x[2],x[3],x[4],fov if fov else x[6],x[5]]
    def f(x): uv,z=v.project(P,cam(x)); r=(uv-U); r[z<.5]=4000; return r.ravel()
    x0=list(x0); x0=x0[:3]+x0[3:5]+[x0[5] if len(x0)>5 else 0]+([] if fov else [x0[6] if len(x0)>6 else 45])
    best=None
    for dy in (0,-15,15,-30,30):
        x=list(x0); x[3]+=dy; r=least_squares(f,x,loss=loss,f_scale=8,x_scale=[1,1,1,.5,.5,.5]+([] if fov else [.5]))
        if best is None or r.cost<best.cost: best=r
    c=cam(best.x); e=f(best.x).reshape(-1,2)
    if verbose:
        print(name,np.round(c,3).tolist(),'rms px',round(float(np.sqrt((e**2).mean())),1))
        for (p,q),d in zip(pts,e): print('   ',p,'err',np.round(d,1))
    if save: D=load(); D[name]=[float(t) for t in c]; json.dump(D,open(PF,'w'))
    return c
def ray(name,u,w,k=1.4907): c=load()[name]; d=np.array([(u*k-1920)/v.focal(c[5]),(w*k-1080)/v.focal(c[5]),1])@v.basis(c[3],c[4],c[6]); return np.array(c[:3]),d/np.linalg.norm(d)
def on(name,u,w,ax,val,k=1.4907): p,d=ray(name,u,w,k); i='xyz'.index(ax); return np.round(p+d*(val-p[i])/d[i],2)
def px(name,X,k=1.4907): uv,_=v.project(np.array([X],float),load()[name]); return np.round(uv[0]/k,1)
def meet(*a,k=1.4907):
    A=np.zeros((3,3)); b=np.zeros(3); R=[ray(n,u,w,k) for n,u,w in a]
    for p,d in R: Q=np.eye(3)-np.outer(d,d); A+=Q; b+=Q@p
    X=np.linalg.solve(A,b); return np.round(X,2),[round(float(np.linalg.norm(np.cross(X-p,d))),3) for p,d in R]
