from tri import *
import cv2
c=lambda i,u,w,W,H,k: cv2.resize(i[max(0,w):w+H,max(0,u):u+W],(int(W*k),int(H*k)),interpolation=cv2.INTER_CUBIC)
g=lambda i: np.clip(255*(i/255.)**.7,0,255).astype(np.uint8)
a=film.film('tour','4'); R='../pz4k_r/q4/'; b=cv2.imread(R+'tour_4.jpg')
r1=np.hstack([g(c(a,1350,500,320,500,2)),g(c(a,2120,150,460,500,2)),g(c(a,2560,880,480,500,2))]); r2=np.hstack([g(c(b,1470,660,320,500,2)),g(c(b,2180,150,460,500,2)),g(c(b,2560,880,480,500,2))])
cv2.imwrite('rf/ag12.jpg',np.vstack([r1,r2]))
