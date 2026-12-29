# from MediaPipe's 478 points to the head of the model: camera, identity, expression (Gauss-Newton with what is known about people and about the points' errors)
from make import *; import see
_m=None
class LM: pass
def lm():
    """the model at the 478 places"""
    global _m
    f_=L+'w/lm.pkl'
    if _m is None and os.path.exists(f_) and os.path.getmtime(f_)>os.path.getmtime(L+'w/corr.npz'): _m=LM(); _m.__dict__.update(pickle.load(open(f_,'rb')))
    if _m is None:
        g=G(); z=np.load(L+'w/corr.npz'); t=z['tri']; b=z['b']; m=_m=LM(); f=lambda A:np.einsum('...nkj,nk->...nj',A[...,t,:],b); m.t=t; m.b=b; m.v0=f(g.V0); h=ids(); m.id=np.nonzero(h)[0]; m.Bi=f(g.B[h].astype(float)); m.ex=np.array([k for k,s in enumerate(g.en) if s.startswith(('left_eye','right_eye','lower_face'))]); m.Be=f(g.E[m.ex].astype(float)); m.left=np.array([g.en[k].startswith('left') for k in m.ex]); m.right=np.array([g.en[k].startswith('right') for k in m.ex]); m.low=~(m.left|m.right); pickle.dump(m.__dict__,open(f_,'wb'))
    return _m
def rot(w):
    a=np.linalg.norm(w); 
    if a<1e-12: return np.eye(3)
    k=w/a; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
class Cam:      # Xc=R X+t (x right, y up, looks along -z); u=cx+f x/-z, v=cy-f y/-z
    def __init__(s,R,t,f,c): s.R,s.t,s.f,s.c=R,t,f,np.array(c,float)
    def __call__(s,X): Y=X@s.R.T+s.t; return np.stack([s.c[0]+s.f*Y[...,0]/-Y[...,2],s.c[1]-s.f*Y[...,1]/-Y[...,2],-Y[...,2]],-1)
    def eye(s): return -s.R.T@s.t
def noise():
    f=L+'w/noise.npz'
    if os.path.exists(f): return np.load(f)
    return None
