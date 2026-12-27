"""Creases and pockets pressed into the skin. Each follows one smooth curve; the height depends only on the exact distance to it, so nothing is noisy, and rows of mesh points run along it."""
import numpy as np; from scipy.interpolate import CubicSpline, PchipInterpolator; from scipy.spatial import cKDTree; from car_skin import nm, ss
A=np.array
class Line:
    """smooth curve on the bare skin S0 (left half), with its sideways direction (up, or outwards)"""
    def __init__(s,S,P,up=(0,0,1),k=0,close=None,knot=.012):
        P=np.asarray(P,float)
        if k: from car_mesh import Cv; a=np.abs(P[0,0])<1e-6; P=Cv(np.r_[P[::-1][:-1]*[-1,1,1],P],k).f if a else Cv(P,k).f; P=P[P[:,0]>=-1e-9] if a else P
        keep=S.press; S.press=None; q=S.find(P); X=S.at(q); X[np.abs(P[:,0])<1e-6,0]=0
        l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]; ok=np.r_[True,np.diff(l)>1e-6]; l,X,q=l[ok],X[ok],q[ok]; n=max(12,int(l[-1]/knot)); t=np.linspace(0,l[-1],n); X=np.stack([np.interp(t,l,X[:,j]) for j in range(3)],1); m=[abs(X[0,0])<1e-6,abs(X[-1,0])<1e-6]; e=[(1,nm(A([X[k+1 if k==0 else k][0]-X[k if k==0 else k-1][0],0,0]))) if q_ else (2,np.zeros(3)) for k,q_ in ((0,m[0]),(n-1,m[1]))]; s.f=CubicSpline(t,X,bc_type=tuple(e)); s.d1,s.d2=s.f.derivative(),s.f.derivative(2); s.len=t[-1]; s.t=np.linspace(0,s.len,max(50,int(s.len/.002))); s.tree=cKDTree(s.f(s.t)); N=S.nrm0(S.find(s.f(s.t))); S.press=keep
        L=nm(np.cross(N,nm(s.d1(s.t)))); sg=np.sign((L*np.asarray(up,float)).sum()) if close is None else np.sign((L*(np.asarray(close)-s.f(s.t))).sum()); L[[0,-1]]=np.where(np.array(m)[:,None],L[[0,-1]]*[0,1,1],L[[0,-1]]); s.L=CubicSpline(s.t,nm(L)*sg)
    def dist(s,X,reach):
        """(which points, their place on the line, signed distance)"""
        X=X*np.where(X[:,:1]<0,[-1.,1.,1.],1.); d,i=s.tree.query(X,distance_upper_bound=reach); k=np.where(np.isfinite(d))[0]; t=s.t[i[k]]; x=X[k]
        h=s.t[1]-s.t[0]; lo,hi=np.maximum(t-1.5*h,0),np.minimum(t+1.5*h,s.len)
        for _ in range(8): r=x-s.f(t); a=s.d1(t); t=np.clip(t+(r*a).sum(1)/np.maximum((a*a).sum(1)-(r*s.d2(t)).sum(1),.1),lo,hi)
        r=x-s.f(t); return k,t,np.linalg.norm(r,axis=1)*np.sign((r*s.L(t)).sum(1))
    def rows(s,S,off,a=0.,b=None,step=.006):
        t=np.linspace(a,s.len if b is None else b,max(4,int(((s.len if b is None else b)-a)/step)))
        if np.linalg.norm(s.f(t[0])-s.f(t[-1]))<.002: t=t[:-1]      # closed
        keep=S.press; S.press=None; o=[S.find(s.f(t)+s.L(t)*w) for w in off]; S.press=keep
        for q in o:
            if abs(s.f(t[0])[0])<1e-6: q[0,1]=0
            if abs(s.f(t[-1])[0])<1e-6: q[-1,1]=0
        return o
