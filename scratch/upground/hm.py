# hm.py OUT x0 y0 x1 y1 ppm z0 hmax : height map of the lidar (north up), grid each metre; colours by height above z0
import numpy as np,cv2,sys
o=sys.argv[1]; x0,y0,x1,y1,k,z0,hm=map(float,sys.argv[2:9])
a=np.load('/tmp/claude-0/s/948675706019/scratchpad/upground/up.npy')[:,:3]; b=np.load('/tmp/claude-0/s/948675706019/scratchpad/furnald/gnd.npy'); a=np.vstack([a,b]).astype(float)
m=(a[:,0]>x0)&(a[:,0]<x1)&(a[:,1]>y0)&(a[:,1]<y1)&(a[:,2]<z0+hm)&(a[:,2]>z0-1); a=a[m]; W,H=int((x1-x0)*k),int((y1-y0)*k); I=np.zeros((H,W,3),np.uint8); a=a[np.argsort(a[:,2])]
for x,y,z in a:
    h=np.clip((z-z0)/hm,0,1); c=cv2.applyColorMap(np.uint8([[int(h*255)]]),cv2.COLORMAP_TURBO)[0,0].tolist(); cv2.circle(I,(int((x-x0)*k),int((y1-y)*k)),max(2,int(.07*k)),c,-1)
for x in range(int(np.ceil(x0)),int(x1)+1): cv2.line(I,(int((x-x0)*k),0),(int((x-x0)*k),H),(90,90,90) if x%5 else (255,255,255),1); cv2.putText(I,str(x),(int((x-x0)*k)+2,10),0,.35,(255,255,255),1)
for y in range(int(np.ceil(y0)),int(y1)+1): cv2.line(I,(0,int((y1-y)*k)),(W,int((y1-y)*k)),(90,90,90) if y%5 else (255,255,255),1); cv2.putText(I,str(y),(2,int((y1-y)*k)-2),0,.35,(255,255,255),1)
cv2.imwrite(o,I); print(len(a))
