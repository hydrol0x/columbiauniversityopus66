# how far MediaPipe's points are from the truth on made-up heads: mean and spread in the axes of the head, metres
from fit import *
def truth(q):
    """camera in the model's own space, true places of the 468, for one made-up picture"""
    e2g=cam_engine(None); g2e=np.linalg.inv(e2g); P=q['M']@g2e      # projection of the model's space: 4x4 clip
    return P
def load():
    o=[]
    for f in sorted(os.listdir(L+'w')):
        if f.startswith('synth') and f.endswith('.pkl'): o+=pickle.load(open(L+'w/'+f,'rb'))
    return o
def split(P,S):
    """clip matrix of the model's space -> Cam"""
    # P = K' [R t]: rows x,y,w
    M=P[[0,1,3]]; w=M[2,:3]; k=np.linalg.norm(w); M=M/k; z=-M[2,:3]; f=np.linalg.norm(M[0,:3]); x=M[0,:3]/f; y=M[1,:3]/np.linalg.norm(M[1,:3]); R=np.stack([x,y,z]); t=np.array([M[0,3]/f,M[1,3]/f,-M[2,3]]); sc=1; return R,t,f*S/2
if __name__=='__main__':
    m=lm(); g=G(); D=load(); print(len(D)); E=[]
    for q in D:
        P=truth(q); S=q['size']; R,t,f=split(P,S); det=np.linalg.det(R); sc=1.
        V=q['V'][m.t]; X=np.einsum('nkj,nk->nj',V,m.b)[:468]; Y=X@R.T+t; z=-Y[:,2]; u=np.stack([S/2+f*Y[:,0]/z,S/2-f*Y[:,1]/z],1); h=np.c_[X,np.ones(468)]@P.T; u2=np.stack([(h[:,0]/h[:,3]*.5+.5)*S,(.5-h[:,1]/h[:,3]*.5)*S],1)
        if len(E)==0: print('check',np.abs(u-u2).max(),'det',det,'dist',z.mean(),q['dist'])
        s=f/z.mean(); p=q['P'][:468]; e=np.stack([(p[:,0]-u[:,0])/s,-(p[:,1]-u[:,1])/s,-(p[:,2]-p[:,2].mean())/s-(Y[:,2]-Y[:,2].mean())],1); q['e']=e@R; q['R']=R; q['t']=t; q['f']=f; E.append(q['e'])
    E=np.array(E); r=np.sqrt((E**2).sum(2)).mean(1); ok=r<np.median(r)*2.2; print('kept',ok.sum(),'of',len(ok),'median mm',np.median(r)*1000); E=E[ok]; n=len(E); mu=E.mean(0); F=(E-mu).reshape(n,-1); print('mean off mm',np.abs(mu).mean(0)*1000,'spread',F.reshape(n,468,3).std(0).mean(0)*1000)
    U,S,Vt=np.linalg.svd(F/np.sqrt(n-1),full_matrices=False); k=60; print('spectrum mm',(S[:12]*1000).round(1),(S[k]*1000).round(2)); L_=Vt[:k]*S[:k,None]; d=(F**2).mean(0)-(L_**2).sum(0); d=np.maximum(d,.0004**2)*1.5; C=L_.T@L_*1.1+np.diag(d+.0018**2); W=np.linalg.inv(np.linalg.cholesky(C)); np.savez(L+'w/noise.npz',mu=mu,W=W,sd=np.sqrt(np.diag(C)).reshape(468,3)); pickle.dump([q for q,o in zip(D,ok) if o],open(L+'w/truth.pkl','wb'))
