"""Wheel shared by all cars: tyre with tread, rim, brake disc and caliper. The axle is the x axis, x points out of the car, the middle of the tyre is 0.
wheel(style) -> [(material, mesh)] of what turns; brake(front) -> what stands still. The rim is a drawing of our own; other cars get another `style`"""
import numpy as np, shapely, shapely.affinity; from shapely.geometry import Polygon, Point; from shapely.ops import unary_union; from scipy.interpolate import PchipInterpolator, CubicSpline
from car_mesh import *; from car_shell import RIM,BLACK,TYRE,STEEL,DARK,BAR
R=.3265; B=.216      # tyre: radius, breadth (215/55 R 17)
def tread(X_,R_,ph,g=(.0215,.0600),e=.0042):
    """how deep the tread is cut at breadth X_, radius R_ (rows) and ph blocks round the wheel (columns)"""
    ph=np.asarray(ph); d=np.zeros(np.broadcast_shapes((len(X_),1),ph.shape)); ax=np.abs(X_); top=R_>.309; box=lambda f,c,w:np.abs((f-c+.5)%1-.5)<w
    for k in g: d+=(.0072*(np.abs(ax-k)<e)*top)[:,None]
    sh=(ax>g[1]+e+.002)&(R_>.3065); o=np.sign(X_)[:,None]; d=np.maximum(d,np.where(sh[:,None]&box(ph+.25*(o>0),.0675,.020),.0060*np.clip((R_-.3065)/.008,0,1)[:,None],0)); rib=(ax<g[1]-e-.002)&top; return np.maximum(d,np.where(rib[:,None]&box(ph,.4895,.012),.0040,0))
def tyre(pitches=74,fine=True):
    """turned profile; four grooves round it, slots across the shoulders, slanted cuts in the ribs"""
    s=CubicSpline(np.arange(8),A([[.0925,.2195],[.1010,.2300],[.1068,.2480],[.1085,.2680],[.1062,.2880],[.1000,.3045],[.0925,.3140],[.0840,.3190]])); side=s(np.linspace(0,7,64 if fine else 7)); g=[.0215,.0600]; e=.0042
    x=np.r_[np.linspace(-.080,.080,41),*[[k+d for d in (-e-.0008,-e+.0006,e-.0006,e+.0008)] for k in (-g[1],-g[0],g[0],g[1])]] if fine else np.linspace(-.076,.076,6); x=np.unique(np.round(x,5)); r=lambda x:R-.0012*(x/.05)**2-.0040*np.clip((np.abs(x)-.055)/.029,0,1)**2.2
    P=np.r_[[[.078,.2160]],side,np.stack([x,r(x)],1)[::-1],side[::-1]*[-1,1],[[-.078,.2160]]]
    if fine: rib=lambda q,c,w,h:h*np.exp(-((q[:,1]-c)/w)**4); q=P; P=P+np.stack([np.sign(q[:,0])*np.where(np.abs(q[:,0])>.085,rib(q,.2335,.0030,.0018)+rib(q,.2960,.0022,.0008)+rib(q,.3020,.0022,.0008),0),0*q[:,0]],1)
    m=pitches*10 if fine else 40; u=(np.arange(m)/m)%1; a=u*2*np.pi
    if fine: w=np.tile(A([0,.045,.060,.075,.19,.32,.47,.4895,.508,.75]),pitches); a=(np.repeat(np.arange(pitches),10)+w)/pitches*2*np.pi
    X_,R_=P[:,0],P[:,1]; d=tread(X_,R_,a*pitches/(2*np.pi)) if fine else np.zeros((len(P),m))
    a=a+(.42*2*np.pi/pitches*np.sin(np.clip(X_/g[1],-1,1)*np.pi)[:,None] if fine else np.zeros((len(P),1)))      # the cuts run aslant
    c,s_=np.cos(a),np.sin(a); rr=R_[:,None]-d; W=np.stack([np.broadcast_to(X_[:,None],rr.shape),rr*c,rr*s_],-1); T=quads(len(P),m); X=W.reshape(-1,3); N=smooth(X,T); 
    if (N*(X*[1,1,1]-0)).sum()<0: N=-N
    return wind(X,N,T)