def course(line,P,axis=1):
    """a width or height along a line, given at places (coordinate, value); axis 0: x, 1: y"""
    P=np.asarray(P,float); P=P[P[:,0].argsort()]; P=np.r_[P[:1]-[.05,0],P,P[-1:]+[.05,0]]; f=PchipInterpolator(P[:,0],P[:,1]); lo,hi=P[0,0],P[-1,0]; return lambda t:f(np.clip(line.f(t)[...,axis],lo,hi))
class Crease:
    """line where two faces meet: height H on the line, falling to nothing over the widths up and dn; r rounds the edge"""
    def __init__(s,line,H,up,dn,rad=.006,p=3.,off=None):
        f=lambda v:v if callable(v) else (lambda t,v=v:np.full(np.shape(t),float(v))); s.line,s.H,s.up,s.dn,s.p=line,f(H),f(up),f(dn),p; t=np.linspace(0,line.len,60); a=.5*p*(s.H(t)/s.up(t)+s.H(t)/s.dn(t)).max(); s.r=max(.0006,rad*a); s.reach=max(s.up(t).max(),s.dn(t).max())+.01; e=max(.0012,1.3*s.r); s.off=(0,-e,e,-2.6*e,2.6*e) if off is None else off; s.wide=[g*k for k in (.012,.022,.034,.048) for g in (-1,1) if k>4*e]
    def __call__(s,X):
        o=np.zeros(len(X)); k,t,d=s.line.dist(X,s.reach); a=np.sqrt(d*d+s.r**2)-s.r; o[k]=s.H(t)*np.maximum(1-a/np.where(d>0,s.up(t),s.dn(t)),0)**s.p; return o
    def rows(s,S): return s.line.rows(S,s.off)
    def more(s,S): return s.line.rows(S,s.wide,step=.009)
class Pocket:
    """closed area pushed in by depth D, with a slope of width w at its border (line: L points inwards); cup: a hollow with a crisp rim"""
    def __init__(s,line,D,w=.006,reach=.4,cup=False): s.line,s.D,s.w,s.reach,s.cup=line,D,w,reach,cup; e=.5*w; s.off=(-.0062,-.0028,-.0011,.0011,.0028,.0066,.0125) if cup else (-e-.0015,-e,0,e,e+.0015)
    def __call__(s,X): o=np.zeros(len(X)); k,t,d=s.line.dist(X,s.reach); r=.0009; o[k]=-s.D*(1-(1-np.clip(.5*(d+np.sqrt(d*d+r*r))/s.w,0,1))**2.2) if s.cup else -s.D*ss(d/s.w+.5); return o
    def rows(s,S): return s.line.rows(S,s.off)
def rounded(pts,r,bow=0.,n=24):
    """closed outline with corners of radius r"""
    from shapely.geometry import Polygon; p=np.asarray(Polygon(pts).buffer(-r,n).buffer(r,n).exterior.coords)[:-1]; return p
def press(S,forms):
    """hang the forms on the skin: heights and rows"""
    def h(X): Y=X.reshape(-1,3); o=np.zeros(len(Y)); [np.add(o,f(Y),out=o) for f in forms]; return o.reshape(X.shape[:-1])
    S.press=h; S.rows=[q for f in forms if hasattr(f,'rows') for q in f.rows(S)]; S.more=[q for f in forms if hasattr(f,'more') for q in f.more(S)]; return S
def tie_rows(S,curves):
    """where a row crosses a curve, the curve gets a sample there: the crease then runs into the edge of both panels at the same point"""
    from shapely.geometry import LineString; from shapely import STRtree
    rows=[LineString(q) for q in S.rows]; tree=STRtree(rows); n=0
    for c in curves.values():
        t=np.linspace(0,c.len,max(20,int(c.len/.002))); q=c.q(t); L=LineString(q); u=[]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
        for i in tree.query(L):
            X=rows[i].intersection(L)
            for g in getattr(X,'geoms',[X]):
                if g.geom_type=='Point' and not X.is_empty: u.append(np.interp(L.project(g),l,t))
        if c.mid:      # rows end on the middle line
            o=np.argsort(q[:,0]); e=[w[k][0] for w in S.rows for k in (0,-1) if abs(w[k][1])<1e-9]; u=[float(np.interp(x,q[o,0],t[o])) for x in e if q[:,0].min()<x<q[:,0].max()]
        u=sorted(x for x in u if .004<x<c.len-.004); k=[]
        for x in u: 
            if not k or x-k[-1]>.0010: k.append(x)
        if k: k=np.array(k); a=c.at_; d=np.abs(a[:,None]-k[None]).min(1); a=a[(d>.0024)|(a==0)|(a==c.len)]; c.at_=np.sort(np.r_[a,k]); n+=len(k)
    return n
