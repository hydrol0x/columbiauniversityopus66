"""quick look at a distance volume without Blender: clay render by sphere tracing"""
import numpy as np,cv2
from stublib import *
def look(G,cam,tgt,w=420,h=420,fov=30,col=None,light=(-.5,-.6,.8),rays=None,bg=None):
    if not hasattr(G,'ok'):
        from b_statues import redist
        G.f=redist(G.f,G.h,25); G.ok=1
    cam=np.array(cam,float); f=unit(np.array(tgt,float)-cam); r=unit(np.cross(f,[0,0,1])); u=np.cross(r,f); t=np.tan(np.radians(fov)/2); y,x=np.mgrid[0:h,0:w]; X=((x+.5)/w*2-1)*t*w/h; Y=(1-(y+.5)/h*2)*t
    D=f+X[...,None]*r+Y[...,None]*u; D=D if rays is None else rays; D=D/np.linalg.norm(D,axis=-1,keepdims=True); D=D.reshape(-1,3); hi=G.lo+G.h*(G.n-1); 
    with np.errstate(divide='ignore',invalid='ignore'): a=(G.lo-cam)/D; b=(hi-cam)/D
    t0=np.maximum(np.minimum(a,b).max(1),.01); t1=np.maximum(a,b).min(1); act=np.nonzero(t1>t0)[0]; T=t0.copy(); hit=np.zeros(len(D),bool)
    for _ in range(130):
        if not len(act): break
        p=cam+D[act]*T[act,None]; d=G.sample(p); m=d<G.h*.25; hit[act[m]]=True; T[act]+=np.clip(d*.75,G.h*.15,.15); act=act[~m&(T[act]<t1[act])]
    img=np.full((h*w,3),[.86,.83,.80]); 
    if bg is not None: img=(bg.reshape(-1,3)/255.)**2.2
    q=np.nonzero(hit)[0]; P=cam+D[q]*T[q,None]; N=G.normal(P,G.h*.8); L=unit(light); df=np.clip(N@L,0,1); sk=.5+.5*N[:,2]; ao=np.ones(len(q))
    for e in (.02,.05,.10): ao*=np.clip(.35+.65*G.sample(np.clip(P+N*e,G.lo,hi-1e-3))/e,.25,1)
    H=unit(L-0*D[q]) if False else (L-D[q]); H/=np.linalg.norm(H,axis=1,keepdims=True); sp=np.clip((N*H).sum(1),0,1)**30
    c=np.array([.55,.60,.62]) if col is None else col(P,N); img[q]=(c*(.35*sk*ao+.55*df*ao**.5)[:,None]+.10*sp[:,None]); out=(np.clip(img,0,1)**(1/2.2)*255).astype(np.uint8).reshape(h,w,3); return (out,hit.reshape(h,w)) if rays is not None else out

# shade
