"""rect.py OUT SEC U V SIZE [Z] : ground around pixel (U,V) of the solved frame seen from above, film | ours; true metres, north up"""
import sys,cv2,json,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
K=json.load(open(S+'poses_pool.json')); rows=[]; a=sys.argv[2:]
import os; FULL=os.environ.get('FULL',S+'full/')
for k in range(0,len(a),4):
    s,u,w,sz=int(a[k]),float(a[k+1]),float(a[k+2]),float(a[k+3]); n=np.load(FULL+'%04d.npz'%s); z=n['z']/50.; c=v.unproject(np.array([[u,w]]),np.array([z[int(w),int(u)]]),K[str(s)])[0]; print(s,'centre',c.round(2),'dist',np.linalg.norm(c-np.array(K[str(s)][:3])).round(1))
    N=512; g=(np.arange(N)+.5)/N*sz-sz/2; X,Y=np.meshgrid(g+c[0],c[1]-g); G=np.stack([X,Y,np.full_like(X,c[2])],-1).reshape(-1,3); r=v.project(G,K[str(s)]); uv=(r[0] if isinstance(r,tuple) else r).reshape(N,N,2).astype(np.float32)-.5; i=cv2.imread(FULL+'%04d.png'%s)
    t=[cv2.remap(x,uv[...,0],uv[...,1],cv2.INTER_CUBIC) for x in (i[:,:640],i[:,640:])]; m=1.0/sz*N
    for q in t: cv2.line(q,(10,N-10),(int(10+m),N-10),(0,255,255),2)
    cv2.putText(t[0],f'{s} {sz} m, bar 1 m',(6,18),0,.5,(0,255,255),1); rows.append(np.hstack(t))
cv2.imwrite(sys.argv[1],np.vstack(rows))
