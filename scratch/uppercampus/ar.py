# brick/concrete contrast aerial: OUT x0 y0 x1 y1 ppm step
import cv2,numpy as np,sys
src=open('crop.py').read().split('\nif __name__')[0]; exec(src)
x0,y0,x1,y1,p=map(float,sys.argv[2:7]); st=int(sys.argv[7]); im=crop(x0,y0,x1,y1,p).astype(np.float32)
g=cv2.GaussianBlur(im,(0,0),p*.12); r=np.log((g[...,2]+4)/(g[...,1]+4)); L=np.log(g.mean(2)+4)
def n(a,s): m=cv2.GaussianBlur(a,(0,0),s); d=cv2.GaussianBlur((a-m)**2,(0,0),s)**.5+.02; return ((a-m)/d*50+128).clip(0,255).astype(np.uint8)
s=p*2.5; o=[cv2.cvtColor(n(-r,s),cv2.COLOR_GRAY2BGR),cv2.cvtColor(n(L,s),cv2.COLOR_GRAY2BGR)]
for q in o:
    for x in np.arange(np.ceil(x0/st)*st,x1,st): u=int((x-x0)*p); cv2.line(q,(u,0),(u,q.shape[0]),(0,180,0) if x%10 else (0,220,255),1); cv2.putText(q,'%g'%x,(u+2,10),0,.4,(0,255,255),1)
    for y in np.arange(np.ceil(y0/st)*st,y1,st): v=int((y1-y)*p); cv2.line(q,(0,v),(q.shape[1],v),(0,180,0) if y%10 else (0,220,255),1); cv2.putText(q,'%g'%y,(2,v-2),0,.4,(0,255,255),1)
cv2.imwrite(sys.argv[1],np.hstack(o))
