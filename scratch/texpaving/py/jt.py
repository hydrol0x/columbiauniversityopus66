"""jt.py OUT FILE [render] : same square metre, film | ours; joint darkness (share of light lost against the faces) and contrast per size. FILE: sec x y"""
import sys,os,json,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v; X=S+'texpaving/'; O=sys.argv[1]; os.makedirs(O,exist_ok=True)
P=json.load(open(S+'refvid/tour.poses.json')); z=np.load(S+'refvid/index.npz'); ss=list(z['tour_s']); Q=z['tour_x']; mm=2.; N=600; e=None; R=[]; I=[]
for l in open(sys.argv[2]):
    if not l.strip(): continue
    s,x,y=l.split()[:3]; x,y=float(x),float(y); F.lens('tour'); F.size(3840,2160); im=F.film('tour',s); c=P[s]; q=Q[ss.index(int(s))].reshape(-1,3); q=q[np.isfinite(q[:,0])]; zz=np.median(q[np.argsort(np.hypot(q[:,0]-x,q[:,1]-y))[:9],2])
    if e is None: e=v.Engine('/tmp/jt%d'%os.getpid(),tex=2048,frames=14)
    r=e.shot('s',c,F.preset('tour',s)); g=np.stack(np.meshgrid((np.arange(N)-N/2)*mm/1000,(N/2-np.arange(N))*mm/1000),-1).reshape(-1,2); uv,_=v.project(np.c_[x+g[:,0],y+g[:,1],np.full(len(g),zz)],c); m=(uv.reshape(N,N,2)-.5).astype(np.float32); ok=(m[...,0]>4)&(m[...,0]<3835)&(m[...,1]>4)&(m[...,1]<2155)
    ys,xs=np.nonzero(ok); 
    A=[cv2.remap(i,m[...,0],m[...,1],cv2.INTER_CUBIC) for i in (im,r.rgb)]; row=[]
    for o in A:
        L=((o.astype(np.float32)/255+.055)/1.055)**2.4; L=L@np.array([.0722,.7152,.2126],np.float32); k=ok.astype(np.float32); bl=lambda t,a:cv2.GaussianBlur(t*k,(0,0),a)/np.maximum(cv2.GaussianBlur(k,(0,0),a),1e-3); M=bl(L,60); n=L/M; kk=cv2.erode(ok.astype(np.uint8),np.ones((9,9)))>0; f=np.percentile(n[kk],75); d=np.clip(1-n/f,0,1); d=np.where(d>.10,d,0)[kk].mean(); b=[n]+[bl(n,a) for a in (2,4,8,16,32)]; row.append([d,np.percentile(n[kk],2)/f]+[float((b[i]-b[i+1])[kk].std()) for i in range(5)])
    row=np.array(row); R.append(row); print(s,'dark share film %.3f ours %.3f | darkest 2%% film %.2f ours %.2f | film/ours contrast'%(row[0,0],row[1,0],row[0,1],row[1,1]),(row[0,2:]/row[1,2:]).round(2),flush=True)
    gain=np.median(A[0][ok].astype(float))/max(1,np.median(A[1][ok].astype(float))); A[1]=np.clip(A[1]*gain,0,255).astype(np.uint8); cv2.putText(A[0],f'{s} E{x:.0f} N{y:.0f}',(6,24),0,.8,(0,255,255),2); I.append(np.hstack(A)); 
e.close(); R=np.array(R); print('mean dark share',R[:,:,0].mean(0).round(3),'darkest',R[:,:,1].mean(0).round(2),'film/ours',(R[:,0,2:].mean(0)/R[:,1,2:].mean(0)).round(2)); I+= [I[0]*0]*(-len(I)%3); cv2.imwrite(O+'/jt.jpg',np.vstack([np.hstack(I[i:i+3]) for i in range(0,len(I),3)]),[1,90])
