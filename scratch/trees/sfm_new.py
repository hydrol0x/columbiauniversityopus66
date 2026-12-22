"""Camera path of a stretch of the film from its own motion: corner tracks through the 30 fps video, bundle adjustment tied to the solved frames and to the model's walls and ground (rendered without trees).
sfm.py NAME T0 T1 [step=10 video frames per key frame]  -> NAME.npz (t, R, C, points, observations)"""
import sys,os,json,math,cv2,numpy as np,time
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a96b0cb63142c1c03'; B='/tmp/claude-0/s/948675706019/scratchpad/trees'
VID='/mnt/user-data/uploads/628b29af-b16c-4952-9b55-f7d5546a920e/columbiatour.mp4'; F=v.focal(v.FOV); FPS=30000/1001
v.R=B+'/frozen'; os.chdir(v.R); cv2.setNumThreads(2)
def und(p):
    d=(p-[320,180])/F; q=d.copy()
    for _ in range(15): r2=(q**2).sum(-1,keepdims=True); q=d/(1+v.K1*r2+v.K2*r2*r2)
    return q
def dist(q): r2=(q**2).sum(-1,keepdims=True); return q*(1+v.K1*r2+v.K2*r2*r2)*F+[320,180]
def gsky(im): return 175
def tracks(t0,t1,step,sub=2):
    """returns key frame times, and arrays (kf, track, x, y)"""
    cap=cv2.VideoCapture(VID); s0=int(t0)//2*2; fr=lambda s:int(round((s+.974)*FPS)); f0=fr(s0); cap.set(cv2.CAP_PROP_POS_FRAMES,f0); KS={fr(s)+j*step-f0 for s in range(s0,int(t1)+1,2) for j in range(int(60/step)) if s+j*step/FPS<=t1}; n=max(KS); prev=None; P=np.zeros((0,1,2),np.float32); ID=np.zeros(0,int); nid=0; obs=[]; kt=[]; grays=[]
    for i in range(n+1):
        ok,im=cap.read()
        if not ok: break
        if i%sub and i not in KS: continue
        g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
        if prev is not None and len(P):
            q,s,_=cv2.calcOpticalFlowPyrLK(prev,g,P,None,winSize=(15,15),maxLevel=4); b,s2,_=cv2.calcOpticalFlowPyrLK(g,prev,q,None,winSize=(15,15),maxLevel=4)
            k=(s[:,0]>0)&(s2[:,0]>0)&(np.abs(b-P).max(axis=(1,2))<.6)&(q[:,0,0]>4)&(q[:,0,0]<636)&(q[:,0,1]>4)&(q[:,0,1]<356)&~((q[:,0,0]>590)&(q[:,0,1]<32)); 
            if (f0+i)/FPS<46: k&=~((q[:,0,0]>85)&(q[:,0,0]<560)&(q[:,0,1]>262)&(q[:,0,1]<325))
            P=q[k]; ID=ID[k]
        if i in KS:
            m=np.full(g.shape,255,np.uint8); m[:32,590:]=0
            if t0*0+(f0+i)/FPS<46: m[262:325,85:560]=0
            if (f0+i)/FPS>2330: m[290:,:110]=0
            bl=cv2.blur((g>gsky(im)).astype(np.float32),(15,15)); bl[230:]=0; m[bl>.12]=0
            for p in P[:,0]: cv2.circle(m,(int(p[0]),int(p[1])),6,0,-1)
            c=cv2.goodFeaturesToTrack(g,max(0,1700-len(P)),.0035,6,mask=m,blockSize=5) if len(P)<1700 else None
            if c is not None: c=cv2.cornerSubPix(g,c,(3,3),(-1,-1),(3,15,.02)); P=np.concatenate([P,c]); ID=np.concatenate([ID,np.arange(nid,nid+len(c))]); nid+=len(c)
            k=len(kt); kt.append((f0+i)/FPS); obs.append(np.stack([np.full(len(P),k),ID,P[:,0,0],P[:,0,1]],1)); grays.append(im)
        prev=g
    return np.array(kt),np.concatenate(obs),grays
def rodr(w):
    th=np.linalg.norm(w,axis=-1); K=np.zeros(w.shape[:-1]+(3,3)); K[...,0,1]=-w[...,2]; K[...,0,2]=w[...,1]; K[...,1,0]=w[...,2]; K[...,1,2]=-w[...,0]; K[...,2,0]=-w[...,1]; K[...,2,1]=w[...,0]; t=np.maximum(th,1e-9)[...,None,None]; return np.eye(3)+np.sin(t)/t*K+(1-np.cos(t))/t**2*(K@K)
