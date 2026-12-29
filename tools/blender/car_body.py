"""What all cars of panels have in common: reading and writing the finished shape, windows, what lies behind the openings, putting the car together.
A car's own file (car_shell_sedan.py, car_shell_hatch.py) gives HUB, TRACK, RIMS, HANDLES, SHAPE and the functions forms, panels, lamps, behind, fittings"""
import sys,os,pickle,numpy as np; from car_shell import *; from car_skin import Skin, nm, ss; from car_mesh import *; from car_form import *
A=np.array; YZ=(1,2); shape_of=lambda f:os.path.join(os.path.dirname(os.path.abspath(__file__)),f)
def through(*ps): return np.concatenate([np.atleast_2d(np.asarray(p,float)) for p in ps])
def save(f,S,c,g,div):
    """the finished shape: nodes of the skin, and every curve as places (u,v) on it"""
    np.savez_compressed(f,X=S.G.astype(np.float32),names=np.array(list(c)),info=np.array([[x.gap,x.mid,x.flange] for x in c.values()]),count=np.array([len(x.sp.x) for x in c.values()]),q=np.concatenate([x.sp(x.sp.x) for x in c.values()]).round(6),places=np.array(list(g)),place=np.array([float(v) for v in g.values()]),div=np.round(div,5))
def load(f,forms):
    z=np.load(f); X=z['X'].astype(float); S=Skin(X.reshape(-1,3).copy(),*X.shape[:2]); forms(S); c={}; o=np.r_[0,np.cumsum(z['count'])]
    for n,(gap,mid,fl),a,b in zip(z['names'],z['info'],o[:-1],o[1:]): x=Curve.__new__(Curve); x.S,x.name,x.gap,x.mid,x.flange=S,str(n),gap,bool(mid),fl; x.set(z['q'][a:b]); c[str(n)]=x
    g=dict(zip([str(n) for n in z['places']],z['place'].tolist())); g['div']=z['div']; return S,c,g
def S_side(S,yz):
    """points on the left flank with these y,z (start for the search)"""
    yz=np.asarray(yz,float); X=S.G.reshape(-1,3); k=X[:,0]>.45; X=X[k]; return np.c_[X[cKDTree(X[:,1:]).query(yz)[1]][:,0],yz]
def windows(S,c,g,pan,sail):
    """windows of one side: frame with glass set in, all from the same belt, pillar and opening curves. pan(name,tag,outline,...) adds a panel; sail: line (y,z) behind which the front pane begins"""
    s=lambda n,a=None,b=None:Seg(c[n],a,b); r=rev; G=type('G',(),g)
    def pane(n,parts):
        K=[Curve(S,x.c.name+'+',x.c.p(np.linspace(x.a,x.b,max(8,int(abs(x.b-x.a)/.01)))),2*(w-R)) for x,w in parts]; o=Panel.__new__(Panel); o.S,o.name,o.rho,o.warn=S,n,{},[]; j=o.outline.__func__; q=j(o,[Seg(x) for x in K],False)['q']; W=o.warn; q=S.at(np.r_[q,q[:1]]); e=Curve(S,n,q,.0006,flange=.006); return e
    div=g['div']; dv=Curve(S,'div',np.r_[div[:1]+(div[:1]-div[4:5])*.3,div,div[-1:]+(div[-1:]-div[-5:-4])*.3],0.); 
    def cross(a,b): ta,tb=np.linspace(0,a.len,3000),np.linspace(0,b.len,3000); d,i=cKDTree(b.p(tb)).query(a.p(ta)); k=d.argmin(); return ta[k],tb[i[k]]
    d0,b0=cross(dv,c['belt']); d1,o1=cross(dv,c['door']); w1,w2,w3=.024,.052,.016
    sv=Curve(S,'corner',S.ev(S.find(S_side(S,A(sail)),YZ)),0.,k=1); a0,b1=cross(sv,c['dlo']); a1,b2=cross(sv,c['belt']); p1=pane('glass front',[(s('belt',b2,G.tbb),w3),(r(c['pilB'],G.tpb,0),w2),(r(c['dlo'],G.to7,b1),w1),(Seg(sv,a0,a1),.010)]); p2=pane('glass rear',[(s('belt',G.tbb,b0),w3),(Seg(dv,d0,d1),.010),(s('door',o1),w1),(r(c['dlo'],G.to9,G.to7),w1),(s('pilB',0,G.tpb),w2)]); p3=pane('glass small',[(s('belt',b0,G.tb8),w3),(s('door',G.td8,o1),w1),(Seg(dv,d1,d0),.010)])
    pan('frame front',DARK,[s('belt',0,G.tbb),r(c['pilB'],G.tpb,0),r(c['dlo'],G.to7,0)],holes=[p1],sink=.0015); pan('frame rear',DARK,[s('belt',G.tbb,G.tb8),s('door',G.td8),r(c['dlo'],G.to9,G.to7),s('pilB',0,G.tpb)],holes=[p2,p3],sink=.0015)
    [pan(x.name,GLASS,[x],sink=.0045,h=.012,glass=Glass(x.p(np.linspace(0,x.len,300)),'side')) for x in (p1,p2,p3)]
    pan('pane rear',DARK,[r(c['dlo'],None,G.to9),r(c['door'],None,G.td8)],sink=.0015)
