"""Car bodies out of panels: a few smooth low-order surfaces through measured lines, bonnet, wing, door, lamp and bumper cut out of them;
cut edges are rounded and turned in, so panel gaps come by themselves. Used by car_panels_sedan.py."""
import sys,pickle,json,numpy as np; from scipy.interpolate import make_lsq_spline, CubicSpline; from scipy.spatial import cKDTree
import car_surface as CS
A=np.array; nm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
class Cv:
    """smooth curve through measured points with few knots; both ends kept; t runs by length"""
    def __init__(s,P,k=3,fix=True):
        P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; keep=np.r_[True,np.diff(d)>1e-6]; P,d=P[keep],d[keep]; d/=d[-1]; q=np.linspace(0,1,160); Q=np.stack([np.interp(q,d,P[:,i]) for i in range(3)],1); w=np.ones(160)
        if fix: w[[0,-1]]=300
        t=np.r_[[0]*4,np.linspace(0,1,k+1)[1:-1],[1]*4]; c=make_lsq_spline(q,Q,t,3,w); f=c(np.linspace(0,1,800)); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(f,axis=0),axis=1))]; s.f=f; s.l=l/l[-1]; s.err=np.abs(np.linalg.norm(c(q)-Q,axis=1)).max(); s.len=l[-1]
    def __call__(s,t): t=np.asarray(t,float); return np.stack([np.interp(t,s.l,s.f[:,i]) for i in range(3)],-1)
    def cut(s,a,b): return Cv(s(np.linspace(a,b,120)),5)
    def at(s,g):
        """place where g(point) changes sign"""
        v=g(s.f); i=np.where(np.diff(np.sign(v)))[0][0]; w=v[i]/(v[i]-v[i+1]); return s.l[i]+(s.l[i+1]-s.l[i])*w
rev=lambda c:Cv(c(np.linspace(1,0,200)),12)
join=lambda *c,k=8:Cv(np.concatenate([q(np.linspace(0,1,max(8,int(q.len*120)))) for q in c]),k)
mirror=lambda c:np.r_[c(np.linspace(1,0,150))[:-1]*[-1,1,1],c(np.linspace(0,1,150))]      # half line from the middle to a full one
def full(c,k=6): return Cv(mirror(c),k)
class Sheet:
    def __init__(s,name='car_sedan'):
        C=CS.Car(name,1100,560,False); X,N=C.full[0],C.full[1]; s.C=C; s.X=np.r_[X,X*[-1,1,1]]; s.N=np.r_[N,N*[-1,1,1]]; s.k=cKDTree(s.X); s.half=cKDTree(X); s.xy=X
    def near(s,P): d,i=s.k.query(P); return s.X[i],s.N[i]
    def on(s,P):
        P=np.array(P,float)
        for _ in range(4): X,N=s.near(P); P=P-((P-X)*N).sum(-1,keepdims=True)*N
        return P
    def side(s,yz,n=40,k=4):
        """line given in side view (y,z), laid on the flank"""
        yz=A(yz,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(yz,axis=0),axis=1))]; q=np.linspace(0,d[-1],n); yz=np.stack([np.interp(q,d,yz[:,i]) for i in (0,1)],1); m=(s.xy[:,0]>.45); t=cKDTree(s.xy[m][:,1:]); X=s.xy[m]; dd,i=t.query(yz,k=4); w=1/(dd+1e-4); return Cv(np.c_[(X[i][...,0]*w).sum(1)/w.sum(1),yz],k)
