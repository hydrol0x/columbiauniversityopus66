# lv.py: levels of the Avery court from the lidar, coloured in 15 cm classes
import numpy as np,cv2
D='/tmp/claude-0/s/948675706019/scratchpad/upground/'
a=np.load(D+'up.npy')[:,:3]; b=np.load('/tmp/claude-0/s/948675706019/scratchpad/furnald/gnd.npy'); a=np.vstack([a,b]).astype(float)
x0,y0,x1,y1,k=77,22,99,59,42; m=(a[:,0]>x0)&(a[:,0]<x1)&(a[:,1]>y0)&(a[:,1]<y1)&(a[:,2]<49.2)&(a[:,2]>45); a=a[m]; I=np.zeros((int((y1-y0)*k),int((x1-x0)*k),3),np.uint8)
C=[(46.0,(120,60,0)),(46.25,(255,120,0)),(46.42,(255,200,0)),(46.60,(200,255,60)),(46.76,(60,255,60)),(46.98,(0,230,140)),(47.2,(0,255,255)),(47.42,(0,170,255)),(47.7,(0,90,255)),(48.3,(60,0,220)),(99,(120,0,120))]
h,_=np.histogram(a[:,2],bins=np.arange(45.5,48,.05)); print([(round(45.5+.05*i,2),int(v)) for i,v in enumerate(h)])
for x,y,z in a[np.argsort(a[:,2])]:
    c=next(c for t,c in C if z<t); cv2.circle(I,(int((x-x0)*k),int((y1-y)*k)),3,c,-1)
for x in range(x0,x1+1): cv2.line(I,((x-x0)*k,0),((x-x0)*k,I.shape[0]),(80,80,80) if x%5 else (255,255,255),1); cv2.putText(I,str(x),((x-x0)*k+2,10),0,.4,(255,255,255),1)
for y in range(y0,y1+1): cv2.line(I,(0,(y1-y)*k),(I.shape[1],(y1-y)*k),(80,80,80) if y%5 else (255,255,255),1); cv2.putText(I,str(y),(2,(y1-y)*k-2),0,.4,(255,255,255),1)
for i,(t,c) in enumerate(C): cv2.putText(I,'<%.2f'%t,(I.shape[1]-70,700+18*i),0,.45,c,1)
cv2.imwrite(D+'k3.jpg',I)
