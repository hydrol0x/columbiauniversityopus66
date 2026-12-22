# bundle adjustment of the tour frames 608-632 on Teachers College (video_match camera conventions)
import cv2,numpy as np,json,sys,pickle
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
W,H=1920,1080; f=H/2/np.tan(np.radians(55.5/2)); K,M=pickle.load(open(S+'teachers/match.pkl','rb'))
P0={int(k):c for k,c in json.load(open(S+'refvid/tour.poses.json')).items()}; secs=sorted(K)
solved=[]; A0=json.load(open(S+'teachers/cams.json'))
exec(open(S+'teachers/ctl.py').read())
# tracks
par={}
def find(a):
    while par.setdefault(a,a)!=a: par[a]=par[par[a]]; a=par[a]
    return a
for (a,b),g in M.items():
    if len(g)<40: continue
    for i,j in g: par[find((a,int(i)))]=find((b,int(j)))
T={}
for k in list(par): T.setdefault(find(k),[]).append(k)
tr=[t for t in T.values() if len(t)>=2 and len({s for s,_ in t})==len(t)]; print('tracks',len(tr),'long',sum(len(t)>3 for t in tr))
R={};C={}
def fromcam(c): return v.basis(c[3],c[4],c[6]),np.array(c[:3],float)
for s in secs: R[s],C[s]=fromcam(A0[str(s)])
def ray(s,i): q=np.array([(K[s][i][0]-W/2)/f,(K[s][i][1]-H/2)/f,1.]); return R[s].T@q
def tri(t):
    A=np.zeros((3,3));b=np.zeros(3)
    for s,i in t:
        d=ray(s,i); d/=np.linalg.norm(d); Q=np.eye(3)-np.outer(d,d); A+=Q; b+=Q@C[s]
    return np.linalg.solve(A+1e-9*np.eye(3),b)
def res(s,X): q=R[s]@(X-C[s]); return q[:2]/q[2]*f+[W/2,H/2]
X={}
def triall():
    X.clear()
    for n,t in enumerate(tr):
        o=[(s,i) for s,i in t if s in R]
        if len(o)<2: continue
        b=max(np.linalg.norm(C[a[0]]-C[b[0]]) for a in o for b in o)
        if b<.5: continue
        p=tri(o); e=[np.linalg.norm(res(s,p)-K[s][i]) for s,i in o]; d=np.linalg.norm(p-C[o[0][0]])
        if max(e)<25 and 5<d<400 and all((R[s]@(p-C[s]))[2]>0 for s,_ in o): X[n]=p
