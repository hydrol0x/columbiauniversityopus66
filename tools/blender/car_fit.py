"""Things fitted to the finished shell: glass with its black border and inner face, wipers, mesh behind the grilles, inner trim, number plates, roof fin.
Used by every car; the measures come from the car's own file"""
import numpy as np, shapely, shapely.ops; from shapely.geometry import Polygon, box as sbox; from shapely.affinity import translate, scale; from scipy.interpolate import RectBivariateSpline
from car_mesh import *; from car_shell import *; from car_lamp import Room
flip=lambda m:(m[0]*[-1,1,1],m[1]*[-1,1,1],m[2][:,::-1])
class Pane(Room):
    """a glass panel unrolled flat; at(p,d): the place d under its outer face. Panes on the middle line are drawn whole"""
    def __init__(s,S,panel):
        super().__init__(S,panel); q=np.concatenate([e['q'] for e in panel.edges]); s.mid=(np.abs(q[:,1])<1e-9).any(); s.m0=float(panel.fwd(np.array([[q[0,0],0.]]))[0,1]); s.half=s.poly
        if s.mid: s.poly=shapely.ops.unary_union([s.poly.buffer(1e-5),scale(s.poly,1,-1,origin=(0,s.m0)).buffer(1e-5)])
    def at(s,p,d,normal=False):
        p=np.atleast_2d(np.asarray(p,float)); sg=np.where((p[:,1]<s.m0)&s.mid,-1.,1.); h=np.stack([p[:,0],np.where(s.mid,s.m0+np.abs(p[:,1]-s.m0),p[:,1])],1); q=s.pn.back(h); D=s.S.nrm(q); q0=np.abs(q[:,1])<1e-9; D[q0&s.mid,0]=0; D=nm(D); X=s.S.at(q)
        if s.pn.glass is not None: Y,N=s.pn.glass.along(X+D*s.pn.sink,D); Y=Y-D*s.pn.sink
        else: Y,N=X-D*s.pn.sink,D
        N=nm(N); Y=Y-N*np.broadcast_to(np.asarray(d,float),(len(Y),))[:,None]; f=np.stack([sg,np.ones(len(p)),np.ones(len(p))],1); return (Y*f,N*f) if normal else Y*f
    def border(s,low,top,side,r=.03,depth=.0046,patch=None,tag=FRIT):
        """black border on the inner face; low, top, side: its breadths; patch: (half breadth, depth) of the field round the mirror"""
        k=s.poly.difference(s.field(low,top,side,r,patch)); k=k.intersection(sbox(-9,s.m0,9,9)) if s.mid else k; o=[]
        for u in getattr(k,'geoms',[k]):
            if u.area<1e-6: continue
            G,T,off,O=region(u,.010,.006); X,N=s.at(G,depth,True); z=np.abs(G[:,1]-s.m0)<1e-7; X[z&s.mid,0]=0; o.append(wind(X,N,T))
        return tag,merge(o)
    def dots(s,low,top,side,r=.03,depth=.0045,patch=None,tag=FRIT,rows=((.0030,.00155),(.0068,.00120),(.0102,.00085)),pitch=.0044):
        """the border runs out in rows of dots that get smaller"""
        g=s.field(low,top,side,r,patch); o=[]
        for k,(d,q) in enumerate(rows):
            h=g.buffer(-d); h=max(getattr(h,'geoms',[h]),key=lambda t:t.area); e=np.asarray(h.exterior.coords); p,_=ringpts(e,pitch); p=.5*(p+np.roll(p,-1,0)) if k%2 else p; p=p[p[:,1]>=s.m0] if s.mid else p; a=np.arange(8)*np.pi/4; X,N=s.at((p[:,None]+q*np.stack([np.cos(a),np.sin(a)],1)[None]).reshape(-1,2),depth,True); i=np.arange(len(p))[:,None,None]*8; o.append(wind(X,N,(i+np.stack([np.zeros(6,int),np.arange(1,7),np.arange(2,8)],1)[None]).reshape(-1,3)))
        return tag,merge(o)
    def field(s,low,top,side,r=.03,patch=None):
        """the clear field inside the border"""
        b=s.poly.buffer(-side,join_style=2); g=b.intersection(translate(s.poly,low,0)).intersection(translate(s.poly,-top,0)); g=g.buffer(-r).buffer(r)
        if patch: x1=s.poly.intersection(sbox(-9,s.m0-.002,9,s.m0+.002)).bounds[2]-top; w,h=patch; g=g.difference(Polygon([(x1-h,s.m0-w*.62),(x1-h,s.m0+w*.62),(x1+.02,s.m0+w),(x1+.02,s.m0-w)])).buffer(.012).buffer(-.024).buffer(.012)
        return max(getattr(g,'geoms',[g]),key=lambda t:t.area)
    def inner(s,thick=.0040): X,N,T=s.pn.X,s.pn.N,s.pn.T; return GLASS,(X-N*thick,-N,T[:,::-1])
