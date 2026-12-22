# rect.py: a wall plane seen square on from a film frame. plane x=X0 (faces east, u = y) or y=Y0 (u = x)
import sys,numpy as np,cv2; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/compsci'); import fx; F=fx.F; v=F.v
def rect(q,axis,c0,u0,u1,z0,z1,ppm=24,dcam=None,flip=False):
    f,s=F.view(q); c=list(F.cam(f,s)); 
    if dcam is not None: c=[a+b for a,b in zip(c,dcam)]
    im=F.film(f,s); w=int((u1-u0)*ppm); h=int((z1-z0)*ppm); g=np.stack(np.meshgrid(u0+(np.arange(w)+.5)/ppm,z1-(np.arange(h)+.5)/ppm),-1).reshape(-1,2)
    P=np.zeros((len(g),3)); P[:,2]=g[:,1]; P[:,1 if axis=='x' else 0]=g[:,0]; P[:,0 if axis=='x' else 1]=c0
    uv,d=v.project(P,c); m=(uv.reshape(h,w,2)-.5).astype(np.float32); o=cv2.remap(im,m[...,0],m[...,1],cv2.INTER_CUBIC,borderValue=(255,0,255)); return o[:,::-1] if flip else o
def grid(o,u0,u1,z0,z1,ppm,flip=False,du=2,dz=1):
    o=o.copy()
    for u in np.arange(np.ceil(u0/du)*du,u1,du): x=int((u-u0)*ppm); x=o.shape[1]-1-x if flip else x; cv2.line(o,(x,0),(x,8 if u%10 else 16),(0,255,255),1); cv2.putText(o,'%g'%u,(x+2,20),0,.4,(0,255,255),1)
    for z in np.arange(np.ceil(z0/dz)*dz,z1,dz): y=int((z1-z)*ppm); cv2.line(o,(0,y),(8,y),(0,255,255),1); cv2.putText(o,'%g'%z,(10,y+4),0,.4,(0,255,255),1)
    return o
if __name__=='__main__':
    a=sys.argv; o,q,ax=a[1:4]; c0,u0,u1,z0,z1,ppm=map(float,a[4:10]); fl=len(a)>10; r=rect(q,ax,c0,u0,u1,z0,z1,ppm,flip=fl); cv2.imwrite(o,grid(r,u0,u1,z0,z1,ppm,fl))
