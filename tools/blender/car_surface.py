"""Car bodies as ONE B-spline surface of degree 5 per side, nose to tail and roof to sill, mirrored exactly across the middle.
  from car_surface import Car; c = Car("car_hatch"); X, N, T = c.body        (left half; normals come from the surface itself)
Because one surface runs through bonnet, windscreen, roof, doors and bumpers, reflections cannot kink where panels meet; doors and glass are to be cut out of it later.
shape() adds the drawn creases and the lips of the wheel openings as smooth functions. fit() lays such a surface on any body given as a signed function f(points) and a coarse net placed by hand.
The numbers are in car_shapes.json (metres)."""
import json, os
import numpy as np, scipy.sparse as sp
from scipy.interpolate import BSpline, CubicSpline
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
from scipy.sparse.linalg import splu
D=5
def grad(f,X,e=1e-4): g=np.stack([f(X+d)-f(X-d) for d in np.eye(3)*e],-1)/(2*e); return g
def knots(a,D=D): return np.r_[[a[0]]*D,a,[a[-1]]*D]
def dm(t,x,n,d=0):
    """rows: derivative d of all basis functions at x"""
    N=len(t)-D-1; M=BSpline(t,np.eye(N),D,extrapolate=False); return sp.csr_matrix(np.nan_to_num((M.derivative(d) if d else M)(np.clip(x,t[0],t[-1]-1e-12))))
class Surf:
    """x is odd, y and z are even in v"""
    def __init__(s,U,V,P): s.U,s.V,s.P=U,V,P; s.tu=knots(U); s.tv=knots(np.r_[-V[:0:-1],V]); 
    def basis(s,u,v,du=0,dv=0):
        A=dm(s.tu,u,0,du); C=dm(s.tv,v,0,dv).toarray(); n=C.shape[1]; h=n//2; R=C[:,::-1]      # mirrored control rows
        a=(C-R)[:,h+n%2:]; b=(C+R)[:,h:].copy() if n%2 else (C+R)[:,h:]
        if n%2: b[:,0]*=.5; a=np.c_[np.zeros(len(a)),a]
        return A,sp.csr_matrix(a),sp.csr_matrix(b)
    def grid(s,u,v,du=0,dv=0):
        A,a,b=s.basis(u,v,du,dv); return np.stack([A@s.P[...,0]@a.T.toarray(),A@s.P[...,1]@b.T.toarray(),A@s.P[...,2]@b.T.toarray()],-1)
    def nrm(s,u,v): n=np.cross(s.grid(u,v,1,0),s.grid(u,v,0,1)); return n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-12)
def refine(a,cuts):
    o=[]
    for i,c in enumerate(cuts): o+=list(np.linspace(a[i],a[i+1],c,endpoint=False))
    return np.array(o+[a[-1]])
