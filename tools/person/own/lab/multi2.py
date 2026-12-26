# is it true that more pictures add little? (a) with perfect points, (b) with MediaPipe's points and an error model learnt for that very angle on other heads
from fit import *
from make import *; import fit as F_; from noise import split, truth
D=pickle.load(open(L+'w/multi.pkl','rb')); g=G(); m=lm(); nz=np.load(L+'w/noise.npz'); mu0,W0=nz['mu'],nz['W']
# the same chance once more, to have the true cameras back
r=np.random.default_rng(77); mm=ids(); YAW=(0,-28,28,-10,10,-20,20); E={y:[] for y in YAW}; rn=np.random.default_rng(5)
for i,q in enumerate(D):
    c=r.normal(size=mm.sum())*.95; assert np.allclose(c,q['c']); r.integers(6); dist=float(np.exp(r.uniform(np.log(.4),np.log(.9)))); assert abs(dist-q['dist'])<1e-9; fov=2*np.degrees(np.arctan(.19/dist)); q['perfect']={}; q['mp']={}
    for (yaw,P) in q['see']:
        M,e=view(yaw+r.normal()*2,r.normal()*4,dist,fov); R,t,f=split(truth(dict(M=M)),512); X=np.einsum('nkj,nk->nj',q['X'],m.b)[:468]; Y=X@R.T+t; z=-Y[:,2]; u=np.stack([256+f*Y[:,0]/z,256-f*Y[:,1]/z],1); s=f/z.mean(); p=np.zeros((478,3)); p[:468]=np.c_[u,-(Y[:,2]-Y[:,2].mean())*s]; p[:468]+=rn.normal(size=(468,3))*.0004*s; q['perfect'][yaw]=p
        if P is None: continue
        q['mp'][yaw]=P; p=P[:468]; e_=np.stack([(p[:,0]-u[:,0])/s,-(p[:,1]-u[:,1])/s,-(p[:,2]-p[:,2].mean())/s-(Y[:,2]-Y[:,2].mean())],1)@R; E[yaw].append((i,e_))
for y in YAW: a=np.array([x[1] for x in E[y]]); print('MediaPipe at %4d degrees: mean error %.2f mm (this is what the model for the front expects: %.2f left over after it), spread %.2f'%(y,np.linalg.norm(a.mean(0),axis=1).mean()*1000,np.linalg.norm(a.mean(0)-mu0,axis=1).mean()*1000,np.sqrt(((a-a.mean(0))**2).sum(2)).mean()*1000),flush=True)
B=g.B[m.id]; ext=np.nonzero((g.G['skin_exterior']>.5)&(g.G['ears']<.5)&(g.V0[:,2]>.06)&(g.V0[:,1]>.19)&(g.V0[:,1]<.36))[0][::5]; sk=np.nonzero((g.G['skin_exterior']>.5)&(g.G['ears']<.5)&(g.V0[:,1]>.20))[0][::15]; Bf=np.concatenate([B[:,ext],B[:,sk]],1).astype(float); n1=len(ext); V0=np.concatenate([g.V0[ext],g.V0[sk]])
def err(a,b):
    X,Y=a[:n1],b[:n1]; mx,my=X.mean(0),Y.mean(0); U,S_,V=np.linalg.svd((Y-my).T@(X-mx)); q=np.array([1,1,np.sign(np.linalg.det(U@V))]); R=U@np.diag(q)@V; s=(S_*q).sum()/((X-mx)**2).sum(); Z=(a-mx)@R.T*s+my; d=np.linalg.norm(Z-b,axis=1); return [np.sqrt((d[:n1]**2).mean())*1000,np.sqrt((d[n1:]**2).mean())*1000,np.sqrt(((Z-b)[:n1,2]**2).mean())*1000]
def alone(P,mu,W):
    F_.noise=lambda:dict(mu=mu,W=W); o=solve(P,(512,512),iters=9); ni=len(m.id); Ho=o.H; k=np.r_[np.arange(7),np.arange(7+ni,len(Ho))]; i=np.arange(7,7+ni); S=Ho[np.ix_(i,i)]-Ho[np.ix_(i,k)]@np.linalg.solve(Ho[np.ix_(k,k)]+1e-9*np.eye(len(k)),Ho[np.ix_(k,i)]); return S-np.eye(ni),S@o.ci
ni=len(m.id); joint=lambda ps:np.linalg.solve(np.eye(ni)+sum(p[0] for p in ps),sum(p[1] for p in ps)); sets={'one picture':(0,),'front + both halves':(0,-28,28),'a turn (7 views)':YAW}; N=int(sys.argv[1]) if len(sys.argv)>1 else 20
Wp=np.diag(np.full(468*3,1/.0008)); res={}
for mode in ('perfect points','MediaPipe, error model of the front','MediaPipe, error model of each angle'):
    R={k:[] for k in sets}
    for i in range(N):
        q=D[i]; S={}
        for y in YAW:
            src=q['perfect'] if mode[0]=='p' else q['mp']
            if y not in src: continue
            if mode[0]=='p': mu,W=np.zeros((468,3)),Wp
            elif 'front' in mode: mu,W=mu0,W0
            else: a=np.array([x[1] for x in E[y] if x[0]!=i]); n=len(a); mu,W=(a.mean(0)*n+mu0*6)/(n+6),W0      # learnt on the other heads
            S[y]=alone(src[y],mu,W)
        if 0 not in S: continue
        true=V0+np.tensordot(q['c'],Bf,1)
        for k,v in sets.items(): R[k].append(err(V0+np.tensordot(joint([S[y] for y in v if y in S]),Bf,1),true))
    for k,v in R.items(): v=np.array(v); print('%-40s %-22s face %.2f mm, whole skull %.2f, depth %.2f  (%d heads)'%(mode,k,*v.mean(0),len(v)),flush=True)
