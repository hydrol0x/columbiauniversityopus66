# measuring with solved cameras: rays through film pixels (3840x2160, undistorted) met with planes, and triangulation
import sys,os,json,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); os.environ.setdefault('POSES',S+'poses_pool.json')
os.chdir(os.environ.get('WT','/home/user/columbiauniversityopus66/.claude/worktrees/agent-a37f5a99f6052d3f0'))
sys.argv=[sys.argv[0]]; import film as F; v=F.v
OV={}
def cam(q):
    if q in OV: return OV[q]
    f,s=(q.split(':') if isinstance(q,str) and ':' in q else ('tour',str(q))); F.lens(f); F.size(3840,2160); return F.cam(f,str(s))
def setl(q): f=(q.split(':')[0] if isinstance(q,str) and ':' in q else 'tour'); F.lens(f); F.size(3840,2160)
def ray(q,u,w):
    c=cam(q); setl(q); f=v.focal(c[5]); d=np.array([(u-1920)/f,(w-1080)/f,1.])@v.basis(c[3],c[4],c[6]); return np.array(c[:3],float),d/np.linalg.norm(d)
def X(q,x,*p):   # plane x = const -> y,z
    r=[]
    for u,w in p: o,d=ray(q,u,w); t=(x-o[0])/d[0]; r.append((o+t*d)[1:])
    return np.array(r).round(2)
def Y(q,y,*p):
    r=[]
    for u,w in p: o,d=ray(q,u,w); t=(y-o[1])/d[1]; r.append((o+t*d)[[0,2]])
    return np.array(r).round(2)
def Z(q,z,*p):
    r=[]
    for u,w in p: o,d=ray(q,u,w); t=(z-o[2])/d[2]; r.append((o+t*d)[:2])
    return np.array(r).round(2)
def meet(*obs):
    A=np.zeros((3,3)); b=np.zeros(3); R=[ray(*o) for o in obs]
    for o,d in R: P=np.eye(3)-np.outer(d,d); A+=P; b+=P@o
    x=np.linalg.solve(A,b); return x.round(3),[round(float(np.linalg.norm((np.eye(3)-np.outer(d,d))@(x-o))),3) for o,d in R]
def proj(q,P): c=cam(q); setl(q); uv,d=v.project(np.array(P,float).reshape(-1,3),c); return uv.round(0),d.round(2)
def refit(q,pts,fov=False,w=None):    # pts: [(X,Y,Z),(u,v)] ; least squares on pose
    from scipy.optimize import least_squares
    c0=np.array(cam(q),float); setl(q); P=np.array([p[0] for p in pts],float); U=np.array([p[1] for p in pts],float)
    def res(a):
        c=c0.copy(); c[:5]=a[:5]; c[6]=a[5]; uv,d=v.project(P,list(c)); return ((uv-U)/4).ravel()
    s=least_squares(res,[*c0[:5],c0[6]],loss='soft_l1',x_scale=[1,1,1,.02 if abs(c0[3])<7 else 1,.02 if abs(c0[3])<7 else 1,.02 if abs(c0[3])<7 else 1]); c=c0.copy(); c[:5]=s.x[:5]; c[6]=s.x[5]; OV[q]=list(map(float,c)); uv,_=v.project(P,OV[q]); print(q,'moved',(c[:3]-c0[:3]).round(2),'angles',(c[3:]-c0[3:]).round(3),'err px',np.linalg.norm(uv-U,axis=1).round(0)); return OV[q]
def see(P,films=('drone1','drone2','feb21','kid'),n=12,m=.03):
    P=np.array(P,float); out=[]
    for f in films:
        for s,c in F.poses(f).items():
            q=f+':'+s; uv,d=proj(q,P); u,w=uv[0]
            if d[0]>0 and 3840*m<u<3840*(1-m) and 2160*m<w<2160*(1-m): r=np.linalg.norm(P-np.array(c[:3])); out.append((round(v.focal(c[5])/r,1),q,round(float(r)),int(u),int(w),[round(x) for x in c[:5]]))
    out.sort(key=lambda t:-t[0]); [print(*o) for o in out[:n]]
