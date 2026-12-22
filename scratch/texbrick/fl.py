# fl.py OUTDIR M mm  s,U,V ... : film | ours square on, one engine  (video_match)
import sys,os,numpy as np,cv2; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v
o,M,mm=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); os.makedirs(o,exist_ok=True); F.lens('tour'); F.size(3840,2160); e=v.Engine('/tmp/flbrick%d'%os.getpid(),tex=2048,frames=14); last=None
for a in sys.argv[4:]:
    s,U,V=a.split(','); U,V=int(U),int(V); c=F.cam('tour',s)
    if last!=s: r=e.shot('s'+s,c,F.preset('tour',s)); u=F.film('tour',s); last=s
    n=r.id[V-3:V+4,U-3:U+4,1:].reshape(-1,3).astype(float).mean(0)/127.5-1; n[2]=0 if abs(n[2])<.3 else n[2]; n/=np.linalg.norm(n); P=v.unproject(np.array([[U,V]]),np.array([r.z[V,U]]),c)[0]; B=v.basis(c[3],c[4],c[6]); y=np.array([0,0,1.])-n*n[2]; y/=np.linalg.norm(y); x=np.cross(y,n); x=-x if x@B[0]<0 else x
    w=int(M*1000/mm); h=int(w*.6); g=np.stack(np.meshgrid((np.arange(w)-w/2)*mm/1000,(h/2-np.arange(h))*mm/1000),-1).reshape(-1,2); X=P+g[:,:1]*x+g[:,1:]*y; uv,_=v.project(X,c); m=(uv.reshape(h,w,2)-.5).astype(np.float32); q=[cv2.remap(i,m[...,0],m[...,1],cv2.INTER_CUBIC) for i in (u,r.rgb)]
    cv2.imwrite(f'{o}/{s}_{U}_{V}.png',np.hstack(q)); print(a,f'{v.focal(c[5])/np.linalg.norm(P-np.array(c[:3])):.0f} px/m at',P.round(1),n.round(2),flush=True)
e.close()
