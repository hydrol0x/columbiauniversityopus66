# local bundle adjustment of tour frames over the plaza, anchored on the solved cameras
import sys,os,json,math,numpy as np,cv2,pickle
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); os.chdir('/home/user/columbiauniversityopus66')
import importlib.util; sp=importlib.util.spec_from_file_location('film',S+'film.py'); 
sys.argv=['film.py']
import video_match as v
W=S+'lawsipa/'; P=json.load(open(S+'refvid/tour.poses.json')); F=json.load(open(S+'refvid/tour.fit.json'))
secs=[s for s in range(1044,1162,2) if str(s) in P]
v.FOV,v.K1,v.K2=55.5,-.08,.01
def load(s): i=cv2.imread(f'{S}refvid/tour/f_{s//2+1:04d}.jpg'); v.W,v.H=3840,2160; i=v.undistort(i,v.FOV,v.K1); return cv2.resize(i,(1920,1080),interpolation=cv2.INTER_AREA)
fn=W+'sift.pkl'
if not os.path.exists(fn):
    K={}; sift=cv2.SIFT_create(9000,contrastThreshold=.015)
    for s in secs: g=cv2.cvtColor(load(s),cv2.COLOR_BGR2GRAY); g=cv2.createCLAHE(3,(12,8)).apply(g); k,d=sift.detectAndCompute(g,None); K[s]=(np.array([q.pt for q in k],np.float32),d.astype(np.float32)); print(s,len(k),flush=True)
    pickle.dump(K,open(fn,'wb'))
K=pickle.load(open(fn,'rb')); f=540/math.tan(math.radians(55.5)/2)
Kc=np.array([[f,0,960],[0,f,540],[0,0,1]])
def fwd(c): return v.basis(c[3],c[4],c[6])
M=[]; bf=cv2.FlannBasedMatcher(dict(algorithm=1,trees=4),dict(checks=64))
mf=W+'match2.pkl'
def one(ab):
    A,B=ab; bf=cv2.FlannBasedMatcher(dict(algorithm=1,trees=4),dict(checks=64)); cv2.setNumThreads(1)
    m=bf.knnMatch(K[A][1],K[B][1],k=2); m=[q[0] for q in m if len(q)==2 and q[0].distance<.72*q[1].distance]
    if len(m)<25: return None
    pa=K[A][0][[q.queryIdx for q in m]]; pb=K[B][0][[q.trainIdx for q in m]]; E,mk=cv2.findEssentialMat(pa.astype(np.float64),pb.astype(np.float64),Kc,cv2.USAC_MAGSAC,.9999,1.5)
    if mk is None: return None
    mk=mk.ravel()>0
    return None if mk.sum()<20 else (A,B,[(q.queryIdx,q.trainIdx) for q,g in zip(m,mk) if g])
if not os.path.exists(mf):
    import multiprocessing as mp; J=[]
    for a in range(len(secs)):
        for b in range(a+1,len(secs)):
            A,B=secs[a],secs[b]; ca,cb=P[str(A)],P[str(B)]; dy=abs((ca[3]-cb[3]+180)%360-180)
            if dy>45 or math.dist(ca[:3],cb[:3])>40: continue
            J.append((A,B))
    with mp.Pool(min(14,os.cpu_count())) as pool: M=[r for r in pool.imap_unordered(one,J,chunksize=2) if r]
    for r in sorted(M)[::7]: print(r[0],r[1],len(r[2]))
    pickle.dump(M,open(mf,'wb'))
M=pickle.load(open(mf,'rb'))
par={}
def find(x):
    while par.setdefault(x,x)!=x: par[x]=par[par[x]]; x=par[x]
    return x
for A,B,m in M:
    for i,j in m: par[find((A,i))]=find((B,j))
T={}
for x in list(par): T.setdefault(find(x),[]).append(x)
tr=[t for t in T.values() if len(t)>=2 and len({a for a,_ in t})==len(t)]; print('tracks',len(tr),'long',sum(len(t)>3 for t in tr))
pickle.dump((secs,tr),open(W+'tracks2.pkl','wb'))