def phi(t,m): t=np.asarray(t); q=2*t-1; return np.stack([t*(1-t)*4*np.polynomial.legendre.legval(q,np.eye(m)[i]) for i in range(m)],-1)
class Patch:
    """four boundary curves (c0,c1 along u at v=0,1; d0,d1 along v at u=0,1) and a low-order swelling fitted to the sheet"""
    def __init__(s,c0,c1,d0,d1,sheet=None,mu=4,mv=3,reg=2e-4,bulge=None,push=0.,only=None):
        s.c0,s.c1,s.d0,s.d1=c0,c1,d0,d1; s.m=(mu,mv); s.c=np.zeros((mu*mv,3)); g=[np.linalg.norm(a(e)-b(f)) for a,e,b,f in ((c0,0,d0,0),(c0,1,d1,0),(c1,0,d0,1),(c1,1,d1,1))]; s.gap=max(g)
        if sheet is not None:
            u,v=np.meshgrid(np.linspace(.03,.97,34),np.linspace(.03,.97,22),indexing='ij'); u,v=u.ravel(),v.ravel(); F=s.phi(u,v); B=s.coons(u,v); deg=np.add.outer(np.arange(mu),np.arange(mv)).ravel(); R=np.kron(np.diag(reg*(1+deg)**3.),np.eye(3))
            for _ in range(5):
                Y=B+F@s.c; X,N=sheet.near(Y); X=X+N*push; d=((X-B)*N).sum(1); ok=np.linalg.norm(X-Y,axis=1)<.09
                if only is not None: ok&=only(Y)
                J=(F[:,:,None]*N[:,None,:]).reshape(len(F),-1)[ok]; Tn=(F[:,:,None,None]*(np.eye(3)[None]-N[:,:,None]*N[:,None,:])[:,None]*.5).transpose(0,2,1,3).reshape(3*len(F),-1); s.c=np.linalg.solve(J.T@J/ok.sum()+Tn.T@Tn/len(F)+R/len(deg),J.T@d[ok]/ok.sum()).reshape(-1,3)
            Y=B+F@s.c; X,N=sheet.near(Y); r=((Y-X)*N).sum(1)-push; s.res=(np.median(abs(r))*100,np.quantile(abs(r),.95)*100)
        if bulge is not None: s.c[0]+=bulge
    def phi(s,u,v): a,b=phi(u,s.m[0]),phi(v,s.m[1]); return (a[...,:,None]*b[...,None,:]).reshape(a.shape[:-1]+(-1,))
    def coons(s,u,v):
        u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); U,V=u[...,None],v[...,None]; P=lambda c,t:c(np.array([t]))[0]
        return (1-V)*s.c0(u)+V*s.c1(u)+(1-U)*s.d0(v)+U*s.d1(v)-((1-U)*(1-V)*P(s.c0,0)+U*(1-V)*P(s.c0,1)+(1-U)*V*P(s.c1,0)+U*V*P(s.c1,1))
    def __call__(s,u,v): return s.coons(u,v)+s.phi(*np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)))@s.c
    def grid(s,u,v): U,V=np.meshgrid(u,v,indexing='ij'); return s(U,V)
def knots(n,L=None,fine=None):
    """parameters 0..1; fine = (width at start, width at end) gets extra rows for a rounded crease"""
    return np.linspace(0,1,n)
def seam(G,H,r,n=7,lim=.45):
    """two grids that share the last column of G and the first of H, joined with a rounding of about r (metres)"""
    def cutback(Q):      # distance along each row from the seam
        d=np.concatenate([np.zeros((len(Q),1)),np.cumsum(np.linalg.norm(np.diff(Q,axis=1),axis=2),1)],1); return d
    a=G[:,::-1]; b=H; da,db=cutback(a),cutback(b); R=np.minimum(r,lim*np.minimum(da[:,-1],db[:,-1])); at=lambda Q,d,t:np.stack([np.stack([np.interp(t[i],d[i],Q[i,:,k]) for k in range(3)],-1) for i in range(len(Q))])
    na,nb=a.shape[1],b.shape[1]; ta=R[:,None]+(da[:,-1]-R)[:,None]*np.linspace(0,1,na)[None]**1.; tb=R[:,None]+(db[:,-1]-R)[:,None]*np.linspace(0,1,nb)[None]; pa,pb=at(a,da,ta),at(b,db,tb); t=np.linspace(0,1,n+2)[1:-1][None,:,None]; M=.5*(G[:,-1:]+H[:,:1]); mid=(1-t)**2*pa[:,:1]+2*t*(1-t)*M+t*t*pb[:,:1]
    return np.concatenate([pa[:,::-1],mid,pb],1)
tri=CS.tri; gnorm=CS.gnorm
def mesh(G,flip=False,out=None):
    """grid to a triangle mesh with normals that look out (away from the middle of the car)"""
    N=gnorm(G); c=np.array([0,np.clip(G[...,1].mean(),-1.6,1.6),.55]) if out is None else np.asarray(out,float); sg=np.sign(((G-c)*N).sum()); return G.reshape(-1,3),(N*sg).reshape(-1,3),tri(*G.shape[:2])
def cut(M,g): return CS.clip(*M,g)
def dist(X,P):
    """distance of points from a dense 3D polyline"""
    P=np.asarray(P); k=cKDTree(P); i=k.query(X)[1]; b=np.full(len(X),1e9)
    for a,c in ((np.maximum(i-1,0),i),(i,np.minimum(i+1,len(P)-1))):
        e=P[c]-P[a]; w=X-P[a]; t=np.clip((w*e).sum(1)/np.maximum((e*e).sum(1),1e-12),0,1); b=np.minimum(b,np.linalg.norm(w-e*t[:,None],axis=1))
    return b
