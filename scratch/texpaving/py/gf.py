"""gf.py OUTDIR FILE : ground square on, east right, north up. lines: name view u v metres mm   -> film | ours (first run only renders)"""
import sys,os,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; W=os.getcwd(); sys.path.insert(0,S); import film as F; v=F.v
O=sys.argv[1]; os.makedirs(O,exist_ok=True); e=None
for l in open(sys.argv[2]):
    if l.startswith('#') or not l.strip(): continue
    n,q,u,w,M,mm=l.split(); u,w,M,mm=map(float,(u,w,M,mm)); f,s=F.view(q); c=F.cam(f,s); a=F.film(f,s); F.size(3840,2160)
    e=e or v.Engine('/tmp/gf%d'%os.getpid(),tex=2048,frames=14); r=e.shot('s',c,F.preset(f,s)); P=v.unproject(np.array([[u,w]]),np.array([r.z[int(w),int(u)]]),c)[0]
    k=int(M*1000/mm); h=int(k*.75); g=np.stack(np.meshgrid((np.arange(k)-k/2)*mm/1000,(h/2-np.arange(h))*mm/1000),-1).reshape(-1,2); X=np.c_[P[0]+g[:,0],P[1]+g[:,1],np.full(len(g),P[2])]; uv,_=v.project(X,c); m=(uv.reshape(h,k,2)-.5).astype(np.float32)
    I=[cv2.remap(i,m[...,0],m[...,1],cv2.INTER_CUBIC) for i in (a,r.rgb)]
    for i in I: [cv2.line(i,(t,h-1),(t,h-(14 if j%5 else 28)),(0,255,255),2) for j,t in enumerate(range(0,k,int(100/mm)))]
    cv2.putText(I[0],f'{n} {q} E{P[0]:.1f} N{P[1]:.1f}',(8,24),0,.7,(0,255,255),2); cv2.imwrite(f'{O}/{n}.jpg',np.hstack([I[0],np.zeros((h,8,3),np.uint8),I[1]]),[1,94]); print(n,P.round(2),flush=True)
e.close()
