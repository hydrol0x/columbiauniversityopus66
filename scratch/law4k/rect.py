# rect.py OUT view ax val u0 u1 z0 z1 pxpm [rev]: orthophoto of a vertical plane (ax=x or y at val) or ax=z (plan; u=x, v=y)
import sys,cv2
from cal import *
def rect(view,ax,val,u0,u1,z0,z1,k,rev=False):
    f,s=view.split(':'); im=cv2.imread(f'{W}../refvid/{f}/f_{int(s)//2+1:04d}.jpg'); c=cam(view); l=LENS[f]
    w,h=int(abs(u1-u0)*k),int((z1-z0)*k); U,Z=np.meshgrid(np.linspace(u0,u1,w),np.linspace(z1,z0,h)); V=np.full_like(U,val)
    P=np.stack({'x':[V,U,Z],'y':[U,V,Z],'z':[U,Z,V]}[ax],-1).reshape(-1,3); uv,z=proj(P,c,l[1],l[2]); m=uv.reshape(h,w,2).astype(np.float32); return cv2.remap(im,m[...,0],m[...,1],cv2.INTER_CUBIC)
def ruler(o,u0,u1,z0,z1,k,step=1):
    s=1 if u1>u0 else -1
    a=np.ceil(min(u0,u1)/step)*step
    while a<=max(u0,u1): x=int(abs(a-u0)*k); cv2.line(o,(x,0),(x,10),(0,255,255),1); cv2.putText(o,f'{a:g}',(x+2,22),0,.4,(0,255,255),1); a+=step
    a=np.ceil(z0/step)*step
    while a<=z1: y=int((z1-a)*k); cv2.line(o,(0,y),(10,y),(0,255,255),1); cv2.putText(o,f'{a:g}',(12,y+4),0,.4,(0,255,255),1); a+=step
    return o
if __name__=='__main__':
    a=sys.argv; q=[float(v) for v in a[4:10]]; st=float(a[10]) if len(a)>10 else 1; o=rect(a[2],a[3],*q[:5],q[5]); cv2.imwrite(a[1],ruler(o,q[1],q[2],q[3],q[4],q[5],st),[1,90])