def wiper(pane,x0,x1,up,pivot,low):
    """one wiper: blade on the glass from x0 to x1 (metres across, left is plus), `up` above the lower edge at both ends; the arm comes from the pivot (x, distance under the lower edge)"""
    x=np.linspace(x0,x1,40); p=np.stack([low(np.abs(x))+np.linspace(*up,40),pane.m0+x],1); X,N=pane.at(p,0,True); s=np.linspace(-1,1,40); o=[]; X_=lambda h:X+N*h
    lat=nm(np.cross(nm(np.gradient(X,axis=0)),N)); prof=lambda c,w,h0,h1,e:closed(np.stack([X+N*h0+lat*(-w*e)[:,None],X+N*h0+lat*(w*e)[:,None],X+N*h1+lat*(w*.6*e)[:,None],X+N*h1+lat*(-w*.6*e)[:,None]],1),X.mean(0)+N.mean(0)*.5*(h0+h1)); e=np.maximum(1-np.abs(s)**14,.05); o.append((BLACK,prof(0,.0016,.0002,.0075,e))); o.append((DARK,prof(0,.0068,.0070,.0125,e**.5*np.interp(np.abs(s),[0,1],[1,.8]))))
    m=20; q=np.array([[low(np.array([abs(pivot[0])]))[0]-pivot[1],pane.m0+pivot[0]]]); lo=low(np.array([abs(pivot[0])]))[0]+.004; a,n=pane.at([[lo,pane.m0+pivot[0]]],0,True); a,n=a[0],n[0]; root=a+(a-pane.at([[lo+.03,pane.m0+pivot[0]]],0)[0])/.03*pivot[1]+n*.012; c=X[m]+N[m]*.024; t=np.linspace(0,1,26); C=root*(1-t)[:,None]+c*t[:,None]+N[m]*(.020*np.sin(np.pi*t))[:,None]; w=np.interp(t,[0,.12,.3,1],[.013,.012,.0095,.0065]); o.append((DARK,tube(C,w,14,up=N[m],flat=.42))); o.append((DARK,tube(np.stack([c+N[m]*.002,X[m]+N[m]*.009]),A([.0075,.0070]),10,up=nm(np.gradient(X,axis=0))[m]))); o.append((DARK,tube(np.stack([root-n*.03,root+n*.012]),A([.017,.015]),20,up=(1,0,0)))); return o
def honey(S,line,back=.045,cell=.0185,wall=.0034,grow=.006,tag=DARK,deep=.010):
    """net of six-sided holes behind an opening (line: its border as places x,z of the left half, closed over the middle)"""
    P=np.asarray(line,float); half=Polygon(P); half=half if half.is_valid else half.buffer(0); full=shapely.ops.unary_union([half.buffer(1e-4),scale(half,-1,1,origin=(0,0)).buffer(1e-4)]).buffer(grow); x0,z0,x1,z1=full.bounds; h=cell*np.sqrt(3)/2; r=(cell-wall)/np.sqrt(3); a=np.arange(6)*np.pi/3+np.pi/6; H=[]
    for j,z in enumerate(np.arange(z0,z1+h,h)):
        for x in np.arange(-np.ceil(x1/cell)*cell,x1+cell,cell)+(j%2)*cell/2: H.append(Polygon(np.stack([x+r*np.cos(a)*1.0,z+r*np.sin(a)],1)))
    g=full.difference(shapely.ops.unary_union([k for k in H if full.buffer(-.002).contains(k)])); g=g.intersection(sbox(0,-9,9,9)); g=max(getattr(g,'geoms',[g]),key=lambda k:k.area); xs=np.linspace(0,x1+.03,30); zs=np.linspace(z0-.03,z1+.03,8); XX,ZZ=np.meshgrid(xs,zs,indexing='ij'); Y=S.ev(S.find(np.stack([XX.ravel(),np.full(XX.size,-2.3),ZZ.ravel()],1),(0,2)))[:,1].reshape(XX.shape)+back; f=RectBivariateSpline(xs,zs,Y,kx=3,ky=3,s=1e-3); at=lambda p:np.stack([p[:,0],f.ev(np.abs(p[:,0]),p[:,1]),p[:,1]],1); return tag,plate(g,at,h=.05,step=.0065,R=.0007,wall=deep,back=[0,1,0],turn=1)
