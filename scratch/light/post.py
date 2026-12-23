import numpy as np,cv2,glob,os
S='/tmp/claude-0/s/948675706019/scratchpad/light/'
Lw=np.array([.2126,.7152,.0722])
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
M=np.array([[.842479062253094,.0423282422610123,.0423756549057051],[.0784335999999992,.878468636469772,.0784336],[.0792237451477643,.0791661274605434,.879142973793104]])  # columns
I=np.array([[1.19687900512017,-.0528968517574562,-.0529716355144438],[-.0980208811401368,1.15190312990417,-.0980434501171241],[-.0990297440797205,-.0989611768448433,1.15107367264116]])
def agx(v,sat=1.2):
    v=v@M; v=np.clip((np.log2(np.maximum(v,1e-10))+12.47393)/(4.026069+12.47393),0,1); x2=v*v;x4=x2*x2
    v=15.5*x4*x2-40.14*x4*v+31.96*x4-6.868*x2*v+.4298*x2+.1191*v-.00232; l=v@Lw; v=np.maximum(v,0)**1.3*1.03; v=l[...,None]+(v-l[...,None])*sat; return v@I
def post0(hdr,lum,expo=-.38,grade=(.95,1,1.11),hi=.85,toe=.85,vig=.22,sat=1.2,aspect=640/360):
    ev=2**(-lum+expo)*.27; c=hdr*ev; h,w=c.shape[:2]
    y,x=np.mgrid[0:h,0:w]; qx=((x+.5)/w-.5)*aspect*.8; qy=(y+.5)/h-.5; c=c*(1-vig*(qx*qx+qy*qy))[...,None]*np.array(grade); c=agx(c,sat)
    l=c.max(-1,keepdims=True); k=1+hi*ss(.56,.88,l)*(1-l)/np.maximum(l,.1); t=.35*hi*ss(.6,.95,l); c=c*k*(1-t)+l*k*t
    l=np.maximum(c@Lw,0)[...,None]; return np.clip(c*(1+toe*((.42+.49*ss(.10,.42,l)+.09*ss(.82,.96,l))-1)),0,1)
def load(f): d=dict(np.load(f,allow_pickle=True)); d['s']=int(os.path.basename(f)[:4]); d['hdr']=d['hdr'].astype(np.float32); d['z']=d['z'].astype(np.float32); return d
EXPO=lambda l:(-.38,.05) if l=='overcast' else (-.60,.05)
def tap(t,u,v):
    h,w=t.shape[:2]; return cv2.remap(t,(u*w-.5).astype(np.float32),(v*h-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def pyr(hdr,n=6):
    B=[];t=np.minimum(hdr.astype(np.float32),300)
    for k in range(n):
        h,w=t.shape[:2]; W,H=max(2,w//2),max(2,h//2); x,y=np.meshgrid((np.arange(W)+.5)/W,(np.arange(H)+.5)/H); f=lambda a,b:tap(t,x+a/w,y+b/h)
        t=(f(0,0)*.125+(f(-1,-1)+f(1,-1)+f(-1,1)+f(1,1))*.125+(f(-2,0)+f(2,0)+f(0,2)+f(0,-2))*.0625+(f(-2,-2)+f(2,-2)+f(-2,2)+f(2,2))*.03125); B.append(t)
    return B
def up(t,W,H):
    h,w=t.shape[:2]; x,y=np.meshgrid((np.arange(W)+.5)/W,(np.arange(H)+.5)/H); s=0
    for j in(-1,0,1):
        for i in(-1,0,1): s=s+tap(t,x+i/w,y+j/h)*(2-abs(i))*(2-abs(j))
    return s/16
def bloom(hdr,wt=(.6,)*5+(1,)):
    B=pyr(hdr); a=B[5]*wt[5]
    for k in range(4,-1,-1): a=up(a,B[k].shape[1],B[k].shape[0])+B[k]*wt[k]
    h,w=hdr.shape[:2]; x,y=np.meshgrid((np.arange(w)+.5)/w,(np.arange(h)+.5)/h); return tap(a,x,y)
