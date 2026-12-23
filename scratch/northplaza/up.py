# camera of the owner's photograph (2000x1125)
import sys; from ray import *
from scipy.optimize import least_squares
CX,CY=1000.,562.5
def pj(c,P):
    q=(np.asarray(P,float).reshape(-1,3)-np.array(c[:3]))@v.basis(c[3],c[4],c[5]).T; return np.stack([q[:,0]/q[:,2]*c[6]+CX,q[:,1]/q[:,2]*c[6]+CY],-1)
def ry(c,u,w): return np.array(c[:3]),np.array([(u-CX)/c[6],(w-CY)/c[6],1.])@v.basis(c[3],c[4],c[5])
def oz(c,p,Z): o,d=ry(c,*p); t=(Z-o[2])/d[2]; return o+d*t
def ox(c,p,X): o,d=ry(c,*p); t=(X-o[0])/d[0]; return o+d*t
def oy(c,p,Y): o,d=ry(c,*p); t=(Y-o[1])/d[1]; return o+d*t
