# lz.py OUT x0 y0 x1 y1 zlo zhi : colour map of lidar ground level with 5 m grid, numbers each metre
import sys; from lib import *
o=sys.argv[1]; x0,y0,x1,y1,a,b=map(float,sys.argv[2:8]); p=40 if x1-x0<45 else 26; w,h=int((x1-x0)*p),int((y1-y0)*p)
g=np.load(S+'furnald/gnd.npy'); g=g[(g[:,0]>x0-1)&(g[:,0]<x1+1)&(g[:,1]>y0-1)&(g[:,1]<y1+1)]; print(len(g),len(g)/((x1-x0)*(y1-y0)))
from scipy.spatial import cKDTree
X,Y=np.meshgrid(x0+(np.arange(w//4)+.5)*4/p,y1-(np.arange(h//4)+.5)*4/p); d,i=cKDTree(g[:,:2]).query(np.stack([X.ravel(),Y.ravel()],1),k=3); z=np.median(g[i,2],1); z[d[:,0]>.8]=np.nan; z=z.reshape(X.shape)
im=cv2.applyColorMap(np.nan_to_num(np.clip((z-a)/(b-a),0,1)*255).astype(np.uint8),cv2.COLORMAP_TURBO); im[~np.isfinite(z)]=0; im=cv2.resize(im,(w,h),interpolation=cv2.INTER_NEAREST); grid(o,im,x0,y0,p)