def solve(P,size,sig=None,W=None,dist0=.75,sd=.45,sid=1.,sex=.55,iters=14,fixf=None,verbose=False,use=slice(0,468),depth=True,wid=None,cid0=None):
    """P: 478 x 3 in pixels (z as MediaPipe gives it, near = negative); size: w,h. W: whitening of the residual in units of the face (from noise()), else plain sig. wid/cid0: identity known from other pictures (precision, mean)"""
    m=lm(); n=468; p=P[:n]; c=np.array(size)/2.; g=G(); nz=noise() if W is None else None
    cen=m.v0[:n].mean(0); s=np.linalg.norm(p[:,:2]-p[:,:2].mean(0),axis=1).mean()/np.linalg.norm(m.v0[:n,:2]-cen[:2],axis=1).mean()      # pixels per metre
    # first pose: orthographic Procrustes with the points' own depth
    Q=np.stack([p[:,0]-p[:,0].mean(),-(p[:,1]-p[:,1].mean()),-(p[:,2]-p[:,2].mean())],1); X=m.v0[:n]-cen; U,S,Vt=np.linalg.svd(Q.T@X); D=np.diag([1,1,np.sign(np.linalg.det(U@Vt))]); R=U@D@Vt; s=np.trace(np.diag(S)@D)/(X**2).sum()
    d=dist0; f=s*d if fixf is None else fixf; d=f/s; t=np.array([(p[:,0].mean()-c[0])/s,-(p[:,1].mean()-c[1])/s,-d])-R@cen; ni,ne=len(m.id),len(m.ex); s0=s; ci=np.zeros(ni) if cid0 is None else cid0.copy(); ce=np.zeros(ne); L_=None
    mu=np.zeros((n,3)); 
    if nz is not None: mu=nz['mu']; Wh=nz['W']
    elif W is not None: Wh=W
    else: Wh=None
    B=np.concatenate([m.Bi[:,:n],m.Be[:,:n]]); lamx=np.r_[np.full(ni,1/sid**2),np.full(ne,1/sex**2)]
    for it in range(iters):
        V=m.v0[:n]+np.tensordot(np.r_[ci,ce],B,1); Y=V@R.T+t; z=-Y[:,2]; k=f/z; u=np.stack([c[0]+k*Y[:,0],c[1]-k*Y[:,1]],1); zm=(Y[:,2]).mean(); s=s0      # MediaPipe's depth: in the same measure as x, about the middle of the face; weak perspective
        q=np.stack([(u[:,0]-p[:,0])/s,(p[:,1]-u[:,1])/s,(Y[:,2]-zm)+(p[:,2]-p[:,2].mean())/s],1)      # metres, camera axes (x right, y up, z to the camera)
        Rh=R        # errors are known in the axes of the head
        r=(q@Rh)-(-mu)      # model minus points; points = truth + mu + noise
        # derivatives of the residual (camera axes)
        dY=lambda dy: np.stack([(k/s)[...,None].T[0]*(dy[...,0]+Y[:,0]/z*dy[...,2]),(k/s)*(dy[...,1]+Y[:,1]/z*dy[...,2]),dy[...,2]-dy[...,2].mean(-1,keepdims=True)],-1)
        J=[]; E=np.eye(3)
        J+=[dY(np.cross(e,Y-t)) for e in E]; J+=[dY(np.broadcast_to(e,Y.shape)) for e in E]
        J+=[np.stack([k*Y[:,0]/s,k*Y[:,1]/s,0*z],1)*1.0]      # log f ; s held
        J=np.concatenate([np.array(J),dY(np.einsum('kni,ji->knj',B,R))])@Rh
        if Wh is not None: A_=J.reshape(len(J),-1)@Wh.T; b=r.ravel()@Wh.T
        else:
            w=1/np.array([sig,sig,sig*2.5]) if sig is not None else 1/np.array([.0015,.0015,.005]); A_=(J*w).reshape(len(J),-1); b=(r*w).ravel()
            if not depth: pass
        H=A_@A_.T; gr=A_@b; reg=np.r_[np.zeros(6),0,lamx]; H[np.diag_indices(len(H))]+=reg; gr=gr+reg*np.r_[np.zeros(7),ci,ce]
        if wid is not None: H[7:7+ni,7:7+ni]+=wid-np.diag(lamx[:ni]); gr[7:7+ni]+=wid@(ci-cid0)-lamx[:ni]*ci
        # distance: log-normal
        dd=np.log(-zm/dist0)/sd**2; gt=np.zeros(len(H)); gt[5]=1/zm; H+=np.outer(gt,gt)/sd**2; gr+=gt*dd
        if fixf is not None: H[6,:]=0; H[:,6]=0; H[6,6]=1; gr[6]=0
        x=-np.linalg.solve(H+np.diag(np.r_[np.full(7,1e-9),np.zeros(ni+ne)]),gr); st=min(1.,.35/max(1e-9,np.abs(x[6])),.3/max(1e-9,np.abs(x[:3]).max())); x=x*st
        Rn=rot(x[:3]); R=Rn@R; t=t+x[3:6]; f*=np.exp(x[6]); ci=ci+x[7:7+ni]; ce=ce+x[7+ni:]
        # the turn is about t (the model's origin): consistent with cross(e,Y-t)
        if verbose: print(it,'res mm %.2f %.2f %.2f'%tuple(np.sqrt((q@Rh+mu)**2).mean(0)*1000),'dist %.3f'%-zm,'f %.0f'%f,'|id| %.2f |ex| %.2f'%(np.sqrt((ci**2).mean()),np.sqrt((ce**2).mean())),'step %.3g'%np.abs(x).max())
        if np.abs(x).max()<1e-3: break
    o=LM(); o.cam=Cam(R,t,f,c); o.ci=ci; o.ce=ce; o.res=q; o.H=H; o.dist=-zm; o.s=s; return o
def shape(ci,ce=None):
    g=G(); m=lm(); V=g.V0+np.tensordot(ci.astype('f4'),g.B[m.id],1)
    if ce is not None: V=V+np.tensordot(ce.astype('f4'),g.E[m.ex],1)
    return g.settle(V)
