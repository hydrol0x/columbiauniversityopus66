# vs.py OUT LIST: renders with build/morningside every view of LIST in 4K, one engine for all; saves our cut-outs in OUT, the film's once in texstone/fc.  Line: name crop|flat second U V W [MM]
import sys,os; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F, cv2, numpy as np
v=F.v; T='/tmp/claude-0/s/948675706019/scratchpad/texstone/'; o=sys.argv[1]; os.makedirs(o,exist_ok=True); os.makedirs(T+'fc',exist_ok=True); L={}
for l in open(sys.argv[2]):
    p=l.split('#')[0].split()
    if p: L.setdefault(p[2],[]).append(p)
F.lens('tour'); F.size(3840,2160); e=v.Engine('/tmp/vs%d'%os.getpid(),tex=2048,frames=14)
for s,g in sorted(L.items(),key=lambda t:int(t[0])):
    f,k=F.view('tour:'+s); c=F.poses(f).get(k)
    if c is None: print('no camera',s); continue
    F.size(3840,2160); r=e.shot('s',c,F.preset(f,k)); u=None
    for n,m,_,U,V,M,*q in g:
        U,V,M=float(U),float(V),float(M); fp=T+f'fc/{n}.jpg'; need=not os.path.exists(fp)
        if need and u is None:
            try: u=F.film(f,k)
            except AttributeError: u=np.zeros((2160,3840,3),np.uint8)
        if m=='crop':
            w=int(M); h=w*3//4 if w<2880 else 2160; x=int(min(max(0,U-w//2),3840-w)); y=int(min(max(0,V-h//2),2160-h)); sc=min(1.,1500/w); cut=lambda i: cv2.resize(i[y:y+h,x:x+w],None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
        else:
            mm=float(q[0]) if q else 2.; n3=r.id[int(V),int(U),1:].astype(float)/127.5-1; n3/=np.linalg.norm(n3); P=v.unproject(np.array([[U,V]]),np.array([r.z[int(V),int(U)]]),c)[0]; B=v.basis(c[3],c[4],c[6]); yy=np.array([0,0,1.])-n3*n3[2]; yy/=np.linalg.norm(yy); xx=np.cross(yy,n3); xx=xx if np.dot(xx,B[0])>0 else -xx
            w=int(M*1000/mm); h=int(w*.75); G=np.stack(np.meshgrid((np.arange(w)-w/2)*mm/1000,(h/2-np.arange(h))*mm/1000),-1).reshape(-1,2); uv,_=v.project(P+G[:,:1]*xx+G[:,1:]*yy,c); mp=(uv.reshape(h,w,2)-.5).astype(np.float32); cut=lambda i: cv2.remap(i,mp[...,0],mp[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
        if need: cv2.imwrite(fp,cut(u),[1,95])
        cv2.imwrite(f'{o}/{n}.jpg',cut(r.rgb),[1,95])
    print(s,flush=True)
e.close()
import shutil; shutil.rmtree('/tmp/vs%d'%os.getpid(),ignore_errors=True)
