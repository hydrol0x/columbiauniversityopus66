import numpy as np,cv2,sys
A=np.load('pts.npy'); A=A[A[:,3]!=7]
x0,y0,x1,y1,c,zl,zh=map(float,sys.argv[2:9]); mode=sys.argv[9] if len(sys.argv)>9 else 'max'
k=(A[:,0]>x0)&(A[:,0]<x1)&(A[:,1]>y0)&(A[:,1]<y1); B=A[k]
W,H=int((x1-x0)/c),int((y1-y0)/c); g=np.full((H,W),np.nan)
i=((B[:,0]-x0)/c).astype(int).clip(0,W-1); j=((y1-B[:,1])/c).astype(int).clip(0,H-1)
o=np.argsort(B[:,2]); o=o if mode=='max' else o[::-1]; g[j[o],i[o]]=B[o,2]
v=((g-zl)/(zh-zl)*255).clip(0,255); m=np.isnan(v); im=cv2.applyColorMap(np.nan_to_num(v).astype(np.uint8),cv2.COLORMAP_TURBO); im[m]=0
s=max(1,int(1800//max(W,H))); im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_NEAREST); ppm=s/c
st=float(sys.argv[10]) if len(sys.argv)>10 else 10
g0=np.arange(np.ceil(x0/st)*st,x1,st)
for q in g0: X=int((q-x0)*ppm); cv2.line(im,(X,0),(X,im.shape[0]),(255,255,255),1); cv2.putText(im,f'{q:g}',(X+2,12),0,.45,(255,255,255),1)
for q in np.arange(np.ceil(y0/st)*st,y1,st): Y=int((y1-q)*ppm); cv2.line(im,(0,Y),(im.shape[1],Y),(255,255,255),1); cv2.putText(im,f'{q:g}',(2,Y-2),0,.45,(255,255,255),1)
cv2.imwrite(sys.argv[1],im); print(im.shape)
