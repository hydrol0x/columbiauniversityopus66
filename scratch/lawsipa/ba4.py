# Schur-complement bundle adjustment (video_match: runs far)
import sys,json,math,pickle,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; W=S+'lawsipa/'; P=json.load(open(S+'refvid/tour.poses.json')); F=json.load(open(S+'refvid/tour.fit.json'))
secs,tr=pickle.load(open(W+'tracks2.pkl','rb')); K=pickle.load(open(W+'sift.pkl','rb')); FOV=float(sys.argv[1]); DK=float(sys.argv[2]); TAG=sys.argv[3]; f=540/math.tan(math.radians(FOV)/2)
idx={s:i for i,s in enumerate(secs)}; C0=np.array([P[str(s)] for s in secs],float); c0=np.c_[C0[:,:3],np.radians(C0[:,[3,4,6]])]; c0[:,3]=np.unwrap(c0[:,3])*0+c0[:,3]
def basis(y,p,r):
    cy,sy,cp,sp=np.cos(y),np.sin(y),np.cos(p),np.sin(p); fw=np.stack([cy*cp,sy*cp,sp],-1); u=np.stack([sy*np.sin(r),-cy*np.sin(r),np.cos(r)],-1); s=np.cross(fw,u); s/=np.linalg.norm(s,axis=-1,keepdims=True); return fw,s,-np.cross(s,fw)
