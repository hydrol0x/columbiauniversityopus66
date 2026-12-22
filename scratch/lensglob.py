"""lensglob.py FILM [F0 K10 K20]: one lens (focal length, k1, k2) for all measured frames together, cameras free. Prints fov k1 k2 as refvid/lens.json wants them"""
import sys,numpy as np,math; sys.argv=[sys.argv[0]]+sys.argv[1:]; import lensfit as L; v=L.v; D,ss=L.D,L.ss
ONLY=[int(x) for x in sys.argv[5].split(',')] if len(sys.argv)>5 else None; ss=[s for s in ss if ONLY is None or s in ONLY]
a=sys.argv; F0=[float(x) for x in a[2:5]] if len(a)>4 else None
def run(q0,free=(6,7,8),it=30,verbose=True):
    q=np.array([v.focal(q0[0]),q0[1],q0[2],0,0,0,0.]); C=[]
    for s in ss: c=D[f'c{s}']; t,r=L.fit(D[f'P{s}'].astype(float),D[f'u{s}'].astype(float),np.array([*c[:5],c[6]]),q,[],20); C.append(t[:6])
    f=list(free); n=len(f); lam=1e-3
    def cost(C,q,s): return sum(np.log1p((((L.proj(D[f'P{k}'].astype(float),c,q)-D[f'u{k}'])**2).sum(1))/s**2).sum() for c,k in zip(C,ss))
    for i in range(it):
        s=max(2.5,8*.8**i); S=np.zeros((n,n)); b=np.zeros(n); K=[]
        for c,k in zip(C,ss):
            P=D[f'P{k}'].astype(float); u=D[f'u{k}']; t=np.concatenate([c,q]); r=L.proj(P,t[:6],t[6:])-u; w=1/(1+(r**2).sum(1)/s**2); idx=list(range(6))+f; J=np.stack([(L.proj(P,(t+np.eye(13)[m]*L.ST[m])[:6],(t+np.eye(13)[m]*L.ST[m])[6:])-u-r)/L.ST[m] for m in idx],-1); A=np.einsum('i,ijk,ijl->kl',w,J,J); g=np.einsum('i,ijk,ij->k',w,J,r); A[5,5]+=60; g[5]+=60*c[5]; A+=lam*np.diag(np.diag(A)); App=np.linalg.inv(A[:6,:6]); Y=A[6:,:6]@App; S+=A[6:,6:]-Y@A[:6,6:]; b+=g[6:]-Y@g[:6]; K.append((App,A[:6,6:],g[:6]))
        S[2 if n>2 else -1,2 if n>2 else -1]+=1e3*1 if n>2 else 0
        dq=-np.linalg.solve(S,b); C2=[c-App@(g+B@dq) for c,(App,B,g) in zip(C,K)]; q2=q.copy(); q2[[m-6 for m in f]]+=dq
        if cost(C2,q2,s)<=cost(C,q,s)+1e-6: C,q=C2,q2; lam=max(lam*.3,1e-7)
        else: lam*=6
    R=[np.linalg.norm(L.proj(D[f'P{k}'].astype(float),c,q)-D[f'u{k}'],axis=1) for c,k in zip(C,ss)]; fov=2*math.degrees(math.atan(180/q[0])); print(f'fov {fov:.2f} k1 {q[1]:.4f} k2 {q[2]:.4f}  |  median {np.median([np.median(r) for r in R]):.2f} px, <2px {np.mean([(r<2).mean() for r in R]):.3f} <4px {np.mean([(r<4).mean() for r in R]):.3f}  frames {len(ss)}',flush=True); return fov,q,R
if __name__=='__main__':
    for q0 in ([F0] if F0 else [[40,0,0],[55,-.05,.0],[62,-.15,.02],[75,-.2,.03]]): run(q0,(6,)); run(q0,(6,7)); run(q0)
