import numpy as np
from scipy.spatial import cKDTree
z=np.load('lion_l.npz'); P,N,W=z['P'].astype(float),z['N'],z['W']; g=(W>=3)&(P[:,2]>1.17); P,N,W=P[g],N[g],W[g]
# thin to one point per 9 mm cell, position averaged with weights
k=np.floor(P/.009).astype(int); u,inv=np.unique(k,axis=0,return_inverse=True); inv=inv.ravel(); c=np.bincount(inv,W); Q=np.stack([np.bincount(inv,W*P[:,i])/c for i in range(3)],1); V=np.stack([np.bincount(inv,W*N[:,i])/c for i in range(3)],1); cnt=np.bincount(inv)
t=cKDTree(Q); nb=t.query_ball_point(Q,.03); m=np.array([len(x) for x in nb]); keep=m>=7; print(len(Q),keep.sum())
n=np.zeros_like(Q); pl=np.zeros(len(Q))
for i in np.nonzero(keep)[0]:
    X=Q[nb[i]]; mu=X.mean(0); w,v=np.linalg.eigh((X-mu).T@(X-mu)); a=v[:,0]; n[i]=a*np.sign(a@V[i]); pl[i]=(Q[i]-mu)@n[i]
Q=Q-(.6*pl)[:,None]*n; Q,n=Q[keep],n[keep]
np.savez('lion_q.npz',Q=Q,n=n); print(len(Q))
for y in np.arange(-1.4,1.5,.1):
    s=Q[np.abs(Q[:,1]-y)<.03]
    if len(s)>20: b=s[s[:,2]>1.75]; print('y %.1f'%y,len(s),'z',np.percentile(s[:,2],[1,99]).round(2),'body x',(np.percentile(b[:,0],[2,50,98]).round(2) if len(b)>10 else ''))
