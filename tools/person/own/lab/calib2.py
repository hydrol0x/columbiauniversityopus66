from model import *
from scipy.spatial import cKDTree
S=np.load(L+'w/calib_raw.npy'); tri,b=sheet(2048); g=G(); V=g.V0; on=tri>=0; t=g.T[tri[on]]; P=np.einsum('nk,nkj->nj',b[on],V[t]); idx=np.full(tri.shape,-1); idx[on]=np.arange(on.sum())
ext=(g.G['skin_exterior'][t]>.5).all(1)&~(g.G['eye_sockets'][t]>.5).any(1)&~(g.G['mouth_sock'][t]>.5).any(1); Pe,te,be=P[ext],t[ext],b[on][ext]; tree=cKDTree(Pe)
u=S[...,0]*2048-.5; v=S[...,1]*2048-.5; ok=~np.isnan(u); i=np.full(u.shape,-1); i[ok]=idx[np.round(v[ok]).astype(int).clip(0,2047),np.round(u[ok]).astype(int).clip(0,2047)]; X=np.where((i>=0)[...,None],P[i],np.nan); d,j=tree.query(np.where(np.isnan(X),9,X)); X=np.where((d<.006)[...,None],Pe[j.clip(0,len(Pe)-1)],np.nan)
mp=np.array([l.split()[1:4] for l in open('/tmp/claude-0/s/108352178195/scratchpad/avatar/canonical_face_model.obj') if l.startswith('v ')],float); mm=cKDTree(mp).query(mp*[-1,1,1])[1]; mm=np.r_[mm,473,476,475,474,477,468,471,470,469,472]; np.save(L+'w/mp_mirror.npy',mm); np.save(L+'w/mp_can.npy',mp)
C=np.zeros((478,3)); sp=np.zeros(478)
for k in range(478):
    q=[]
    for kk,sg in ((k,1),(mm[k],-1)):
        m=~np.isnan(X[:,kk,0])&(S[:,kk,2]<4.)&(S[:,kk,3]<20); q.append(X[m,kk]*[sg,1,1])
    q=np.concatenate(q); c=np.median(q,0)
    for _ in range(30): w=1/np.maximum(np.linalg.norm(q-c,axis=1),3e-4); c=(q*w[:,None]).sum(0)/w.sum()
    if mm[k]==k: c[0]=0
    C[k]=c; sp[k]=np.median(np.linalg.norm(q-c,axis=1))*1000
_,j=tree.query(C); np.savez(L+'w/corr.npz',tri=te[j],b=be[j],sp=sp,at=Pe[j]); print('spread mm',np.percentile(sp[:468],[10,50,75,90,99])); print('moved on to skin',np.linalg.norm(Pe[j]-C,axis=1).max()*1000); C=Pe[j]
im=np.full((900,1400,3),255,np.uint8); f=lambda q,ox:(np.array([ox,600])+np.array([1,-1])*(q-[0,.27])*3400).astype(int)
for tt in g.T[g.on('skin_exterior')]:
    q=V[tt]; 
    if q[:,2].min()>.03: cv2.polylines(im,[f(q[:,:2],400)],True,(225,225,225)); cv2.polylines(im,[f(q[:,[2,1]],600)],True,(235,235,235))
for k in range(468): col=(0,0,200) if sp[k]<2 else (200,80,0) if sp[k]<4 else (0,140,0); cv2.circle(im,tuple(f(C[k,:2],400).tolist()),2,col,-1); cv2.circle(im,tuple(f(C[k,[2,1]],600).tolist()),2,col,-1)
cv2.imwrite(L+'v.jpg',im)
