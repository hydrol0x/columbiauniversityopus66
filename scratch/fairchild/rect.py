# rect.py OUT AXIS(x|y) VALUE h0 h1 z0 z1 PPM VIEW [VIEW..]   film pictures squared onto a wall plane, with a grid
import sys; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import numpy as np,cv2
pass
from film import *
def rect(ax,val,h0,h1,z0,z1,ppm,q,flip=False,grid=True,tr=None):
    f,s=view(q); c=cam(f,s); u=film(f,s); w,h=int((h1-h0)*ppm),int((z1-z0)*ppm); H=h0+(np.arange(w)+.5)/ppm
    if flip: H=H[::-1]
    Z=z1-(np.arange(h)+.5)/ppm; gh,gz=np.meshgrid(H,Z); V=np.full_like(gh,val)
    X=np.stack([V,gh,gz] if ax=='x' else [gh,V,gz],-1).reshape(-1,3) if ax!='z' else np.stack([gh,gz,V],-1).reshape(-1,3)
    size(3840,2160); uv,d=v.project(X,c); uv[d<=.1]=-9; m=(uv.reshape(h,w,2)-.5).astype(np.float32); r=cv2.remap(u,m[...,0],m[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
    if grid:
        for g in range(int(np.ceil(h0)),int(h1)+1):
            p=int((g-h0)*ppm); p=w-1-p if flip else p; cv2.line(r,(p,0),(p,(h if g%5==0 else 8)),(0,255,255),1); 
            if g%5==0: cv2.putText(r,str(g),(p+2,14),0,.5,(0,255,255),1)
        for g in range(int(np.ceil(z0)),int(z1)+1):
            p=int((z1-g)*ppm); cv2.line(r,(0,p),((w if g%5==0 else 8),p),(255,255,0),1)
            if g%5==0: cv2.putText(r,str(g),(2,p-3),0,.5,(255,255,0),1)
    cv2.putText(r,q,(w-150,h-8),0,.6,(0,255,0),2); return r
if __name__=='__main__':
    o,ax,val,h0,h1,z0,z1,ppm=sys.argv[1:9]; fl=h0.startswith('r'); h0=h0.strip('r'); I=[rect(ax,float(val),float(h0),float(h1),float(z0),float(z1),float(ppm),q,fl) for q in sys.argv[9:]]
    cv2.imwrite(o,np.vstack(I) if I[0].shape[1]>900 else np.hstack(I),[1,93])
