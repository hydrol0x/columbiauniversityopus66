# ortho.py OUT film:sec x0 y0 x1 y1 pxm z : the ground plane rectified from a 4K frame, uptown up
import sys,subprocess,os,numpy as np
from PIL import Image
sys.path.insert(0,os.path.dirname(__file__)); from df import *
def frame(f,s): return f'/tmp/claude-0/s/948675706019/scratchpad/refvid/{f}/f_{int(s)//2+1:04d}.jpg'
def proj(f,s,P):
    v.W,v.H=3840,2160; v.FOV,v.K1,v.K2=L.get(f,[55.5,-.08,.01]); c=cam(f,s); B=np.array(v.basis(c[3],c[4],c[6])); q=(P-np.array(c[:3]))@B.T; F=v.focal(c[5]); z=q[...,2]; x=q[...,0]/z; y=q[...,1]/z; r2=x*x+y*y; k=1+v.K1*r2+v.K2*r2*r2
    return x*k*F+1920,y*k*F+1080,z,r2
def ortho(f,s,x0,y0,x1,y1,pm,z=43.40,zf=None):
    im=Image.open(frame(f,s)).convert('RGB'); im=np.asarray(im if im.size[0]==3840 else im.resize((3840,2160),3)).astype(np.float32); X,Y=np.meshgrid(np.arange(x0,x1,1/pm),np.arange(y1,y0,-1/pm)); Z=np.full_like(X,z) if zf is None else zf(X,Y); u,w,d,r2=proj(f,s,np.stack([X,Y,Z],-1)); ok=(d>.3)&(u>1)&(w>1)&(u<3837)&(w<2157)&(r2<4); u=np.where(ok,u,1); w=np.where(ok,w,1)
    i=u.astype(int); j=w.astype(int); a=(u-i)[...,None]; b=(w-j)[...,None]; o=(im[j,i]*(1-a)+im[j,i+1]*a)*(1-b)+(im[j+1,i]*(1-a)+im[j+1,i+1]*a)*b; o[~ok]=0; return o
if __name__=='__main__':
    a=sys.argv; f,s=a[2].split(':'); o=ortho(f,int(s),*map(float,a[3:8]),z=float(a[8]) if len(a)>8 else 43.40); im=Image.fromarray(o.clip(0,255).astype(np.uint8)); im.save(a[1],quality=93); print(im.size)
