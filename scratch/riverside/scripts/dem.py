import numpy as np,cv2,time
from scipy.interpolate import LinearNDInterpolator
A=np.load('raw/pts.npy',mmap_mode='r');g=np.array(A[A[:,3]==2][:,:3],np.float64)
# thin to one (median-ish: min) per 0.5 m cell
k=((g[:,1]+725)//.5).astype(int)*2000+((g[:,0]+665)//.5).astype(int);o=np.lexsort((g[:,2],k));g=g[o];k=k[o]
u,s,c=np.unique(k,return_index=True,return_counts=True);g=g[s+c//2];print(len(g))
t=time.time();L=LinearNDInterpolator(g[:,:2],g[:,2]);xs=np.arange(-660,-280+.01,.5);ys=np.arange(-720,720.01,.5)
Z=np.concatenate([L(*np.meshgrid(xs,ys[i:i+200])) for i in range(0,len(ys),200)]).astype(np.float32);print(Z.shape,np.isnan(Z).sum(),time.time()-t)
np.save('raw/dem05.npy',Z)
# DSM: highest non-noise first return per 0.5 m
f=A[(A[:,3]!=7)&(A[:,2]>-1)&(A[:,2]<200)];i=np.round((f[:,1]+720)/.5).astype(int);j=np.round((f[:,0]+660)/.5).astype(int);m=(i>=0)&(i<len(ys))&(j>=0)&(j<len(xs))
D=np.full(Z.shape,-99,np.float32);np.maximum.at(D,(i[m],j[m]),f[m,2]);np.save('raw/dsm05.npy',D)