def crest(S,line,P,n=4):
    """height along a line that brings the finished edge to the wanted points P: an even polynomial of the distance to the skin"""
    P=np.asarray(P,float); q=S.find(P); d=((P-S.ev(q))*S.nrm0(q)).sum(1); t=line.t[line.tree.query(P)[1]]; f=np.polynomial.Polynomial.fit((t/line.len)**2,d,n); return lambda u:f((np.asarray(u)/line.len)**2)
class Glass:
    """one calm surface for a pane: a low polynomial over a plane, fitted to the skin at the pane's border. Up and down it is of second order only, so it never bends both ways"""
    def __init__(s,X,kind,w=None,bow=None):
        """bow: how far the middle line stands above the straight line from its lower to its upper end"""
        s.kind=kind; X=np.asarray(X,float)
        if bow is not None: k=X[np.abs(X[:,0])<1e-6]; p0,p1=k[k[:,2].argmin()],k[k[:,2].argmax()]; n=nm(np.cross([1.,0,0],p1-p0)); n*=np.sign(n[2]); t=np.linspace(.04,.96,90)[:,None]; X=np.r_[X,p0*(1-t)+p1*t+n*(4*bow*t*(1-t))]
        w=np.ones(len(X)) if w is None else w
        if kind=='side': s.R=np.eye(3)[[1,2,0]]
        else: c=X.copy(); c[:,0]=0; e=np.linalg.svd(c-c.mean(0),full_matrices=False)[2]; a=e[0]; a[0]=0; a=nm(a); s.R=np.stack([[1.,0,0],a,np.cross([1.,0,0],a)])
        L=X@s.R.T; s.c=L.mean(0); s.k=np.abs(L-s.c).max(0)+1e-9
        if kind!='side': s.c[0]=0; s.k[0]=np.abs(L[:,0]).max()
        s.e=[(i,j) for i in ((0,1,2) if kind=='side' else (0,2,4,6)) for j in range(3) if kind!='side' or i+j<4]; A=s.A(L); s.co=np.linalg.lstsq(A*w[:,None],L[:,2]*w,rcond=None)[0]; r=L[:,2]-A@s.co; s.res=np.abs(r)
    def A(s,L): a,b=((L-s.c)/s.k)[:,:2].T; return np.stack([a**i*b**j for i,j in s.e],1)
    def __call__(s,X,out):
        L=np.asarray(X)@s.R.T; f=lambda da=0,db=0:s.A(L+[da,db,0])@s.co; Y=L.copy(); Y[:,2]=f(); e=1e-3; N=np.stack([-(f(e)-f(-e))/(2*e),-(f(0,e)-f(0,-e))/(2*e),np.ones(len(L))],1)@s.R; N=nm(N); N*=np.sign((N*out).sum()); return Y@s.R,N
    def along(s,X,D):
        """push points along their directions D onto the pane: sideways nothing moves, so the gap round it stays"""
        X0=X=np.array(X); lim=lambda v,m:v*np.minimum(1,m/np.maximum(np.linalg.norm(v,axis=1),1e-9))[:,None]
        for _ in range(3): Y,N=s(X,D); X=X0+lim(X-X0+D*(((Y-X)*N).sum(1)/np.maximum((D*N).sum(1),.5))[:,None],.03)
        return X,s(X,D)[1]
