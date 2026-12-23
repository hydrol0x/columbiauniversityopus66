import numpy as np,cv2
A=np.load('pts.npy'); x0,y0,x1,y1=-122,224,124,296; r=.25; W,H=int((x1-x0)/r),int((y1-y0)/r)
m=(A[:,0]>x0)&(A[:,0]<x1)&(A[:,1]>y0)&(A[:,1]<y1)&(A[:,2]<95); A=A[m]; print(len(A),len(A)/((x1-x0)*(y1-y0)))
i=((A[:,0]-x0)/r).astype(int); j=((y1-A[:,1])/r).astype(int); Z=np.full((H,W),-1e9,np.float32); np.maximum.at(Z,(j,i),A[:,2]); Z[Z<0]=np.nan
for _ in range(6):
    n=np.isnan(Z); 
    if not n.any(): break
    q=np.pad(Z,1,constant_values=np.nan); s=np.stack([q[:-2,1:-1],q[2:,1:-1],q[1:-1,:-2],q[1:-1,2:]]); 
    with np.errstate(all='ignore'): f=np.nanmean(s,0)
    Z[n]=f[n]
np.save('dsm.npy',Z)
gy,gx=np.gradient(np.nan_to_num(Z,nan=33.)); sh=np.clip(.75-.35*np.clip(gx/r,-1.5,1.5)+.25*np.clip(gy/r,-1.5,1.5),0.1,1.4)
c=cv2.applyColorMap(np.clip((np.nan_to_num(Z,nan=33.)-38)*4.2,0,255).astype(np.uint8),cv2.COLORMAP_TURBO).astype(float); im=np.clip(c*sh[...,None]*.8,0,255).astype(np.uint8); k=8; im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_NEAREST); p=k/r
for g in range(-120,124,10): X=int((g-x0)*p); cv2.line(im,(X,0),(X,im.shape[0]),(255,255,255),1); cv2.putText(im,str(g),(X+2,12),0,.5,(255,255,255),1)
for g in range(230,296,10): Y=int((y1-g)*p); cv2.line(im,(0,Y),(im.shape[1],Y),(255,255,255),1); [cv2.putText(im,str(g),(q,Y-2),0,.5,(255,255,255),1) for q in (2,2000,4000,6000)]
# labels of height every 4 m
for y in np.arange(y0+1,y1,2.):
    for x in np.arange(x0+1,x1,2.5):
        z=Z[int((y1-y)/r),int((x-x0)/r)]
        if z==z and z>41: cv2.putText(im,'%.1f'%z,(int((x-x0)*p)-12,int((y1-y)*p)+4),0,.36,(0,0,0),1)
w=im.shape[1]//4
for q in range(4): cv2.imwrite(f'dsm{q}.png',im[:,q*w:min(im.shape[1],(q+1)*w+80)])
print(im.shape)
