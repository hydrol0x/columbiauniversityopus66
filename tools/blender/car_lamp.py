"""Lamps in layers behind a clear cover: a stepped housing, projectors with their shrouds, fluted reflectors, light guides. Everything hangs on the skin:
a drawing p (metres, the lamp's cover unrolled flat) and a depth under the cover give the place. The cover itself is a panel (car_shell.Panel)"""
import numpy as np, shapely; from shapely.geometry import Polygon, LineString, Point; from scipy.interpolate import PchipInterpolator
from car_mesh import *; from car_shell import *
class Room:
    """the space behind a cover"""
    def __init__(s,S,panel):
        s.S,s.pn=S,panel; e=panel.edges[0]; s.poly=Polygon(panel.fwd(e['q'])); s.poly=s.poly if s.poly.is_valid else s.poly.buffer(0)
    def at(s,p,d): q=s.pn.back(np.atleast_2d(p)); return s.S.at(q)-s.S.nrm0(q)*np.broadcast_to(np.asarray(d,float),(len(q),))[:,None]
    def flat(s,X): return s.pn.fwd(s.S.find(np.atleast_2d(X)))
    def pin(s,T,d,axes=(0,2)):
        """drawing places whose point at depth d has these x and z (or other axes)"""
        T=np.atleast_2d(np.asarray(T,float)); ax=list(axes); p=s.flat(T); e=2e-4
        for _ in range(8): r=(T-s.at(p,d))[:,ax]; a=(s.at(p+[e,0],d)-s.at(p,d))[:,ax]/e; b=(s.at(p+[0,e],d)-s.at(p,d))[:,ax]/e; D=a[:,0]*b[:,1]-a[:,1]*b[:,0]; p=p+np.clip(np.stack([(r[:,0]*b[:,1]-r[:,1]*b[:,0])/D,(a[:,0]*r[:,1]-a[:,1]*r[:,0])/D],1),-.02,.02)
        return p
    def sheet(s,poly,depth,tag,h=.006,step=.004,extra=None):
        """height map over a drawing; depth(p) in metres under the cover"""
        G,T,off,O=region(poly,h,step,extra); f=lambda p:s.at(p,depth(p)); X,N,a,b=frame_of(f,G,3e-4); N*=np.sign((N*s.S.nrm0(s.pn.back(G))).sum(1))[:,None]; return tag,wind(X,N,T)
    def housing(s,holes=(),prof=((0,.0040),(.0015,.0120),(.0030,.0135),(.0095,.0145),(.0110,.0175),(.0200,.0420),(.0230,.0430)),tag=PLASTIC):
        """bowl: rim, a ledge, a sloping wall, then the mask with holes for what sits in it"""
        x,y=np.transpose(prof); f=PchipInterpolator(x,y); bd=s.poly.boundary; dep=lambda p:f(np.minimum(shapely.distance(shapely.points(p),bd),x[-1])); R_=[ringpts(np.asarray(g.exterior.coords),.0020)[0] for d in np.unique(np.r_[x[1:],*[np.linspace(a,b,int(np.ceil((b-a)/.0028))+1) for a,b in zip(x[1:-1],x[2:])]]) for g in getattr(s.poly.buffer(-d),'geoms',[s.poly.buffer(-d)]) if g.area>1e-6]; po=s.poly
        for h in holes: po=po.difference(h)
        po=max(getattr(po,'geoms',[po]),key=lambda g:g.area); return s.sheet(po,dep,tag,step=.0020,extra=np.concatenate(R_))
    def loft(s,A_,B_,tag,k=7,bend=.55):
        """surface from the closed line A_ to the closed line B_ (same number of points), curved like a dish"""
        t=np.linspace(0,1,k)[:,None,None]; ax=nm(B_.mean(0)-A_.mean(0)); dA=((B_.mean(0)-A_)@ax)[None,:,None]*ax; W=A_[None]+t*dA+((B_[None]-A_[None])-dA)*t**(1/bend); X=W.reshape(-1,3); T=quads(k,A_.shape[0]); N=smooth(X,T); c=W.mean(1)[:,None]; N*=np.sign(((c-W).reshape(-1,3)*N).sum()); return tag,wind(X,N,T)
    def projector(s,x,z,r=.030,rim=.0085,depth=.0430,back=.022,axis=(0,-1,0)):
        """opening in the mask, bright shroud, lens. Gives (hole, meshes)"""
        a=np.linspace(0,2*np.pi,48,endpoint=False); ax=nm(A(axis,float)); u=nm(np.cross([0,0,1.],ax)); v=np.cross(ax,u); y0=s.S.ev(s.S.find([[x,-2.1 if ax[1]<0 else 2.2,z]],(0,2)))[0,1]; C=A([x,y0,z]); ring=lambda q,d:C+q*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*v)-ax*d
        p=s.pin(ring(r+rim,.04),depth); hole=Polygon(p); H=s.at(p,depth); lens=(H-C)@ax; d0=-lens.min()+back*.4; o=[s.loft(H,ring(r+.0015,d0),CHROME)]; o.append((DARK,closed(np.stack([ring(r+.0015,d0),ring(r+.0002,d0-.0012),ring(r-.0005,d0+.004)]),C-ax*(d0+.03),(0,0)))); t=np.linspace(0,np.pi/2,9); D=np.stack([ring(max(r*np.cos(k),1e-4),d0+.002-.019*np.sin(k)) for k in t]); o.append((LENS,closed(D,C-ax*(d0+.03),(0,1)))); k=np.linspace(0,1,9); w=closed(np.stack([ring(r*(.985*(1-t)+.16*t),d0+.003+.030*np.sin(t*np.pi/2)) for t in k]),C-ax*(d0-.05),(0,1)); o.append((CHROME,w)); o.append((GUIDE,closed(np.stack([ring(r*.30,d0+.0315),ring(r*.26,d0+.0275),ring(r*.05,d0+.0265)]),C-ax*(d0+.04),(0,1)))); o.append((STEEL,closed(np.stack([ring(r*1.02,d0+.0005),ring(r*1.02,d0-.0028),ring(r*.93,d0-.0030),ring(r*.93,d0+.002)]),C-ax*(d0+.05),(0,0)))); return hole,o
    def reflector(s,poly,depth=.043,deep=.030,shrink=.80,flute=.0105,tag=CHROME,bulb=None,way=0):
        """pocket with bright walls and a fluted back"""
        p,_=ringpts(np.asarray(poly.exterior.coords),.004); c=A(poly.centroid.coords[0]); q=c+(p-c)*shrink; o=[s.loft(s.at(p,depth),s.at(q,depth+deep),tag,5,.8)]; o.append(s.sheet(Polygon(q),lambda x:depth+deep-.0016+.0016*np.abs(np.sin(np.pi*(x[:,way]-c[way])/flute)),tag,h=.0022,step=.004))
        if bulb is not None: B_=s.at(c[None],depth+deep)[0]; n=nm(s.at(c[None],0.)[0]-B_); u=nm(np.cross(n,[0,0,1.])); v=np.cross(n,u); a=np.linspace(0,2*np.pi,24,endpoint=False); ring=lambda r,h:B_+n*h+r*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*v); t=np.linspace(0,np.pi/2,6); o.append((bulb,closed(np.stack([ring(.0085,0)]+[ring(max(.0085*np.cos(k),1e-4),.014+.0085*np.sin(k)) for k in t]),B_)))
        return o
    def guide(s,inset,depth,keep,r=.0045,tag=GUIDE,flat=1.):
        """light guide along the border at a distance `inset`, the longest run of places where keep(X) holds"""
        g=s.poly.buffer(-inset-.012,16).buffer(.012,16); g=max(getattr(g,'geoms',[g]),key=lambda t:t.area); p,_=ringpts(np.asarray(g.exterior.coords),.004); X=s.at(p,depth); k=np.asarray(keep(X)); N=s.S.nrm0(s.pn.back(p))
        if k.all(): return tag,loop(X,r,12,N)
        i=np.where(~k)[0]; k=np.roll(k,-i[0]) if len(i) else k; p=np.roll(p,-i[0],0) if len(i) else p; e=np.diff(np.r_[0,k.astype(int),0]); a,b=np.where(e==1)[0],np.where(e==-1)[0]; j=(b-a).argmax(); X=s.at(p[a[j]:b[j]],depth); return tag,tube(X,r,12,flat=flat)
