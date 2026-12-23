# points between 0.9 and 4.9 m above ground, coloured by height, dots; crosses where nothing stands above
import sys,cv2,numpy as np
o=sys.argv[1]; x0,y0,x1,y1,ppm=map(float,sys.argv[2:7]); lo,hi=map(float,sys.argv[7:9]) if len(sys.argv)>7 else (.9,4.9)
A=np.load('pts.npy',mmap_mode='r'); m=(A[:,0]>x0)&(A[:,0]<x1)&(A[:,1]>y0)&(A[:,1]<y1)&(A[:,3]!=7); P=np.array(A[m])
c=1.0; w,h=int(np.ceil((x1-x0)/c)),int(np.ceil((y1-y0)/c)); i=((y1-P[:,1])/c).astype(int).clip(0,h-1); j=((P[:,0]-x0)/c).astype(int).clip(0,w-1); G=np.full((h,w),99.); np.minimum.at(G,(i,j),P[:,2]); G=cv2.erode(G,np.ones((3,3)))
hh=P[:,2]-G[i,j]; s=(hh>lo)&(hh<hi); Q=P[s]; H=hh[s]
W,HH=int((x1-x0)*ppm),int((y1-y0)*ppm); im=np.full((HH,W,3),25,np.uint8); PX=lambda x,y:(int((x-x0)*ppm),int((y1-y)*ppm)); cm=cv2.applyColorMap(((H-lo)/(hi-lo)*255).clip(0,255).astype(np.uint8).reshape(-1,1),cv2.COLORMAP_TURBO).reshape(-1,3)
st=5
for g in range(int(np.ceil(x0/st))*st,int(x1)+1,st): cv2.line(im,PX(g,y0),PX(g,y1),(90,90,90),1); cv2.putText(im,str(g),(PX(g,y1)[0]+2,11),0,.45,(255,255,255),1)
for g in range(int(np.ceil(y0/st))*st,int(y1)+1,st): cv2.line(im,PX(x0,g),PX(x1,g),(90,90,90),1); cv2.putText(im,str(g),(2,PX(x0,g)[1]-2),0,.45,(255,255,255),1)
for k in np.argsort(H): cv2.circle(im,PX(Q[k,0],Q[k,1]),2,tuple(int(v) for v in cm[k]),-1)
cv2.imwrite(o,im)
