import numpy as np,cv2
A=np.load('pts.npy'); g=.2
def img(x0,y0,x1,y1,zmin,zmax,k=8):
    W,H=int((x1-x0)/g),int((y1-y0)/g); Z=np.full((H,W),np.nan); s=(A[:,0]>=x0)&(A[:,0]<x1)&(A[:,1]>=y0)&(A[:,1]<y1); q=A[s]; q=q[np.argsort(q[:,2])]; i=np.minimum(((q[:,0]-x0)/g).astype(int),W-1); j=np.minimum(((y1-q[:,1])/g).astype(int),H-1); Z[j,i]=q[:,2]
    for _ in range(2):
        m=np.isnan(Z); P=np.pad(Z,1,mode='edge'); S=np.stack([P[1+a:H+1+a,1+b:W+1+b] for a in (-1,0,1) for b in (-1,0,1)]); f=np.nanmax(S,0); Z[m]=f[m]
    v=np.clip((Z-zmin)/(zmax-zmin),0,1); v=np.nan_to_num(v); im=cv2.applyColorMap((v*255).astype(np.uint8),cv2.COLORMAP_TURBO); im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_NEAREST); f=k/g
    for x in range(int(np.ceil(x0/5)*5),int(x1)+1,5): X=int((x-x0)*f); cv2.line(im,(X,0),(X,10),(255,255,255),2); cv2.putText(im,str(x),(X+2,22),0,.45,(255,255,255),1)
    for y in range(int(np.ceil(y0/5)*5),int(y1)+1,5): Y=int((y1-y)*f); cv2.line(im,(0,Y),(10,Y),(255,255,255),2); cv2.putText(im,str(y),(12,Y+4),0,.45,(255,255,255),1)
    return im
a=img(95,-190,120,-142,66.5,73.5,7); b=img(95,-240.42,120,-192.42,66.5,73.5,7); cv2.imwrite('ltop.jpg',np.hstack([a,b]))