def ypr(R): f=R[2]; yaw=np.degrees(np.arctan2(f[1],f[0])); pit=np.degrees(np.arcsin(np.clip(f[2],-1,1))); b=v.basis(yaw,pit,0); return yaw,pit,np.degrees(np.arctan2(R[0]@b[1],R[0]@b[0]))
def tri(R,C,ci,pi,uv,w,n):
    d=np.concatenate([uv,np.ones((len(uv),1))],1); d=np.einsum('nji,nj->ni',R[ci],d); d/=np.linalg.norm(d,axis=1,keepdims=True); A=(np.eye(3)-d[:,:,None]*d[:,None,:])*w[:,None,None]; b=np.einsum('nij,nj->ni',A,C[ci]); M=np.zeros((n,3,3)); y=np.zeros((n,3)); np.add.at(M,pi,A); np.add.at(y,pi,b); return np.linalg.solve(M+np.eye(3)*1e-7,(y+0)[...,None])[...,0]
def ba(R,C,X,ci,pi,uv,prior,plane=None,iters=25,sig=1.2,verbose=True,smooth=.0,fix=None):
    """uv normalised image coordinates; prior: (index, C0, R0, sigma pos, sigma rot) per anchored frame; plane: (point, n, d, weight) pulls points onto the model"""
    nc,nx=len(R),len(X); lam=1e-3; s=sig/F
    def resid(R,C,X):
        q=np.einsum('nij,nj->ni',R[ci],X[pi]-C[ci]); z=q[:,2]; bad=z<.3; z=np.where(bad,.3,z); r=q[:,:2]/z[:,None]-uv; return q,z,r,bad
    def cost(R,C,X):
        q,z,r,bad=resid(R,C,X); c=np.log1p((r**2).sum(1)/s**2); c[bad]=8; t=c.sum()
        for i,C0,R0,sp,sr in prior: e=(C[i]-C0)/sp; t+=(e**2).sum(); D=R[i]@R0.T; a=np.array([D[2,1]-D[1,2],D[0,2]-D[2,0],D[1,0]-D[0,1]])/2/sr; t+=(a**2).sum()
        if plane is not None: p,n,d,w=plane; e=(np.einsum('ni,ni->n',n,X[p])-d); t+=(w*np.log1p((e/.15)**2)).sum()
        if smooth: a=C[2:]-2*C[1:-1]+C[:-2]; t+=((a/smooth)**2).sum()
        if fix is not None:
            q=np.einsum('nij,nj->ni',R[fix[0]],fix[1]-C[fix[0]]); zz=np.maximum(q[:,2],.3); e=q[:,:2]/zz[:,None]-fix[2]; t+=(fix[3]*np.log1p((e**2).sum(1)/(2.2/F)**2)).sum()
        return t
    c0=cost(R,C,X)
    for it in range(iters):
        q,z,r,bad=resid(R,C,X); w=1/s**2/(1+(r**2).sum(1)/s**2); w[bad]=0; iz=1/z; Jq=np.zeros((len(z),2,3)); Jq[:,0,0]=iz; Jq[:,1,1]=iz; Jq[:,0,2]=-q[:,0]*iz*iz; Jq[:,1,2]=-q[:,1]*iz*iz
        Jx=Jq@R[ci]; K=np.zeros((len(z),3,3)); K[:,0,1]=q[:,2]; K[:,0,2]=-q[:,1]; K[:,1,0]=-q[:,2]; K[:,1,2]=q[:,0]; K[:,2,0]=q[:,1]; K[:,2,1]=-q[:,0]   # d(exp(w)q)/dw = -[q]x
        Jc=np.concatenate([-Jx,Jq@K],2); wJc=Jc*w[:,None,None]; U=np.zeros((nc,6,6)); np.add.at(U,ci,np.einsum('nki,nkj->nij',wJc,Jc)); gc=np.zeros((nc,6)); np.add.at(gc,ci,np.einsum('nki,nk->ni',wJc,r))
        V=np.zeros((nx,3,3)); np.add.at(V,pi,np.einsum('nki,nkj->nij',Jx*w[:,None,None],Jx)); gx=np.zeros((nx,3)); np.add.at(gx,pi,np.einsum('nki,nk->ni',Jx*w[:,None,None],r)); Wm=np.einsum('nki,nkj->nij',wJc,Jx)
        S=np.zeros((nc*6,nc*6)); g=gc.copy()
        if fix is not None:
            fc,fp,fu,fw=fix; q=np.einsum('nij,nj->ni',R[fc],fp-C[fc]); zz=np.maximum(q[:,2],.3); e=q[:,:2]/zz[:,None]-fu; s2=(2.2/F)**2; ww=fw/s2/(1+(e**2).sum(1)/s2); iz=1/zz; J=np.zeros((len(zz),2,3)); J[:,0,0]=iz; J[:,1,1]=iz; J[:,0,2]=-q[:,0]*iz*iz; J[:,1,2]=-q[:,1]*iz*iz
            K2_=np.zeros((len(zz),3,3)); K2_[:,0,1]=q[:,2]; K2_[:,0,2]=-q[:,1]; K2_[:,1,0]=-q[:,2]; K2_[:,1,2]=q[:,0]; K2_[:,2,0]=q[:,1]; K2_[:,2,1]=-q[:,0]; Jf=np.concatenate([-J@R[fc],J@K2_],2); np.add.at(U,fc,np.einsum('n,nki,nkj->nij',ww,Jf,Jf)); np.add.at(g,fc,np.einsum('n,nki,nk->ni',ww,Jf,e))
        for i,C0,R0,sp,sr in prior: U[i,:3,:3]+=np.eye(3)/sp**2; g[i,:3]+=(C[i]-C0)/sp**2; D=R[i]@R0.T; a=np.array([D[2,1]-D[1,2],D[0,2]-D[2,0],D[1,0]-D[0,1]])/2; U[i,3:,3:]+=np.eye(3)/sr**2; g[i,3:]+=a/sr**2
        if plane is not None: p,n,d,wp=plane; e=(np.einsum('ni,ni->n',n,X[p])-d); ww=wp/.15**2/(1+(e/.15)**2); np.add.at(V,p,n[:,:,None]*n[:,None,:]*ww[:,None,None]); np.add.at(gx,p,n*(e*ww)[:,None])
        if smooth:
            for k in range(3):
                for i in range(nc-2):
                    a=(C[i+2,k]-2*C[i+1,k]+C[i,k])/smooth**2; ix=[i*6+k,(i+1)*6+k,(i+2)*6+k]; h=np.array([1,-2,1.]); S[np.ix_(ix,ix)]+=np.outer(h,h)/smooth**2; g[i,k]+=a; g[i+1,k]-=2*a; g[i+2,k]+=a
        ok=False
        for _ in range(7):
            Vi=np.linalg.inv(V+np.eye(3)*(1e-6)+lam*V*np.eye(3)); Y=np.einsum('nij,njk->nik',Wm,Vi[pi]); A=S.copy(); b=g.copy(); np.add.at(b,ci,-np.einsum('nij,nj->ni',Y,gx[pi]))
            idx=np.arange(nc)
            for i in idx: A[i*6:i*6+6,i*6:i*6+6]+=U[i]+lam*np.diag(np.diag(U[i]))+np.eye(6)*1e-3
            # Schur complement: pairs of observations of the same point
            o=PAIR; np.add.at(A.reshape(-1),((ci[o[0]]*6)[:,None,None]+np.arange(6)[None,:,None])*nc*6+(ci[o[1]]*6)[:,None,None]+np.arange(6)[None,None,:],-np.einsum('nij,nkj->nik',Y[o[0]],Wm[o[1]]))
            dc=-np.linalg.solve(A,b.reshape(-1)).reshape(nc,6); t=gx.copy(); np.add.at(t,pi,np.einsum('nji,nj->ni',Wm,dc[ci])); dx=-np.einsum('nij,nj->ni',Vi,t)
            R2=rodr(dc[:,3:])@R; C2=C+dc[:,:3]; X2=X+dx; c1=cost(R2,C2,X2)
            if c1<c0: ok=True; break
            lam*=6
        if not ok: break
        gain=(c0-c1)/c0; R,C,X,c0=R2,C2,X2,c1; lam=max(lam*.25,1e-7)
        if gain<1e-4: break
    q,z,r,bad=resid(R,C,X); e=np.sqrt((r**2).sum(1))*F; e[bad]=99
    if verbose: print('  ba %d its, cost %.0f, median %.2f px, inliers(<2px) %.2f'%(it+1,c0,np.median(e),(e<2).mean()),flush=True)
    return R,C,X,e