SIDE=CubicSpline(np.arange(8),A([[.0925,.2195],[.1010,.2300],[.1068,.2480],[.1085,.2680],[.1062,.2880],[.1000,.3045],[.0925,.3140],[.0840,.3190]]))
def wall_at(p,h=0.):
    """places on the outer side wall: p = (length round the wheel at radius .27, radius), h above it"""
    t=np.linspace(0,7,400); q=SIDE(t); d=SIDE(t,1); n=nm(np.stack([d[:,1],-d[:,0]],1)); r=p[:,1]; f=lambda v:np.interp(r,q[:,1],v); a=-p[:,0]/.27+np.pi/2; rr=r+h*f(n[:,1]); return np.stack([f(q[:,0])+h*f(n[:,0]),rr*np.cos(a),rr*np.sin(a)],1)
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
def words(s,h,gap=.16):
    """capital letters as drawings, h high, starting at 0; gap: extra space between them"""
    from fontTools.ttLib import TTFont; from fontTools.pens.recordingPen import DecomposingRecordingPen; f=TTFont(FONT); gs=f.getGlyphSet(); cm=f.getBestCmap(); k=h/gs[cm[ord('H')]]._glyph.yMax if hasattr(gs[cm[ord('H')]],'_glyph') else h/1493.; x=0.; o=[]
    for ch in s:
        g=gs[cm[ord(ch)]]; pen=DecomposingRecordingPen(gs); g.draw(pen); R_=[]; c=[]
        for op,a in pen.value:
            if op in ('moveTo',): c=[a[0]]
            elif op=='lineTo': c.append(a[0])
            elif op=='qCurveTo':
                q=[A(c[-1],float)]+[A(v,float) for v in a]; ctl=q[1:-1]; on=[q[0]]+[.5*(u+v) for u,v in zip(ctl[:-1],ctl[1:])]+[q[-1]]
                for u,m_,v in zip(on[:-1],ctl,on[1:]): c+=[tuple((1-t)**2*u+2*t*(1-t)*m_+t*t*v) for t in (.25,.5,.75,1.)]
            elif op=='closePath': R_.append(c)
        P=Polygon()
        for r in R_: P=P.symmetric_difference(Polygon(r).buffer(0))
        if not P.is_empty: o.append(shapely.affinity.translate(shapely.affinity.scale(P,k,k,origin=(0,0)),x,0))
        x+=g.width*k+gap*h
    return o,x
def lettering():
    """what stands on the side wall, as (drawing, height): the size twice, load and pressure once each, fine ribs round the shoulder"""
    o=[]
    for s,h,r,a in (('215/55 R17  94V',.0135,.2515,0.),('215/55 R17  94V',.0135,.2515,180.),('MAX LOAD 670 KG (1477 LBS)',.0052,.2560,90.),('MAX PRESSURE 300 KPA (44 PSI)',.0052,.2560,270.)):
        g,w=words(s,h); L=2*np.pi*.27; o+=[(shapely.affinity.translate(p,a/360*L-w/2,r),.0008) for p in g]
    return o
def side_ribs(n=300): u=2*np.pi*.27*np.arange(n)/n; return [(Polygon([(x-.0013,.2830),(x+.0013,.2830),(x+.0013,.2945),(x-.0013,.2945)]),.0006) for x in u]
def outline(style='five'):
    """the face of the rim as a drawing (y,z): ring, spokes, hub, with the holes for the bolts"""
    r_=np.linspace(.050,.200,24); arm=lambda a,c,w,s=1:(lambda t,q:Polygon([(r*np.cos(a+u),r*np.sin(a+u)) for r,u in [*zip(r_,s*t+q/r_),*list(zip(r_,s*t-q/r_))[::-1]]]))(PchipInterpolator(*np.transpose(c))(r_),PchipInterpolator(*np.transpose(w))(r_)); L=[Point(0,0).buffer(.2125,96).difference(Point(0,0).buffer(.1930,96)),Point(0,0).buffer(.0760,64)]
    if style=='five':      # five pairs of slim spokes, each pair opening towards the ring
        for k in range(5):
            a=2*np.pi*k/5+np.pi/2
            for s in (1,-1): L.append(arm(a,[(.050,.155),(.090,.140),(.140,.175),(.200,.255)],[(.050,.0150),(.090,.0125),(.140,.0118),(.180,.0130),(.200,.0170)],s))
    else:      # nine single spokes, broader outside, slightly swept
        for k in range(9): a=2*np.pi*k/9+np.pi/2; L.append(arm(a,[(.050,0.),(.100,.03),(.150,.09),(.200,.18)],[(.050,.0150),(.100,.0115),(.150,.0122),(.200,.0185)]))
    p=unary_union(L); p=p.buffer(.005,12).buffer(-.009,12).buffer(.004,12); b=[Point(.0560*np.cos(a),.0560*np.sin(a)).buffer(.0125,16) for a in np.pi/2+np.pi/5+2*np.pi*np.arange(5)/5]; return p.difference(unary_union(b))
