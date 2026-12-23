"""refit.py SEC [x0 y0 z0] : u v X Y Z triples from stdin; least squares camera with weak prior on the old one"""
import sys,json,numpy as np
from g4 import *
from scipy.optimize import least_squares
def fit(s,pts,sig=(1.5,1.5,.25,2,1.5,.8),start=None,save=True,w=4.):
    c0=np.array(start or cam(s),float); idx=[0,1,2,3,4,6]
    def res(q):
        c=c0.copy(); c[idx]=q; r=[]; B=v.basis(c[3],c[4],c[6]); f=v.focal(c[5])
        for p in pts:
            U,V,X=p[0],p[1],p[2:5]; k=B@(np.array(X,float)-c[:3]); u,w_=1920+f*k[0]/k[2],1080+f*k[1]/k[2]
            if U is not None: r.append((u-U)/w)
            if V is not None: r.append((w_-V)/w)
        return np.array(r+list((q-c0[idx])/np.array(sig)*1.0))
    o=least_squares(res,c0[idx],loss='soft_l1',f_scale=3.); c=c0.copy(); c[idx]=o.x; e=res(o.x)[:-6]*w
    print(s,'old',np.round(c0,2),'new',np.round(c,2),'px err',np.round(e).astype(int))
    if save:
        try: J=json.load(open(S+'/sgrounds/mypose.json'))
        except Exception: J={}
        J[str(s)]=[round(float(x),4) for x in c]; json.dump(J,open(S+'/sgrounds/mypose.json','w'))
    return c
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-ae980815f71cc2e63/tools'); import campus_layout as CL
def hit(c,U,V,zf):
    f=v.focal(c[5]); r=np.array([(U-1920)/f,(V-1080)/f,1])@v.basis(c[3],c[4],c[6]); z=zf(c[0],c[1]); p=np.array(c[:3])
    for _ in range(12):
        q=p+r*((z-p[2])/r[2]); z=.5*z+.5*zf(q[0],q[1])
    return q
def fitl(s,lines=(),pts=(),sig=(1.5,2.5,.35,.12,.12,.12),zf=None,save=True,start=None):
    """lines: (U,V,axis,value): the ground under the pixel lies on x=value (axis 0) or y=value (1); pts: (U,V,X,Y,Z)"""
    zf=zf or (lambda x,y:CL.z_south(x,y)); c0=np.array(start or cam(s),float); idx=[0,1,2,3,4,6]
    def res(q):
        c=c0.copy(); c[idx]=q; r=[]; B=v.basis(c[3],c[4],c[6]); f=v.focal(c[5])
        for U,V,a,val in lines:
            h=hit(c,U,V,zf); d=np.linalg.norm(h-c[:3]); r.append(np.clip((h[a]-val)*f/d/8.,-50,50))
        for U,V,*X in pts:
            k=B@(np.array(X,float)-c[:3]); r+= [(1920+f*k[0]/k[2]-U)/6.,(1080+f*k[1]/k[2]-V)/6.]
        return np.array(r+list((q-c0[idx])/np.array(sig)))
    o=least_squares(res,c0[idx],loss='soft_l1',f_scale=3.); c=c0.copy(); c[idx]=o.x; e=res(o.x)
    print(s,'old',np.round(c0,2),'\n   new',np.round(c,2),'h',round(c[2]-zf(c[0],c[1]),2),'res',np.round(e,1))
    if save: J=json.load(open(S+'/sgrounds/mypose.json')); J[str(s)]=[round(float(x),4) for x in c]; json.dump(J,open(S+'/sgrounds/mypose.json','w'))
    return c