def net_plane(S,line,back=.045,cell=.0185,wall=.0034,grow=.006,h=.07):
    """the sheet of such a net for the near version, as few triangles (its holes come from a picture): (places in the drawing, mesh)"""
    P=np.asarray(line,float); half=Polygon(P); half=half if half.is_valid else half.buffer(0); g=half.buffer(grow).intersection(sbox(0,-9,9,9)).simplify(.0025); x1=g.bounds[2]; z0,z1=g.bounds[1],g.bounds[3]; xs=np.linspace(0,x1+.03,30); zs=np.linspace(z0-.03,z1+.03,8); XX,ZZ=np.meshgrid(xs,zs,indexing='ij'); Y=S.ev(S.find(np.stack([XX.ravel(),np.full(XX.size,-2.3),ZZ.ravel()],1),(0,2)))[:,1].reshape(XX.shape)+back; f=RectBivariateSpline(xs,zs,Y,kx=3,ky=3,s=1e-3); at=lambda p:np.stack([p[:,0],f.ev(np.abs(p[:,0]),p[:,1]),p[:,1]],1); G,T,_,_=region(g,h,h); X,N,_,_=frame_of(at,G); N*=np.sign(-N[:,1:2]); return G,wind(X,N,T)
def lining(S,panels,depth):
    """inner trim: the panels again, further in, seen from inside. depth(X) in metres"""
    o=[]
    for p in panels: n0=S.nrm0(p.q); m0=np.abs(p.q[:,1])<1e-9; n0[m0,0]=0; n0=nm(n0); X=S.ev(p.q)-n0*depth(p.X)[:,None]; X[m0,0]=0; k=(np.abs(p.X[p.T][:,:,1]-.40)<1.52).all(1)&(p.X[p.T][:,:,2]>.27).all(1); o.append((PLASTIC if p.name[:4]=='door' else LINER,(X,-n0,p.T[k][:,::-1])))
    return o
def door_card(S,y0,y1,belt,handle_front=True,depth=.067):
    """inside of a door from y0 to y1: upper pad with a seam, a softer insert, armrest with a grip, opener in its hollow, pocket. belt(y): height of the window line"""
    at=lambda p,d:(lambda q:S.ev(q)-S.nrm0(q)*np.broadcast_to(np.asarray(d,float),(len(p),))[:,None])(S.find((lambda y,z:np.stack([np.full(len(y),.86),y,z],1))(-p[:,0],p[:,1]),(1,2))); o=[]; L=y1-y0; zz=lambda y,d:belt(y)-d; rnd=lambda P,r:Polygon(P).buffer(-r).buffer(r,8); Y=np.linspace(y0,y1,24); band=lambda a,b,m,r:rnd(np.r_[np.stack([-Y,a(Y)],1)[(Y>y0+m)&(Y<y1-m)],np.stack([-Y,b(Y)],1)[(Y>y0+m)&(Y<y1-m)][::-1]],r)
    pl=lambda g,d,R,wall,tag,h=.03,st=.012,turn=3:(tag,plate(g,lambda p:at(p,d),h=h,step=st,R=R,wall=wall,turn=turn))
    o.append(pl(band(lambda y:zz(y,.035),lambda y:zz(y,.128),.018,.012),depth+.012,.006,.016,PLASTIC)); o.append(pl(band(lambda y:zz(y,.133),lambda y:zz(y,.250),.040,.018),depth+.009,.005,.013,FABRIC)); y=np.linspace(y0+.03,y1-.03,40); o.append((BAR,tube(at(np.stack([-y,zz(y,.1305)],1),depth+.0125),.0028,8)))      # seam: a thin dark strip between pad and insert
    y=np.linspace(y0+.10*L,y1-.06,40); s=np.linspace(-1,1,40); m=np.stack([-y,zz(y,.285)+.018*np.maximum(s if handle_front else s,-1)*-1],1); C=at(m,depth+.030); T_=nm(np.gradient(C,axis=0)); n=-S.nrm0(S.find(C)); up=A([0,0,1.]); a=np.linspace(0,2*np.pi,28,endpoint=False); e=np.maximum(1-np.abs(s)**10,.02)**.5; W=C[:,None]+(.040*e)[:,None,None]*sq(np.cos(a),.55)[None,:,None]*n[:,None]+(.024*e)[:,None,None]*sq(np.sin(a),.55)[None,:,None]*up; o.append((PLASTIC,closed(W,C.mean(0))))
    f=.62 if handle_front else .55; yh=y0+.20*L; c=at(A([[-yh,zz(yh,.192)]]),0)[0]; q=lambda p:A([[-(yh+p[0]),zz(yh,.192)+p[1]]]); g=Polygon([(-(yh-.062),zz(yh,.192)-.024),(-(yh+.062),zz(yh,.192)-.024),(-(yh+.062),zz(yh,.192)+.026),(-(yh-.062),zz(yh,.192)+.026)]).buffer(-.012).buffer(.012); o.append(pl(g,depth+.0105,.0015,.004,BLACK,.01,.004,2)); k=np.linspace(-.046,.040,16); o.append((CHROME,tube(np.concatenate([at(q((v,.002)),depth+.0150+.0075*np.sin(np.pi*(v+.046)/.086)) for v in k]),np.interp(k,[-.046,-.03,.04],[.004,.0085,.0075]),12,up=(0,0,1),flat=.9)))
    p=np.stack([-np.linspace(y0+.12*L,y1-.10*L,24),np.full(24,.385)],1); o.append((PLASTIC,(lambda C:closed(np.stack([c_+(.030*e_)*np.cos(a)[:,None]*(-S.nrm0(S.find(c_[None])))[0]+(.050*e_**.3)*sq(np.sin(a),.6)[:,None]*up for c_,e_ in zip(C,np.maximum(1-np.linspace(-1,1,24)**8,.03)**.5)]),C.mean(0)))(at(p,depth+.010))))
    return o
