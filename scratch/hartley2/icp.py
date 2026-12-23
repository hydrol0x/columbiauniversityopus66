# icp.py IN.json OUT.json [-r ROUNDS] [-w WIN] SEC... : line up the outlines of the previewer's picture with the film; prints the pose, the share of points in line and the residual
import os; os.environ["OPENBLAS_NUM_THREADS"]=os.environ["OMP_NUM_THREADS"]="2"
import json,sys,numpy as np,math,cv2,subprocess; cv2.setNumThreads(2)
from scipy.optimize import least_squares
from warpb import basis
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as vm
H='/tmp/claude-0/s/948675706019/scratchpad/hartley2/'; WT='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a9896617d2dd455f8'
a=sys.argv[1:]; R0=2; WI=14
if '-r' in a: i=a.index('-r'); R0=int(a[i+1]); del a[i:i+2]
if '-w' in a: i=a.index('-w'); WI=float(a[i+1]); del a[i:i+2]
src=json.load(open(a[0])); out=json.load(open(a[1])) if os.path.exists(a[1]) else {}; secs=a[2:]; F=180/math.tan(math.radians(55.5)/2); K=2.
BOX=[tuple(map(float,b.split(','))) for b in os.environ.get('BOX','96.5,119,-239,-143,40.9,75').split(';')]
_g=np.load(H+'../furnald/gnd.npy')
def gz(x,y,r=1.2): q=(abs(_g[:,0]-x)<r)&(abs(_g[:,1]-y)<r); return float(np.percentile(_g[q,2],40))+1.57 if q.sum()>3 else None
C={s:np.array((list(src[s])+[0])[:7]) for s in secs}
def film(s):
    f=H+f'sr/{s}.png'; im=cv2.imread(f) if os.path.exists(f) else cv2.resize(vm.undistort(cv2.imread(H+'../all/f_%04d.jpg'%(int(s)//2+1)),vm.FOV,vm.K1),None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC); im=cv2.resize(im,(1280,720),interpolation=cv2.INTER_AREA) if im.shape[1]!=1280 else im
    g=cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),1.3); return g
IM={s:film(s) for s in secs}
def render():
    open(H+'icp.txt','w').write('\n'.join(s+' '+' '.join('%.4f'%v for v in C[s]) for s in secs)+'\n'); subprocess.run(['nice','-n','5',H+'pv',H+'icp.txt',H+'pv_','960','540'],cwd=WT,stderr=subprocess.DEVNULL,check=True)
for rd in range(R0):
    render()
    for s in secs:
        c=C[s]; Z=np.fromfile(H+f'pv_/{s}.dep',np.float32).reshape(540,960); M=np.fromfile(H+f'pv_/{s}.mat',np.uint8).reshape(540,960); I=cv2.imread(H+f'pv_/{s}.ppm'); g=cv2.GaussianBlur(cv2.cvtColor(I,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),1.); gx,gy=cv2.Sobel(g,cv2.CV_32F,1,0),cv2.Sobel(g,cv2.CV_32F,0,1); m=np.hypot(gx,gy)
        nx,ny=gx/(m+1e-3),gy/(m+1e-3); yy,xx=np.mgrid[0:540,0:960].astype(np.float32); m1=cv2.remap(m,xx+nx,yy+ny,1); m2=cv2.remap(m,xx-nx,yy-ny,1); E=(m>26)&(m>=m1)&(m>m2); Zn=cv2.erode(Z,np.ones((3,3))); E&=Zn<200
        v,u=np.nonzero(E); z=Zn[v,u]; f2=F*1.5; q=np.stack([(u+.5-480)/f2*z,(v+.5-270)/f2*z,z],1); X=q@basis(c[3],c[4],c[6])+c[:3]; ok=np.zeros(len(X),bool)
        for b in BOX: ok|=(X[:,0]>b[0])&(X[:,0]<b[1])&(X[:,1]>b[2])&(X[:,1]<b[3])&(X[:,2]>b[4])&(X[:,2]<b[5])
        X=X[ok]; n=np.stack([nx[v,u],ny[v,u]],1)[ok]; 
        if len(X)>9000: k=np.random.default_rng(0).choice(len(X),9000,False); X,n=X[k],n[k]
        G=IM[s]; Gx,Gy=cv2.Sobel(G,cv2.CV_32F,1,0),cv2.Sobel(G,cv2.CV_32F,0,1); p=np.array([*c[:5],c[6]]); p0=p.copy(); zg=gz(p[0],p[1]); p[2]=p0[2]=zg if zg and abs(p[2]-zg)<1.2 else p[2]; sg=np.array([.35,.35,.25,2,2,1.5])*(1 if rd==0 else .5)
        def proj(t): d=(X-t[:3])@basis(t[3],t[4],t[5]).T; return d[:,:2]/np.maximum(d[:,2:],.1)*F*K+[640,360]
        for win in ([WI*2,WI*2,WI,WI,WI/2,WI/2,WI/3] if rd==0 else [WI,WI/2,WI/2,WI/3,WI/3]):
            U=proj(p); st=np.arange(-win*1.,win+.5,1.); SX=(U[:,None,0]+st*n[:,None,0]).astype(np.float32); SY=(U[:,None,1]+st*n[:,None,1]).astype(np.float32); D=cv2.remap(Gx,SX-.5,SY-.5,1,borderValue=0)*n[:,None,0]+cv2.remap(Gy,SX-.5,SY-.5,1,borderValue=0)*n[:,None,1]
            W=D*np.exp(-.5*(st/(win*.6))**2); k=W.argmax(1); best=D[np.arange(len(k)),k]; good=(best>14)&(k>0)&(k<len(st)-1)&(U[:,0]>6)&(U[:,0]<1274)&(U[:,1]>6)&(U[:,1]<714); T=(U+st[k][:,None]*n)[good]; ng=n[good]; Xg=X[good]
            def fr(t): d=(Xg-t[:3])@basis(t[3],t[4],t[5]).T; r=((d[:,:2]/np.maximum(d[:,2:],.1)*F*K+[640,360]-T)*ng).sum(1); return r
            sc=max(1.,win*.18); res=least_squares(lambda t: np.concatenate([sc*np.sqrt(np.log1p((fr(t)/sc)**2)),(t-p0)/sg*3,[(t[2]-zg)/.05*sc if zg else 0.]]),p); p=res.x
        r=fr(p); C[s]=np.array([*p[:5],55.5,p[5]]); print(rd,s,np.round(p,2),'moved',np.round(p-p0,2),'n',len(X),'good %.2f'%good.mean(),'in line(1.5px of 640) %.2f'%((abs(r)<3).sum()/max(1,len(X))),'med %.2f px640'%(np.median(abs(r))/2),flush=True)
        out[s]=[*map(float,C[s])]
json.dump(out,open(a[1],'w'))
