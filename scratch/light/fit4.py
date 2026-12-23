from post import *
import sys
Z=dict(np.load(S+'samp4.npz')); names=list(Z.pop('names')); rng=np.random.default_rng(1)
CAMZ={int(os.path.basename(f)[:4]):float(np.load(f)['cam'][2]) for f in glob.glob(S+'d0/*.npz')}
srgb=lambda x:np.where(x<.0031308,x*12.92,1.055*np.maximum(x,1e-9)**(1/2.4)-.055)
bad=[names.index(n) for n in ('GLASS','CURTAINWALL','LITROOM','GLOBE','LAMPGLOW','WATER','CITYWALL') if n in names]
Z['y']=srgb(Z['film']); lam=np.maximum(Z['hdr']-Z['nl'],0)
camz=np.array([CAMZ[s] for s in Z['s']]); f0=1-np.exp(-.00015*Z['z']*np.exp(-np.maximum(camz-20,-20)*.008)); Z['f0']=f0
FC={}
for s in np.unique(Z['s']): k=(Z['s']==s)&(Z['z']>150)&(Z['kind']==2)&(f0>.015); FC[s]=np.median((Z['hdr'][k]-Z['nf'][k]*(1-f0[k,None]))/f0[k,None],0) if k.sum()>20 else None
good=[v for v in FC.values() if v is not None]; Z['fc']=np.array([FC[s] if FC[s] is not None else np.median(good,0) for s in Z['s']])
ok=(Z['kind']==2)&(Z['fr']>.7)&Z['dok']&Z['ok']&(Z['z']<600)&~np.isin(Z['m'],bad)&(Z['y'].max(-1)<.97)&(Z['em'].max(-1)<.02)&(Z['m']>=0)&(Z['fsd']<.10)&((Z['cf']>.45)|((np.abs(Z['nz'])>.9)&(Z['fsd']<.035)&(Z['cf']>.2)))
print('blocks',ok.sum(),'of',len(ok))
ix=[]; wt=[]
for s in np.unique(Z['s']):
    k=np.nonzero(ok&(Z['s']==s))[0]
    if len(k)<120: continue
    ms,c=np.unique(Z['m'][k],return_counts=True); p=1/np.sqrt(c[np.searchsorted(ms,Z['m'][k])]); lb=np.floor(np.log2(Z['hdr'][k]@Lw)).astype(int); lb-=lb.min(); p=p/np.sqrt(np.bincount(lb)[lb]); n=min(len(k),600); j=rng.choice(len(k),n,replace=False,p=p/p.sum()); ix.append(k[j]); wt.append(np.ones(n))
ix=np.concatenate(ix); D={k:v[ix] for k,v in Z.items() if len(v)==len(ok)}; lam=lam[ix]; N=len(ix); fs,fi=np.unique(D['s'],return_inverse=True); cs,ci=np.unique(D['m'],return_inverse=True); print(N,'samples',len(fs),'frames',len(cs),'classes')
X0,NK=-8.,15    # curve knots every EV from -8 to +6 (log2 of exposed light, 0 = mid grey .18 after exposure)
def curve(t,k): v=np.cumsum(np.concatenate([[k[0]],np.exp(k[1:])])); x=np.clip(t-X0,0,NK-1.001); i=x.astype(int); a=x-i; return v[i]*(1-a)+v[i+1]*a
LEV=[1,2,3,4,5]
def unpack(p): g=p[:G0]; return g,p[G0:G0+3*len(fs)].reshape(-1,3),p[G0+3*len(fs):].reshape(-1,3)
G0=NK+1+1+1+1+3   # knots, sat, haze, lamps, ao, veil(3: small, mid, wide)
def fwd(g,E,C):
    sat,hz,lp,ao=g[NK:NK+4]; ve=np.maximum(g[NK+4:NK+7],0); f=1-(1-D['f0'])**max(hz,0)
    c=np.maximum(D['nf']+(lp-1)*lam,1e-5)*np.exp(C)*(np.maximum(D['ga']*D['ao'],.03)**ao)[:,None]; c=c*(1-f[:,None])+D['fc']*f[:,None]
    v=ve[0]*(D['V'][:,1]+D['V'][:,2])/2+ve[1]*(D['V'][:,3]+D['V'][:,4])/2+ve[2]*D['V'][:,5]; c=(c+v)*np.exp(E)*np.exp2(-D['lum'])[:,None]*(1-VG*D['r2'])[:,None]
    l=(c@Lw)[:,None]; c=np.maximum(l+(c-l)*sat,l*.02); return curve(np.log2(np.maximum(c,1e-7)/.18),g[:NK])
VG=.22
def init():
    kn=np.array([srgb(np.clip(2.**(X0+i)*.18,0,1)) for i in range(NK)]); kn=np.minimum(kn,.98+.002*np.arange(NK)); k=np.r_[kn[0],np.log(np.maximum(np.diff(kn),1e-3))]; return np.r_[k,1.15,1,1,0,.03,.03,.05]
