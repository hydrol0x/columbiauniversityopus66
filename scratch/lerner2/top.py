# top.py OUT film sec x0 x1 y0 y1 z ppm : film pixels laid flat on the plane z (metres, x right, y up)
from ov import *
a=sys.argv; f,s=a[2],a[3]; x0,x1,y0,y1,z,k=map(float,a[4:10]); W=int((x1-x0)*k); H=int((y1-y0)*k); X,Y=np.meshgrid(x0+(np.arange(W)+.5)/k,y1-(np.arange(H)+.5)/k)
P=np.stack([X,Y,np.full_like(X,z)],-1).reshape(-1,3); uv,d=proj(f,s,P); uv=np.asarray(uv,np.float32); uv[np.asarray(d)<.3]=-1; i=film(f,s); o=cv2.remap(i,uv[:,0].reshape(H,W),uv[:,1].reshape(H,W),cv2.INTER_LINEAR)
for g in range(int(np.ceil(x0)),int(x1)+1): cv2.putText(o,str(g),(int((g-x0)*k),14),0,.45,(0,255,255),1); cv2.line(o,(int((g-x0)*k),0),(int((g-x0)*k),6),(0,255,255),1)
for g in range(int(np.ceil(y0)),int(y1)+1): cv2.putText(o,str(g),(8,int((y1-g)*k)+4),0,.45,(0,255,255),1); cv2.line(o,(0,int((y1-g)*k)),(6,int((y1-g)*k)),(0,255,255),1)
cv2.imwrite(a[1],o,[1,92])