O=[(idx[s],t,*K[s][0][k],1.) for t,q in enumerate(tr) for s,k in q]; n=len(tr); SK=int(sys.argv[4]) if len(sys.argv)>4 else 1
if SK>1: O=[o for o in O if o[1]%SK==0]      # thin the far scenery
rg=np.random.default_rng(1)
for a,b,p,q,cf in pickle.load(open(W+'lo.pkl','rb')):
    if a not in idx or b not in idx: continue
    o=np.argsort(-cf+rg.random(len(cf))*.3); used={}; 
    for k in o:
        g=(int(p[k][0]//96),int(p[k][1]//72))
        if used.get(g,0)>=2: continue
        used[g]=used.get(g,0)+1; O.append((idx[a],n,*p[k],.4)); O.append((idx[b],n,*q[k],.4)); n+=1
ci,ti,U,V,SW=[np.array(x) for x in zip(*O)]; ci=ci.astype(int); ti=ti.astype(int); m=len(secs); print('observations',len(ci),'points',n)
r2=((U-960)**2+(V-540)**2)/1026.3**2; U=960+(U-960)*(1+DK*r2); V=540+(V-540)*(1+DK*r2)
def tri(c,keep):
    fw,R,D=basis(c[:,3],c[:,4],c[:,5]); k=np.nonzero(keep)[0]; d=fw[ci[k]]+R[ci[k]]*((U[k]-960)/f)[:,None]+D[ci[k]]*((V[k]-540)/f)[:,None]; d/=np.linalg.norm(d,axis=1,keepdims=True)
    A=np.zeros((n,3,3)); b=np.zeros((n,3)); I=np.eye(3)-d[:,:,None]*d[:,None,:]; np.add.at(A,ti[k],I); np.add.at(b,ti[k],np.einsum('nij,nj->ni',I,c[ci[k],:3])); return np.linalg.solve(A+1e-7*np.eye(3),(b+1e-7*c[:,:3].mean(0))[...,None])[...,0]
def pr(cc,XX):      # per observation
    fw,R,D=basis(cc[:,3],cc[:,4],cc[:,5]); q=XX-cc[:,:3]; z=(q*fw).sum(1); z=np.where(z<.2,.2,z); return np.stack([960+f*(q*R).sum(1)/z,540+f*(q*D).sum(1)/z],1)
good=np.array([(str(s) in F and F[str(s)][2]<7.5) for s in secs]); wp=np.c_[np.repeat(np.where(good,1.,2.5)[:,None],3,1),np.repeat(np.radians(np.where(good,1.,2.))[:,None],3,1)]
sys.path.insert(0,W); import lod2
PL=[]
for b,nm,sf in lod2.load((60,-140,340,120)):
    if b in (1076680,1059498,1083610): continue
    for ty,q in sf:
        if ty!='W' or len(q)<3: continue
        d=q-q[0]; i=np.argmax(np.hypot(d[:,0],d[:,1])); L=np.hypot(*d[i,:2]); 
        if L<3 or np.ptp(q[:,2])<4: continue
        e=np.array([d[i,0]/L,d[i,1]/L]); s=(q[:,:2]-q[0,:2])@e; PL.append((np.array([e[1],-e[0],0]),q[0],e,s.min(),s.max(),q[:,2].min(),q[:,2].max()))
print('walls',len(PL))
def planes(X,gate,seen):      # nearest wall plane or the deck: normal, offset, weight
    N=np.zeros((n,3)); d0=np.zeros(n); best=np.full(n,gate)
    for nn,p,e,a,b,z0,z1 in PL:
        s=(X[:,:2]-p[:2])@e; d=(X-p)@nn; k=(np.abs(d)<best)&(s>a-.2)&(s<b+.2)&(X[:,2]>z0)&(X[:,2]<z1+.5); best[k]=np.abs(d[k]); N[k]=nn; d0[k]=p@nn
    d=X[:,2]-48.4; k=(np.abs(d)<np.minimum(gate*.5,best))&(X[:,0]>121)&(X[:,0]<215)&(X[:,1]>-71)&(X[:,1]<20); N[k]=[0,0,1]; d0[k]=48.4
    return N,d0,(np.abs(N).sum(1)>0)&seen
ZE=50.0
c=c0.copy(); keep=np.ones(len(ci),bool); X=tri(c,keep); obs=np.stack([U,V],1)
def err(c,X): return np.linalg.norm(pr(c[ci],X[ti])-obs,axis=1)*SW
def cost(c,X,keep,h): e=err(c,X)[keep]; return (h*h*np.log1p((e/h)**2)).sum()+(((c-c0)/wp)**2).sum()*9+sum((2.*np.log1p((q/.08)**2)).sum()*9 for q in [((X*N).sum(1)-d0)[on]])+(((c[:,2]-ZE)/.12)**2).sum()*9
print('start',np.median(err(c,X)))
GATE={60:1.5,20:1.2,6:.9,2:.5,1.2:.3,1.1:.2,1.0:.15}
for h,it,cut in ((60,25,200),(20,25,60),(6,25,20),(2,30,6),(1.2,30,4),(1.1,25,4),(1.0,25,4)):
    seen=np.bincount(ti[keep],minlength=n)>=3; N,d0,on=planes(X,GATE[h],seen); print('on planes',on.sum(),'of',seen.sum(),'median off',np.median(np.abs((X*N).sum(1)-d0)[on]).round(3)); lam=1e-3; F0=cost(c,X,keep,h)
    for _ in range(it):
        k=np.nonzero(keep)[0]; a,b=ci[k],ti[k]; cc,XX=c[a],X[b]; p0=pr(cc,XX); r=p0-obs[k]; e=np.linalg.norm(r,axis=1); e=e*SW[k]; w=SW[k]**2/(1+(e/h)**2); Jc=np.zeros((len(k),2,6)); Jx=np.zeros((len(k),2,3)); 
        for q in range(6): d=cc.copy(); d[:,q]+=1e-5; Jc[:,:,q]=(pr(d,XX)-p0)/1e-5
        Jx=-Jc[:,:,:3]
        Hcc=np.zeros((m,6,6)); gc=np.zeros((m,6)); Hxx=np.zeros((n,3,3)); gx=np.zeros((n,3)); np.add.at(Hcc,a,np.einsum('n,nij,nik->njk',w,Jc,Jc)); np.add.at(gc,a,np.einsum('n,nij,ni->nj',w,Jc,r)); np.add.at(Hxx,b,np.einsum('n,nij,nik->njk',w,Jx,Jx)); np.add.at(gx,b,np.einsum('n,nij,ni->nj',w,Jx,r)); Wc=np.einsum('n,nij,nik->njk',w,Jc,Jx)
        dq=((X*N).sum(1)-d0)*on; wq=18/.08**2/(1+(dq/.08)**2)*on; Hxx+=(wq[:,None]*N)[:,:,None]*N[:,None,:]; gx+=(wq*dq)[:,None]*N; Hcc[:,2,2]+=9/.12**2; gc[:,2]+=9/.12**2*(c[:,2]-ZE); q=9/wp**2; Hcc[:,range(6),range(6)]+=q; gc+=q*(c-c0)
        for _t in range(6):
            H=Hcc.copy(); H[:,range(6),range(6)]*=1+lam; Hx=Hxx.copy(); Hx[:,range(3),range(3)]=Hx[:,range(3),range(3)]*(1+lam)+1e-6; Hi=np.linalg.inv(Hx)
            Sm=np.zeros((m*6,m*6)); 
            for i in range(m): Sm[6*i:6*i+6,6*i:6*i+6]=H[i]
            y=np.einsum('nij,njk->nik',Wc,Hi[b]); rhs=gc.copy(); np.add.at(rhs,a,-np.einsum('nij,nj->ni',y,gx[b])); o=np.argsort(b,kind='stable'); bs=b[o]; st=np.r_[0,np.nonzero(np.diff(bs))[0]+1,len(bs)]
            L=np.diff(st)
            for ln in np.unique(L):
                g=np.nonzero(L==ln)[0]; I=o[st[g][:,None]+np.arange(ln)]
                for u in range(ln):
                    for v_ in range(ln):
                        B=np.einsum('nij,nkj->nik',y[I[:,u]],Wc[I[:,v_]]); np.subtract.at(Sm.reshape(m,6,m,6).transpose(0,2,1,3),(a[I[:,u]],a[I[:,v_]]),B)
            dc=-np.linalg.solve(Sm,rhs.ravel()).reshape(m,6); t=gx.copy(); np.add.at(t,b,np.einsum('nij,ni->nj',Wc,dc[a])); dx=-np.einsum('nij,nj->ni',Hi,t); F1=cost(c+dc,X+dx,keep,h)
            if F1<F0: c,X,lam=c+dc,X+dx,lam*.3; break
            lam*=6
        else: break
        dF=F0-F1; F0=F1
        if dF<1e-4*F0: break
    e=err(c,X); X2=tri(c,keep); e2=err(c,X2); e=np.minimum(e,1e9); ok=e<cut; cnt=np.bincount(ti[ok],minlength=n); keep=ok&(cnt[ti]>=2); print(h,'median',np.median(e[keep]).round(3),'kept',keep.mean().round(3),flush=True)
dd=np.linalg.norm(X[ti]-c[ci,:3],axis=1); print('NEAR kept',((dd<12)&keep).sum(),'of',(dd<12).sum(),'median',np.median(e[(dd<12)&keep]).round(3)); print('FINAL',FOV,DK,'cost',round(cost(c,X,keep,1.0)/keep.sum(),4),'median',np.median(e[keep]).round(4),'inl',keep.sum(),'planes',on.sum())
Q={}
for i,s in enumerate(secs):
    k=keep&(ci==i); dd=c[i]-c0[i]; print(s,'n',k.sum(),'err',np.median(e[k]).round(2) if k.any() else '-','move',np.round(dd[:3],2),'turn',np.round(np.degrees(dd[3:]),2),'*' if good[i] else ''); Q[str(s)]=[*np.round(c[i,:3],4).tolist(),*np.round(np.degrees(c[i,3:5]),4).tolist(),FOV,round(float(np.degrees(c[i,5])),4)]
json.dump(Q,open(W+'poses_'+TAG+'.json','w')); pickle.dump((secs,c,X,ci,ti,U,V,keep),open(W+'ba_'+TAG+'.pkl','wb'))
