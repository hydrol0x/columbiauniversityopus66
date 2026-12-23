import cv2,numpy as np,sys
# look.py OUT.jpg PREFIX r g b [crop]  : lit 1:1 view (left), downsampled 4x view tiled 3x3 (right)
o,p=sys.argv[1:3]; K=np.array([float(x) for x in sys.argv[3:6]]); 
rd=lambda q:cv2.imread(p+q)[::-1][...,::-1].astype(np.float32)/255
c=rd('_c.jpg')**2.2*K; n=rd('_n.jpg'); nx,ny=n[...,0]*2-1,n[...,1]*2-1; nz=np.sqrt(np.clip(1-nx**2-ny**2,.05,1))
E=.62*(1+ny*.35)+.55*np.clip(.35*nx+.55*ny+.76*nz,0,1); im=np.clip((c*E[...,None]*1.25)**(1/2.2),0,1)
cr=int(sys.argv[6]) if len(sys.argv)>6 else 900; a=im[60:60+cr,60:60+cr]; b=np.tile(cv2.resize(im,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(4,4,1))[:cr,:cr]
print('albedo std lin/mean',(c@[.3,.59,.11]).std()/(c@[.3,.59,.11]).mean(), 'mean',c.reshape(-1,3).mean(0))
cv2.imwrite(o,(np.hstack([a,b])[...,::-1]*255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,95])
