# strip.py OUT frame.jpg posename axis value u0 u1 z0 z1 [mm]  : wall plane rectified. axis x or y = value; u runs along the wall as seen from outside
import sys; from cam import *
def rect(img,name,ax,val,a0,a1,z0,z1,mm=20,flip=None):
    c=load()[name]; n=int(abs(a1-a0)*1000/mm); h=int((z1-z0)*1000/mm); a=np.linspace(a0,a1,n); z=np.linspace(z1,z0,h); G=np.stack(np.meshgrid(a,z),-1).reshape(-1,2)
    P=np.zeros((len(G),3)); P[:,'xy'.index(ax)]=val; P[:,1-'xy'.index(ax)]=G[:,0]; P[:,2]=G[:,1]; uv,_=v.project(P,c); m=(uv.reshape(h,n,2)-.5).astype(np.float32)
    return cv2.remap(img,m[...,0],m[...,1],cv2.INTER_CUBIC)
def grid(im,a0,a1,z0,z1,mm,st=1.,sz=1.):
    s=1000/mm; H,W=im.shape[:2]; d=1 if a1>a0 else -1; o=im.copy()
    lo,hi=min(a0,a1),max(a0,a1)
    for q in np.arange(np.ceil(lo/st)*st,hi,st): x=int((q-a0)*d*s); cv2.line(o,(x,H-1),(x,H-14),(0,255,255),2); cv2.line(o,(x,0),(x,10),(0,255,255),1); cv2.putText(o,f'{q:g}',(x+2,H-16),0,.42,(0,255,255),1)
    for q in np.arange(np.ceil(z0/sz)*sz,z1,sz): y=int((z1-q)*s); cv2.line(o,(0,y),(14,y),(0,255,255),2); cv2.putText(o,f'{q:g}',(16,y+4),0,.42,(0,255,255),1)
    return o
if __name__=='__main__':
    a=sys.argv; o,f,n,ax=a[1:5]; val,a0,a1,z0,z1=map(float,a[5:10]); mm=float(a[10]) if len(a)>10 else 20
    i=cv2.imread(f); r=rect(i,n,ax,val,a0,a1,z0,z1,mm); cv2.imwrite(o,grid(r,a0,a1,z0,z1,mm),[1,93]); print(o,r.shape)
