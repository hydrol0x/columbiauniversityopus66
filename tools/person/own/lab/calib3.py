# repair of the six lid places that fell beside the lid, by their neighbours along the edge; and a look at all
from make import *
from scipy.spatial import cKDTree
g=G(); z=np.load(L+'w/corr.npz'); T=z['tri'].copy(); b=z['b'].copy(); sp=z['sp'].copy(); mp=np.load(L+'w/mp_can.npy'); C=np.einsum('nkj,nk->nj',g.V0[T],b)
import sys
for side,rows in ((-1,[(33,7,163,144),(159,158,157)]),(1,[(263,249,390,373),(386,385,384)])):
    s=1 if C[rows[0][0],0]>0 else -1; g.become(g.V0); up,lo,a,c=A.margins(g,s)
    for r,edge in zip(rows,(lo,up)):
        edge=np.r_[a,edge,c]; P=g.V0[edge]; seg=np.linalg.norm(np.diff(P,axis=0),axis=1); at=np.r_[0,np.cumsum(seg)]
        def where(p):      # along the edge
            t=np.clip(((p-P[:-1])*(P[1:]-P[:-1])).sum(1)/seg**2,0,1); q=P[:-1]+(P[1:]-P[:-1])*t[:,None]; j=np.linalg.norm(q-p,axis=1).argmin(); return at[j]+t[j]*seg[j]
        l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(mp[list(r)],axis=0),axis=1))]; u0,u1=where(C[r[0]]),where(C[r[-1]])
        for k,x in zip(r[1:-1],l[1:-1]/l[-1]):
            u=u0+(u1-u0)*x; j=min(np.searchsorted(at,u,side='right')-1,len(seg)-1); f=(u-at[j])/seg[j]; T[k]=[edge[j],edge[j+1],edge[j]]; b[k]=[1-f,f,0]; new=g.V0[edge[j]]*(1-f)+g.V0[edge[j+1]]*f; print(k,'was',C[k].round(4),'now',new.round(4),'off its neighbours'); C[k]=new; sp[k]=2
np.savez(L+'w/corr.npz',tri=T,b=b,sp=sp,at=C)
im=np.full((1000,1900,3),255,np.uint8); f=lambda q,ox:(np.array([ox,700])+np.array([1,-1])*(q-[0,.25])*4400).astype(int)
for tt in g.T[g.on('skin_exterior')]:
    q=g.V0[tt]
    if q[:,2].min()>.0: cv2.polylines(im,[f(q[:,:2],500)],True,(225,225,225))
    if q[:,0].min()>0: cv2.polylines(im,[f(q[:,[2,1]],1100)],True,(225,225,225))
for k in range(468):
    col=(0,0,200) if sp[k]<3 else (200,80,0) if sp[k]<5 else (0,140,0); cv2.circle(im,tuple(f(C[k,:2],500).tolist()),2,col,-1)
    if C[k,0]>=0: p=f(C[k,[2,1]],1100); cv2.circle(im,tuple(p.tolist()),2,col,-1); (k in (454,323,361,288,397,365,379,378,400,377,152,10,338,297,332,284,251,389,356,93,234,132)) and cv2.putText(im,str(k),tuple((p+[4,0]).tolist()),0,.4,(0,0,0))
cv2.imwrite(L+'v.jpg',im)
