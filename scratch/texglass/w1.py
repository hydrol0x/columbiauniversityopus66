import cv2,numpy as np,sys
T='/tmp/claude-0/s/948675706019/scratchpad/texglass/'; c=cv2.imread(T+'tx/24_wood_c.jpg'); n=cv2.imread(T+'tx/24_wood_n.jpg').astype(float)/255
full=cv2.resize(c,(900,900),interpolation=cv2.INTER_AREA); crop=c[600:1050,600:1050]; N=n[600:1050,600:1050]; nx=N[...,2]*2-1; ny=N[...,1]*2-1; nz=np.sqrt(np.maximum(.05,1-nx*nx-ny*ny)); l=np.array([-.5,-.4,.77]); sh=np.clip(nx*l[0]+ny*l[1]+nz*l[2],0,1); lit=(((crop/255.)**2.2*3*sh[...,None])**(1/2.2)*255).clip(0,255).astype(np.uint8)
br=(((full/255.)**2.2*3)**(1/2.2)*255).clip(0,255).astype(np.uint8); cv2.imwrite(T+'w1.jpg',np.hstack([br,cv2.resize(lit,(900,900),interpolation=cv2.INTER_CUBIC)]))
