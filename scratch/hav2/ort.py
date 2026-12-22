# ort.py OUT.jpg VIEW AXIS=VALUE H0 H1 Z0 Z1 MM [grid]    film (lens removed) resampled square on the plane x=, y= (h is the other axis) or z= (h = x, z = y). grid in metres
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/hav2'); import f2,film as F,cv2,numpy as np
v=F.v
CAM={}
def cam(q):
    f,s=F.view(q); F.size(3840,2160); return CAM.get(q) or F.cam(f,s)
IM={}
def img(q):
    if q not in IM: f,s=F.view(q); IM[q]=F.film(f,s)
    return IM[q]
def ort(q,ax,val,h0,h1,z0,z1,mm=5.,grid=1.,flipx=None,out=None,shot=None):
    i=img(q) if shot is None else shot; F.view(q); F.size(3840,2160); c=cam(q); w=int(abs(h1-h0)*1000/mm); H=int((z1-z0)*1000/mm); hs=h0+(np.arange(w)+.5)*(h1-h0)/w; zs=z1-(np.arange(H)+.5)*(z1-z0)/H; a,b=np.meshgrid(hs,zs); k=np.full_like(a,val)
    P=np.stack([k,a,b] if ax=='x' else [a,k,b] if ax=='y' else [a,b,k],-1).reshape(-1,3); uv,d=v.project(P,c); m=(uv.reshape(H,w,2)-.5).astype(np.float32); m[(d<=.1).reshape(H,w)]=-1; o=cv2.remap(i,m[...,0],m[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
    if grid:
        lo,hi=sorted((h0,h1)); n=np.arange(np.ceil(lo/grid)*grid,hi+1e-6,grid)
        for x in n: X=int((x-h0)/(h1-h0)*w); cv2.line(o,(X,0),(X,H),(0,255,255),1); cv2.putText(o,f'{x:g}',(X+2,H-4),0,.45,(0,0,0),3); cv2.putText(o,f'{x:g}',(X+2,H-4),0,.45,(0,255,0),1)
        for x in np.arange(np.ceil(z0/grid)*grid,z1+1e-6,grid): Y=int((z1-x)/(z1-z0)*H); cv2.line(o,(0,Y),(w,Y),(255,255,0),1); cv2.putText(o,f'{x:g}',(2,Y-2),0,.45,(0,0,0),3); cv2.putText(o,f'{x:g}',(2,Y-2),0,.45,(0,255,0),1)
    if out: cv2.imwrite(out,o,[1,93])
    return o
if __name__=='__main__':
    a=sys.argv; ax,val=a[3].split('='); g=float(a[9]) if len(a)>9 else 1.; ort(a[2],ax,float(val),*map(float,a[4:9]),grid=g,out=a[1])
