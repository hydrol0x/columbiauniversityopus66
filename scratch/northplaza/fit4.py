# fit a 4K pose from points of the undistorted film: fit4(sec, [(X,Y,Z,u,v,w)...], pz)
import numpy as np
from g4 import *
from scipy.optimize import least_squares
def proj(c,P):
    q=(np.asarray(P,float)-np.array(c[:3]))@v.basis(c[3],c[4],c[6]).T; return np.stack([q[:,0]/q[:,2]*F4+1920,q[:,1]/q[:,2]*F4+1080],-1)
def fit4(c0,pts,pz=30,show=True):
    A=np.array(pts,float); c0=np.array(c0,float); f=[0,1,2,3,4,6]
    def R(x):
        c=c0.copy(); c[f]=x; r=(proj(c,A[:,:3])-A[:,3:5])*A[:,5:6]; r=r[~np.isnan(r)]; return np.r_[r/6,(c[2]-c0[2])*pz,(c[6]-c0[6])*1.5,(c[4]-c0[4])*.3]
    s=least_squares(R,c0[f],loss='soft_l1'); c=c0.copy(); c[f]=s.x
    if show: print(np.round(c,3)); print(np.round(proj(c,A[:,:3])-A[:,3:5],0).tolist())
    return c.tolist()
DC=(42.41,170.72)
def dr(a,r=6.12,z=46.28): a=np.radians(a); return (DC[0]+r*np.cos(a),DC[1]+r*np.sin(a),z)
