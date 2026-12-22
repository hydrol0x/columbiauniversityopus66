import sys,os,json,glob,subprocess,cv2,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a96b0cb63142c1c03'; B='/tmp/claude-0/s/948675706019/scratchpad/trees'; F=v.focal(v.FOV); FPS=30000/1001; VID='/mnt/user-data/uploads/628b29af-b16c-4952-9b55-f7d5546a920e/columbiatour.mp4'
POOL=json.load(open(W+'/poses_mine.json')); PS={}
for s,c in POOL.items(): PS[float(s)]=(np.array(c[:3]),v.basis(c[3],c[4],c[6]),'pool')
USE=json.load(open(B+'/use.json')) if os.path.exists(B+'/use.json') else {}      # stretch -> [[from, to], ...] where the tracked path is trusted
for n,r in USE.items():
    z=np.load(f'{B}/sfm_{n}.npz')
    for i,t in enumerate(z['t']):
        s=round((t-.974)*2)/2
        if any(a<=s<=b for a,b in r): PS[s]=(z['C'][i],z['R'][i],n)
def frame(s):
    """raw film frame at second s (halves allowed)"""
    f=B+'/fr/%06.1f.png'%s
    if not os.path.exists(f):
        os.makedirs(B+'/fr',exist_ok=True); s0=int(s)//2*2; k=int(round((s0+.974)*FPS))+int(round((s-s0)*2))*15; cap=cv2.VideoCapture(VID); cap.set(cv2.CAP_PROP_POS_FRAMES,k); ok,im=cap.read(); cv2.imwrite(f,im)
    return cv2.imread(f)
def und(p):
    d=(np.asarray(p,float)-[320,180])/F; q=d.copy()
    for _ in range(15): r2=(q**2).sum(-1,keepdims=True); q=d/(1+v.K1*r2+v.K2*r2*r2)
    return q
def proj(s,P):
    """world points -> raw pixels, depth"""
    C,R,_=PS[float(s)]; q=(np.asarray(P,float)-C)@R.T; z=q[:,2]; xy=q[:,:2]/np.maximum(z,1e-3)[:,None]; far=(xy**2).sum(1)>2.2; r2=(xy**2).sum(1,keepdims=True); p=xy*(1+v.K1*r2+v.K2*r2*r2)*F+[320,180]; p[far]=-9999; return p,z
def ray(s,u,w): C,R,_=PS[float(s)]; q=und([u,w]); d=np.r_[q,1]@R; return C,d/np.linalg.norm(d)
_g=None
def gz(x,y):
    global _g
    if _g is None:
        from scipy.spatial import cKDTree; P=np.load('/tmp/claude-0/s/948675706019/scratchpad/furnald/gnd.npy'); _g=(cKDTree(P[:,:2]),P[:,2])
    d,i=_g[0].query([x,y],k=6); w=1/(d+.2)**2; return float((_g[1][i]*w).sum()/w.sum())
def foot(s,u,w,dz=0.):
    p,d=ray(s,u,w); z=gz(*p[:2])+dz
    for _ in range(12): t=(z-p[2])/d[2]; q=p+d*t; z=gz(*q[:2])+dz
    return q,t
def meet(*obs):
    A=np.zeros((3,3)); b=np.zeros(3); D=[]
    for o in obs: p,d=ray(*o); M=np.eye(3)-np.outer(d,d); A+=M; b+=M@p; D.append((p,d))
    x=np.linalg.solve(A,b); return x,[float(np.linalg.norm(np.cross(x-p,d))) for p,d in D]
