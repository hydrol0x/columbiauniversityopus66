"""Small tools for solid parts: rings, turned parts, tubes, and plates cut from a drawing with rounded edges. A mesh is (points, normals, triangles)"""
import numpy as np, shapely; from shapely.geometry import Polygon; from scipy.spatial import Delaunay, cKDTree; from scipy.interpolate import make_lsq_spline
A=np.array; nm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12); sq=lambda v,e:np.sign(v)*np.abs(v)**e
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
def tri(nu,nv): i=np.arange(nu*nv).reshape(nu,nv); a,b,c,d=i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]; return np.concatenate([np.stack([a,b,c],-1).reshape(-1,3),np.stack([a,c,d],-1).reshape(-1,3)]).astype(np.int32)
def gnorm(X): return nm(np.cross(np.gradient(X,axis=0),np.gradient(X,axis=1)))
def dist(X,P):
    """distance of points from a dense 3D polyline"""
    P=np.asarray(P); k=cKDTree(P); i=k.query(X)[1]; b=np.full(len(X),1e9)
    for a,c in ((np.maximum(i-1,0),i),(i,np.minimum(i+1,len(P)-1))):
        e=P[c]-P[a]; w=X-P[a]; t=np.clip((w*e).sum(1)/np.maximum((e*e).sum(1),1e-12),0,1); b=np.minimum(b,np.linalg.norm(w-e*t[:,None],axis=1))
    return b
def weld(M,e=2e-5):
    X,N,T=M; k=np.round(X/e).astype(np.int64); u,i,v=np.unique(k,axis=0,return_index=True,return_inverse=True); v=v.ravel(); n=np.zeros((len(u),3)); np.add.at(n,v,N); T=v[T]; T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]; return X[i],nm(n),T.astype(np.int32)
def wind(X,N,T):
    """turn the triangles so that they agree with the normals"""
    X,N=np.asarray(X,float).reshape(-1,3),np.asarray(N,float).reshape(-1,3); T=np.asarray(T).copy(); f=(np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]])*N[T].mean(1)).sum(1)<0; T[f]=T[f][:,::-1]; return X,N,T.astype(np.int32)
def smooth(X,T):
    f=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]); N=np.zeros_like(X); [np.add.at(N,T[:,a],f) for a in range(3)]; return nm(N)
def quads(k,m,ring=True):
    """triangles of k rows with m points each; ring: each row is closed"""
    i=np.arange(k-1)[:,None]*m; a=np.arange(m if ring else m-1); b=(a+1)%m; return np.concatenate([np.stack([i+a,i+b,i+b+m],-1).reshape(-1,3),np.stack([i+a,i+b+m,i+a+m],-1).reshape(-1,3)])
def closed(W,out,caps=(1,1)):
    """rows of closed rings (k,m,3), first and last filled with a fan; out: a point inside"""
    k,m=W.shape[:2]; X=W.reshape(-1,3); T=quads(k,m); X=np.r_[X,W[0].mean(0)[None],W[-1].mean(0)[None]]; n=k*m; r=np.arange(m); F=[np.stack([(r+1)%m,r,np.full(m,n)],1),np.stack([r+(k-1)*m,(r+1)%m+(k-1)*m,np.full(m,n+1)],1)]; T=np.concatenate([T]+[f for f,c in zip(F,caps) if c]); f=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]])
    if ((X[T].mean(1)-np.asarray(out))*f).sum()<0: T=T[:,::-1]
    return X,smooth(X,T),T.astype(np.int32)
def creased(P,sharp=35.):
    """profile with doubled points where it bends sharply: (points, unit normals to the left)"""
    P=np.asarray(P,float); d=nm(np.diff(P,axis=0)); n=np.stack([-d[:,1],d[:,0]],1); O=[P[0]]; M=[n[0]]
    for i in range(1,len(P)-1):
        if n[i-1]@n[i]<np.cos(np.radians(sharp)): O+=[P[i],P[i]]; M+=[n[i-1],n[i]]
        else: O.append(P[i]); M.append(nm(n[i-1]+n[i]))
    return A(O+[P[-1]]),A(M+[n[-1]])
