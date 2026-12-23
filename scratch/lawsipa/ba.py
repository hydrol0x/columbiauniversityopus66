# Schur-complement bundle adjustment (video_match: runs far)
import sys,json,math,pickle,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; W=S+'lawsipa/'; P=json.load(open(S+'refvid/tour.poses.json')); F=json.load(open(S+'refvid/tour.fit.json'))
secs,tr=pickle.load(open(W+'tracks2.pkl','rb')); K=pickle.load(open(W+'sift.pkl','rb')); f=540/math.tan(math.radians(55.5)/2)
idx={s:i for i,s in enumerate(secs)}; C0=np.array([P[str(s)] for s in secs],float); c0=np.c_[C0[:,:3],np.radians(C0[:,[3,4,6]])]; c0[:,3]=np.unwrap(c0[:,3])*0+c0[:,3]
def basis(y,p,r):
    cy,sy,cp,sp=np.cos(y),np.sin(y),np.cos(p),np.sin(p); fw=np.stack([cy*cp,sy*cp,sp],-1); u=np.stack([sy*np.sin(r),-cy*np.sin(r),np.cos(r)],-1); s=np.cross(fw,u); s/=np.linalg.norm(s,axis=-1,keepdims=True); return fw,s,-np.cross(s,fw)
O=[(idx[s],t,*K[s][0][k]) for t,q in enumerate(tr) for s,k in q]; ci,ti,U,V=[np.array(x) for x in zip(*O)]; ci=ci.astype(int); ti=ti.astype(int); n=len(tr); m=len(secs)
def tri(c,keep):
    fw,R,D=basis(c[:,3],c[:,4],c[:,5]); k=np.nonzero(keep)[0]; d=fw[ci[k]]+R[ci[k]]*((U[k]-960)/f)[:,None]+D[ci[k]]*((V[k]-540)/f)[:,None]; d/=np.linalg.norm(d,axis=1,keepdims=True)
    A=np.zeros((n,3,3)); b=np.zeros((n,3)); I=np.eye(3)-d[:,:,None]*d[:,None,:]; np.add.at(A,ti[k],I); np.add.at(b,ti[k],np.einsum('nij,nj->ni',I,c[ci[k],:3])); return np.linalg.solve(A+1e-7*np.eye(3),(b+1e-7*c[:,:3].mean(0))[...,None])[...,0]
def pr(cc,XX):      # per observation
    fw,R,D=basis(cc[:,3],cc[:,4],cc[:,5]); q=XX-cc[:,:3]; z=(q*fw).sum(1); z=np.where(z<.2,.2,z); return np.stack([960+f*(q*R).sum(1)/z,540+f*(q*D).sum(1)/z],1)
good=np.array([(str(s) in F and F[str(s)][2]<7.5) for s in secs]); wp=np.c_[np.repeat(np.where(good,.25,1.5)[:,None],3,1),np.repeat(np.radians(np.where(good,.2,1.5))[:,None],3,1)]
c=c0.copy(); keep=np.ones(len(ci),bool); X=tri(c,keep); obs=np.stack([U,V],1)
def err(c,X): return np.linalg.norm(pr(c[ci],X[ti])-obs,axis=1)
def cost(c,X,keep,h): e=err(c,X)[keep]; return (h*h*np.log1p((e/h)**2)).sum()+(((c-c0)/wp)**2).sum()*9
print('start',np.median(err(c,X)))
for h,it,cut in ((60,25,200),(20,25,60),(6,25,20),(2,30,6),(1.2,30,4)):
    lam=1e-3; F0=cost(c,X,keep,h)
    for _ in range(it):
        k=np.nonzero(keep)[0]; a,b=ci[k],ti[k]; cc,XX=c[a],X[b]; p0=pr(cc,XX); r=p0-obs[k]; e=np.linalg.norm(r,axis=1); w=1/(1+(e/h)**2); Jc=np.zeros((len(k),2,6)); Jx=np.zeros((len(k),2,3)); 
        for q in range(6): d=cc.copy(); d[:,q]+=1e-5; Jc[:,:,q]=(pr(d,XX)-p0)/1e-5
        Jx=-Jc[:,:,:3]
        Hcc=np.zeros((m,6,6)); gc=np.zeros((m,6)); Hxx=np.zeros((n,3,3)); gx=np.zeros((n,3)); np.add.at(Hcc,a,np.einsum('n,nij,nik->njk',w,Jc,Jc)); np.add.at(gc,a,np.einsum('n,nij,ni->nj',w,Jc,r)); np.add.at(Hxx,b,np.einsum('n,nij,nik->njk',w,Jx,Jx)); np.add.at(gx,b,np.einsum('n,nij,ni->nj',w,Jx,r)); Wc=np.einsum('n,nij,nik->njk',w,Jc,Jx)
        q=9/wp**2; Hcc[:,range(6),range(6)]+=q; gc+=q*(c-c0)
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
Q={}
for i,s in enumerate(secs):
    k=keep&(ci==i); dd=c[i]-c0[i]; print(s,'n',k.sum(),'err',np.median(e[k]).round(2) if k.any() else '-','move',np.round(dd[:3],2),'turn',np.round(np.degrees(dd[3:]),2),'*' if good[i] else ''); Q[str(s)]=[*np.round(c[i,:3],4).tolist(),*np.round(np.degrees(c[i,3:5]),4).tolist(),55.5,round(float(np.degrees(c[i,5])),4)]
json.dump(Q,open(W+'poses_ba.json','w')); pickle.dump((secs,c,X,ci,ti,U,V,keep),open(W+'ba.pkl','wb'))