def fit(net,v0,f,cu,cv,lam=1e-6,it=14,keep=3e-3,edge=1.,verbose=1,n=(190,84)):
    Q=np.asarray(net,float); V0=np.asarray(v0,float); Q=settle(f,Q.reshape(-1,3)).reshape(Q.shape); Q[:,0,0]=0
    d=np.linalg.norm(np.diff(Q[:,:],axis=0),axis=2).mean(1); U0=np.r_[0,np.cumsum(d)]; U=refine(U0,cu); V=refine(V0,cv)
    u=np.linspace(0,U[-1],n[0]); v=np.linspace(0,V[-1],n[1]); S=Surf(U,V,None); nu=len(S.tu)-D-1
    B0={k:S.basis(u,v,*k) for k in ((0,0),(3,0),(0,3),(2,1),(1,2),(2,0),(0,2))}; nv=B0[0,0][1].shape[1]; K=lambda k,c:sp.kron(B0[k][0],B0[k][1 if c==0 else 2],format='csr')
    M=[K((0,0),c) for c in range(3)]; N=nu*nv; free=np.ones(3*N,bool)
    if (len(S.tv)-D-1)%2: free[:N][np.arange(0,N,nv)]=False
    E=sp.block_diag([sum((w*(K(k,c).T@K(k,c)) for k,w in (((3,0),1),((0,3),1),((2,1),3),((1,2),3))),sp.csr_matrix((N,N))) for c in range(3)],format='csr')
    # start: smooth interpolation of the hand net
    g=CubicSpline(U0,Q)(u); vv=np.r_[-V0[:0:-1],V0]; g=np.concatenate([g[:,:0:-1]*[-1,1,1],g],1); X=CubicSpline(vv,g,axis=1)(v)
    A0=sp.block_diag(M,format='csr'); fr=np.where(free)[0]
    # the open edge stays where the net has it: its height, and at the ends the way out from the middle
    e=np.zeros((len(u),len(v)),bool); e[0]=e[-1]=e[:,-1]=True; ei=np.where(e.ravel())[0]; Me=sp.block_diag([M[c][ei] for c in range(3)],format='csr'); We=sp.diags(np.r_[np.full(len(ei),.02),np.full(len(ei),.02),np.full(len(ei),1.)]*edge); Xe=X.reshape(-1,3)[ei].T.ravel(); He=Me.T@We@Me; be=Me.T@We@Xe
    def solve(H,b): p=np.zeros(3*N); p[fr]=splu(H[fr][:,fr].tocsc()).solve(b[fr]); return p
    b=A0.T@X.reshape(-1,3).T.ravel(); p=solve((A0.T@A0+lam*30*E+He).tocsr(),b+be)
    for k in range(it):
        Y=(A0@p).reshape(3,-1).T; F=f(Y); G=grad(f,Y); l=np.linalg.norm(G,axis=1); nn=G/np.maximum(l,.3)[:,None]; h=np.clip(F/np.maximum(l,.3),-.06,.06); w=1/(1+(h/.02)**2)**.5
        T=sp.hstack([sp.diags(nn[:,c]*w)@M[c] for c in range(3)],format='csr'); rhs=((nn*Y).sum(1)-h)*w; mu=keep*max(.15,.8**k); la=lam*max(1,30*.55**k)
        H=T.T@T+mu*(A0.T@A0)+la*E+He+1e-9*sp.eye(3*N); b=T.T@rhs+mu*(A0.T@Y.T.ravel())+be; p=solve(H.tocsr(),b)
        if verbose and k%3==1: print(k,'dist mm median %.1f 95%% %.1f max %.1f'%tuple(1000*np.quantile(abs(h),[.5,.95,1])),flush=True)
    S.P=np.moveaxis(p.reshape(3,nu,nv),0,-1); S.U0=U0; return S
def settle(f,X,it=25):
    X=np.array(X,float)
    for _ in range(it): F=f(X); g=grad(f,X); X-=np.clip(F/np.maximum((g*g).sum(-1),.2),-.04,.04)[:,None]*g
    return X
def tri(nu,nv): i=np.arange(nu*nv).reshape(nu,nv); a,b,c,d=i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]; return np.concatenate([np.stack([a,b,c],-1).reshape(-1,3),np.stack([a,c,d],-1).reshape(-1,3)]).astype(np.int32)
def clip(X,N,T,g):
    """cut a mesh along g=0, keeping g>0; new corners on the cut"""
    X,N=X.reshape(-1,3),N.reshape(-1,3); k=g[T]>0; n=k.sum(1); out=[T[n==3]]; nx=[X]; nn=[N]; base=len(X)
    for want in (1,2):
        t=T[n==want]; m=k[n==want]; i=(m if want==1 else ~m).argmax(1); r=np.arange(len(t)); a,b,c=t[r,i],t[r,(i+1)%3],t[r,(i+2)%3]
        mk=lambda p,q:(lambda s:(X[p]+(X[q]-X[p])*s,N[p]+(N[q]-N[p])*s))((g[p]/(g[p]-g[q]))[:,None]); ab,ac=mk(a,b),mk(a,c); i1=base+r; i2=base+len(t)+r; base+=2*len(t); nx+=[ab[0],ac[0]]; nn+=[ab[1],ac[1]]
        out+=[np.stack([a,i1,i2],1)] if want==1 else [np.stack([i1,b,c],1),np.stack([i1,c,i2],1)]
    X,N=np.concatenate(nx),np.concatenate(nn); N=N/np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]; T=np.concatenate(out); u,inv=np.unique(T,return_inverse=True); return X[u],N[u],inv.reshape(-1,3).astype(np.int32)
