"""Panels out of one skin (car_skin.py). A gap is ONE curve on the skin; both panels end at that curve moved sideways along the surface by half the
gap, at the same places along it, so they face each other point for point. The moved curve is part of the mesh, nothing is clipped."""
import numpy as np, shapely; from shapely.geometry import LineString, Polygon; from scipy.spatial import Delaunay, cKDTree; from scipy.interpolate import CubicSpline
from car_skin import nm, ss; from car_mesh import tri
BODY,GLASS,DARK,RIM,LAMP,BAR,BLACK,TYRE,CHROME,RED,GUIDE,STEEL,FABRIC,PLASTIC,MIRROR,FRIT,AMBER,LENS,GLOWRED,PLATE,LINER=range(1,22);      # materials
R=.00175; STEP=.006; RHO=.0045      # radius of the turned edge, spacing along edges, corner radius
def sm(P,k):
    """few-knot smooth line through points, ends kept"""
    from car_mesh import Cv
    return Cv(P,k).f
class Curve:
    """a line on the skin; gap in metres (0: a free edge)"""
    def __init__(s,S,name,P,gap=.004,axes=None,k=None,mid=False,flange=.015):
        s.S,s.name,s.gap,s.mid,s.flange=S,name,gap,mid,flange; P=np.asarray(P,float)
        if k and abs(P[0,0])<1e-6 and P[-1,0]>.1: f=sm(np.r_[P[::-1][:-1]*[-1,1,1],P],2*k); f=.5*(f+f[::-1]*[-1,1,1]); h=len(f)//2; m=.5*(f[h-1]+f[h]); m[0]=0; P=np.r_[m[None],f[h:]]      # across the middle without a kink
        elif k: P=sm(P,k)
        d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; ok=np.r_[True,np.diff(d)>1e-7]; P,d=P[ok],d[ok]; n=max(5,int(d[-1]/.004)+1); t=np.linspace(0,d[-1],n); P=np.stack([np.interp(t,d,P[:,i]) for i in range(3)],1); q=S.find(P,axes)
        if mid: q[:,1]=0
        s.set(q)
    def set(s,q):
        X=s.S.at(q); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]; ok=np.r_[True,np.diff(l)>1e-6]; s.sp=CubicSpline(l[ok],q[ok]); s.len=l[-1]; n=max(2,int(round(s.len/STEP))); s.at_=np.linspace(0,s.len,n+1); s.off={}
    def q(s,t): return s.sp(np.clip(t,0,s.len))
    def p(s,t): return s.S.at(s.q(t))
    def frame(s,t):
        """point, direction, outward normal, left hand side (seen from outside, along the way)"""
        t=np.atleast_1d(np.asarray(t,float)); e=1e-3; a,b=np.clip(t-e,0,s.len),np.clip(t+e,0,s.len); q=s.q(t); P=s.S.at(q); T=nm(s.p(b)-s.p(a)); N=s.S.nrm(q); T=nm(T-(T*N).sum(1,keepdims=True)*N); return P,T,N,np.cross(N,T)
    def where(s,P):
        P=np.asarray(P,float); t=np.linspace(0,s.len,2000); x=t[cKDTree(s.p(t)).query(P)[1]]
        for h in (1e-3,1e-4,1e-5): u=np.clip(x+h*np.arange(-15,16),0,s.len); x=u[np.linalg.norm(s.p(u)-P,axis=1).argmin()]
        return float(x)
class Seg:
    """part of a curve in the outline of a panel, from a to b (a>b: against its way)"""
    def __init__(s,c,a=None,b=None): s.c=c; s.a=0. if a is None else a; s.b=c.len if b is None else b; s.d=1. if s.b>=s.a else -1.
    def rev(s): r=Seg(s.c,s.b,s.a); r.d=-s.d; return r
    def frame(s,t): P,T,N,B=s.c.frame(t); return P,T*s.d,N,B*s.d
