from al import *
import cv2
d=sys.argv[1]; rec=pycolmap.Reconstruction(d+'_sfm/0'); C=cams(rec); P=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/poses_pool.json')); A=[(int(s),C[int((int(s)+1)*29.97)],np.array(p)) for s,p in P.items() if int((int(s)+1)*29.97) in C]
M=sum(basis(*p[[3,4,6]]).T@R for _,(R,c),p in A); U,_,Vt=np.linalg.svd(M); Q=U@np.diag([1,1,np.linalg.det(U@Vt)])@Vt
X=np.array([p.xyz for p in rec.points3D.values()]); col=np.array([p.color for p in rec.points3D.values()]); tr=np.array([p.track.length() for p in rec.points3D.values()]); er=np.array([p.error for p in rec.points3D.values()])
g=(tr>4)&(er<1.2); X=X[g]@Q.T; col=col[g]; K=np.array([Q@C[k][1] for k in sorted(C)]); X-=K[0]; K-=K[0]
# refine up: camera heights nearly constant plus RANSAC plane for ground
rs=np.random.RandomState(0); cand=X[(np.linalg.norm(X[:,:2]-K.mean(0)[:2],axis=1)<14)&(X[:,2]<-1)&(X[:,2]>-2.6)]; best=(0,)
for _ in range(3000):
    a=cand[rs.choice(len(cand),3,False)]; n=np.cross(a[1]-a[0],a[2]-a[0]); l=np.linalg.norm(n)
    if l<1e-6: continue
    n/=l; n*=np.sign(n[2])
    if n[2]<.97: continue
    k=(np.abs((cand-a[0])@n)<.02).sum()
    if k>best[0]: best=(k,n,a[0])
print('ground',best,len(cand)); n=best[1]; v=np.cross(n,[0,0,1]); s_=np.linalg.norm(v); a=v/s_; KK=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); th=math.asin(s_); G=np.eye(3)+math.sin(th)*KK+(1-math.cos(th))*KK@KK
X=X@G.T; K=K@G.T; z0=(G@best[2])[2]; X[:,2]-=z0; K[:,2]-=z0; print('eye heights',np.round(K[::12,2],2))
np.savez(d+'_top.npz',X=X,col=col,K=K,R=G@Q,k0=Q@C[sorted(C)[0]][1],z0=z0)
s=16; im=np.full((1000,1200,3),255,np.uint8); o=X[np.argsort(X[:,2])]; oc=col[np.argsort(X[:,2])]
for p,c in zip(o,oc):
    u=int(600+p[0]*s); w=int(500-p[1]*s)
    if 0<=u<1200 and 0<=w<1000: cv2.circle(im,(u,w),1,tuple(int(q) for q in (c[::-1]*.8)),-1)
for i,p in enumerate(K): cv2.circle(im,(int(600+p[0]*s),int(500-p[1]*s)),2,(0,0,255) if i%12 else (255,0,0),-1)
cv2.imwrite(d+'_top.jpg',im)