def ba(it=15,pri=(1.,.3),hub=1.5):
    cs=sorted(R); ci={s:k for k,s in enumerate(cs)}; C0={s:C[s].copy() for s in cs}; R0={s:R[s].copy() for s in cs}
    for q in range(it):
        nc=len(cs); A=np.zeros((6*nc,6*nc)); g=np.zeros(6*nc); bk={}; tot=0;nn=0
        for n,p in X.items():
            Hpp=np.zeros((3,3)); gp=np.zeros(3); W_=[]
            for s,i in tr[n]:
                if s not in ci: continue
                y=R[s]@(p-C[s]); 
                if y[2]<.5: continue
                r=y[:2]/y[2]*f+[W/2,H/2]-K[s][i]; e=np.linalg.norm(r); w=1 if e<hub else hub/e
                if e>40: w=0
                J=f/y[2]*np.array([[1,0,-y[0]/y[2]],[0,1,-y[1]/y[2]]]); Jp=J@R[s]; Jr=J@-np.array([[0,-y[2],y[1]],[y[2],0,-y[0]],[-y[1],y[0],0]]); Jc=np.hstack([Jr,-Jp])
                k=ci[s]*6; A[k:k+6,k:k+6]+=w*Jc.T@Jc; g[k:k+6]+=w*Jc.T@r; Hpp+=w*Jp.T@Jp; gp+=w*Jp.T@r; W_.append((k,w*Jc.T@Jp)); tot+=w*e*e; nn+=1
            Hi=np.linalg.inv(Hpp+1e-3*np.eye(3)); bk[n]=(Hi,gp,W_)
            for k,a in W_:
                g[k:k+6]-=a@Hi@gp
                for l,b in W_: A[k:k+6,l:l+6]-=a@Hi@b.T
        for nm,s,u,w_ in CT:
            p=np.array(G[nm]); y=R[s]@(p-C[s]); r=y[:2]/y[2]*f+[W/2,H/2]-[u,w_]; e=np.linalg.norm(r); w=CW*(1 if e<4 else 4/e)
            J=f/y[2]*np.array([[1,0,-y[0]/y[2]],[0,1,-y[1]/y[2]]]); Jp=J@R[s]; Jr=J@-np.array([[0,-y[2],y[1]],[y[2],0,-y[0]],[-y[1],y[0],0]]); Jc=np.hstack([Jr,-Jp]); k=ci[s]*6; A[k:k+6,k:k+6]+=w*Jc.T@Jc; g[k:k+6]+=w*Jc.T@r
        for s in cs: k=ci[s]*6; A[k+5,k+5]+=ZW; g[k+5]+=ZW*(C[s][2]-47.85)
        A+=1e-6*np.eye(6*nc)*np.trace(A)/nc*1e-3; d=np.linalg.solve(A,-g)
        for s in cs:
            k=ci[s]*6; R[s]=cv2.Rodrigues(d[k:k+3])[0]@R[s]; C[s]=C[s]+d[k+3:k+6]
        for n,(Hi,gp,W_) in bk.items():
            a=gp.copy()
            for k,b in W_: a+=b.T@d[k:k+6]
            X[n]=X[n]-Hi@a
        if q%5==4 or q==it-1: print('  it',q,'rms',np.sqrt(tot/max(nn,1)),'obs',nn,'pts',len(X),'step',np.abs(d).max(),flush=True)
def prune(th):
    for n in list(X):
        o=[(s,i) for s,i in tr[n] if s in R]
        e=[np.linalg.norm(res(s,X[n])-K[s][i]) for s,i in o]
        if max(e)>th: del X[n]
def addcam(s):
    ob=[(X[n],K[s][i]) for n in X for q,i in tr[n] if q==s]
    if len(ob)<12: return False
    P=np.array([o[0] for o in ob]); U=np.array([o[1] for o in ob]); Km=np.array([[f,0,W/2],[0,f,H/2],[0,0,1.]])
    ok,rv,tv,inl=cv2.solvePnPRansac(P,U,Km,None,reprojectionError=6,iterationsCount=5000,flags=cv2.SOLVEPNP_SQPNP)
    if not ok or inl is None or len(inl)<10: return False
    Q=cv2.Rodrigues(rv)[0]; R[s]=Q; C[s]=(-Q.T@tv).ravel(); print('added',s,len(inl),'/',len(ob),C[s].round(2)); return True
CW=300.; ZW=3000.
def ctl():
    for nm,s,u,w_ in CT: print('  ctl',nm,s,(res(s,np.array(G[nm]))-[u,w_]).round(1))
# first the cameras alone on the control points, then everything
X.clear(); ba(25); ctl(); 
for th in (40,20,10): triall(); prune(th); ba(12)
CW=60.; prune(6); ba(15); triall(); prune(5); ba(20,hub=1.); prune(3); ba(15,hub=1.); ctl()
def tocam(s):
    r=R[s]; fw=r[2]; yaw=np.degrees(np.arctan2(fw[1],fw[0])); pit=np.degrees(np.arcsin(fw[2])); b0=v.basis(yaw,pit,0); up=-r[1]; roll=np.degrees(np.arctan2(up@b0[0],up@-b0[1])); best=min((np.abs(v.basis(yaw,pit,q)-r).max(),q) for q in (roll,-roll)); return [*C[s],yaw,pit,55.5,best[1]],best[0]
out={}
for s in secs:
    if s in R: c,e=tocam(s); out[str(s)]=[float(round(q,4)) for q in c]; print(s,np.round(c,2),'err %.1e'%e,'was',np.round(P0[s],2) if s in P0 else '')
json.dump(out,open(S+'teachers/cams2.json','w')); np.save(S+'teachers/pts2.npy',np.array([[*X[n],len(tr[n])] for n in X]))
