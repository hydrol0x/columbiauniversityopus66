# post.py "SEC u vbase vtop [u2 width px]" ... : foot on the ground, height, thickness; and all pairs triangulated
import sys,json,itertools,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
W0='/home/user/columbiauniversityopus66/.claude/worktrees/agent-ad4dcfa6aab18a94c/'; P=json.load(open(W0+'poses_mine.json'))
G=np.load('/tmp/claude-0/s/948675706019/scratchpad/furnald/gnd.npy'); 
from scipy.spatial import cKDTree
KT=cKDTree(G[:,:2])
def gz(x,y): d,i=KT.query([x,y],k=8); return float(np.median(G[i,2]))
def ray(s,u,w):
    cam=P[str(s)]; f=v.focal(v.FOV); d=np.array([(u-320)/f,(w-180)/f]); q=d.copy()
    for _ in range(12): r2=(q**2).sum(); q=d/(1+v.K1*r2+v.K2*r2*r2)
    r=np.array([q[0],q[1],1])@v.basis(cam[3],cam[4],cam[6]); return np.array(cam[:3],float),r/np.linalg.norm(r)
def foot(s,u,w):
    p,d=ray(s,u,w); t=2.; 
    if d[2]>-.002: return None
    z=gz(*p[:2])
    for _ in range(30): t=(z-p[2])/d[2]; q=p+d*t; z=.5*z+.5*gz(*q[:2])
    return p+d*((z-p[2])/d[2])
def height(s,xy,u,vt,z0):
    p,d=ray(s,u,vt); h=np.hypot(xy[0]-p[0],xy[1]-p[1]); return p[2]+d[2]*h/np.hypot(d[0],d[1])-z0
def meet2(a,b):
    (p,d),(q,e)=ray(*a),ray(*b); d2,e2=d[:2]/np.hypot(*d[:2]),e[:2]/np.hypot(*e[:2]); A=np.stack([d2,-e2],1); t=np.linalg.solve(A,q[:2]-p[:2]); return p[:2]+d2*t[0],t,abs(np.cross(d2,e2))
def run(args):
    A=[list(map(float,a.split())) for a in args]
    for a in A:
        a[0]=int(a[0]); F=foot(a[0],a[1],a[2]) if a[2]>0 else None
        if F is not None:
            z=F[2]; f=v.focal(v.FOV); D=np.linalg.norm(F-np.array(P[str(a[0])][:3])); print(a[0],'foot',np.round(F,2),'dist %.1f'%D,'height %.2f'%height(a[0],F[:2],a[1],a[3],z) if len(a)>3 and a[3] else '')
    for a,b in itertools.combinations(A,2):
        try: xy,t,s=meet2((a[0],a[1],a[2] or a[3]),(b[0],b[1],b[2] or b[3]))
        except Exception: continue
        if s<.05 or t.min()<0: continue
        z=gz(*xy); print('  meet',a[0],b[0],np.round(xy,2),'z %.2f'%z,'d',np.round(t,1),'sin %.2f'%s,*['h%d %.2f'%(q[0],height(q[0],xy,q[1],q[3],z)) for q in (a,b) if len(q)>3 and q[3]])
if __name__=='__main__': run(sys.argv[1:])
