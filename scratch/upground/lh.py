# lh.py OUTPREFIX x0 y0 x1 y1 ppm : (a) lidar returns .25-1.7 m above ground coloured by height, (b) ground intensity
import sys; from lib import *; import os
o=sys.argv[1]; x0,y0,x1,y1,p=map(float,sys.argv[2:7]); w,h=int((x1-x0)*p),int((y1-y0)*p)
f=S+'upground/up.npy'
q=np.load(f); q=q[(q[:,0]>x0)&(q[:,0]<x1)&(q[:,1]>y0)&(q[:,1]<y1)]
Z=gridz(); hh=q[:,2]-__import__("scipy.ndimage",fromlist=["a"]).map_coordinates(Z,[(q[:,1]-Y0)/ST-.5,(q[:,0]-X0)/ST-.5],order=1,mode="nearest")
im=np.zeros((h,w,3),np.uint8); m=(hh>.25)&(hh<1.9); r=max(2,int(p*.11)); C=cv2.applyColorMap((np.clip(hh[m]/1.9,0,1)*255).astype(np.uint8).reshape(-1,1),cv2.COLORMAP_TURBO)[:,0]
for a,c in zip(q[m],C): cv2.circle(im,(int((a[0]-x0)*p),int((y1-a[1])*p)),r,tuple(int(t) for t in c),-1)
grid(o+'_h.jpg',im,x0,y0,p)
k=(q[:,3]==2)|(np.abs(hh)<.15); from scipy.spatial import cKDTree
s=3; X,Y=np.meshgrid(x0+(np.arange(w//s)+.5)*s/p,y1-(np.arange(h//s)+.5)*s/p); d,i=cKDTree(q[k][:,:2]).query(np.stack([X.ravel(),Y.ravel()],1),k=4); I=np.median(q[k][i,5],1); print('intensity pct',np.percentile(I,[5,25,50,75,95])); a,b=np.percentile(I,[3,97]); I[d[:,0]>.7]=0
im=np.clip((I.reshape(X.shape)-a)/(b-a)*255,0,255).astype(np.uint8); im=cv2.cvtColor(cv2.resize(im,(w,h),interpolation=cv2.INTER_LINEAR),cv2.COLOR_GRAY2BGR); grid(o+'_i.jpg',im,x0,y0,p)
