import sys, numpy as np, cv2
sys.argv=[sys.argv[0]]+sys.argv[1:]
from importlib import import_module
import cal0 as cal
p=np.load('cam.npy')[:7]; P=cv2.imread('photo.png',0)
def rect(name,s0,s1,z0,z1,ppm,x=149.15,grid=True,gam=.8,step=1):
    # s = distance along facade from the NW corner to the south (facade frame x of the west wall)
    w=int((s1-s0)*ppm); h=int((z1-z0)*ppm); u=np.linspace(s0,s1,w,endpoint=False)+.5/ppm; v=np.linspace(z1,z0,h,endpoint=False)-.5/ppm
    S,Z=np.meshgrid(u,v); Q=np.stack([np.full(S.size,x),19.75-S.ravel(),Z.ravel()],1); uv=cal.proj(Q,p).reshape(h,w,2).astype(np.float32)
    im=cv2.remap(P,uv[...,0],uv[...,1],cv2.INTER_AREA if False else cv2.INTER_CUBIC,borderValue=0); im=(255*(im/255.)**gam).astype(np.uint8); im=cv2.cvtColor(im,cv2.COLOR_GRAY2BGR)
    if grid:
        t=np.arange(np.ceil(s0/step)*step,s1,step)
        for a in t: X=int((a-s0)*ppm); cv2.line(im,(X,0),(X,h),(0,0,255) if abs(a/step/5-round(a/step/5))<1e-6 else (0,140,255),1); cv2.putText(im,f'{a:g}',(X+2,12),0,.42,(0,0,255),1)
        for a in np.arange(np.ceil(z0/step)*step,z1,step): Y=int((z1-a)*ppm); cv2.line(im,(0,Y),(w,Y),(255,120,0),1); cv2.putText(im,f'{a:g}',(2,Y-2),0,.42,(255,60,0),1)
    cv2.imwrite(name,im); print(name,im.shape)
if __name__=='__main__':
    a=sys.argv; rect(a[1],*[float(v) for v in a[2:7]],step=float(a[7]) if len(a)>7 else 1,x=float(a[8]) if len(a)>8 else 149.15)