def turned(P,m=96,a0=0.,a1=2*np.pi,sharp=35.):
    """profile (x along the axle, radius) turned round the x axis; the outside is to the left of the way along the profile"""
    P,n=creased(P,sharp); full=a1-a0>6.28; a=np.linspace(a0,a1,m,endpoint=not full); c,s=np.cos(a),np.sin(a); f=lambda q:np.stack([np.broadcast_to(q[:,:1],(len(q),len(a))),q[:,1:]*c,q[:,1:]*s],-1); X,N=f(P),f(n); T=quads(len(P),len(a),full); d=np.r_[np.linalg.norm(np.diff(P,axis=0),axis=1),1]>1e-9; k=len(T)//2; w=np.repeat(d[:-1],len(a) if full else len(a)-1); return wind(X,N,T[np.r_[w,w]])
def tube(C,r,m=12,ends=True,up=(0,0,1),flat=1.):
    """round bar along the points C; r: number or one per point; flat: height against width"""
    C=np.asarray(C,float); r=np.broadcast_to(np.asarray(r,float),(len(C),)); T_=nm(np.gradient(C,axis=0)); u=nm(np.asarray(up,float)-(T_@np.asarray(up,float))[:,None]*T_); v=np.cross(T_,u); a=np.linspace(0,2*np.pi,m,endpoint=False); W=C[:,None]+r[:,None,None]*(np.cos(a)[None,:,None]*v[:,None]+flat*np.sin(a)[None,:,None]*u[:,None]); return closed(W,C.mean(0),(ends,ends)) if not ends else _tube(W,C,ends)
def loop(C,r,m=12,up=(0,0,1)):
    """round bar closed to a ring"""
    C=np.asarray(C,float); T_=nm(np.roll(C,-1,0)-np.roll(C,1,0)); up=np.asarray(up,float); up=np.broadcast_to(up,C.shape); u=nm(up-(T_*up).sum(1,keepdims=True)*T_); v=np.cross(T_,u); a=np.linspace(0,2*np.pi,m,endpoint=False); n=np.cos(a)[None,:,None]*v[:,None]+np.sin(a)[None,:,None]*u[:,None]; W=C[:,None]+r*n; return wind(np.r_[W,W[:1]],np.r_[n,n[:1]],quads(len(C)+1,m))
def rbox(c,size,e=.35,n=16,m=32,f=None):
    """soft box: middle, breadths in x, y, z, e: 1 round, 0 sharp; f(points in -1..1) may push it about"""
    t=np.linspace(-1,1,n); t=np.sin(.5*np.pi*t); a=np.linspace(0,2*np.pi,m,endpoint=False); r=np.maximum(1-np.abs(t)**(2/e),1e-4)**(e/2); W=np.stack([r[:,None]*sq(np.cos(a),e),r[:,None]*sq(np.sin(a),e),np.broadcast_to(t[:,None],(n,m))],-1); W=W*.5*np.asarray(size,float); W=W if f is None else f(W); return closed(W+np.asarray(c,float),np.asarray(c,float))
def _tube(W,C,ends):
    X,N,T=closed(W,C.mean(0)); k,m=W.shape[:2]; n=nm(W-C[:,None]).reshape(-1,3); f=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]); N=np.r_[n,N[-2:]]; return wind(X,N,T)
def ringpts(r,step):
    """points along a closed drawing line, evenly, corners kept where it bends; with outward normals for a ring that runs against the clock"""
    r=np.asarray(r)[:-1] if np.allclose(r[0],r[-1]) else np.asarray(r); L=np.r_[0,np.cumsum(np.linalg.norm(np.roll(r,-1,0)-r,axis=1))]; n=max(8,int(round(L[-1]/step))); t=np.linspace(0,L[-1],n,endpoint=False); p=np.stack([np.interp(t,L,np.r_[r[:,k],r[0,k]]) for k in (0,1)],1); d=nm(np.roll(p,-1,0)-np.roll(p,1,0)); return p,np.stack([d[:,1],-d[:,0]],1)