class Openings:
    """dark boxes, bars and wheel houses behind the openings; o collects (material, mesh) of the left half"""
    def __init__(s,S,c): s.S,s.c,s.o=S,c,[]
    def rim(s,n,a,b,k,mid_,deep=.026,out=.003):
        """edge of an opening, set back behind the turned edge and a little outwards"""
        P,T_,N,B_=s.c[n].frame(np.linspace(a,b,k)); sg=np.sign(((P-mid_)*B_).sum(1)); return P-N*deep+B_*(sg*out)[:,None]
    def box(s,U,D,back,mirror=True):
        """U, D: rows of rims from the middle (or one end) outwards"""
        W=np.stack([U,U+back,.5*(U+D)+back*1.02,D+back,D],1)
        if mirror: W[0,:,0]=0
        s.o.append((BLACK,grid_(W,inward=.5*(U+D)+A(back)*.5)))
    def pair(s,up,side_,lo,k=60,back=.11):
        c,rim=s.c,s.rim; m=.5*(c[up].p(c[up].len*.6)+c[lo].p(c[lo].len*.6)); l=c[side_].len; U=np.r_[rim(up,0,c[up].len,k,m),rim(side_,0,l*.5,16,m)[1:]]; D=np.r_[rim(lo,0,c[lo].len,k,m),rim(side_,l,l*.5,16,m)[1:]]; s.box(U,D,A([0,back,0]))
    def lens(s,a,b,back,k=50): c=s.c; m=.5*(c[a].p(c[a].len/2)+c[b].p(c[b].len/2)); s.box(s.rim(a,0,c[a].len,k,m),s.rim(b,0,c[b].len,k,m),A(back),False)
    def bar(s,up,side_,lo,t,h,deep,thick,k=110,tag=BAR):
        """a bar from wall to wall of an opening, t of the way down, its face deep under the skin; it ends on the turned edge"""
        x=np.linspace(0,1,k); x=1-(1-x)**1.4; S,c,o=s.S,s.c,s.o; a,b,e=c[up],c[lo],c[side_]; M=(1-t)*a.p(x*a.len)+t*b.p(x*b.len); M=M+(x**6)[:,None]*(e.p(t*e.len)-M[-1]); q=S.find(M); q[0,1]=0; P,N=S.at(q),S.nrm(q); C=P-N*(deep+thick/2); T_=nm(np.gradient(C,axis=0)); T_[0]=[1,0,0]; Up=nm(np.cross(T_,N)); Up*=np.sign(Up[:,2:]); a_=np.linspace(0,2*np.pi,29); f=lambda v:np.sign(v)*np.abs(v)**.55; G=C[:,None]+N[:,None]*(thick/2*f(np.cos(a_)))[None,:,None]+Up[:,None]*(h/2*f(np.sin(a_)))[None,:,None]; G[0,:,0]=0; X,n,T2=grid_(G,inward=C); w=lambda v:v.reshape(G.shape); n=-n; T2=T2[:,::-1]; n=n.reshape(G.shape); n[0,:,0]=0; m_=nm(n[:,0]+n[:,-1]); n[:,0]=n[:,-1]=m_; o.append((tag,(X,nm(n).reshape(-1,3),T2)))
    def arch(s,n,y):
        """liner round the wheel at y"""
        c,o=s.c,s.o; P=c[n].p(np.linspace(0,c[n].len,90)); r=P-A([0,y,.36]); r[:,0]=0; r=nm(r); r[P[:,2]<.36]*=A([0,1,0]); r=nm(r); q=P+r*.010; q[:,2]=np.maximum(q[:,2],P[:,2].min()+.03); xs=np.linspace(0,1,8); W=np.stack([np.c_[(P[:,0]-.016)*(1-t)+.52*t,q[:,1:]] for t in xs],1); o.append((BLACK,grid_(W,inward=A([.7,y,.36])))); cap=np.stack([W[:,-1],np.c_[np.full(90,.52),np.full(90,y),np.full(90,.30)]],1); o.append((BLACK,grid_(cap,inward=A([.7,y,.36]))))