def loops(T):
    """border edges of a mesh, chained; direction as in the triangles"""
    E=np.r_[T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]; key=E.min(1).astype(np.int64)*(T.max()+1)+E.max(1); u,i,c=np.unique(key,return_index=True,return_counts=True); B=E[i[c==1]]; nx={}
    for a,b in B: nx.setdefault(a,[]).append(b)
    out=[]
    while nx:
        a=next(iter(nx)); L=[a]
        while a in nx and nx[a]: b=nx[a].pop(); (nx.pop(a) if not nx[a] else 0); L.append(b); a=b
        if len(L)>3: out.append(np.array(L))
    return out
def weld(M,e=2e-5):
    X,N,T=M; k=np.round(X/e).astype(np.int64); u,i,v=np.unique(k,axis=0,return_index=True,return_inverse=True); v=v.ravel(); n=np.zeros((len(u),3)); np.add.at(n,v,N); T=v[T]; T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]; return X[i],nm(n),T.astype(np.int32)
def hem(M,r=.003,depth=.016,skip=None,lean=0.,small=2e-4):
    """turn the border in: a quarter round of radius r, then straight in by depth. skip(X) true where the border is no edge (the middle of the car)"""
    M=tidy(weld(M),small); X,N,T=M; out=[M]
    if not len(T): return out
    f=X[T].mean(1); kf=cKDTree(f)
    for L in loops(T):
        P=X[L]; cl=L[0]==L[-1]; ch=[(np.arange(len(L)),cl)]
        if skip is not None:
            s_=skip(P); bad=s_[:-1]&s_[1:]
            if bad.any():
                k=np.arange(len(L)-1)
                if cl: i0=np.where(bad)[0][0]; k=np.roll(k,-i0-1); bad=bad[k]
                ch=[]; run=[]
                for j,bb in zip(k,bad):
                    if bb: (ch.append((np.r_[run,run[-1]+1],False)) if run else 0); run=[]
                    else: run.append(j)
                if run: ch.append((np.r_[run,run[-1]+1],False))
        for idx,c in ch:
            I=L[idx.astype(int)]; P=X[I]; n=N[I].copy()
            if len(P)<3: continue
            e=nm(np.diff(P,axis=0)); t=np.concatenate([e[:1],nm(e[:-1]+e[1:]),e[-1:]]) if not c else (lambda q:np.r_[q,q[:1]])(nm(np.roll(e,1,0)+e)); mid=np.abs(P[:,0])<6e-4
            if not c:
                for z in (0,-1):
                    if mid[z]: t[z]=[1 if t[z,0]>=0 else -1,0,0]; n[z,0]=0; n[z]=nm(n[z])
            o=nm(np.cross(t,n)); m=.5*(P[:-1]+P[1:]); own=kf.query(m)[1]; sg=np.sign(np.sign(((m-f[own])*.5*(o[:-1]+o[1:])).sum(1)).sum()) or 1; o=o*sg
            a=np.linspace(0,np.pi/2,5)[1:]; rows=[P]+[P+o*r*np.sin(q)-n*r*(1-np.cos(q)) for q in a]+[P+o*(r-lean*depth)-n*(r+depth)]; nr=[n]+[n*np.cos(q)+o*np.sin(q) for q in a]+[o]; G=np.stack(rows,1); H=np.stack(nr,1); tt=tri(*G.shape[:2])
            v=G.reshape(-1,3); w=np.cross(v[tt[:,1]]-v[tt[:,0]],v[tt[:,2]]-v[tt[:,0]]); fl=(w*H.reshape(-1,3)[tt].mean(1)).sum()<0; out.append((v,H.reshape(-1,3),tt[:,::-1] if fl else tt))
    return out