def solve(train,free,g0,it=30,sc=.05,verbose=0,E0=None,C0=None):
    g=g0.copy(); E=np.full((len(fs),3),-1.6) if E0 is None else E0.copy(); C=np.zeros((len(cs),3)) if C0 is None else C0.copy(); lamb=1e-2; free=np.array(free); w0=1/np.sqrt(np.bincount(fi*1000+ci)[fi*1000+ci]); w0=w0/w0.mean()
    pr=lambda g,E,C:(C**2).sum()/.30**2*PW+(np.diff(g[1:NK],2)**2).sum()*SM+(np.maximum(0,-g[NK+4:])**2).sum()*1e6
    def cost(r,g,E,C): q=(r**2).sum(1)/sc**2; return (w0*tr*np.log1p(q)).sum()*sc**2/sc**2+pr(g,E,C)
    tr=np.where(np.isin(fs,train)[fi],1.,1e-9)*1.; tr_all=1.
    y=D['y']; r=fwd(g,E[fi],C[ci])-y; J0=cost(r,g,E,C); nG=len(free); nE=3*len(fs); nC=3*len(cs)
    for t in range(it):
        w=w0*tr/(1+(r**2).sum(1)/sc**2)/sc**2; jac=[]
        for j in free: h=1e-3; gg=g.copy(); gg[j]+=h; jac.append((fwd(gg,E[fi],C[ci])-y-r)/h)
        dE=[];dC=[]
        for j in range(3): e=E[fi].copy(); e[:,j]+=1e-3; dE.append((fwd(g,e,C[ci])-y-r)/1e-3); c=C[ci].copy(); c[:,j]+=1e-3; dC.append((fwd(g,E[fi],c)-y-r)/1e-3)
        n=nG+nE+nC; A=np.zeros((n,n)); b=np.zeros(n); JG=np.stack(jac,-1) if nG else np.zeros((N,3,0)); JE=np.stack(dE,-1); JC=np.stack(dC,-1)
        A[:nG,:nG]=np.einsum('i,ija,ijb->ab',w,JG,JG); b[:nG]=np.einsum('i,ija,ij->a',w,JG,r)
        def acc(J,K,ia,ib,na,nb): H=np.einsum('i,ija,ijb->iab',w,J,K); o=np.zeros((na,nb,3,3)); np.add.at(o,(ia,ib),H); return o.transpose(0,2,1,3).reshape(3*na,3*nb)
        A[nG:nG+nE,nG:nG+nE]=acc(JE,JE,fi,fi,len(fs),len(fs)); A[nG+nE:,nG+nE:]=acc(JC,JC,ci,ci,len(cs),len(cs)); q=acc(JE,JC,fi,ci,len(fs),len(cs)); A[nG:nG+nE,nG+nE:]=q; A[nG+nE:,nG:nG+nE]=q.T
        H=np.einsum('i,ija,ijb->iab',w,JG,JE); o=np.zeros((len(fs),nG,3)); np.add.at(o,fi,H); o=o.transpose(1,0,2).reshape(nG,-1); A[:nG,nG:nG+nE]=o; A[nG:nG+nE,:nG]=o.T
        H=np.einsum('i,ija,ijb->iab',w,JG,JC); o=np.zeros((len(cs),nG,3)); np.add.at(o,ci,H); o=o.transpose(1,0,2).reshape(nG,-1); A[:nG,nG+nE:]=o; A[nG+nE:,:nG]=o.T
        o=np.zeros((len(fs),3)); np.add.at(o,fi,np.einsum('i,ija,ij->ia',w,JE,r)); b[nG:nG+nE]=o.ravel(); o=np.zeros((len(cs),3)); np.add.at(o,ci,np.einsum('i,ija,ij->ia',w,JC,r)); b[nG+nE:]=o.ravel()
        d=np.arange(nG+nE,n); A[d,d]+=PW/.09; b[d]+=PW/.09*C.ravel(); d=np.arange(nG+nE); A[d,d]+=1e-6
        # smooth knots
        for a in range(1,NK-2):
            I=[a,a+1,a+2]; co=[1,-2,1]; e=sum(co[z]*g[I[z]] for z in range(3)); pos=[np.nonzero(free==i)[0] for i in I]
            for z1 in range(3):
                if len(pos[z1]): b[pos[z1][0]]+=SM*co[z1]*e
                for z2 in range(3):
                    if len(pos[z1]) and len(pos[z2]): A[pos[z1][0],pos[z2][0]]+=SM*co[z1]*co[z2]
        done=False
        for _ in range(8):
            s=-np.linalg.solve(A+lamb*np.diag(np.diag(A)+1e-9),b); g2=g.copy(); g2[free]+=s[:nG]; g2[NK+4:]=np.maximum(g2[NK+4:],0); g2[NK+1:NK+3]=np.maximum(g2[NK+1:NK+3],0); E2=E+np.clip(s[nG:nG+nE],-1,1).reshape(-1,3); C2=C+s[nG+nE:].reshape(-1,3); r2=fwd(g2,E2[fi],C2[ci])-y; J1=cost(r2,g2,E2,C2)
            if J1<J0: 
                done=J0-J1<1e-5*J0; g,E,C,r,J0=g2,E2,C2,r2,J1; lamb=max(lamb*.3,1e-7); break
            lamb*=6
        else: break
        if done: break
    return g,E,C,r,J0
PW=60.; SM=3.
def err(r,k): return np.median(np.abs(r[k]).mean(1)),np.abs(np.clip(r[k],-.25,.25)).mean()