def region(poly,h,step=None,extra=None):
    """fill a drawing: points, triangles, and for each border line (where it starts, how many points, outward normals)"""
    poly=shapely.geometry.polygon.orient(poly,1.); B=[];O=[];off=[0]
    for r in [poly.exterior]+list(poly.interiors): p,o=ringpts(r.coords,step or h); B.append(p); O.append(o); off.append(off[-1]+len(p))
    P=np.concatenate(B); x0,y0,x1,y1=poly.bounds; x=np.arange(x0,x1+h,h*.9); y=np.arange(y0,y1+h,h); X,Y=np.meshgrid(x,y,indexing='ij'); Y=Y+(np.arange(len(x))%2)[:,None]*h/2; I=np.stack([X.ravel(),Y.ravel()],1); I=I if extra is None else np.r_[extra,I[cKDTree(extra).query(I)[0]>.6*h]]; I=I[shapely.contains_xy(poly,I[:,0],I[:,1])]; I=I[cKDTree(P).query(I)[0]>(.6 if extra is None else .3)*(step or h)] if len(I) else I; G=np.r_[P,I]; pl=Polygon(B[0],B[1:]); T=Delaunay(G).simplices; c=G[T].mean(1); T=T[shapely.contains_xy(pl.buffer(1e-7),c[:,0],c[:,1])]; a=G[T]; u,v=a[:,1]-a[:,0],a[:,2]-a[:,0]; ar=np.abs(u[:,0]*v[:,1]-u[:,1]*v[:,0]); return G,T[ar>1e-10],off,O
def frame_of(f,p,e=1e-4):
    """surface f(p)->(n,3): points, normals, and the two directions of the drawing"""
    a=(f(p+[e,0])-f(p-[e,0]))/(2*e); b=(f(p+[0,e])-f(p-[0,e]))/(2*e); return f(p),nm(np.cross(a,b)),a,b
def plate(poly,f,h=.008,step=.005,R=.0015,wall=.02,back=None,turn=3):
    """a plate with this outline (and holes), its face on the surface f(p); edges rounded with R, walls going back by wall (number or function of p) against `back` (default: the face's normal)"""
    G,T,off,O=region(poly.buffer(-R),h,step); X,N,a,b=frame_of(f,G); M=[wind(X,N,T)]
    for k,o in enumerate(O):
        i=np.arange(off[k],off[k+1]); P,n=X[i],N[i]; o3=o[:,:1]*a[i]+o[:,1:]*b[i]; o3=nm(o3-(o3*n).sum(1,keepdims=True)*n); w=(wall(G[i]) if callable(wall) else np.full(len(i),wall))[:,None]; bk=-n if back is None else np.broadcast_to(np.asarray(back,float),n.shape); t=np.linspace(0,np.pi/2,turn+1); rows=[P+o3*R*np.sin(x)-n*R*(1-np.cos(x)) for x in t]; rows.append(rows[-1]+bk*w); nr=[n*np.cos(x)+o3*np.sin(x) for x in t]+[o3]; W=np.stack(rows); M.append(wind(W,np.stack(nr),quads(len(rows),len(i))))
    return merge(M)
def merge(ms):
    X=np.concatenate([m[0] for m in ms]); N=np.concatenate([m[1] for m in ms]); o=np.cumsum([0]+[len(m[0]) for m in ms]); return X,N,np.concatenate([m[2]+k for m,k in zip(ms,o)]).astype(np.int32)
def moved(m,R=None,t=(0,0,0)):
    """turned by the matrix R, then shifted"""
    X,N,T=m; R=np.eye(3) if R is None else np.asarray(R,float); return X@R.T+np.asarray(t,float),N@R.T,(T if np.linalg.det(R)>0 else T[:,::-1])
def count(ms): return sum(len(m[1][2]) for m in ms)
