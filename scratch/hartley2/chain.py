# chain.py POSES.json SRC>DST ... : pose of DST from the known pose of SRC: SIFT matches between the two film frames, depth of SRC from the previewer, PnP. Adds to POSES.json
import os; os.environ["OPENBLAS_NUM_THREADS"]=os.environ["OMP_NUM_THREADS"]="2"
import json,sys,numpy as np,cv2,subprocess,math; cv2.setNumThreads(2)
from warpb import basis
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as vm
H='/tmp/claude-0/s/948675706019/scratchpad/hartley2/'; WT='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a9896617d2dd455f8'
PF=sys.argv[1]; P=json.load(open(PF)); F=180/math.tan(math.radians(55.5)/2)
VC=cv2.VideoCapture('/mnt/user-data/uploads/628b29af-b16c-4952-9b55-f7d5546a920e/columbiatour.mp4')
def raw(s):
    if float(s)%2==0: return cv2.imread(H+'../all/f_%04d.jpg'%(int(s)//2+1))
    VC.set(cv2.CAP_PROP_POS_MSEC,(float(s)+.974)*1000); i=VC.read()[1]; return cv2.resize(i,(640,360),interpolation=cv2.INTER_AREA) if i.shape[1]!=640 else i
def und(s): return cv2.resize(vm.undistort(raw(s),vm.FOV,vm.K1),None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
sift=cv2.SIFT_create(6000,contrastThreshold=.015); feat={}
def ft(s):
    if s not in feat: g=cv2.cvtColor(und(s),cv2.COLOR_BGR2GRAY); g=cv2.createCLAHE(3,(8,8)).apply(g); k,d=sift.detectAndCompute(g,None); d=np.sqrt(d/np.maximum(d.sum(1,keepdims=True),1e-6)); feat[s]=(np.array([q.pt for q in k]),d.astype(np.float32))
    return feat[s]
def dep(s):
    f=H+f'pv_/c{s}.dep'; open(H+'ch.txt','w').write('c'+s+' '+' '.join('%.4f'%v for v in (list(P[s])+[0])[:7])+'\n'); subprocess.run(['nice','-n','5',H+'pv',H+'ch.txt',H+'pv_','960','540'],cwd=WT,stderr=subprocess.DEVNULL,check=True); return np.fromfile(f,np.float32).reshape(540,960)
for a in sys.argv[2:]:
    s,t=a.split('>')
    if s not in P: print(a,'no pose'); continue
    Z=dep(s); (k1,d1),(k2,d2)=ft(s),ft(t); m=cv2.BFMatcher().knnMatch(d1,d2,k=2); g=[(x.queryIdx,x.trainIdx) for x,y in m if x.distance<.82*y.distance]; A=k1[[i for i,_ in g]]; B=k2[[j for _,j in g]]
    c=(list(P[s])+[0])[:7]; z=Z[np.clip((A[:,1]*.75).astype(int),0,539),np.clip((A[:,0]*.75).astype(int),0,959)]; ok=(z<250); A,B,z=A[ok],B[ok],z[ok]; X=np.stack([(A[:,0]-640)/(2*F)*z,(A[:,1]-360)/(2*F)*z,z],1)@basis(c[3],c[4],c[6])+np.array(c[:3])
    K=np.array([[2*F,0,640],[0,2*F,360],[0,0,1]]); r,rv,tv,inl=cv2.solvePnPRansac(X,B,K,None,iterationsCount=8000,reprojectionError=5,confidence=.999,flags=cv2.SOLVEPNP_EPNP)
    if not r: print(a,'FAILED',len(X)); continue
    I=inl[:,0]; rv,tv=cv2.solvePnPRefineLM(X[I],B[I],K,None,rv,tv); R=cv2.Rodrigues(rv)[0]; C=(-R.T@tv)[:,0]; f=R[2]; yaw=math.degrees(math.atan2(f[1],f[0])); pit=math.degrees(math.asin(f[2])); s0=basis(yaw,pit,0); roll=math.degrees(math.atan2(-(R[0]@-s0[1]),R[0]@s0[0])); best=min((roll,-roll),key=lambda q: np.abs(basis(yaw,pit,q)-R).sum())
    print(a,'matches',len(X),'inl',len(I),np.round([*C,yaw,pit,best],2),'dist',round(float(np.linalg.norm(C-np.array(c[:3]))),2),flush=True); P[t]=[*map(float,C),yaw,pit,55.5,best]
json.dump(P,open(PF,'w'))