PAIR=None
def pairs(pi):
    global PAIR; o=np.argsort(pi,kind='stable'); p=pi[o]; st=np.r_[0,np.nonzero(np.diff(p))[0]+1,len(p)]; n=np.diff(st); A=[];Bb=[]
    for m in np.unique(n): s=st[:-1][n==m]; i,j=np.meshgrid(np.arange(m),np.arange(m),indexing='ij'); A.append((s[:,None]+i.ravel()).ravel()); Bb.append((s[:,None]+j.ravel()).ravel())
    PAIR=(o[np.concatenate(A)],o[np.concatenate(Bb)])
def thin(ob,n,per=170,most=14):
    o=np.argsort(ob[:,1],kind='stable'); ob=ob[o]; ids=ob[:,1].astype(int); st=np.r_[0,np.nonzero(np.diff(ids))[0]+1,len(ids)]; L=np.diff(st); rng=np.random.default_rng(1); cnt=np.zeros((n,8)); keep=[]
    for j in np.argsort(-L+rng.random(len(L))*2):
        a=np.arange(st[j],st[j+1]); k=ob[a,0].astype(int); q=(ob[a,2]//160).astype(int)+4*(ob[a,3]>170)
        if (cnt[k,q]>=per/8).mean()>.5: continue
        if len(a)>most: a=a[np.linspace(0,len(a)-1,most).round().astype(int)]
        np.add.at(cnt,(ob[a,0].astype(int),(ob[a,2]//160).astype(int)+4*(ob[a,3]>170)),1); keep.append(a)
    return ob[np.concatenate(keep)]
def run(name,t0,t1,step=10,model=True,anchors=None):
    T0=time.time(); cf=f'{B}/trk_{name}.npz'
    if os.path.exists(cf): z=np.load(cf); kt,ob=z['kt'],z['ob']
    else: kt,ob,_=tracks(t0,t1,step); np.savez_compressed(cf,kt=kt,ob=ob)
    n=len(kt); c=np.bincount(ob[:,1].astype(int)); keep=c[ob[:,1].astype(int)]>=4; ob=ob[keep]; ob=thin(ob,n); _,pi=np.unique(ob[:,1],return_inverse=True); ci=ob[:,0].astype(int); uv=und(ob[:,2:4]); print('%d key frames, %d tracks, %d observations, %.0f s'%(n,pi.max()+1,len(ob),time.time()-T0),flush=True)
    K=json.load(open(W+'/poses_mine.json')); an=[]
    for s in K:
        if kt[0]-.05<=int(s)+OFF<=kt[-1]+.05 and (anchors is None or s in anchors): i=int(np.argmin(np.abs(kt-int(s)-OFF))); an.append((i,np.array(K[s][:3]),v.basis(K[s][3],K[s][4],K[s][6]),s))
    an.sort(key=lambda q:q[0]); print('anchors',[q[3] for q in an])
    # relative rotations from the tracks
    Rl=[np.eye(3)]; by=[dict(zip(pi[ci==k],np.nonzero(ci==k)[0])) for k in range(n)]
    for k in range(1,n):
        a=[(by[k-1][p],by[k][p]) for p in by[k] if p in by[k-1]]
        if len(a)<12: Rl.append(np.eye(3)); print('few tracks at',kt[k]); continue
        a=np.array(a); E,m=cv2.findEssentialMat(uv[a[:,0]],uv[a[:,1]],np.eye(3),cv2.RANSAC,.999,1./F); r=cv2.recoverPose(E[:3],uv[a[:,0]],uv[a[:,1]],np.eye(3),mask=m)[1] if E is not None else np.eye(3)
        # a pure rotation explains far points: choose it when it fits as well
        H=np.linalg.svd(np.einsum('ni,nj->ij',np.c_[uv[a[:,1]],np.ones(len(a))]/np.linalg.norm(np.c_[uv[a[:,1]],np.ones(len(a))],axis=1)[:,None],np.c_[uv[a[:,0]],np.ones(len(a))]/np.linalg.norm(np.c_[uv[a[:,0]],np.ones(len(a))],axis=1)[:,None])); r2=H[0]@np.diag([1,1,np.linalg.det(H[0]@H[2])])@H[2]
        if np.degrees(np.arccos(np.clip((np.trace(r@r2.T)-1)/2,-1,1)))>4: r=r2
        Rl.append(r)
    R=np.zeros((n,3,3)); C=np.zeros((n,3)); ks=[q[0] for q in an]
    for j,(i,C0,R0,_) in enumerate(an): R[i]=R0; C[i]=C0
    for j in range(len(an)-1):
        i,k=ks[j],ks[j+1]; Q=R[i].copy(); L=[Q]
        for m in range(i+1,k+1): Q=Rl[m]@Q; L.append(Q)
        E=R[k]@Q.T; w,_=cv2.Rodrigues(E); print('  %s-%s rotation drift %.1f deg over %.1f s'%(an[j][3],an[j+1][3],np.degrees(np.linalg.norm(w)),kt[k]-kt[i]))
        for m in range(i+1,k): f=(m-i)/(k-i); R[m]=rodr(w.ravel()*f)@L[m-i]; C[m]=C[i]*(1-f)+C[k]*f
    for m in range(ks[0]-1,-1,-1): R[m]=Rl[m+1].T@R[m+1]; C[m]=C[m+1]
    for m in range(ks[-1]+1,n): R[m]=Rl[m]@R[m-1]; C[m]=C[m-1]
    nx=pi.max()+1; pairs(pi); X=tri(R,C,ci,pi,uv,np.ones(len(pi)),nx); dep=np.einsum('nij,nj->ni',R[ci],X[pi]-C[ci])[:,2]; 
    bad=np.unique(pi[(dep<.5)|(dep>400)]); X[bad]=0
    for p in bad: o=np.nonzero(pi==p)[0][0]; X[p]=C[ci[o]]+R[ci[o]].T@np.r_[uv[o],1]*15
    pr=lambda sp,sr:[(i,C0,R0,sp,sr) for i,C0,R0,_ in an]
    pr=lambda k,sr:[(i,C0,R0,SG.get(s,.5)*k,sr*(1 if SG.get(s,.5)<.4 else 3)) for i,C0,R0,s in an]
    for sig,sp,sr in ((8,.5,.01),(3,.7,.012),(1.5,1.,.02)): R,C,X,e=ba(R,C,X,ci,pi,uv,pr(sp,sr),sig=sig,smooth=.08,iters=60)
    for i,C0,R0,s in an: print('   anchor %s moved %.2f m (%s) turned %.2f deg'%(s,np.linalg.norm(C[i]-C0),np.round(C[i]-C0,2),np.degrees(np.linalg.norm(cv2.Rodrigues(R[i]@R0.T)[0]))))
    if model:
        np.savez(f'{B}/pre_{name}.npz',R=R,C=C,X=X)
        eng=v.Engine(B+'/vmS%d'%os.getpid(),tex=256,frames=1,env=None) if False else None
        os.environ['NOTREES']='1'; eng=v.Engine(B+'/vmS%d'%os.getpid(),tex=256,frames=1); ev=[q for q in range(n) if abs((kt[q]-OFF)/2-round((kt[q]-OFF)/2))<.02]; pick=ev if len(ev)<22 else ev[::2]
        fix=None
        def frame_at(t): return cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(int(round(t-OFF))//2+1))
        def vcam(w): q=w.cam.copy(); q[3]=math.degrees(q[3]); q[4]=math.degrees(q[4]); q[6]=math.degrees(q[6]); return q
        for rnd in range(3):
            P=[];N=[];D=[];Wt=[]; FC=[];FP=[];FU=[]
            for i in pick:
                y,p,r=ypr(R[i]); vw=eng.shot('m',[*C[i],y,p,v.FOV,r]); o=np.nonzero(ci==i)[0]; q=np.einsum('ij,nj->ni',R[i],X[pi[o]]-C[i]); good=(q[:,2]>.5)&(e[o]<2); o=o[good]; q=q[good]; px=q[:,:2]/q[:,2:]*F+[320,180]; xi=px.round().astype(int); m=(xi[:,0]>1)&(xi[:,0]<638)&(xi[:,1]>1)&(xi[:,1]<358); o=o[m]; q=q[m]; px=px[m]; xi=xi[m]; z=vw.z[xi[:,1],xi[:,0]]; nn=vw.id[xi[:,1],xi[:,0],1:].astype(float)/127.5-1; nl=np.linalg.norm(nn,axis=1); g=(z>.5)&(z<150)&(nl>.8)&(nl<1.2); z4=np.stack([vw.z[xi[:,1]+a,xi[:,0]+b] for a,b in ((0,1),(1,0),(0,-1),(-1,0))]); g&=(np.abs(z4-z).max(0)<.06*z+.05)
                if rnd<2 and (rnd or list(pick).index(i)%1==0):
                    a,b,c=v.match(vw.rgb,frame_at(kt[i]))
                    if len(a):
                        xi2,yi2=np.clip(a.astype(int),0,[639,359]).T; za=vw.z[yi2,xi2]; ok=(za>.5)&(za<250); Pw=v.unproject(a[ok],za[ok],vcam(vw)); ub=und(b[ok]); q2=(Pw-C[i])@R[i].T; e2=np.linalg.norm(q2[:,:2]/np.maximum(q2[:,2:],.3)-ub,axis=1)*F; med=np.median(e2) if len(e2) else 99; g2=e2<max((40,14)[rnd],0); 
                        if g2.sum()>25: FC.append(np.full(g2.sum(),i)); FP.append(Pw[g2]); FU.append(ub[g2])
                        print('    %.1f s: %d matches with the model, %d kept, median %.1f px'%(kt[i]-OFF,ok.sum(),g2.sum(),med),flush=True)
                o,px,z,nn=o[g],px[g],z[g],nn[g]/nl[g][:,None]; Pm=C[i]+(np.c_[(px-[320,180])/F,np.ones(len(px))]*z[:,None])@R[i]; dd=(nn*Pm).sum(1); e1=(nn*X[pi[o]]).sum(1)-dd; lim=(1.6,.9,.5)[rnd]; g=np.abs(e1)<lim*(1+z/40); P.append(pi[o][g]); N.append(nn[g]); D.append(dd[g]); Wt.append(np.full(g.sum(),(.5,1,2)[rnd]))
            pl=(np.concatenate(P),np.concatenate(N),np.concatenate(D),np.concatenate(Wt)); print('  round %d: %d points tied to the model'%(rnd,len(pl[0])))
            if FC: fix=(np.concatenate(FC),np.concatenate(FP),np.concatenate(FU),np.concatenate([np.full(len(q),min(4.,900./len(q))) for q in FC]))
            R,C,X,e=ba(R,C,X,ci,pi,uv,pr((1.,2.,3.)[rnd],(.02,.04,.06)[rnd]),plane=pl,fix=fix,sig=(2.,1.5,1.2)[rnd],smooth=.08,iters=40); r=np.einsum('ni,ni->n',pl[1],X[pl[0]])-pl[2]; print('  model residual median %.3f m'%np.median(np.abs(r)))
        rows=[]
        for i in [q for q in range(n) if abs((kt[q]-OFF)/2-round((kt[q]-OFF)/2))<.02][::3]:
            y,p,r=ypr(R[i]); vw=eng.shot('m',[*C[i],y,p,v.FOV,r]); u=v.undistort(cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(int(round(kt[i]-OFF))//2+1)),v.FOV,v.K1); o=v.overlay(u,vw); cv2.putText(o,str(int(round(kt[i]-OFF))),(6,22),0,.7,(0,255,255),2); rows.append(o)
        while len(rows)%3: rows.append(rows[0]*0)
        cv2.imwrite(f'{B}/ov_{name}.jpg',np.vstack([np.hstack(rows[k:k+3]) for k in range(0,len(rows),3)]))
        eng.close()
        for i,C0,R0,s in an: print('   anchor %s moved %.2f m (%s) turned %.2f deg'%(s,np.linalg.norm(C[i]-C0),np.round(C[i]-C0,2),np.degrees(np.linalg.norm(cv2.Rodrigues(R[i]@R0.T)[0]))))
    ne=np.bincount(pi,e,nx)/np.bincount(pi,minlength=nx); cnt=np.bincount(pi,minlength=nx); d=np.einsum('nji,nj->ni',R[ci],np.c_[uv,np.ones(len(uv))]); d/=np.linalg.norm(d,axis=1,keepdims=True); md=np.zeros((nx,3)); np.add.at(md,pi,d); par=np.degrees(np.arccos(np.clip(np.linalg.norm(md,axis=1)/cnt,0,1)))      # spread of viewing directions
    np.savez_compressed(f'{B}/sfm_{name}.npz',t=kt,R=R,C=C,X=X,err=ne,par=par,cnt=cnt,ci=ci,pi=pi,px=ob[:,2:4]); print('done %.0f s'%(time.time()-T0))
OFF=.974; SG={}
if __name__=='__main__':
    a=sys.argv; SG.update({q.split(':')[0]:float(q.split(':')[1]) for q in a if ':' in q}); run(a[1],float(a[2]),float(a[3]),15,model='nomodel' not in a)
