import sys; sys.path.insert(0,'.')
from secl import *
a=sec([(-431.8,-429.4)],244,346,30,104,14,1,'section along the axis y -430.6')
b=plan(244,346,-466,-380,60,110,12); cv2.imwrite('e_ax.png',a); cv2.imwrite('e_pl.png',b)
# height map
x0,x1,y0,y1=244,346,-466,-380; s=2; H=np.full((int((y1-y0)*s),int((x1-x0)*s)),-1.0); q=P[(P[:,0]>x0)&(P[:,0]<x1)&(P[:,1]>y0)&(P[:,1]<y1)]
i=((q[:,0]-x0)*s).astype(int); j=((y1-q[:,1])*s).astype(int); np.maximum.at(H,(j,i),q[:,2]); np.save('e_h.npy',H)
im=np.clip((H-36)/(100-36)*255,0,255).astype(np.uint8); im=cv2.applyColorMap(im,cv2.COLORMAP_TURBO); im[H<0]=0; im=cv2.resize(im,None,fx=8,fy=8,interpolation=cv2.INTER_NEAREST)
for x in range(245,346,5): cv2.line(im,(int((x-x0)*s*8),0),(int((x-x0)*s*8),im.shape[0]),(255,255,255) if x%10==0 else (130,130,130),1); cv2.putText(im,str(x),(int((x-x0)*s*8)+2,10),0,.4,(255,255,255),1)
for y in range(-465,-380,5): cv2.line(im,(0,int((y1-y)*s*8)),(im.shape[1],int((y1-y)*s*8)),(255,255,255) if y%10==0 else (130,130,130),1); cv2.putText(im,str(y),(2,int((y1-y)*s*8)-2),0,.4,(255,255,255),1)
for jj in range(0,H.shape[0],7):
    for ii in range(0,H.shape[1],8):
        if H[jj,ii]>0: cv2.putText(im,f'{H[jj,ii]:.0f}',(ii*8,jj*8+8),0,.36,(0,0,0),2); cv2.putText(im,f'{H[jj,ii]:.0f}',(ii*8,jj*8+8),0,.36,(255,255,255),1)
cv2.imwrite('e_h.png',im); print(im.shape,a.shape,b.shape)
