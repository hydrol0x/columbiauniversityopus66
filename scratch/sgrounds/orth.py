"""orth.py OUT.jpg SEC x0 y0 x1 y1 z [ppm]: the film's ground seen from above, north up, true scale (local, no render)"""
import sys,os,cv2,numpy as np
from g4 import *
import subprocess
def orth(s,x0,y0,x1,y1,z,ppm=200):
    f=f'/tmp/claude-0/s/948675706019/scratchpad/sgrounds/r/_f{s}.png'
    if not os.path.exists(f): subprocess.run(['python3','/tmp/claude-0/s/948675706019/scratchpad/film.py','raw',f,f'tour:{s}','1920','1080','3840','2160'],stdout=subprocess.DEVNULL)
    im=cv2.imread(f); w=int((x1-x0)*ppm); h=int((y1-y0)*ppm); X,Y=np.meshgrid(x0+(np.arange(w)+.5)/ppm,y1-(np.arange(h)+.5)/ppm)
    P=np.stack([X,Y,np.full_like(X,z)],-1).reshape(-1,3); c=cam(s); fl=v.focal(c[5]); q=(P-np.array(c[:3]))@v.basis(c[3],c[4],c[6]).T; uv=np.stack([1920+fl*q[:,0]/q[:,2],1080+fl*q[:,1]/q[:,2]],-1).astype(np.float32); uv[q[:,2]<.2]=-9; uv=uv.reshape(h,w,2); sc=im.shape[1]/3840
    return cv2.remap(im,uv[...,0]*sc,uv[...,1]*sc,cv2.INTER_LINEAR)
if __name__=='__main__':
    a=sys.argv; r=orth(int(a[2]),*map(float,a[3:8]),*(float(q) for q in a[8:9])); cv2.imwrite(a[1],r); print(r.shape)
def ray(s,u,vv,z):
    c=cam(s); fl=v.focal(c[5]); d=np.array([(u*2-1920)/fl,(vv*2-1080)/fl,1.])@v.basis(c[3],c[4],c[6]); o=np.array(c[:3]); return np.round(o+d*(z-o[2])/d[2],2)[:2].tolist()