def wheel(style='five',fine=True):
    p=outline(style); shapely.prepare(p); hub=Point(0,0).buffer(.082); h_=PchipInterpolator([0,.045,.076,.11,.15,.185,.200,.2125,.23],[.0620,.0620,.0650,.0735,.0835,.0905,.0930,.0945,.0945]); bd=p.boundary
    def face(q): r=np.linalg.norm(q,axis=1); d=np.minimum(shapely.distance(shapely.points(q),bd),.011)/.011; k=np.clip((r-.070)/.02,0,1)*np.clip((.196-r)/.01,0,1); return np.c_[h_(r)-.0052*(1-d)**2*k,q]
    m,hh=(140,.005) if fine else (40,.030); o=[(TYRE,tyre(fine=fine))]
    if fine: o.append((TYRE,merge([(lambda q:plate(q,lambda p:wall_at(p*[-1,1],h_),h=.004,step=.0012 if h_>.0007 else .004,R=.0002,wall=h_+.0006,turn=1))(shapely.affinity.scale(p_,-1,1,origin=(0,0))) for p_,h_ in lettering()+side_ribs()])))
    o.append((RIM,plate(p,face,h=hh,step=.0035 if fine else .018,R=.0022,wall=lambda q:.030-.012*(np.linalg.norm(q,axis=1)<.080),back=[-1,0,0],turn=4 if fine else 1)))
    lip=[[.0925,.2125],[.0960,.2135],[.0985,.2165],[.0990,.2205],[.0975,.2235],[.0945,.2240],[.090,.2215],[.084,.2175]]; o.append((RIM,turned(lip[::-1] if fine else lip[::-3],m)))
    o.append((RIM,turned([[.0930,.2130],[.0860,.2065],[.0600,.1990],[.0350,.1880],[-.0550,.1880],[-.0750,.2000],[-.0980,.2060],[-.1010,.2230],[-.0960,.2240]],m)))      # the bed, seen between the spokes
    a=np.linspace(0,np.pi/2,7); cap=[[.0690+.0028*np.cos(t),.0285*np.sin(t)] for t in a]; o.append((RIM,turned([[.0600,.0300],[.0683,.0300],[.0690,.0285]][:0]+cap+[[.0676,.0296],[.0600,.0296]],m//2 if fine else 16)))
    for a in np.pi/2+np.pi/5+2*np.pi*np.arange(5)/5:      # bolts: six-sided head with a shoulder, in its hole
        s=np.linspace(0,2*np.pi,24,endpoint=False); hx=.0082/np.maximum(np.cos((s+np.pi/6)%(np.pi/3)-np.pi/6),.5); g=lambda x,r:np.stack([np.full(24,x),.0560*np.cos(a)+r*np.cos(s),.0560*np.sin(a)+r*np.sin(s)],1); o.append((STEEL,closed(np.stack([g(.040,.0118),g(.0465,.0118),g(.0472,.0110),g(.0472,hx),g(.0605,hx),g(.0620,hx*.92),g(.0622,hx*.55),g(.0615,hx*.5)]) if fine else np.stack([g(.046,hx)[::4],g(.061,hx)[::4]]),[.05,.0560*np.cos(a),.0560*np.sin(a)])))
    o.append((BLACK,turned([[.0420,.0790],[.0420,.0]][::-1],24)))
    if fine: b=np.pi/2+.62; d=A([0,np.cos(b),np.sin(b)]); C=A([[.0600,0,0]])+d*.1975+np.linspace(0,1,8)[:,None]*(A([.034,0,0])-d*.010); o.append((BLACK,tube(C,[.0055,.0055,.0045,.0040,.0040,.0040,.0046,.0044])))
    return o
def brake(front=True,fine=True):
    """disc with its bell and the caliper over it; it stands behind the axle in front and ahead of it at the back"""
    r=.148 if front else .140; m=140 if fine else 32; x0=.030; o=[(STEEL,turned([[x0+.0125,.0780],[x0+.0125,.0830],[x0+.0130,.0850],[x0+.0130,r-.002],[x0+.0115,r],[x0+.0045,r]],m)),(DARK,turned([[x0+.0045,r],[x0+.0045,r-.010],[x0-.0045,r-.010],[x0-.0045,r]],m)),(STEEL,turned([[x0-.0045,r],[x0-.0115,r],[x0-.0130,r-.002],[x0-.0130,.060]],m)),(DARK,turned([[.0420,.020],[.0420,.0760],[.0400,.0780],[x0+.0125,.0780]],m))]
    s=1. if front else -1.; w=.52 if front else .40; n=26 if fine else 4; t=np.linspace(-1,1,n); u=np.sign(t)*(1-(1-np.abs(t))**1.5); a=np.radians(12)+u*w; q=np.clip(1-np.abs(u)**8,.0,1)**.5; k=40 if fine else 8; f=np.linspace(0,2*np.pi,k,endpoint=False); X0,X1=-.034,.0585; ri,ro=r-.052,r+.016
    W=[]
    for ai,qi in zip(a,q): rm=.5*(ri+ro); hr=.5*(ro-ri)*(.80+.20*qi); hx=.5*(X1-X0)*(.72+.28*qi); x=.5*(X0+X1)+hx*sq(np.cos(f),.42); rr=rm+hr*sq(np.sin(f),.42); W.append(np.stack([x,s*rr*np.cos(ai),rr*np.sin(ai)],1))
    o.append((BAR,closed(np.stack(W),np.concatenate(W).mean(0))))
    if fine:      # two bosses on its face, and the dust shield behind the disc
        for d in (-.24,.24): c=A([X1-.004,s*(r-.018)*np.cos(np.radians(12)+d*w/.52),(r-.018)*np.sin(np.radians(12)+d*w/.52)]); X,N,T=turned([[0,.0185],[.0060,.0180],[.0075,.0160],[.0075,.0]][::-1],30); o.append((BAR,(X+c,N,T)))
    o.append((DARK,turned([[-.012,.02],[-.012,r+.004],[.004,r+.006]],m))); return o
# ---- near version for the game: few triangles, tread and side wall in a texture (height -> normals), spokes real with a rounded edge
def smooth_profile():
    """the tyre without cuts, from the inner bead over the tread to the outer bead: (breadth, radius)"""
    s=SIDE(np.linspace(0,7,200)); x=np.linspace(.080,-.080,160); r=R-.0012*(x/.05)**2-.0040*np.clip((np.abs(x)-.055)/.029,0,1)**2.2; P=np.r_[s,np.stack([x,r],1),s[::-1]*[-1,1]][::-1]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; k=np.r_[True,np.diff(l)>1e-9]; return P[k],l[k]/l[-1],l[-1]
STOPS=(0.,.17,.292,.40,.60,.708,.738,.83,.915,1.)      # rows of the near tyre along its profile
def tyre_maps(w=2048,h=512,pitches=74,ss_=2):
    """height of the tyre over its smooth profile as a picture (u round the wheel, v along the profile): (normals 8 bit, light in the grooves 8 bit)"""
    from PIL import Image,ImageDraw; P,v,L=smooth_profile(); H_,W_=h*ss_,w*ss_; vv=(np.arange(H_)+.5)/H_; X_,R_=[np.interp(vv,v,P[:,k]) for k in (0,1)]; out=np.zeros((H_,W_),np.float32); u=(np.arange(W_)+.5)/W_
    for a in range(0,H_,64): b=slice(a,min(a+64,H_)); sk=.42/pitches*np.sin(np.clip(X_[b]/.0600,-1,1)*np.pi)[:,None]; out[b]=-tread(X_[b],R_[b],((u[None]-sk)%1)*pitches)
    rib=lambda c,k,q:q*np.exp(-((R_-c)/k)**4)*(np.abs(X_)>.085); out+=(rib(.2335,.0030,.0018)+rib(.2960,.0022,.0008)+rib(.3020,.0022,.0008))[:,None]
    o=X_>.085; vo=np.where(o)[0]; row=lambda r:np.interp(r,R_[vo][::-1],vo[::-1]); im=Image.new('L',(W_,H_),0); dr=ImageDraw.Draw(im); lt=np.zeros((H_,W_),np.float32)
    for p,z in lettering()+side_ribs():
        # wall_at: angle = -x/.27 + pi/2 with the drawing turned round once more, so u runs the way the letters read from outside
        for q in getattr(p,'geoms',[p]):
            for r_,c in [(q.exterior,int(round(z*2e5)))]+[(k,0) for k in q.interiors]:
                e=np.asarray(r_.coords); uu=(.25-e[:,0]/(2*np.pi*.27))*W_; vv_=row(e[:,1])
                for s in (-W_,0,W_): dr.polygon([(float(a+s),float(b)) for a,b in zip(uu,vv_)],fill=c)
    out+=np.asarray(im,np.float32)/2e5
    from scipy.ndimage import gaussian_filter; g=gaussian_filter(out,(1.2,1.6),mode=('nearest','wrap')); g=g.reshape(h,ss_,w,ss_).mean((1,3)); du=(np.roll(g,-1,1)-np.roll(g,1,1))/(2*2*np.pi/w*np.interp((np.arange(h)+.5)/h,v,P[:,1]))[:,None]; dv=np.gradient(g,axis=0)/(L/h); n=nm(np.stack([-du,dv,np.ones_like(g)],-1)); ao=np.clip(1+gaussian_filter(np.minimum(g,0),(2.,2.),mode=('nearest','wrap'))/.0085,.12,1); return np.round((n*.5+.5)*255).astype(np.uint8),np.round(ao*255).astype(np.uint8)
def near_tyre(m=40):
    """(points, normals, triangles, places in the picture)"""
    P,v,L=smooth_profile(); d=nm(np.gradient(P,axis=0)); n=np.stack([-d[:,1],d[:,0]],1); n=n*np.sign((n*(P-[0,.27])).sum()); s=A(STOPS); f=lambda q:np.stack([np.interp(s,v,q[:,k]) for k in (0,1)],1); p,n=f(P),nm(f(n)); a=np.linspace(0,2*np.pi,m+1); c,q=np.cos(a),np.sin(a); X=np.stack([np.repeat(p[:,:1],m+1,1),p[:,1:]*c,p[:,1:]*q],-1); N=np.stack([np.repeat(n[:,:1],m+1,1),n[:,1:]*c,n[:,1:]*q],-1); U=np.stack(np.broadcast_arrays(a[None]/(2*np.pi),s[:,None]),-1); return (*wind(X,N,tri(len(s),m+1)),U.reshape(-1,2))
def near_rim(style='five',eps=.0011):
    p=outline(style); p=Polygon(p.exterior,[r for r in p.interiors if Polygon(r).area>6e-4]); h_=PchipInterpolator([0,.045,.076,.11,.15,.185,.200,.2125,.23],[.0620,.0620,.0650,.0735,.0835,.0905,.0930,.0945,.0945]); face=lambda q,d=0.:np.c_[h_(np.linalg.norm(q,axis=1))-d,q]; Rr=.0030; q=shapely.geometry.polygon.orient(Polygon(ringpts(np.asarray(p.exterior.coords),2*np.pi*.2125/40)[0],[np.asarray(r.simplify(eps).coords)[:-1] for r in p.interiors]),1.); o=[]; rings=[np.asarray(r.coords)[:-1] for r in [q.exterior]+list(q.interiors)]; I=[]
    for r in rings: a=nm(r-np.roll(r,1,0)); b=nm(np.roll(r,-1,0)-r); na,nb=np.stack([a[:,1],-a[:,0]],1),np.stack([b[:,1],-b[:,0]],1); m_=na+nb; m_=m_/np.maximum((m_*na).sum(1,keepdims=True),.6); I.append((r,m_,nm(m_)))
    inn=[r-m_*Rr for r,m_,_ in I]; g=Polygon(inn[0],inn[1:]); g=g if g.is_valid else g.buffer(0); T=[np.asarray(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(g).geoms]; V=np.concatenate(T); nr=lambda v:frame_of(lambda k:face(k),v,1e-4)[1]; N=nr(V); N*=np.sign(N[:,:1]); o.append(wind(face(V),N,np.arange(len(V)).reshape(-1,3)))
    for k,(r,m_,n_) in enumerate(I):
        a=face(r-m_*Rr); na=nr(r-m_*Rr); na*=np.sign(na[:,:1]); b=face(r,Rr*.9); side=np.c_[0*n_[:,0],n_]; w=[a,b]; nn=[na,side]
        if k: c=b-[.024,0,0]; w.append(c); nn.append(side)
        o.append(wind(np.stack(w),np.stack(nn),quads(len(w),len(r))))
    return merge(o)
def near_wheel(style='five'):
    """[(material, mesh, uv or None)]"""
    X,N,T,U=near_tyre(); m=40; o=[(TYRE,(X,N,T),U),(RIM,near_rim(style),None),(RIM,turned([[.0900,.2215],[.0985,.2185],[.0945,.2120]],m,sharp=80),None),(RIM,turned([[.0900,.2060],[.0350,.1880],[-.0980,.2060]],24),None),(RIM,turned([[.0600,.0300],[.0700,.0240],[.0718,.0]][::-1],12,sharp=80),None)]
    for a in np.pi/2+np.pi/5+2*np.pi*np.arange(5)/5:
        c=A([0,.0560*np.cos(a),.0560*np.sin(a)]); s=np.arange(6)*np.pi/3; g=lambda x,r:c+np.stack([np.full(6,x),r*np.cos(s),r*np.sin(s)],1); f=np.stack([np.zeros(4,int),np.arange(1,5),np.arange(2,6)],1); D=g(.0632,.0122); o.append((BLACK,wind(D+[.0004,0,0],np.tile([1.,0,0],(6,1)),f),None)); W=np.stack([g(.0600,.0088),g(.0675,.0082)]); n=np.stack([(W[1]-c)*[0,1,1]]*2); o.append((STEEL,merge([wind(W,nm(n),quads(2,6)),wind(W[1],np.tile([1.,0,0],(6,1)),f)]),None))
    return o
def near_brake(front=True):
    r=.148 if front else .140; x0=.030; o=[(STEEL,turned([[x0+.0125,.0780],[x0+.0130,r],[x0-.0130,r]][::1],24),None),(DARK,turned([[.0420,.030],[.0420,.0780]],16),None)]; s=1. if front else -1.; w=.52 if front else .40; a=np.radians(12)+np.linspace(-1,1,5)*w; X0,X1=-.034,.0585; ri,ro=r-.052,r+.016; W=np.stack([np.stack([A([X0,X1-.006,X1,X1,X1-.006,X0]),s*np.cos(t)*A([ro,ro,ro-.007,ri+.006,ri,ri]),np.sin(t)*A([ro,ro,ro-.007,ri+.006,ri,ri])],1) for t in a]); o.append((BAR,closed(W,W.reshape(-1,3).mean(0)),None)); return o
if __name__=='__main__':
    w,b=near_wheel(),near_brake(); print('near',count(w),count(b),[(q[0],len(q[1][2])) for q in w+b])
    for f in (True,): w,b=wheel(fine=f),brake(fine=f); print('fine' if f else 'near',count(w),count(b),[(t,len(m[2])) for t,m in w+b])
