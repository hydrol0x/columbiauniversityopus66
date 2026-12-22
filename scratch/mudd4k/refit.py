"""refit cameras from picks. planes: name -> (p0 xy, yaw). picks: list of (plane, u_rect, z_rect in the OLD camera's rectified picture, target u or None, target z or None)"""
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/mudd4k'); from rect import *
from scipy.optimize import least_squares
PL={'W':((37.05,195.38),-90.),'N':((112.28,195.38),180.),'S':((37.05,173.42),0.)}
def topix(c,pl,u,z,depth=0):
    (x0,y0),yaw=PL[pl][:2]; a=np.radians(yaw); X=np.array([[x0+u*np.cos(a),y0+u*np.sin(a),z]]); return v.project(X,c)[0][0]
def onplane(c,pl,px):
    (x0,y0),yaw=PL[pl][:2]; a=np.radians(yaw); d=np.array([np.cos(a),np.sin(a),0]); n=np.array([-np.sin(a),np.cos(a),0]); r=np.array([(px[0]-v.W/2)/v.focal(c[5]),(px[1]-v.H/2)/v.focal(c[5]),1])@v.basis(c[3],c[4],c[6]); p=np.array(c[:3]); t=np.dot(np.array([x0,y0,0])-p,n)/np.dot(r,n); q=p+r*t; return np.dot(q-np.array([x0,y0,0]),d),q[2]
def refit(f,s,picks,c0=None,eye=None,save=True,free=(0,1,2,3,4,6),zw=.08):
    c0=np.array(c0 or film.poses(f).get(str(s))); film.lens(f); film.size(3840,2160); use=cam(f,s) if False else c0
    px=[(p[0],topix(c0,p[0],p[1],p[2]) if len(p)<6 or p[5]!='px' else np.array(p[1:3]),p[3],p[4]) for p in picks]
    def full(q): c=c0.astype(float).copy(); c[list(free)]=q; return c
    def res(q):
        c=full(q); r=[]
        for pl,uv,u,z in px:
            a,b=onplane(c,pl,uv)
            if u is not None: r.append((a-u)/.02)
            if z is not None: r.append((b-z)/.02)
        r.append((c[2]-(eye or 47.8))/zw); r.append(c[6]/2.); return r
    o=least_squares(res,c0[list(free)],loss='soft_l1',x_scale=np.array([.1,.1,.1,1,1,1.][:len(free)])); c=full(o.x); e=[]
    for pl,uv,u,z in px: a,b=onplane(c,pl,uv); e.append((pl,None if u is None else round(100*(a-u),1),None if z is None else round(100*(b-z),1)))
    print(f,s,'old',np.round(c0,2),'new',np.round(c,2),'\n   cm:',e)
    if save: P=json.load(open(OWN)) if os.path.exists(OWN) else {}; P[f'{f}:{s}']=[round(float(x),4) for x in c]; json.dump(P,open(OWN,'w'))
    return c
