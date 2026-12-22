"""camera from picked points. fit(view, fov or None, start, points[(px,(x,y,z))], lines[((px1),(px2),P1,P2)]) world coords"""
import sys,os,numpy as np,json; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v; F.size(3840,2160)
from scipy.optimize import least_squares
PF=S+'chapel4k/poses.json'
def poses(): return json.load(open(PF)) if os.path.exists(PF) else {}
def cam(q):
    P=poses()
    if q in P: return P[q]
    f,s=q.split(':'); return F.poses(f)[str(int(s)//2*2)]
def raw(q,frame_px): return frame_px
def fit(view,start,pts,lines=[],fov=None,save=True,zprior=None,verbose=True):
    start=list(start); 
    def C(p): return [p[0],p[1],p[2],p[3],p[4],fov if fov else p[6],p[5]]
    def res(p):
        c=C(p); r=[]
        if pts: X=np.array([q[1] for q in pts],float); uv,d=v.project(X,c); r=list((uv-np.array([q[0] for q in pts])).ravel())
        for (a,b,P,Q) in lines:
            uv,d=v.project(np.array([P,Q],float),c); t=uv[1]-uv[0]; n=np.array([-t[1],t[0]])/np.linalg.norm(t)
            for q in (a,b): r.append((np.array(q)-uv[0])@n)
        if zprior: r.append((p[2]-zprior)*30)
        return r
    x0=[start[0],start[1],start[2],start[3],start[4],start[6]]+([] if fov else [start[5]])
    s=least_squares(res,x0,x_scale=[1,1,1,1,1,1]+([] if fov else [2]),loss='soft_l1',f_scale=4)
    c=C(s.x); r=np.array(res(s.x)); 
    if verbose: print(view,np.round(c,3),'rms',round(float(np.sqrt((r**2).mean())),2)); print(np.round(r,1))
    if save: P=poses(); P[view]=[float(q) for q in c]; json.dump(P,open(PF,'w'))
    return c
def ray(q,px):
    c=cam(q); o=np.array(c[:3]); p=v.unproject(np.array([px],float),np.array([1.]),c)[0]; d=p-o; return o,d/np.linalg.norm(d)
def meet(*obs):
    A=np.zeros((3,3)); b=np.zeros(3); R=[]
    for q,px in obs: o,d=ray(q,px); M=np.eye(3)-np.outer(d,d); A+=M; b+=M@o; R.append((o,d))
    p=np.linalg.solve(A,b); return p,[float(np.linalg.norm(np.cross(p-o,d))) for o,d in R]
def on(q,px,axis,val): o,d=ray(q,px); return o+d*((val-o[axis])/d[axis])
def west(u,z,d=0): return (65.65+d,8.80-u,z)