def segs(X,T,g):
    """the line g=0 on a mesh as loose pieces"""
    k=g[T]>0; n=k.sum(1); q=(n==1)|(n==2); t=T[q]; m=k[q]; one=m.sum(1)==1; i=np.where(one,m.argmax(1),(~m).argmax(1)); r=np.arange(len(t)); a,b,c=t[r,i],t[r,(i+1)%3],t[r,(i+2)%3]; f=lambda p,q:X[p]+(X[q]-X[p])*(g[p]/(g[p]-g[q]))[:,None]; return np.stack([f(a,b),f(a,c)],1)
def gnorm(X): 
    a=np.gradient(X,axis=0); b=np.gradient(X,axis=1); n=np.cross(a,b); return n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-12)
def wheel3(spokes,R,y0,x1=.845,x0=.62):
    """our own wheel: tyre as a turned profile, rim face as a height map over the angle"""
    th=np.linspace(0,2*np.pi,721); w=x1-x0; r1=R*.735
    P=np.array([[x1-.014,r1-.004],[x1-.006,r1+.008],[x1,r1+.035],[x1-.002,R-.030],[x1-.012,R-.012],[x1-.030,R-.003],[x1-w/2,R],[x0+.030,R-.003],[x0+.012,R-.012],[x0,R-.035],[x0+.004,r1]]); from scipy.interpolate import PchipInterpolator as PI
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; s=np.linspace(0,d[-1],90); q=np.stack([PI(d,P[:,i])(s) for i in (0,1)],1); C,S=np.cos(th),np.sin(th)
    X=np.stack([np.repeat(q[:,:1],721,1),y0+q[:,1:]*C,R+q[:,1:]*S],-1); N=gnorm(X); N*=np.sign((N[45,0]*[0,1,0]).sum() or 1); ty=(X,N,tri(90,721))
    r=np.linspace(.004,r1,170)[:,None]; t=th[None]; n=spokes; best=np.full((170,721),1e9)
    for i in range(n):
        a=2*np.pi*i/n+np.pi/2
        for sg in ((-1,1) if n==5 else (0,)):
            c=a+sg*np.interp(r,[0,.3*R,.72*R],[.10,.17,.27]); dd=np.abs((t-c+np.pi)%(2*np.pi)-np.pi)*r-np.interp(r,[0,.25*R,.72*R],[.030,.0165,.0125] if n==5 else [.030,.021,.017]); best=np.minimum(best,dd)
    best=np.minimum(best,np.maximum(r-R*.17,0) if 1 else 0); best=np.minimum(best,(r1-.016)-r); st=lambda v:np.clip(v,0,1)**2*(3-2*np.clip(v,0,1)); rec=st(best/.006)*.075; face=x1-.030+.018*st((r/r1-.25)/.75)-.012*st(1-r/(.12*R))*0+.010*st((r-r1+.016)/.012)
    X=np.stack([face-rec,y0+r*C,R+r*S],-1); N=gnorm(X); N*=np.where((N[...,:1])<0,-1,1); return ty,(X,N,tri(170,721)),rec
st=lambda v:(lambda q:q*q*q*(q*(6*q-15)+10))(np.clip(v,0,1))
def ridge(t,h,up,dn,r):
    """a crease seen in section: height h at t=0, falling off over up (t>0) and dn (t<0), rounded over about r"""
    q=np.sqrt(t*t+r*r)-r; k=st(.5+t/(4*r)); f=lambda L:np.exp(-q/L)*st((4-q/L)/1.5); return h*(f(up)*k+f(dn)*(1-k))