def seals(S,c,names=('belt','dlo','pilB'),depth=.0165,r=.0095):
    """black rubber along the window openings and between the doors: covers the turned edges seen from inside"""
    o=[]
    for n in names: P,T_,N,B_=c[n].frame(np.linspace(.01,c[n].len-.01,max(20,int(c[n].len/.02)))); o.append((BLACK,tube(P-N*depth,r,10,up=(1,0,0))))
    return o
def plate_us(c,normal,up=(0,0,1),frame=True):
    """number plate 12 x 6 inches with embossed rim, four holes and screws; its letters come later"""
    w,h=.3048,.1524; n=nm(A(normal,float)); u=nm(A(up,float)-(A(up,float)@n)*n); r=np.cross(u,n); g=sbox(-w/2,-h/2,w/2,h/2).buffer(-.010).buffer(.010,12); b=g.boundary; f=lambda p:A(c)+p[:,:1]*r+p[:,1:]*u+n*(.0011*np.exp(-((shapely.distance(shapely.points(p),b)-.0065)/.0018)**4))[:,None]; extra=np.concatenate([ringpts(np.asarray(g.buffer(-d).exterior.coords),.004)[0] for d in (.0035,.005,.0065,.008,.0095)]); G,T,off,O=region(g.buffer(-.0004),.012,.004,extra); X,N,_,_=frame_of(f,G); N*=np.sign((N@n).sum()); o=[(PLATE,wind(X,N,T))]
    if frame: k=g.buffer(.0055,join_style=1).difference(g.buffer(-.0055)); o.append((DARK,plate(k,lambda p:A(c)+p[:,:1]*r+p[:,1:]*u+n*.0032,h=.01,step=.006,R=.0012,wall=.010,back=-n,turn=2)))
    for sx in (-.0889,.0889):
        for sy in (-.0605,.0605): X,N,T=turned([[.0034,.0],[.0034,.0030],[.0022,.0052],[.0,.0056]],16); M_=np.stack([n,r,u],1); o.append((STEEL,moved((X,N,T),M_ if np.linalg.det(M_)>0 else np.stack([n,u,r],1),A(c)+sx*r+sy*u)))
    return o
def fin(S,y0,L=.185,h=.052,w=.062):
    """aerial on the roof"""
    t=np.linspace(0,1,40); y=y0+L*t; z=S.ev(S.find(np.stack([0*y,y,np.full(40,1.4)],1),(0,1)))[:,2]; H=h*np.interp(t,[0,1],[0,1])**1.25/.80*np.where(t>.74,np.sqrt(np.maximum(1-(np.maximum(t-.74,0)/.26)**2.2,0)),1)+.002; B=w*np.minimum(1,(t/.55+1e-3))**.62*np.sqrt(np.maximum(1-(np.maximum(t-.55,0)/.47)**2,0)); a=np.linspace(0,np.pi,24); W=np.stack([np.stack([.5*b*sq(np.cos(a),.9)*(1-.55*np.sin(a)**2),np.full(24,yy)+.0*a,zz-.004+hh*np.sin(a)**1.3],1) for b,yy,zz,hh in zip(B,y,z,H)]); return DARK if 0 else BODY,closed(W,[0,y0+L/2,z.mean()])
