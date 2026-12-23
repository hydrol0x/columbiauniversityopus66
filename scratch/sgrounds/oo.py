"""oo.py OUT DIR SEC x0 y0 x1 y1 z [ppm] [v]: film and ours seen from above with the same camera, side by side (v: one above the other), 1 m grid"""
import sys,cv2,numpy as np
from orth import *
S='/tmp/claude-0/s/948675706019/scratchpad/sgrounds/'
def im2(d,s):
    i=cv2.imread(f'{S}{d}/tour_{int(s):04d}.jpg'); return i[:1080],i[1080:]
def ortho(im,s,x0,y0,x1,y1,z,ppm):
    w=int((x1-x0)*ppm); h=int((y1-y0)*ppm); X,Y=np.meshgrid(x0+(np.arange(w)+.5)/ppm,y1-(np.arange(h)+.5)/ppm)
    P=np.stack([X,Y,np.full_like(X,z)],-1).reshape(-1,3); c=cam(s); fl=v.focal(c[5]); q=(P-np.array(c[:3]))@v.basis(c[3],c[4],c[6]).T; uv=np.stack([1920+fl*q[:,0]/q[:,2],1080+fl*q[:,1]/q[:,2]],-1).astype(np.float32); uv[q[:,2]<.2]=-9; uv=uv.reshape(h,w,2); sc=im.shape[1]/3840
    return cv2.remap(im,uv[...,0]*sc,uv[...,1]*sc,cv2.INTER_LINEAR)
def grid(i,x0,y1,ppm):
    for k in range(int(np.ceil(x0)),int(x0+i.shape[1]/ppm)+1):
        x=int((k-x0)*ppm); cv2.line(i,(x,0),(x,i.shape[0]),(0,255,255) if k%5 else (0,0,255),1); cv2.putText(i,str(k),(x+2,12),0,.42,(0,255,0),1)
    for k in range(int(np.floor(y1)),int(y1-i.shape[0]/ppm)-1,-1):
        y=int((y1-k)*ppm); cv2.line(i,(0,y),(i.shape[1],y),(0,255,255) if k%5 else (0,0,255),1); cv2.putText(i,str(k),(2,y-2),0,.42,(0,255,0),1)
    return i
if __name__=='__main__':
    a=sys.argv; o,d,s=a[1],a[2],int(a[3]); x0,y0,x1,y1,z=map(float,a[4:9]); ppm=float(a[9]) if len(a)>9 else 40
    f,g=im2(d,s); A=grid(ortho(f,s,x0,y0,x1,y1,z,ppm),x0,y1,ppm); B=grid(ortho(g,s,x0,y0,x1,y1,z,ppm),x0,y1,ppm)
    cv2.imwrite(o,np.vstack([A,B]) if len(a)>10 else np.hstack([A,np.full((A.shape[0],6,3),255,np.uint8),B])); print(A.shape)