def rev(c,a=None,b=None): return Seg(c,c.len if a is None else a,0. if b is None else b)
class Panel:
    """segs: closed outline, each part beginning where the last one ended. holes: closed curves or lists of segs. sink: how far it lies under the skin"""
    def __init__(s,S,name,tag,segs,holes=(),sink=0.,h=.011,rho={},rows=(),flange=None,glass=None):
        s.S,s.name,s.tag,s.sink,s.h,s.rho,s.rows=S,name,tag,sink,h,rho,rows; s.warn=[]; s.flange=flange; s.glass=glass; s.edges=[s.outline([g if isinstance(g,Seg) else Seg(g) for g in segs],False)]+[s.outline([g if isinstance(g,Seg) else Seg(g) for g in (x if isinstance(x,(list,tuple)) else [x])],True) for x in holes]; s.fill()
        for _ in range(4):
            if not s.thin(): break
            s.fill()
        s.pane()
    def pane(s):
        """glass: its own calm surface instead of the skin"""
        if s.glass is not None: D=s.N.copy(); D[:s.nb]=np.concatenate([e['n'] for e in s.edges]); s.X,s.N=s.glass.along(s.X+D*s.sink,D); s.X=s.X-D*s.sink; m=np.abs(s.q[:,1])<1e-9; s.X[m,0]=0; s.N[m,0]=0; s.N=nm(s.N)
    def outline(s,G,hole):
        S=s.S; raw=np.concatenate([g.c.q(np.linspace(g.a,g.b,max(3,int(abs(g.b-g.a)/.01)+2)))[:-1] for g in G]); x,y=raw.T; ccw=np.sign((x*np.roll(y,-1)-np.roll(x,-1)*y).sum())*S.o; side=ccw*(-1 if hole else 1)      # side=+1: the panel is on the left
        n=len(G); cor=[]; w=lambda g:0. if g.c.mid else g.c.gap/2+R
        for i in range(n):      # corner between part i and i+1
            A,B=G[i],G[(i+1)%n]; P,Ta,Na,Ba=[v[0] for v in A.frame(A.b)]; P2,Tb,Nb,Bb=[v[0] for v in B.frame(B.a)]; miss=np.linalg.norm(P-P2)
            if miss>4e-4: s.warn.append('%s: %s and %s miss each other by %.1f mm'%(s.name,A.c.name,B.c.name,miss*1e3))
            if n==1 and np.linalg.norm(Ta-Tb)<.2: cor.append(dict(kind='none')); continue
            if A.c.mid or B.c.mid: cor.append(dict(kind='mid')); continue
            N=nm(Na+Nb); ex=nm(Ta-(Ta@N)*N); ey=np.cross(N,ex)*side; tb=np.array([Tb@ex,Tb@ey]); turn=np.arctan2(tb[1],tb[0]); C=.5*(P+P2); two=lambda X:np.stack([(X-C)@ex,(X-C)@ey],1); wa,wb=w(A),w(B)
            if abs(turn)<np.radians(22): cor.append(dict(kind='smooth',w=.5*(wa+wb))); continue
            lm=.045+9*max(wa,wb); la,lb=min(lm,.48*abs(A.b-A.a)),min(lm,.48*abs(B.b-B.a)); ta=np.linspace(0,la,int(la/5e-4)+2); tb_=np.linspace(0,lb,int(lb/5e-4)+2)
            def off(g,t,o): Q,T_,N_,B_=g.frame(t); return two(Q+B_*side*o)
            rho=s.rho.get((A.c.name,B.c.name),s.rho.get((B.c.name,A.c.name),RHO)); done=False
            if turn>0:
                while rho>2e-4:
                    a=off(A,A.b-A.d*ta,wa+rho); b=off(B,B.a+B.d*tb_,wb+rho); X=LineString(a).intersection(LineString(b))
                    if not X.is_empty:
                        X=X if X.geom_type=='Point' else list(getattr(X,'geoms',[X]))[0]; c=np.array(X.coords[0]); ia,ib=np.linalg.norm(a-c,axis=1).argmin(),np.linalg.norm(b-c,axis=1).argmin(); ea,eb=A.b-A.d*ta[ia],B.a+B.d*tb_[ib]; p0,p1=off(A,[ea],wa)[0]-c,off(B,[eb],wb)[0]-c; a0=np.arctan2(p0[1],p0[0]); da=(np.arctan2(p1[1],p1[0])-a0)%(2*np.pi); da=da if da<np.pi*1.2 else da-2*np.pi; m=max(3,int(np.ceil(min(max(abs(da)/.30,abs(da)*rho/STEP),abs(da)*rho/.0017)))); an=a0+da*np.linspace(0,1,m+1)[1:-1]; r=np.linspace(np.linalg.norm(p0),np.linalg.norm(p1),m+1)[1:-1]; u=np.stack([np.cos(an),np.sin(an)],1); xy=c+u*r[:,None]; done=True; break
                    rho*=.6
                if not done: s.warn.append('%s: no corner between %s and %s'%(s.name,A.c.name,B.c.name)); cor.append(dict(kind='smooth',w=.5*(wa+wb))); continue
            else:      # the panel lies round its neighbour's corner: same centre as the neighbour's rounding, so the gap stays even
                while rho>2e-4 and not done:
                    r_=rho+(.5*(wa+wb) if A.c.gap+B.c.gap>0 else 0); a=off(A,A.b-A.d*ta,-r_); b=off(B,B.a+B.d*tb_,-r_); X=LineString(a).intersection(LineString(b))
                    if X.is_empty: rho*=.6; continue
                    X=X if X.geom_type=='Point' else list(getattr(X,'geoms',[X]))[0]; c=np.array(X.coords[0]); ia,ib=np.linalg.norm(a-c,axis=1).argmin(),np.linalg.norm(b-c,axis=1).argmin(); ea,eb=A.b-A.d*ta[ia],B.a+B.d*tb_[ib]; p0,p1=off(A,[ea],wa)[0]-c,off(B,[eb],wb)[0]-c; a0=np.arctan2(p0[1],p0[0]); da=(np.arctan2(p1[1],p1[0])-a0+np.pi)%(2*np.pi)-np.pi; rr=np.linalg.norm(p0); m=max(3,int(np.ceil(min(abs(da)/.22,abs(da)*rr/.0018)))); an=a0+da*np.linspace(0,1,m+1)[1:-1]; r=np.linspace(rr,np.linalg.norm(p1),m+1)[1:-1]; u=np.stack([np.cos(an),np.sin(an)],1); xy=c+u*r[:,None]; u=-u; done=True
                if done: cor.append(dict(kind='corner',n=N,ea=ea,eb=eb,p=C+xy[:,:1]*ex+xy[:,1:]*ey,o=u[:,:1]*ex+u[:,1:]*ey)); continue
                ea,eb=A.b,B.a; a0=-np.pi/2+0.; p0,p1=off(A,[ea],wa)[0],off(B,[eb],wb)[0]; a0=np.arctan2(p0[1],p0[0]); da=np.arctan2(p1[1],p1[0])-a0; da=(da+np.pi)%(2*np.pi)-np.pi; m=max(3,int(np.ceil(abs(da)/.35))); an=a0+da*np.linspace(0,1,m+1)[1:-1]; r=np.linspace(np.linalg.norm(p0),np.linalg.norm(p1),m+1)[1:-1]; u=np.stack([np.cos(an),np.sin(an)],1); xy=u*r[:,None]; u=-u
            cor.append(dict(kind='corner',n=N,ea=ea,eb=eb,p=C+xy[:,:1]*ex+xy[:,1:]*ey,o=u[:,:1]*ex+u[:,1:]*ey))
        O=dict(q=[],o=[],n=[],f=[],free=[],name=[],t=[])
        def put(q,o,n_,f,mid,nam,t): O['q'].append(q); O['n'].append(n_); O['o'].append(o); O['f'].append(np.full(len(q),f)); O['free'].append(np.full(len(q),mid)); O['name']+=[nam]*len(q); O['t'].append(np.asarray(t,float))
        for i,g in enumerate(G):
            c0,c1=cor[i-1],cor[i]; a=c0.get('eb',g.a); b=c1.get('ea',g.b); lo,hi=min(a,b),max(a,b); t=g.c.at_; t=t[(t>lo+.0016)&(t<hi-.0016)]; t=np.r_[lo,t,hi] if hi-lo>.004 else np.r_[lo,hi]; t=t if g.d>0 else t[::-1]; P,T,N,B=g.frame(t); o=np.full(len(t),w(g))
            if g.c.mid: q=g.c.q(t); put(q[1:-1],-B[1:-1]*side,N[1:-1],0,True,'mid',t[1:-1]); continue
            for c,e in ((c0,a),(c1,b)):
                if c['kind']=='smooth': o=o+(c['w']-w(g))*(1-ss(np.abs(t-e)/.02))
            u=-B*side; w_=o.copy()
            for _ in range(3): q=S.find(P-u*w_[:,None]); w_=w_+o+((S.at(q)-P)*u).sum(1)      # so that the distance, seen along the shared normal, is exact
            for c,j in ((c0,0),(c1,-1)):
                if c['kind']=='mid': q[j,1]=0; u[j,0]=0; u[j]=nm(u[j])
            k=slice(0,len(t)-1) if c1['kind'] in ('smooth','none') else slice(0,len(t)); put(q[k],u[k],N[k],g.c.flange,False,g.c.name,t[k])
            if c1['kind']=='corner': qq=S.find(c1['p']); put(qq,c1['o'],np.repeat(c1['n'][None],len(qq),0),g.c.flange,False,'corner',np.zeros(len(qq)))
        E={k:np.concatenate(v) if k!='name' else np.array(v) for k,v in O.items()}; E['hole']=hole; X=S.at(E['q']); d=np.linalg.norm(X-np.roll(X,1,0),axis=1); ok=d>9e-4; pin=(np.abs(E['q'][:,1])<1e-9)&~E['free']; bad=np.where(~ok&pin)[0]; ok[pin]=1; ok[(bad-1)%len(ok)]&=pin[(bad-1)%len(ok)]; bad=np.where(pin&(np.roll(d,-1)<9e-4))[0]; ok[(bad+1)%len(ok)]&=pin[(bad+1)%len(ok)]; E={k:(v[ok] if k!='hole' else v) for k,v in E.items()}; return E
    def fill(s):
        S=s.S; L=[e['q'] for e in s.edges]; Q=np.concatenate(L); lo,hi=Q.min(0)-1,Q.max(0)+1; u,v=np.linspace(lo[0],hi[0],200),np.linspace(lo[1],hi[1],200); U,V=np.meshgrid(u,v,indexing='ij'); g=np.stack([U,V],-1); rough=shapely.contains_xy(Polygon(L[0]),U,V); a=np.linalg.norm(S.ev(g,1,0),axis=-1); b=np.linalg.norm(S.ev(g,0,1),axis=-1)
        me=lambda a,r,ax:np.where(r.any(ax),(a*r).sum(ax)/np.maximum(r.sum(ax),1),np.nan); fillnan=lambda y:np.interp(np.arange(len(y)),np.where(np.isfinite(y))[0],y[np.isfinite(y)]); cu=np.r_[0,np.cumsum(fillnan(me(a,rough,1))[:-1]*np.diff(u))]; cv=np.r_[0,np.cumsum(fillnan(me(b,rough,0))[:-1]*np.diff(v))]; s.fwd=lambda q:np.stack([np.interp(q[:,0],u,cu),np.interp(q[:,1],v,cv)],1); back=s.back=lambda x:np.stack([np.interp(x[:,0],cu,u),np.interp(x[:,1],cv,v)],1)
        W=[s.fwd(q) for q in L]; poly=Polygon(W[0],W[1:]); s.ok=poly.is_valid
        if not s.ok: s.warn.append(s.name+': outline crosses itself '+shapely.is_valid_reason(poly)); poly=poly.buffer(0)
        h=s.h; x=np.arange(W[0][:,0].min(),W[0][:,0].max()+h,h*.92); y=np.arange(W[0][:,1].min(),W[0][:,1].max()+h,h); XX,YY=np.meshgrid(x,y,indexing='ij'); YY=YY+(np.arange(len(x))%2)[:,None]*h/2; I=np.stack([XX.ravel(),YY.ravel()],1)
        Fx=[s.fwd(r) for r in (list(s.rows)+list(getattr(S,'rows',[])))]; 
        if Fx:
            Fx=np.concatenate(Fx); near=cKDTree(Fx).query_pairs(.0009,output_type='ndarray'); keep=np.ones(len(Fx),bool); keep[near.max(1)]=False; Fx=Fx[keep]; M_=[s.fwd(r) for r in getattr(S,'more',[])]
            if M_: M_=np.concatenate(M_); M_=M_[cKDTree(Fx).query(M_)[0]>.55*h]; near=cKDTree(M_).query_pairs(.45*h,output_type='ndarray'); keep=np.ones(len(M_),bool); keep[near.max(1)]=False; Fx=np.r_[Fx,M_[keep]]
            I=I[cKDTree(Fx).query(I)[0]>.55*h]; I=np.r_[Fx,I]
        shapely.prepare(poly); I=I[shapely.contains_xy(poly,I[:,0],I[:,1])]; bnd=poly.boundary; I=I[shapely.distance(shapely.points(I),bnd)>.5*STEP] if len(I) else I.reshape(0,2); B3=S.at(Q); kb=cKDTree(B3); 
        if len(I): d=kb.query(S.at(back(I)))[0]; I=I[d>.62*STEP]
        nb=len(Q); off=np.cumsum([0]+[len(q) for q in L]); E=np.concatenate([np.stack([np.arange(o,o+len(q)),np.r_[np.arange(o+1,o+len(q)),o]],1) for o,q in zip(off,L)]); WB=np.concatenate(W)
        for r in range(8):
            P=np.r_[WB,I]; T=Delaunay(P).simplices; c=P[T].mean(1); T=T[shapely.contains_xy(poly,c[:,0],c[:,1])]; K=np.sort(np.r_[T[:,:2],T[:,1:],T[:,[0,2]]],1); have=set((K[:,0].astype(np.int64)*len(P)+K[:,1]).tolist()); e=np.sort(E,1); miss=np.array([(int(a_)*len(P)+int(b_)) not in have for a_,b_ in e]); s.miss=int(miss.sum())
            if not s.miss or not len(I) or r==7: break
            m=.5*(P[E[miss,0]]+P[E[miss,1]]); l=np.linalg.norm(P[E[miss,0]]-P[E[miss,1]],axis=1); d,i=cKDTree(m).query(I); bad=d<l[i]*(1+r*.5)
            if not bad.any(): break
            I=I[~bad]
        if s.miss: s.warn.append('%s: %d edges of the outline are not in the mesh'%(s.name,s.miss))
        q=np.r_[Q,back(I)] if len(I) else Q; X=S.at(q); N=S.nrm(q); mid=np.abs(q[:,1])<1e-9; N[mid,0]=0; N=nm(N); X[mid,0]=0; f=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]); fl=(f*N[T].mean(1)).sum(1)<0; T[fl]=T[fl][:,::-1]; D=N.copy(); D[:nb]=np.concatenate([e['n'] for e in s.edges]); D[mid,0]=0; s.q,s.X,s.N,s.T,s.nb,s.off=q,X-nm(D)*s.sink,N,T.astype(np.int32),nb,off
    def thin(s):
        """take out edge points that would leave a triangle thinner than 0.2 mm"""
        X,T=s.X,s.T; l=np.stack([np.linalg.norm(X[T[:,(k+1)%3]]-X[T[:,(k+2)%3]],axis=1) for k in range(3)],1); h=np.linalg.norm(np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]),axis=1)/l.max(1); b=h<2.3e-4
        i=T[b,l[b].argmax(1)]; i=i[i<s.nb]
        for k,(x,_,t) in enumerate(s.strips()):      # the turned edge as well: of two points too close together the second goes
            l=np.stack([np.linalg.norm(x[t[:,(j+1)%3]]-x[t[:,(j+2)%3]],axis=1) for j in range(3)],1); h=np.linalg.norm(np.cross(x[t[:,1]]-x[t[:,0]],x[t[:,2]]-x[t[:,0]]),axis=1)/l.max(1); m=t[h<2.3e-4]//s.edges[k]['mouth'].shape[1]; i=np.r_[i,s.off[k]+m.max(1)] if len(m) else i
        i=np.unique(i); got=False
        if not len(i): return False
        for k,e in enumerate(s.edges):
            j=i[(i>=s.off[k])&(i<s.off[k+1])]-s.off[k]; j=j[~e['free'][j]]; j=[x for x in j if abs(e['q'][x,1])>1e-9]
            if len(j):
                keep=np.ones(len(e['q']),bool); keep[j]=0; got=True
                for v in e:
                    if v not in ('hole','wall','mouth'): e[v]=e[v][keep]
        return got
    def strips(s):
        """turned edge: a quarter round of radius R, then a flange straight in"""
        out=[]; a=np.linspace(0,np.pi/2,5)[1:]
        if s.flange: [e['f'].fill(s.flange) for e in s.edges]
        for k,e in enumerate(s.edges):
            i=np.arange(s.off[k],s.off[k+1]); P,n,o,f,fr=s.X[i],e['n'],e['o'],e['f'],e['free']; o=nm(o-(o*n).sum(1,keepdims=True)*n); z=np.abs(s.q[i,1])<1e-9; n=n.copy(); o=o.copy(); n[z,0]=0; o[z,0]=0; n,o=nm(n),nm(o); ns=nm(sum(np.exp(-.5*(k_/3.)**2)*np.roll(n,k_,0) for k_ in range(-8,9))); ns[z,0]=0; ns=nm(ns); rows=[P]+[P+o*R*np.sin(x)-n*R*(1-np.cos(x)) for x in a]+[P+o*R-n*R-ns*f[:,None]]; nr=[s.N[i]]+[n*np.cos(x)+o*np.sin(x) for x in a]+[o]; G=np.stack(rows,1); H=np.stack(nr,1); m=len(P); c=G.shape[1]; id_=np.arange(m*c).reshape(m,c); j=np.roll(np.arange(m),-1); use=~(fr|np.roll(fr,-1)); A,B=id_[use],id_[j][use]; T=np.concatenate([np.stack([A[:,:-1],B[:,:-1],B[:,1:]],-1).reshape(-1,3),np.stack([A[:,:-1],B[:,1:],A[:,1:]],-1).reshape(-1,3)]); X,N=G.reshape(-1,3),H.reshape(-1,3); w=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]); fl=(w*N[T].mean(1)).sum(1)<0; T[fl]=T[fl][:,::-1]; out.append((X,N,T.astype(np.int32))); e['wall']=G[:,-2]; e['mouth']=G
        return out
    def mesh(s): return [(s.X,s.N,s.T)]+s.strips()
def channel(c,depth=.011,wide=.0035,skip=0.):
    """dark bottom of a gap"""
    t=c.at_[c.at_>=skip]; P,T,N,B=c.frame(t); w=c.gap/2+wide; G=np.stack([P-B*w-N*depth,P-N*(depth+.002),P+B*w-N*depth],1); X=G.reshape(-1,3); n=np.repeat(N,3,0); T_=tri(len(t),3); f=np.cross(X[T_[:,1]]-X[T_[:,0]],X[T_[:,2]]-X[T_[:,0]]); fl=(f*n[T_[:,0]]).sum(1)<0; T_[fl]=T_[fl][:,::-1]; return X,n,T_
