# how near the fitted heads come to the true ones, made-up heads; noise model learnt on the first 800 only
from fit import *; import noise as NZ, time
D=pickle.load(open(L+'w/truth.pkl','rb')); g=G(); m=lm(); hid=m.id
E=np.array([q['e'] for q in D[:800]]); mu=E.mean(0); F=(E-mu).reshape(len(E),-1); U,S,Vt=np.linalg.svd(F/np.sqrt(len(E)-1),full_matrices=False); 
def white(k,add): L_=Vt[:k]*S[:k,None]; d=np.maximum((F**2).mean(0)-(L_**2).sum(0),.0004**2)*1.5; return np.linalg.inv(np.linalg.cholesky(L_.T@L_*1.1+np.diag(d+add**2)))
ext=np.nonzero((g.G['skin_exterior']>.5)&(g.G['ears']<.5)&(g.V0[:,2]>.06)&(g.V0[:,1]>.19)&(g.V0[:,1]<.36))[0][::5]; sk=np.nonzero((g.G['skin_exterior']>.5)&(g.G['ears']<.5)&(g.V0[:,1]>.20))[0][::15]; B=g.B[hid]; Bf=np.concatenate([B[:,ext],B[:,sk]],1).astype(float); n1=len(ext); V0=np.concatenate([g.V0[ext],g.V0[sk]])
def err(a,b):      # similarity on the face
    X,Y=a[:n1],b[:n1]; mx,my=X.mean(0),Y.mean(0); U,S_,V=np.linalg.svd((Y-my).T@(X-mx)); R=U@np.diag([1,1,np.sign(np.linalg.det(U@V))])@V; s=(S_*[1,1,np.sign(np.linalg.det(U@V))]).sum()/((X-mx)**2).sum(); Z=(a-mx)@R.T*s+my; d=np.linalg.norm(Z-b,axis=1); return np.sqrt((d[:n1]**2).mean())*1000,np.sqrt((d[n1:]**2).mean())*1000,np.sqrt((((Z-b)[:n1,2])**2).mean())*1000
T=D[800:840]; R={}
import fit
for name,kw in (('mean',None),('plain 4 mm',dict(sig=.004)),('+.5 mm',dict(W=white(60,.0005))),('+1.5 mm',dict(W=white(60,.0015))),('+3 mm',dict(W=white(60,.003)))):
    r=[]; t=time.time()
    for q in T:
        true=V0+np.tensordot(q['c'],Bf,1)
        if kw is None: c=np.zeros(len(hid)); 
        else:
            if 'W' in kw: fit.noise=lambda :dict(mu=mu,W=kw['W']); o=solve(q['P'],(q['size'],)*2)
            else: fit.noise=lambda :None; o=solve(q['P'],(q['size'],)*2,**kw)
            c=o.ci; r_=o.dist/( -(np.einsum('nkj,nk->nj',q['V'][m.t],m.b)[:468]@q['R'].T+q['t'])[:,2].mean())
        e=err(V0+np.tensordot(c,Bf,1),true); r.append(e+((abs(np.log(r_)),) if kw else (0,)))
    r=np.array(r); print('%-22s face rms mm %.2f  whole skull %.2f  depth %.2f  distance off %.0f %%  (%.2f s each)'%(name,*r.mean(0)[:3],100*r[:,3].mean(),(time.time()-t)/len(T)),flush=True)