def grid_(W,inward):
    """grid as a mesh whose normals look at a point or a line of points"""
    W=np.asarray(W,float); N=nm(gnorm(W)); I=np.broadcast_to(np.asarray(inward)[...,None,:] if np.ndim(inward)==2 else inward,W.shape); f=np.sign(((I-W)*N).sum(-1).sum()); N=N*f; X=W.reshape(-1,3); n=N.reshape(-1,3); T=tri(*W.shape[:2]).copy(); g=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]); b=(g*n[T].mean(1)).sum(1)<0; T[b]=T[b][:,::-1]; return X,n,T.astype(np.int32)
def build(M,out=None):
    """the whole car from its own file M: (skin, curves, places, panels, meshes in pairs left and right); out: pickle of (pairs, single parts, wheels)"""
    import time; t=time.time(); S,c,g=load(M.SHAPE,M.forms); tie_rows(S,c); P=M.panels(S,c,g); [print('!',w) for p in P for w in p.warn]; m=[]; pair=lambda t_,a:[(t_,a),(t_,(a[0]*[-1,1,1],a[1]*[-1,1,1],a[2][:,::-1]))]
    for p in P: m+=pair(p.tag,merge(p.mesh()))
    for n,x in c.items():
        if x.gap>0 and not x.mid: m+=pair(BLACK,channel(x,skip=.007 if n=='lampB' else 0.))
    o,one=M.behind(S,c,g); o+=M.lamps(S,c,P); a,b=M.fittings(S,c,g,P); o+=a; one+=b
    for t_,a in o: m+=pair(t_,a)
    import car_wheel as K; z,k,b=getattr(M,'WHEEL',(.3225,1.,1.)); big=lambda o:o if k==b==1 else [(t_,(X*[b,k,k],nm(N/[b,k,k]),T)) for t_,(X,N,T) in o]; wheels=dict(wheel=big(K.wheel(M.RIMS)),front=big(K.brake(True)),rear=big(K.brake(False)),places=[('front',M.TRACK[0],M.HUB[0]),('rear',M.TRACK[1],M.HUB[1])],z=z)      # WHEEL: height of the axle, size against the common wheel (radius, breadth)
    print('panels',len(P),'triangles',sum(len(x[1][2]) for x in m),'%.0f s'%(time.time()-t)); out and pickle.dump((m,one,wheels),open(out,'wb')); return S,c,g,P,m