class Line:
    """smooth plane curve: signed distance (left of the way positive) and place along it from 0 to 1"""
    def __init__(s,p,closed=False,round=0.):
        p=np.asarray(p,float)
        if closed:
            q=np.r_[p,p[:1]]; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; n=1200; t=np.arange(n)/n*d[-1]; q=np.stack([np.interp(t,d,q[:,i]) for i in (0,1)],1); q=gaussian_filter1d(q,round/(d[-1]/n),axis=0,mode='wrap'); q=np.r_[q,q[:1]]; bc='periodic'
        else: q=p; bc='natural'
        d=np.r_[0,np.cumsum(np.sqrt(np.linalg.norm(np.diff(q,axis=0),axis=1)) if not closed else np.linalg.norm(np.diff(q,axis=0),axis=1))]; s.c=CubicSpline(d,q,bc_type=bc); s.t=np.linspace(0,d[-1],3000); s.q=s.c(s.t); s.l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s.q,axis=0),axis=1))]; s.k=cKDTree(s.q); s.closed=closed; a=s.q; s.o=np.sign((a[:-1,0]*a[1:,1]-a[1:,0]*a[:-1,1]).sum()) if closed else 1.
    def __call__(s,X):
        i=s.k.query(X)[1]; t=s.t[i]; w=s.t[1]-s.t[0]; lo,hi=np.maximum(t-w,s.t[0]),np.minimum(t+w,s.t[-1])
        for _ in range(3): r=s.c(t)-X; a,b=s.c(t,1),s.c(t,2); f=(r*a).sum(-1); g=(a*a).sum(-1)+(r*b).sum(-1); t=np.clip(t-np.where(g>1e-9,f/np.maximum(g,1e-9),0),lo,hi)
        r=X-s.c(t); a=s.c(t,1); d=(a[:,0]*r[:,1]-a[:,1]*r[:,0])/np.maximum(np.linalg.norm(a,axis=1),1e-9); far=np.linalg.norm(r,axis=1); e=np.abs(d)<.97*far; d=np.where(d<0,-1.,1.)*far*(-s.o if s.closed else 1.)
        if s.closed and e.any(): v=X[e]; w=np.where(signed(s.q[:-1:12],v)<0,-1.,1.); d[e]=far[e]*w      # beside a sharp corner the side is counted, not read off the tangent
        return d,np.interp(t,s.t,s.l)/s.l[-1]
def shape(s,X,N,q):
    """creases, wheel lips and the slight step of the glass, all as smooth heights on the surface. Lines are drawn in one of four views:
    side (y,z), top (x,y), front and rear (way round from the middle, z), so that a bumper line can run round the corner,
    run (x, way along the middle from the nose), so that a bonnet line can run on down the front"""
    x,y,z=X[...,0],X[...,1],X[...,2]; d=np.zeros_like(x); nx,ny,nz=(np.abs(N[...,0]),N[...,1],N[...,2]); y0,y1=y.min(),y.max()
    ax=np.sqrt(x*x+1e-6); face=dict(side=st((nx-.30)/.35),top=st((nz-.30)/.35),front=st((-y-.9)/.3)*st((.96-nz)/.2),rear=st((y-1.)/.3)*st((.96-nz)/.2),run=st((.80-ax)/.12))
    view=dict(side=(y,z),top=(ax,y),front=(ax+y-y0,z),rear=(ax+y1-y,z),run=(ax,np.repeat(s.u[:,None],x.shape[1],1)))
    for c in q.get('creases',[]):
        a,b=view[c['view']]; f=face[c['view']]; m=(f>0); L=np.asarray(c['line'],float); mid=c['view'] in ('front','rear') and L[0,0]<1e-3; l=Line(np.r_[L[:0:-1]*[-1,1],L] if mid else L); t,p=l(np.stack([a[m],b[m]],-1)); p=np.abs(2*p-1) if mid else p; t=t*c.get('sign',1); g,h=c['fade']; e=np.ones_like(p)
        if g>0: e=e*st(p/g)
        if h>0: e=e*st((1-p)/h)
        d[m]+=f[m]*e*(ridge(t,c['height'],c['up'],c['down'],c['round'])-c.get('sink',0)*c['height']*st((.30-np.abs(t))/.25))
    for c in q.get('hollows',[]):      # soft hollows where the mouth, grille and slots will sit; half loops are mirrored at the middle
        a,b=view[c['view']]; f=face[c['view']]; P=np.array(c['loop']); P=np.r_[P,P[::-1]*[-1,1]] if c['half'] else P; m=(f>0)&(np.abs(b-P[:,1].mean())<.4)&(a<P[:,0].max()+.2); t,_=Line(P,True,c['corner'])(np.stack([a[m],b[m]],-1)); d[m]+=f[m]*(c['lip']*np.exp(-np.maximum(t,0)/.03)*st(.5+t/.02)-c['depth']*st(-t/c['edge']))
    for c in q.get('glass',[]):
        P=np.array(c['loop'])
        if c['view']=='side': m=(nx>.2)&(z>P[:,2].min()-.12); e=np.stack([y[m],z[m]],-1); l=Line(P[:,1:],True,c['corner'])
        else:
            u=P[-1]-P[0] if 0 else np.array([0,np.ptp(P[:,1])*c['lean'],np.ptp(P[:,2])]); u/=np.linalg.norm(u); w=lambda Q:np.stack([Q[...,0],Q[...,1:]@u[1:]],-1); H=w(P); H=np.r_[H,H[::-1]*[-1,1]]; m=(z>P[:,2].min()-.12)&(y>P[:,1].min()-.15)&(y<P[:,1].max()+.15)&(nz>.15); e=w(X[m]); l=Line(H,True,c['corner'])
        t,_=l(e); d[m]+=c['lip']*np.exp(-np.maximum(t,0)/.035)*st(.5+t/.012)-c['depth']*st(-t/c['edge'])
    for k in ('archF','archR'):
        A=s.L[k][:,1:]; l=Line(A); m=(nx>.2)&(np.abs(y-A[:,0].mean())<.65)&(z<1.); t,p=l(np.stack([y[m],z[m]],-1)); t=np.abs(t); d[m]+=face['side'][m]*q['lip']*np.exp(-(t/.030)**2)
    return X+N*d[...,None]
