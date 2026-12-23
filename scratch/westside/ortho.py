"""ortho.py OUT KEY ox oy yawdeg u0 u1 z0 z1 PXM [dy]  : the wall plane through (ox,oy) running along yaw (u to the right seen from outside), rectified from the film; grid every metre. dy: plane shifted into the wall"""
import sys,cv2,numpy as np,math
from pnp import *
R='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
def frame(key): f,s=key.split(':'); i=cv2.imread(f'{R}{f}/f_{int(s)//2+1:04d}.jpg'); return i if i is not None else cv2.resize(cv2.imread(f'/tmp/claude-0/s/948675706019/scratchpad/all/f_{int(s)//2+1:04d}.jpg'),(3840,2160),interpolation=cv2.INTER_CUBIC)
def ortho(key,ox,oy,yaw,u0,u1,z0,z1,pxm,dy=0.,img=None,cam=None):
    i=frame(key) if img is None else img; c=load(key) if cam is None else cam; a=math.radians(yaw); w=int((u1-u0)*pxm); h=int((z1-z0)*pxm); U,Z=np.meshgrid(u0+(np.arange(w)+.5)/pxm,z1-(np.arange(h)+.5)/pxm); X=ox+U*math.cos(a)-dy*math.sin(a); Y=oy+U*math.sin(a)+dy*math.cos(a)
    uv,z=proj(np.stack([X.ravel(),Y.ravel(),Z.ravel()],1),c,i.shape[1],i.shape[0]); uv[z<.3]=-99; m=(uv.reshape(h,w,2)-.5).astype(np.float32); return cv2.remap(i,m[...,0],m[...,1],cv2.INTER_AREA if 0 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
def ticks(o,u0,z1,pxm,step=1.):
    h,w=o.shape[:2]; import math as M
    for k in range(M.ceil(u0/step),int((u0+w/pxm)/step)+1): x=int((k*step-u0)*pxm); cv2.line(o,(x,0),(x,h),(0,255,255),1); cv2.putText(o,'%g'%(k*step),(x+2,12),0,.45,(0,0,255),1)
    for k in range(M.ceil((z1-h/pxm)/step),int(z1/step)+1): y=int((z1-k*step)*pxm); cv2.line(o,(0,y),(w,y),(0,255,255),1); cv2.putText(o,'%g'%(k*step),(2,y-2),0,.45,(0,0,255),1)
    return o
if __name__=='__main__':
    a=sys.argv; q=[float(t) for t in a[3:]]; o=ortho(a[2],*q); cv2.imwrite(a[1],ticks(o,q[3],q[6],q[7],.5 if q[7]>150 else 1.) if not __import__('os').environ.get('NG') else o,[1,92])
