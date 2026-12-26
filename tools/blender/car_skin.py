"""One smooth skin over the whole car. It minimises the change of mean curvature over the surface (so reflections run evenly),
pulled softly to a cloud of target points and to measured lines; only along named edges may it bend sharply. All panels are cut out of this one
skin (car_shell.py), so there is no step between neighbours."""
import numpy as np, scipy.sparse as sp; from scipy.linalg import solveh_banded; from scipy.spatial import cKDTree; from scipy.interpolate import RectBivariateSpline
import car_surface as CS
nm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12); ss=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
def cotan(X,T):
    """stiffness per triangle as (rows, cols, values) and vertex areas"""
    n=len(X); I=[];J=[];V=[]; K=[]; a=np.linalg.norm(np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]),axis=1)
    for k in range(3):
        i,j,o=T[:,(k+1)%3],T[:,(k+2)%3],T[:,k]; c=.5*((X[i]-X[o])*(X[j]-X[o])).sum(1)/np.maximum(a,1e-12)
        I+=[i,j,i,j]; J+=[j,i,i,j]; V+=[-c,-c,c,c]; K+=[np.arange(len(T))]*4
    return np.concatenate(I),np.concatenate(J),np.concatenate(V),np.concatenate(K),np.bincount(T.ravel(),np.repeat(a/6,3),n)
def fair(X,nu,nv,target,ell,it=4,say=print):
    """X: nu*nv nodes of the left half (column 0 in the middle of the car). target(X,N) -> points, weights. ell(X) -> length below which bumps are ironed out"""
    m=2*nv-1; col=np.r_[np.arange(nv-1,0,-1),np.arange(nv)]; side=np.r_[np.full(nv-1,-1.),np.ones(nv)]; T=CS.tri(nu,m); idx=(np.arange(nu)[:,None]*nv+col[None]).ravel(); sg=np.tile(side,nu); mid=np.tile(col==0,nu)
    P=sp.csr_matrix((np.ones(len(idx)),(np.arange(len(idx)),idx)),(len(idx),nu*nv)); Q=sp.csr_matrix((np.where(mid,0,sg),(np.arange(len(idx)),idx)),(len(idx),nu*nv)); b=np.zeros((nu,m),bool); b[[0,-1]]=1; b[:,[0,-1]]=1; b=b.ravel(); keep=~b[T].any(1)
    ii,jj=np.meshgrid(np.arange(nu),np.arange(nv),indexing='ij'); e=np.minimum(np.minimum(ii,nu-1-ii),nv-1-jj).ravel(); hold=20.*(e<3); X00=X.copy()      # the free border lies under the car; without a hold it would swing
    for k in range(it):
        F=X[idx]*np.stack([sg,np.ones(len(sg)),np.ones(len(sg))],1); i,j,v,t,ar=cotan(F,T); n=len(F); C=sp.csr_matrix((v,(i,j)),(n,n)); ed=np.min([np.linalg.norm(F[T[:,p]]-F[T[:,r]],axis=1) for p,r in ((0,1),(1,2),(2,0))],0); l6=np.minimum(ell(X)[idx][T].mean(1),14*ed)**6*keep; Cw=sp.csr_matrix((v*l6[t],(i,j)),(n,n)); L=sp.diags(1/ar)@C; A=L.T@Cw@L
        G=X.reshape(nu,nv,3); N=nm(np.cross(np.gradient(F.reshape(nu,m,3),axis=0),np.gradient(F.reshape(nu,m,3),axis=1))[:,nv-1:]).reshape(-1,3); N*=np.sign((N*(X-[0,0,.6])).sum(1).mean()); tp,w=target(X,N); ah=ar.reshape(nu,m)[:,nv-1:].ravel(); W=ah*(np.maximum(w,.03)+hold); tp=(tp*np.maximum(w,.03)[:,None]+X00*hold[:,None])/(np.maximum(w,.03)+hold)[:,None]; Y=X.copy()
        for M,c in ((Q,[0]),(P,[1,2])):
            H=(M.T@A@M+sp.diags(2*W+(1e3*W.max() if c==[0] else 0)*(np.arange(nu*nv)%nv==0))).tocoo(); bw=int((H.row-H.col).max()); B=np.zeros((bw+1,nu*nv),order='F'); k_=H.row>=H.col; np.add.at(B,((H.row-H.col)[k_],H.col[k_]),H.data[k_]); R=2*W[:,None]*tp[:,c]; R[np.arange(nu*nv)%nv==0]*=0 if c==[0] else 1; Y[:,c]=solveh_banded(B,R,overwrite_ab=True,overwrite_b=True,lower=True,check_finite=False); del B,H      # in grid order the matrix is a band
        Y[::nv,0]=0; d=np.linalg.norm(Y-X,axis=1); X=Y; say('  skin round %d: moved middle %.2f mm, most %.1f mm'%(k,np.median(d)*1e3,d.max()*1e3),flush=True)
    return X
class Skin:
    """smooth surface through the nodes; q=(u,v) in grid steps; v<0 is the mirrored half. press(X) adds pressed forms along the normal"""
    def __init__(s,X,nu,nv):
        G=X.reshape(nu,nv,3); G[:,0,0]=0; F=np.concatenate([G[:,:0:-1]*[-1,1,1],G],1); s.nu,s.nv=nu,nv; s.G=G; s.f=[RectBivariateSpline(np.arange(nu),np.arange(-(nv-1),nv),F[...,k],kx=3,ky=3,s=0) for k in range(3)]; s.tree=cKDTree(X); s.press=None; q=np.array([[nu/2,1.]]); s.o=1.; s.o=np.sign(s.nrm0(q)[0,2])
    def ev(s,q,du=0,dv=0): return np.stack([f.ev(q[...,0],q[...,1],dx=du,dy=dv) for f in s.f],-1)
    def nrm0(s,q): return nm(np.cross(s.ev(q,1,0),s.ev(q,0,1)))*s.o
    def at(s,q):
        q=np.asarray(q,float); P=s.ev(q); return P if s.press is None else P+s.nrm0(q)*s.press(P)[...,None]
    def nrm(s,q,e=.02):
        if s.press is None: return s.nrm0(q)
        a,b=np.array([e,0]),np.array([0,e]); n=nm(np.cross(s.at(q+a)-s.at(q-a),s.at(q+b)-s.at(q-b)))*s.o; return n
    def clip(s,q): q[...,0]=np.clip(q[...,0],0,s.nu-1); q[...,1]=np.clip(q[...,1],-(s.nv-1),s.nv-1); return q
    def find(s,P,axes=None,it=12):
        """(u,v) of the nearest point; or, with axes=(1,2), of the point that has the same y and z (seen from the side)"""
        P=np.atleast_2d(np.asarray(P,float)); sg=np.where(P[:,0]<0,-1.,1.); H=P*np.stack([sg,np.ones(len(P)),np.ones(len(P))],1); i=s.tree.query(H)[1]; q=np.stack([i//s.nv,i%s.nv],1).astype(float)
        for k in range(it):
            a,b=s.ev(q,1,0),s.ev(q,0,1); r=H-s.ev(q)
            if axes is not None and k>2: ax=list(axes); a,b,r=a[:,ax],b[:,ax],r[:,ax]
            aa,ab,bb,ra,rb=(a*a).sum(1),(a*b).sum(1),(b*b).sum(1),(r*a).sum(1),(r*b).sum(1); d=np.maximum(aa*bb-ab*ab,1e-14); q=s.clip(q+np.clip(np.stack([(bb*ra-ab*rb)/d,(aa*rb-ab*ra)/d],1),-4,4))
        q[:,1]*=sg; return q