def grid(s,box=None,k=3,step=20,pts=None):
    im=frame(s); x0,y0,x1,y1=box or (0,0,640,360); o=cv2.resize(im[y0:y1,x0:x1],None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
    for u in range((x0+step-1)//step*step,x1,step): cv2.line(o,((u-x0)*k,0),((u-x0)*k,o.shape[0]),(0,255,255) if u%100==0 else (0,160,160),1); cv2.putText(o,str(u),((u-x0)*k+2,11),0,.42,(0,0,255),1)
    for w in range((y0+step-1)//step*step,y1,step): cv2.line(o,(0,(w-y0)*k),(o.shape[1],(w-y0)*k),(0,255,255) if w%100==0 else (0,160,160),1); cv2.putText(o,str(w),(2,(w-y0)*k-2),0,.42,(0,0,255),1)
    cv2.putText(o,'%g'%s,(6,34),0,.8,(255,0,255),2); return o
def skel(x0,y0,x1,y1,feat=W+'/assets/world/features.json'):
    out=subprocess.run([B+'/bin/sk',feat]+[str(q) for q in (x0,y0,x1,y1)],capture_output=True,text=True,cwd=W).stdout.split('\n'); T=[]
    for l in out:
        if l.startswith('T'): q=l.split(); T.append(dict(k=int(q[1]),x=float(q[2]),y=float(q[3]),dbh=float(q[5]),name=q[6],s=[]))
        elif l.startswith('S'): q=l.split(); T[-1]['s'].append((int(q[1]),np.array(q[2:],float).reshape(-1,4)))
    return T
COL={0:(0,0,255),1:(0,160,255),2:(255,200,0)}
def draw(s,trees,o,box=None,k=3,lev=1):
    x0,y0,_,_=box or (0,0,640,360)
    for t in trees:
        zg=gz(t['x'],t['y'])
        for l,P in t['s']:
            if l>lev: continue
            Q=P[:,:3].copy(); Q[:,2]+=zg; p,z=proj(s,Q)
            for i in range(len(p)-1):
                if z[i]>.4 and z[i+1]>.4 and p[i,0]>-900 and p[i+1,0]>-900: cv2.line(o,tuple(int(q) for q in (p[i]-[x0,y0])*k),tuple(int(q) for q in (p[i+1]-[x0,y0])*k),COL[l],max(1,int(P[i,3]*2*F/z[i]*k*.35)) if l==0 else 2)
        p,z=proj(s,np.array([[t['x'],t['y'],zg]]))
        if z[0]>.4: cv2.putText(o,'%d'%t['k'],tuple(int(q) for q in (p[0]-[x0,y0])*k),0,.5,(255,0,255),1)
    return o

KFIX=B+'/kfix.json'      # poses corrected by hand (kerb lines)
if os.path.exists(KFIX):
    for q,(c,r) in json.load(open(KFIX)).items(): PS[float(q)]=(np.array(c),np.array(r),'fix')
def plan(*obs):
    """(s,u,v) of the same trunk in several frames -> x, y by crossing the rays in plan; residuals in metres"""
    A=np.zeros((2,2)); b=np.zeros(2); D=[]
    for o in obs: p,d=ray(*o); e=d[:2]/np.linalg.norm(d[:2]); M=np.eye(2)-np.outer(e,e); A+=M; b+=M@p[:2]; D.append((p[:2],e))
    x=np.linalg.solve(A,b); return x,[round(float(e[0]*(x-p)[1]-e[1]*(x-p)[0]),2) for p,e in D],[round(float(e@(x-p)),1) for p,e in D]
def local(s,x,y,u,v,hor,az,h=1.65,roll=0.):
    """pose of an unsolved frame from one trunk: its foot (u,v), the eye level (row hor, at the picture's middle), the compass direction az (degrees) from camera to trunk"""
    p=math.asin(0) if False else math.atan((hor-180)/F); yaw=az
    for _ in range(30):
        R=v_basis(yaw,math.degrees(p),roll); d=np.r_[und([u,v]),1]@R; yaw+=az-math.degrees(math.atan2(d[1],d[0]))
    R=v_basis(yaw,math.degrees(p),roll); d=np.r_[und([u,v]),1]@R; zf=gz(x,y); t=h/-d[2]; C=np.array([x,y,zf])-d*t; PS[float(s)]=(C,R,'local'); return C,yaw,float(np.hypot(*(d[:2]*t)))
import math
v_basis=v.basis
