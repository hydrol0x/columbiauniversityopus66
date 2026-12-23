"""offline wall: brickPick + mips + soft light, so that a sheet can be judged without the engine.
wall(dir,layer,scale,bond,mul,mpp,w,h) -> linear rgb seen frontally at mpp metres a pixel"""
import cv2,numpy as np,glob
def lin(c): c=c.astype(np.float32)/255; return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def srgb(c): c=np.clip(c,0,1); return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
def fract(x): return x-np.floor(x)
def hash22(x,y): a=fract(x*.1031); b=fract(y*.1030); c=fract(x*.0973); d=a*(b+33.33)+b*(c+33.33)+c*(a+33.33); a+=d;b+=d;c+=d; return fract((a+b)*c),fract((a+c)*b)
def vn(x,y):
    i,j=np.floor(x),np.floor(y); f,g=x-i,y-j; f=f*f*(3-2*f); g=g*g*(3-2*g); h=lambda a,b:hash22(a,b)[0]; return (h(i,j)*(1-f)+h(i+1,j)*f)*(1-g)+(h(i,j+1)*(1-f)+h(i+1,j+1)*f)*g
class Sheet:
    def __init__(s,d,layer):
        g=lambda k:cv2.imread(glob.glob(f'{d}/{layer:02d}_*_{k}.jpg')[0]); s.c=[lin(g('c')[...,::-1])]; s.n=[g('n')[...,::-1].astype(np.float32)/255]
        while s.c[-1].shape[0]>8:
            for l in (s.c,s.n): l.append(cv2.resize(l[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    def at(s,L,u,v,lod):      # trilinear
        lod=min(max(lod,0),len(L)-1.01); k=int(lod); w=lod-k; o=0
        for q,ww in ((k,1-w),(k+1,w)):
            if ww<=0: continue
            n=L[q].shape[0]; P=np.pad(L[q],((1,1),(1,1),(0,0)),mode='wrap'); o=o+ww*cv2.remap(P,(fract(u)*n+.5).astype(np.float32),(fract(v)*n+.5).astype(np.float32),cv2.INTER_LINEAR)
        return o
def wall(sh,scale,bond,mul,mpp,w,h,x0=3.,y0=1.,light=(.0,.35),hook=None,tone=.26):
    W,H=int(w/mpp),int(h/mpp); X,Y=np.meshgrid(x0+(np.arange(W)+.5)*mpp,y0+(H-np.arange(H)-.5)*mpp); u,v=X/scale,Y/scale; px=mpp/scale; bx,by=bond; kd=by//100; C=by-kd*100
    r=np.floor(v*C); x=u*bx-.5*np.mod(r,2); c=np.floor(x); f=x-c; part=(f>=.6667)*1. if kd<1.5 else np.where((kd>2.5)&(np.mod(r,6)>4.5),(f>=.5)*1.,0); h1,h2=hash22(c*2+part+31.7,r+31.7); dr=np.floor(h2*C/6)*6 if kd>2.5 else np.floor(h2*C); du=(np.floor(h1*bx)+.5*np.mod(dr,2))/bx; dv=dr/C
    lod=np.log2(max(px*2048,1)); al=sh.at(sh.c,u+du,v+dv,lod); n=sh.at(sh.n,u+du,v+dv,lod); t=hash22(c*2+part+7.3,r+7.3)[0]-.5; al=al*np.array(mul,np.float32)*(1+t*tone)[...,None]
    if hook is not None: al=hook(al,X,Y,c*2+part,r,n)
    nx,ny=n[...,0]*2-1,n[...,1]*2-1; nz=np.sqrt(np.maximum(.05,1-nx*nx-ny*ny)); E=.62*nz+light[1]*ny+light[0]*nx+.2; return al*np.maximum(E,0)[...,None]/.82
def show(p,ref=None,mean=.42,cast=(1,1,1)):  # linear -> 8 bit bgr, exposure so that the mean is like the film
    k=1 if ref is None else ref/ (p@np.array([.2126,.7152,.0722])).mean(); return (srgb(p*k*np.array(cast))[...,::-1]*255).astype(np.uint8)
MUL={0:(1.31,1.84,2.12),1:(.80,1.55,2.10),2:(.92,1.02,1.20),3:(1.05,1.15,1.2)}
