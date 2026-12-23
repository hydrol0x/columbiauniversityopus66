"""fit.py: refit a camera on known 3D points, then read heights/positions of other pixels on planes. Pixels in the 4K undistorted frame."""
import sys; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); sys.argv=['film.py']
import film as F, numpy as np
from scipy.optimize import least_squares
v=F.v; F.lens('tour'); F.size(3840,2160)
def fit(P,q,c0,free=(1,1,1,1,1,0,1),prior=(3,3,.4,5,5,3,3),show=True):
    P=np.array(P,float); q=np.array(q,float); F.size(3840,2160); c0=np.array(c0,float); ix=[i for i in range(7) if free[i]]
    def cam(p): c=c0.copy(); c[ix]+=p; return c
    f=lambda p: np.r_[(v.project(P,list(cam(p)))[0]-q).ravel()/3, p/np.array(prior)[ix]*.3]
    r=least_squares(f,np.zeros(len(ix)),loss='soft_l1'); c=cam(r.x)
    if show: print('cam',np.round(c,3).tolist()); print('residual px',np.round(v.project(P,list(c))[0]-q,1).tolist())
    return list(c)
def on(c,axis,val,pts):
    """axis 0: plane x=val, 1: y=val, 2: z=val"""
    o=np.array(c[:3]); B=v.basis(c[3],c[4],c[6]); f=v.focal(c[5]); out=[]
    for U,V in pts: r=np.array([(U-1920)/f,(V-1080)/f,1])@B; t=(val-o[axis])/r[axis]; out.append(o+t*r)
    return np.array(out)
def ground(c,V,U,foot=None): pass
