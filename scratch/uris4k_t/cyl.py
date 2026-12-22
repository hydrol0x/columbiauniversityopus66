# cyl.py OUT R a0 a1 z0 z1 ppm view...  : unwrap the round house (a degrees, left = larger angle, seen from outside)
import sys; from ob import *
o=sys.argv[1]; R,a0,a1,z0,z1,ppm=map(float,sys.argv[2:8]); r=[]
for q in sys.argv[8:]:
    W=int(np.radians(a1-a0)*R*ppm); H=int((z1-z0)*ppm); A,B=np.meshgrid(a1-(np.arange(W)+.5)/W*(a1-a0),z1-(np.arange(H)+.5)/ppm); t=np.radians(A)
    X=np.stack([.257+R*np.cos(t),125.796+R*np.sin(t),B],-1).reshape(-1,3); c=cam(q); uv,z=proj(X,c); m=(uv.reshape(H,W,2)-.5).astype(np.float32); fac=((c[0]-X[:,0])*np.cos(t.ravel())+(c[1]-X[:,1])*np.sin(t.ravel())).reshape(H,W); m[(z.reshape(H,W)<.1)|(fac<0)]=-9
    i=cv2.remap(img(q),m[...,0],m[...,1],cv2.INTER_CUBIC,borderValue=(60,60,60))
    for a in np.arange(np.ceil(a0/2)*2,a1,2): x=int((a1-a)/(a1-a0)*W); cv2.line(i,(x,0),(x,12 if a%10 else 24),(0,0,255),2); a%10==0 and cv2.putText(i,f'{a:g}',(x+3,22),0,.5,(0,0,255),1)
    for b in np.arange(np.ceil(z0),z1): y=int((z1-b)*ppm); cv2.line(i,(0,y),(12,y),(0,0,255),2); cv2.putText(i,f'{b:g}',(14,y+4),0,.4,(0,0,255),1)
    cv2.putText(i,q,(60,40),0,.6,(80,255,80),2); r.append(i)
cv2.imwrite(o,np.vstack(r),[1,92])