class Car:
    """one car from tools/blender/car_shapes.json: metres, x to the left, y to the rear, z up, origin on the road in the middle of the wheelbase"""
    def __init__(s,name,nu=760,nv=380,creases=True):
        q=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'car_shapes.json')))[name]; A=np.array; s.name=name; s.hub,s.R,s.spokes=q['hub'],q['wheel_radius'],q['spokes']; s.L={k:A(v) for k,v in q['lines'].items()}; lo=A(q['lower_edge']); s.zb=lambda y:np.interp(y,lo[:,0],lo[:,1])
        s.S=Surf(A(q['U']),A(q['V']),A(q['P'])); u=np.linspace(0,s.S.U[-1],nu); v=np.linspace(0,s.S.V[-1],nv); s.u=u; X=s.S.grid(u,v); N=s.S.nrm(u,v); N=-N if N[nu//2,0,2]<0 else N
        if creases: X=shape(s,X,N,q); N2=gnorm(X); N=N2*np.sign((N2*N).sum(-1,keepdims=True))
        s.full=(X.reshape(-1,3),N.reshape(-1,3),tri(nu,nv)); C=s.full[0]; g=C[:,2]-s.zb(C[:,1])
        for k in ('archF','archR'):
            a=s.L[k][:,1:]; m=(C[:,2]<a[:,1].max()+.04)&(C[:,0]>.5)&(C[:,1]>a[:,0].min()-.06)&(C[:,1]<a[:,0].max()+.06); g[m]=np.minimum(g[m],signed(np.r_[a,[[a[-1,0],-1],[a[0,0],-1]]],C[m][:,1:]))
        s.body=clip(*s.full,g); s.edge=segs(s.full[0],s.full[2],g); s.wheels=[]; e=s.edge.reshape(-1,3); s.tyre=[]
        for y in (-s.hub,s.hub):      # the tyre stands about 1 cm inside the lip at the top of the opening
            m=(np.abs(e[:,1]-y)<.22)&(e[:,2]>s.R+.1); x=float(e[m,0].min())-.010; s.tyre.append(x); s.wheels.append(wheel3(s.spokes,s.R,y,x,x-.215))
def signed(p,q):
    """distance of points q from the closed outline p, below 0 inside"""
    a,b=p,np.roll(p,-1,0); o=np.empty(len(q))
    for i in range(0,len(q),20000):
        r=q[i:i+20000,None]; e=(b-a)[None]; w=r-a[None]; t=np.clip((w*e).sum(-1)/np.maximum((e*e).sum(-1),1e-12),0,1); d=np.sqrt(((w-e*t[...,None])**2).sum(-1)).min(1); y=r[...,1]; c=((a[None,:,1]>y)!=(b[None,:,1]>y))&(r[...,0]<e[...,0]*(y-a[None,:,1])/np.where(e[...,1]==0,1e-12,e[...,1])+a[None,:,0]); o[i:i+20000]=np.where(c.sum(1)%2==1,-d,d)
    return o
