import sys,glob,numpy as np,math; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
D={}; [D.update(dict(np.load(f))) for f in sorted(glob.glob(S+'lens/'+sys.argv[1]+'_*.npz'))]; ss=sorted(int(k[1:]) for k in D if k[0]=='P'); H,W=360,640
def proj(P,c,q):      # c: x y z yaw pitch roll ; q: f(px) k1 k2 cx cy p1 p2
    X=(P-c[:3])@v.basis(c[3],c[4],c[5]).T; z=np.maximum(X[:,2],.05); x=X[:,:2]/z[:,None]; r2=(x**2).sum(1,keepdims=True); d=x*(1+q[1]*r2+q[2]*r2*r2); d=d+np.stack([2*q[5]*x[:,0]*x[:,1]+q[6]*(r2[:,0]+2*x[:,0]**2),q[5]*(r2[:,0]+2*x[:,1]**2)+2*q[6]*x[:,0]*x[:,1]],1); return d*q[0]+[W/2+q[3],H/2+q[4]]
ST=np.array([.01,.01,.01,.02,.02,.02, 1.,.002,.002,.5,.5,.0005,.0005]); PR=np.array([0,0,0,0,0,150., 0,0,0,0,0,0,0])
def fit(P,u,c,q,free,it=25,s1=3.):
    t=np.concatenate([c,q]).astype(float); t0=t.copy(); lam=1e-3; free=list(range(6))+free
    def res(t): return proj(P,t[:6],t[6:])-u
    r=res(t)
    for k in range(it):
        s=max(s1,15*.75**k); w=1/(1+(r**2).sum(1)/s**2); J=np.stack([(res(t+np.eye(13)[n]*ST[n])-r)/ST[n] for n in free],-1); A=np.einsum('i,ijk,ijl->kl',w,J,J); g=np.einsum('i,ijk,ij->k',w,J,r); A[5,5]+=150; g[5]+=150*t[5]
        for i,n in enumerate(free):
            if n in(9,10): A[i,i]+=1e-3*len(P)/1; g[i]+=1e-3*len(P)*t[n]
            if n==6: A[i,i]+=1e-3*len(P); g[i]+=1e-3*len(P)*(t[6]-t0[6])
        d=-np.linalg.solve(A+lam*np.diag(np.diag(A)),g); t2=t.copy(); t2[free]+=d; r2=res(t2); f=lambda r:np.log1p((r**2).sum(1)/s**2).sum()
        if f(r2)<=f(r)+1: t,r=t2,r2; lam=max(lam*.3,1e-8)
        else: lam*=8
    return t,np.linalg.norm(res(t),axis=1)
if __name__=='__main__':
    q0=np.array([v.focal(55.5),-.08,.01,0,0,0,0]); 
    for name,free in (('pose only',[]),('+centre',[9,10]),('+centre,f',[6,9,10]),('+f,k1',[6,7]),('+centre,f,k1,k2',[6,7,8,9,10])):
        T=[];R=[]
        for s in ss[::2]: c=D[f'c{s}']; t,r=fit(D[f'P{s}'].astype(float),D[f'u{s}'].astype(float),np.array([*c[:5],c[6]]),q0,free); T.append(t); R.append(r)
        T=np.array(T); print(f'{name:18} median {np.median([np.median(r) for r in R]):5.2f}  <2px {np.mean([(r<2).mean() for r in R]):.3f} <4px {np.mean([(r<4).mean() for r in R]):.3f}   f {np.median(T[:,6]):.1f}+-{T[:,6].std():.1f} k1 {np.median(T[:,7]):.3f}+-{T[:,7].std():.3f} k2 {np.median(T[:,8]):.3f} cx {np.median(T[:,9]):.1f}+-{T[:,9].std():.1f} cy {np.median(T[:,10]):.1f}+-{T[:,10].std():.1f}',flush=True)
