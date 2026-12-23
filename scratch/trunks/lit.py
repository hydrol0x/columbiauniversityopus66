# lit.py DIR LAYER_NAME OUT : sheet at true proportion lit from a soft sky (upper left), 1.2 x 1.6 m, and a 1:1 detail
import sys,cv2,numpy as np
d,n,o=sys.argv[1:4]; c=(cv2.imread(f'{d}/{n}_c.jpg')[...,::-1]/255.)**2.2; m=cv2.imread(f'{d}/{n}_n.jpg').astype(float); nx,ny=m[...,2]/127.5-1,m[...,1]/127.5-1; nz=np.sqrt(np.maximum(.03,1-nx*nx-ny*ny)); h=cv2.imread(f'{d}/{n}_h.jpg',0)/255.
L=np.array([-.55,-.45,.70]); L/=np.linalg.norm(L); s=np.clip(nx*L[0]+ny*L[1]+nz*L[2],0,1); amb=.5+.5*nz-.12*ny; bl=cv2.GaussianBlur(h,(0,0),14); ao=np.clip(1+1.8*(h-bl),.25,1.15)
i=c*((.9*s+.75*amb)*ao)[...,None]*2.2; i=np.clip(i,0,1)**(1/2.2); i=(i[...,::-1]*255).astype(np.uint8)
f=cv2.resize(i,(900,1800),interpolation=cv2.INTER_AREA)[:1200]; z=cv2.resize(i[300:900,300:1300],(1000,1200),interpolation=cv2.INTER_CUBIC)
cv2.imwrite(o,np.hstack([f,z]),[1,90])
