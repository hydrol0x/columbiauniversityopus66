# orthophoto of a facade plane from posed frames: ortho.py OUT ppm plane(y=..|x=..) a0 a1 z0 z1 secs..
import sys,cv2,numpy as np
sys.path.insert(0,'.')
from und import *
from meas import *
def ortho(sec,ax,pl,a0,a1,z0,z1,ppm,S=4,c=None):
    im=vm.undistort(pic(sec),vm.FOV,vm.K1); im=cv2.resize(im,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC)
    c=cam(sec) if c is None else c
    n=int(abs(a1-a0)*ppm); h=int((z1-z0)*ppm); A=np.linspace(a0,a1,n); Z=np.linspace(z1,z0,h); aa,zz=np.meshgrid(A,Z)
    P=np.stack([aa,np.full_like(aa,pl),zz],-1) if ax=='y' else np.stack([np.full_like(aa,pl),aa,zz],-1)
    uv=proj(c,P.reshape(-1,3)).reshape(h,n,2).astype(np.float32)*S
    return cv2.remap(im,uv[...,0],uv[...,1],cv2.INTER_CUBIC,borderValue=(60,0,60))
def proj(c,P):
    B=vm.basis(c[3],c[4],c[6]); q=(P-np.array(c[:3]))@B.T; f=vm.focal(c[5]); return np.stack([q[:,0]/q[:,2]*f+W/2,q[:,1]/q[:,2]*f+H/2],-1)
def sharp(o): g=cv2.GaussianBlur(o,(0,0),3); return cv2.addWeighted(o,1.8,g,-.8,0)
