import numpy as np,cv2
a=np.load('uppercampus/pts.npy',mmap_mode='r'); m=(a[:,0]>-98)&(a[:,0]<-24)&(a[:,1]>170)&(a[:,1]<215); p=np.array(a[m]); np.save('pupin/pts.npy',p); print(p.shape)
q=p[(p[:,0]>-92)&(p[:,0]<-33)&(p[:,1]>178.5)&(p[:,1]<201)&(p[:,2]>55)]
h,e=np.histogram(q[:,2],np.arange(55,96,.25)); print([(round(float(b),2),int(c)) for b,c in zip(e,h) if c>60])
# height map .5 m max
def hm(x0,y0,x1,y1,c):
    w,hh=int((x1-x0)/c),int((y1-y0)/c); Z=np.full((hh,w),np.nan)
    for x,y,z in p[:,:3]:
        i,j=int((x-x0)/c),int((y1-y)/c)
        if 0<=i<w and 0<=j<hh and not Z[j,i]>=z: Z[j,i]=z
    return Z
Z=hm(-94,178,-30,203,.25); v=np.clip((Z-76)/(94-76),0,1); im=cv2.applyColorMap((np.nan_to_num(v)*255).astype(np.uint8),cv2.COLORMAP_TURBO); im[np.isnan(Z)|(Z<76)]=0; im=cv2.resize(im,None,fx=6,fy=6,interpolation=cv2.INTER_NEAREST)
for x in range(-90,-29,10): cv2.putText(im,str(x),(int((x+94)*24),12),0,.5,(255,255,255),1); cv2.line(im,(int((x+94)*24),0),(int((x+94)*24),600),(255,255,255),1)
for y in range(180,204,5): cv2.putText(im,str(y),(0,int((203-y)*24)),0,.5,(255,255,255),1); cv2.line(im,(0,int((203-y)*24)),(1536,int((203-y)*24)),(255,255,255),1)
cv2.imwrite('pupin/lid.png',im)
