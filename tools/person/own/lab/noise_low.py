# the error model of noise.py as a mean, 60 directions and what is left for each number: 90 KB instead of 4 MB, and quick to reckon with
from noise import *
if __name__=='__main__':
    m=lm(); E=[]
    for q in load():
        R,t,f=split(truth(q),q['size']); S=q['size']; X=np.einsum('nkj,nk->nj',q['V'][m.t],m.b)[:468]; Y=X@R.T+t; z=-Y[:,2]; u=np.stack([S/2+f*Y[:,0]/z,S/2-f*Y[:,1]/z],1); s=f/z.mean(); p=q['P'][:468]; e=np.stack([(p[:,0]-u[:,0])/s,-(p[:,1]-u[:,1])/s,-(p[:,2]-p[:,2].mean())/s-(Y[:,2]-Y[:,2].mean())],1); E.append(e@R)
    E=np.array(E); r=np.sqrt((E**2).sum(2)).mean(1); ok=r<np.median(r)*2.2; E=E[ok]; n=len(E); mu=E.mean(0); F=(E-mu).reshape(n,-1); k=60; U,S,Vt=np.linalg.svd(F/np.sqrt(n-1),full_matrices=False); L_=Vt[:k]*S[:k,None]; d=np.maximum((F**2).mean(0)-(L_**2).sum(0),.0004**2)*1.5+.0018**2; np.savez(L+'w/noise_low.npz',mu=mu,L=L_*np.sqrt(1.1),d=d); C=L_.T@L_*1.1+np.diag(d); np.savez(L+'w/noise.npz',mu=mu,W=np.linalg.inv(np.linalg.cholesky(C)),sd=np.sqrt(np.diag(C)).reshape(468,3)); o=np.load(L+'py/noise16.npz')['mu']; print(n,'heads kept of',len(ok),'| mean error mm',np.linalg.norm(mu,axis=1).mean()*1000,'spread',np.sqrt(((E-mu)**2).sum(2)).mean()*1000,'| differs from the first model\'s mean by mm',np.linalg.norm(mu-o,axis=1).mean()*1000)