def tidy(M,small):
    """drop crumbs left by the cuts"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    X,N,T=M
    if not len(T): return M
    e=np.r_[T[:,:2],T[:,1:]]; l=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(X),)*2),False)[1][T[:,0]]; ar=.5*np.linalg.norm(np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]),axis=1); s=np.bincount(l,ar); return X,N,T[s[l]>max(small,.02*s.max())]
class Field:
    """one smooth low-order surface over a slanted plane, through measured lines (strong) and the sheet (weak); panels are cut out of it"""
    def __init__(s,lines,pts,deg=(5,4),d=(.72,-.69,0),reg=1e-5,wp=.5,fair=0.):
        s.d=nm(A(d,float)); s.a=nm(np.array([-s.d[1],s.d[0],0])); s.v=np.cross(s.a,s.d); s.v*=np.sign(s.v[2]); P=np.r_[tuple(lines)+(pts,)]; w=np.r_[np.concatenate([np.full(len(l),1/len(l)**.5) for l in lines]),np.full(len(pts),wp/len(pts)**.5)]; q=s.uv(P); s.lo,s.hi=q.min(0),q.max(0); s.deg=deg; B=s.B(q)*w[:,None]; k=np.add.outer(np.arange(deg[0]+1),np.arange(deg[1]+1)).ravel(); M=B.T@B+reg*np.diag(np.maximum(k-1,0)**4.)+(fair*s.bend(q) if fair else 0); s.c=np.linalg.solve(M,B.T@((P@s.d)*w)); r=s.B(q)@s.c-P@s.d; j=np.cumsum([0]+[len(l) for l in lines]); s.res=[round(float(np.abs(r[j[i]:j[i+1]]).max()*100),2) for i in range(len(lines))]
    def bend(s,q,m=44):
        """how much the curvature changes over the surface (squares of the third derivatives, mean over the part that has data): kills ripples, keeps large soft forms"""
        x,y=[a.ravel() for a in np.meshgrid(np.linspace(-1,1,m),np.linspace(-1,1,m),indexing='ij')]; x=np.sin(x*np.pi/2)*.999; y=np.sin(y*np.pi/2)*.999; g=np.stack([(x+1)/2*(s.hi[0]-s.lo[0])+s.lo[0],(y+1)/2*(s.hi[1]-s.lo[1])+s.lo[1]],1); k=cKDTree(q).query(g)[0]<.10; x,y=x[k],y[k]; from numpy.polynomial import legendre as L
        def D(t,n,o): I=np.eye(n+1); return np.stack([L.legval(t,L.legder(I[i],o) if o else I[i]) for i in range(n+1)],1)
        ku,kv=2/(s.hi-s.lo); R=0
        for a,b,f in ((3,0,1),(2,1,3),(1,2,3),(0,3,1)): J=(D(x,s.deg[0],a)[:,:,None]*D(y,s.deg[1],b)[:,None,:]).reshape(len(x),-1)*ku**a*kv**b; R=R+f*J.T@J/len(x)
        return R
    def uv(s,P): P=np.asarray(P,float); return np.stack([P@s.a,P@s.v],-1)
    def B(s,q):
        x=2*(q-s.lo)/(s.hi-s.lo)-1; L=np.polynomial.legendre.legvander; a,b=L(x[...,0],s.deg[0]),L(x[...,1],s.deg[1]); return (a[...,:,None]*b[...,None,:]).reshape(a.shape[:-1]+(-1,))
    def at(s,q): q=np.asarray(q,float); h=s.B(q)@s.c; return q[...,:1]*s.a+q[...,1:]*s.v+h[...,None]*s.d
    def on(s,P): return s.at(s.uv(np.asarray(P,float)))
    def lay(s,P,ax=0,most=.05):
        """slide points along one axis (0: seen from the side) onto the surface, so their place in that view stays as measured"""
        P=np.array(P,float); x0=P[:,ax].copy()
        for _ in range(15): Y,N=s.near(P); t=((Y-P)*N).sum(1)/np.where(np.abs(N[:,ax])<.25,.25*np.sign(N[:,ax]+1e-9),N[:,ax]); P[:,ax]=np.clip(P[:,ax]+np.clip(t,-.01,.01),x0-most,x0+most)
        return s.on(P)
    def nrm(s,q,f=None,e=1e-3):
        f=f or s.at; a,b=A([e,0]),A([0,e]); n=nm(np.cross(f(q+a)-f(q-a),f(q+b)-f(q-b))); return n*np.sign((n@s.d).sum())
    def near(s,P): q=s.uv(P); return s.at(q),s.nrm(q)
    def lift(s,M,h):
        """add a height h(X) along the normal and renew the normals (after cutting)"""
        g=lambda q:(lambda X:X+s.nrm(q)*h(X)[...,None])(s.at(q)); q=s.uv(M[0]); return g(q),s.nrm(q,g),M[2]
    def inside(s,L,w=0.):
        """>0 inside a closed line on the surface, in metres, less w"""
        L=np.asarray(L); q=s.uv(L)
        D=np.r_[L,L[:1]]; D=np.concatenate([np.linspace(a,b,max(2,int(np.linalg.norm(b-a)/.004)+1))[:-1] for a,b in zip(D[:-1],D[1:])]+[D[-1:]]); D=s.on(D); return lambda P:np.where(pip(q,s.uv(P)),1.,-1.)*dist(P,D)-w
    def mesh(s,q0,q1,d=.01):
        u=np.linspace(q0[0],q1[0],int((q1[0]-q0[0])/d)+2); v=np.linspace(q0[1],q1[1],int((q1[1]-q0[1])/d)+2); G=s.at(np.stack(np.meshgrid(u,v,indexing='ij'),-1)); X,N,T=mesh(G); N*=np.sign((N@s.d).sum()); return X,N,T
def symfield(L,X,*a,zs=(.3,1.),y0=2.3,**k):
    """field over one half that crosses the middle of the car without a kink: the half beyond is refitted as the mirror image of this one"""
    F=Field(L,X,*a,**k)
    for _ in range(5):
        x,z=[g.ravel() for g in np.meshgrid(np.linspace(0,.24,13),np.linspace(*zs,16))]; P=np.stack([x,np.full(len(x),y0),z],1); P=F.lay(P,ax=1,most=.3); P=P[np.abs(P[:,1]-y0)<.28]; F=Field(list(L)+[P*[-1,1,1]]*3,X,*a,**k)
    F.res=F.res[:len(L)]; return F
def merge(ms):
    X=np.concatenate([m[0] for m in ms]); N=np.concatenate([m[1] for m in ms]); o=np.cumsum([0]+[len(m[0]) for m in ms]); return X,N,np.concatenate([m[2]+k for m,k in zip(ms,o)]).astype(np.int32)

# ---- shared by the cars
BODY,GLASS,DARK,LAMP,BAR,BLACK=1,2,3,5,6,7; GAP=.0022; R0=.0028      # half a gap of 4.4 mm; radius of the turned edge
sd=lambda a,b,n=30:np.linspace(a,b,n); ss=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1)); yz=lambda P:np.asarray(P)[...,1:]; lin=lambda a,b:Cv(np.linspace(A(a,float),A(b,float),20),1); mirc=lambda c:Cv(c.f*[-1,1,1],12)
class Out:
    def __init__(s): s.m=[]; s.info={}
    def add(s,tag,ms,both=True):
        ms=merge(ms if isinstance(ms,list) else [ms])
        if not len(ms[2]): return
        s.m.append((tag,ms)); 
        if both: s.m.append((tag,(ms[0]*[-1,1,1],ms[1]*[-1,1,1],ms[2][:,::-1])))
def snap(P,a=None,b=None):
    """move the ends of a line onto given points, fading over its length"""
    P=np.array(P,float); t=np.linspace(0,1,len(P))[:,None]
    if a is not None: P+=(A(a)-P[0])*(1-t)**2
    if b is not None: P+=(A(b)-P[-1])*t**2
    return P
def trim(M,*g):
    for f in g: M=cut(M,f(M[0])) if len(M[2]) else M
    return M
def away(c,w):
    """keep what is further than w from a line"""
    P=c if isinstance(c,np.ndarray) else c.f[::4]; return lambda X:dist(X,P)-w
def view(l,keep,w=0.):
    """side view line; keep=+1 keeps what is left of its way (y to the right, z up)"""
    l=CS.Line(np.asarray(l,float)); return lambda X:keep*l(X[:,1:])[0]-w
def pip(poly,P):
    """points of the plane inside a closed line"""
    a=np.asarray(poly); b=np.roll(a,-1,0); r=np.zeros(len(P),bool)
    for (x0,y0),(x1,y1) in zip(a,b): c=(y0>P[:,1])!=(y1>P[:,1]); r^=c&(P[:,0]<(x1-x0)*(P[:,1]-y0)/(y1-y0+1e-12)+x0)
    return r
sink=lambda M,h:(M[0]-M[1]*h,)+tuple(M[1:])
def split(M,f,at):
    """put mesh edges along the lines f(X)=a, so that a crease does not run in steps through the grid"""
    for a in at:
        if len(M[2]): v=f(M[0]); M=M if (v<a).all() or (v>a).all() else merge([m for m in (cut(M,v-a),cut(M,a-v)) if len(m[2])])
    return M
def ridge(s,h,r,up,dn):
    """section of a pressed edge: height h at s=0 with a rounded tip, running out over the lengths up (s>0) and dn"""
    return h*np.exp(-(np.sqrt(s*s+r*r)-r)/np.where(s>0,up,dn))
